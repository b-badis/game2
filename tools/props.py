"""Hero and prop meshes with baked ambient occlusion, packed to props.bin. usage: props.py <out.bin> [preview.png]
Modelled z-up, facing +y; exported y-up, facing -z. Vertex: float32 pos, int8 normal, uint8 rgb + gloss."""
from blib import *
import numpy as np, json
from mathutils.bvhtree import BVHTree
OUT = sys.argv[1]; P = {}; R = random.Random(2)
def arrays(o):
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh(); me.transform(o.matrix_world); me.calc_loop_triangles(); return ev, me
def take(name, objs, colf=None, ao=True, dist=.5, pivot=(0, 0, 0), smooth=None):
    """merge objects → one part; material base colour → vertex colour, roughness → gloss"""
    bpy.context.view_layer.update(); V, N, C, I = [], [], [], []; 
    for o in objs:
        ev, me = arrays(o); mt = [s.material for s in o.material_slots]; base = len(V); key = {}
        for t in me.loop_triangles:
            m = mt[t.material_index] if mt else None; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED') if m else None; c = tuple(b.inputs['Base Color'].default_value)[:3] if b else (.5, .5, .5); gl = 1 - b.inputs['Roughness'].default_value if b else .2
            if b and b.inputs['Emission Strength'].default_value > 0: gl = 1.0; c = tuple(b.inputs['Emission Color'].default_value)[:3]
            for li, vi in zip(t.loops, t.vertices):
                n = me.corner_normals[li].vector; k = (o.name, vi, round(n.x, 2), round(n.y, 2), round(n.z, 2), t.material_index)
                if k not in key:
                    key[k] = len(V); co = me.vertices[vi].co.copy(); V.append(co); N.append(n.copy()); C.append((colf(co, n, c) if colf else c) + (gl,))
                I.append(key[k])
        ev.to_mesh_clear()
    P[name] = [V, N, C, I, Vector(pivot), dist if ao else 0]
def bake(groups):
    dirs = []
    for i in range(40): z = 1 - 2 * (i + .5) / 40; a = i * 2.39996; q = math.sqrt(1 - z * z); dirs.append(Vector((q * math.cos(a), q * math.sin(a), z)))
    for g in groups:
        V, I = [], []
        for k in g: b = len(V); V += P[k][0]; I += [i + b for i in P[k][3]]
        t = BVHTree.FromPolygons(V, [tuple(I[i:i + 3]) for i in range(0, len(I), 3)])
        for k in g:
            v, n, c, i, pv, d = P[k]
            if not d: continue
            for j in range(len(v)):
                hit = tot = 0
                for q in dirs:
                    w = q.dot(n[j])
                    if w <= .05: continue
                    w *= .6 + .4 * max(q.z, -.3); tot += w; h = t.ray_cast(v[j] + n[j] * .006, q, d)[3]
                    if h is not None: hit += w * (1 - h / d) ** .5
                if c[j][3] < 1: a = 1 - .85 * hit / max(tot, 1e-3); c[j] = tuple(x * (.16 + .84 * a) for x in c[j][:3]) + (c[j][3],)
def blob(name, prims, vox=.02, smooth=8, ratio=1, pivot=(0, 0, 0), sharp=40, mix=.03, gloss=.15, tweak=None):
    """union of ellipsoids [(centre, radii, euler, colour)] → voxel remesh → smooth"""
    bm = bmesh.new(); inv = []
    for c, r_, e, col in prims:
        M = Matrix.Translation(c) @ Euler(e).to_matrix().to_4x4() @ Matrix.Diagonal((*r_, 1)); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1, matrix=M); inv.append((M.inverted(), min(r_), col))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = vox; a.use_smooth_shade = True; b = o.modifiers.new('s', 'SMOOTH'); b.factor = .5; b.iterations = smooth
    if ratio < 1: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio
    def col(p, n, _):
        w = []
        for M, r_, c in inv: w.append(((M @ p).length - 1) * r_)
        m = min(w); k = [math.exp(-(x - m) / (mix * .35)) for x in w]; t = sum(k); c = tuple(sum(q * i[2][j] for q, i in zip(k, inv)) / t for j in range(3)); f = 1 + .30 * noise.noise(Vector((p.x * 46, p.y * 46, p.z * 17))) + .12 * noise.noise(p * 9); c = tuple(x * f for x in c); return tweak(p, n, c) if tweak else c
    me.materials.append(mat('m' + name, rough=1 - gloss)); take(name, [o], col, pivot=pivot, dist=.35); return o
reset(8)
# ------------------------------------------------------------------ hero
OR, WH, BK, GR, GD, LE, SH = (.50, .125, .018), (.62, .53, .42), (.022, .014, .011), (.035, .125, .065), (.022, .08, .045), (.26, .115, .045), (.10, .12, .17)
blob('torso', [((0, 0, .56), (.165, .13, .20), (0, 0, 0), GR), ((0, .0, .44), (.16, .135, .10), (0, 0, 0), GD), ((0, 0, .70), (.135, .11, .09), (0, 0, 0), GR), ((0, -.10, .735), (.12, .075, .055), (.3, 0, 0), GD)], .014, 6, .6, (0, 0, .42), gloss=.08)
def face(p, n, c):
    d = (p - Vector((0, 0, 1.02)))
    if c[0] > .2 and c[0] > c[2] * 4 and n.y > .1 and d.y > .05 and (d.z < .0 or abs(d.x) > .1 and d.z < .06): t = min(1, (d.y - .05) / .05); return tuple(a + (b - a) * t for a, b in zip(c, WH))
    return c
ear = [x for s in (-1, 1) for x in [((s * .155, -.01, 1.25), (.078, .04, .13), (0, s * .32, 0), OR), ((s * .188, -.012, 1.345), (.040, .030, .075), (0, s * .32, 0), BK), ((s * .15, .022, 1.24), (.045, .022, .085), (0, s * .32, 0), WH)]]
cheek = [x for s in (-1, 1) for x in [((s * .17, .03, .955), (.10, .10, .085), (0, s * -.5, 0), OR), ((s * .245, .0, .945), (.06, .05, .04), (0, s * .5, 0), WH)]]
blob('head', [((0, 0, 1.03), (.235, .215, .205), (0, 0, 0), OR), ((0, .19, .965), (.085, .14, .07), (-.15, 0, 0), WH), ((0, .325, .985), (.032, .028, .026), (0, 0, 0), BK), ((0, -.05, 1.21), (.07, .09, .06), (.5, 0, 0), OR)] + cheek + ear, .0145, 4, .55, (0, 0, .82), gloss=.12, tweak=face)
k = mat('strap', (.13, .06, .03), .6); br = mat('brass', (.62, .38, .12), .25); ln = mat('lens', (.05, .30, .34), .05); eye = mat('eye', (.015, .012, .01), .05)
g = lathe((0, 0, 1.115), [(.232, -.028), (.246, -.022), (.246, .022), (.232, .028)], k, 36); g.scale = (1, .94, 1); g.rotation_euler = (-.22, 0, 0); gs = [g]
for s in (-1, 1):
    for m, pr in ((br, [(.075, 0), (.08, .03), (.066, .05), (.062, .035)]), (ln, [(.066, .034), (.045, .045), (.005, .05)])): o = lathe((s * .085, .185, 1.165), pr, m, 20); o.rotation_euler = (-1.25, 0, 0); gs.append(o)
    o = lathe((s * .092, .192, 1.035), [(.001, -.03), (.022, -.018), (.03, 0), (.022, .018), (.001, .03)], eye, 14); gs.append(o)
take('goggles', gs, pivot=(0, 0, .82))
for s, n in ((-1, 'L'), (1, 'R')):
    blob('arm' + n, [((s * (.15 + .055 * i), 0, .70 - .008 * i), (.05 - .003 * i, .05 - .003 * i, .05 - .003 * i), (0, 0, 0), GR) for i in range(4)] + [((s * .335, 0, .675), (.05, .046, .046), (0, 0, 0), GD), ((s * .40, .0, .67), (.055, .046, .038), (0, 0, 0), OR), ((s * .385, .045, .675), (.022, .032, .02), (0, 0, 0), OR)], .0125, 5, .55, (s * .13, 0, .70), gloss=.1)
    blob('leg' + n, [((s * .085, 0, .40 - .05 * i), (.082 - .004 * i, .085 - .004 * i, .06), (0, 0, 0), SH) for i in range(4)] + [((s * .085, 0, .19), (.046, .046, .07), (0, 0, 0), OR), ((s * .085, 0, .11), (.058, .06, .05), (0, 0, 0), LE), ((s * .085, .03, .04), (.066, .115, .045), (0, 0, 0), LE), ((s * .085, .03, .012), (.072, .122, .018), (0, 0, 0), (.03, .02, .015))], .0125, 4, .5, (s * .085, 0, .42), gloss=.2)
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
v.append((0, -.86, 0)); f += [(ns * nr + j, ns * nr + (j + 1) % nr, len(v) - 1) for j in range(nr)]; take('tail', [obj('tail', v, f, mat('tl', rough=.9), True)], tailc, ao=False)
# backpack + bedroll + scarf ring
le, ld, cv, rd = mat('le', LE, .55), mat('ld', (.15, .065, .028), .55), mat('cv', (.52, .42, .26), .9), mat('rd', (.36, .025, .018), .95)
b = [box((0, -.185, .58), (.235, .12, .26), le, .035), box((0, -.20, .675), (.245, .145, .09), ld, .03), box((0, -.255, .52), (.15, .05, .11), ld, .02)]
for s in (-1, 1): b += [box((s * .06, -.277, .645), (.022, .012, .10), cv, .004), box((s * .06, -.285, .61), (.032, .012, .03), br, .004), tube([(s * .09, -.14, .70), (s * .10, -.03, .775), (s * .11, .09, .72), (s * .12, .125, .58), (s * .12, .05, .47), (s * .10, -.12, .46)], .016, ld, 6)]
o = lathe((-.16, -.19, .765), [(.001, 0), (.05, 0), (.052, .02), (.052, .30), (.05, .32), (.001, .32)], cv, 14); o.rotation_euler = (0, math.pi / 2, 0); b.append(o)
for x in (-.08, .08): o = lathe((x, -.19, .765), [(.055, -.012), (.057, 0), (.055, .012)], ld, 14); o.rotation_euler = (0, math.pi / 2, 0); b.append(o)
b += [tube([(.13 * math.cos(a), .115 * math.sin(a), .80 + .012 * math.sin(a * 3)) for a in [i * 2 * math.pi / 18 for i in range(20)]], lambda t: .042 + .006 * math.sin(t * 40), rd, 9)]; take('pack', b, pivot=(0, 0, .42))
# chechia: red felt cap with its dark blue tassel
fe, ta = mat('fe', (.42, .018, .022), .95), mat('ta', (.012, .02, .07), .8); ch = [lathe((0, 0, 1.19), [(.168, -.02), (.172, 0), (.166, .05), (.155, .125), (.140, .150), (.10, .160), (.001, .162)], fe, 32), lathe((0, 0, 1.352), [(.012, -.004), (.012, .02), (.001, .022)], ta, 8)]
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
def rock(name, seed, sc):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for q in bm.verts:
        p = q.co.copy(); d = 1 + .34 * noise.noise(p * 1.2 + Vector((seed, 0, 0))) + .13 * noise.noise(p * 3.1 + Vector((0, seed, 0))); c = noise.voronoi(p * 1.5 + Vector((seed, 3, 0)))[0]; d += .24 * (c[1] - c[0]); q.co = Vector((p.x * sc[0], p.y * sc[1], p.z * sc[2])) * d
    me = bpy.data.meshes.new('r'); bm.to_mesh(me); me.materials.append(mat('rk', (1, 1, 1), .75)); me.shade_smooth(); o = bpy.data.objects.new('r', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = .42
    take(name, [o], lambda p, n, c: tuple((.55 + .45 * max(0, n.z)) * (.45 + .55 * min(1, max(0, (p.z + .1) / .5))) for _ in c), dist=1)
rock('rock1', 1.7, (1.15, 1, 1.0)); rock('rock2', 5.2, (1.5, 1.2, .75)); rock('rock3', 9.4, (.8, .8, 1.6))
def hull(L, W_, H_, rise, m, n=28, pw=.55):
    v, f = [], []; k = 11
    for i in range(n + 1):
        e = 2 * i / n - 1; w = W_ / 2 * max(.02, (1 - abs(e) ** 2.3)) ** pw; z = rise * abs(e) ** 3
        for j in range(k): a = math.pi * j / (k - 1); v.append((-w * math.cos(a), L * e / 2, z + H_ - H_ * math.sin(a) ** .7))
    for i in range(n): f += [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for j in range(k - 1)]
    o = obj('h', v, f, m, True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .05; s.offset = 1; return o, [(v[i * k], v[i * k + k - 1]) for i in range(n + 1)]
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
    o = lathe((x, y, 0), [(a * s, b * s) for a, b in pr], m, 22); r_ = [o]
    if k == 0: r_ += [tube([(x + e * .13 * s, y, .96 * s), (x + e * .30 * s, y, .98 * s), (x + e * .36 * s, y, .82 * s), (x + e * .29 * s, y, .68 * s)], .03 * s, m, 6) for e in (-1, 1)]
    return r_
def jc(p, n, c): z = p.z; b = math.sin(math.atan2(p.y, p.x) * 9 + z * 20); k = 1 + .15 * noise.noise(p * 12); return tuple(q * k for q in ((.05, .12, .34) if c[0] > .55 and (.40 < z < .52 and b > -.2 or abs(z - .60) < .02 or abs(z - .34) < .02) else c))
take('jars', jar(-.32, 0, .85, po) + jar(.36, .1, .95, pg, 1) + jar(.05, -.42, .78, pw) + jar(.05, .42, .62, po, 1), jc); take('jarbig', jar(0, 0, 1.75, po) + jar(-.75, .12, 1.0, pw) + jar(.72, -.1, 1.05, pg, 1), jc)
CA, CD = (.44, .27, .125), (.30, .17, .075); cp = [((0, -.1, 1.55), (.36, .78, .38), (0, 0, 0), CA), ((0, -.12, 1.98), (.24, .34, .32), (0, 0, 0), CD), ((0, .62, 1.5), (.28, .34, .34), (0, 0, 0), CA)] + [((0, .86 + .10 * i + .012 * i * i, 1.36 + .025 * i * i), (.15 - .006 * i, .16, .17), (.3, 0, 0), CA) for i in range(7)] + [((0, 1.98, 2.42), (.13, .22, .14), (-.15, 0, 0), CA), ((0, 2.20, 2.36), (.095, .15, .095), (-.2, 0, 0), CD), ((0, -.92, 1.35), (.05, .05, .34), (.2, 0, 0), CD)]
for s in (-1, 1): cp += [((s * .09, 1.86, 2.56), (.03, .035, .07), (0, s * .5, 0), CD)] + [((s * .19, y, 1.18 - .19 * i), (.115 - .012 * i, .12 - .013 * i, .14), (0, 0, 0), CA if i < 4 else CD) for y in (-.62, .60) for i in range(6)] + [((s * .19, y + .03, .06), (.10, .13, .06), (0, 0, 0), CD) for y in (-.62, .60)]
blob('camel', cp, .035, 4, .2, mix=.06); sa = [lathe((0, -.1, 0), [(.40, 1.52), (.43, 1.62), (.37, 1.86), (.26, 2.10), (.14, 2.27)], rv, 20)]; sa[0].scale = (1, 1.35, 1); sa += [lathe((s * .44, -.1, 1.32), [(.001, -.26), (.17, -.22), (.2, 0), (.15, .2), (.001, .24)], mat('bag', (.10, .16, .36), .9), 10) for s in (-1, 1)] + [box((s * .26, -.1, 1.92), (.02, .8, .06), gd) for s in (-1, 1)]
pk, pd, bk = mat('fp', (.80, .30, .30), .7), mat('fd', (.62, .07, .10), .7), mat('fb', (.03, .03, .03), .5); b_ = lathe((0, 0, 0), [(.001, -.42), (.09, -.34), (.17, -.12), (.17, .08), (.10, .26), (.001, .36)], pk, 14); b_.rotation_euler = (-1.35, 0, 0); b_.location = (0, 0, 1.0)
nk = [(0, .28, 1.08), (0, .46, 1.10), (0, .58, 1.26), (0, .52, 1.46), (0, .42, 1.62), (0, .46, 1.80), (0, .58, 1.84)]
take('flamingo', [b_, tube(nk, .038, pk, 8), lathe((0, .60, 1.79), [(.001, -.05), (.05, -.02), (.05, .03), (.001, .07)], pk, 10), tube([(0, .64, 1.82), (0, .74, 1.78), (0, .77, 1.70)], .022, bk, 6), tube([(.06, 0, .9), (.06, .03, .5), (.06, -.02, -.1)], .014, pd, 5), tube([(-.06, 0, .9), (-.06, -.05, .5), (-.06, .02, -.1)], .014, pd, 5)] + [lathe((s_ * .13, -.10, 1.02), [(.001, -.02), (.11, 0), (.001, .02)], pd, 10) for s_ in (-1, 1)], dist=.5)
def sadc(p, n, c): w = math.sin(p.z * 46); return c if c[0] < .2 or c[1] > .2 else ((.62, .40, .10) if w > .72 else (.06, .09, .24) if w < -.72 else c)
take('saddle', sa, sadc)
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
fx = ['torso', 'head', 'goggles', 'armL', 'armR', 'legL', 'legR', 'pack']; bake([fx] + [[k] for k in P if k not in fx])
# ------------------------------------------------------------------ pack
hd, blobs, off = {}, [], 0; P = {k: v for k, v in P.items() if k not in ('goggles', 'gondola', 'boat', 'croc', 'crocx', 'lily', 'lotus')}  # older models, not used in the game
for k, (V, N, C, I, pv, _) in P.items():
    V = np.array([v - pv for v in V], np.float32)[:, [0, 2, 1]] * [1, 1, -1]; N = np.array(N, np.float32)[:, [0, 2, 1]] * [1, 1, -1]; C = np.array(C, np.float32); C[:, :3] = np.clip(C[:, :3], 0, 1) ** (1 / 2.2)
    a = V.astype('<f4').tobytes() + np.hstack([np.clip(N * 127, -127, 127), np.zeros((len(N), 1))]).astype('i1').tobytes() + (np.clip(C, 0, 1) * 255).round().astype('u1').tobytes() + np.array(I, '<u4').tobytes()
    hd[k] = dict(o=off, v=len(V), i=len(I), p=[round(pv.x, 4), round(pv.z, 4), round(-pv.y, 4)]); off += len(a); blobs.append(a)
js = json.dumps(hd, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(OUT, 'wb').write(len(js).to_bytes(4, 'little') + js + b''.join(blobs)); print({k: h['i'] // 3 for k, h in hd.items()}, off)
