"""Tells the shader what each surface is made of (paint, glass, chrome, rubber, wood, leather, weave, lamps), splits off what steers, and smooths the luggage.
usage: bl/bin/python finish.py <www folder> <karts.bin as written by karts.py>      (run after rig.py; may be run again)"""
import sys, os, json, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
W, K0 = sys.argv[1:3]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rig.py')).read(); exec(src[src.index('def load(f):'):src.index('def follow(')].split('# ----')[0])
CAR, VAN = -103, -104
RUG, TAIL, HEAD, PAINT, GLASS, CHROME, RUBBER, WOOD, PLANK, LEATHER, MARBLE, CLAY = -95, -97, -99, -102, -106, -110, -114, -118, -120, -122, -124, -126
def sort(k, e):
    c = e['col'].astype(int); r, g, b, s = c.T; mx, mn = c[:, :3].max(1), c[:, :3].min(1); grey = mx - mn < 16; q = np.zeros(len(c), int)
    def put(m, v): q[m & (q == 0)] = v
    if k.startswith(('taxi', 'louage', 'moped')):
        put((s > 228) & (r > b * 1.04) & (g > b) & (g > r * .8), HEAD); put((s > 226) & (s < 234) & (r > g * 1.35) & (g > b * 1.9), -1); put((s > 225) & (g < r * .45), TAIL); put((s > 236) & (b > r) & (mx < 110), GLASS); put((s > 236) & (b > r), CHROME)
        if k.startswith('louage'): put(abs(s - 219) < 2, PAINT); put((s > 190) & (r > g * 1.8), PAINT); put((e['pos'][:, 1] > 1.71) & (s < 200) & (mx > 45), LEATHER)
        put((s > 205) & grey, CHROME); put((s > 190) & ~grey, PAINT); put((s > 50) & (s < 140) & ((r > g * 1.3) | (b > r * 1.25)), LEATHER)
    if k.startswith(('tyre', 'wire')): put((s < 70) & (mx < 90), RUBBER); put((s > 190) & grey, CHROME)
    if k.startswith('rugf'): put(s >= 0, RUG)
    if k.startswith('deck'): put(s >= 0, WOOD)
    if k.startswith('boatT'): put(s < 200, PLANK)
    if k.startswith(('column', 'capital')): put(mx - mn < 50, MARBLE)
    if k.startswith(('jar', 'amphora')): put(s < 200, CLAY)
    if k.startswith(('crate', 'barrel')): put((r > b * 1.25) & (s < 190), WOOD); put(grey & (s > 190), CHROME)
    if k.startswith('chariot'): put((r > 110) & (g > r * .55) & (b < g * .75), CHROME); put((r > g * 2), PAINT); put(s >= 0, WOOD)
    e['nor'][:, 3] = np.where(q != 0, q, np.where(e['nor'][:, 3] < -94, 0, e['nor'][:, 3])).astype(np.int8); n, m = np.unique(q, return_counts=True); print(k, {int(a): int(b) for a, b in zip(n, m)})
def weld(p): _, w = np.unique(np.round(p, 4), axis=0, return_inverse=True); return w.ravel()
def comps(e):
    w = weld(e['pos']); t = w[e['idx']].reshape(-1, 3); n = w.max() + 1; a = np.r_[t[:, 0], t[:, 1]]; b = np.r_[t[:, 1], t[:, 2]]; return connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), False)[1][w]
def take(e, v):
    """part of a mesh: the vertices marked in v"""
    t = e['idx'].reshape(-1, 3); t = t[v[t[:, 0]]]; m = np.cumsum(v) - 1; return dict(pos=e['pos'][v].copy(), nor=e['nor'][v].copy(), col=e['col'][v].copy(), idx=m[t].ravel().astype(np.uint32), p=[0, 0, 0])
def split(K, k, f, dx=0):
    e = K[k]; l = comps(e); v = np.zeros(len(e['pos']), bool)
    for i in range(l.max() + 1):
        s = l == i; a, b = e['pos'][s].min(0), e['pos'][s].max(0)
        if f(a, b): v |= s
    o = take(e, v); o['pos'][:, 0] += dx; K[k] = take(e, ~v); return o
def smooth(e, v):
    """round shading over the marked vertices, except across real corners"""
    w = weld(e['pos']); n = e['nor'][:, :3].astype(float); ix = np.where(v)[0]; o = np.argsort(w[ix]); ix = ix[o]; cut = np.split(ix, np.where(np.diff(w[ix]))[0] + 1)
    for g in cut:
        u = n[g] / np.maximum(1e-6, np.linalg.norm(n[g], axis=1))[:, None]; m = (u @ u.T > .35).astype(float) @ u; e['nor'][g, :3] = np.clip(m / np.maximum(1e-6, np.linalg.norm(m, axis=1))[:, None] * 127, -127, 127)
def small(e, c): a = {**e, 'rig': np.zeros((len(e['pos']), 4), np.uint8), 'b': [], 'y': []}; a = thin(a, c); [a.pop(q) for q in ('rig', 'b', 'y')]; return a
K = load(K0)
def drop(k):
    """thin dark strips that stood for panel gaps, and slabs that stood for windows: the shader draws them now"""
    e = K[k]; l = comps(e); v = np.ones(len(e['pos']), bool)
    for i in range(l.max() + 1):
        s = l == i; d = np.sort(np.ptp(e['pos'][s], 0)); c = e['col'][s][0].astype(int)
        if s.sum() < 40 and d[1] < .0145 and d[2] > .2 and c[:3].max() < 60 or k == 'louage' and c[3] > 236 and c[2] > c[0] and c[:3].max() < 110 and d[2] > .3: v &= ~s
    print(k, 'dropped', (~v).sum()); K[k] = take(e, v)
for k in ('taxi', 'louage'): drop(k)
def forward():
    """the headlamps of the taxi sat too deep in the wings"""
    e = K['taxi']; l = comps(e)
    for i in range(l.max() + 1):
        s = l == i; a, b = e['pos'][s].min(0), e['pos'][s].max(0)
        if b[2] < -1.35 and .17 < abs(a[0] + b[0]) / 2 < .42 and .40 < a[1] and b[1] < .66 and b[0] - a[0] < .25: 
            e['pos'][s] += [0, .012, -.045]; t = e['idx'].reshape(-1, 3); q = s[t[:, 0]]; p = e['pos'][t[q]]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); o = (n * (p.mean(1) - (a + b) / 2 - [0, .012, -.045])).sum(); m = (e['nor'][s, 2].astype(float)).sum(); print('lamp', round(float(o), 6), m)
            if o < 0: t[q] = t[q][:, ::-1]
            if m > 0: e['nor'][s, :3] *= -1
forward()
for k in list(K): (not k.endswith('_lo')) and sort(k, K[k])
for k, q in (('taxi', CAR), ('louage', VAN)): z = K[k]['nor'][:, 3]; z[z == PAINT] = q
v = K['louage']['nor'][:, 3] == LEATHER; smooth(K['louage'], v & (K['louage']['pos'][:, 1] > 1.71))
near = lambda x0, y0, z0, x1, y1, z1: lambda a, b: a[0] > x0 and a[1] > y0 and a[2] > z0 and b[0] < x1 and b[1] < y1 and b[2] < z1
K['taxi_w'] = split(K, 'taxi', near(-.2, .60, -.50, .2, 1.02, .04), -.27); K['louage_w'] = split(K, 'louage', near(-.2, .82, -.66, .2, 1.20, -.12), -.30)
K['moped_w'] = split(K, 'moped', lambda a, b: (a[2] + b[2]) / 2 < -.33)
for k in ('taxi_w', 'louage_w', 'moped_w'): print(k, len(K[k]['idx']) // 3, K[k]['pos'].min(0).round(2), K[k]['pos'].max(0).round(2))
for k, c in (('taxi', .060), ('louage', .068), ('moped', .045), ('moped_w', .045), ('wire', .035), ('tyre', .045)): K[k + '_lo'] = small(K[k], c); print(k, len(K[k + '_lo']['idx']) // 3)
save(W + '/karts.bin', K)
def snap(e, h):
    """a broken shaft ends in one slanting, slightly rough face, not in a crown of spikes"""
    p = e['pos']; q = p[:, 1] > h - .42; x, z = p[q, 0], p[q, 2]; a = np.arctan2(z, x); r = np.hypot(x, z); p[q, 1] = h + .30 * x + .14 * z + r * (.10 * np.sin(a * 3 + 1) + .07 * np.sin(a * 7)) + .03; n = np.array([-.30, 1, -.14]); n = n / np.linalg.norm(n) * 120; t = e['idx'].reshape(-1, 3); c = t[q_all(p, t, h)]; e['nor'][np.unique(c), :3] = n
def q_all(p, t, h): u = p[t]; return (u[:, :, 1].min(1) > h - .45)
for f, ks in (('props', [k + l for k in ('deck', 'boatT', 'column', 'columnM', 'columnB', 'columnS', 'capital', 'jars', 'jarbig', 'amphora', 'crate', 'barrel') for l in ('', '_lo')]), ('life', ('chariot', 'chariot_lo'))):
    D = load(f'{W}/{f}.bin'); [sort(k, D[k]) for k in ks if k in D]; [snap(D[k], h) for k, h in (('columnB', 3.4), ('columnB_lo', 3.4), ('columnM', 6.0), ('columnM_lo', 6.0)) if k in D]; save(f'{W}/{f}.bin', D)
