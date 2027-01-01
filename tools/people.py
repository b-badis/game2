"""People, animals and vehicles of the living streets and the signature rides, packed to life.bin. usage: people.py <out.bin> [preview.png]"""
from meshlib import *
reset(8)
SK, SK2, HR = (.46, .25, .14), (.36, .18, .095), (.018, .013, .011)
W, CR, BL, RD, GN, BR, PU, GO = (.66, .63, .56), (.50, .42, .29), (.035, .11, .32), (.40, .03, .025), (.03, .17, .09), (.17, .085, .04), (.16, .03, .17), (.62, .38, .09)
M_ = lambda c, r=.85: mat('p%d' % len(bpy.data.materials), c, r)
def robe(prof, c, folds=9, amp=.05, seg=36, trim=None, sx=1, sy=.82):
    v, f = [], []; zt, zb = max(z for _, z in prof), min(z for _, z in prof)
    for r, z in prof:
        k = ((zt - z) / (zt - zb)) ** 1.2
        for i in range(seg): a = 6.2832 * i / seg; q = r * (1 + amp * k * (math.sin(a * folds) + .5 * math.sin(a * (folds + 4) + 1))); v.append((q * math.cos(a) * sx, q * math.sin(a) * sy, z))
    for j in range(len(prof) - 1): f += [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for i in range(seg)]
    return obj('robe', v, f, M_(c), True)
def ell(c, r, col, rough=.7, seg=14, rot=(0, 0, 0)):
    n = 8; o = lathe(c, [(max(.001, math.sin(math.pi * i / n)), -math.cos(math.pi * i / n)) for i in range(n + 1)], M_(col, rough), seg); o.scale = r; o.rotation_euler = rot; return o
def head(z, skin, hair=HR, tache=0, beard=0, y=0, s=1):
    o = [ell((0, y, z), (.155 * s, .165 * s, .195 * s), skin, .6, 20), ell((0, y + .165 * s, z - .01), (.028 * s, .045 * s, .045 * s), skin, .6, 10), lathe((0, y, z - .32 * s), [(.075, 0), (.07, .2)], M_(skin, .6), 12)]
    for e in (-1, 1): o += [ell((e * .058 * s, y + .147 * s, z + .035 * s), (.022 * s, .014 * s, .028 * s), (.02, .012, .01), .1, 10), ell((e * .155 * s, y, z), (.02, .035, .05), skin, .6, 8), box((e * .058 * s, y + .152 * s, z + .083 * s), (.06 * s, .02, .014), M_(hair), .004, (0, e * .15, 0))]
    o.append(box((0, y + .158 * s, z - .088 * s), (.06 * s, .02, .012), M_((.35, .09, .07)), .004))
    if tache: o += [ell((e * .035, y + .165, z - .058), (.045, .022, .018), hair if tache < 2 else (.55, .53, .5), .8, 8, (0, e * .25, 0)) for e in (-1, 1)]
    if beard: o.append(ell((0, y + .085, z - .13), (.105, .10, .10), (.55, .53, .5) if beard > 1 else hair, .9, 12))
    return o
def shoes(c=BR, y=.07): return [ell((e * .10, y, .045), (.07, .14, .05), c, .5, 10) for e in (-1, 1)]
def sleeve(name, c, skin, cuff=None):
    """right arm hanging down from the shoulder (pivot)"""
    o = tube([(0, 0, .02), (.05, 0, -.10), (.075, .02, -.30), (.08, .06, -.48)], lambda t: .078 + .018 * t, M_(c), 10); take(name, [o, ell((.08, .08, -.56), (.05, .055, .075), skin, .6, 10), tube([(.08, .055, -.47), (.08, .065, -.50)], .10, M_(cuff or c), 10)], dist=.3)
chech = lambda z, c=(.42, .02, .018): [lathe((0, -.01, z), [(.158, 0), (.165, .02), (.15, .12), (.12, .15), (.001, .155)], M_(c, .8), 20), tube([(0, -.01, z + .15), (0, -.02, z + .19)], .008, M_(HR), 5)]
J = [(.001, 1.40), (.10, 1.395), (.20, 1.33), (.235, 1.20), (.245, .95), (.27, .6), (.31, .25), (.335, .10)]
def emb(c, g): # braided front of a jebba
    return [box((0, .195, 1.14), (.022, .03, .40), M_(g, .5)), box((0, .19, .93), (.13, .03, .022), M_(g, .5))] + [box((e * .05, .19, 1.20 - .06 * k), (.03, .03, .010), M_(g, .5)) for e in (-1, 1) for k in range(5)]
take('man', [robe(J, CR)] + emb(CR, W) + head(1.60, SK, tache=1) + chech(1.70) + shoes())
take('man2', [robe(J, BL)] + emb(BL, GO) + head(1.60, SK2, beard=2, tache=2) + chech(1.70) + shoes())
bn = robe([(.001, 1.5), (.12, 1.46), (.25, 1.34), (.33, 1.05), (.38, .6), (.43, .2)], BR, 7, .06, sy=.8); hd_ = robe([(.001, 1.93), (.12, 1.86), (.20, 1.70), (.215, 1.55), (.19, 1.43)], BR, 5, .02, sy=1)
take('elder', [bn, hd_] + head(1.60, SK, tache=2, beard=2, y=.07) + [box((0, .3, .95), (.02, .03, .7), M_(W))] + shoes() + [tube([(.42, .2, 0), (.42, .2, 1.05), (.40, .2, 1.16), (.34, .2, 1.14)], .018, M_((.2, .1, .05)), 6)])
sf = [(.001, 1.83), (.10, 1.80), (.175, 1.70), (.19, 1.56), (.18, 1.44), (.24, 1.30), (.27, 1.05), (.29, .7), (.33, .3), (.35, .08)]
take('woman', [robe(sf, W, 8, .05)] + [x for x in head(1.60, SK, y=.055)] + [ell((0, .145, 1.74), (.10, .06, .05), HR, .5), box((0, .245, 1.0), (.10, .02, .5), M_(RD), .01)] + shoes(RD))
ml = lambda p, n, c: ((GO if math.sin(p.z * 55) > .85 else (.50, .035, .03) if math.sin(p.z * 16) > -.2 else (.10, .02, .09)) if p.z < 1.36 and c[0] > .3 and c[1] < .08 else c)
take('woman2', [robe([(.001, 1.38), (.10, 1.36), (.19, 1.28), (.20, 1.1), (.18, .95), (.25, .6), (.33, .2), (.35, .08)], RD, 10, .07)] + head(1.56, SK) + [robe([(.001, 1.80), (.13, 1.76), (.185, 1.66), (.19, 1.54), (.16, 1.44)], GO, 6, .02, sy=1).copy() if 0 else lathe((0, -.045, 0), [(.16, 1.44), (.19, 1.56), (.18, 1.68), (.12, 1.77), (.001, 1.80)], M_(GO), 20)] + [ell((e * .10, .17, 1.22), (.035, .015, .035), GO, .2) for e in (-1, 1)] + [tube([(-.10, .18, 1.22), (-.04, .215, 1.14), (.04, .215, 1.14), (.10, .18, 1.22)], .010, M_(GO, .2), 5)] + shoes(), ml)
take('kid', [robe([(.001, 1.02), (.08, 1.0), (.14, .95), (.155, .8), (.17, .55)], GN, 6, .03)] + head(1.19, SK, s=.98) + [lathe((0, -.01, 1.22), [(.165, .0), (.165, .08), (.12, .16), (.001, .185)], M_(HR), 18)] + [tube([(e * .07, 0, .58), (e * .075, 0, .10)], .05, M_((.05, .07, .13)), 8) for e in (-1, 1)] + [ell((e * .08, .05, .04), (.05, .10, .045), W, .5, 8) for e in (-1, 1)], lambda p, n, c: (W if math.sin(p.z * 60) > .1 else GN) if p.z < .99 and c[1] > c[0] else c)
take('kid2', [robe([(.001, 1.02), (.08, 1.0), (.14, .95), (.15, .8), (.24, .42)], (.62, .26, .05), 7, .08)] + head(1.19, SK, s=.98) + [ell((0, -.03, 1.25), (.172, .172, .175), HR, .5, 18), ell((.16, -.06, 1.20), (.06, .06, .10), HR, .5), ell((-.16, -.06, 1.20), (.06, .06, .10), HR, .5)] + [tube([(e * .07, 0, .45), (e * .07, 0, .08)], .038, M_(SK, .6), 8) for e in (-1, 1)] + [ell((e * .07, .04, .035), (.045, .09, .04), RD, .5, 8) for e in (-1, 1)])
# tea seller: tray of glasses on one hand
gl = [lathe((.34 + .085 * math.cos(i * 1.05), .22 + .085 * math.sin(i * 1.05), 1.235), [(.022, 0), (.026, .07), (.001, .065)], M_((.42, .13, .02), .1), 8) for i in range(6)] + [lathe((.34, .22, 1.235), [(.001, 0), (.05, .01), (.06, .06), (.035, .11), (.01, .15), (.001, .16)], M_((.6, .6, .58), .15), 12)]
take('tea', [robe(J, W)] + emb(W, RD) + [robe([(.245, .98), (.25, .6), (.26, .45)], GN, 6, .02)] + head(1.60, SK, tache=1) + chech(1.70) + shoes() + gl + [lathe((.34, .22, 1.215), [(.001, 0), (.17, .005), (.18, .03), (.17, .02)], M_(GO, .2), 20), tube([(.20, 0, 1.28), (.34, .03, 1.08), (.34, .20, 1.18)], .065, M_(W), 9), ell((.34, .21, 1.19), (.06, .07, .03), SK, .6)])
# darbuka player on a stool
lap = [tube([(e * .10, 0, .60), (e * .15, .34, .60), (e * .15, .36, .08)], .085, M_(CR), 9) for e in (-1, 1)] + [ell((e * .15, .42, .05), (.06, .13, .05), BR, .5) for e in (-1, 1)]
take('drum', [robe([(.001, 1.20), (.10, 1.195), (.20, 1.13), (.235, 1.0), (.24, .8), (.25, .55)], CR, 7, .02), lathe((0, 0, 0), [(.20, 0), (.20, .5), (.22, .52), (.001, .53)], M_(BR), 16)] + lap + head(1.40, SK, tache=1) + chech(1.50) + [(lambda o: (setattr(o, 'rotation_euler', (-.95, 0, -.5)), o)[1])(lathe((-.14, .16, .72), [(.10, -.20), (.06, -.05), (.06, .02), (.15, .16), (.155, .24), (.145, .25), (.001, .245)], M_((.52, .48, .40), .3), 20))] + [tube([(-.2, .02, 1.08), (-.30, .14, .92), (-.20, .30, .90)], .06, M_(CR), 9), ell((-.18, .33, .90), (.05, .06, .04), SK, .6)], lambda p, n, c: ((.03, .10, .30) if math.sin(p.x * 60) * math.sin(p.z * 60) > .2 else c) if .49 < c[0] < .53 and abs(c[2] - .40) < .02 else c)
# mezoued player: goatskin bag and twin horns
take('pipe', [robe(J, RD)] + emb(RD, GO) + head(1.60, SK2, tache=1) + chech(1.70, (.02, .02, .02)) + shoes() + [ell((.20, .22, 1.10), (.15, .15, .24), (.30, .20, .12), .6, 14, (.2, .5, 0)), tube([(.10, .24, 1.28), (.02, .22, 1.47)], .014, M_(BR), 6)] + [tube([(.12 + e * .025, .30, .98), (.02 + e * .025, .42, .76)], .018, M_((.45, .30, .12)), 6) for e in (0, 1)] + [lathe((.02 + e * .05, .43, .70), [(.02, .08), (.05, 0), (.045, .0)], M_((.05, .04, .03), .2), 10) for e in (0, 1)] + [tube([(e * .2, 0, 1.28), (e * .26, .18, 1.0), (.06 + e * .04, .36, .90)], .062, M_(RD), 9) for e in (-1, 1)] + [ell((.06 + e * .04, .38, .88), (.045, .05, .04), SK2, .6) for e in (-1, 1)])
# desert traveller with a wound tagelmust
take('nomad', [robe(J, (.045, .08, .24), 9, .07)] + head(1.60, SK2) + [lathe((0, 0, 1.64 + .045 * i), [(.15, -.03), (.195 - .012 * i, 0), (.15, .035)], M_((.03, .07, .26), .8), 18) for i in range(4)] + [ell((0, 0, 1.76), (.15, .15, .07), (.03, .07, .26)), lathe((0, .012, 1.44), [(.14, 0), (.185, .05), (.180, .11), (.15, .12)], M_((.03, .07, .26), .8), 18)] + shoes())
for n, c, s, k in (('armC', CR, SK, W), ('armB', BL, SK2, GO), ('armW', W, SK, None), ('armR', RD, SK, GO), ('armG', GN, SK, None), ('armN', (.045, .08, .24), SK2, None), ('armO', (.62, .26, .05), SK, None), ('armD', BR, SK, None)): sleeve(n, c, s, k)
# cat
K = (.42, .17, .045); blob('cat', [((0, -.02, .24), (.085, .20, .09), (0, 0, 0), K), ((0, .17, .30), (.07, .08, .08), (0, 0, 0), K), ((0, .25, .39), (.075, .07, .065), (0, 0, 0), K), ((0, .31, .375), (.035, .03, .03), (0, 0, 0), W)] + [((e * .045, .24, .46), (.018, .012, .035), (0, e * .2, 0), K) for e in (-1, 1)] + [((e * .05, y, .10), (.026, .03, .11), (0, 0, 0), K) for e in (-1, 1) for y in (-.14, .15)] + [((0, -.24 - .03 * i, .27 + .05 * i), (.022, .03, .04), (.5, 0, 0), K) for i in range(6)], .014, 2, .7, tweak=lambda p, n, c: tuple(x * (.55 if math.sin(p.y * 70) > .55 and p.z > .22 else 1.1) for x in c))
# porter pushing a loaded handcart (moves towards the rider)
wd, ir = M_((.24, .12, .055), .7), M_((.05, .045, .04), .5)
def wheel(x, y, r, m, n=10, w=.05): o = [lathe((0, 0, 0), [(r - .05, -w), (r, -w), (r, w), (r - .05, w), (r - .05, -w)], m, 24), lathe((0, 0, 0), [(.001, -w * 1.6), (.07, -w * 1.6), (.07, w * 1.6), (.001, w * 1.6)], m, 10)] + [tube([(0, 0, 0), ((r - .03) * math.cos(6.2832 * i / n), (r - .03) * math.sin(6.2832 * i / n), 0)], .018, m, 5) for i in range(n)]; [(setattr(q, 'rotation_euler', (0, 1.5708, 0)), setattr(q, 'location', (x, y, r))) for q in o]; return o
sk = [ell((x, y, z), (.24, .28, .20), c, .9, 12, (0, 0, a)) for x, y, z, c, a in ((-.24, .55, .92, CR, .2), (.24, .6, .92, (.45, .30, .16), 1), (0, .2, .93, CR, .5), (0, .5, 1.20, (.52, .46, .35), .1), (-.28, .15, .92, (.45, .30, .16), .2), (.28, .18, .90, (.52, .46, .35), .7))]
take('cart', wheel(-.56, .42, .40, wd) + wheel(.56, .42, .40, wd) + [box((0, .38, .70), (.96, 1.15, .07), wd, .01), box((-.48, .38, .80), (.04, 1.15, .16), wd), box((.48, .38, .80), (.04, 1.15, .16), wd)] + [tube([(e * .36, -.2, .72), (e * .32, -.95, .92)], .025, wd, 6) for e in (-1, 1)] + sk + [(setattr(q, 'location', (q.location.x, q.location.y - 1.25, q.location.z)), q)[1] for q in [robe(J, BL)] + head(1.60, SK, tache=1) + chech(1.70) + shoes()] + [tube([(e * .2, -1.25, 1.28), (e * .30, -1.12, 1.05), (e * .32, -.95, .95)], .068, M_(BL), 9) for e in (-1, 1)], dist=.7)
# racing chariot: two horses, car and driver, facing away from the rider
def horse(x, c, d): 
    p = [((x, 1.5, 1.22), (.24, .58, .27), (0, 0, 0), c), ((x, 1.05, 1.28), (.24, .28, .27), (0, 0, 0), c), ((x, 2.0, 1.30), (.21, .24, .28), (0, 0, 0), c)] + [((x, 2.12 + .09 * i, 1.42 + .11 * i), (.12 - .007 * i, .15, .16), (.5, 0, 0), c) for i in range(5)] + [((x, 2.62, 1.90), (.09, .22, .11), (-.6, 0, 0), c), ((x, 2.76, 1.78), (.065, .10, .075), (-.6, 0, 0), d)] + [((x + e * .05, 2.50, 2.06), (.02, .025, .06), (0, 0, 0), c) for e in (-1, 1)]
    p += [((x, 2.02 + .09 * i, 1.64 + .10 * i), (.03, .09, .10), (.5, 0, 0), d) for i in range(5)] + [((x, .80 - .05 * i, 1.30 - .11 * i), (.05, .06, .12), (.3, 0, 0), d) for i in range(6)]
    return p
def hleg(name, c): blob(name, [((0, 0, -.08 - .14 * i), (.085 - .008 * i, .10 - .010 * i, .11), (0, 0, 0), c) for i in range(6)] + [((0, .03, -.94), (.055, .075, .05), (0, 0, 0), (.03, .025, .02))], .03, 2, .5)
blob('horses', horse(-.36, (.20, .075, .03), HR) + horse(.36, (.60, .57, .52), (.30, .28, .25)), .032, 3, .32, mix=.05); hleg('legD', (.20, .075, .03)); hleg('legP', (.60, .57, .52))
cb = obj('cb', [(r * math.cos(a) * 1.0, r * math.sin(a) * .72 - .15, z) for z, r in ((.5, .55), (1.18, .62)) for a in [math.pi * i / 16 for i in range(17)]], [(i, i + 1, i + 18, i + 17) for i in range(16)], M_((.42, .03, .025), .4)); q = cb.modifiers.new('s', 'SOLIDIFY'); q.thickness = .05
take('chariot', [cb, box((0, -.15, .47), (1.15, .85, .07), wd), tube([(.62 * math.cos(math.pi * i / 16), .62 * .72 * math.sin(math.pi * i / 16) - .15, 1.2) for i in range(17)], .035, M_(GO, .25), 7), tube([(0, .2, .52), (0, 1.2, .9), (0, 1.9, 1.35)], .045, wd, 7), box((0, 1.9, 1.52), (1.1, .07, .07), wd)] + wheel(-.70, -.15, .46, M_(GO, .35), 8) + wheel(.70, -.15, .46, M_(GO, .35), 8) + [box((e * .36, 1.9, 1.38), (.52, .10, .40), M_(RD), .03) for e in (-1, 1)], dist=.7)
take('driver', [robe([(.001, 1.90), (.10, 1.89), (.19, 1.82), (.21, 1.6), (.19, 1.4), (.28, 1.0)], W, 8, .05), ell((0, 0, 2.10), (.16, .17, .20), SK, .6, 16), lathe((0, 0, 2.12), [(.185, -.08), (.185, .05), (.14, .17), (.001, .21)], M_(GO, .25), 20), box((0, -.03, 2.36), (.04, .36, .12), M_(RD), .02)] + [tube([(e * .05, 0, 1.05), (e * .1, 0, .5)], .06, M_(SK, .6), 8) for e in (-1, 1)] + [tube([(e * .18, 0, 1.78), (e * .26, .25, 1.55), (e * .12, .48, 1.50)], .05, M_(SK, .6), 8) for e in (-1, 1)] + [robe([(.20, 1.84), (.24, 1.5), (.30, 1.05)], RD, 7, .08, sy=.5)], dist=.4)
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
bake([[k] for k in P]); pack()
if len(sys.argv) > 2:
    for o in list(bpy.context.scene.objects): 
        if o.type == 'MESH': bpy.data.objects.remove(o)
    vc = bpy.data.materials.new('vc'); vc.use_nodes = True; at = vc.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; bb = next(x for x in vc.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); vc.node_tree.links.new(at.outputs[0], bb.inputs['Base Color'])
    rows = [[k for k in P if not k.startswith(('arm', 'leg', 'ship', 'sail', 'oars', 'chariot', 'driver', 'horses', 'cart'))], ['cart', 'horses', 'chariot', 'driver', 'armC', 'legD'], ['ship', 'sail', 'oars']]; z = 0
    for r, sp, dz in zip(rows, (.95, 2.6, 10), (0, -3.4, -12)):
        for i, k in enumerate(r):
            V, N, C_, I, *_ = P[k]; o = obj(k, [tuple(p) for p in V], [tuple(I[a:a + 3]) for a in range(0, len(I), 3)], vc, True); a = o.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); [setattr(a.data[j], 'color', (*c[:3], 1)) for j, c in enumerate(C_)]; o.location = ((i - (len(r) - 1) / 2) * sp, 0, dz); o.rotation_euler = (0, 0, .5)
    cam((0, 40, -1), (90, 0, 180), ortho=17); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1; render(sys.argv[2], 1700, 1500)
