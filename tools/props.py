"""Hero and prop meshes, packed to props.bin. usage: props.py <out.bin>"""
from sculpt import *
reset(8)
# ------------------------------------------------------------------ hero
OR, WH, BK, GR, GD, LE, SH = (.50, .125, .018), (.62, .53, .42), (.022, .014, .011), (.035, .125, .065), (.022, .08, .045), (.26, .115, .045), (.10, .12, .17)
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def mixc(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
FOX_M = {}
def FM(c, r=.85, k=0):
    if (c, r, k) not in FOX_M: m = FOX_M[(c, r, k)] = mat('fx%d' % len(FOX_M), c, rough=r); m['kind'] = k
    return FOX_M[(c, r, k)]
fold = lambda k: (lambda g: .005 * k * np.sin(g[..., 0] * 38 + 7 * np.sin(g[..., 2] * 11) + g[..., 1] * 17) * np.sin(g[..., 2] * 25 + 3 * np.sin(g[..., 0] * 15)))
# green waistcoat-jacket with gold braid, sash at the waist
tr = [E_((0, 0, .46), (.150, .125, .11), GR), E_((0, .006, .57), (.140, .118, .13), GR, k=.05), E_((0, .0, .685), (.142, .105, .085), GR, k=.05), L_((-.095, 0, .715), (.095, 0, .715), .048, .048, GR, .04), L_((0, .0, .74), (0, .01, .80), .070, .078, OR, .03)]
sculpt('t1', tr, .0095, 4200, lambda p, n, c: (*c, .1, 1) if c[0] > c[1] * 1.4 else (*[q * (.85 + .35 * noise.noise(p * 8)) for q in c], .09, 2), .09, 2, bump=fold(.9), pivot=(0, 0, .42))
def onb(x, z): y = np.linspace(.4, -.1, 251); d = field(tr, np.stack([np.full(251, x), y, np.full(251, z)], -1)); return (x, float(y[int(np.argmax(d < 0))]) + .003, z)
au = FM((.60, .36, .07), .32); gb = [tube([onb(e * (.010 + .035 * max(0, (z - .6) / .12) ** 1.5), z) for z in [.44 + .30 * i / 12 for i in range(13)]], .0042, au, 5) for e in (-1, 1)] + [tube([onb(e * (.024 + .035 * max(0, (z - .6) / .12) ** 1.5), z) for z in [.44 + .30 * i / 12 for i in range(13)]], .0026, au, 4) for e in (-1, 1)]
gb += [tube([onb(e * (.072 + .024 * math.cos(b) * math.cos(t) - .009 * math.sin(b) * math.sin(t)), .605 + .024 * math.cos(b) * math.sin(t) + .009 * math.sin(b) * math.cos(t)) for b in [.785 * i for i in range(9)]], .0024, au, 4) for e in (-1, 1) for t in [1.047 * k for k in range(6)]]
for i in range(6): q = lathe(onb(0, .47 + .036 * i), [(.0075, 0), (.006, .005), (.001, .007)], au, 8); q.rotation_euler = (-1.5708, 0, 0); gb.append(q)
gb += [tube([(.156 * math.cos(a), .003 + .131 * math.sin(a), .455 + dz + .006 * math.sin(3 * a + dz * 200)) for a in [6.2832 * i / 24 for i in range(25)]], .017, FM((.42, .025, .02), .9, 2), 7) for dz in (-.020, .008)]
take('t2', gb, dist=.3); join('torso', ['t1', 't2'], pivot=(0, 0, .42))
# head: broad brow, long muzzle, white cheeks with fur tips, black-tipped ears
BKc, IN = (.020, .014, .012), (.50, .30, .20)
fh = [E_((0, -.01, 1.035), (.205, .190, .178), OR), E_((0, .07, 1.085), (.150, .120, .100), OR, k=.05), L_((0, .12, 1.000), (0, .315, .978), .090, .042, OR, .05), L_((0, .08, .945), (0, .285, .935), .064, .028, WH, .03), cutE((0, .285, .953), (.055, .075, .0030), (-.05, 0, 0), .004, BKc)]
for e in (-1, 1):
    fh += [E_((e * .150, .040, .975), (.085, .095, .085), WH, (0, 0, e * -.4), .05), E_((e * .036, .268, .972), (.036, .050, .030), WH, k=.022), E_((e * .083, .130, 1.105), (.055, .045, .022), OR, (0, e * .25, e * -.35), .025)]
    fh += [L_((e * (.19 + .012 * k), .01 - .035 * k, .965 - .012 * k), (e * (.262 + .004 * k), -.035 - .04 * k, .925 - .015 * k), .038, .006, WH if k < 2 else OR, .022) for k in range(3)]
    fh += [E_((e * .150, -.015, 1.215), (.085, .046, .11), OR, (0, e * .32, 0), .05), L_((e * .175, -.018, 1.27), (e * .212, -.018, 1.410), .058, .008, BKc, .04), cutE((e * .164, .030, 1.262), (.048, .030, .105), (0, e * .30, 0), .016, IN)]
yy = np.linspace(.4, 0, 401); ey_ = float(yy[int(np.argmax(field(fh, np.stack([np.full(401, .090), yy, np.full(401, 1.052)], -1)) < 0))]); fh += [cutE((e * .090, ey_ + .020, 1.052), (.056, .040, .050), (0, 0, e * -.3), .02) for e in (-1, 1)]
def foxp(p, n, c):
    x, y, z = abs(p.x), p.y, p.z
    if sum(c) < .08 and z > 1.2: return (*c, .10, 1)
    if c[0] > .2 and z < 1.15 and c[1] < .45:
        m = smooth(.998, .965, z - .15 * max(0, x - .06)) * smooth(.02, .10, y); c = mixc(c, WH, m); c = mixc(c, WH, .9 * math.exp(-((x - .060) / .020) ** 2 - ((z - 1.118) / .016) ** 2) * (y > .08)); c = mixc(c, (.16, .035, .010), .75 * math.exp(-((x - (.055 + .12 * max(0, .2 - y))) / .013) ** 2) * smooth(.14, .18, y) * smooth(.965, .985, z) * (z < 1.05)); c = mixc(c, (.30, .060, .012), .5 * smooth(.06, 0, x) * (z > 1.0))
    if y < -.03 and z < 1.2 and c[1] < .4: c = mixc(c, (.34, .075, .014), .4)
    return (*c, .11, 1)
sculpt('h1', fh, .0095, 8000, foxp, .11, 1, pivot=(0, 0, .82)); fe_ = [lathe((0, 0, 0), [(.001, -.9), (.55, -.75), (.95, -.2), (1, .15), (.8, .65), (.4, .92), (.001, 1)], FM(BKc, .22), 16)]; fe_[0].scale = (.030, .024, .024); fe_[0].location = (0, .352, .994)
for e in (-1, 1): fe_ += eye((e * .090, ey_ - .030, 1.052), .052, (e * .34, .94, .03), (.30, .115, .014), lambda c, r=.5: FM(c, r), (.20, .050, .010), sc=(.66, .60, .52), ai=.84, ap=.40, up=.70, low=.66, lash=BKc) + [tube([(e * .045, .275, .972 + .010 * (i - 1)), (e * .15, .29, .975 + .032 * (i - 1)), (e * .235, .245, .965 + .055 * (i - 1))], lambda t: .0022 * (1.15 - t), FM(WH, .4), 3) for i in range(3)]
take('h2', fe_, dist=.25); join('head', ['h1', 'h2'], pivot=(0, 0, .82))
take('goggles', [box((0, 0, .8), (.01, .01, .01), FM(BKc))], ao=False)
for s, n in ((-1, 'L'), (1, 'R')):
    ar = limb([(s * .135, 0, .700), (s * .205, .0, .690), (s * .290, .0, .680), (s * .345, 0, .676)], [.062, .056, .050, .052], GR, .03); sculpt('a1', ar, .0085, 1500, lambda p, n_, c: (*[q * (.85 + .35 * noise.noise(p * 9)) for q in c], .09, 2), .09, 2, bump=fold(1.1), clip=lambda g, s=s: s * g[..., 0] - .352)
    ha = [L_((s * .335, 0, .676), (s * .375, .0, .672), .034, .034, OR, .02), E_((s * .400, .004, .668), (.040, .042, .030), BKc, k=.02)] + [q for i in range(4) for q in (L_((s * .420, .004 + .020 * (i - 1.5), .670), (s * .462, .004 + .025 * (i - 1.5), .664), .0145, .0125, BKc, .006), L_((s * .462, .004 + .025 * (i - 1.5), .664), (s * .474, .004 + .026 * (i - 1.5), .645), .0125, .0080, BKc, .004))] + [L_((s * .385, .030, .668), (s * .415, .062, .655), .015, .010, BKc, .01)]
    sculpt('a2', ha, .0070, 1400, lambda p, n_, c: (*mixc(c, BKc, .0), .10, 1), .10, 1); take('a3', [tube([(s * .351, .0535 * math.cos(a), .676 + .0535 * math.sin(a)) for a in [6.2832 * i / 16 for i in range(17)]], .0060, au, 6)], dist=.2); join('arm' + n, ['a1', 'a2', 'a3'], pivot=(s * .13, 0, .70))
    le_ = limb([(s * .080, 0, .42), (s * .084, .004, .33), (s * .085, .0, .235)], [.084, .080, .070], SH, .03); sculpt('l1', le_, .0090, 1500, lambda p, n_, c: (*[q * (.85 + .35 * noise.noise(p * 9)) for q in c], .08, 2), .08, 2, bump=fold(1.2), clip=lambda g: .222 - g[..., 2])
    lg = limb([(s * .085, .0, .26), (s * .085, -.006, .19), (s * .085, .0, .13)], [.050, .041, .040], OR, .02); sculpt('l2', lg, .0080, 700, None, .10, 1)
    bo = [L_((s * .085, -.004, .150), (s * .085, -.004, .075), .054, .052, LE, .02), E_((s * .085, .030, .052), (.054, .095, .040), LE, k=.03), E_((s * .085, .085, .050), (.050, .050, .036), LE, k=.03)]; sculpt('l3', bo, .0090, 1000, lambda p, n_, c: (*[q * (.8 + .5 * noise.noise(p * 16)) for q in c], .42, 0), .42, 0, clip=lambda g: np.maximum(.020 - g[..., 2], g[..., 2] - .168))
    bs = [box((s * .085, .028, .013), (.100, .200, .016), FM((.03, .02, .015), .8), .010), tube([(s * .085 + .0565 * math.cos(a), -.004 + .0565 * math.sin(a), .166) for a in [6.2832 * i / 16 for i in range(17)]], .0075, FM(tuple(x * .6 for x in LE), .5), 6)] + [tube([(s * .085 - .020, .043 + .017 * i, .108 - .013 * i), (s * .085, .050 + .017 * i, .114 - .013 * i), (s * .085 + .020, .043 + .017 * i, .108 - .013 * i)], .0038, FM(WH, .8), 4) for i in range(4)]
    take('l4', bs, dist=.2); join('leg' + n, ['l1', 'l2', 'l3', 'l4'], pivot=(s * .085, 0, .42))
k = mat('strap', (.13, .06, .03), .6); br = mat('brass', (.62, .38, .12), .25)
# tail straight back along -y, bent at runtime; long soft profile
tp = [(0, .045), (.1, .075), (.22, .115), (.36, .145), (.50, .150), (.62, .125), (.72, .085), (.80, .035)]
def tailc(p, n, c): u = -p.y + .035 * math.sin(math.atan2(p.x, p.z) * 7); t = max(0, min(1, (u - .55) / .05)); q = OR if p.z > -.06 else tuple(a * .8 for a in OR); f = 1 + .38 * noise.noise(Vector((p.x * 45, p.y * 12, p.z * 45))); return tuple((a + (b - a) * t) * f for a, b in zip(q, WH))
def rr(u): 
    for (a, x), (b, y) in zip(tp, tp[1:]):
        if u <= b: t = (u - a) / (b - a); t = t * t * (3 - 2 * t); return x + (y - x) * t
    return .03
v, f = [], []; ns, nr = 22, 20
for i in range(ns + 1):
    u = .82 * i / ns
    for j in range(nr): a = 2 * math.pi * j / nr; tuft = 1 + .10 * math.sin(a * 5 + i * 1.3) * (i / ns) + .05 * math.sin(a * 9 - i * 2.1); q = rr(u) * tuft; v.append((q * math.cos(a), -u, q * math.sin(a)))
for i in range(ns): f += [(i * nr + j, i * nr + (j + 1) % nr, (i + 1) * nr + (j + 1) % nr, (i + 1) * nr + j) for j in range(nr)]
v.append((0, -.86, 0)); f += [(ns * nr + j, ns * nr + (j + 1) % nr, len(v) - 1) for j in range(nr)]; take('tail', [obj('tail', v, f, (lambda m: (m.__setitem__('kind', 1), m)[1])(mat('tl', rough=.9)), True)], tailc, ao=False)
# backpack + bedroll + scarf ring
le, ld, cv, rd = mat('le', LE, .55), mat('ld', (.15, .065, .028), .55), mat('cv', (.52, .42, .26), .9), mat('rd', (.36, .025, .018), .95)
b = [box((0, -.185, .58), (.235, .12, .26), le, .035), box((0, -.20, .675), (.245, .145, .09), ld, .03), box((0, -.255, .52), (.15, .05, .11), ld, .02)]
for s in (-1, 1): b += [box((s * .06, -.277, .645), (.022, .012, .10), cv, .004), box((s * .06, -.285, .61), (.032, .012, .03), br, .004), tube([(s * .09, -.14, .70), (s * .10, -.03, .775), (s * .11, .09, .72), (s * .12, .125, .58), (s * .12, .05, .47), (s * .10, -.12, .46)], .016, ld, 6)]
o = lathe((-.16, -.19, .765), [(.001, 0), (.05, 0), (.052, .02), (.052, .30), (.05, .32), (.001, .32)], cv, 14); o.rotation_euler = (0, math.pi / 2, 0); b.append(o)
for x in (-.08, .08): o = lathe((x, -.19, .765), [(.055, -.012), (.057, 0), (.055, .012)], ld, 14); o.rotation_euler = (0, math.pi / 2, 0); b.append(o)
b += [tube([(.13 * math.cos(a), .115 * math.sin(a), .80 + .012 * math.sin(a * 3)) for a in [i * 2 * math.pi / 18 for i in range(20)]], lambda t: .042 + .006 * math.sin(t * 40), rd, 9)]; take('pack', b, pivot=(0, 0, .42))
# chechia: red felt cap with its dark blue tassel
fe, ta = (lambda m: (m.__setitem__('kind', 2), m)[1])(mat('fe', (.42, .018, .022), .95)), mat('ta', (.012, .02, .07), .8); ch = [lathe((0, 0, 1.19), [(.168, -.02), (.172, 0), (.166, .05), (.155, .125), (.140, .150), (.10, .160), (.001, .162)], fe, 32), lathe((0, 0, 1.352), [(.012, -.004), (.012, .02), (.001, .022)], ta, 8)]
for i in range(16): a = -1.9 + .05 * (i % 4) + .03 * (i // 4); ch.append(tube([(0, 0, 1.365), (.10 * math.cos(a), .10 * math.sin(a), 1.362), (.168 * math.cos(a), .168 * math.sin(a), 1.32), (.185 * math.cos(a) + .004 * (i % 5 - 2), .185 * math.sin(a), 1.20 - .01 * (i % 3))], .006, ta, 4))
take('chechia', ch, pivot=(0, 0, .82))
# ------------------------------------------------------------------ boards
def board(L, W_, th, col, nose=.22, flat=0):
    v, f = [], []; n = 40; m = 56
    for i in range(n + 1):
        u = i / n; y = L * (u - .5); e = 2 * u - 1; w = W_ / 2 * (1 - abs(e) ** (2.4 if e < 0 else 2.0) * .97) ** (.62 if not flat else .45); z = nose * max(0, e - .15) ** 2 + nose * .45 * max(0, -e - .4) ** 2
        for j in range(m): a = 2 * math.pi * j / m; v.append((w * math.copysign(abs(math.cos(a)) ** .8, math.cos(a)), y, z + th / 2 * math.sin(a) + th / 2))
    for i in range(n): f += [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for j in range(m)]
    f += [tuple(range(m)), tuple(range(n * m + m - 1, n * m - 1, -1))]; return obj('b', v, f, mat('bd', rough=.45), True)
def surfc(p, n, c): x, y = p.x, p.y; c = (.62, .075, .045); d = abs(abs(x) - .10 - .05 * y); c = (.70, .56, .36) if d < .018 or abs(x) < .009 else c; c = (.05, .30, .33) if y > .52 + .5 * abs(x) and y < .62 + .5 * abs(x) else c; return c
take('surf', [board(1.75, .52, .05, None)], surfc, pivot=(0, 0, 0)); 
fin = mat('fin', (.05, .22, .25), .2); take('fins', [obj('f', [(x - .004, -.62, .01), (x - .004, -.78, .01), (x - .004, -.86, -.16), (x + .004, -.62, .01), (x + .004, -.78, .01), (x + .004, -.86, -.16)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], fin) for x in (-.1, 0, .1)])
def skc(p, n, c): g = 1 + .25 * noise.noise(Vector((p.x * 40, p.y * 3, 0))); return tuple(q * g for q in ((.34, .17, .07) if abs(p.x) < .17 - .3 * max(0, abs(p.y) - .5) else (.55, .34, .10)))
d = board(1.25, .42, .045, None, .2, 1); d.location.z = .17; tr = [d] 
take('deck', [d], skc); tr = []
for y in (-.40, .40): tr += [box((0, y, .135), (.1, .14, .07), br, .01), box((0, y, .10), (.44, .035, .035), br, .01)]
take('trucks', tr)
w = lathe((0, 0, 0), [(.02, -.045), (.085, -.045), (.10, -.03), (.10, .03), (.085, .045), (.02, .045)], mat('wh', (.12, .085, .06), .5), 20); w2 = lathe((0, 0, 0), [(.001, -.05), (.05, -.05), (.05, .05), (.001, .05)], br, 12); w.rotation_euler = w2.rotation_euler = (0, math.pi / 2, 0); take('wheel', [w, w2])
# ------------------------------------------------------------------ da Vinci wing: ribs + sagging canvas
wd = mat('wd', (.33, .17, .07), .5); cl = mat('cl', (.90, .66, .30), .9); v, f, cc = [], [], []; SP, nr, ns = 2.9, 8, 64
def wing(s, u, t): # u span 0..1, t chord 0 lead..1 trail
    x = SP * u; lead = .42 - .30 * u ** 2 - .36 * max(0, u - .6) ** 1.5; rib = abs(((u * nr) % 1) - .5) * 2; ch = (1.25 * (1 - u) ** .62 + .03) * (1 - .17 * (1 - rib ** 2.2)); z = .26 * math.sin(u * math.pi * .62) - .42 * u ** 3 + .10 * math.sin(math.pi * t) * (1 - u * .5) - .05 * (1 - rib ** 2) * math.sin(math.pi * t); return (s * x, lead - ch * t, z)
for s in (-1, 1):
    b = len(v); v += [wing(s, i / ns, j / 8) for i in range(ns + 1) for j in range(9)]
    for i in range(ns):
        for j in range(8): q = (b + i * 9 + j, b + i * 9 + j + 1, b + (i + 1) * 9 + j + 1, b + (i + 1) * 9 + j); f.append(q if s < 0 else q[::-1])
def clc(p, n, c):
    u = min(1, abs(p.x) / SP); rib = abs(((u * nr) % 1) - .5) * 2; k = (.72 + .28 * (1 - rib ** 6)) * (1 + .10 * noise.noise(p * 9)) * (1 - .18 * max(0, noise.noise(p * 2.3))); tr = p.y - (.42 - .3 * u ** 2); edge = 1
    c = (.90, .60, .26) if u < .93 else (.62, .16, .06); return tuple(x * k for x in c)
take('wing', [obj('w', v, f, cl, True)], clc, ao=False); rb = []
for s in (-1, 1):
    for i in range(nr + 1): u = min(.995, i / nr); rb.append(tube([tuple(a + b for a, b in zip(wing(s, u, t / 5), (0, 0, -.012))) for t in range(6)], lambda t: .017 * (1 - .5 * t) * (1 - .4 * u), wd, 5))
    rb.append(tube([wing(s, i / 14, 0) for i in range(15)], lambda t: .03 - .018 * t, wd, 6)); rb.append(tube([(0, .1, -.62), wing(s, .42, .25)], .008, wd, 4)); rb.append(tube([(s * .05, .05, .0), (s * .22, .18, -.52)], .016, wd, 5))
rb.append(tube([(-.3, .18, -.52), (.3, .18, -.52)], .018, wd, 6)); take('wingrig', rb, ao=False)
# ------------------------------------------------------------------ collectible paper/iron lantern
gl = mat('gl', (1, .55, .15), .5, emit=(1, .62, .22, 3)); ir = mat('ir', (.05, .035, .025), .45, .5); ls = [lathe((0, 0, 0), [(.10, -.17), (.17, -.08), (.18, .04), (.12, .15)], gl, 10)]
for i in range(6): a = i * math.pi / 3; ls.append(tube([(q * math.cos(a), q * math.sin(a), z) for q, z in ((.11, -.18), (.185, -.08), (.195, .04), (.13, .16))], .011, ir, 5))
ls += [lathe((0, 0, 0), [(.001, -.22), (.12, -.20), (.13, -.17), (.10, -.16)], ir, 12), lathe((0, 0, 0), [(.155, .14), (.15, .17), (.06, .24), (.02, .26), (.001, .27)], ir, 12), tube([(.05 * math.cos(a), 0, .30 + .05 * math.sin(a)) for a in [i * math.pi / 5 for i in range(11)]], .008, ir, 4)]; take('lantern', ls, ao=False)
# ------------------------------------------------------------------ obstacles
def rock(name, seed, sc, beds=.05):
    """split boulder: flat broken faces with worn edges, and beds of harder and softer stone"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); q_ = random.Random(seed); pl = []
    for i in range(15): a, z = i * 2.4 + q_.uniform(-.5, .5), 1 - 2 * (i + .5) / 15 + q_.uniform(-.12, .12); w = math.sqrt(max(0, 1 - z * z)); pl.append((Vector((w * math.cos(a), w * math.sin(a), z)).normalized(), q_.uniform(.70, .98)))
    hh = {}
    for q in bm.verts:
        p = q.co.copy(); d = [h / max(.08, p.dot(n)) for n, h in pl if p.dot(n) > .08]; m = min(d); rr = -math.log(sum(math.exp(-(x - m) * 26) for x in d)) / 26 + m; P_ = p * rr; n1 = noise.noise(P_ * 1.7 + Vector((seed, 0, 0))); b = (P_.z * 5.5 + n1 * 1.1 + P_.x * .5) % 1; led = (min(b / .7, 1) - max(0, (b - .7) / .3)) * (1 if math.floor(P_.z * 5.5 + n1 * 1.1 + P_.x * .5) % 3 else .3)
        rr += beds * (led - .5) * (1 - abs(p.z) ** 3) + .045 * noise.noise(P_ * 4.2) + .020 * noise.noise(P_ * 11); q.co = Vector((p.x * sc[0], p.y * sc[1], p.z * sc[2])) * rr
    me = bpy.data.meshes.new('r'); bm.to_mesh(me); me.materials.append(mat('rk', (1, 1, 1), .75)); me.shade_smooth(); o = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .024
    take(name, [o], lambda p, n, c: tuple((.66 + .34 * max(0, n.z)) * (.5 + .5 * min(1, max(0, (p.z + .1) / .5))) * (1 + .22 * noise.noise(p * 3 + Vector((seed, 1, 2)))) for _ in c), dist=.7)
rock('rock1', 1.7, (1.15, 1, 1.0)); rock('rock2', 5.2, (1.5, 1.2, .75), .07); rock('rock3', 9.4, (.8, .8, 1.6), .06)
# prickly pear: flat pads grown one on another, fruit along the rims; felt dots on the skin
def pricklypear():
    q_ = random.Random(12); gr_, fr_ = mat('pg1', (.13, .23, .075), .6), [mat('pf1', (.62, .20, .05), .5), mat('pf2', (.70, .42, .06), .5), mat('pf3', (.45, .05, .07), .5)]; out = []
    def pad(M, h, lv):
        n, m = 7, 4; v, f = [], []; w, t = h * .36, h * .060
        for j in range(m + 1):
            a = math.pi * j / m; z = h * (.5 - .5 * math.cos(a)); e = math.sin(a) ** .8 * (.72 + .45 * z / h)
            for i in range(n): b = 2 * math.pi * i / n; v.append(M @ Vector((w * e * math.cos(b), t * e * math.sin(b) * (1 + .5 * (1 - z / h)), z)))
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; out.append(obj('pad', v, f, gr_, True))
        tip = M @ Vector((0, 0, h))
        for i in range(q_.randint(1, 3) if lv > 1 else 0):
            a = q_.uniform(-1.1, 1.1); p = M @ Vector((w * 1.05 * math.sin(a), 0, h * (.56 + .46 * math.cos(a)))); ax = (M.to_3x3() @ Vector((math.sin(a), 0, math.cos(a)))).normalized(); o = lathe((0, 0, 0), [(.014, 0), (.028, .03), (.020, .066), (.001, .062)], q_.choice(fr_), 4); o.rotation_euler = ax.to_track_quat('Z', 'Y').to_euler(); o.location = p; out.append(o)
        if lv < 3:
            for i in range([3, 2][lv] if lv < 2 else q_.randint(0, 1)):
                a = (-.95, .85, .05)[i] + q_.uniform(-.25, .25); base = Vector((w * .9 * math.sin(a), 0, h * (.55 + .41 * math.cos(a)))); pad(M @ Matrix.Translation(base) @ Euler((q_.uniform(-.5, .5), a * .75, q_.uniform(-1.1, 1.1))).to_matrix().to_4x4(), h * q_.uniform(.72, .92), lv + 1)
    for x, y, rz, h in ((0, 0, .2, .55), (-.50, .2, 1.3, .48), (.48, -.1, -.7, .47)): pad(Matrix.Translation((x, y, -.04)) @ Euler((q_.uniform(-.15, .15), q_.uniform(-.25, .25), rz)).to_matrix().to_4x4(), h, 1 if h < .49 else 0)
    def col(p, n, c):
        if c[0] > .3: return c
        k = .75 + .30 * min(1, max(0, p.z / 1.2)) + .25 * noise.noise(p * 5); d = 1.5 if (int(abs(p.x * 61)) + int(abs(p.z * 53))) % 5 == 0 else 1; return (c[0] * k * d, c[1] * k * d, c[2] * k * d)
    return out, col
o_, c_ = pricklypear(); take('cactus', o_, c_, dist=.5)
tk_, st_, dk_ = mat('tk_', (.60, .61, .60), .5), mat('st_', (.20, .20, .21), .5, .5), mat('dk_', (.07, .12, .24), .5)
take('tank', [lathe((0, 0, .45), [(.001, 0), (.62, 0), (.64, .05), (.64, .38), (.66, .40), (.64, .42), (.64, .80), (.66, .82), (.64, .84), (.64, 1.15), (.50, 1.30), (.20, 1.36), (.20, 1.42), (.001, 1.43)], tk_, 14)] + [box((a * .42, b * .42, .22), (.08, .08, .46), st_) for a in (-1, 1) for b in (-1, 1)] + [tube([(.66, 0, .55), (.80, 0, .52), (.80, 0, -.02)], .025, st_, 5)])
ds = lathe((0, 0, 0), [(.001, 0), (.18, .025), (.34, .09), (.44, .16), (.45, .165), (.34, .105), (.001, .015)], mat('dw', (.55, .55, .53), .55), 16); ds.rotation_euler = (-1.0, 0, 0); ds.location = (0, .05, .75); take('dish', [ds, tube([(0, -.02, -.02), (0, -.02, .72)], .025, st_, 5), tube([(0, .30, .55), (0, .46, 1.04)], .012, st_, 4), box((0, .46, 1.05), (.05, .09, .05), dk_)])
take('aerial', [tube([(0, 0, 0), (0, 0, 2.6)], .018, st_, 5), tube([(0, -.5, 2.45), (0, .55, 2.45)], .012, st_, 4)] + [tube([(-.32 + .02 * i, -.45 + .16 * i, 2.45), (.32 - .02 * i, -.45 + .16 * i, 2.45)], .007, st_, 3) for i in range(7)], ao=False)
bl = mat('bl', (.018, .018, .022), .12); gd = mat('gd', (.72, .42, .10), .3); rv = mat('rv', (.38, .02, .025), .8); h, rim = hull(8.6, 1.35, .62, 1.25, bl)
go = [h, tube([a for a, _ in rim], .032, gd, 6), tube([b for _, b in rim], .032, gd, 6), box((0, 0, .18), (.9, 5, .04), wd), box((0, -.9, .48), (.95, .6, .14), rv, .05), box((0, -1.2, .75), (.95, .12, .6), rv, .05), box((0, 1.0, .45), (.85, .4, .08), rv, .03)]
go += [tube([(0, 4.2, 1.75), (0, 4.5, 2.1), (0, 4.62, 2.55), (0, 4.45, 2.85)], lambda t: .07 - .03 * t, mat('sil', (.6, .6, .6), .2), 8)] + [box((0, 4.72 - .02 * i, 2.0 + .13 * i), (.03, .2, .06), mat('sil', (.6, .6, .6), .2)) for i in range(6)]; take('gondola', go, dist=.9)
pb = mat('pb', (.10, .22, .25), .5); h, rim = hull(4.6, 1.5, .7, .38, pb); bo = [h, tube([a for a, _ in rim], .04, wd, 6), tube([b for _, b in rim], .04, wd, 6), box((0, .6, .5), (1.35, .3, .05), wd), box((0, -.7, .5), (1.35, .3, .05), wd)]; bo += [lathe((.1, 1.3, .15), [(.001, .6), (.26, .55), (.3, .3), (.26, .0)], wd, 12), box((-.15, -1.3, .42), (.6, .5, .4), wd, .02)]; take('boat', bo, dist=.8)
pt_, pw_, pr_ = mat('ptb', (.025, .16, .46), .45), mat('ptw', (.70, .69, .65), .6), mat('ptr', (.55, .05, .04), .5); h, rim = hull(4.6, 1.5, .7, .5, pw_); take('boatT', [h, tube([a for a, _ in rim], .065, pt_, 6), tube([b for _, b in rim], .065, pt_, 6), box((0, .7, .5), (1.35, .3, .05), pt_), box((0, -.6, .5), (1.35, .3, .05), pt_), box((0, 1.55, .58), (.9, .9, .05), pt_), tube([(0, 1.3, .2), (0, 1.3, 2.2)], .04, wd, 6), box((0, -1.3, .42), (.6, .5, .4), pr_, .02)], dist=.8)
ba = mat('ba', (.36, .19, .085), .6); o = lathe((0, 0, 0), [(.001, 0), (.34, 0), (.43, .28), (.46, .5), (.43, .72), (.34, 1.0), (.001, 1.0)], ba, 20); bb = [o] + [lathe((0, 0, z), [(q, -.04), (q + .012, -.03), (q + .012, .03), (q, .04)], ir, 20) for z, q in ((.12, .385), (.34, .445), (.66, .445), (.88, .385))]; take('barrel', bb, lambda p, n, c: tuple(x * (.7 + .3 * (abs((math.atan2(p.y, p.x) * 20 / 6.283) % 1 - .5) < .4)) * (1 + .3 * noise.noise(Vector((p.x * 14, p.y * 14, p.z * 2)))) for x in c))
cb = [box((0, 0, .5), (.96, .96, .96), ba)] + [box((a * .46, b * .46, .5), (.1, .1, 1.02), wd, .01) for a in (-1, 1) for b in (-1, 1)] + [box((0, b * .46, z), (1.0, .1, .1), wd, .01) for b in (-1, 1) for z in (.05, .95)] + [box((b * .46, 0, z), (.1, 1.0, .1), wd, .01) for b in (-1, 1) for z in (.05, .95)] + [box((0, b * .485, .5), (1.25, .05, .1), wd, .01, (0, .785, 0)) for b in (-1, 1)]; take('crate', cb, lambda p, n, c: tuple(x * (1 + .3 * noise.noise(Vector((p.x * 3, p.y * 20, p.z * 20)))) for x in c))
# crocodile: blob body + ridge
CR, CB = (.085, .105, .045), (.30, .29, .15); pr = [((0, -2 + .28 * i, .05 + .02 * i * (i < 8)), (.10 + .035 * i - .0008 * i * i, .25, .09 + .022 * i - .0006 * i * i), (0, 0, 0), CR) for i in range(13)] + [((0, 1.75, .25), (.36, .42, .24), (0, 0, 0), CR), ((0, 2.25, .24), (.25, .5, .13), (-.05, 0, 0), CR), ((0, 2.75, .25), (.17, .35, .10), (0, 0, 0), CR), ((0, 3.02, .32), (.12, .1, .07), (0, 0, 0), CR), ((0, 2.3, .08), (.22, .75, .07), (0, 0, 0), CB)]
pr += [((s * .2, 1.72, .5), (.10, .13, .10), (0, 0, 0), CR) for s in (-1, 1)] + [((s * .5, .9, .05), (.2, .14, .12), (0, s * .5, 0), CR) for s in (-1, 1)] + [((s * (.14 + .05 * (i % 2)), -1.6 + .22 * i, .17 + .035 * i - .0009 * i * i), (.05, .09, .08), (0, 0, 0), (.055, .07, .03)) for i in range(14) for s in (-1, 1)]
blob('croc', pr, .035, 2, .4, gloss=.55); ey = mat('ey', (.75, .48, .05), .1); wt = mat('wt', (.8, .76, .6), .4)
take('crocx', [lathe((s * .25, 1.80, .53), [(.001, -.07), (.05, -.05), (.07, 0), (.05, .05), (.001, .07)], ey, 10) for s in (-1, 1)] + [lathe((s * (.225 - .05 * i / 7), 2.1 + .13 * i, .17), [(.022, .03), (.001, -.07)], wt, 5) for i in range(7) for s in (-1, 1)], ao=False)
# lily pad with upturned rim, lotus
v, f = [(0, 0, .02)], []; n = 40
for q, z in ((.5, .03), (.9, .03), (1.0, .05), (1.04, .14)):
    for i in range(n + 1): a = .12 + (2 * math.pi - .24) * i / n; v.append((q * math.cos(a) * (1 + .02 * math.sin(a * 6)), q * math.sin(a), z))
f += [(0, 1 + i, 2 + i) for i in range(n)]; f += [(1 + j * (n + 1) + i, 1 + (j + 1) * (n + 1) + i, 2 + (j + 1) * (n + 1) + i, 2 + j * (n + 1) + i) for j in range(3) for i in range(n)]
take('lily', [obj('l', v, f, mat('ll', (.13, .25, .05), .35), True)], lambda p, n, c: tuple(x * (.75 + .5 * abs(math.sin(math.atan2(p.y, p.x) * 11)) ** .3) * (1 if p.z < .1 else 1.3) for x in c) if p.z < .1 else (.35, .16, .09), ao=False)
pk = mat('pk', (.85, .35, .48), .5); lo = []
for ring, (nn, tilt, L) in enumerate(((9, .35, .30), (8, .8, .28), (6, 1.2, .22))):
    for i in range(nn): a = 6.283 * i / nn + ring * .3; o = obj('pe', [(-.02, 0, 0), (.02, 0, 0), (-.07, L * .5, .03), (.07, L * .5, .03), (0, L, .10), (0, L * .5, -.01)], [(0, 1, 5), (0, 5, 2), (1, 3, 5), (2, 5, 4), (5, 3, 4)], pk); o.rotation_euler = (tilt, 0, a); o.location = (0, 0, .06); lo.append(o)
take('lotus', lo + [lathe((0, 0, .08), [(.05, 0), (.06, .08), (.001, .09)], gd, 10)], ao=False)
# Tunisian pottery, camel, minaret finial
po, pg, pw = mat('po', (.42, .19, .085), .7), mat('pg', (.04, .20, .12), .2), mat('pw', (.62, .56, .44), .5)
def jar(x, y, s, m, k=0): 
    pr = [(.001, 0), (.16, 0), (.30, .22), (.36, .48), (.30, .74), (.14, .90), (.12, 1.0), (.18, 1.06), (.14, 1.07), (.10, .98)] if k == 0 else [(.001, 0), (.2, 0), (.38, .16), (.44, .36), (.38, .56), (.30, .62), (.34, .66), (.28, .66), (.001, .5)]
    o = lathe((x, y, 0), [(a * s, b * s) for a, b in pr], m, 15); r_ = [o]
    if k == 0: r_ += [tube([(x + e * .13 * s, y, .96 * s), (x + e * .30 * s, y, .98 * s), (x + e * .36 * s, y, .82 * s), (x + e * .29 * s, y, .68 * s)], .03 * s, m, 5) for e in (-1, 1)]
    return r_
def jc(p, n, c): z = p.z; b = math.sin(math.atan2(p.y, p.x) * 9 + z * 20); k = 1 + .15 * noise.noise(p * 12); return tuple(q * k for q in ((.05, .12, .34) if c[0] > .55 and (.40 < z < .52 and b > -.2 or abs(z - .60) < .02 or abs(z - .34) < .02) else c))
take('jars', jar(-.32, 0, .85, po) + jar(.36, .1, .95, pg, 1) + jar(.05, -.42, .78, pw) + jar(.05, .42, .62, po, 1), jc); take('jarbig', jar(0, 0, 1.75, po) + jar(-.75, .12, 1.0, pw) + jar(.72, -.1, 1.05, pg, 1), jc)
CA, CD, CP = (.42, .245, .105), (.20, .10, .038), (.52, .35, .19)
cb_ = [E_((0, -.10, 1.56), (.335, .74, .350), CA), E_((0, -.10, 1.90), (.215, .36, .30), CA, k=.16), E_((0, .52, 1.53), (.270, .32, .335), CA, k=.08), E_((0, -.66, 1.53), (.255, .24, .290), CA, k=.08)]
for s in (-1, 1): cb_ += [E_((s * .15, .58, 1.42), (.125, .17, .27), CA, (.1, 0, 0), .06), E_((s * .16, -.62, 1.40), (.130, .20, .28), CA, (-.15, 0, 0), .06)]
cn = curve([(0, .74, 1.50), (0, 1.02, 1.36), (0, 1.32, 1.46), (0, 1.56, 1.78), (0, 1.72, 2.12), (0, 1.84, 2.36)], 12); cb_ += limb(cn, [.205, .180, .158, .142, .132, .124, .117, .111, .106, .101, .098, .097, .100], CA, .06)
cb_ += [L_(cn[i], np.array(cn[i]) + np.array([0, .03 * math.sin(i * 2), -.17 - .03 * math.sin(i * 1.7)]), .060, .012, CD, .04) for i in range(2, 9)] + [E_((0, -.10 + .09 * (i - 2), 2.165 - .02 * abs(i - 2)), (.055, .060, .060), CD, k=.04) for i in range(5)]
ch_ = [E_((0, 1.875, 2.425), (.100, .140, .108), CA, k=.05), L_((0, 1.94, 2.42), (0, 2.155, 2.355), .088, .066, CA, .04), E_((0, 2.185, 2.345), (.068, .062, .056), CP, k=.03), E_((0, 2.155, 2.285), (.046, .062, .027), CP, k=.02), L_((0, 1.92, 2.36), (0, 2.12, 2.295), .060, .036, CA, .04), E_((0, 1.845, 2.525), (.070, .085, .040), CD, k=.03), cutE((0, 2.235, 2.302), (.05, .034, .005), k=.006, col=CD)]
for s in (-1, 1): ch_ += [E_((s * .028, 2.232, 2.322), (.033, .028, .033), CP, k=.010), E_((s * .066, 1.955, 2.480), (.038, .060, .030), CA, k=.03), cutE((s * .038, 2.238, 2.362), (.017, .018, .006), (0, s * .6, s * .4), .008, (.03, .02, .015)), E_((s * .106, 1.795, 2.500), (.028, .032, .055), CA, (.2, s * .75, 0), .03), cutE((s * .120, 1.813, 2.508), (.013, .017, .034), (.2, s * .75, 0), .01, CD)]
cb_ += ch_ + [L_((0, -.86, 1.58), (0, -.95, 1.34), .038, .024, CA, .04), L_((0, -.95, 1.34), (0, -.93, 1.08), .026, .034, CD, .02), L_((0, -.93, 1.08), (0, -.91, .98), .034, .008, CD, .02)]
for s in (-1, 1): # front and hind legs: forearm, calloused knee, cannon, broad soft foot
    cb_ += limb([(s * .175, .60, 1.28), (s * .180, .60, 1.05), (s * .185, .605, .70)], [.125, .100, .064], CA, .05) + [E_((s * .185, .622, .635), (.066, .066, .078), CD, k=.03)] + limb([(s * .185, .600, .58), (s * .187, .595, .22), (s * .187, .605, .12)], [.050, .043, .052], CA, .03)
    cb_ += limb([(s * .180, -.60, 1.28), (s * .185, -.545, 1.02), (s * .188, -.645, .70)], [.150, .115, .064], CA, .06) + [E_((s * .188, -.665, .650), (.056, .072, .078), CA, k=.03)] + limb([(s * .188, -.655, .60), (s * .188, -.625, .24), (s * .188, -.610, .12)], [.050, .043, .052], CA, .03)
    cb_ += [q for y in (.635, -.580) for q in (E_((s * .188, y, .055), (.088, .118, .055), CP, k=.03), L_((s * .188 - .034, y + .08, .035), (s * .188 - .036, y + .135, .025), .032, .020, CD, .015), L_((s * .188 + .034, y + .08, .035), (s * .188 + .036, y + .135, .025), .032, .020, CD, .015))]
def camp(p, n, c): c = mixc(c, CD, .30 * smooth(.25, .9, n.z) * (p.z > 1.5) + .35 * smooth(.10, .35, noise.noise(p * 5))); return (*mixc(c, CP, .55 * smooth(-.1, -.9, n.z) * (p.z > 1)), .09, .9)
sculpt('c1', cb_, .0215, 13500, camp, .09, .9, mix=.05, clip=lambda g: .004 - g[..., 2]); ce_ = []
for s in (-1, 1):
    ce_ += eye((s * .078, 1.985, 2.450), .033, (s * .78, .62, .02), (.07, .032, .012), lambda c, r=.5: FM(c, r), CA, sc=(.16, .11, .08), ai=1.0, ap=.5, slit=1.3, up=.62, low=.62, lash=(.02, .015, .012), seg=12)
    for i in range(5): a = .5 + .5 * i; b = (s * (.092 + .016 * math.sin(a)), 2.005 - .032 * math.cos(a), 2.470); ce_.append(tube([b, (b[0] + s * .026, b[1] + .012, b[2] + .006), (b[0] + s * .040, b[1] + .014, b[2] + .018)], lambda t: .0026 * (1.1 - t), FM((.02, .015, .012), .6), 3))
take('c2', ce_, dist=.2); join('camel', ['c1', 'c2'])
# saddle: striped wool blankets over the hump, cushioned seat with a carved pommel, bags with tassels, halter
CR_, RW, BW = (.60, .50, .34), (.36, .030, .022), (.045, .075, .22)
def shell_(g, x=.030): return field([q if q[0] == 'l' else (*q[:2], q[2] + x, *q[3:]) for q in cb_[:8]], g)
def blanket(nm, g_, col, y0, y1, zb, kind, tris): sculpt(nm, [(*q[:2], q[2] + g_, *q[3:5], q[5]) if 0 else ('e', q[1], q[2] + g_, q[3], col, q[5]) for q in cb_[:8]], .0235, tris, lambda p, n, c: (*[q * (.85 + .3 * noise.noise(p * 5)) for q in c], .07, kind), .07, kind, clip=lambda g: np.maximum(np.maximum(y0 - g[..., 1], g[..., 1] - y1), zb + .012 * np.sin(g[..., 1] * 30) - g[..., 2]), bump=lambda g: .004 * np.sin(g[..., 1] * 26 + 3 * np.sin(g[..., 2] * 9)))
blanket('s1', .020, RW, -.62, .36, 1.36, 2, 2200); blanket('s2', .036, CR_, -.52, .26, 1.46, 2, 1800); sb_ = []
def over(y, g_=.040, n=22, zb=1.47): # a line across the back, following the blanket
    o = []
    for i in range(n + 1):
        a = -2.05 + 4.10 * i / n; r = np.linspace(.0, 1.0, 201); pt = np.stack([r * math.sin(a), np.full(201, y), 1.55 + r * math.cos(a)], -1); d = field([('e', q[1], q[2] + g_, q[3], q[4], q[5]) for q in cb_[:8]], pt); k = int(np.argmax(d > 0)); q = pt[k]
        if q[2] > zb: o.append(tuple(q))
    return o
for y, c, r in ((-.50, RW, .012), (-.44, BW, .009), (-.39, RW, .006), (-.30, BW, .010), (-.25, (.52, .30, .07), .006), (.24, RW, .012), (.18, BW, .009), (.13, RW, .006), (.05, BW, .010), (0, (.52, .30, .07), .006)): sb_.append(tube(over(y), r, FM(c, .9, 2), 5))
for s in (-1, 1):
    for i in range(20): y = -.60 + .049 * i; q = over(y, .024, 40, 1.365); q = q[-1] if s > 0 else q[0]; sb_.append(tube([q, (q[0] + s * .006, y, q[2] - .05), (q[0] + s * .002, y + .006, q[2] - .115)], lambda t: .009 - .003 * t, FM((RW, CR_, BW)[i % 3], .9, 2), 4))
st_ = [E_((0, -.13, 2.235), (.215, .255, .060), RW, k=.03), E_((0, .085, 2.285), (.155, .060, .085), RW, k=.05), E_((0, -.355, 2.290), (.185, .060, .095), RW, k=.05), E_((0, -.13, 2.335), (.15, .165, .045), RW, k=.05)][:3]
for q in st_: q[1][2] -= .0
sculpt('s3', st_, .0170, 1400, lambda p, n, c: (*[q * (.85 + .3 * noise.noise(p * 6)) for q in c], .09, 2), .09, 2)
wd_ = FM((.20, .085, .032), .45); au = FM((.60, .36, .07), .30); sb_ += [tube([(-.15, .125, 2.26), (-.10, .135, 2.36), (0, .14, 2.395), (.10, .135, 2.36), (.15, .125, 2.26)], .022, wd_, 8), lathe((0, .14, 2.40), [(.020, 0), (.016, .03), (.030, .055), (.022, .085), (.001, .095)], au, 12), tube([(-.17, -.40, 2.27), (-.11, -.415, 2.40), (0, -.42, 2.44), (.11, -.415, 2.40), (.17, -.40, 2.27)], .022, wd_, 8)]
sb_ += [tube([onl for onl in [(.208 * math.cos(a), -.13 + .248 * math.sin(a), 2.245 + .0 * a)]] + [(.208 * math.cos(b), -.13 + .248 * math.sin(b), 2.245) for b in [6.2832 * i / 22 for i in range(1, 23)]], .008, au, 5) for a in (0,)]
for s in (-1, 1): # woven bags
    nm = 'bg%d' % (s > 0); sculpt(nm, [E_((s * .415, -.14, 1.40), (.075, .20, .165), BW), E_((s * .410, -.14, 1.30), (.090, .185, .11), BW, k=.06)], .0185, 620, lambda p, n, c: (*((.52, .30, .07) if abs(p.z - 1.47) < .014 else RW if abs(p.z - 1.40) < .035 else CR_ if abs(p.z - 1.345) < .010 else c), .07, 2), .07, 2)
    sb_ += [tube([(s * .30, -.14 + dy, 1.80), (s * .385, -.14 + dy, 1.66), (s * .42, -.14 + dy, 1.52)], .012, FM((.14, .06, .03), .6), 6) for dy in (-.12, .12)] + [lathe((s * .44, -.14 + dy, 1.215), [(.001, .03), (.014, .025), (.016, .010), (.012, .0), (.020, -.07), (.001, -.075)], FM((RW, (.52, .30, .07))[int(dy * 100) % 2], .9, 2), 7) for dy in (-.14, -.05, .05, .14)]
hl = FM((.34, .030, .022), .8, 2); sb_ += [tube([(.083 * math.cos(a), 2.075 + .012 * math.sin(a), 2.345 + .083 * math.sin(a)) for a in [6.2832 * i / 16 for i in range(17)]], .0095, hl, 6), tube([(.118 * math.cos(a), 1.865 - .05 * math.sin(a), 2.425 + .128 * math.sin(a)) for a in [6.2832 * i / 18 for i in range(19)]], .0095, hl, 6)]
for s in (-1, 1): sb_ += [tube([(s * .083, 2.075, 2.345), (s * .112, 1.865, 2.415)], .008, hl, 6), tube([tuple(q) for q in curve([(s * .085, 2.07, 2.33), (s * .20, 1.55, 2.02), (s * .19, .85, 1.99), (s * .08, .12, 2.33)], 14)], .0065, hl, 5), lathe((s * .095, 2.07, 2.325), [(.001, .03), (.014, .025), (.012, .0), (.020, -.06), (.001, -.065)], FM((.52, .30, .07), .9, 2), 7)]
take('s4', sb_, dist=.25); join('saddle', ['s1', 's2', 's3', 'bg0', 'bg1', 's4'])
pk, pd, bk = mat('fp', (.80, .30, .30), .7), mat('fd', (.62, .07, .10), .7), mat('fb', (.03, .03, .03), .5); b_ = lathe((0, 0, 0), [(.001, -.42), (.09, -.34), (.17, -.12), (.17, .08), (.10, .26), (.001, .36)], pk, 14); b_.rotation_euler = (-1.35, 0, 0); b_.location = (0, 0, 1.0)
nk = [(0, .28, 1.08), (0, .46, 1.10), (0, .58, 1.26), (0, .52, 1.46), (0, .42, 1.62), (0, .46, 1.80), (0, .58, 1.84)]
take('flamingo', [b_, tube(nk, .038, pk, 8), lathe((0, .60, 1.79), [(.001, -.05), (.05, -.02), (.05, .03), (.001, .07)], pk, 10), tube([(0, .64, 1.82), (0, .74, 1.78), (0, .77, 1.70)], .022, bk, 6), tube([(.06, 0, .9), (.06, .03, .5), (.06, -.02, -.1)], .014, pd, 5), tube([(-.06, 0, .9), (-.06, -.05, .5), (-.06, .02, -.1)], .014, pd, 5)] + [lathe((s_ * .13, -.10, 1.02), [(.001, -.02), (.11, 0), (.001, .02)], pd, 10) for s_ in (-1, 1)], dist=.5)
# ---- monuments: fluted columns of the Antonine baths, painted souk columns
def leafring(n, r0, z0, h, out, m, w=.24, off=0):
    o_ = []
    for i in range(n):
        a = 6.2832 * (i + off) / n; pr = [(0, 0, w), (.03, h * .45, w), (out * .35, h * .8, w * .85), (out, h * .97, w * .55), (out * 1.25, h * .84, w * .2)]; v = []
        for d, z, ww in pr: v += [(r0 + d, -ww / 2, z0 + z), (r0 + d + .05, 0, z0 + z), (r0 + d, ww / 2, z0 + z)]
        f = [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(4) for k in (0, 1)]; q = obj('lf', v, f, m, True); q.rotation_euler = (0, 0, a); o_.append(q)
    return o_
def flute(r0, r1, z0, z1, m, top=0, n=16, seed=1):
    k = n * 2; v, f = [], []; R_ = random.Random(seed)
    for j, t in enumerate((0, .5, 1)):
        for i in range(k): a = 6.2832 * i / k; rr = (r0 + (r1 - r0) * t) * (1 if i % 2 else .93); v.append((rr * math.cos(a), rr * math.sin(a), z0 + (z1 - z0) * t + (top * (math.sin(a * 2 + 1) * .5 + R_.random() * .4) if t == 1 else 0)))
    for j in range(2): f += [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for i in range(k)]
    v.append((0, 0, z1 + top * .2)); f += [(2 * k + i, 2 * k + (i + 1) % k, 3 * k) for i in range(k)]; return obj('fl', v, f, m)
gc, mc_ = mat('gc', (.36, .345, .33), .7), mat('mc', (.62, .58, .51), .75)
base = lambda: [box((0, 0, .15), (2.0, 2.0, .3), mc_, .03), lathe((0, 0, .3), [(.96, 0), (1.0, .10), (.93, .2), (.82, .26), (.80, .36), (.88, .42), (.86, .52), (.74, .58)], mc_, 24)]
def capi(z, r0=.66): return [lathe((0, 0, z), [(r0 + .04, -.06), (r0 + .08, 0), (r0, .05), (r0 - .02, .5), (r0 + .10, 1.0), (r0 + .22, 1.25)], mc_, 20)] + leafring(8, r0, z + .04, .58, .22, mc_, .42) + leafring(8, r0, z + .10, .98, .30, mc_, .40, .5) + [tube([(math.cos(a) * (r0 + .05), math.sin(a) * (r0 + .05), z + .8), (math.cos(a) * (r0 + .34), math.sin(a) * (r0 + .34), z + 1.2), (math.cos(a) * (r0 + .42), math.sin(a) * (r0 + .42), z + 1.06), (math.cos(a) * (r0 + .30), math.sin(a) * (r0 + .30), z + 1.05)], .06, mc_, 5) for a in (.785, 2.356, 3.927, 5.498)] + [box((0, 0, z + 1.34), (1.9, 1.9, .20), mc_, .03)]
take('column', base() + [flute(.72, .64, .88, 9.6, gc)] + capi(9.6), dist=1.2); take('columnB', base() + [flute(.72, .69, .88, 3.4, gc, .7)], dist=1.2); take('capital', capi(0), dist=1)
take('columnM', base() + [flute(.72, .67, .88, 6.2, gc, .6, seed=5)], dist=1.2)
sk = [lathe((0, 0, 0), [(.20, 0), (.20, .18), (.15, .24), (.145, .3)], mat('sw', (.70, .66, .58), .6), 14), lathe((0, 0, .3), [(.145, .1 * i) for i in range(30)], mat('sr', (.45, .02, .02), .5), 18), lathe((0, 0, 3.2), [(.145, 0), (.18, .03), (.16, .08), (.24, .28), (.30, .36), (.30, .48), (.001, .48)], mat('sw2', (.70, .66, .58), .6), 14)]
take('columnS', sk, lambda p, n, c: ((.45, .02, .02) if math.sin(math.atan2(p.y, p.x) + p.z * 5.2) > 0 else (.02, .20, .09)) if c[1] < .1 else c, dist=.6)
# ---- bird cage of Sidi Bou Said and the other treasures
cw, cb_ = mat('cw', (.74, .76, .76), .4), mat('cb', (.02, .16, .50), .4); cg = [lathe((0, 0, 0), [(.36, 0), (.38, .03), (.36, .09), (.001, .09)], cb_, 20), lathe((0, 0, 1.02), [(.03, 0), (.05, .05), (.001, .12)], cb_, 8)] + [tube([(.35 * math.cos(6.2832 * i / 20), .35 * math.sin(6.2832 * i / 20), .08 + .50 * t) for t in (0, 1)] + [(.35 * math.cos(u) * math.cos(6.2832 * i / 20), .35 * math.cos(u) * math.sin(6.2832 * i / 20), .58 + .46 * math.sin(u)) for u in (.4, .8, 1.2, 1.5)], .009, cw, 4) for i in range(20)] + [tube([(.355 * math.cos(6.2832 * i / 20), .355 * math.sin(6.2832 * i / 20), z) for i in range(21)], .014, cb_, 4) for z in (.32, .58)] + [lathe((0, .0, .09), [(.07, 0), (.07, .14), (.001, .2)], cb_, 8)]
take('cage', cg, ao=False)
ac = lathe((0, 0, 0), [(.001, 0), (.10, .05), (.26, .25), (.30, .5), (.29, .66)], mat('ac', (.34, .15, .04), .3), 18); take('acorn', [ac, lathe((0, 0, .6), [(.31, 0), (.36, .05), (.35, .18), (.24, .33), (.06, .38), (.05, .52), (.001, .53)], mat('ah', (.26, .18, .09), .9), 18)], lambda p, n, c: tuple(x * (.7 + .5 * abs(math.sin(p.z * 42) * math.sin(math.atan2(p.y, p.x) * 12))) for x in c) if p.z > .62 else c, ao=False)
take('amphora', [lathe((0, 0, 0), [(.001, 0), (.05, .02), (.06, .12), (.17, .35), (.25, .62), (.24, .82), (.12, 1.0), (.08, 1.06), (.08, 1.22), (.13, 1.26), (.12, 1.30), (.07, 1.28)], po, 20)] + [tube([(e * .08, 0, 1.2), (e * .22, 0, 1.18), (e * .25, 0, 1.02), (e * .20, 0, .86)], .03, po, 6) for e in (-1, 1)], lambda p, n, c: (.05, .03, .02) if abs(p.z - .72) < .035 or abs(p.z - .56) < .015 else c)
co = lathe((0, 0, .45), [(.001, -.05), (.36, -.05), (.38, -.06), (.44, -.05), (.45, 0), (.44, .05), (.38, .06), (.36, .05), (.001, .05)], gd, 32); co.rotation_euler = (1.5708, 0, 0); cs = [box((.26 * math.cos(a), -.06, .45 + .26 * math.sin(a)), (.10, .04, .03), gd, 0, (0, -a, 0)) for a in [i * 6.2832 / 12 for i in range(12)]]; cs += [box((x, yy, .36 + .14 * k_), (.05, .05, .11), mat('gk', (.38, .2, .04), .4)) for x in (-.15, -.05, .05, .15) for k_ in (0, 1) for yy in (-.05, .05)]; take('coin', [co] + cs, ao=False)
take('ewer', jar(0, 0, .95, mat('te', (.02, .24, .24), .15)), lambda p, n, c: (.62, .56, .44) if abs(p.z - .45) < .05 or abs(p.z - .62) < .015 else c)
sr_ = []; rr_ = random.Random(3)
for i in range(26):
    o = lathe((rr_.uniform(-.2, .2), rr_.uniform(-.2, .2), .38 + rr_.uniform(-.18, .2)), [(.001, -.02), (.2, -.022), (.27, 0), (.2, .022), (.001, .02)], mat('srz', (.56, .36, .22), .7), 9); o.rotation_euler = (rr_.uniform(0, 3), rr_.uniform(0, 3), 0); o.scale = (1.15, .8, 1); sr_.append(o)
take('sandrose', sr_)
dt = [tube([(0, 0, 1.15), (.02, 0, .95), (0, 0, .8)], .03, mat('ds', (.55, .35, .05), .6), 6)]
for i in range(44):
    a, z = i * 2.4, .82 - .016 * i; q = .10 + .22 * math.sin(min(1, i / 44) * 2.6 + .2); o = lathe((q * math.cos(a), q * math.sin(a), z), [(.001, -.085), (.04, -.06), (.05, 0), (.04, .055), (.001, .075)], mat('dd', (.36 + .1 * rr_.random(), .15, .03), .25), 7); dt.append(o)
take('dates', dt, ao=False)
# stripped cork bark, stacked
take('corks', [(lambda o: (setattr(o, 'rotation_euler', (1.5708, 0, .1 * math.sin(i * 5))), o)[1])(lathe((-.8 + .4 * (i % 5) + .2 * (i // 5 % 2), .6, .16 + .27 * (i // 5)), [(.19, 0), (.20, .6), (.19, 1.2), (.14, 1.2), (.14, 0), (.19, 0)], mat('ck', (.26, .17, .10), .95), 9)) for i in range(14)], lambda p, n, c: tuple(x * (1 + .5 * noise.noise(p * 7)) for x in c))
# street lantern
sl = [lathe((0, 0, 0), [(.13, 0), (.13, .08), (.06, .16), (.045, .3), (.035, 2.3), (.05, 2.35)], ir, 10), box((0, 0, 2.66), (.20, .20, .34), gl), box((0, 0, 2.47), (.30, .30, .05), ir), lathe((0, 0, 2.86), [(.24, 0), (.20, .05), (.05, .18), (.03, .26), (.001, .28)], ir, 8)] + [box((a * .125, b * .125, 2.66), (.025, .025, .36), ir) for a in (-1, 1) for b in (-1, 1)]; take('lamp', sl, ao=False)
fx = ['torso', 'head', 'goggles', 'armL', 'armR', 'legL', 'legR', 'pack']; [P.pop(k, None) for k in ('goggles',)] if 0 else None; ONLY = os.environ.get('ONLY')
if ONLY: [P.pop(k) for k in list(P) if k not in ONLY.split(',')]
bake([[k for k in fx if k in P]] + [[k] for k in P if k not in fx])
# ------------------------------------------------------------------ pack
for k, n in dict(cactus=340, column=300, columnS=260, columnM=200, columnB=200, capital=180, jars=240, jarbig=200, tank=110, crate=260, barrel=160, corks=300, cage=260, lamp=90).items(): k in P and lighter(k, n)  # seen from far away
for k in ('goggles', 'gondola', 'boat', 'croc', 'crocx', 'lily', 'lotus'): P.pop(k, None)  # older models, not used in the game
pack()
