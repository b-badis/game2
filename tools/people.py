"""People, animals and vehicles of the living streets and the signature rides, packed to life.bin. usage: people.py <out.bin> [preview.png]"""
from sculpt import *
reset(8)
SK, SK2, HR = (.46, .25, .14), (.36, .18, .095), (.018, .013, .011)
W, CR, BL, RD, GN, BR, PU, GO = (.66, .63, .56), (.50, .42, .29), (.035, .11, .32), (.40, .03, .025), (.03, .17, .09), (.17, .085, .04), (.16, .03, .17), (.62, .38, .09)
M_ = lambda c, r=.85: mat('p%d' % len(bpy.data.materials), c, r)
take0 = take; PEND = []; OFF = [0, 0, 0]; BODY = {}
def take(name, objs, colf=None, **k):
    """like meshlib.take, plus the sculpted heads and bodies made while the list was being written"""
    q = list(PEND); PEND.clear()
    if not q: return take0(name, objs, colf, **k)
    take0(name + '$', objs, colf, **k); join(name, [name + '$'] + q)
Cl_ = lambda c, r=.92: (lambda m: (m.__setitem__('kind', 2), m)[1])(M_(c, r))
def gown(w, c, kind=2, z=0, hem=.10, sh=.185, waist=.165, flare=.27, folds=11, amp=.022, top=1.36, tris=1100, by=.72, belly=0, y=0):
    """a long garment on a body: shoulders, chest, hips, then folds that deepen towards the hem. w: overall width"""
    c = tuple(c); Z = lambda q: hem + (q - .10) * (top - hem) / 1.26; o = [L_((-sh * w, -.01, Z(1.285)), (sh * w, -.01, Z(1.285)), .062 * w, .062 * w, c, .05), E_((0, .0, Z(1.16)), (.172 * w, .125 * w, .17), c, k=.08), E_((0, .015 + belly, Z(.95)), (waist * w, .125 * w + belly, .20), c, k=.10), L_((0, 0, Z(.86)), (0, 0, Z(.10)), .150 * w, flare * w, c, .10), L_((0, -.005, Z(1.30)), (0, -.005, Z(1.385)), .085, .070, c, .03)]
    o = [(q[0], q[1] + np.array(OFF) + [0, y, z], *q[2:]) if q[0] == 'e' else (q[0], q[1] + np.array(OFF) + [0, y, z], q[2] + np.array(OFF) + [0, y, z], *q[3:]) for q in o]; ox, oy = OFF[0], OFF[1] + y; ph = len(P) * .7
    def bump(g):
        a = np.arctan2(g[..., 1] - oy, g[..., 0] - ox); t = np.clip((Z(1.05) + z - g[..., 2]) / (Z(1.05) - hem), 0, 1); return -amp * t ** .8 * (np.sin(a * folds + ph + 1.5 * np.sin(g[..., 2] * 5)) + .5 * np.sin(a * (folds + 6) + 2 + ph)) - .004 * np.sin(g[..., 0] * 30 + 9 * np.sin(g[..., 2] * 8)) * np.sin(g[..., 2] * 26)
    n = 'g%d' % len(P); sy = by; PEND.append(sculpt(n, o, .019, tris, lambda p, n_, q: (*[x * (.86 + .3 * noise.noise(p * 4)) for x in q], .08, kind), .08, kind, bump=bump, clip=lambda g: np.maximum(hem + OFF[2] + z - g[..., 2], np.abs(g[..., 1] - oy) * 1.0 - (.14 + .30 * np.clip((1.30 + z - g[..., 2]) / 1.2, 0, 1) * sy) * max(w, .7)))); return []
def ell(c, r, col, rough=.7, seg=12, rot=(0, 0, 0)):
    n = 7; o = lathe(c, [(max(.001, math.sin(math.pi * i / n)), -math.cos(math.pi * i / n)) for i in range(n + 1)], M_(col, rough), seg); o.scale = r; o.rotation_euler = rot; return o
def head(z, skin, hair=HR, tache=0, beard=0, y=0, s=1, kid=0, fem=0, tris=1500, hairy=1):
    """a sculpted face: brow, sockets, cheekbones, nose, lips, chin, ears, neck; moustache and beard grow out of it"""
    gy = (.50, .48, .45); hb = hair if beard < 2 else gy; ht = hair if tache < 2 else gy; lip = tuple(a * b for a, b in zip(skin, (.78, .46, .48) if not fem else (.86, .38, .42))); nz = .8 if kid else 1; dk = tuple(x * .55 for x in skin)
    o = [E_((0, -.018, .052), (.140, .155, .146), skin), E_((0, .030, -.035), (.112 + .012 * kid, .122, .130 - .02 * kid), skin, k=.05), E_((0, .050, -.118 + .012 * kid), (.078 - .012 * fem, .080, .055), skin, k=.05), L_((-.062, .122, .056), (.062, .122, .056), .026 - .008 * fem, .026 - .008 * fem, skin, .03), L_((0, .138, .034), (0, .190 - .014 * kid, -.036), .013, .020 * nz, skin, .018), E_((0, .196 - .016 * kid, -.040), (.021 * nz, .021, .018), skin, k=.012), E_((0, .118, -.152 + .012 * kid), (.040, .036, .028), skin, k=.03), L_((0, -.015, -.10), (0, -.02, -.35), .066 - .010 * fem - .012 * kid, .074, skin, .03)]
    for e in (-1, 1): o += [cutE((e * .055, .168, .018), (.036, .032, .021), (0, 0, e * -.25), .022), E_((e * .074, .098, -.030), (.046, .044, .038), skin, k=.035), E_((e * .016, .180 - .012 * kid, -.047), (.013, .016, .011), skin, k=.008), E_((e * .140, -.012, -.002), (.015, .034, .048), skin, (0, e * .15, e * .35), .012), cutE((e * .150, .004, .002), (.008, .018, .028), k=.008, col=dk), L_((e * .026, .150, .072), (e * .088, .124, .066), .0062, .0040, hair if beard < 2 else gy, .006)]
    o += [L_((-.036, .140, -.088), (.036, .140, -.088), .011, .011, lip, .008), E_((0, .152, -.085), (.022, .012, .010), lip, k=.008), E_((0, .149, -.103), (.030, .014, .012), lip, k=.008), cutE((0, .158, -.0945), (.040, .016, .0026), k=.004, col=(.10, .02, .02))]
    if tache: o += [q for e in (-1, 1) for q in (L_((e * .006, .186, -.066), (e * .052, .150, -.078), .016, .012, ht, .008), L_((e * .052, .150, -.078), (e * .084, .118, -.070), .012, .004, ht, .008))]
    if beard: o += [E_((0, .085, -.150), (.092, .078, .062), hb, k=.012), E_((0, .092, -.215), (.062, .050, .060), hb, k=.03)] + [E_((e * .098, .030, -.090), (.030, .062, .070), hb, k=.012) for e in (-1, 1)]
    if hairy and not fem and not kid: o += [E_((0, -.040, .045), (.146, .140, .140), hb, k=.012), E_((0, -.095, -.045), (.108, .075, .075), hb, k=.03), cutE((0, .115, -.02), (.19, .115, .20), k=.012, col=None)][:2] # short hair under the cap
    o = [(q[0], q[1] * s + [0, y, z] + np.array(OFF), q[2] * s, *q[3:-1], q[-1] * s) if q[0] in 'ex' else (q[0], q[1] * s + [0, y, z] + np.array(OFF), q[2] * s + [0, y, z] + np.array(OFF), q[3] * s, q[4] * s, *q[5:-1], q[-1] * s) for q in o]
    def pf(p, n, c):
        x, v, w = p.x - OFF[0], (p.y - y - OFF[1]) / s, (p.z - z - OFF[2]) / s
        if hairy and not fem and not kid and (v > .045 - .05 * (w < -.02) and w > -.08 and w < .12) and sum(c) < .2 and not (w > .055 and w < .085 and v > .09) and not (v > .1 and w < -.05): c = mixc(skin, c, .12)
        if sum(c) < .12 or beard > 1 and abs(c[0] - c[1]) < .06 and c[0] > .2: return (*[q * (.8 + .6 * abs(noise.noise(Vector((p.x * 90, p.y * 90, p.z * 25))))) for q in c], .2, 1)
        ch = math.exp(-(((abs(x) / s - .070) / .034) ** 2 + ((w + .035) / .034) ** 2)) * (v > .04); c = mixc(c, (.50, .15, .09), (.34 if fem or kid else .2) * ch)
        if not (fem or kid) and w < -.05 and v > -.02 and c[0] > .2: c = mixc(c, (.10, .07, .05), .22 * smooth(-.05, -.09, w))
        return (*c, .30, 0)
    n = 'f%d' % len(P); PEND.append(sculpt(n, o, .0105 * s, tris, pf, .30, 0, mix=.006, var=.05)); ey = []
    for e in (-1, 1): ey += eye((e * .056 * s, y + .128 * s, z + .016 * s), .0245 * s, (e * .10, 1, -.02), (.060, .026, .010), M_, tuple(q * .88 for q in skin), sc=(.72, .68, .62), ai=.62, ap=.28, up=.62 if not kid else .76, low=.46, lash=HR if fem or kid else None, seg=10)
    return ey
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def mixc(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def shoes(c=BR, y=.07): # leather slippers
    return [q for e in (-1, 1) for q in (lathe((e * .10, y - .01, .0), [(.050, 0), (.056, .012), (.050, .045), (.034, .062), (.001, .066)], M_(c, .45), 12), )][:0] + [ell((e * .10, y, .040), (.056, .135, .044), c, .42, 12) for e in (-1, 1)] + [box((e * .10, y, .008), (.105, .25, .016), M_(tuple(x * .4 for x in c)), .006) for e in (-1, 1)]
def hand_(o, c, w, d, col, s=1, side=1):
    """open relaxed hand: palm, four fingers, thumb. d: along the fingers, w: across"""
    c, d, w = np.array(c, float), np.array(d, float), np.array(w, float); d /= np.linalg.norm(d); w /= np.linalg.norm(w); u = np.cross(w, d); R_ = Matrix((w, d, u)).transposed().to_euler(); o += [E_(c, (.036 * s, .042 * s, .017 * s), col, tuple(R_), .012)]
    for i in range(4): a = c + w * (.0195 * (i - 1.5)) * s + d * .034 * s; L_f = (.044, .052, .048, .036)[i] * s; o += [L_(a, a + d * L_f * .55 - u * .006 * s, .0100 * s, .0092 * s, col, .006), L_(a + d * L_f * .55 - u * .006 * s, a + d * L_f - u * .020 * s, .0092 * s, .0075 * s, col, .004)]
    a = c - w * side * .030 * s; o += [L_(a, a - w * side * .022 * s + d * .032 * s - u * .012 * s, .0125 * s, .0090 * s, col, .010)]; return o
def sleeve(name, c, skin, cuff=None):
    """right arm hanging down from the shoulder (pivot), wide sleeve with a braided edge, and a hand"""
    sl = limb([tuple(q) for q in curve([(.0, 0, .01), (.045, -.005, -.12), (.075, .010, -.28), (.080, .045, -.44)], 5)], [.074, .070, .070, .074, .082, .090], c, .03); n = name + 's'; sculpt(n, sl, .0165, 420, None, .08, 2, bump=lambda g: -.007 * np.sin(np.arctan2(g[..., 1], g[..., 0] - .07) * 5 + g[..., 2] * 20) * np.clip(-g[..., 2] * 3, 0, 1), clip=lambda g: -.455 - g[..., 2])
    h = [L_((.080, .035, -.42), (.083, .060, -.535), .033, .027, skin, .02)]; hand_(h, (.084, .070, -.585), (.25, 1, .1), (.0, .12, -1), skin, 1.12); m = name + 'h'; sculpt(m, h, .0085, 420, None, .30, 0, mix=.005)
    take0(name + 'c', [tube([(.080 + .0875 * math.cos(a), .043 + .0875 * math.sin(a), -.452 + .004 * math.sin(a * 2)) for a in [6.2832 * i / 12 for i in range(13)]], .0075, Cl_(cuff or tuple(x * .6 for x in c)), 5)], dist=.3); join(name, [n, m, name + 'c'], pivot=(0, 0, 0))
def arm2(pts, c, skin, r=.066, h=None, tris=420):
    """a posed arm inside a sleeve, ending in a hand"""
    q = [tuple(k) for k in curve(pts, 6)]; n = 'a%d' % len(P); PEND.append(sculpt(n, [(*k[:1], k[1] + np.array(OFF), k[2] + np.array(OFF), *k[3:]) for k in limb(q[:-1], [r * 1.05, r, r * .96, r * .95, r, r * 1.08], c, .03)], .0155, tris, None, .08, 2, bump=lambda g: .004 * np.sin(g[..., 2] * 60) * np.sin(g[..., 0] * 50)))
    a, b = np.array(q[-2]), np.array(q[-1]); d = (b - a) / np.linalg.norm(b - a); w = np.cross(d, (0, 0, 1)); w = w / (np.linalg.norm(w) + 1e-6); o = [L_(a, b, .034, .027, skin, .02)]; hand_(o, b + d * .035, w, d, skin, 1.1, 1 if pts[0][0] > 0 else -1); n = 'a%d' % len(P); PEND.append(sculpt(n, [(*k[:1], k[1] + np.array(OFF), *k[2:]) if k[0] == 'e' else (*k[:1], k[1] + np.array(OFF), k[2] + np.array(OFF), *k[3:]) for k in o], .0085, 380, None, .30, 0, mix=.005)); return []
def chech(z, c=(.42, .02, .018), y=-.018):
    o = [lathe((0, y, z), [(.139, -.02), (.146, -.012), (.147, .01), (.142, .085), (.136, .108), (.120, .120), (.001, .124)], Cl_(c), 26), ell((0, y, z + .126), (.011, .011, .010), (.012, .02, .07), .7, 8)]
    for i in range(6): a = 2.5 + .09 * i; o.append(tube([(0, y, z + .126), (.10 * math.cos(a), y - .10 * math.sin(a), z + .132), (.150 * math.cos(a), y - .150 * math.sin(a), z + .105), (.158 * math.cos(a), y - .158 * math.sin(a), z + .005)], .0062, M_((.012, .02, .07), .75), 4))
    return o
def veil(pr, c, tris=1100, kind=2, open_=None, folds=7, amp=.008, hem=None):
    """cloth over the head: a shell around the given shapes, open at the face"""
    n = 'v%d' % len(P); q = pr + ([cutE(*open_, k=.02)] if open_ else []); PEND.append(sculpt(n, q, .0155, tris, lambda p, n_, k: (*[x * (.88 + .28 * noise.noise(p * 5)) for x in k], .08, kind), .08, kind, bump=lambda g: -amp * np.sin(np.arctan2(g[..., 1], g[..., 0]) * folds + 4 * np.sin(g[..., 2] * 7)) * np.clip((1.75 - g[..., 2]) * 2.5, .1, 1), clip=(lambda g: hem - g[..., 2]) if hem else None)); return []
def robe(prof, c, folds=9, amp=.05, seg=30, trim=None, sx=1, sy=.82):
    v, f = [], []; zt, zb = max(z for _, z in prof), min(z for _, z in prof)
    for r, z in prof:
        k = ((zt - z) / (zt - zb)) ** 1.2
        for i in range(seg): a = 6.2832 * i / seg; q = r * (1 + amp * k * (math.sin(a * folds) + .5 * math.sin(a * (folds + 4) + 1))); v.append((q * math.cos(a) * sx, q * math.sin(a) * sy, z))
    for j in range(len(prof) - 1): f += [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for i in range(seg)]
    return obj('robe', v, f, Cl_(c), True)
def lathe_f(c, col):
    o = lathe(c, [(.032, 0), (.034, .005), (.026, .009), (.020, .005), (.010, .010), (.001, .012)], M_(col, .2), 14); o.rotation_euler = (-1.5708, 0, 0); return o
J = [(.001, 1.40), (.10, 1.395), (.20, 1.33), (.235, 1.20), (.245, .95), (.27, .6), (.31, .25), (.335, .10)]
def front(x, z, y0=.5): # where the last sculpted garment is, seen from the front
    q = P[PEND[0]]; b = min(range(len(q[0])), key=lambda i: (q[0][i].x - x) ** 2 + (q[0][i].z - z) ** 2 + (9 if q[1][i].y < .1 else 0)); return q[0][b].y + .004
def emb(c, g, z0=1.33, z1=.93): # braided front of a jebba: collar, two cords, loops, and a point
    m = M_(g, .45); n = 6; z = [z0 + (z1 - z0) * i / n for i in range(n + 1)]; o = [tube([(e * .030, front(e * .03, k), k) for k in z] + [(0, front(0, z1 - .05), z1 - .05)], .0055, m, 5) for e in (-1, 1)] + [tube([(0, front(0, k) + .001, k) for k in z], .0045, m, 5)]
    return o + [tube([(-.030, front(-.03, k) + .002, k + .008), (0, front(0, k) + .005, k), (.030, front(.03, k) + .002, k + .008)], .0042, m, 4) for k in [z0 - .03 - (z0 - z1 - .03) * i / 9 for i in range(10)]]
take('man', gown(1, CR, belly=.02) + emb(CR, W) + head(1.60, SK, tache=1) + chech(1.69) + shoes())
take('man2', gown(1.04, BL) + emb(BL, GO) + head(1.60, SK2, beard=2, tache=2) + chech(1.69) + shoes())
take('elder', gown(1.16, BR, 3, sh=.20, flare=.28, folds=8) + head(1.60, SK, tache=2, beard=2, y=.045) + veil([E_((0, -.005, 1.665), (.178, .185, .178), BR), L_((0, -.03, 1.80), (0, -.10, 1.90), .07, .010, BR, .05), L_((0, -.01, 1.55), (0, -.01, 1.40), .165, .170, BR, .06)], BR, 1000, 3, ((0, .19, 1.60), (.118, .17, .170))) + shoes() + [tube([(.42, .2, 0), (.42, .2, 1.05), (.40, .2, 1.16), (.34, .2, 1.14)], .018, M_((.2, .1, .05), .5), 7)])
sv = lambda c, d=0: veil([E_((0, -.015, 1.655), (.165, .175, .168), c), L_((0, -.01, 1.58), (0, .0, 1.34), .150, .215, c, .08), L_((-.16, -.01, 1.28), (.16, -.01, 1.28), .100, .100, c, .10), L_((0, 0, 1.25), (0, 0, .62), .215, .265, c, .10)], c, 1500, 2, ((0, .20, 1.60), (.112, .165, .150)), 9, .018, .58)
take('woman', gown(.98, (.52, .47, .40), flare=.275) + sv(W) + head(1.60, SK, y=.030, fem=1, tris=1300) + shoes(RD))
take('woman2', gown(.94, RD, 3, waist=.140, flare=.29, folds=12, amp=.026) + head(1.58, SK, fem=1) + veil([E_((0, -.030, 1.645), (.160, .168, .160), (.03, .15, .16)), L_((0, -.07, 1.60), (0, -.12, 1.20), .135, .150, (.03, .15, .16), .06)], GO, 900, 4, ((0, .19, 1.60), (.15, .20, .165)), 8, .012, 1.05) + [lathe_f((e * .085, .135, 1.225), GO) for e in (-1, 1)] + [tube([(-.085, .140, 1.215), (-.04, .165, 1.165), (.04, .165, 1.165), (.085, .140, 1.215)], .0065, M_(GO, .2), 5), tube([(-.19, .02, .93), (-.10, .125, .94), (.10, .125, .94), (.19, .02, .93)], .022, Cl_(W), 7)] + [ell((.015 * i, .168 - .0006 * i * i, 1.155), (.011, .006, .011), GO, .2, 8) for i in range(-3, 4)] + shoes())
def small(c, kind, skirt=0): # a child's body: shirt, then shorts and legs or a flared dress
    gown(.70, c, kind, hem=.40 if skirt else .52, top=1.00, flare=.30 if skirt else .20, folds=9, amp=.016 if skirt else .004, tris=800); return []
take('kid', small(GN, 3) + head(1.20, SK, s=.94, kid=1) + veil([E_((0, -.030, 1.265), (.146, .158, .140), HR), E_((0, .06, 1.345), (.10, .07, .045), HR, k=.04)], HR, 700, 1, ((0, .17, 1.19), (.14, .15, .135)), 13, .004) + [tube([(e * .065, 0, .58), (e * .070, .004, .34)], lambda t: .066 - .004 * t, Cl_((.05, .07, .13)), 10) for e in (-1, 1)] + [tube([(e * .070, .004, .36), (e * .070, .010, .22), (e * .072, .0, .07)], lambda t: .038 - .010 * t, M_(SK, .6), 8) for e in (-1, 1)] + [ell((e * .075, .035, .038), (.044, .095, .040), W, .5, 10) for e in (-1, 1)])
take('kid2', small((.62, .26, .05), 2, 1) + head(1.20, SK, s=.94, kid=1, fem=1) + veil([E_((0, -.030, 1.265), (.150, .158, .145), HR)] + [q for e in (-1, 1) for q in limb([(e * .13, -.03, 1.26), (e * .185, -.03, 1.20), (e * .195, -.01, 1.08), (e * .18, .0, .98)], [.045, .052, .042, .012], HR, .02)], HR, 900, 1, ((0, .17, 1.185), (.14, .15, .140)), 13, .004) + [ell((e * .172, -.03, 1.235), (.026, .030, .018), RD, .6, 8) for e in (-1, 1)] + [tube([(e * .065, 0, .45), (e * .066, .008, .24), (e * .068, 0, .07)], lambda t: .038 - .010 * t, M_(SK, .6), 8) for e in (-1, 1)] + [ell((e * .07, .032, .035), (.040, .085, .036), RD, .5, 10) for e in (-1, 1)])
# tea seller: tray of glasses on one hand
gl = [lathe((.34 + .085 * math.cos(i * 1.05), .22 + .085 * math.sin(i * 1.05), 1.235), [(.022, 0), (.026, .07), (.001, .065)], M_((.42, .13, .02), .1), 8) for i in range(6)] + [lathe((.34, .22, 1.235), [(.001, 0), (.05, .01), (.06, .06), (.035, .11), (.01, .15), (.001, .16)], M_((.6, .6, .58), .15), 12)]
take('tea', gown(1, W, belly=.03) + emb(W, RD) + [robe([(.200, .98), (.238, .8), (.272, .55), (.285, .42)], GN, 6, .02, sy=.86)] + head(1.60, SK, tache=1) + chech(1.69) + shoes() + gl + [lathe((.34, .22, 1.215), [(.001, 0), (.17, .005), (.18, .03), (.17, .02)], M_(GO, .2), 20)] + arm2([(.20, 0, 1.28), (.34, .0, 1.10), (.345, .12, 1.13), (.34, .175, 1.185)], W, SK))
# darbuka player on a stool
lap = [tube([(e * .10, 0, .60), (e * .15, .34, .60), (e * .15, .36, .08)], .085, Cl_(CR), 12) for e in (-1, 1)] + [ell((e * .15, .42, .05), (.06, .13, .05), BR, .5) for e in (-1, 1)]
take('drum', gown(1, CR, hem=.53, top=1.17, flare=.235, amp=.006, tris=900) + [lathe((0, 0, 0), [(.20, 0), (.20, .5), (.22, .52), (.001, .53)], M_(BR), 16)] + lap + head(1.40, SK, tache=1) + chech(1.49) + [(lambda o: (setattr(o, 'rotation_euler', (-.95, 0, -.5)), o)[1])(lathe((-.14, .16, .72), [(.10, -.20), (.06, -.05), (.06, .02), (.15, .16), (.155, .24), (.145, .25), (.001, .245)], M_((.52, .48, .40), .3), 20))] + arm2([(-.19, .0, 1.09), (-.31, .10, .92), (-.26, .24, .86), (-.18, .32, .90)], CR, SK, .060) + arm2([(.19, .0, 1.09), (.30, .10, .90), (.18, .26, .86), (.06, .31, .93)], CR, SK, .060))
# mezoued player: goatskin bag and twin horns
take('pipe', gown(1, RD) + emb(RD, GO) + head(1.60, SK2, tache=1) + chech(1.69, (.02, .02, .02)) + shoes() + [ell((.20, .22, 1.10), (.15, .15, .24), (.30, .20, .12), .6, 16, (.2, .5, 0)), tube([(.10, .24, 1.28), (.02, .205, 1.50)], .012, M_(BR), 6)] + [tube([(.12 + e * .025, .30, .98), (.02 + e * .025, .42, .76)], .018, M_((.45, .30, .12)), 6) for e in (0, 1)] + [lathe((.02 + e * .05, .43, .70), [(.02, .08), (.05, 0), (.045, .0)], M_((.05, .04, .03), .2), 10) for e in (0, 1)] + arm2([(.20, 0, 1.28), (.30, .16, 1.06), (.20, .31, .93), (.11, .37, .88)], RD, SK2) + arm2([(-.20, 0, 1.28), (-.27, .15, 1.02), (-.10, .32, .90), (-.01, .38, .88)], RD, SK2))
# desert traveller with a wound tagelmust
TG = (.03, .07, .26); tg = lambda g: 0
take('nomad', gown(1.06, (.045, .08, .24), flare=.285, folds=10, amp=.026) + head(1.60, SK2) + veil([q for i in range(5) for q in limb([((.150 - .008 * i) * math.cos(a), (.160 - .008 * i) * math.sin(a) - .012, 1.665 + .034 * i + .018 * math.sin(a * 1 + i * 2.1)) for a in [6.2832 * k / 12 for k in range(13)]], [.032] * 13, TG, .012)] + [E_((0, -.015, 1.79), (.12, .125, .075), TG)], TG, 1500, 2, None, 5, .002) + veil(limb([(.150 * math.cos(a), .155 * math.sin(a) - .005, 1.475 + .012 * math.sin(a * 2)) for a in [6.2832 * k / 12 for k in range(13)]], [.036] * 13, TG, .02) + [E_((0, .090, 1.515), (.108, .088, .052), TG), L_((.10, .11, 1.43), (.13, .15, 1.12), .045, .030, TG, .03)], TG, 900, 2, None, 5, .003) + shoes())
for n, c, s_, k in (('armC', CR, SK, W), ('armB', BL, SK2, GO), ('armW', W, SK, None), ('armRd', RD, SK, GO), ('armG', GN, SK, None), ('armN', (.045, .08, .24), SK2, None), ('armO', (.62, .26, .05), SK, None), ('armD', BR, SK, None)): sleeve(n, c, s_, k)
# cat
K = (.38, .165, .050); KW = (.66, .58, .48); ct = [E_((0, -.06, .245), (.075, .15, .085), K), E_((0, .08, .255), (.068, .10, .082), K, k=.05), L_((0, .13, .29), (0, .20, .365), .055, .050, K, .04), E_((0, .235, .395), (.066, .062, .058), K, k=.025), E_((0, .290, .378), (.030, .026, .022), KW, k=.012), E_((0, .272, .358), (.024, .022, .014), KW, k=.01)]
for e in (-1, 1): ct += [L_((e * .036, .225, .435), (e * .050, .220, .482), .024, .004, K, .015), cutE((e * .045, .236, .462), (.012, .010, .020), (0, e * .2, 0), .005, (.40, .17, .13)), E_((e * .030, .245, .372), (.030, .030, .026), K, k=.015)] + [q for yy, kx in ((.115, .052), (-.15, .058)) for q in limb([(e * kx, yy, .22), (e * kx, yy - .012, .115), (e * kx, yy + .004, .03)], [.046 if yy < 0 else .036, .024, .019], K, .02) + [E_((e * kx, yy + .022, .018), (.021, .032, .018), KW, k=.01)]]
ct += limb([tuple(q) for q in curve([(0, -.19, .29), (0, -.27, .33), (.02, -.31, .44), (.05, -.30, .54), (.03, -.27, .60)], 9)], [.024, .023, .022, .022, .022, .021, .020, .018, .015, .008], K, .012)
def catp(p, n, c):
    if c[1] > .4: return (*c, .12, 1)
    s_ = smooth(.25, .75, math.sin(p.y * 78 + 1.5 * math.sin(p.z * 22))) if p.z > .10 else smooth(.2, .7, math.sin(p.z * 110)); c = mixc(c, (.13, .045, .016), .8 * s_); return (*mixc(c, KW, .8 * smooth(.2, .14, p.z) * (abs(p.x) < .05) * (abs(p.y) < .1)), .12, 1)
sculpt('ca', ct, .0088, 3000, catp, .12, 1, mix=.01); ce = []
for e in (-1, 1): ce += eye((e * .030, .283, .403), .0135, (e * .35, .93, .05), (.30, .42, .05), M_, tuple(x * .5 for x in K), sc=(.3, .35, .1), ai=1.0, ap=.5, slit=.4, seg=10)
take0('cb_', ce + [ell((0, .3155, .386), (.0065, .005, .0045), (.5, .18, .14), .3, 8)], dist=.1); join('cat', ['ca', 'cb_'])
# porter pushing a loaded handcart (moves towards the rider)
wd, ir = M_((.24, .12, .055), .7), M_((.05, .045, .04), .5)
def wheel(x, y, r, m, n=10, w=.05): o = [lathe((0, 0, 0), [(r - .05, -w), (r, -w), (r, w), (r - .05, w), (r - .05, -w)], m, 24), lathe((0, 0, 0), [(.001, -w * 1.6), (.07, -w * 1.6), (.07, w * 1.6), (.001, w * 1.6)], m, 10)] + [tube([(0, 0, 0), ((r - .03) * math.cos(6.2832 * i / n), (r - .03) * math.sin(6.2832 * i / n), 0)], .018, m, 5) for i in range(n)]; [(setattr(q, 'rotation_euler', (0, 1.5708, 0)), setattr(q, 'location', (x, y, r))) for q in o]; return o
sk = [ell((x, y, z), (.24, .28, .20), c, .9, 12, (0, 0, a)) for x, y, z, c, a in ((-.24, .55, .92, CR, .2), (.24, .6, .92, (.45, .30, .16), 1), (0, .2, .93, CR, .5), (0, .5, 1.20, (.52, .46, .35), .1), (-.28, .15, .92, (.45, .30, .16), .2), (.28, .18, .90, (.52, .46, .35), .7))]
OFF[1] = -1.25; porter = gown(1, BL) + [(setattr(q, 'location', (q.location.x, q.location.y - 1.25, q.location.z)), q)[1] for q in chech(1.69) + shoes()]; OFF[1] = 0; porter += (lambda: head(1.60, SK, tache=1, y=-1.25))(); [arm2([(e * .20, -1.25, 1.28), (e * .31, -1.20, 1.10), (e * .33, -1.05, .98), (e * .325, -.97, .945)], BL, SK) for e in (-1, 1)]
take('cart', wheel(-.56, .42, .40, wd) + wheel(.56, .42, .40, wd) + [box((0, .38, .70), (.96, 1.15, .07), wd, .01), box((-.48, .38, .80), (.04, 1.15, .16), wd), box((.48, .38, .80), (.04, 1.15, .16), wd)] + [tube([(e * .36, -.2, .72), (e * .32, -.95, .92)], .025, wd, 6) for e in (-1, 1)] + sk + porter, dist=.7)
# racing chariot: two horses, car and driver, facing away from the rider
def horse(x, c, d, mz):
    """a light barb horse at a trot: barrel, shoulder, croup, arched neck, dry head; the four legs are separate parts"""
    X = lambda *a: [(x + q[0], *q[1:]) for q in a]; o = []
    o += [E_((x, 1.50, 1.24), (.215, .50, .255), c, k=.06), E_((x, 1.28, 1.19), (.205, .30, .215), c, k=.06), E_((x, 1.96, 1.24), (.195, .25, .275), c, (-.15, 0, 0), k=.07), E_((x, 2.10, 1.13), (.145, .15, .17), c, k=.05), E_((x, 1.00, 1.31), (.205, .30, .235), c, (.12, 0, 0), k=.07), E_((x, .84, 1.22), (.150, .17, .22), c, k=.06), E_((x, 1.84, 1.475), (.065, .24, .075), c, (.1, 0, 0), k=.10)]
    for e in (-1, 1): o += [E_((x + e * .115, 1.97, 1.20), (.085, .16, .24), c, (.35, 0, 0), .05), E_((x + e * .120, 1.03, 1.19), (.085, .20, .25), c, (-.3, 0, 0), .05), E_((x + e * .055, 2.19, 1.17), (.07, .07, .10), c, k=.04), L_((x + e * .13, 1.95, 1.05), (x + e * .13, 1.95, .98), .105, .088, c, .05), L_((x + e * .13, 1.05, 1.05), (x + e * .13, 1.05, .98), .115, .095, c, .05)]
    nk = curve([(x, 2.02, 1.36), (x, 2.20, 1.56), (x, 2.36, 1.78), (x, 2.48, 1.96)], 6)
    o += limb(nk, [.170, .150, .132, .118, .106, .098, .092], c, .06) + limb([(x, 2.12, 1.32), (x, 2.33, 1.56), (x, 2.47, 1.80)], [.125, .098, .075], c, .06)
    # head: cheek, straight face, nostrils, lips, ears
    o += [E_((x, 2.535, 1.965), (.078, .125, .105), c, (-.75, 0, 0), .04), L_((x, 2.56, 1.985), (x, 2.79, 1.720), .070, .050, c, .04), L_((x, 2.53, 1.88), (x, 2.735, 1.685), .062, .036, c, .04), E_((x, 2.795, 1.700), (.050, .058, .056), c if mz is None else mz, (-.7, 0, 0), .03), E_((x, 2.765, 1.655), (.034, .048, .026), c if mz is None else mz, (-.6, 0, 0), .02)]
    for e in (-1, 1): o += [E_((x + e * .048, 2.535, 1.905), (.036, .075, .070), c, (-.7, 0, 0), .03), E_((x + e * .060, 2.605, 1.972), (.022, .040, .024), c, (-.8, 0, 0), .025), cutE((x + e * .038, 2.832, 1.712), (.013, .016, .022), (-.5, 0, e * .4), .012, (.02, .012, .01)), L_((x + e * .045, 2.475, 2.055), (x + e * .055, 2.475, 2.165), .027, .007, c, .02), cutE((x + e * .056, 2.500, 2.105), (.012, .016, .045), (0, e * .1, 0), .008, tuple(q * .35 for q in c))]
    o += [L_((x - .04, 2.80, 1.672), (x + .04, 2.80, 1.672), .004, .004, (.03, .02, .015), .002)][:0]
    return o
def mane(x, d, side=1):
    o = []
    for i in range(15):
        t = i / 14; p = curve([(x, 1.98, 1.50), (x, 2.13, 1.70), (x, 2.29, 1.90), (x, 2.45, 2.05)], 14)[i]; L = .24 - .06 * abs(t - .5); w = side * (.095 + .02 * math.sin(i * 2.2)); o += limb([p + np.array([-side * .012, 0, .012]), p + np.array([w * .75, .015, -.02]), p + np.array([w * 1.15 + side * .018 * math.sin(i * 1.7), -.02 - .02 * math.sin(i), -.13]), p + np.array([w * 1.12, -.05 - .03 * math.sin(i * 2), -L])], [.022, .026, .021, .006], d, .018)
    for i in range(5): o += limb([(x + .008 * (i - 2), 2.47, 2.09), (x + .014 * (i - 2), 2.545, 2.085), (x + .018 * (i - 2), 2.60 + .005 * (i % 2), 2.01 - .012 * (i % 3))], [.016, .015, .005], d, .014)
    for i in range(13): a = i * 2.4; r_ = .030 * math.sqrt(i / 12); q = (r_ * math.cos(a), r_ * math.sin(a)); o += limb([tuple(k) for k in curve([(x + q[0] * .5, .74 + q[1] * .4, 1.40), (x + q[0] * 1.3, .60 + q[1], 1.36), (x + q[0] * 2.0, .50 + q[1] * 1.5, 1.14), (x + q[0] * 2.6 + .01 * math.sin(i), .47 + q[1] * 1.9, .86 - .02 * (i % 4)), (x + q[0] * 1.8, .49 + q[1] * 1.5, .66 - .045 * (i % 3))], 6)], [.030, .034, .034, .030, .024, .016, .004], d, .016)
    return o
def coat(c, points=None, dapple=0):
    def f(p, n, q):
        if q[0] < .035 and q[1] < .03: return (*q, .45, 0)
        k = 1 + .16 * noise.noise(Vector((p.x * 9, p.y * 5, p.z * 5))); k *= .86 + .2 * max(0, n.z)
        if dapple: k *= 1 - .22 * max(0, noise.noise(p * 15)) * (1 if p.y < 2.1 else .3)
        return (*[a * k for a in q], .36, .67)
    return f
BAY, GREY, HRK, GM = (.155, .052, .018), (.50, .475, .44), (.014, .010, .009), (.20, .185, .17); K0 = (.022, .016, .014)
vx = float(os.environ.get('VOX', .016)); mt = lambda c, r=.5: M_(c, r)
parts = []
for x, c, d, mz, nm, sd in ((-.36, BAY, HRK, (.045, .022, .016), 'D', -1), (.36, GREY, GM, (.17, .14, .13), 'P', 1)):
    parts += [sculpt('h' + nm, horse(x, c, d, mz), vx, 5600, coat(c, dapple=nm == 'P'), .34, 1, var=.06), sculpt('m' + nm, mane(x, d, sd), .0125, 2600, None, .30, 1, var=.35)]
    ey = []
    for e in (-1, 1): ey += eye((x + e * .060, 2.612, 1.958), .023, (e * .86, .44, .05), (.06, .028, .012), M_, tuple(q * .5 for q in c), sc=(.05, .03, .02), ai=.95, ap=.55, up=.95, low=.75)
    take('e' + nm, ey, dist=.2); parts.append('e' + nm)
# harness: breast collar, girth, bridle with cheek straps and brow band, plume, reins back to the car
lt, gold = M_((.20, .035, .022), .48), M_(GO, .22); hs = []
for x in (-.36, .36):
    hs += [tube([tuple(q) for q in curve([(x + .215 * math.cos(a), 1.70 + .50 * max(0, math.sin(a)) ** .8 + .0 * a, 1.235 + .05 * math.cos(a) ** 2) for a in [math.pi * i / 10 for i in range(11)]], 20)], .018, lt, 7)]
    hs += [tube([(x + .226 * math.cos(a), 1.70, 1.235 + (.270 if math.sin(a) > 0 else .262) * math.sin(a)) for a in [6.2832 * i / 26 for i in range(27)]], .017, lt, 7), ell((x, 2.225, 1.235), (.040, .018, .040), GO, .2, 14)]
    hs += [ell((x + e * .232, 1.70, 1.26), (.014, .030, .030), GO, .2, 12) for e in (-1, 1)]
    hs += [tube([tuple(q) for q in curve([(x - e * .0, 2.475, 2.060), (x + e * .070, 2.52, 2.03), (x + e * .083, 2.585, 1.90), (x + e * .062, 2.715, 1.745)], 9)], .0075, lt, 6) for e in (-1, 1)]
    hs += [tube([(x + .077 * math.cos(a), 2.598 - .018 * math.sin(a), 2.028 - .020 * math.cos(a) ** 2 * 1.5) for a in [math.pi * i / 8 for i in range(9)]], .0075, lt, 6), tube([(x + .063 * math.cos(a), 2.705 + .052 * math.sin(a), 1.765 + .058 * math.sin(a)) for a in [6.2832 * i / 14 for i in range(15)]], .0075, lt, 6)] + [ell((x + e * .064, 2.718, 1.742), (.008, .018, .018), GO, .2, 10) for e in (-1, 1)]
    hs += [lathe((x, 2.49, 2.085), [(.020, 0), (.024, .02), (.012, .05), (.001, .055)], gold, 12)] + [tube([tuple(q) for q in curve([(x, 2.49, 2.12), (x + .018 * (i - 3), 2.49 - .012 * i, 2.27), (x + .03 * (i - 3), 2.43 - .022 * i, 2.33 - .012 * abs(i - 3)), (x + .035 * (i - 3), 2.37 - .03 * i, 2.27 - .012 * i)], 7)], lambda t: .004 + .016 * math.sin(math.pi * min(1, t * 1.02)) ** .7, M_(RD, .95), 6) for i in range(7)]
    hs += [tube([tuple(q) for q in curve([(x + e * .068, 2.715, 1.735), (x + e * .14, 2.35, 1.66), (x * .8 + e * .10, 1.70, 1.60), (x * .30 + e * .03, .75, 1.52), (x * .22 + e * .02, .12, 1.34)], 16)], .0055, lt, 5) for e in (-1, 1)]
take('hh', hs, dist=.25); join('horses', parts + ['hh'])
def hleg(name, c, c2, sock):
    """a leg hanging from its hip: forearm, knee, cannon bone with tendon, fetlock, pastern, hoof"""
    o = limb([(0, .0, .06), (0, .005, -.10), (0, .012, -.30), (0, .016, -.44)], [.098, .090, .058, .047], c, .03) + [E_((0, .022, -.475), (.046, .050, .062), c, k=.025), L_((0, .014, -.50), (0, .004, -.76), .032, .029, c2, .02), L_((0, -.020, -.52), (0, -.022, -.77), .017, .019, c2, .02), E_((0, -.006, -.795), (.037, .046, .042), c2, k=.02), L_((0, .004, -.81), (0, .034, -.885), .032, .035, sock, .02), L_((0, -.035, -.80), (0, -.045, -.845), .018, .006, c2, .015), L_((0, .038, -.905), (0, .052, -.965), .043, .055, (.045, .036, .030), .006), cutE((0, .05, -1.075), (.2, .2, .075), k=.004, col=(.03, .025, .02))]
    sculpt(name, o, .0105, 1100, lambda p, n, q: (*q, .5, 0) if p.z < -.895 else (*q, .34, .67), .34, .67, var=.06)
hleg('legD', BAY, HRK, (.45, .42, .38)); hleg('legP', GREY, (.24, .22, .20), (.45, .42, .38))
# the racing car: a low curved shell of painted leather over bent wood, bronze rim, lion boss and palmettes, iron-tyred wheels
BZ = (.46, .24, .055); bz, lth, wd2, iron = M_(BZ, .24), M_((.30, .022, .016), .34), M_((.20, .095, .038), .55), M_((.11, .105, .10), .35)
na, nz = 40, 9; A0 = lambda i: -.18 + (math.pi + .36) * i / na; RZ = lambda a: 1.20 - .26 * (1 - max(0, math.sin(a)) ** .8); rw = lambda h: .53 + .085 * h ** 1.3
pt = lambda a, h, g=0: ((rw(h) + g) * math.cos(a), (rw(h) + g) * .74 * math.sin(a) - .13, .49 + (RZ(a) - .49) * h)
sh = obj('sh', [pt(A0(i), j / nz) for j in range(nz + 1) for i in range(na + 1)], [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(nz) for i in range(na)], lth, True); q = sh.modifiers.new('s', 'SOLIDIFY'); q.thickness = .030; q.offset = -1
ch_ = [sh, tube([pt(A0(i), 1, -.012) for i in range(na + 1)], .026, bz, 10), tube([pt(A0(i), .03, .004) for i in range(na + 1)], .020, bz, 8), tube([pt(A0(i), .80, .004) for i in range(na + 1)], .0085, bz, 6), tube([pt(A0(i), .20, .004) for i in range(na + 1)], .0085, bz, 6)]
ch_ += [tube([pt(A0(e), h / 8, -.012) for h in range(9)], .022, bz, 8) for e in (0, na)] + [tube([tuple(q) for q in curve([pt(A0(e), 1, -.012), (pt(A0(e), 1)[0] * 1.06, pt(A0(e), 1)[1] - .07, pt(A0(e), 1)[2] + .03), (pt(A0(e), 1)[0] * 1.10, pt(A0(e), 1)[1] - .05, pt(A0(e), 1)[2] + .09), (pt(A0(e), 1)[0] * 1.06, pt(A0(e), 1)[1] - .01, pt(A0(e), 1)[2] + .075)], 8)], lambda t: .022 - .010 * t, bz, 8) for e in (0, na)]
def on(a, h, g=.0): # frame on the shell's outside
    p = Vector(pt(a, h, g)); t = (Vector(pt(a + .02, h, g)) - p).normalized(); u = (Vector(pt(a, h + .02, g)) - p).normalized(); return p, t, u, t.cross(u).normalized()
def rel(a, h, pts, r, m=bz, n=6): p, t, u, w = on(a, h, .006); return tube([tuple(p + t * x + u * y) for x, y in pts], r, m, n)
for a in (.38, 1.02, math.pi - 1.02, math.pi - .38): # palmettes and scrolls
    for k in range(-3, 4): an = k * .36; L_p = .135 - .012 * abs(k); ch_.append(rel(a, .46, [(L_p * .25 * math.sin(an), L_p * .25 * math.cos(an)), (L_p * .7 * math.sin(an * 1.1), L_p * .7 * math.cos(an * 1.1)), (L_p * math.sin(an * 1.35), L_p * math.cos(an * 1.35))], lambda t: .004 + .011 * math.sin(math.pi * (.15 + .75 * t))))
    for e in (-1, 1): ch_.append(rel(a, .46, [(e * (.03 + .042 * (1 - math.cos(b_)) * .9), -.035 - .042 * math.sin(b_) * (1 - b_ / 9)) for b_ in [.5 * i for i in range(10)]], .006))
p, t, u, w = on(math.pi / 2, .50, .0); Rm = Matrix((t, u, w)).transposed().to_euler()
for q in (lathe(tuple(p), [(.150, -.01), (.158, .008), (.146, .018), (.132, .010), (.118, .014), (.001, .030)], bz, 34),): q.rotation_euler = Rm if (Rm.to_matrix() @ Vector((0, 0, 1))).y > 0 else (-1.5708, 0, 0); ch_.append(q)
lion = [E_((0, .36, .84), (.070, .050, .075), BZ, k=.02), E_((0, .405, .815), (.040, .035, .032), BZ, k=.02), L_((0, .395, .865), (0, .425, .835), .018, .016, BZ, .015)] + [E_((e * .030, .395, .865), (.020, .016, .012), BZ, k=.012) for e in (-1, 1)] + [cutE((e * .027, .412, .853), (.011, .012, .008), k=.006, col=(.03, .02, .01)) for e in (-1, 1)] + [cutE((0, .435, .797), (.026, .018, .008), k=.006, col=(.03, .02, .01))] + [L_((.075 * math.cos(a), .345, .845 + .080 * math.sin(a)), (.112 * math.cos(a + .25), .340, .845 + .116 * math.sin(a + .25)), .020, .008, BZ, .012) for a in [6.2832 * i / 15 for i in range(15)]]
sculpt('lion', lion, .0068, 1500, lambda p, n, c: (*c, .74, 0), .74, 0, var=.05)
# deck of planks, axle, pole and the yoke laid over the withers with its pads
ch_ += [box((0, -.33 + .125 * i, .462), (1.06 if i < 4 else 1.02 - .22 * (i - 3), .118, .045), wd2, .006) for i in range(6)] + [box((e * .40, -.10, .425), (.06, .62, .05), wd2, .01) for e in (-1, 1)] + [tube([(-.80, -.15, .46), (.80, -.15, .46)], .030, wd2, 10)]
ch_ += [tube([tuple(q) for q in curve([(0, -.10, .44), (0, .45, .50), (0, 1.10, .82), (0, 1.60, 1.22), (0, 1.92, 1.50)], 18)], lambda t: .044 - .014 * t, wd2, 12), lathe((0, 0, 0), [(.001, -.03), (.045, -.02), (.05, .02), (.03, .07), (.001, .085)], bz, 14)]; ch_[-1].location = (0, 1.94, 1.53); ch_[-1].rotation_euler = (-.9, 0, 0)
ch_ += [tube([tuple(q) for q in curve([(-.66, 1.84, 1.50), (-.52, 1.86, 1.585), (-.36, 1.88, 1.625), (-.16, 1.88, 1.56), (0, 1.88, 1.53), (.16, 1.88, 1.56), (.36, 1.88, 1.625), (.52, 1.86, 1.585), (.66, 1.84, 1.50)], 30)], .030, wd2, 10)] + [ell((e * .66, 1.84, 1.50), (.040, .040, .040), BZ, .22, 14) for e in (-1, 1)] + [ell((e * .36, 1.86, 1.575), (.17, .085, .045), RD, .9, 18) for e in (-1, 1)] + [tube([(.36 * s_ + e * .15, 1.87, 1.58), (.36 * s_ + e * .215, 1.80, 1.44), (.36 * s_ + e * .225, 1.72, 1.28)], .014, M_((.20, .035, .022), .48), 7) for e in (-1, 1) for s_ in (-1, 1)]
for e in (-1, 1): # eight turned spokes, felloe, iron tyre, bronze hub
    X = e * .70; w_ = [lathe((0, 0, 0), [(.455, -.026), (.462, -.024), (.462, .024), (.455, .026), (.440, .026), (.440, -.026), (.455, -.026)], iron, 48), lathe((0, 0, 0), [(.442, -.024), (.440, .024), (.395, .026), (.388, .016), (.388, -.016), (.395, -.026), (.442, -.024)], M_((.30, .022, .016), .34), 48), lathe((0, 0, 0), [(.001, -.10), (.045, -.10), (.055, -.06), (.078, -.045), (.082, 0), (.078, .045), (.055, .06), (.045, .10), (.001, .10)], bz, 22)]
    for i in range(8): a = 6.2832 * i / 8 + .2; w_ += [tube([(r_ * math.cos(a), r_ * math.sin(a), 0) for r_ in (.07, .12, .20, .24, .28, .33, .40)], lambda t: .017 + .013 * math.exp(-((t - .5) / .16) ** 2), wd2, 9), lathe((.245 * math.cos(a), .245 * math.sin(a), 0), [(.030, -.012), (.034, 0), (.030, .012)], bz, 12)]; w_[-1].rotation_euler = Vector((math.cos(a), math.sin(a), 0)).to_track_quat('Z', 'Y').to_euler()
    bpy.context.view_layer.update(); M = Matrix.Translation((X, -.15, .46)) @ Matrix.Rotation(1.5708, 4, 'Y')
    for q in w_: q.matrix_world = M @ q.matrix_world
    ch_ += w_
def mosaic(p, n, c):
    return c
take('car', ch_, mosaic, dist=.5); join('chariot', ['car', 'lion'])
# the charioteer: short tunic, laced leather corselet, bronze helmet with a red crest, cloak
OFF[2] = .5; LE_ = (.17, .070, .028); gown(.96, W, hem=.42, top=1.36, flare=.23, folds=12, amp=.016, tris=900); OFF[2] = 0
co = lambda g: np.maximum(1.44 - g[..., 2], g[..., 2] - 1.78); PEND.append(sculpt('cors', [E_((0, .005, 1.66), (.202, .158, .22), LE_), E_((0, .012, 1.45), (.196, .160, .22), LE_, k=.08)], .0125, 900, lambda p, n, c: (*[q * (1.7 if (p.z * 21) % 1 < .14 else .9) for q in c], .5, 0), .5, 0, clip=co))
OFF[:] = [0, 0, 0]; d_ = head(2.08, SK, tris=1400); arm2([(.19, 0, 1.78), (.27, .12, 1.60), (.20, .32, 1.52), (.12, .44, 1.50)], W, SK, .056); arm2([(-.19, 0, 1.78), (-.27, .12, 1.60), (-.20, .32, 1.52), (-.12, .44, 1.50)], W, SK, .056)
BZ_ = (.46, .24, .055); PEND.append(sculpt('helm', [E_((0, -.018, 2.15), (.156, .172, .152), BZ_), L_((-.10, .115, 2.145), (.10, .115, 2.145), .030, .030, BZ_, .03), E_((0, -.13, 2.03), (.125, .075, .085), BZ_, (.5, 0, 0), .03)] + [E_((e * .128, .055, 2.02), (.018, .050, .082), BZ_, (0, e * .12, 0), .02) for e in (-1, 1)] + [cutE((0, .18, 2.05), (.108, .125, .085), k=.012), cutE((0, .0, 1.98), (.118, .135, .18), k=.012)], .0115, 1300, None, .74, 0, var=.04))
PEND.append(sculpt('crest', [q for i in range(15) for q in [L_((0, -.018 + .165 * math.sin(-1.9 + .2 * i), 2.15 + .155 * math.cos(-1.9 + .2 * i)), (.006 * math.sin(i * 2), -.018 + .245 * math.sin(-1.95 + .2 * i), 2.15 + .255 * math.cos(-1.95 + .2 * i)), .022, .013, RD, .010)]], .0105, 900, None, .10, 1, var=.3))
ck_ = [E_((0, -.145 - .03 * i, 1.72 - .17 * i), (.20 + .018 * i, .062, .15), RD, (-.18, 0, 0), .08) for i in range(5)] + [L_((e * .17, .03, 1.80), (e * .15, -.13, 1.79), .045, .045, RD, .04) for e in (-1, 1)]; PEND.append(sculpt('cloak', ck_, .0155, 1100, None, .08, 2, bump=lambda g: -.013 * np.sin(g[..., 0] * 42 + 3 * np.sin(g[..., 2] * 4)) * np.clip((1.8 - g[..., 2]) * 1.6, .1, 1)))
take('driver', d_ + [tube([(e * .085, 0, 1.02), (e * .10, .01, .74), (e * .10, -.01, .53)], lambda t: .068 - .028 * t, M_(SK, .6), 10) for e in (-1, 1)] + [ell((e * .10, .05, .52), (.048, .115, .034), LE_, .5, 10) for e in (-1, 1)] + [tube([(e * .10 + .047 * math.cos(a), .047 * math.sin(a), .56 + .035 * k) for a in [6.2832 * i / 10 for i in range(11)]], .006, M_(LE_, .5), 4) for e in (-1, 1) for k in range(4)] + [ell((e * .145, .08, 1.79), (.026, .016, .026), GO, .2, 12) for e in (-1, 1)], dist=.4)
# Punic warship: 17 m, bronze ram, painted eye, striped sail
hw = M_((.20, .095, .04), .55); h, rim = hull(16, 3.4, 1.75, 1.25, hw, 40, .5); dk = obj('dk', [p for a, b in rim for p in ((a[0] * .96, a[1], min(a[2], 1.95) - .22), (b[0] * .96, b[1], min(b[2], 1.95) - .22))], [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(len(rim) - 1)], M_((.33, .20, .10), .7))
ship = [h, dk] + [tube([a for a, _ in rim], .09, M_(PU, .5), 7), tube([b for _, b in rim], .09, M_(PU, .5), 7), lathe((0, 7.3, .25), [(.001, 1.5), (.10, 1.3), (.24, .7), (.34, 0)], M_(GO, .25), 12), tube([(0, -7.6, 2.8), (0, -8.3, 3.7), (0, -8.1, 4.6), (0, -7.4, 4.9), (0, -7.0, 4.6)], lambda t: .20 - .12 * t, M_(GO, .4), 9), tube([(0, .4, 1), (0, .4, 9.2)], .13, wd, 9), tube([(-3.1, .55, 8.4), (3.1, .55, 8.4)], .09, wd, 8)]; ship[7 - 2].rotation_euler = (-1.5708, 0, 0)
for e in (-1, 1): ship += [ell((e * .78, 6.1, 1.35), (.06, .34, .20), W, .4, 16), ell((e * .84, 6.1, 1.35), (.05, .13, .14), HR, .2, 12), tube([(e * 3.0, .5, 8.3), (e * 1.4, -4, 1.9)], .02, M_(CR), 4)] + [lathe((e * 1.52, -3.6 + 1.2 * i, 2.05), [(.001, -.05), (.33, -.03), (.30, .03), (.10, .07), (.001, .09)], M_([RD, GO, BL][i % 3], .4), 14) for i in range(7)]
for o in ship: 
    if o.name.startswith('lathe') and abs(o.location.x) > 1.4: o.rotation_euler = (0, 1.5708 * (1 if o.location.x > 0 else -1), 0)
nx, nz = 14, 8; sl = obj('sl', [(-2.9 + 5.8 * i / nx, .65 + 1.1 * math.sin(math.pi * i / nx) ** .7 * math.sin(math.pi * (.12 + .8 * j / nz)), 3.6 + 4.7 * j / nz) for j in range(nz + 1) for i in range(nx + 1)], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)], M_((.70, .66, .57), .95), True); q = sl.modifiers.new('s', 'SOLIDIFY'); q.thickness = .03; q = sl.modifiers.new('u', 'SUBSURF'); q.levels = 1
take('ship', ship, dist=1.5); take('sail', [sl], lambda p, n, c: PU if (abs(p.x) % 1.66) > 1.05 else c, ao=False)
take('oars', [tube([(1.5, -4.2 + .8 * i, 1.15), (4.3, -4.4 + .8 * i, -.15)], .04, wd, 5) for i in range(11)] + [box((4.35, -4.4 + .8 * i, -.17), (.55, .05, .20), wd, 0, (0, .43, 0)) for i in range(11)], ao=False)
# cork raft, rope swing handle, spray can, sled
ck = M_((.30, .19, .11), .95); take('raft', [(lambda o: (setattr(o, 'rotation_euler', (1.5708, 0, 0)), o)[1])(lathe((-.56 + .28 * i, .95 + .12 * (i % 2), .02), [(.001, 0), (.13, .0), (.145, .1), (.145, 1.9), (.13, 2.0), (.001, 2.0)], ck, 10)) for i in range(5)] + [box((0, y, .15), (1.45, .09, .06), wd, .01) for y in (-.6, 0, .62)] + [tube([(-.72, y, .17), (-.3, y + .02, .20), (.3, y - .02, .20), (.72, y, .17)], .02, M_(CR), 5) for y in (-.6, .62)], lambda p, n, c: tuple(x * (1 + .5 * noise.noise(p * 9)) for x in c))
take('handle', [tube([(-.42, 0, 0), (.42, 0, 0)], .035, wd, 8)] + [tube([(e * .36, 0, 0), (e * .10, 0, .7), (0, 0, 1.0)], .018, M_(CR), 6) for e in (-1, 1)] + [lathe((e * .3, 0, 0), [(.001, -.05), (.05, -.04), (.055, 0), (.05, .04), (.001, .05)], M_(RD), 8) for e in (-1, 1)], ao=False)
ONLY = os.environ.get('ONLY')
if ONLY: [P.pop(k) for k in list(P) if k not in ONLY.split(',')]
bake([[k] for k in P])
for k, n in (('horses', 3600), ('chariot', 2600), ('legD', 200), ('legP', 200), *((k, 900) for k in ('man', 'man2', 'woman', 'woman2', 'kid', 'kid2', 'elder', 'nomad'))): k in P and lighter(k, n)
pack()
if len(sys.argv) > 2:
    for o in list(bpy.context.scene.objects): 
        if o.type == 'MESH': bpy.data.objects.remove(o)
    vc = bpy.data.materials.new('vc'); vc.use_nodes = True; at = vc.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; bb = next(x for x in vc.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); vc.node_tree.links.new(at.outputs[0], bb.inputs['Base Color'])
    rows = [[k for k in P if not k.startswith(('arm', 'leg', 'ship', 'sail', 'oars', 'chariot', 'driver', 'horses', 'cart'))], ['cart', 'horses', 'chariot', 'driver', 'armC', 'legD'], ['ship', 'sail', 'oars']]; z = 0
    for r, sp, dz in zip(rows, (.95, 2.6, 10), (0, -3.4, -12)):
        for i, k in enumerate(r):
            V, N, C_, I, *_ = P[k]; o = obj(k, [tuple(p) for p in V], [tuple(I[a:a + 3]) for a in range(0, len(I), 3)], vc, True); a = o.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); [setattr(a.data[j], 'color', (*c[:3], 1)) for j, c in enumerate(C_)]; o.location = ((i - (len(r) - 1) / 2) * sp, 0, dz); o.rotation_euler = (0, 0, .5)
    cam((0, 40, -1), (90, 0, 180), ortho=17); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1; render(sys.argv[2], 1700, 1500)
