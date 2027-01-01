package com.foxwave.game;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.graphics.Color;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.media.AudioManager;
import android.os.Build;
import android.os.Bundle;
import android.view.Display;
import android.view.Surface;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.util.Collections;

/** Shows the game (assets/www) full screen. Everything is served from the app; it has no Internet permission. */
public class MainActivity extends Activity {
    private static final String HOST = "foxwave.invalid"; // reserved name: every request is answered from assets
    private WebView web;
    private final Tilt tilt = new Tilt();

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        WindowManager.LayoutParams lp = getWindow().getAttributes();
        if (Build.VERSION.SDK_INT >= 28) lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        lp.preferredDisplayModeId = fastestMode();
        getWindow().setAttributes(lp);
        WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0);
        createWebView();
        if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, this::handleBack);
    }

    /** Same resolution, highest refresh rate. */
    @SuppressWarnings("deprecation")
    private int fastestMode() {
        Display d = getWindowManager().getDefaultDisplay();
        Display.Mode cur = d.getMode(), best = cur;
        for (Display.Mode m : d.getSupportedModes())
            if (m.getPhysicalWidth() == cur.getPhysicalWidth() && m.getPhysicalHeight() == cur.getPhysicalHeight() && m.getRefreshRate() > best.getRefreshRate()) best = m;
        return best.getModeId();
    }

    @SuppressLint("SetJavaScriptEnabled")
    private void createWebView() {
        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(0x16, 0x26, 0x2B));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setHapticFeedbackEnabled(false);
        web.setOnLongClickListener(v -> web.getHitTestResult().getType() != WebView.HitTestResult.EDIT_TEXT_TYPE); // long press only to paste
        web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, true);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100);
        s.setSupportZoom(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.addJavascriptInterface(new Share(), "AndroidShare");
        web.addJavascriptInterface(tilt, "AndroidTilt");
        web.addJavascriptInterface(new Screen(), "AndroidScreen");
        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                return serve(r.getUrl().getHost(), r.getUrl().getPath());
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return true; // never leave the game
            }

            @Override
            public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                v.destroy();
                createWebView(); // memory reclaimed by the system: reload, the best score is saved
                return true;
            }
        });
        setContentView(web);
        hideBars();
        web.loadUrl("https://" + HOST + "/index.html");
    }

    /** When the phone cannot fill a 90 or 120 Hz screen, a steady 60 Hz looks smoother. */
    private final class Screen {
        @JavascriptInterface
        @SuppressWarnings("deprecation")
        public void calm() {
            runOnUiThread(() -> {
                Display.Mode cur = getWindowManager().getDefaultDisplay().getMode(), best = null;
                for (Display.Mode m : getWindowManager().getDefaultDisplay().getSupportedModes())
                    if (m.getPhysicalWidth() == cur.getPhysicalWidth() && m.getPhysicalHeight() == cur.getPhysicalHeight() && m.getRefreshRate() > 58 && (best == null || m.getRefreshRate() < best.getRefreshRate())) best = m;
                if (best == null) return;
                WindowManager.LayoutParams lp = getWindow().getAttributes();
                lp.preferredDisplayModeId = best.getModeId();
                getWindow().setAttributes(lp);
            });
        }
    }

    /** Lets the game open the system share sheet with a run as plain text. Only the app's own pages are ever loaded. */
    private final class Share {
        @JavascriptInterface
        public void text(String s) {
            if (s == null || s.length() > 4000) return;
            runOnUiThread(() -> {
                try {
                    startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, s), null));
                } catch (ActivityNotFoundException ignored) {
                    // no app can send text
                }
            });
        }
    }

    /** How far the phone leans to the right, in degrees; the game asks for it every frame while racing. */
    private final class Tilt implements SensorEventListener {
        private static final float NONE = 999;
        private volatile float roll = NONE;
        private int turned = Surface.ROTATION_90; // how the picture is turned on the phone
        private int count;
        private boolean wanted;
        private final float[] g = new float[3];

        private SensorManager manager() {
            return (SensorManager) getSystemService(SENSOR_SERVICE);
        }

        private Sensor sensor() {
            Sensor s = manager().getDefaultSensor(Sensor.TYPE_GRAVITY);
            return s != null ? s : manager().getDefaultSensor(Sensor.TYPE_ACCELEROMETER);
        }

        @JavascriptInterface
        public boolean start() {
            if (sensor() == null) return false;
            runOnUiThread(() -> {
                wanted = true;
                listen(true);
            });
            return true;
        }

        @JavascriptInterface
        public void stop() {
            runOnUiThread(() -> {
                wanted = false;
                listen(false);
            });
        }

        @JavascriptInterface
        public float roll() {
            return roll;
        }

        @SuppressWarnings("deprecation")
        void listen(boolean on) {
            manager().unregisterListener(this);
            roll = NONE;
            if (!on || !wanted) return;
            count = 0;
            manager().registerListener(this, sensor(), 10_000);
        }

        @Override
        @SuppressWarnings("deprecation")
        public void onSensorChanged(SensorEvent e) {
            if (count++ % 25 == 0) turned = getWindowManager().getDefaultDisplay().getRotation();
            float k = roll == NONE || e.sensor.getType() == Sensor.TYPE_GRAVITY ? 1 : .14f; // the raw accelerometer also feels shakes
            for (int i = 0; i < 3; i++) g[i] += (e.values[i] - g[i]) * k;
            double n = Math.sqrt(g[0] * g[0] + g[1] * g[1] + g[2] * g[2]);
            if (n < 1) return;
            // gravity along the picture's left-to-right axis, which is a different sensor axis in each rotation
            double x = turned == Surface.ROTATION_90 ? -g[1] : turned == Surface.ROTATION_270 ? g[1] : turned == Surface.ROTATION_180 ? -g[0] : g[0];
            roll = (float) Math.toDegrees(Math.asin(Math.max(-1, Math.min(1, -x / n))));
        }

        @Override
        public void onAccuracyChanged(Sensor s, int accuracy) {
            // not needed
        }
    }

    private WebResourceResponse serve(String host, String path) {
        if (HOST.equals(host) && path != null && !path.contains("..")) {
            try {
                String mime = mime(path);
                return new WebResourceResponse(mime, mime.startsWith("text") ? "utf-8" : null, getAssets().open("www" + path));
            } catch (IOException ignored) {
                // missing file: 404 below
            }
        }
        return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", Collections.emptyMap(), new ByteArrayInputStream(new byte[0]));
    }

    private static String mime(String p) {
        if (p.endsWith(".html")) return "text/html";
        if (p.endsWith(".js")) return "text/javascript";
        if (p.endsWith(".webp")) return "image/webp";
        if (p.endsWith(".woff2")) return "font/woff2";
        return "application/octet-stream";
    }

    @SuppressWarnings("deprecation")
    private void hideBars() {
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        if (Build.VERSION.SDK_INT >= 30) {
            WindowInsetsController c = getWindow().getInsetsController();
            if (c != null) {
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                c.hide(WindowInsets.Type.systemBars());
            }
        }
    }

    private void handleBack() {
        web.evaluateJavascript("window.onAndroidBack?onAndroidBack():'exit'", r -> {
            if (r == null || r.contains("exit")) moveTaskToBack(true);
        });
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        handleBack();
    }

    @Override
    public void onWindowFocusChanged(boolean focus) {
        super.onWindowFocusChanged(focus);
        if (focus) hideBars();
    }

    @Override
    protected void onPause() {
        tilt.listen(false);
        web.evaluateJavascript("window.onAndroidPause&&onAndroidPause()", null);
        web.onPause();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
        tilt.listen(true);
        web.evaluateJavascript("window.onAndroidResume&&onAndroidResume()", null);
    }

    @Override
    protected void onDestroy() {
        tilt.stop();
        web.destroy();
        super.onDestroy();
    }
}
