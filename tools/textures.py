"""Tileable surface textures (albedo + normal), computed from height fields with CC0 photo detail.
usage: textures.py <enviropacks asset dir> <out dir>"""
import sys, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
SRC, OUT = sys.argv[1], sys.argv[2]
N = 1024
rng = np.random.default_rng(7)
def photo(p, n=N):
    return np.asarray(Image.open(f'{SRC}/{p}').convert('RGB').resize((n, n), Image.LANCZOS)).astype(np.float32) / 255
def blur(a, s): return gaussian_filter(a, s if a.ndim == 2 else (s, s, 0), mode='wrap')
def fbm(beta=1.8, seed=0, n=N, lo=1):
    r = np.random.default_rng(seed); f = np.fft.fft2(r.normal(size=(n, n)))
    k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; k[0, 0] = 1e9
    a = np.real(np.fft.ifft2(f * (k >= lo) / k ** beta)); return (a - a.mean()) / a.std()
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)
def normal(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
def save(name, a, q=86, size=None):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(f'{OUT}/{name}.webp', quality=q, method=6)
Y, X = np.mgrid[0:N, 0:N].astype(np.float32) / N
def cells(pts, aniso=(1, 1), warp=.010, seed=1):
    """periodic voronoi in stretched space: F1, F2, id"""
    a = np.array(aniso, float); wx, wy = fbm(1.6, seed), fbm(1.6, seed + 50)
    q = np.stack([(X + wx * warp) % 1, (Y + wy * warp) % 1], -1).reshape(-1, 2)
    off = np.array([(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    P = (pts[None] + off[:, None]).reshape(-1, 2); ids = np.tile(np.arange(len(pts)), 9)
    d, i = cKDTree(P * a).query(q * a, k=2, workers=-1)
    return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), ids[i[:, 0]].reshape(N, N)
def stones(grid, jitter, aniso, gap, tone, moss, photoA, photoB, seed, rowshift=True):
    nx, ny = grid; r = np.random.default_rng(seed); pts = []
    for j in range(ny):
        for i in range(nx):
            pts.append([((i + .5 + (.5 * (j % 2) if rowshift else 0) + r.uniform(-jitter, jitter)) / nx) % 1, ((j + .5 + r.uniform(-jitter, jitter) * .6) / ny) % 1])
    f1, f2, id_ = cells(np.array(pts), aniso, seed=seed)
    e = (f2 - f1) / np.median(f2 + f1)
    dome = ss(0, gap, e) ** .6; n = len(pts)
    lift = r.uniform(.72, 1, n)[id_]
    det = fbm(1.1, seed + 3)
    h = dome * lift + .035 * det * dome + .03 * fbm(1.5, seed + 4) * dome
    # photo detail, shifted per stone so neighbours differ
    ox, oy = r.integers(0, N, n)[id_], r.integers(0, N, n)[id_]
    yy, xx = np.mgrid[0:N, 0:N]; A = photoA[(yy + oy) % N, (xx + ox) % N]; B = photoB[(yy + oy) % N, (xx + ox) % N]
    col = mix(A, B, r.uniform(0, 1, n)[id_] * .8)
    g = col.mean(-1, keepdims=True); col = g + (col - g) * .6
    col = col / col.mean() * np.array(tone) * r.uniform(.72, 1.25, n)[id_][..., None]
    ao = np.clip(1 - 1.5 * np.clip(blur(h, 14) - h, 0, 1), .2, 1) * (.42 + .58 * ss(.0, .4, dome))
    m = ss(.1, 1.3, fbm(1.7, seed + 9) + .9 * (1 - dome) + .25 * det) * moss
    mc = np.array([.26, .30, .09]) * (.75 + .25 * fbm(.8, seed + 11)[..., None]).clip(.3, 1.6)
    return np.clip(mix(col, mc, m) * ao[..., None], 0, 1), blur(h + m * .08 * (1 + .4 * fbm(.7, seed + 12)), .8)
mr, r5 = photo('mossy_rock_2k_jpg/mossy_rock_diff_2k.jpg'), photo('rock_05_2k_jpg/rock_05_diff_2k.jpg')
gr = r5.mean(-1, keepdims=True) * np.array([1, .98, .94]) * 1.2
c, h = stones((7, 11), .36, (1, 1.75), .34, (.37, .35, .31), .85, mr, gr, 21); save('wall', c); save('wall_n', normal(h, 9), 88)
c, h = stones((9, 9), .30, (1, 1), .36, (.36, .34, .31), .35, r5, gr, 33); save('cobble', c); save('cobble_n', normal(h, 8), 88)
# bricks, 24 courses x 8 bricks
def bricks(nx=8, ny=26, seed=5):
    r = np.random.default_rng(seed); w = .0014
    x = X + fbm(1.5, seed) * w; y = Y + fbm(1.5, seed + 1) * w; row = np.floor(y * ny).astype(int) % ny
    u = x * nx + .5 * (row % 2); cx = np.floor(u).astype(int) % nx; fu, fv = u % 1, (y * ny) % 1
    d = np.minimum(np.minimum(fu, 1 - fu) * (ny / nx), np.minimum(fv, 1 - fv)); dome = ss(.03, .17, d + .02 * fbm(1, seed + 2))
    t = r.uniform(0, 1, (ny, nx))[row, cx]; v = r.uniform(.68, 1.2, (ny, nx))[row, cx]
    pal = mix(np.array([.43, .19, .125]), np.array([.55, .33, .22]), t) * v[..., None]
    pal *= (gr / gr.mean()) ** .7 * (1 + .09 * fbm(.9, seed + 3))[..., None]
    mort = np.array([.47, .42, .36]) * (1 + .12 * fbm(.9, seed + 4))[..., None] * .8
    c = mix(mort, pal, dome); h = dome * (.7 + .3 * t) + .05 * fbm(1, seed + 6); ao = 1 - .9 * np.clip(blur(h, 5) - h, 0, 1)
    return c * ao[..., None], h
bc, bh = bricks(); save('brick', bc); save('brick_n', normal(bh, 5), 88)
# terracotta barrel tiles: 12 columns x 10 courses
nx, ny = 12, 10; r = np.random.default_rng(3); col = np.floor(X * nx).astype(int); u = X * nx % 1
yy = (Y * ny + r.uniform(-.1, .1, nx)[col] + .02 * fbm(1.6, 91)) % ny; row = yy.astype(int) % ny; v = yy % 1
arch = np.sqrt(np.clip(1 - ((u - .5) * 2.25) ** 2, 0, 1)); h = np.where(arch > .05, arch, .12 * (1 - np.abs(u - .5) * 2)) * .8 + v * .3
t = r.uniform(0, 1, (ny, nx)); pal = mix(np.array([.50, .22, .13]), np.array([.63, .40, .27]), t[row, col]) * r.uniform(.65, 1.2, (ny, nx))[row, col][..., None]
li = ss(.2, 1.9, fbm(1.5, 92) + .3 * fbm(.8, 93)); pal = mix(pal, np.array([.33, .31, .22]), li * .75) * ((gr / gr.mean()) ** .5)
ao = (.25 + .75 * ss(0, .5, arch)) * (.45 + .55 * ss(0, .22, v)); save('roof', pal * ao[..., None]); save('roof_n', normal(blur(h, 1) + .01 * fbm(1, 94), 10), 88)
# ocean-ish ripple normals: directional spectrum
def waves(seed, lo, hi, n=512):
    r = np.random.default_rng(seed); kx, ky = np.fft.fftfreq(n)[None] * n, np.fft.fftfreq(n)[:, None] * n; k = np.hypot(kx, ky); k[0, 0] = 1e9
    a = np.exp(-(lo / k) ** 2) / k ** 1.75 * np.exp(-(k / hi) ** 2) * (.35 + np.abs(ky / k))
    z = np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * a)); z /= z.std(); return z
z = waves(4, 4, 60); z = z + .22 * z * np.abs(z); save('water_n', normal(z, 2.4), 92)
# foam mask: R cellular foam, G soft churn, B fine noise
f1, f2, _ = cells(np.random.default_rng(8).uniform(0, 1, (260, 2)), warp=.016, seed=61); g1, g2, _ = cells(np.random.default_rng(9).uniform(0, 1, (1500, 2)), warp=.008, seed=63)
e = 1 - ss(0, .028, f2 - f1); e2 = 1 - ss(0, .012, g2 - g1); n1 = fbm(1.5, 65)
save('foam', np.stack([np.clip(e * .7 + e2 * .5 + .12 * n1, 0, 1), ss(-1.2, 1.6, n1 + .5 * fbm(1, 66)), ss(-2, 2, fbm(.8, 67))], -1), 85, (512, 512))
# photo grounds, colour graded
def grade(a, sat, mul): g = a.mean(-1, keepdims=True); return (g + (a - g) * sat) * np.array(mul)
g = photo('aerial_grass_rock_2k_jpg/aerial_grass_rock_diff_2k.jpg'); fl = blur(g, 90); g = g / fl * g.mean((0, 1)); save('grass', grade(g, .75, (.85, 1.02, 1.0)))
save('grass_n', photo('aerial_grass_rock_2k_jpg/aerial_grass_rock_nor_2k.jpg'), 86, (512, 512))
save('rock', grade(mr, .7, (.95, .95, .95))); save('rock_n', photo('mossy_rock_2k_jpg/mossy_rock_nor_2k.jpg'), 88)
save('mud', grade(photo('forrest_ground_03_2k_jpg/forrest_ground_03_diff_2k.jpg'), .8, (.50, .46, .40)))
b = photo('bark_brown_02_2k_jpg/bark_brown_02_diff_2k.jpg'); save('bark', grade(b, .8, (.85, .85, .8)), 84, (512, 512))
p = photo('brown_planks_04_2k_jpg/brown_planks_04_diff_2k.jpg'); save('planks', grade(p, .65, (.72, .70, .68)), 85, (512, 512))
a = gr / blur(gr, 120) * .42; save('stone', grade(a, .6, (1.05, 1.0, .92)) * (1 + .07 * fbm(1.6, 77))[..., None], 85, (512, 512)); save('stone_n', photo('rock_05_2k_jpg/rock_05_nor_2k.jpg'), 86, (512, 512))
# --- Tunisia: rippled sand, sandstone, painted tiles
q = np.sin((Y * 15 + .55 * fbm(2.1, 201) + .10 * fbm(1.5, 202)) * 2 * np.pi); q = .5 + .5 * q; q = q ** 1.4; sg = fbm(.35, 203); sd = photo('sandstone_cracks_2k_jpg/sandstone_cracks_diff_2k.jpg'); tone = np.array([.80, .565, .325])
save('sand', tone * (.86 + .15 * q + .035 * sg + .045 * fbm(1.8, 204))[..., None], 86); save('sand_n', normal(blur(q * 1.0 + .05 * sg, .7), 5), 88, (512, 512))
save('sandstone', grade(sd / blur(sd, 120) * sd.mean((0, 1)), .85, (.86, .80, .74)) * (1 + .10 * np.sin((Y * 9 + .35 * fbm(1.9, 206)) * 2 * np.pi) + .06 * fbm(1.4, 207))[..., None], 86); save('sandstone_n', photo('sandstone_cracks_2k_jpg/sandstone_cracks_nor_2k.jpg'), 88, (512, 512))
def tile(u, v, k):
    """one glazed tile, 4-fold symmetric: k picks the motif"""
    a, b = np.abs(u - .5) * 2, np.abs(v - .5) * 2; r = np.hypot(a, b); t = np.arctan2(b, a); W_, Bl, Gn, Ye, Br = [np.array(c) for c in ((.86, .84, .76), (.05, .17, .46), (.06, .36, .25), (.80, .52, .09), (.22, .10, .05))]; c = np.ones(u.shape + (3,)) * W_
    def p(m, col): c[m] = col
    if k == 0: p(r > 1.16, Gn); p(np.abs(r - 1.1) < .05, Bl); pe = .30 + .42 * np.abs(np.cos(4 * t)); p(r < pe, Bl); p(r < pe - .11, Ye); p(r < .17, Gn)
    elif k == 1: s_ = np.maximum(a + b, 0); p(s_ > 1.45, Bl); p(np.abs(s_ - 1.3) < .06, Ye); p(np.maximum(a, b) < .60, Gn); p(s_ < .84, Bl); p(s_ < .62, W_); p(r < .24, Ye)
    else: p((np.abs(a - b) < .17), Bl); p(r < .52, W_); p(np.abs(r - .47) < .07, Bl); p(np.maximum(a, b) > .86, Ye); p(r < .27 + .06 * np.cos(8 * t), Gn); p(r < .11, Ye)
    return c
n = 4; u, v = X * n % 1, Y * n % 1; ix = (np.floor(X * n) + np.floor(Y * n)).astype(int) % 2; z = np.where(ix[..., None] == 0, tile(u, v, 0), tile(u, v, 1)); g = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); z = z * (1 + .07 * fbm(1.2, 211))[..., None]; z = mix(np.array([.55, .50, .42]), z, ss(.008, .022, g)); save('zellige', z, 88, (512, 512))
