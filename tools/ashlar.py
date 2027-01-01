"""Cut limestone blocks (ashlar) and plain limestone, generated. usage: ashlar.py <tex dir>"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, distance_transform_edt
T = sys.argv[1]; n = 1024; r = np.random.default_rng(8)
def fbm(b, lo=1): k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; k[0, 0] = 1e9; a = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * (k >= lo) / k ** b)); return (a - a.mean()) / a.std()
Y, X = np.mgrid[0:n, 0:n]; wx, wy = fbm(1.9, 3) * 2.2, fbm(1.9, 3) * 2.2; rows = 12; K = 8; H = n / rows; y = (Y + wy) % n; j = (y // H).astype(int); idx = np.zeros((n, n), int); d = np.full((n, n), 1e9)
for q in range(rows):
    c = np.cumsum(r.uniform(.7, 1.5, K)); c = c / c[-1] * n; off = r.uniform(0, n); x = (X + wx + off) % n; b = np.searchsorted(c, x, side='right') % K; e0 = np.r_[0, c[:-1]][b]; dx = np.minimum(x - e0, c[b] - x); dy = np.minimum(y - q * H, (q + 1) * H - y); m = j == q; idx[m] = (q * K + b)[m]; d[m] = np.minimum(dx, dy)[m]
g, f, p = fbm(1.0, 20), fbm(1.7, 2), fbm(1.15, 6); tone = r.normal(0, .06, rows * K)[idx]; hue = r.normal(0, .025, rows * K)[idx]; chip = np.clip(f * 2.4, -2, 4); joint = np.clip((d - 2.2 - np.maximum(0, chip * 1.3)) / 5, 0, 1); pit = np.clip((p - 1.25) * 1.3, 0, 1)
base = np.array([.66, .585, .475]); wear = 1 + .05 * g + .085 * f
def save(a, k, q=88): Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(f'{T}/{k}.webp', quality=q, method=6)
v = (wear + tone) * (1 - .28 * pit) * (.66 + .34 * joint); save(base * np.stack([v, v * (1 - hue), v * (1 - 2 * hue)], -1), 'ashlar')
save(base * np.stack([wear + .02, wear, wear - .03], -1) * (1 - .2 * pit)[..., None], 'lime')
h = joint * 5 + tone * 9 - pit * 2.2 + .35 * g + .8 * f; h = gaussian_filter(h, .8, mode='wrap'); gx = np.roll(h, 1, 1) - np.roll(h, -1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0); z = np.full_like(h, 1.6); l = np.sqrt(gx ** 2 + gy ** 2 + z ** 2); im = Image.fromarray(((np.stack([gx / l, gy / l, z / l], -1) * .5 + .5) * 255).astype('u1')); im.resize((768, 768), Image.LANCZOS).save(f'{T}/ashlar_n.webp', quality=90, method=6)
