"""The seven rival drivers, packed to cast.bin. usage: bl/bin/python rivals.py <out.bin>   (ONLY=fennec,boar to build some of them)
Origin at the seat; the hands reach the wheel, the handlebar or the reins of their own vehicle."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
reset(8); TRI[0] = 1.6; _c = {}; ONLY = (os.environ.get('ONLY') or '').split(',') if os.environ.get('ONLY') else None
def M_(c, r=.85, k=0):
    if (c, r, k) not in _c: m = _c[(c, r, k)] = mat('m%d' % len(_c), c, rough=r); m['kind'] = k
    return _c[(c, r, k)]
CL = lambda c, r=.92: M_(c, r, 2)
WH, K, RD, GO, BL, GN, PK, IV = (.70, .66, .58), (.018, .015, .014), (.42, .018, .016), (.60, .36, .07), (.028, .11, .36), (.03, .20, .09), (.52, .20, .16), (.74, .68, .52)
def T_(pr, o, s=1, e=(0, 0, 0)): # move a group of primitives
    o = np.array(o, float); Q = q3(e); r = []
    for q in pr: r.append((q[0], o + Q @ (q[1] * s), q[2] * s, Q @ q[3], *q[4:-1], q[-1] * s) if q[0] in 'ex' else ('l', o + Q @ (q[1] * s), o + Q @ (q[2] * s), q[3] * s, q[4] * s, *q[5:-1], q[-1] * s))
    return r
class Head:
    """places eyes, nose, hats in the head's own space"""
    def __init__(s, o, k=1, e=(0, 0, 0)): s.o, s.k, s.e, s.Q = np.array(o, float), k, e, q3(e)
    def p(s, c): return tuple(s.o + s.Q @ (np.array(c, float) * s.k))
    def d(s, v): return tuple(s.Q @ np.array(v, float))
    def put(s, objs):
        bpy.context.view_layer.update(); M = Matrix.Translation(s.o) @ Euler(s.e).to_matrix().to_4x4() @ Matrix.Scale(s.k, 4)
        for q in objs: q.matrix_world = M @ q.matrix_world
        return objs
    def prims(s, pr): return T_(pr, s.o, s.k, s.e)
def chechia(z, r, c=RD, h=.16, lean=0, y=0, x=0, tassel=(.012, .02, .07), side=-1):
    o = [lathe((x, y, z), [(r * .97, -.025), (r * 1.0, -.018), (r * 1.005, .01), (r * .985, h * .6), (r * .955, h * .86), (r * .90, h * .965), (r * .80, h * 1.0), (r * .4, h * 1.01), (.001, h * 1.012)], CL(c, .95), 36), ell_((x, y, z + h * 1.02), (.013, .013, .010), M_(tassel, .7), 10)]
    for i in range(12):
        a = (math.pi if side < 0 else 0) + .5 * (i / 11 - .5) + .5; q = [(x, y, z + h * 1.03), (x + r * .55 * math.cos(a), y - r * .55 * math.sin(a), z + h * 1.06), (x + r * 1.02 * math.cos(a), y - r * 1.02 * math.sin(a), z + h * .93), (x + r * 1.10 * math.cos(a), y - r * 1.10 * math.sin(a), z + h * .30 - .012 * (i % 4))]; o.append(tube([tuple(k) for k in curve(q, 6)], .0070, M_(tassel, .75), 4))
    for q in o: q.rotation_euler = q.rotation_euler
    if lean: bpy.context.view_layer.update(); R_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(lean, 4, 'Y') @ Matrix.Translation((-x, -y, -z)); [setattr(q, 'matrix_world', R_ @ q.matrix_world) for q in o]
    return o
def scarf(name, c, r, col, col2=None, tail=-1, tris=1700, ry=.9):
    """a wound cotton scarf: three loose turns, a knot and two hanging ends"""
    c = np.array(c, float); o = []
    for j, (rr, dz, tl) in enumerate(((1.0, 0, .10), (1.07, -.032, -.06), (.94, .035, .04))): pts = [c + np.array([r * rr * math.cos(a), r * ry * rr * math.sin(a), dz + tl * r * 2.2 * math.sin(a + j * 1.3) + .012 * math.sin(a * 3 + j)]) for a in [6.2832 * i / 18 for i in range(19)]]; o += limb(pts, [.034 + .006 * math.sin(i * 1.9 + j) for i in range(19)], col, .016)
    k = c + np.array([tail * r * .45, r * ry * 1.02, -.03]); o += [E_(k, (.045, .038, .042), col, k=.018)]
    for e, L_n in ((-.4, .24), (.5, .19)): o += [E_(k + np.array([e * .07 + .01, .012, -.04 - L_n * .5]), (.040, .014, L_n * .55), col, (.12, -e * .45, 0), .015)]
    st = lambda p, n, q: (*q, .08, 4 if col2 else 2)
    sculpt(name, o, .0095, tris, st, .08, 2, bump=lambda g: .0035 * np.sin(g[..., 2] * 95 + 3 * np.sin(g[..., 0] * 22) + g[..., 1] * 30)); return name
def whisk(H, e, y, z, n=4, L=.20, c=WH): return [tube([tuple(q) for q in curve([H.p((e * .045, y, z + .010 * (i - 1.5))), H.p((e * (.045 + L * .5), y + .035, z + .03 * (i - 1.5) + .012)), H.p((e * (.045 + L), y - .01, z + .055 * (i - 1.5) - .01))], 6)], lambda t: .0024 * (1.15 - t), M_(c, .4), 3) for i in range(n)]
def folds(k=1): return lambda g: .006 * k * (np.sin(g[..., 0] * 34 + 7 * np.sin(g[..., 2] * 9) + g[..., 1] * 15) * np.sin(g[..., 2] * 21 + 3 * np.sin(g[..., 0] * 13)))
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def mixc(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def braid_at(pr, x, z): y = np.linspace(.6, -.1, 281); d = field(pr, np.stack([np.full(281, x), y, np.full(281, z)], -1)); return (x, float(y[int(np.argmax(d < 0))]) + .004, z)
def build(name, parts): join(name, parts)
def braid(pr, pts, r, m, n=6, smooth_=8, off=0):
    """thread or cord laid on the front of a garment: points are (x, z), dropped onto the surface"""
    o = []
    for x, z in ([tuple(q[:2]) for q in curve([(a, b, 0) for a, b in pts], smooth_)] if smooth_ else pts):
        lo, hi = 0., .6
        y = np.linspace(.6, -.1, 141); d = field(pr, np.stack([np.full(141, x), y, np.full(141, z)], -1)); i = int(np.argmax(d < 0)); o.append((x, float(y[i]) + .002 + off, z))
    return tube(o, r, m, n)
def want(n): return not ONLY or n in ONLY
# ------------------------------------------------------------------ Zaza, a fennec on a mobylette, in the blue cotton jacket of Tunisian workmen
if want('fennec'):
    FE, FL, FD = (.60, .37, .165), (.74, .63, .47), (.30, .15, .055); H = Head((0, .115, .79), .98, (-.05, 0, 0))
    h = [E_((0, 0, 0), (.190, .180, .165), FE), E_((0, .07, .055), (.13, .11, .09), FE, k=.05), L_((0, .11, -.040), (0, .305, -.070), .086, .034, FE, .05), L_((0, .07, -.095), (0, .262, -.112), .062, .024, FL, .03)]
    for e in (-1, 1): h += [E_((e * .145, .035, -.055), (.080, .090, .080), FL, (0, 0, e * -.4), .05), L_((e * .17, .0, -.07), (e * .235, -.03, -.115), .045, .008, FL, .03), E_((e * .034, .262, -.082), (.032, .045, .026), FL, k=.02), E_((e * .175, -.035, .225), (.095, .050, .15), FE, (0, e * .40, 0), .06), E_((e * .245, -.045, .37), (.080, .034, .19), FE, (0, e * .36, 0), .05), L_((e * .285, -.045, .48), (e * .325, -.045, .59), .040, .008, FE, .05), cutE((e * .232, .004, .335), (.055, .034, .195), (0, e * .36, 0), .02, PK)]
    N_ = H.prims(h)
    def fp(p, n, c):
        q = H.Q.T @ (np.array(p) - H.o) / H.k; x, y, z = abs(q[0]), q[1], q[2]
        if z < .17 and c[0] > .3: c = mixc(c, FL, smooth(.02, -.05, z - .25 * max(0, x - .08)) * smooth(-.05, .07, y)); c = mixc(c, FD, .75 * math.exp(-((x - (.050 - .10 * max(0, .16 - y))) / .014) ** 2 - ((z + .01 + .10 * (y - .15)) / .05) ** 2) * smooth(.10, .16, y))
        elif z > .2 and c[0] < .45 or c[1] < .28 and z > .2: c = mixc(PK, FL, .30 * smooth(.0, 1, abs(math.sin(x * 130 + z * 20))) * smooth(.45, .2, z))
        if y < -.06 and z < .25: c = mixc(c, FD, .35)
        return c
    sh = [(.135, .09, .50), (.235, .235, .36), (.248, .415, .365)]; pr = []
    for e in (-1, 1): w = (e * .246, .485, .352); pr += [L_((e * .248, .40, .366), w, .036, .034, FE, .02)] + paw(w, (0, .9, -.35), .046, FE, side=e) # forearm and hand
    for e, fy in ((1, .335), (-1, .11)): pr += limb([(e * .145, fy - .07, -.12), (e * .165, fy - .065, -.27)], [.040, .034], FE, .02) + [E_((e * .172, fy + .03, -.305), (.045, .095, .034), FE, k=.03)] + [L_((e * .172 + d, fy + .10, -.305), (e * .172 + d, fy + .125, -.315), .019, .015, FE, .010) for d in (-.027, 0, .027)]
    pr += [L_((0, .09, .56), (0, .11, .68), .098, .115, FL, .05)] + limb([tuple(q) for q in curve([(0, -.10, .05), (0, -.25, .03), (0, -.38, .12), (0, -.44, .29), (.02, -.42, .44)], 9)], [.045, .065, .082, .094, .100, .100, .094, .078, .052, .020], FE, .03)
    parts = [sculpt('fh', N_, .0115, 2852, fp, .10, 1), sculpt('fb', pr, .0115, 2108, lambda p, n, c: mixc(c, K, smooth(.36, .41, p.z)) if p.y < -.3 else c, .10, 1)]
    J_ = (.030, .085, .26); ja = [E_((0, -.02, .09), (.158, .145, .13), J_), E_((0, .02, .28), (.145, .125, .17), J_, (-.15, 0, 0), .06), E_((0, .070, .46), (.158, .120, .13), J_, (-.2, 0, 0), .06), L_((-.11, .075, .525), (.11, .075, .525), .060, .060, J_, .05)]
    for e in (-1, 1): a = [(e * q[0], *q[1:]) for q in sh]; ja += limb([tuple(k) for k in curve(a, 5)], [.072, .070, .064, .060, .056, .054], J_, .04) + [E_((e * .248, .408, .366), (.055, .014, .055), J_, (-.05, 0, 0), .012)]
    ja += [L_((e * .05, .165, .59), (e * .115, .02, .625), .020, .020, J_, .012) for e in (-1, 1)] + [L_((e * .05, .165, .59), (e * .028, .205, .525), .018, .010, J_, .012) for e in (-1, 1)]
    def jp(p, n, c):
        k = .85 + .3 * noise.noise(p * 7); return (*[q * k for q in c], .1, 2)
    parts.append(sculpt('fj', ja, .0115, 3224, jp, .10, 2, bump=folds(.8)))
    TR = (.11, .10, .085); tr = [E_((0, -.02, .06), (.150, .145, .10), TR)]
    for e, ky, kz, fy in ((1, .395, .06, .335), (-1, .33, .0, .11)): tr += limb([(e * .085, .02, .07), (e * .135, ky * .55, .07), (e * .150, ky, kz), (e * .150, (ky + fy) / 2 + .0, kz - .10), (e * .150, fy - .06, -.155)], [.092, .084, .070, .060, .054], TR, .05)
    parts.append(sculpt('ft', tr, .0125, 1612, None, .08, 2, bump=folds(.9)))
    DB = CL((.014, .040, .13)); sm = [braid(ja, [(.0, .03), (.0, .25), (.0, .53)], .0045, DB, 5, 12)] + [braid(ja, [(e * .050, .415), (e * .050, .335), (e * .085, .325), (e * .118, .335), (e * .118, .415), (e * .050, .415)], .0035, DB, 4, 0) for e in (-1, 1)] + [braid(ja, [(e * .045, .395), (e * .123, .395)], .0045, DB, 4, 4) for e in (-1, 1)] + [ell_(braid_at(ja, .016, .12 + .085 * i), (.0095, .005, .0095), M_((.42, .24, .06), .3), 10) for i in range(5)]
    take('fj2', sm, dist=.2); parts.append('fj2')
    ex = [ell_(H.p((0, .342, -.060)), (.026, .021, .019), M_(K, .25), 14)]
    for e in (-1, 1): ex += eye(H.p((e * .090, .143, .035)), .050, H.d((e * .46, .86, .04)), (.11, .045, .012), M_, FD, sc=(.30, .22, .15), ai=.92, ap=.50, up=.76, low=.72, lash=K) + whisk(H, e, .25, -.085)
    take('fx', ex, dist=.25); parts += ['fx', scarf('fs', (0, .085, .600), .125, RD, IV)]; build('fennec', parts)
# ------------------------------------------------------------------ Nouara, a flamingo in a taxi: straw mdhalla with jasmine
if want('flamingo'):
    F1, F2, F3 = (.88, .30, .27), (.80, .10, .10), (.93, .48, .42); H = Head((0, .145, 1.20), .95, (-.10, 0, 0))
    ne = [tuple(q) for q in curve([(0, .10, .36), (0, .26, .50), (0, .24, .70), (0, .12, .88), (0, .08, 1.04), (0, .13, 1.19)], 12)]
    pr = [E_((0, -.02, .22), (.185, .24, .20), F3, (.35, 0, 0)), E_((0, .10, .30), (.145, .14, .15), F3, k=.07), L_((0, -.20, .22), (0, -.42, .14), .10, .02, F1, .07)] + limb(ne, [.098, .080, .066, .058, .053, .050, .048, .047, .047, .048, .050, .054, .060], F3, .03)
    hd = [E_((0, 0, 0), (.098, .125, .098), F3), E_((0, .045, -.012), (.078, .10, .074), F3, k=.03), L_((0, .11, -.018), (0, .225, -.040), .050, .040, IV, .025), L_((0, .225, -.040), (0, .285, -.115), .040, .026, IV, .02), L_((0, .285, -.115), (0, .278, -.185), .026, .009, K, .02), L_((0, .12, -.060), (0, .225, -.088), .032, .024, IV, .012), L_((0, .225, -.088), (0, .258, -.140), .022, .012, K, .01)]
    def bp(p, n, c):
        q = (np.array(p) - H.o) / H.k
        if q[1] > .09 and q[2] > -.3 and p.z > .95: 
            t = smooth(.205, .235, q[1] - .35 * (q[2] + .04)); return (*mixc(c if c[0] < .8 or c[2] > .44 else c, K, t), .62, 0)
        return (*c, .12, .55)
    parts = [sculpt('lh', H.prims(hd), .0085, 1984, bp, .12, .55, var=.05), sculpt('lb', pr, .0125, 2232, lambda p, n, c: mixc(c, F1, .6 * max(0, noise.noise(Vector((p.x * 30, p.y * 30, p.z * 12)))) + .25 * smooth(.3, .1, p.z)), .12, .6, var=.06, bump=lambda g: .004 * np.sin(g[..., 2] * 75 + 1.5 * np.sin(g[..., 0] * 60)) * (g[..., 2] < .45))]
    # wings folded forward, the long feathers closed like fingers on the steering wheel
    we = []
    for e in (-1, 1):
        sp = [np.array(q) for q in curve([(e * .15, .06, .40), (e * .27, .10, .36), (e * .25, .26, .33), (e * .175, .375, .345)], 15)]; we += limb(sp, [.060] * 4 + [.052] * 4 + [.040] * 8, F1, .03)
        for i in range(2, 15): t = i / 14; L_w = .20 - .09 * t; a = sp[i]; b = a + np.array([e * (.04 - .03 * t), -.10 + .05 * t, -L_w]); we += [E_((a + b) / 2, (.011, .036, L_w * .60), F2 if t < .75 else F1, tuple((Vector(a - b)).to_track_quat('Z', 'Y').to_euler()), .010)]
        for i in range(5): a = sp[-1] + np.array([-e * .016 * i + e * .03, .0, .012]); we += [L_(a, a + np.array([-e * .004, .060, -.016]), .017, .014, F2, .008), L_(a + np.array([-e * .004, .060, -.016]), a + np.array([-e * .006, .050, -.062]), .014, .009, K, .008)]
        we += [E_((e * .20, .03 - .035 * k, .36 - .05 * k), (.045, .055, .085), F1, (.3, e * .2, 0), .02) for k in range(3)]
    parts.append(sculpt('lw', we, .0105, 3472, lambda p, n, c: mixc(c, K, .7 * smooth(.20, .12, p.z) * (p.y < .25)), .14, .6, var=.14))
    st, st2 = M_((.66, .47, .20), .9, 2), M_((.40, .24, .08), .9, 2); hat = []
    for i in range(24): # braided straw brim and crown
        if i < 14: r_, z_ = .268 - .0112 * i, .105 + .0048 * i * (1 - .6 * i / 14) + .012 * (1 - i / 14) ** 2
        else: k_ = i - 14; r_, z_ = .118 - .0007 * k_ ** 2, .142 + .0135 * k_
        hat.append(lathe((0, -.01, z_), [(r_ + .009, -.005), (r_ + .003, .007), (r_ - .008, .004)], st if i % 4 else st2, 30))
    hat += [lathe((0, -.01, .262), [(.060, .012), (.03, .020), (.001, .022)], st, 30), lathe((0, -.01, .152), [(.1225, -.006), (.124, .012), (.121, .030), (.117, .034)], CL(RD), 40)]
    for i in range(16): a = 6.2832 * i / 16; hat.append(ell_((.270 * math.cos(a), -.01 + .270 * math.sin(a), .098), (.013, .013, .013), CL((RD, GN, GO)[i % 3]), 8))
    for i in range(7): a = 2.1 + .11 * i; hat += [ell_((.137 * math.cos(a) + .005 * (i % 2), -.01 + .137 * math.sin(a), .172 + .016 * (i % 3)), (.016, .010, .016), M_((.90, .88, .80), .6), 8, (0, 0, a))]
    for q in hat: q.scale = tuple(x * 1.0 for x in q.scale)
    ex = H.put(hat)
    for e in (-1, 1): ex += eye(H.p((e * .066, .052, .022)), .026, H.d((e * .86, .50, .06)), (.72, .42, .05), M_, F1, sc=(.80, .62, .30), ai=.95, ap=.36, up=.80, low=.8, lash=K)
    take('lx', ex, dist=.25); parts += ['lx', scarf('ls', (0, .245, .520), .092, (.03, .22, .30), IV, 1, 1500)]; build('flamingo', parts)
# ------------------------------------------------------------------ Ammar, a dromedary at the wheel of the louage
if want('jmal'):
    CA, CD, CL_ = (.42, .245, .105), (.20, .10, .038), (.58, .41, .235); H = Head((0, .245, 1.115), 1.08, (-.06, 0, 0))
    h = [E_((0, -.03, .015), (.112, .150, .118), CA), L_((0, .03, .0), (0, .25, -.045), .094, .072, CA, .05), E_((0, .285, -.055), (.072, .065, .060), CL_, k=.03), E_((0, .255, -.120), (.050, .065, .030), CL_, k=.02), L_((0, .02, -.07), (0, .22, -.115), .065, .040, CA, .04), E_((0, -.06, .125), (.075, .09, .045), CD, k=.03)]
    for e in (-1, 1): h += [E_((e * .030, .335, -.082), (.036, .030, .036), CL_, k=.010), E_((e * .072, .055, .070), (.042, .068, .034), CA, (0, 0, e * -.3), .03), cutE((e * .040, .342, -.038), (.019, .020, .0065), (0, e * .6, e * .4), .008, K), E_((e * .115, -.115, .085), (.030, .034, .058), CA, (.2, e * .75, 0), .03), cutE((e * .130, -.095, .095), (.014, .018, .036), (.2, e * .75, 0), .01, CD), E_((e * .07, .0, -.06), (.05, .08, .06), CA, k=.04)]
    h += [cutE((0, .345, -.103), (.055, .035, .0055), k=.006, col=K)]
    ne = [tuple(q) for q in curve([(0, .06, .46), (0, .17, .62), (0, .175, .82), (0, .19, .98), (0, .225, 1.10)], 8)]
    pr = limb(ne, [.125, .118, .108, .098, .092, .088, .086, .088, .092], CA, .04) + [L_(ne[i], np.array(ne[i]) + np.array([0, .085 + .01 * math.sin(i * 2), -.085]), .050, .012, CD, .03) for i in range(1, 8)]
    for e in (-1, 1): w = (e * .165, .400, .330); pr += [L_((e * .215, .30, .315), w, .040, .037, CA, .02)] + paw(w, (-e * .2, .9, .1), .052, CA, 3, side=e)
    parts = [sculpt('jh', H.prims(h), .0105, 2852, lambda p, n, c: c, .10, .85), sculpt('jn', pr, .012, 2232, lambda p, n, c: mixc(c, CD, .35 * smooth(-.2, -.7, n.y)), .10, 1)]
    WJ, ST = (.56, .51, .42), (.20, .10, .045); ja = [E_((0, 0, .10), (.215, .19, .15), WJ), E_((0, .01, .28), (.205, .165, .19), WJ, k=.07), E_((0, .025, .45), (.190, .145, .12), WJ, k=.07), L_((-.15, .02, .50), (.15, .02, .50), .075, .075, WJ, .06)]
    for e in (-1, 1): ja += limb([tuple(k) for k in curve([(e * .175, .02, .49), (e * .275, .09, .33), (e * .215, .30, .315)], 6)], [.088, .085, .082, .080, .078, .078, .082], WJ, .05)
    def jp(p, n, c):
        k = .85 + .3 * noise.noise(p * 6)
        return (*[q * k for q in c], .08, 3)
    parts.append(sculpt('jj', ja, .0125, 3968, jp, .08, 2, bump=folds(1.1)))
    gt = M_((.52, .30, .07), .45); em = [braid(ja, [(e * .030, .50), (e * .034, .33), (e * .030, .16)], .0062, gt, 6, 12) for e in (-1, 1)] + [braid(ja, [(-.030, .48 - .034 * i), (0, .472 - .034 * i), (.030, .48 - .034 * i)], .0042, gt, 5, 5) for i in range(10)] + [ell_(braid_at(ja, 0, .472 - .034 * i), (.009, .008, .009), CL((.30, .03, .02)), 8) for i in range(10)]
    take('jb', em, dist=.2); parts.append('jb')
    ex = H.put(chechia(.135, .118, h=.125, y=-.045))
    for e in (-1, 1):
        ex += eye(H.p((e * .083, .088, .036)), .036, H.d((e * .78, .60, .02)), (.07, .032, .012), M_, CA, sc=(.16, .11, .08), ai=1.0, ap=.5, slit=1.3, up=.56, low=.62, lash=K)
        for i in range(5): a = .5 + .5 * i; b = H.p((e * .098 + e * .018 * math.sin(a), .108 - .034 * math.cos(a) * 1.0, .058)); ex.append(tube([b, tuple(np.array(b) + np.array([e * .026, .016 - .010 * i * .6, .006])), tuple(np.array(b) + np.array([e * .040, .022 - .012 * i * .6, .020]))], lambda t: .0026 * (1.1 - t), M_(K, .6), 3))
    take('jx', ex, dist=.25); parts += ['jx', scarf('js', (0, .085, .555), .150, GN, IV, 1)]; build('jmal', parts)
# ------------------------------------------------------------------ Karnit, an octopus from Kerkennah in a painted boat
if want('octopus'):
    O1, O2, O3 = (.44, .085, .085), (.20, .025, .045), (.72, .40, .30)
    pr = [E_((0, -.14, .80), (.205, .235, .285), O1, (.45, 0, 0)), E_((0, -.04, .60), (.165, .165, .165), O1, k=.09), E_((0, .03, .40), (.185, .175, .140), O1, k=.07), E_((0, .03, .27), (.205, .195, .10), O1, k=.06)]
    for e in (-1, 1): pr += [E_((e * .125, .085, .545), (.075, .080, .078), O1, k=.05), E_((e * .135, .07, .605), (.055, .06, .035), O1, k=.03)]
    su = []; AR = []
    for k in range(8):
        a = .3927 + k * .7854; ca, sa = math.cos(a), math.sin(a); t = .6 if k % 2 else -.5
        if k in (1, 2): e = -1 if k == 2 else 1; q = [(ca * .13, .03 + sa * .13, .27), (e * .20, .31, .22), (e * .30, .43, .33), (e * .27, .47, .50), (e * .17, .45, .55), (e * .15, .40, .48), (e * .20, .39, .455)]
        elif k in (0, 3): e = 1 if k == 0 else -1; q = [(ca * .15, .03 + sa * .15, .26), (e * .33, .15, .20), (e * .44, .16, .36), (e * .47, .10, .54), (e * .40, .07, .64), (e * .33, .08, .60), (e * .345, .09, .54)]
        else: q = [(ca * .14, .03 + sa * .14, .25), (ca * .28, .03 + sa * .28, .13), (ca * .42, .03 + sa * .40, .055), (ca * .50 - sa * t * .12, .03 + sa * .47 + ca * t * .12, .06), (ca * .47 - sa * t * .24, .03 + sa * .44 + ca * t * .24, .09), (ca * .39 - sa * t * .25, .03 + sa * .36 + ca * t * .25, .13)]
        c_ = curve(q, 20); rs = [.078 * (1 - i / 20.5) ** .8 + .007 for i in range(21)]; pr += limb(c_, rs, O1, .022); AR.append((c_, rs, k))
    for c_, rs, k in AR[:4]:
        for i in range(2, 20):
            d = Vector(c_[i + 1] - c_[i - 1]).normalized(); mid = np.array([0, .03, .30]) if k not in (0, 1, 2, 3) else np.array([0, .1, .45]); w = Vector((0, 0, -1)) if k not in (0, 1, 2, 3) else Vector(mid - c_[i]).normalized(); s = d.cross(w).normalized(); u = s.cross(d).normalized()
            if u.dot(w) < 0: u = -u
            for e in (-1, 1): r_ = rs[i]; p_ = Vector(c_[i]) + u * r_ * .86 + s * e * r_ * .50; l = lathe(tuple(p_), [(r_ * .30, .0), (r_ * .22, r_ * .15), (.0005, r_ * .03)], M_(O3, .40), 7); l.rotation_euler = (u + s * e * .5).to_track_quat('Z', 'Y').to_euler(); su.append(l)
    def op(p, n, c):
        s = noise.noise(p * 16) + .5 * noise.noise(p * 37); w = smooth(.0, .35, s); c = mixc(c, O2, .75 * w); c = mixc(c, O3, .55 * smooth(.28, .5, noise.noise(p * 23 + Vector((5, 1, 2)))))
        c = mixc(c, O3, .6 * smooth(-.1, -.7, n.z) * (p.z < .35)); return (*c, .60, -2)
    parts = [sculpt('oh', pr, .0125, 6820, op, .60, 0, bump=lambda g: -.0035 * np.maximum(0, np.sin(g[..., 0] * 88 + np.sin(g[..., 2] * 30)) * np.sin(g[..., 1] * 83) * np.sin(g[..., 2] * 79)))]
    ex = su
    for e in (-1, 1): ex += eye((e * .150, .125, .560), .058, (e * .62, .78, .02), (.66, .38, .05), M_, O1, sc=(.75, .60, .35), ai=.95, ap=.40, slit=1.45, up=.66, low=.72)
    bpy.context.view_layer.update(); hat = [lathe((0, 0, 0), [(.152, -.03), (.158, -.02), (.160, .03), (.150, .060), (.120, .078), (.06, .084), (.001, .085)], CL((.60, .57, .50)), 34), lathe((0, 0, 0), [(.160, -.032), (.166, -.02), (.166, .012), (.160, .020)], CL(BL), 34)]; M = Matrix.Translation((0, -.215, 1.055)) @ Matrix.Rotation(.40, 4, 'X') @ Matrix.Rotation(-.15, 4, 'Y')
    for q in hat: q.matrix_world = M @ q.matrix_world
    take('ox', ex + hat, dist=.25); build('octopus', parts + ['ox'])
# ------------------------------------------------------------------ Fakroun, a tortoise standing on a skateboard
if want('turtle'):
    TU, TD, TY = (.20, .20, .075), (.075, .075, .028), (.50, .42, .17); H = Head((0, .205, .965), 1.0, (-.05, 0, 0))
    cells = [np.array((0, -.34, .55))] + [np.array((.20 * math.cos(a), -.28, .52 + .235 * math.sin(a))) for a in [1.047 * i + .52 for i in range(6)]] + [np.array((.305 * math.cos(a), -.13, .50 + .345 * math.sin(a))) for a in [.449 * i for i in range(14)]]; CE = np.array(cells)
    def vor(g): d = np.sort(np.linalg.norm(g[..., None, :] - CE, axis=-1), -1); return d[..., 0], d[..., 1] - d[..., 0]
    def sb(g): a, b = vor(g); return .016 * np.exp(-(b / .018) ** 2) - .020 * np.exp(-(a / .07) ** 2) - .0025 * np.sin(a * 210)
    def shp(p, n, c): a, b = vor(np.array(p)); b = float(b); a = float(a); return (*mixc(mixc((.36, .19, .055), (.075, .038, .016), smooth(.02, .10, a) * (.75 + .25 * math.sin(a * 210))), (.030, .018, .010), math.exp(-(b / .014) ** 2)), .52, 0)
    shl = [E_((0, -.08, .51), (.315, .235, .385), TU, (-.12, 0, 0)), cutE((0, .30, .50), (.6, .26, .7), k=.02)]; rim = []
    parts = [sculpt('tc', shl, .0125, 3224, shp, .52, 0, bump=sb)]
    pl = [E_((0, .045, .50), (.245, .105, .335), TY, (-.12, 0, 0))] + limb([(.305 * math.cos(a), .035 - .11 * (.5 + .35 * math.sin(a)) * .5, .50 + .36 * math.sin(a)) for a in [6.2832 * i / 22 for i in range(23)]], [.030] * 23, TD, .02)
    def plp(p, n, c):
        if c[0] > .3: l = min(abs(p.x), abs((p.z - .18) % .165 - .08)); c = mixc(c, (.12, .07, .025), .85 * math.exp(-(l / .007) ** 2) + .3 * max(0, noise.noise(p * 14)))
        return (*c, .45, 0)
    parts.append(sculpt('tp', pl, .0125, 1984, plp, .45, 0))
    h = [E_((0, -.01, .0), (.125, .150, .120), TU), L_((0, .06, -.02), (0, .155, -.045), .100, .070, TU, .05), E_((0, .175, -.085), (.058, .065, .030), TY, k=.03), cutE((0, .205, -.068), (.095, .10, .0045), (.18, 0, 0), .006, K), E_((0, .205, -.03), (.030, .030, .030), TU, k=.03)] + [cutE((e * .018, .236, -.018), (.006, .012, .007), k=.005, col=K) for e in (-1, 1)] + [E_((e * .078, .055, .060), (.045, .060, .032), TU, k=.03) for e in (-1, 1)]
    li = limb([(0, .05, .74), (0, .13, .84), (0, .19, .94)], [.110, .092, .098], TU, .04)
    for e in (-1, 1):
        ar = [(e * .20, .08, .68), (e * .36, .16, .60), (e * .50, .20, .68)] if e > 0 else [(e * .20, .08, .68), (e * .35, .18, .57), (e * .47, .27, .54)]; li += limb([tuple(q) for q in curve(ar, 5)], [.082, .078, .070, .064, .058, .058], TU, .05); w, d = np.array(ar[2]), np.array(ar[2]) - np.array(ar[1]); d = d / np.linalg.norm(d); li += [E_(w + d * .02, (.062, .062, .040), TU, k=.03)] + [L_(w + d * .05 + np.array([0, .034 * (i - 1.5) * .9, .008 * i]), w + d * .105 + np.array([0, .045 * (i - 1.5) * .9, .008 * i]), .018, .012, TU, .012) for i in range(4)]
        fy = .16 * e * -1; li += limb([tuple(q) for q in curve([(e * .135, .03, .27), (e * .215, .09 + fy * .7, .17), (e * .165, fy + .0, .06)], 4)], [.110, .105, .095, .085, .080], TU, .05) + [E_((e * .17, fy + .045, .040), (.090, .105, .042), TU, k=.04)]
    li += [L_((0, -.20, .17), (0, -.34, .10), .045, .006, TU, .03)]
    CG = np.random.RandomState(3).rand(900, 3) * np.array([1.2, .9, 1.15]) + np.array([-.6, -.4, 0])
    def skin(p, n, c):
        d = np.sort(np.linalg.norm(CG - np.array(p), axis=-1))[:2]; g = math.exp(-((d[1] - d[0]) / .010) ** 2); w = smooth(-.2, .3, noise.noise(p * 11)); 
        if c[1] > .1 and c[0] < .4: c = mixc(mixc(TU, (.30, .30, .12), w), TD, .8 * g); c = mixc(c, TY, .6 * smooth(-.15, -.7, n.z))
        return (*c, .34, -1)
    parts += [sculpt('th', H.prims(h), .0100, 2232, skin, .34, 0), sculpt('tl', li, .0125, 3472, skin, .34, 0, bump=lambda g: .003 * np.sin(g[..., 0] * 70) * np.sin(g[..., 1] * 75) * np.sin(g[..., 2] * 72))]
    ex = H.put([lathe((0, -.02, .085), [(.118, -.020), (.124, -.01), (.124, .045), (.112, .075), (.075, .092), (.001, .097)], CL(WH), 34)] + [ell_((.1245 * math.cos(a), -.02 + .1245 * math.sin(a), .105), (.006, .010, .012), CL(RD), 6, (0, 0, a + 1.57)) for a in [6.2832 * i / 20 for i in range(20)]] + [lathe((0, -.02, .085), [(.1245, -.018), (.1265, -.012), (.1245, -.004)], CL(RD), 34)])
    for i in range(3): # toenails
        ex += [ell_((e * (.17 + .042 * (i - 1)), -.16 * e + .145 - .012 * abs(i - 1), .030), (.014, .022, .014), M_((.22, .17, .09), .35), 8) for e in (-1, 1)]
    for e in (-1, 1): ex += eye(H.p((e * .083, .092, .030)), .034, H.d((e * .74, .66, .04)), (.30, .15, .03), M_, TU, sc=(.10, .08, .04), ai=.95, ap=.46, up=.66, low=.70)
    take('tx', ex, dist=.25); build('turtle', parts + ['tx', scarf('ts', (0, .125, .800), .118, (.55, .16, .03), IV, 1, 1600)])
# ------------------------------------------------------------------ Jabali, a wild boar of Aïn Draham standing in his racing car, in a brown wool kachabia
if want('boar'):
    B1, B2, B3, SN = (.085, .052, .034), (.030, .020, .016), (.20, .135, .085), (.24, .115, .095); H = Head((0, .165, 1.05), 1.0, (-.12, 0, 0))
    h = [E_((0, -.02, .03), (.165, .185, .165), B1), L_((0, .05, .0), (0, .400, -.085), .135, .066, B1, .05), L_((0, .04, -.095), (0, .345, -.145), .090, .044, B1, .04), E_((0, .425, -.090), (.076, .030, .066), SN, (-.15, 0, 0), .02), cutE((0, .365, -.128), (.10, .10, .006), (-.20, 0, 0), .008, K)]
    for e in (-1, 1): h += [cutE((e * .028, .458, -.086), (.014, .022, .019), k=.008, col=K), E_((e * .085, .105, .085), (.050, .070, .034), B1, (0, 0, e * -.3), .03), E_((e * .115, .05, -.055), (.075, .11, .085), B3, k=.05), E_((e * .155, -.06, .205), (.058, .026, .105), B1, (-.15, e * .45, 0), .03), cutE((e * .165, -.030, .210), (.034, .022, .075), (-.15, e * .45, 0), .012, SN), L_((e * .062, .320, -.115), (e * .085, .345, -.105), .030, .022, B1, .02)]
    br = []
    for i in range(20): # bristles down the crest
        t = i / 19; p_ = curve([(0, .215, 1.235), (0, .06, 1.30), (0, -.08, 1.20), (0, -.17, 1.02), (0, -.19, .88)], 19)[i]; q_ = curve([(0, .18, .9), (0, -.1, 1), (0, -.6, .8), (0, -1, .5), (0, -1, .1)], 19)[i]; q_ /= np.linalg.norm(q_)
        for e in (-1, 0, 1): br += [L_(p_ + np.array([e * .022, 0, 0]), p_ + np.array([e * .045, 0, 0]) + q_ * (.075 + .03 * math.sin(i * 2.3 + e)) + np.array([0, -.035, 0]), .018, .004, B2, .012)]
    li = [L_((0, .02, .80), (0, .09, .98), .165, .150, B1, .06)]
    for e in (-1, 1):
        w = (e * .12, .440, .685); li += [L_((e * .21, .30, .64), w, .046, .044, B1, .02)] + paw(w, (-e * .25, .9, .15), .058, B2, 3, side=e)
        li += limb([(e * .125, -.02, .30), (e * .135, .02, .17), (e * .135, -.01, .07)], [.085, .060, .050], B1, .03) + [E_((e * .135, .045, .035), (.056, .095, .036), B2, k=.02)]
    parts = [sculpt('bh', H.prims(h), .0110, 3100, lambda p, n, c: (*c, .30, 0) if c[0] > .215 and c[2] > .08 else (*mixc(c, B3, .45 * max(0, noise.noise(p * 12)) + .25 * (1 if noise.noise(Vector((p.x * 90, p.y * 20, p.z * 50))) > .3 else 0)), .14, 1), .14, 1, var=.25), sculpt('bm', br, .0105, 1364, None, .22, 1, var=.4), sculpt('bl', li, .0125, 2108, None, .14, 1, var=.25)]
    KA = (.125, .062, .030); ka = [E_((0, -.02, .36), (.235, .200, .16), KA), E_((0, -.01, .56), (.225, .185, .20), KA, k=.08), E_((0, .0, .745), (.225, .165, .13), KA, k=.08), L_((-.17, .0, .80), (.17, .0, .80), .090, .090, KA, .06), E_((0, -.02, .245), (.250, .215, .07), KA, k=.06), cutE((0, -.02, .165), (.35, .32, .055), k=.02)]
    for e in (-1, 1): ka += limb([tuple(k) for k in curve([(e * .20, .0, .79), (e * .30, .09, .64), (e * .215, .295, .645)], 6)], [.100, .097, .094, .092, .090, .092, .098], KA, .05)
    ka += limb([tuple(q) for q in curve([(-.14, .07, .885), (-.17, -.08, .87), (0, -.20, .80), (.17, -.08, .87), (.14, .07, .885)], 10)], [.040, .05, .06, .07, .082, .09, .082, .07, .06, .05, .040], KA, .03) # hood folded on the back
    def kp(p, n, c):
        k = .8 + .5 * noise.noise(Vector((p.x * 7, p.y * 7, p.z * 5))); s = abs(p.x) if abs(p.x) < .20 else p.z * .7 + p.y * .5
        return (*[q * k for q in c], .05, 3)
    parts.append(sculpt('bk', ka, .0130, 4216, kp, .05, 2, bump=folds(1.3)))
    co = CL((.42, .27, .11)); em = [braid(ka, [(0, .30), (0, .55), (0, .82)], .0075, co, 6, 14)] + [braid(ka, [(e * .012, .74 - .085 * i), (e * .050, .755 - .085 * i), (e * .062, .735 - .085 * i), (e * .046, .722 - .085 * i), (e * .012, .735 - .085 * i)], .0045, co, 5, 8) for e in (-1, 1) for i in range(5)] + [ell_(braid_at(ka, 0, .74 - .085 * i), (.014, .012, .014), co, 8) for i in range(5)]
    take('bb', em, dist=.2); parts.append('bb')
    ex = [tube([H.p(q) for q in [tuple(k) for k in curve([(e * .066, .318, -.128), (e * .102, .345, -.115), (e * .124, .372, -.055), (e * .112, .365, .010)], 8)]], lambda t: .0165 * (1.02 - t) ** .6, M_((.72, .62, .42), .28), 9) for e in (-1, 1)] + [tube([H.p(q) for q in [tuple(k) for k in curve([(e * .066, .285, -.100), (e * .095, .295, -.085), (e * .108, .31, -.050)], 5)]], lambda t: .013 * (1.02 - t) ** .6, M_((.66, .55, .36), .3), 8) for e in (-1, 1)]
    for e in (-1, 1): ex += eye(H.p((e * .100, .142, .050)), .033, H.d((e * .60, .79, .05)), (.46, .20, .03), M_, B3, sc=(.30, .22, .15), ai=.95, ap=.40, up=.66, low=.66, lash=K)
    take('bx', ex, dist=.25); build('boar', parts + ['bx', scarf('bs', (0, .055, .880), .168, RD, GO, -1)])
# ------------------------------------------------------------------ Mechmech, a tabby of the medina sitting cross-legged on a flying carpet, in an embroidered farmla
if want('catd'):
    G1, G2, GW = (.255, .235, .205), (.045, .040, .036), (.68, .64, .57); H = Head((0, .055, .755), 1.0, (-.03, 0, 0))
    h = [E_((0, 0, 0), (.185, .165, .158), G1), E_((0, .06, .045), (.125, .105, .090), G1, k=.05), L_((0, .10, .02), (0, .178, -.028), .055, .030, G1, .04), E_((0, .150, -.108), (.042, .042, .030), GW, k=.03)]
    for e in (-1, 1): h += [E_((e * .040, .165, -.064), (.050, .046, .038), GW, k=.022), E_((e * .115, .060, -.050), (.078, .085, .070), G1, k=.05), L_((e * .16, .02, -.06), (e * .205, -.02, -.085), .040, .008, G1, .03), L_((e * .105, -.02, .11), (e * .150, -.035, .235), .070, .012, G1, .05), L_((e * .070, -.03, .10), (e * .145, -.035, .235), .040, .010, G1, .03), L_((e * .15, -.03, .09), (e * .153, -.035, .235), .040, .010, G1, .03), cutE((e * .124, .012, .165), (.036, .030, .060), (0, e * .32, 0), .012, PK)]
    def cp(p, n, c):
        q = np.array(p) - H.o; x, y, z = abs(q[0]), q[1], q[2]
        if c[0] > .5 and z < 0: return c
        if z < .13:
            s = 0
            if y > 0 and z > .035: s = smooth(.35, .8, math.sin((x - .012) * 165 + .8 * math.sin(z * 30))) * smooth(.03, .06, z) * (x < .085)
            if x > .085 and y > -.1: s = max(s, smooth(.3, .8, math.sin(z * 120 + x * 60 + y * 30)))
            if y < 0: s = max(s, smooth(.3, .8, math.sin(q[0] * 95)))
            c = mixc(c, G2, .85 * s); c = mixc(c, GW, .75 * math.exp(-(((x - .083) / .055) ** 2 + ((z - .02) / .052) ** 2)) * smooth(.10, .14, y)) if s < .2 else c
        return c
    li = [L_((0, .01, .50), (0, .05, .68), .105, .115, GW, .05), E_((0, .085, .47), (.085, .06, .11), GW, k=.04)]
    for e in (-1, 1):
        w = (e * .185, .325, .165); li += limb([tuple(q) for q in curve([(e * .215, .09, .33), (e * .225, .20, .215), w], 3)], [.050, .046, .042, .042], G1, .03) + paw(w, (0, .9, -.3), .048, GW, side=e) + [E_((e * .085, .330, .045), (.085, .050, .040), GW, (0, 0, e * .5), .03)] + [L_((e * (.02 + .03 * i), .365 - .004 * i, .045), (e * (.01 + .03 * i), .392 - .004 * i, .04), .018, .015, GW, .010) for i in range(3)]
    ta = [tuple(q) for q in curve([(0, -.14, .06), (.16, -.26, .05), (.32, -.20, .10), (.38, -.08, .24), (.34, -.04, .38), (.27, -.06, .42)], 12)]; li += limb(ta, [.040, .042, .044, .045, .046, .046, .046, .046, .045, .043, .040, .034, .022], G1, .02)
    def lp(p, n, c):
        if c[0] > .5: return c
        s = math.sin((p.x + p.z * 1.2 + p.y * .6) * 62) if p.x > .1 and p.y < 0 else math.sin(p.z * 95 + p.y * 40); return mixc(c, G2, .85 * smooth(.2, .7, s))
    parts = [sculpt('ch', H.prims(h), .0105, 2976, cp, .10, 1), sculpt('cl', li, .0115, 2604, lp, .10, 1)]
    SR, FA = (.50, .46, .38), (.16, .020, .085); sr = [E_((0, -.02, .09), (.185, .165, .10), SR)]
    for e in (-1, 1): sr += limb([(e * .10, .02, .09), (e * .245, .16, .105), (e * .215, .25, .08), (e * .085, .31, .055)], [.098, .092, .075, .058], SR, .05)
    parts.append(sculpt('cs', sr, .0130, 1860, lambda p, n, c: (*[q * (.85 + .3 * noise.noise(p * 8)) for q in c], .08, 2), .08, 2, bump=folds(1.5)))
    sl = []
    for e in (-1, 1): sl += limb([tuple(q) for q in curve([(e * .125, .01, .50), (e * .205, .03, .42), (e * .218, .095, .325)], 4)], [.066, .068, .070, .072, .074], (.70, .67, .60), .04)
    parts.append(sculpt('cw', sl, .0125, 1116, None, .08, 2, bump=folds(1.2)))
    fa = [E_((0, -.01, .17), (.165, .140, .11), FA), E_((0, .0, .33), (.158, .130, .17), FA, k=.06), E_((0, .01, .47), (.150, .115, .09), FA, k=.06), L_((-.11, .0, .505), (.11, .0, .505), .055, .055, FA, .05), cutE((0, .175, .46), (.060, .11, .16), k=.01)]
    def fp_(p, n, c):
        if p.y > .02 and n.y > .05:
            a = abs(p.x); ed = .030 + .035 * smooth(.28, .42, p.z)
        return (*[q * (.8 + .4 * noise.noise(p * 7)) for q in c], .14, 2)
    parts.append(sculpt('cf', fa, .0110, 3224, fp_, .14, 2, bump=folds(.5)))
    gt = M_((.60, .36, .07), .32); em = []
    for e in (-1, 1):
        em += [braid(fa, [(e * .010, .09), (e * .011, .24), (e * .018, .33), (e * .050, .42), (e * .072, .50)], .0050, gt, 5, 14), braid(fa, [(e * .022, .09), (e * .023, .24), (e * .030, .33), (e * .062, .41), (e * .085, .49)], .0032, gt, 5, 14)]
        for a in range(6): t = a * 1.047; em.append(braid(fa, [(e * (.088 + .030 * math.cos(b) * math.cos(t) - .011 * math.sin(b) * math.sin(t)) , .315 + .030 * math.cos(b) * math.sin(t) + .011 * math.sin(b) * math.cos(t)) for b in [.785 * i for i in range(9)]], .0028, gt, 4, 0))
        em += [braid(fa, [(e * (.088 + (.012 + .0045 * i) * math.cos(i * .8 + 2)), .215 + (.008 + .0045 * i) * math.sin(i * .8 + 2)) for i in range(9)], .0030, gt, 4, 0), ell_(braid_at(fa, e * .088, .315), (.009, .006, .009), M_((.03, .20, .16), .15), 8)]
    em += [ell_(braid_at(fa, 0, .11 + .032 * i), (.0085, .0075, .0085), gt, 8) for i in range(7)]; take('cb', em, dist=.2); parts.append('cb')
    ex = H.put(chechia(.118, .135, h=.130, y=-.012)) + [ell_(H.p((0, .210, -.032)), (.019, .012, .012), M_((.50, .16, .13), .3), 10)]
    for e in (-1, 1): ex += eye(H.p((e * .080, .122, .020)), .046, H.d((e * .36, .92, .03)), (.20, .42, .06), M_, G1, sc=(.55, .55, .35), ai=1.02, ap=.48, slit=.42, up=.76, low=.74, lash=K) + whisk(H, e, .185, -.062, 4, .19)
    take('cx', ex, dist=.25); build('catd', parts + ['cx'])
bake([[k] for k in P])
for k in list(P): lighter(k, 2600)
pack()
