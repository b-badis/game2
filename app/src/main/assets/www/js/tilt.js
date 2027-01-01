// Steering by leaning the phone. The app reads the gravity sensor; a browser uses deviceorientation.
const D = Math.PI / 180, LOCK = [35, 26, 18], DEAD = .9, clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export function makeTilt(LS) {
  const app = window.AndroidTilt; let on = false, has = false, web = null, zero = 0, acc = 0, n = 0, sm = null, sp = 0, pend = 0;
  const T = { mode: LS.get('ctl', 'tilt'), sens: clamp(LS.get('sens', 1), 0, 2), assist: LS.get('ast', true), auto: LS.get('aut', false), vib: LS.get('vib', true) };
  T.set = (k, v) => { T[k] = v; LS.set({ assist: 'ast', auto: 'aut', vib: 'vib' }[k], v); T.changed?.(); };
  /** the next moments of the race tell how the phone is held now */
  T.center = () => { acc = n = 0; pend = 14; };
  /** degrees the right edge is lower than the left one, however far the screen leans back */
  const roll = () => { if (app) { const v = app.roll(); return v > 900 ? null : v; } return web; };
  const seen = e => { if (e.gamma === null || e.beta === null) return; const r = (screen.orientation?.angle ?? window.orientation ?? 0) + 360, x = Math.cos(e.beta * D) * Math.sin(e.gamma * D), y = Math.sin(e.beta * D), a = [x, y, -x, -y][Math.round(r / 90) % 4], v = Math.asin(clamp(a, -1, 1)) / D; web = web === null ? v : web + (v - web) * .45; if (!has) { has = true; T.changed?.(); } };
  /** call from a tap: iPhones ask for permission */
  T.start = () => { if (on) return; on = true; if (app) { has = !!app.start(); T.changed?.(); return; } const E = window.DeviceOrientationEvent; if (!E) return; const go = () => on && addEventListener('deviceorientation', seen); if (E.requestPermission) E.requestPermission().then(r => r === 'granted' && go()).catch(() => { /* finger steering stays */ }); else go(); };
  T.stop = () => { if (!on) return; on = false; if (app) app.stop(); else { removeEventListener('deviceorientation', seen); web = null; } };
  Object.defineProperty(T, 'active', { get: () => on && has && T.mode === 'tilt' });
  /** the way the phone is held while waiting becomes "straight ahead" */
  T.rest = () => { const v = roll(); if (v === null) return; acc += clamp(v, -12, 12); n++; zero = acc / n; }; T.fresh = () => { acc = n = zero = pend = 0; sm = null; sp = 0; };
  /** -1 … 1, dt = seconds since the last reading. Steady when the hand trembles, quick when it means it, and a hair ahead of the sensor's own delay */
  T.read = (dt = 1 / 60) => { const r = roll(); if (r === null) return 0; if (pend > 0) { pend--; T.rest(); } if (sm === null) { sm = r; sp = 0; } const k = f => 1 - Math.exp(-6.283 * f * dt), p = sm; sm += (r - sm) * k(2.6 + Math.abs(r - sm) * 1.1 + Math.abs(sp) * .035); sp += ((sm - p) / Math.max(dt, .004) - sp) * k(4); const a = sm + clamp(sp * .03, -3, 3) - zero, m = Math.abs(a); return m < DEAD ? 0 : Math.sign(a) * Math.min(1, (m - DEAD) / (LOCK[T.sens] - DEAD)) ** 1.35; };
  T.setMode = m => { T.mode = m; LS.set('ctl', m); T.changed?.(); }; T.setSens = s => { T.sens = s; LS.set('sens', s); };
  return T;
}
