"""Layered desert limestone, procedural. usage: cliff.py <tex dir>"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, gaussian_filter
T = sys.argv[1]; n = 1024; r = np.random.default_rng(9); z = lambda a: (a - a.mean()) / a.std()
def fbm(b, sx=1, sy=1, lo=1): k = np.hypot(np.fft.fftfreq(n)[:, None] * sy, np.fft.fftfreq(n)[None] * sx) * n; k[0, 0] = 1e9; return z(np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * (k >= lo) / k ** b)))
b = z(sum(z(gaussian_filter1d(r.normal(size=n), s, mode='wrap')) * w for s, w in ((3, .5), (9, .9), (34, 1))))
y, x = np.mgrid[0:n, 0:n]; s = b[(x + fbm(2) * 14).astype(int) % n]  # strata run along v
c = np.abs(fbm(1.7, 1, 2.2, 3)); crack = np.clip(c / .10, 0, 1) ** .5; f = fbm(1.15, 1.6, .8, 4); relief = z(fbm(1.5, 1.5, .8, 2)); relief = gaussian_filter(relief, 1.2, mode='wrap'); lit = z(np.roll(relief, 3, 1) - np.roll(relief, -3, 1))
v = (.50 + .055 * s + .05 * f + .05 * lit) * (.72 + .28 * crack); k = np.clip(.5 + .25 * s + .1 * f, 0, 1)[..., None]; v = np.clip(v, .05, 1)[..., None]
Image.fromarray((np.clip(v * (np.array([1.12, .80, .52]) * (1 - k) + np.array([1.20, .97, .70]) * k), 0, 1) * 255).astype('u1')).save(f'{T}/cliff.webp', quality=86, method=6)

h = gaussian_filter(1.5 * s + 1.1 * relief + .5 * f + 2.2 * crack, 1.0, mode='wrap'); gx = np.roll(h, 1, 1) - np.roll(h, -1, 1); gy = np.roll(h, -1, 0) - np.roll(h, 1, 0); q = np.stack([gx, gy, np.full_like(h, .85)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True); Image.fromarray(((q * .5 + .5) * 255).astype('u1')).resize((768, 768), Image.LANCZOS).save(f'{T}/cliff_n.webp', quality=88, method=6)
