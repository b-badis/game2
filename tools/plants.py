"""Path-traced plant cards with alpha. usage: plants.py <out dir> [names]"""
from blib import *
OUT = sys.argv[1]; R = random.Random(5)
def leafmesh(m, shape, bend=.15):
    """flat leaf along +Y from outline half-widths [(y,w)]"""
    v = []; f = []
    for y, w in shape: v += [(-w, y, -bend * y * y + w * .35), (0, y, -bend * y * y), (w, y, -bend * y * y + w * .35)]
    for i in range(len(shape) - 1): a = i * 3; f += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    o = obj('leaf', v, f, m, True); me = o.data; bpy.data.objects.remove(o); return me
LEAF = [(0, .01), (.2, .16), (.5, .24), (.8, .14), (1, .005)]
NEEDLE = [(0, .012), (.5, .016), (1, .004)]
def sprig(m, n=60):
    """conifer twig of needles joined in one mesh"""
    v, f = [], []
    for i in range(n):
        y = i / n; a = i * 2.4; L = .24 * (1.08 - y) ** .5; d = Vector((math.cos(a), .9, math.sin(a) * .55)).normalized() * L; p = Vector((0, y, 0)); s = d.cross(Vector((.2, .1, 1))).normalized() * .014; k = len(v)
        v += [tuple(p - s), tuple(p + s), tuple(p + d)]; f.append((k, k + 1, k + 2))
    k = len(v); v += [(-.014, 0, 0), (.014, 0, 0), (0, 1, 0)]; f.append((k, k + 1, k + 2))
    o = obj('s', v, f, m); me = o.data; bpy.data.objects.remove(o); return me
def bark(): return mat('bark', (.12, .09, .065), .9, tex='bark', scale=1.6, tint=(.62, .55, .5))
def conifer(seed, H=12, sparse=1.):
    r = random.Random(seed); g = mat('needle', (.050, .088, .034), .6, trans=.25, var=.38); sp = sprig(g); b = bark()
    tube([(r.uniform(-.06, .06), 0, z * H / 8) for z in range(9)], lambda t: .24 * (1 - t) + .015, b); z = 1.1
    while z < H - .2:
        t = z / H; L = 2.9 * (1 - t) ** .8 + .18; n = int(6 + 3 * (1 - t))
        for k in range(n):
            if r.random() > sparse: continue
            a = 2 * math.pi * k / n + r.uniform(-.4, .4); l = L * r.uniform(.6, 1.12); d = Vector((math.cos(a), math.sin(a), 0)); rise = .25 * t
            P = lambda u: Vector((0, 0, z)) + d * l * u + Vector((0, 0, l * (rise * u - .42 * u * u + .16 * u ** 3)))
            tube([P(u / 4) for u in range(5)], lambda u: .035 * (1 - u) + .006, b, 4); side = Vector((-d.y, d.x, 0)); q = int(5 + l * 9)
            for j in range(q):
                u = .12 + .88 * j / q; s = -1 if j % 2 else 1; dd = d * .9 + side * s * r.uniform(.5, 1.1) + Vector((0, 0, r.uniform(-.55, -.02)))
                inst(sp, orient(P(u), dd, r.uniform(0, 6), (.28 + .50 * (1 - u) * min(l, 1.6) / 1.6 + .08) * r.uniform(.8, 1.3)))
            inst(sp, orient(P(.93), d + Vector((0, 0, -.25)), 0, .42))
        z += (.20 + .34 * (1 - t)) * r.uniform(.8, 1.2)
    inst(sp, orient(Vector((0, 0, H - .35)), (0, 0, 1), 0, .6))
def branchy(seed, H, leaf, spread=.7, depth=5, lsize=.3, dens=12, trunk=.28, first=.32, up=.15, vines=0):
    r = random.Random(seed); b = bark()
    def grow(p, d, L, rad, k):
        pts = [p]; q = p
        for i in range(4):
            d = (d + Vector((r.gauss(0, .16), r.gauss(0, .16), r.gauss(0, .10) + up * .3))).normalized(); q = q + d * L / 4; pts.append(q)
        tube(pts, lambda t: rad * (1 - .4 * t), b, 8 if k > 2 else 5)
        if k <= 2:
            for i in range(dens):
                c = pts[r.randint(1, 4)] + Vector((r.gauss(0, .28), r.gauss(0, .28), r.gauss(0, .2))) * L * .55; dd = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(-.2, .6))); inst(leaf, orient(c, dd, r.uniform(-.8, .8), lsize * r.uniform(.6, 1.3)))
        if k == 0: return
        for i in range(3 if k > 1 else 2):
            a = r.uniform(0, 6.28); s = Vector((math.cos(a), math.sin(a), .1)) * spread; grow(pts[r.randint(2, 4) if k < depth else 4 - (i == 2)], (d + s).normalized(), L * r.uniform(.62, .84), rad * .58, k - 1)
    grow(Vector((0, 0, -.1)), Vector((0, 0, 1)), H * first, trunk, depth)
def broad(seed, H=9): branchy(seed, H, leafmesh(mat('l', (.085, .135, .032), .55, trans=.35, var=.42), LEAF), dens=62, lsize=.2, first=.25, spread=.85)
def jungle(seed, H=17): branchy(seed, H, leafmesh(mat('l', (.038, .085, .024), .4, trans=.3, var=.5), LEAF), spread=.95, dens=60, lsize=.34, trunk=.42, first=.46, up=.1)
def cypress(seed, H=12.4):
    """the slim dark cypress of the coast: close upright sprays round a solid heart, a ragged outline"""
    r = random.Random(seed); ms = [mat(f'c{i}', c, .62, trans=.22, var=.45) for i, c in enumerate(((.040, .072, .026), (.058, .092, .034), (.030, .056, .024)))]; sp = [sprig(m, 46) for m in ms]; W = lambda t: 1.18 * (min(1, t / .10) ** .6) * (1 - max(0, (t - .22) / .78) ** 1.55) + .05
    tube([(.02 * z, 0, z * .5) for z in range(5)], .15, bark()); core = mat('core', (.010, .016, .008), 1)
    lathe((0, 0, 0), [(max(.01, W(t) * .66), .55 + t * (H - 1.1)) for t in [i / 16 for i in range(17)]], core)
    lump = [(r.uniform(0, 6.28), r.uniform(.05, .95), r.uniform(.25, .6)) for _ in range(46)]
    for i in range(9000):
        t = r.random() ** .85; a = r.uniform(0, 6.283); q = W(t) * (.86 + .22 * max([0] + [1 - math.hypot(math.atan2(math.sin(a - b), math.cos(a - b)) * W(t), (t - c) * H) / w for b, c, w in lump if abs(t - c) * H < w])) * r.uniform(.74, 1.04)
        p = Vector((q * math.cos(a), q * math.sin(a), .55 + t * (H - .95))); inst(sp[r.choice((0, 0, 1, 1, 2))], orient(p, Vector((math.cos(a) * r.uniform(.15, .55), math.sin(a) * r.uniform(.15, .55), 1)), r.uniform(0, 6), r.uniform(.22, .48) * (1 - .35 * t)))
    for i in range(14): inst(sp[i % 3], orient(Vector((r.gauss(0, .05), r.gauss(0, .05), H - .75 + .03 * i)), (r.gauss(0, .12), 0, 1), i, .34))
def frond(p, a, L, droop, m, r, n=46, w=.5, rise=.9, width=.032):
    d = Vector((math.cos(a), math.sin(a), 0)); P = lambda u: p + d * L * (u - .16 * droop * u ** 3) + Vector((0, 0, L * (rise * u * .6 - droop * u * u * .85)))
    tube([P(u / 7) for u in range(8)], lambda u: .03 * L / 3 * (1 - u) + .004, m[1], 5); lf = m[0]; side = Vector((-d.y, d.x, 0))
    for j in range(n):
        u = .1 + .9 * j / n; t = (P(min(u + .02, 1)) - P(u - .02)).normalized(); l = L * w * math.sin(math.pi * (.12 + .83 * u)) ** .7
        for s in (-1, 1): inst(lf, orient(P(u), side * s + t * .75 + Vector((0, 0, -.28 + r.uniform(-.18, .12))), .3 * s, l * r.uniform(.85, 1.1)))
def palm(seed, H=10):
    r = random.Random(seed); g = mat('p', (.055, .105, .03), .38, trans=.25, var=.4); m = (leafmesh(g, [(0, .02), (.3, .045), (.7, .035), (1, .003)], .3), mat('st', (.16, .18, .06)))
    lean = r.uniform(-1, 1); P = [Vector((lean * (z / 8) ** 2, 0, H * z / 8)) for z in range(9)]; tube(P, lambda t: .2 - .07 * t, bark(), 9)
    for k in range(19): frond(P[-1], k * 2.4 + r.uniform(-.2, .2), r.uniform(3, 3.9), r.uniform(.45, 1.25), m, r, 40, .27, r.uniform(.5, 1.6))
def datepalm(seed, H=8.5):
    r = random.Random(seed); g = mat('p', (.105, .135, .055), .5, trans=.2, var=.35); dr = mat('dr', (.26, .17, .08), .8, var=.3); sh_ = [(0, .02), (.3, .035), (.7, .028), (1, .003)]; m = (leafmesh(g, sh_, .12), mat('st', (.20, .19, .08))); md = (leafmesh(dr, sh_, .3), dr)
    P = [Vector((.25 * math.sin(z / 5), 0, H * z / 10)) for z in range(11)]; tube(P, lambda t: .27 - .05 * t + .018 * math.sin(t * 150), mat('tk', (.16, .11, .07), .95, tex='bark', scale=.8, tint=(.75, .6, .45)), 11)
    for k in range(34): frond(P[-1], k * 2.4 + r.uniform(-.2, .2), r.uniform(2.5, 3.3), r.uniform(.3, 1.05), m, r, 46, .17, r.uniform(.5, 2.1))
    for k in range(9): frond(P[-1] - Vector((0, 0, .15)), k * 2.4, r.uniform(1.6, 2.2), 1.7, md, r, 24, .15, .2)
    da = mat('da', (.42, .17, .035), .4, var=.3); dm = lathe((0, 0, 0), [(.001, -.05), (.035, -.02), (.035, .03), (.001, .05)], da, 6); me = dm.data; bpy.data.objects.remove(dm)
    for k in range(6):
        a = k * 1.05 + .3
        for i in range(70): q = r.random(); inst(me, Matrix.Translation(P[-1] + Vector((math.cos(a) * (.55 + r.gauss(0, .1)), math.sin(a) * (.55 + r.gauss(0, .1)), -.25 - q * .75))) @ Matrix.Scale(1.4, 4))
def fern(seed, sc=1, n=15):
    r = random.Random(seed); g = mat('p', (.075, .155, .035), .5, trans=.35, var=.35); m = (leafmesh(g, [(0, .05), (.3, .10), (.7, .06), (1, .004)], .25), mat('st', (.12, .11, .04)))
    for k in range(n): frond(Vector((0, 0, 0)), k * 2.4 + r.uniform(-.3, .3), r.uniform(.9, 1.35), r.uniform(.5, 1.0), m, r, 30, .24, r.uniform(1.0, 2.2))
def grass(seed, col=(.13, .17, .045), n=420, h=.75, flowers=None, spread=.55):
    r = random.Random(seed); b = leafmesh(mat('g', col, .6, trans=.35, var=.45), [(0, .018), (.4, .02), (.75, .012), (1, .001)], .55); dry = leafmesh(mat('g2', (.30, .24, .10), .7, trans=.3, var=.3), [(0, .012), (.5, .012), (1, .001)], .5)
    for i in range(n): a = r.uniform(0, 6.28); q = abs(r.gauss(0, spread)); inst(dry if r.random() < .2 else b, orient(Vector((q * math.cos(a), q * math.sin(a) * .5, 0)), (math.cos(a) * .45 + r.gauss(0, .15), r.gauss(0, .2), 1), r.uniform(0, 6), h * r.uniform(.5, 1.15) * math.exp(-q * q * .5)))
    if flowers:
        fm = leafmesh(mat('fl', flowers, .6, trans=.3, var=.4), [(0, .1), (.5, .4), (1, .1)])
        for i in range(70):
            a = r.uniform(0, 6.28); q = abs(r.gauss(0, spread)); p = Vector((q * math.cos(a), q * math.sin(a) * .5, h * r.uniform(.45, .95)))
            for j in range(6): inst(fm, orient(p + Vector((r.gauss(0, .02), r.gauss(0, .02), j * .025)), (r.gauss(0, 1), r.gauss(0, 1), .6), 0, .045))
def bush(seed, col=(.065, .11, .028), flowers=None, W=1.1, H=1.05, n=6500, ls=.085):
    r = random.Random(seed); m = leafmesh(mat('b', col, .5, trans=.3, var=.5), LEAF); fm = leafmesh(mat('fl', flowers, .6, trans=.3, var=.45), LEAF) if flowers else None; core = mat('core', (.02, .028, .012), 1)
    lob = [(Vector((r.uniform(-W, W) * .62, r.uniform(-.4, .4), H * r.uniform(.3, .62))), r.uniform(.34, .55) * H) for _ in range(9)]
    for c, q in lob: o = lathe(c, [(q * .74 * math.sin(a * math.pi / 8), -q * .74 * math.cos(a * math.pi / 8)) for a in range(9)], core)
    for i in range(n):
        c, q = r.choice(lob); d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.15, 1))).normalized(); p = c + d * q * r.uniform(.72, 1.1)
        if p.z > 0: inst(fm if fm and r.random() < .55 * max(0, d.z + .5) else m, orient(p, d + Vector((r.gauss(0, .6), r.gauss(0, .6), r.gauss(0, .5))), r.uniform(-1, 1), ls * r.uniform(.6, 1.4)))
def vines(seed):
    r = random.Random(seed); m = leafmesh(mat('b', (.05, .10, .028), .45, trans=.3, var=.5), LEAF); st = mat('st', (.07, .05, .03))
    for k in range(15):
        x = r.uniform(-.9, .9); L = r.uniform(1.4, 3.9); pts = [Vector((x + .07 * math.sin(i * .9 + k), r.uniform(-.1, .1), 4 - L * i / 9)) for i in range(10)]; tube(pts, .012, st, 4)
        for i in range(int(L * 26)): inst(m, orient(pts[r.randint(0, 9)] + Vector((r.gauss(0, .06), r.gauss(0, .05), r.uniform(-.2, .2))), (r.gauss(0, 1), r.gauss(-.3, .5), -.8), 0, r.uniform(.08, .2)))
def cactus(seed):
    r = random.Random(seed); m = mat('ca', (.13, .20, .075), .6, var=.25); sp = mat('sp', (.60, .10, .05), .5); ye = mat('ye', (.75, .42, .06), .5)
    def pad(p, a, s, k, y):
        o = lathe(p, [(.5 * math.sin(math.pi * i / 10) ** .75, i / 10) for i in range(11)], m, 16); o.rotation_euler = (r.uniform(-.25, .25), a, r.uniform(-.8, .8)); o.scale = (s * .8, s * .2, s); bpy.context.view_layer.update(); M = o.matrix_world
        for j in range(r.randint(1, 3) if k < 2 else 0): b = (j - .8) * .8 + r.uniform(-.25, .25); pad(tuple(M @ Vector((.42 * math.sin(b), 0, .62 + .36 * math.cos(b)))), a + b * .8, s * r.uniform(.78, .95), k + 1, y)
        if k: 
            for j in range(5): b = -1.1 + j * .55; q = M @ Vector((.46 * math.sin(b), 0, .5 + .5 * math.cos(b))); f = lathe(tuple(q), [(.001, -.05), (.045, 0), (.04, .07), (.001, .09)], r.choice((sp, ye)), 8)
    for i in range(7): pad((r.uniform(-.95, .95), r.uniform(-.25, .25), -.05), r.uniform(-.45, .45), r.uniform(.42, .62), 0, 0)
# name: (builder, world width, world height, px w, px h)
J = dict(bougain=(lambda: bush(12, (.06, .12, .03), (.72, .03, .26), 1.15, 1.1, 7600, .085), 2.6, 1.3, 512, 256), cactus=(lambda: cactus(3), 2.6, 1.3, 512, 256), datepalm=(lambda: datepalm(4), 8, 12, 512, 768), conifer1=(lambda: conifer(1), 6.6, 13.2, 512, 1024), cypress=(lambda: cypress(4), 3, 12.8, 256, 1024), conifer2=(lambda: conifer(4, 12.4, .72), 6.6, 13.2, 512, 1024), broad1=(lambda: broad(3), 11, 11, 768, 768), broad2=(lambda: broad(11), 11, 11, 768, 768),
  jungle1=(lambda: jungle(2), 20, 20, 768, 768), jungle2=(lambda: jungle(8), 20, 20, 768, 768), palm1=(lambda: palm(1), 8.6, 12.9, 512, 768), palm2=(lambda: palm(6, 8.6), 8.6, 12.9, 512, 768), fern=(lambda: fern(2), 2.6, 1.3, 512, 256),
  grass1=(lambda: grass(1), 2.2, 1.1, 512, 256), heather=(lambda: grass(2, (.10, .12, .045), 380, .7, (.36, .13, .30)), 2.2, 1.1, 512, 256), bush1=(lambda: bush(1), 2.6, 1.3, 512, 256), bush2=(lambda: bush(4, (.10, .11, .03), (.42, .17, .10)), 2.6, 1.3, 512, 256),
  flowers=(lambda: bush(6, (.05, .11, .025), (.62, .05, .10), 1.15, .9, 6000, .075), 2.6, 1.3, 512, 256), vines=(lambda: vines(3), 2, 4, 256, 512), bigleaf=(lambda: bush(9, (.03, .085, .022), None, 1.2, 1.1, 520, .5), 3, 1.5, 512, 256))
for k in (sys.argv[2:] or J):
    f, w, h, pw, ph = J[k]; s = reset(40, (.82, .9, 1.0), 1.15, 1.9, (38, 8, 20)); f(); bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in s.collection.objects if o.type == 'MESH' for c in o.bound_box]
    x0, x1, z1 = min(p.x for p in P), max(p.x for p in P), max(p.z for p in P); z0 = min(p.z for p in P) if k == 'vines' else 0; w, h = x1 - x0, z1 - z0; px = max(pw, ph) / max(w, h)
    cam(((x0 + x1) / 2, -60, (z0 + z1) / 2), (90, 0, 0), max(w, h)); render(f'{OUT}/{k}.png', max(8, round(w * px)), max(8, round(h * px))); print(k, round(w, 2), round(h, 2), round((x0 + x1) / 2, 2), flush=True)
