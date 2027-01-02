# Flying brooms and what the broom match needs: palm broom, ball, golden dragonfly, flying prickly pear, rings, spectators. usage: python brooms.py <out.bin> [preview.png]
from meshlib import *
_c = {}
def M_(c, r=.85): return _c.setdefault((c, r), mat('b%d' % len(_c), c, rough=r))
def ell(c, r, col, ro=.8, n=14, e=(0, 0, 0)):
    o = lathe((0, 0, 0), [(max(.001, math.sin(math.pi * i / (n // 2 + 2))), -math.cos(math.pi * i / (n // 2 + 2))) for i in range(n // 2 + 3)], M_(col, ro), n); o.scale = r; o.rotation_euler = e; o.location = c; return o
WOOD, PALM, CORD, BRASS, RED, CREAM = (.27, .13, .05), (.50, .36, .13), (.03, .09, .52), (.74, .48, .10), (.52, .03, .02), (.85, .78, .60)
rr = random.Random(5)
# ---- the broom: olive-wood handle with a slight curve, palm leaves tied with wool cord, woven seat, two pegs for the feet
hz = lambda y: .05 * math.sin((y + .9) * 1.6) + .035 * max(0, y - .6) ** 2
o = [tube([(.008 * math.sin(y * 7), y, hz(y)) for y in [-.80 + .09 * i for i in range(23)]], lambda t: .034 - .008 * t + .003 * math.sin(t * 40), M_(WOOD, .45), 12)]
y1 = -.80 + .09 * 22; o += [ell((0, y1, hz(y1)), (.040, .060, .040), BRASS, .15, 14), ell((0, y1 + .05, hz(y1)), (.020, .030, .020), BRASS, .15, 10)]
for i in range(150):  # leaves: long flat blades spreading out and closing again at the tip
    a, q = rr.uniform(0, 6.2832), math.sqrt(rr.uniform(.02, 1)); L = rr.uniform(.72, .98) * (1.06 - .16 * q); ca, sa = math.cos(a), math.sin(a); col = tuple(x * rr.uniform(.70, 1.25) for x in PALM) if rr.random() > .18 else (.25 * rr.uniform(.8, 1.2), .30, .09)
    pts = [(-.66 - L * t, q * (.045 + .17 * math.sin(min(1, t * 1.25) * 1.9) ** 1.1 * (1 - .25 * t))) for t in (0, .2, .45, .7, 1)]; w = [.008, .013, .015, .012, .002]; v, f = [], []
    for (y, r), k in zip(pts, w): v += [(r * ca - k * sa, y, r * sa * .86 + k * ca + hz(-.8)), (r * ca + k * sa, y, r * sa * .86 - k * ca + hz(-.8))]
    f = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(4)]; b = obj('bl', v, f, M_(tuple(round(x, 2) for x in col), .8)); m = b.modifiers.new('s', 'SOLIDIFY'); m.thickness = .006; o.append(b)
for y, r in ((-.70, .062), (-.735, .070), (-.77, .078), (-.805, .086), (-1.02, .170), (-1.05, .174)): c = lathe((0, 0, 0), [(r - .012, -.016), (r + .008, -.010), (r + .012, 0), (r + .008, .010), (r - .012, .016)], M_(CORD, .95), 20); c.rotation_euler = (1.5708, 0, 0); c.location = (0, y, hz(-.8)); c.scale = (1, .88, 1); o.append(c)
# woven seat with fringe
n, k = 10, 8; v = []
for j in range(n + 1):
    for i in range(k + 1): a = -1.9 + 3.8 * i / k; y = -.42 + .62 * j / n; r = .052 + .012 * math.sin(math.pi * j / n); v.append((r * 1.35 * math.sin(a), y, hz(y) + r * math.cos(a) - (.03 if abs(a) > 1.8 else 0)))
o.append(obj('st', v, [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(n) for i in range(k)], M_(RED, .95), True)); m = o[-1].modifiers.new('s', 'SOLIDIFY'); m.thickness = .018
for e in (-1, 1): o += [tube([(0, -.50, hz(-.5) - .01), (e * .12, -.52, -.13), (e * .22, -.53, -.15)], .012, M_(BRASS, .2), 7)] + [tube([(e * .068, -.40 + .58 * i / 11, hz(-.4) - .02), (e * .075, -.40 + .58 * i / 11, hz(-.4) - .075)], .005, M_(CREAM), 4) for i in range(12)]
# team pennant behind the seat
v = [(0, -.55, .07), (0, -.57, .36), (0, -1.05, .23)]; o += [tube([(0, -.55, .0), (0, -.57, .38)], .008, M_(BRASS, .2), 6), obj('pn', v, [(0, 1, 2)], M_(CORD, .9))]; m = o[-1].modifiers.new('s', 'SOLIDIFY'); m.thickness = .008
def balc(p, n_, c):
    if c[0] > .45 and c[1] < .05 and -.45 < p.y < .22: q = abs((p.y * 9) % 1 - .5) + abs(p.x) * 4; return CREAM if .42 < q < .55 else (.62, .40, .05) if q < .16 else c
    if c[:2] == WOOD[:2]: return tuple(x * (1 + .5 * noise.noise(Vector((p.x * 60, p.y * 5, p.z * 60)))) for x in c)
    return c
take('balai', o, balc, dist=.3)
# ---- ball: red leather with cream stitching, like a pomegranate
def ballc(p, n_, c): a = math.atan2(p.y, p.x); s = abs(math.sin(a * 3)) * math.hypot(p.x, p.y); return CREAM if s < .022 or abs(p.z) < .016 else tuple(x * (1 + .25 * noise.noise(p * 14)) for x in c)
b = [ell((0, 0, 0), (.36, .36, .36), (.50, .035, .03), .35, 40)] + [tube([(.05 * math.cos(a), .05 * math.sin(a), .34), (.10 * math.cos(a), .10 * math.sin(a), .44)], lambda t: .022 * (1 - t) + .004, M_(BRASS, .3), 5) for a in [i * 1.0472 for i in range(6)]]; take('ball', b, ballc, ao=False)
# ---- dragonfly of gold: body, and one wing used four times
GO = (.90, .58, .08); d = [ell((0, .20, .02), (.10, .10, .09), GO, .1, 16), ell((0, .05, 0), (.085, .15, .09), GO, .12, 16)] + [ell((e * .07, .25, .05), (.055, .06, .055), (.02, .30, .28), .05, 12) for e in (-1, 1)] + [ell((0, -.12 - .105 * i, .005 * i), (.040 - .003 * i, .062, .040 - .003 * i), GO if i % 2 else (.10, .30, .26), .1, 10) for i in range(7)] + [tube([(e * .05, .10 - .07 * j, -.05), (e * .12, .12 - .09 * j, -.12), (e * .10, .14 - .09 * j, -.19)], .008, M_(GO, .2), 4) for e in (-1, 1) for j in range(3)]; take('dfly', d, ao=False)
v = [(0, 0, 0), (.18, .035, 0), (.42, .060, 0), (.60, .045, 0), (.66, 0, 0), (.58, -.055, 0), (.36, -.075, 0), (.14, -.045, 0)]; w = obj('w', v, [tuple(range(8))], M_((.80, .88, .80), .05)); m = w.modifiers.new('s', 'SOLIDIFY'); m.thickness = .006; take('dwing', [w] + [tube([v[0], v[i]], .004, M_(GO, .2), 4) for i in (2, 4, 6)], ao=False)
# ---- prickly pear with a temper
pr = [ell((0, 0, 0), (.30, .30, .38), (.62, .10, .05), .4, 24)]
for i in range(70): z = 1 - 2 * (i + .5) / 70; a = i * 2.39996; q = math.sqrt(1 - z * z); p = Vector((q * math.cos(a) * .30, q * math.sin(a) * .30, z * .38)); u = Vector((p.x / .09, p.y / .09, p.z / .144)).normalized(); pr += [tube([p, p + u * .11], lambda t: .012 * (1 - t) + .001, M_((.90, .80, .50), .5), 4)]
pr += [ell((e * .11, .255, .09), (.062, .04, .075), (.95, .95, .9), .2, 12) for e in (-1, 1)] + [ell((e * .105, .290, .08), (.028, .02, .036), (.01, .01, .01), .1, 10) for e in (-1, 1)] + [box((e * .11, .285, .175), (.12, .03, .028), M_((.10, .02, .01)), .008, (0, e * .45, 0)) for e in (-1, 1)]
take('hendi', pr, lambda p, n_, c: tuple(a * (1 - max(0, p.z) * 1.6) + b * max(0, p.z) * 1.6 for a, b in zip(c, (.75, .42, .05))) if c[1] == .10 else c, ao=False)
# ---- rings, facing +y. ring = race (radius 1.9, star knot on top), hoop = goal (radius 1.55)
def tor(R_, r, m, n=40): return tube([(R_ * math.cos(a), 0, R_ * math.sin(a)) for a in [6.2832 * i / n for i in range(n + 1)]], r, m, 9)
rg = [tor(2.1, .085, M_(GO, .12)), tor(2.1, .05, M_(GO, .12))] + [ell((2.1 * math.cos(a), 0, 2.1 * math.sin(a)), (.15, .13, .15), (.02, .22, .50) if i % 2 else (.62, .05, .03), .15, 10) for i, a in enumerate([6.2832 * i / 16 for i in range(16)])]; take('ring', rg, ao=False)
take('hoop', [tor(1.55, .10, M_(GO, .12), 36)] + [lathe((0, 0, -1.72), [(.001, -.1), (.16, -.08), (.19, 0), (.13, .08), (.10, .16), (.001, .18)], M_(GO, .15), 14)], ao=False)
# ---- spectators in a few triangles: cap, head, robe with raised or folded arms
for k, robe, cap, up in (('fanA', CORD, RED, 1), ('fanB', CREAM, RED, 0), ('fanC', CORD, CREAM, 1)):
    f = [lathe((0, 0, 0), [(.24, 0), (.20, .55), (.16, .95), (.001, 1.02)], M_(robe), 7), ell((0, .01, 1.14), (.12, .12, .14), (.48, .27, .15), .8, 7), lathe((0, 0, 1.20), [(.125, 0), (.10, .13), (.001, .135)], M_(cap), 7)] + [tube([(e * .15, 0, .90), (e * .30, .05, 1.02 if up else .72), (e * (.26 if up else .12), .08, 1.38 if up else .66)], .05, M_(robe), 4) for e in (-1, 1)]; take(k, f, ao=False)
bake([['balai']]); lighter('balai', 900); lighter('ring', 620); pack()
if len(sys.argv) > 2:
    for q in list(bpy.context.scene.objects):
        if q.type == 'MESH': bpy.data.objects.remove(q)
    vc = bpy.data.materials.new('vc'); vc.use_nodes = True; at = vc.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; bb = next(x for x in vc.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); vc.node_tree.links.new(at.outputs[0], bb.inputs['Base Color'])
    for k, loc, rot, s in (('balai', (-1.9, 0, 1.1), 1.2, 1.5), ('balai_lo', (1.9, 0, 1.1), 1.2, 1.5), ('ball', (-3, 0, -.9), 0, 1.3), ('dfly', (-1.6, 0, -.9), 2.4, 1.8), ('hendi', (0, 0, -.9), 2.8, 1.5), ('ring', (2.3, 0, -1.2), .4, .5), ('fanA', (3.9, 0, -1.9), 3, 1), ('fanB', (4.5, 0, -1.9), 3, 1)):
        V, N, C_, I, *_ = P[k]; q = obj(k, [tuple(p) for p in V], [tuple(I[a:a + 3]) for a in range(0, len(I), 3)], vc, True); a = q.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); [setattr(a.data[j], 'color', (*c[:3], 1)) for j, c in enumerate(C_)]; q.location = loc; q.rotation_euler = (0, 0, rot); q.scale = (s, s, s)
    cam((0, 40, 7), (81, 0, 180), ortho=10.5); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1; render(sys.argv[2], 1500, 800)
