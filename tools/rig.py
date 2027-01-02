"""Gives every character a skeleton: two bones and a weight for each vertex, worked out from the distance to the bones a part may follow.
usage: bl/bin/python rig.py <www folder> <folder with rebuilt parts (*.bin and *.bin.json)>
Rewrites props.bin, life.bin and cast.bin. Coordinates below are Blender's (x right, y forward, z up); the files hold x, z, -y."""
import sys, json, glob, os, math, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
W, RB = sys.argv[1:3]; g = lambda p: np.array([p[0], p[2], -p[1]], float)
def load(f):
    b = open(f, 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); d = b[4 + n:]; o = {}
    for k, v in h.items():
        a, q = v['o'], v['v']; e = dict(pos=np.frombuffer(d, '<f4', q * 3, a).reshape(-1, 3).copy(), nor=np.frombuffer(d, 'i1', q * 4, a + q * 12).reshape(-1, 4).copy(), col=np.frombuffer(d, 'u1', q * 4, a + q * 16).reshape(-1, 4).copy(), idx=np.frombuffer(d, '<u4', v['i'], a + q * 20).copy(), p=v['p'])
        if 'b' in v: e['b'] = v['b']; e['y'] = v.get('y', []); e['rig'] = np.frombuffer(d, 'u1', q * 4, a + q * 20 + v['i'] * 4).reshape(-1, 4).copy()
        o[k] = e
    return o
def save(f, o):
    hd, bl, off = {}, [], 0
    for k, e in o.items():
        a = e['pos'].astype('<f4').tobytes() + e['nor'].tobytes() + e['col'].tobytes() + e['idx'].astype('<u4').tobytes(); hd[k] = dict(o=off, v=len(e['pos']), i=len(e['idx']), p=e['p'])
        if 'rig' in e: a += e['rig'].tobytes(); hd[k]['b'] = e['b']; hd[k]['y'] = e.get('y', [])
        off += len(a); bl.append(a)
    j = json.dumps(hd, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(f, 'wb').write(len(j).to_bytes(4, 'little') + j + b''.join(bl)); print(os.path.basename(f), len(hd), 'parts', off)
def hair(e, rig, k=1, tip=1):
    """length of the coat: long on neck and body, short on muzzle, ears, hands and around the eyes"""
    kd = e['nor'][:, 3]; n = np.array(rig.n); L = np.where((kd >= 20) & (kd <= 40), k, 0.); m = np.where(e['rig'][:, 2] > 127, e['rig'][:, 0], e['rig'][:, 1]); nm = n[m]; s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    for q, f in (('ear', .30), ('ha', .25), ('ft', .25), ('eye', 0), ('lid', 0)): L = np.where(np.char.startswith(nm, q), L * f, L)
    hd = nm == 'head'; E_ = [b[2] for b in rig.b if b[0].startswith('eye')]
    if E_: z = E_[0][2]; L = np.where(hd, L * (.10 + .90 * s(-.02, .13, e['pos'][:, 2] - z)), L); d = np.min([np.linalg.norm(e['pos'] - c, axis=1) for c in E_], 0); L *= .1 + .9 * s(.05, .12, d)
    e['rig'][:, 3] = np.round(np.clip(L, 0, 1) * 255)
def segd(v, a, b): a, b = g(a), g(b); ab = b - a; t = np.clip((v - a) @ ab / max(1e-9, ab @ ab), 0, 1); return np.linalg.norm(v - a - t[:, None] * ab, axis=1)
def weigh(v, segs, pw=5):
    """segs: [(bone, a, b[, radius])] → i0, i1, w0"""
    B = sorted({s[0] for s in segs}); D = np.full((len(v), len(B)), 9.)
    for s in segs: k = B.index(s[0]); D[:, k] = np.minimum(D[:, k], np.maximum(segd(v, s[1], s[2]) - (s[3] if len(s) > 3 else 0), 0))
    w = 1 / (D + .006) ** pw; B = np.array(B)
    if len(B) == 1: return np.stack([np.full(len(v), B[0]), np.full(len(v), B[0]), np.full(len(v), 255)], 1)
    q = np.argsort(-w, 1)[:, :2]; a, b = np.take_along_axis(w, q, 1).T; return np.stack([B[q[:, 0]], B[q[:, 1]], np.round(255 * a / (a + b))], 1)
class Rig:
    def __init__(s, bones): s.n = [b[0] for b in bones]; s.b = [[b[0], s.n.index(b[1]) if b[1] else -1, [round(float(x), 4) for x in g(b[2])]] for b in bones]
    def i(s, k): return s.n.index(k)
    def run(s, e, parts, spec, eyes=()):
        """spec: part → segments, or the name of the garment it is sewn to"""
        R = np.zeros((len(e['pos']), 4), np.uint8); o = 0
        at = {}
        for k, n in parts: at[k] = slice(o, o + n); o += n
        for k, n in sorted(parts, key=lambda q: isinstance(spec.get(q[0]), str)): sg = spec[k]; V = e['pos'][at[k]]; R[at[k], :3] = R[at[sg], :3][cKDTree(e['pos'][at[sg]]).query(V)[1]] if isinstance(sg, str) else weigh(V, [(s.i(q[0]), *q[1:]) for q in sg])
        assert o == len(R), (o, len(R)); gl = e['col'][:, 3]; e['y'] = []
        for (c, r, d, up, low), sd in zip(eyes, 'LR'):
            dist = np.linalg.norm(e['pos'] - g(c), axis=1); ball = (dist < 1.05 * r) & (gl >= 225) & (gl != 242); R[ball] = [s.i('eye' + sd)] * 2 + [255, 0]
            lid = np.where((dist < 1.35 * r) & (gl == 76))[0]; m = np.isin(e['idx'].reshape(-1, 3), lid).all(1); t = e['idx'].reshape(-1, 3)[m]; n = len(e['pos']); _, l = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)), False)
            if len(lid): up_ = lid[l[lid] == l[lid[0]]]; R[up_] = [s.i('lid' + sd)] * 2 + [255, 0]; R[(dist < 1.32 * r) & (gl == 128)] = [s.i('lid' + sd)] * 2 + [255, 0]
            z = np.array(d, float); z /= np.linalg.norm(z); x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); e['y'].append([[round(float(q), 4) for q in g(x)], [round(float(q), 4) for q in g(z)], up, low]); print('   eye', sd, int(ball.sum()), 'ball', len(up_), 'of', len(lid), 'lid')
        e['rig'] = R; e['b'] = s.b; return e
def thin(e, c):
    """a light copy for the distance and for shadows: vertices gathered on a grid; each colour keeps its own vertex, so that nothing smears"""
    g = np.round(e['pos'] / c).astype(int); _, f0, i0 = np.unique(g, axis=0, return_index=True, return_inverse=True); i0 = i0.ravel(); hue = np.round(e['col'][:, :4].astype(float) / 85).astype(int)
    k = np.concatenate([i0[:, None], hue, e['nor'][:, 3:4].astype(int)], 1); _, f, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); a = i0[e['idx']].reshape(-1, 3); t = inv[e['idx']].reshape(-1, 3); t = t[(a[:, 0] != a[:, 1]) & (a[:, 1] != a[:, 2]) & (a[:, 0] != a[:, 2])]
    o = {q: e[q][f].copy() for q in ('pos', 'nor', 'col', 'rig')}; o['pos'] = e['pos'][f0[i0[f]]]; return {**o, 'idx': t.ravel().astype(np.uint32), 'p': e['p'], 'b': e['b'], 'y': e['y']}
def follow(lo, e): lo['rig'] = e['rig'][cKDTree(e['pos']).query(lo['pos'])[1]]; lo['b'], lo['y'] = e['b'], e['y']
new, side = {}, {}
for f in glob.glob(RB + '/*.bin'): new.update(load(f)); os.path.exists(f + '.json') and side.update(json.load(open(f + '.json')))
props, life, cast = (load(f'{W}/{k}.bin') for k in ('props', 'life', 'cast'))
# ---------------------------------------------------------------- the fox: one skin over the whole body
EYE = lambda ey, par='head': [(k + s, par, ey[i][0]) for k in ('eye', 'lid') for i, s in enumerate('LR')]
def merge(keys):
    o = {q: [] for q in ('pos', 'nor', 'col', 'idx')}; n = 0; parts = []
    for k in keys: e = new[k]; o['pos'].append(e['pos'] + np.array(e['p'], np.float32)); o['nor'].append(e['nor']); o['col'].append(e['col']); o['idx'].append(e['idx'] + n); n += len(e['pos']); parts.append((k, len(e['pos'])))
    return {**{q: np.concatenate(v) for q, v in o.items()}, 'p': [0, 0, 0]}, parts
if 'torso' in new:
    ey = side['head']['eyes']; two = lambda k, par, f: [(k + s, par + s if par.islower() and len(par) == 2 else par, f(e)) for s, e in (('L', -1), ('R', 1))]
    F = Rig([('hip', None, (0, 0, .42)), ('chest', 'hip', (0, 0, .53)), ('head', 'chest', (0, 0, .82))] + [('ear' + s, 'head', (e * .158, -.01, 1.19)) for s, e in (('L', -1), ('R', 1))] + EYE(ey)
        + two('ua', 'chest', lambda e: (e * .135, 0, .70)) + two('fa', 'ua', lambda e: (e * .245, 0, .684)) + two('ha', 'fa', lambda e: (e * .352, 0, .675)) + two('th', 'hip', lambda e: (e * .082, 0, .42)) + two('sh', 'th', lambda e: (e * .085, .012, .235)) + two('ft', 'sh', lambda e: (e * .085, -.004, .085)) + [('tail', 'hip', (0, -.12, .45))])
    sp = {'torso': [('hip', (0, 0, .36), (0, 0, .50)), ('chest', (0, 0, .58), (0, 0, .74))], 'pack': [('chest', (0, 0, .6), (0, 0, .7))], 'chechia': [('head', (0, 0, .9), (0, 0, 1))], 'head': [('head', (0, -.02, .9), (0, .0, 1.10), .14), ('head', (0, .1, 1), (0, .34, .97))] + [('ear' + s, (e * .175, -.018, 1.27), (e * .212, -.018, 1.41)) for s, e in (('L', -1), ('R', 1))]}
    for s, e in (('L', -1), ('R', 1)): sp['arm' + s] = [('ua' + s, (e * .1, 0, .70), (e * .235, 0, .685)), ('fa' + s, (e * .255, 0, .684), (e * .345, 0, .676)), ('ha' + s, (e * .365, 0, .672), (e * .47, 0, .664))]; sp['leg' + s] = [('th' + s, (e * .08, 0, .46), (e * .085, 0, .25)), ('sh' + s, (e * .085, 0, .22), (e * .085, 0, .11)), ('ft' + s, (e * .085, 0, .07), (e * .085, .12, .05))]
    e, parts = merge(['torso', 'pack', 'armL', 'armR', 'legL', 'legR', 'head', 'chechia']); props['fox'] = F.run(e, parts, sp, ey); hair(e, F, .75); e['b'][0].append(parts); props['fox_lo'] = thin(props['fox'], .030); t = props['tail'] = new['tail']; u = np.clip(t['pos'][:, 2] / .5, 0, 1); t['rig'] = np.stack([u * 0, u * 0, u * 0 + 255, (90 + 130 * u) * np.clip((t['pos'][:, 2].max() - t['pos'][:, 2]) / .14, .22, 1)], 1).astype(np.uint8); t['b'] = [['root', -1, [0, 0, 0]]]; print('fox', len(e['idx']) // 3, 'shadow', len(props['fox_lo']['idx']) // 3)
    for k in ('torso', 'pack', 'armL', 'armR', 'legL', 'legR', 'head'): props.pop(k, None)
# ---------------------------------------------------------------- rivals
def Q3(e): # Euler x only
    c, s = math.cos(e), math.sin(e); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
SD = (('L', -1), ('R', 1))
def rival(k, H, hk, hr, joints, spec, ears=None, arm=None, extra=()):
    """H, hk, hr: place, size and tilt of the head; ears: (root, tip) in head space; arm: shoulder, elbow, wrist, tip"""
    if k not in new: return
    hp = lambda c: tuple(np.array(H) + Q3(hr) @ (np.array(c, float) * hk)); ey = side[k]['eyes']; bones = list(joints) + EYE(ey); sp = {q: v if isinstance(v, str) else list(v) for q, v in spec.items()}
    M = lambda e, p: (e * p[0], *p[1:])
    if ears: bones += [('ear' + s, 'head', hp(M(e, ears[0]))) for s, e in SD]; es = [('ear' + s, hp(M(e, ears[1])), hp(M(e, ears[2]))) for s, e in SD]
    else: es = []
    for q in [q for q in sp if not isinstance(sp[q], str)]: sp[q] += es if any(a[0] == 'head' for a in sp[q]) and ears and q.endswith('h') else []
    if arm:
        sh, el, wr, tip = arm
        bones += [(a + s, b + s if len(b) == 2 else b, M(e, p)) for a, b, p in (('ua', 'chest', sh), ('fa', 'ua', el), ('ha', 'fa', wr)) for s, e in SD]
        m = lambda a, b, t: tuple(np.array(a) * (1 - t) + np.array(b) * t); as_ = [x for s, e in SD for x in (('ua' + s, M(e, m(sh, el, .25)), M(e, m(sh, el, .9))), ('fa' + s, M(e, m(el, wr, .1)), M(e, m(el, wr, .85))), ('ha' + s, M(e, m(wr, tip, .2)), M(e, tip)))]
        for q in spec['arms']: sp[q] += as_
    sp.pop('arms', None); bones += list(extra); r = Rig(bones); assert len(bones) <= 24, len(bones); e = new[k]; r.run(e, side[k]['parts'], sp, ey); hair(e, r, dict(fennec=.70, jmal=.42, boar=.95, catd=.62).get(k, 0)); cast[k] = e; cast[k + '_lo'] = lo = thin(e, .044); print(k, len(bones), 'bones', len(e['idx']) // 3, len(lo['idx']) // 3)
S_ = lambda b, a, c, r=0: (b, a, c, r)
rival('fennec', (0, .115, .79), .98, -.05, [('root', None, (0, 0, .05)), ('chest', 'root', (0, 0, .20)), ('head', 'chest', (0, .10, .62)), ('sc', 'chest', (-.06, .20, .55)), ('t1', 'root', (0, -.16, .05)), ('t2', 't1', (0, -.37, .11))],
    dict(fh=[S_('head', (0, 0, .78), (0, .2, .74), .1), S_('head', (0, 0, .9), (0, 0, .9), .09)], fx=[S_('head', (0, .1, .8), (0, .2, .8))], fb=[S_('root', (-.17, .3, -.28), (.17, .3, -.28)), S_('root', (-.16, .1, -.3), (.16, .1, -.1)), S_('chest', (0, .09, .55), (0, .1, .64), .06), S_('head', (0, .11, .72), (0, .11, .74), .06), S_('t1', (0, -.17, .04), (0, -.34, .08)), S_('t2', (0, -.42, .18), (.02, -.42, .44))],
        fj=[S_('root', (0, -.02, .0), (0, -.02, .10), .08), S_('chest', (0, .02, .30), (0, .07, .50), .09), S_('chest', (-.10, .075, .525), (.10, .075, .525), .03)], fj2='fj', ft=[S_('root', (0, 0, 0), (0, .3, 0))], fs=[S_('chest', (-.1, .08, .55), (.1, .08, .55), .03), S_('head', (-.1, .08, .67), (.1, .08, .67)), S_('sc', (-.06, .21, .50), (-.06, .21, .32))], arms=['fj', 'fb']),
    ((.145, -.04, .17), (.20, -.04, .28), (.325, -.045, .59)), ((.145, .09, .50), (.235, .235, .36), (.247, .43, .360), (.246, .53, .34)))
ne = [(0, .10, .36), (0, .26, .50), (0, .24, .70), (0, .12, .88), (0, .08, 1.04), (0, .13, 1.19)]
rival('flamingo', (0, .145, 1.20), .95, -.10, [('root', None, (0, 0, .05)), ('chest', 'root', (0, 0, .20)), ('n1', 'chest', (0, .14, .40)), ('n2', 'n1', (0, .25, .66)), ('n3', 'n2', (0, .11, .90)), ('head', 'n3', (0, .09, 1.14)), ('sc', 'chest', (.05, .33, .48))],
    dict(lh=[S_('head', (0, 0, 1.2), (0, .3, 1.15))], lx=[S_('head', (0, 0, 1.2), (0, .3, 1.15))], lb=[S_('root', (0, -.1, .05), (0, 0, .10), .1), S_('chest', (0, 0, .28), (0, .05, .30), .1), S_('n1', (0, .22, .46), (0, .255, .60)), S_('n2', (0, .22, .74), (0, .14, .84)), S_('n3', (0, .10, .94), (0, .08, 1.06)), S_('head', (0, .12, 1.17), (0, .14, 1.2))], lw=[S_('chest', (-.10, 0, .36), (.10, 0, .36), .05)], ls=[S_('chest', (-.05, .22, .47), (.05, .22, .47), .03), S_('n1', (-.05, .25, .57), (.05, .25, .57)), S_('sc', (.05, .34, .42), (.05, .34, .25))], arms=['lw']),
    None, ((.13, .05, .41), (.265, .17, .345), (.185, .36, .345), (.165, .45, .33)))
rival('jmal', (0, .245, 1.115), 1.08, -.06, [('root', None, (0, 0, .05)), ('chest', 'root', (0, 0, .20)), ('n1', 'chest', (0, .12, .56)), ('n2', 'n1', (0, .17, .80)), ('head', 'n2', (0, .22, 1.06)), ('sc', 'chest', (.08, .25, .50))],
    dict(jh=[S_('head', (0, .2, 1.13), (0, .5, 1.05), .05)], jx=[S_('head', (0, .2, 1.1), (0, .5, 1.2))], jn=[S_('chest', (0, .06, .44), (0, .1, .52), .05), S_('n1', (0, .16, .62), (0, .172, .74)), S_('n2', (0, .175, .86), (0, .19, .98)), S_('head', (0, .22, 1.1), (0, .24, 1.15), .03)], jj=[S_('root', (0, 0, .02), (0, 0, .10), .1), S_('chest', (0, .01, .30), (0, .02, .46), .11), S_('chest', (-.13, .02, .5), (.13, .02, .5), .03)], jb='jj', js=[S_('chest', (-.1, .1, .52), (.1, .1, .52), .03), S_('n1', (-.1, .1, .63), (.1, .1, .63)), S_('sc', (.08, .26, .45), (.08, .26, .26))], arms=['jj', 'jn']),
    ((.075, -.06, .07), (.11, -.07, .09), (.16, -.09, .13)), ((.175, .02, .49), (.275, .09, .33), (.17, .385, .330), (.15, .47, .34)))
if 'octopus' in new:
    T_ = []
    for k in range(8):
        a = .3927 + k * .7854; ca, sa = math.cos(a), math.sin(a); t = .6 if k % 2 else -.5; e = -1 if k in (2, 3) else 1
        T_.append([(ca * .16, .03 + sa * .16, .27), (e * .20, .31, .22), (e * .30, .43, .33), (e * .27, .47, .50), (e * .17, .45, .55), (e * .15, .40, .48)] if k in (1, 2) else [(ca * .17, .03 + sa * .17, .26), (e * .33, .15, .20), (e * .44, .16, .36), (e * .47, .10, .54), (e * .40, .07, .64), (e * .33, .08, .60)] if k in (0, 3) else [(ca * .16, .03 + sa * .16, .25), (ca * .28, .03 + sa * .28, .13), (ca * .42, .03 + sa * .40, .055), (ca * .50 - sa * t * .12, .03 + sa * .47 + ca * t * .12, .06), (ca * .47 - sa * t * .24, .03 + sa * .44 + ca * t * .24, .09), (ca * .39 - sa * t * .25, .03 + sa * .36 + ca * t * .25, .13)])
    sg = [S_('root', (0, .03, .24), (0, .03, .30), .11), S_('head', (0, -.03, .58), (0, -.18, .88), .13)] + [x for k, q in enumerate(T_) for x in (S_('a%d' % k, q[0], q[1], .03), S_('a%d' % k, q[1], q[2], .03), S_('b%d' % k, q[3], q[4], .03), S_('b%d' % k, q[4], q[5], .03))]
    rival('octopus', (0, 0, 0), 1, 0, [('root', None, (0, .03, .2)), ('head', 'root', (0, .03, .42))] + [('a%d' % k, 'root', q[0]) for k, q in enumerate(T_)] + [('b%d' % k, 'a%d' % k, q[2]) for k, q in enumerate(T_)], dict(oh=sg, ox=[S_('head', (0, 0, .6), (0, -.2, 1.05), .15)] + sg[2:]))
legs = lambda fy: [(a + s, b + s if len(b) == 2 else b, p(e, .16 * e * -1)) for a, b, p in (('th', 'root', lambda e, f: (e * .135, .03, .27)), ('sh', 'th', lambda e, f: (e * .215, .09 + f * .7, .17)), ('ft', 'sh', lambda e, f: (e * .165, f, .07))) for s, e in SD]
lsg = [x for s, e in SD for f in [.16 * e * -1] for x in (S_('th' + s, (e * .145, .035, .26), (e * .20, .08 + f * .6, .19), .03), S_('sh' + s, (e * .212, .085 + f * .75, .155), (e * .18, f * .9 + .02, .10), .03), S_('ft' + s, (e * .17, f - .02, .03), (e * .17, f + .12, .03), .02))]
tsh = lambda e: [(.20, .08, .68), (.36, .16, .60), (.49, .195, .665), (.60, .24, .74)] if e > 0 else [(-.20, .08, .68), (-.35, .18, .57), (-.46, .26, .545), (-.55, .33, .52)]
if 'turtle' in new:
    ab = [(a + s, b + s if len(b) == 2 else b, tsh(e)[i]) for i, (a, b) in enumerate((('ua', 'root'), ('fa', 'ua'), ('ha', 'fa'))) for s, e in SD]; as_ = [x for s, e in SD for t in [tsh(e)] for x in (S_('ua' + s, t[0], t[1], .03), S_('fa' + s, t[1], t[2], .03), S_('ha' + s, t[2], t[3], .02))]; rt = [S_('root', (0, 0, .4), (0, .03, .62), .14), S_('root', (-.15, 0, .30), (.15, 0, .30), .04), S_('root', (0, -.2, .17), (0, -.34, .1))]
    rival('turtle', (0, .205, .965), 1, -.05, [('root', None, (0, .03, .27)), ('n1', 'root', (0, .07, .78)), ('head', 'n1', (0, .17, .92)), ('sc', 'root', (-.05, .25, .76))] + ab + legs(0), dict(tc=[rt[0]], tp=[rt[0]], th=[S_('head', (0, .2, .97), (0, .4, .9))], tl=rt + as_ + lsg + [S_('n1', (0, .1, .82), (0, .15, .87), .03), S_('head', (0, .2, .95), (0, .2, .97), .03)], tx=[S_('head', (0, .2, 1), (0, .3, .95), .06)] + [q for q in lsg if q[0][:2] == 'ft'], ts=[S_('root', (-.08, .1, .76), (.08, .1, .76), .03), S_('head', (-.08, .15, .88), (.08, .15, .88)), S_('sc', (-.05, .26, .70), (-.05, .26, .50))]))
rival('boar', (0, .165, 1.05), 1, -.12, [('root', None, (0, 0, .28)), ('chest', 'root', (0, 0, .42)), ('head', 'chest', (0, .08, .90)), ('sc', 'chest', (-.08, .22, .84))],
    dict(bh=[S_('head', (0, 0, 1.05), (0, .5, .95), .1)], bx=[S_('head', (0, 0, 1.05), (0, .5, .95))], bm=[S_('chest', (0, -.25, .60), (0, -.24, .80), .05), S_('head', (0, -.1, 1.05), (0, -.05, 1.25), .1)], bl=[S_('root', (-.13, 0, .03), (.13, 0, .03)), S_('root', (-.13, 0, .3), (.13, 0, .3)), S_('chest', (0, .03, .78), (0, .05, .86), .08), S_('head', (0, .1, .98), (0, .1, 1), .08)], bk=[S_('root', (0, 0, .20), (0, 0, .34), .12), S_('chest', (0, 0, .54), (0, 0, .78), .13), S_('chest', (-.15, 0, .8), (.15, 0, .8), .04)], bb='bk', bs=[S_('chest', (-.1, .06, .84), (.1, .06, .84), .03), S_('head', (-.1, .08, .96), (.1, .08, .96)), S_('sc', (-.08, .23, .78), (-.08, .23, .58))], arms=['bk', 'bl']),
    ((.11, -.04, .12), (.145, -.06, .17), (.18, -.07, .30)), ((.20, .0, .79), (.30, .09, .64), (.15, .41, .675), (.10, .52, .70)))
rival('catd', (0, .055, .755), 1, -.03, [('root', None, (0, 0, .05)), ('chest', 'root', (0, 0, .20)), ('head', 'chest', (0, .03, .64)), ('t1', 'root', (0, -.15, .06)), ('t2', 't1', (.32, -.20, .10)), ('t3', 't2', (.38, -.08, .25))],
    dict(ch=[S_('head', (0, .03, .74), (0, .12, .70), .1)], cx=[S_('head', (0, 0, .7), (0, .2, .8))], cl=[S_('root', (-.09, .33, .04), (.09, .33, .04), .03), S_('chest', (0, .03, .48), (0, .04, .58), .07), S_('head', (0, .05, .68), (0, .05, .7), .07), S_('t1', (.05, -.19, .05), (.27, -.25, .07)), S_('t2', (.345, -.17, .13), (.375, -.11, .2)), S_('t3', (.375, -.07, .27), (.27, -.06, .42))], cs=[S_('root', (0, .1, .05), (0, .2, .05))], cw=[S_('chest', (-.1, 0, .5), (.1, 0, .5), .04)], cf=[S_('root', (0, 0, .02), (0, 0, .11), .1), S_('chest', (0, 0, .30), (0, 0, .48), .1)], cb='cf', arms=['cl', 'cw']),
    ((.095, -.02, .10), (.125, -.03, .15), (.15, -.035, .235)), ((.125, .01, .50), (.222, .15, .28), (.185, .325, .165), (.18, .42, .12)))
# ---------------------------------------------------------------- horses and camel
if 'horses' in new:
    b = [('root', None, (0, .12, 1.3))]; sp = {}
    for n, x, in (('D', -.36), ('P', .36)):
        b += [('bo' + n, 'root', (x, 1.5, 1.1)), ('ne' + n, 'bo' + n, (x, 2.0, 1.36)), ('he' + n, 'ne' + n, (x, 2.47, 1.95)), ('ta' + n, 'bo' + n, (x, .72, 1.38))]; B = [S_('bo' + n, (x, 1.0, 1.24), (x, 1.96, 1.24), .17), S_('ne' + n, (x, 2.16, 1.52), (x, 2.38, 1.80), .09), S_('he' + n, (x, 2.52, 1.98), (x, 2.78, 1.70), .05)]
        sp['h' + n] = B; sp['m' + n] = B[1:] + [S_('bo' + n, (x, 1.9, 1.4), (x, 2.0, 1.45)), S_('bo' + n, (x, .8, 1.38), (x, .78, 1.38)), S_('ta' + n, (x, .58, 1.3), (x, .47, .8))]; sp['e' + n] = [B[2]]; sp.setdefault('hh', []).extend([(q[0], *q[1:3], q[3] * 1.1) for q in B] + [S_('he' + n, (x, 2.49, 2.1), (x, 2.3, 2.3), .05), S_('root', (x * .28, .7, 1.52), (x * .22, .12, 1.34), .02)])
    r = Rig(b); e = new['horses']; r.run(e, side['horses']['parts'], sp); follow(new['horses_lo'], e); life['horses'], life['horses_lo'] = e, new['horses_lo']
    for k in ('legD', 'legP'): L = Rig([('up', None, (0, 0, .06)), ('lo', 'up', (0, .018, -.475)), ('ho', 'lo', (0, -.004, -.80))]); e = new[k]; L.run(e, [(k, len(e['pos']))], {k: [S_('up', (0, 0, .05), (0, .012, -.42), .03), S_('lo', (0, .01, -.53), (0, 0, -.75)), S_('ho', (0, .01, -.83), (0, .05, -.95))]}); follow(new[k + '_lo'], e); life[k], life[k + '_lo'] = e, new[k + '_lo']
if 'camel' in new:
    b = [('root', None, (0, 0, 1.4)), ('n1', 'root', (0, .80, 1.45)), ('n2', 'n1', (0, 1.34, 1.48)), ('head', 'n2', (0, 1.80, 2.34)), ('tail', 'root', (0, -.86, 1.56))] + EYE(side['camel']['eyes'])[2:]; b += EYE(side['camel']['eyes'])[:2]; sg = [S_('root', (0, .5, 1.52), (0, -.6, 1.52), .22), S_('root', (0, -.1, 1.9), (0, -.1, 2.0), .2), S_('n1', (0, .95, 1.39), (0, 1.25, 1.42), .12), S_('n2', (0, 1.45, 1.6), (0, 1.70, 2.05), .08), S_('head', (0, 1.85, 2.42), (0, 2.18, 2.33), .06), S_('tail', (0, -.92, 1.48), (0, -.92, 1.0))]
    for s, e in SD:
        for q, j in (('f', [(e * .175, .60, 1.26), (e * .185, .622, .635), (e * .187, .60, .14)]), ('h', [(e * .180, -.60, 1.26), (e * .188, -.665, .650), (e * .188, -.612, .14)])):
            b += [(q + 'u' + s, 'root', j[0]), (q + 'l' + s, q + 'u' + s, j[1]), (q + 'o' + s, q + 'l' + s, j[2])]; sg += [S_(q + 'u' + s, (j[0][0], j[0][1], 1.14), (j[1][0], j[1][1], .72), .07), S_(q + 'l' + s, (j[1][0], j[1][1], .57), (j[2][0], j[2][1], .2), .02), S_(q + 'o' + s, (j[2][0], j[2][1] - .03, .05), (j[2][0], j[2][1] + .12, .05), .03)]
    r = Rig(b); e = new['camel']; r.run(e, side['camel']['parts'], dict(c1=sg, c2=[sg[4]]), side['camel']['eyes']); props['camel'] = e; s = props['saddle']; s['rig'] = np.zeros((len(s['pos']), 4), np.uint8); s['rig'][:, :3] = weigh(s['pos'], [(r.i(q[0]), *q[1:]) for q in sg[:5]]); s['b'], s['y'] = r.b, []; props['camel_lo'] = thin(e, .045); props['saddle_lo'] = thin(s, .05); print('camel', len(b), 'bones', len(e['idx']) // 3, len(props['camel_lo']['idx']) // 3, len(props['saddle_lo']['idx']) // 3)
for k in ('man', 'man2', 'woman', 'woman2', 'kid', 'kid2', 'elder', 'nomad'):
    a = {**life[k], 'rig': np.zeros((len(life[k]['pos']), 4), np.uint8), 'b': [], 'y': []}; lo = thin(a, .058); [lo.pop(q) for q in ('rig', 'b', 'y')]; life[k + '_lo'] = lo; print(k, len(lo['idx']) // 3)
for k in list(life):
    if k.startswith('arm') and not k.endswith('_lo'): a = {**life[k], 'rig': np.zeros((len(life[k]['pos']), 4), np.uint8), 'b': [], 'y': []}; lo = thin(a, .026); [lo.pop(q) for q in ('rig', 'b', 'y')]; life[k + '_lo'] = lo
save(W + '/props.bin', props); save(W + '/life.bin', life); save(W + '/cast.bin', cast)
