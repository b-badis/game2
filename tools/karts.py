"""Grand Prix models: vehicles, rival drivers and attack items. usage: bl/bin/python karts.py <out.bin> [preview.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
reset(8); _c = {}
def M_(c, r=.85): return _c.setdefault((c, r), mat('m%d' % len(_c), c, rough=r))
W, K, CH, GL = (.78, .74, .66), (.02, .02, .022), (.55, .55, .55), (.02, .045, .06); YE, RD, BL, GO, GN, BR, CR = (.85, .50, .02), (.55, .03, .025), (.03, .14, .50), (.72, .46, .10), (.05, .28, .09), (.16, .075, .035), (.70, .60, .42)
def ell(c, r, col, ro=.8, n=14, e=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(6, n * 2 // 3), radius=1); bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Euler(e).to_matrix().to_4x4() @ Matrix.Diagonal((*r, 1)), verts=bm.verts); me = bpy.data.meshes.new('e'); bm.to_mesh(me); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('e', me); bpy.context.scene.collection.objects.link(o); me.materials.append(M_(col, ro)); return o
def shell(secs, m, bev=.06, n=3):
    """car body from cross-sections (y, half width low, half width high, z low, z high)"""
    v, f = [], []
    for y, a, b, z0, z1 in secs: zm = z0 + (z1 - z0) * .55; v += [(-a * .94, y, z0), (-a, y, zm), (-b, y, z1), (b, y, z1), (a, y, zm), (a * .94, y, z0)]
    k = len(secs)
    for i in range(k - 1):
        for j in range(6): q = (j + 1) % 6; f.append((i * 6 + j, i * 6 + q, i * 6 + 6 + q, i * 6 + 6 + j))
    f += [tuple(range(5, -1, -1)), tuple((k - 1) * 6 + j for j in range(6))]; o = obj('sh', v, f, m, True); q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = n; q.limit_method = 'ANGLE'; q.angle_limit = .35; return o
def arches(r, xs, ys, z): return [lathe_x((x, y, z), r, .10) for x in xs for y in ys]
def lathe_x(c, r, w, m=None, prof=None):
    o = lathe((0, 0, 0), prof or [(.001, -w), (r, -w), (r, w), (.001, w)], m or M_(K, .9), 20); o.rotation_euler = (0, 1.5708, 0); o.location = c; return o
# ---- wheels, centred on their axle
# ---- bodies lofted from side and top profiles, with cut wheel arches and an open cockpit
import bisect
def prof(t): return lambda y: (lambda i: t[i][1] + (t[i + 1][1] - t[i][1]) * (lambda u: u * u * (3 - 2 * u))((y - t[i][0]) / (t[i + 1][0] - t[i][0])))(min(len(t) - 2, max(0, bisect.bisect_right([a[0] for a in t], y) - 1)))
DK, RUB, STEEL = (.012, .012, .014), (.022, .022, .024), (.50, .51, .53)
def body(y0, y1, w, zb, zt, m, n=46, k=28, p=.36, waist=.035):
    v, f = [], []; sg = lambda a, q: math.copysign(abs(a) ** q, a)
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n; W_, b, t = w(y), zb(y), zt(y)
        for j in range(k):
            a = 2 * math.pi * (j + .5) / k; x, z = sg(math.cos(a), p), sg(math.sin(a), p); h = .5 + z * .5; v.append((W_ * x * (1 - .10 * max(0, h - .55) ** 1.2 * 2.0 - .08 * max(0, .3 - h) + waist * math.exp(-((h - .62) / .09) ** 2)), y, b + (t - b) * h + (.025 * (1 - x * x) if z > 0 else 0)))
    for i in range(n): f += [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for j in range(k)]
    f += [tuple(range(k)), tuple(n * k + j for j in range(k - 1, -1, -1))]; o = obj('body', v, f, m, True); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); return o
def cut(o, tools):
    for t in tools: q = o.modifiers.new('c', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.solver = 'EXACT'; q.object = t; q.material_mode = 'TRANSFER' if hasattr(q, 'material_mode') else None
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    for t in tools: bpy.data.objects.remove(t)
    return o
def arc(x, y, z, r, a0, a1, rad, m, n=14): return tube([(x, y + r * math.cos(a0 + (a1 - a0) * i / n), z + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)], rad, m, 7)
def word(s, size, m, loc, rot, font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', d=.006):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = d; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2
    try: c.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new('tx', me); bpy.data.objects.remove(o); bpy.context.scene.collection.objects.link(q); me.materials.clear(); me.materials.append(m); q.location = loc; q.rotation_euler = rot; return q
BACK, FRONT, LEFT, RIGHT = (1.5708, 0, 0), (1.5708, 0, 3.1416), (1.5708, 0, -1.5708), (1.5708, 0, 1.5708)
def plate(y, z, rot): return [box((0, y, z), (.50, .016, .115), M_((.012, .012, .014), .35), .008), word('123 TU 4567', .072, M_((.85, .85, .82), .4), (0, y + (-.010 if rot is BACK else .010), z), rot)]
def lamp(x, y, z, r, s, c, ring=STEEL):  # s = 1 front, -1 back
    return [lathe_y((x, y, z), [(.001, .030), (r * .8, .024), (r, .0), (r, -.05)], M_(c, .06), s), lathe_y((x, y, z), [(r * .98, .012), (r * 1.14, .02), (r * 1.20, -.01), (r * 1.20, -.06)], M_(ring, .12), s)]
def lathe_y(c, pr, m, s=1): o = lathe((0, 0, 0), pr, m, s if s > 9 else 22); s = 1 if s > 9 else s; o.rotation_euler = (-1.5708 * s, 0, 0); o.location = c; return o
def seat(x, y, z, m, w=.42): return [box((x, y + .10, z), (w, .44, .13), m, .05), box((x, y - .17, z + .24), (w, .13, .50), m, .055, (.16, 0, 0))]
def cabin(x, y, z): return [tube([(x + .145 * math.cos(a), y + .145 * math.sin(a) * .35, z + .145 * math.sin(a) * .94) for a in [i * .3142 for i in range(21)]], .016, M_(DK, .5), 7), tube([(x, y, z), (x, y + .28, z - .10)], .022, M_(DK, .5), 7), box((x, y, z), (.26, .02, .03), M_(DK, .5), .008)]
def rub(x, y0, y1, z, h=.035): return box((x, (y0 + y1) / 2, z), (.022, y1 - y0, h), M_(DK, .45), .006)
# wheels: tread, sidewall, alloy rim, brake disc
take('tyre', [lathe_x((0, 0, 0), .3, .1, M_(RUB, .80), [(.185, -.105), (.235, -.125), (.285, -.112), (.302, -.085), (.305, -.04), (.298, -.036), (.298, -.030), (.305, -.026), (.305, .026), (.298, .030), (.298, .036), (.305, .04), (.302, .085), (.285, .112), (.235, .125), (.185, .105)]), lathe_x((0, 0, 0), .2, .1, M_(STEEL, .16), [(.150, -.085), (.178, -.105), (.196, -.118), (.200, -.108), (.200, .108), (.196, .118), (.178, .105), (.150, .085)]), lathe_x((0, 0, 0), .15, .1, M_((.12, .12, .13), .35), [(.001, -.03), (.150, -.035), (.150, .035), (.001, .03)]), lathe_x((0, 0, 0), .05, .1, M_(STEEL, .14), [(.001, -.112), (.030, -.110), (.046, -.095), (.046, .095), (.030, .110), (.001, .112)])] + [box((0, .105 * math.cos(a + d), .105 * math.sin(a + d)), (.196, .022, .17), M_(STEEL, .16), .008, (a + d - 1.5708, 0, 0)) for a in [i * 1.2566 for i in range(5)] for d in (-.13, .13)] + [box((0, .298 * math.cos(a), .298 * math.sin(a)), (.226, .010, .020), M_(DK, .9), 0, (a, 0, 0)) for a in [i * .2618 for i in range(24)]], ao=False)
def car(name, c):
    p = M_(c, .12); dk = M_(DK, .8); A = (-.84, .82); w = prof([(-1.50, .50), (-1.44, .60), (-1.15, .665), (-.5, .70), (.5, .70), (1.05, .665), (1.36, .60), (1.50, .47)]); zb = prof([(-1.5, .34), (-1.25, .24), (-.9, .20), (.9, .19), (1.25, .22), (1.5, .32)]); zt = prof([(-1.5, .60), (-1.42, .78), (-1.1, .83), (-.6, .85), (.42, .86), (.95, .77), (1.3, .66), (1.45, .56), (1.5, .48)])
    o = body(-1.5, 1.5, w, zb, zt, p); tl = [lathe_x((e * .64, y, .30), .36, .2, dk, [(.001, -.17), (.365, -.17), (.365, .17), (.001, .17)]) for e in (-1, 1) for y in A] + [box((0, -.20, .78), (1.12, 1.06, .96), dk, .10)]; o = [cut(o, tl)]
    for e in (-1, 1):
        o += [arc(e * .675, y, .30, .372, .10, 3.04, .030, p) for y in A] + [box((e * .69, 0, .215), (.05, 1.0, .09), dk, .02), rub(e * .712, -.40, .42, .47)] + [box((e * .712, y, .62), (.006, .012, .40), dk) for y in (-.47, .36)] + [box((e * .712, -.05, .415), (.006, .84, .010), dk), box((e * .715, -.33, .70), (.022, .13, .028), M_(STEEL, .15), .008)]
        o += [tube([(e * .60, .30, .86), (e * .72, .34, .93)], .016, dk, 6), ell((e * .78, .35, .955), (.085, .055, .062), c, .14, 14), box((e * .78, .296, .955), (.125, .006, .085), M_((.30, .36, .42), .04), .004)]
        o += lamp(e * .385, 1.475, .530, .092, 1, (1, .95, .82)) + lamp(e * .235, 1.515, .505, .050, 1, (1, .95, .82)) + [box((e * .535, 1.405, .53), (.10, .07, .09), M_((.95, .35, .03), .1), .02)] + [box((e * .44, -1.475, .64), (.24, .05, .125), M_((.55, .008, .006), .08), .025), box((e * .44, -1.50, .605), (.13, .012, .035), M_((.9, .9, .85), .1), .006), box((e * .44, -1.50, .672), (.13, .012, .028), M_((.95, .38, .03), .1), .006)]
        o += [tube([(e * .25, -1.44, .245), (e * .25, -1.58, .245)], .035, M_(STEEL, .12), 10)] if e > 0 else []
    o += [tube([(-.58, .33, .85), (-.52, .16, 1.17), (.52, .16, 1.17), (.58, .33, .85)], .022, dk, 9), box((0, .36, .865), (1.12, .05, .03), dk, .01), box((0, 1.49, .30), (1.12, .10, .13), M_(DK, .45), .045), box((0, 1.515, .47), (.62, .03, .095), dk, .02)] + [box((0, 1.530, .44 + .03 * i), (.58, .012, .009), M_(STEEL, .12)) for i in range(3)] + [box((0, -1.51, .36), (1.16, .11, .15), M_(DK, .45), .05)] + plate(-1.572, .375, BACK) + plate(1.545, .315, FRONT)
    o += [box((0, -1.30, .815), (.94, .012, .012), dk), box((0, .62, .842), (.96, .012, .012), dk)] + seat(.27, -.38, .42, M_((.11, .035, .02), .5)) + seat(-.27, -.38, .42, M_((.11, .035, .02), .5)) + [box((0, .27, .72), (1.08, .16, .17), dk, .05)] + cabin(0, .13, .80)
    o += [tube([(-.46, -.72, .83), (-.43, -.75, 1.00), (.43, -.75, 1.00), (.46, -.72, .83)], .030, M_(STEEL, .12), 10), box((0, .17, 1.255), (.46, .13, .13), M_((.95, .93, .86), .2), .035), word('TAXI', .15, M_(DK, .4), (0, -1.507, .655), BACK, d=.006)] + [word('TAXI', .11, M_(DK, .5), (0, .17 + e * .067, 1.255), FRONT if e > 0 else BACK) for e in (-1, 1)] + [word('TAXI', .15, M_(DK, .4), (e * .716, -.05, .575), RIGHT if e > 0 else LEFT, d=.004) for e in (-1, 1)]
    take(name, o, dist=.5)
car('taxi', (.88, .50, .012))
# ---- louage: open-topped white minibus with a red band, luggage on the rear roof
p, dk = M_((.80, .79, .75), .14), M_(DK, .8); A = (-.96, .92); w = prof([(-1.72, .62), (-1.64, .72), (-1.3, .76), (1.0, .76), (1.45, .70), (1.66, .60)]); zb = prof([(-1.72, .32), (-1.4, .24), (1.2, .23), (1.66, .33)]); zt = prof([(-1.72, 1.40), (-1.6, 1.53), (-1.3, 1.57), (.30, 1.57), (.42, 1.54), (.92, 1.02), (1.30, .92), (1.56, .78), (1.66, .62)])
b = body(-1.72, 1.66, w, zb, zt, p, 52, 28, .30, .02); b = cut(b, [lathe_x((e * .70, y, .32), .38, .2, dk, [(.001, -.18), (.385, -.18), (.385, .18), (.001, .18)]) for e in (-1, 1) for y in A] + [box((0, .08, 1.32), (1.20, 1.10, 1.15), dk, .10), box((0, -.02, 1.27), (2, .74, .40), dk, .06)]); o = [b]
for e in (-1, 1):
    o += [arc(e * .735, y, .32, .392, .10, 3.04, .030, p) for y in A] + [box((e * .775, -.30, .80), (.008, 2.5, .15), M_(RD, .2), .002), box((e * .775, -.30, .70), (.008, 2.5, .025), M_(RD, .2), .002), rub(e * .775, -.5, .45, .52), word('LOUAGE', .125, M_((.9, .88, .82), .4), (e * .782, .02, .80), RIGHT if e > 0 else LEFT, d=.003)] + [box((e * .735, y, 1.25), (.05, ww, .34), M_(GL, .04), .02, (0, e * -.13, 0)) for y, ww in ((-1.36, .36), (-.88, .50))] + [box((e * .772, y, .72), (.006, .012, .56), dk) for y in (-.56, .50)] + [box((e * .776, -.44, .92), (.022, .14, .03), M_(STEEL, .15), .008)]
    o += [tube([(e * .66, .62, 1.05), (e * .84, .66, 1.16)], .018, dk, 6), box((e * .88, .66, 1.20), (.12, .07, .22), dk, .03), box((e * .88, .622, 1.20), (.10, .006, .18), M_((.30, .36, .42), .04), .01)] + [box((e * .42, 1.655, .66), (.26, .10, .15), M_((1, .95, .82), .05), .035), box((e * .585, 1.60, .66), (.07, .08, .13), M_((.95, .35, .03), .1), .02), box((e * .64, -1.70, .80), (.10, .05, .34), M_((.55, .008, .006), .08), .02), box((e * .64, -1.715, .70), (.07, .03, .08), M_((.9, .9, .85), .1), .01)]
    o += [tube([(e * .56, -1.58, 1.71), (e * .56, -.58, 1.71)], .020, dk, 7)] + [tube([(e * .56, y, 1.54), (e * .56, y, 1.71)], .018, dk, 6) for y in (-1.5, -1.05, -.62)]
o += [tube([(-.60, .60, 1.02), (-.55, .40, 1.50), (.55, .40, 1.50), (.60, .60, 1.02)], .028, p, 9), box((0, -1.715, 1.20), (1.06, .05, .40), M_(GL, .04), .03, (-.06, 0, 0)), box((0, -1.722, .62), (1.12, .012, .012), dk), box((0, -1.735, .88), (.012, .01, .52), dk), box((0, 1.68, .36), (1.34, .13, .18), M_(DK, .45), .06), box((0, 1.665, .58), (.74, .04, .12), dk, .03), box((0, -1.74, .38), (1.38, .12, .16), M_(DK, .45), .05), box((0, .74, 1.01), (1.16, .05, .03), dk, .01)] + [box((0, 1.69, .55 + .03 * i), (.68, .012, .010), M_(STEEL, .12)) for i in range(3)] + [tube([(-.56, y, 1.71), (.56, y, 1.71)], .020, dk, 7) for y in (-1.58, -1.24, -.91, -.58)] + plate(-1.805, .40, BACK) + plate(1.75, .37, FRONT)
o += seat(.30, -.22, .62, M_((.05, .07, .14), .7), .46) + seat(-.30, -.22, .62, M_((.05, .07, .14), .7), .46) + [box((0, .48, .92), (1.14, .18, .18), dk, .05)] + cabin(0, .32, 1.00) + [box((-.22, -1.28, 1.86), (.52, .40, .26), M_((.20, .09, .035), .45), .05), box((.30, -1.30, 1.84), (.38, .46, .22), M_((.03, .10, .30), .6), .07), box((.05, -.84, 1.82), (.74, .34, .18), M_((.42, .05, .04), .9), .08), ell((-.30, -.84, 1.97), (.20, .17, .11), (.55, .38, .16), .9)] + [tube([(x, -1.56, 1.74), (x * .9, -1.25, 2.00), (x * .9, -.85, 1.97), (x, -.62, 1.74)], .010, M_(DK, .9), 5) for x in (-.36, .10, .40)]
take('louage', o, dist=.6)
# ---- a Tunisian mobylette: pressed steel frame, spring fork, finned engine, reed basket of bread behind
def cat_(p): return [tuple(q) for q in curve(p, 18)]
b, ch, blk, rb, al = M_(BL, .22), M_((.27, .275, .285), .12), M_(DK, .45), M_(RUB, .9), M_((.27, .27, .265), .40); o = []
def ribbon(path, w, m, th=.012, crown=.012):
    """curved strip (mudguards, chain case edge): path in the y-z plane"""
    v, f = [], []; nw = 6; n = len(path)
    for i, (y, z) in enumerate(path):
        t = Vector((0, path[min(i + 1, n - 1)][0] - path[max(i - 1, 0)][0], path[min(i + 1, n - 1)][1] - path[max(i - 1, 0)][1])).normalized(); u = Vector((1, 0, 0)).cross(t) * -1
        for j in range(nw + 1): x = 2 * j / nw - 1; q = Vector((x * w, y, z)) - u * crown * x * x * 2.2; v.append(tuple(q))
    for i in range(n - 1): f += [(i * (nw + 1) + j, i * (nw + 1) + j + 1, (i + 1) * (nw + 1) + j + 1, (i + 1) * (nw + 1) + j) for j in range(nw)]
    q = obj('rib', v, f, m, True); d = q.modifiers.new('s', 'SOLIDIFY'); d.thickness = th; d.offset = 0; return q
def arcyz(cy, cz, r, a0, a1, n=20): return [(cy + r * math.cos(a0 + (a1 - a0) * i / n), cz + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def side(prof, x0, x1, m, bev=.01):
    """flat panel cut to a y-z outline"""
    n = len(prof); q = obj('side', [(x, *p) for x in (x0, x1) for p in prof], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(q.data); d = q.modifiers.new('b', 'BEVEL'); d.width = bev; d.segments = 3; d.limit_method = 'ANGLE'; d.angle_limit = .7; return q
# frame: head tube, swept down beam with the tank sunk into it, seat tube, stays
o += [tube([(0, .535, .70), (0, .455, .98)], .040, b, 14), tube([(0, .545, .665), (0, .535, .70)], .047, ch, 14), tube([(0, .455, .98), (0, .448, 1.005)], .046, ch, 14)]
beam = lambda t: .062 - .018 * abs(t - .45); o += [tube(cat_([(0, .50, .86), (0, .40, .66), (0, .24, .50), (0, .02, .43), (0, -.16, .43), (0, -.30, .50)]), beam, b, 14)]
o += [tube([(0, -.16, .40), (0, -.255, .80)], .030, b, 12), tube([(0, -.255, .80), (0, -.275, .875)], .020, ch, 10)]
for e in (-1, 1): o += [tube(cat_([(e * .035, -.20, .56), (e * .075, -.44, .50), (e * .085, -.66, .335)]), .016, b, 9), tube(cat_([(e * .03, -.13, .40), (e * .075, -.36, .345), (e * .085, -.66, .325)]), .018, b, 9), tube(cat_([(e * .04, -.235, .735), (e * .10, -.50, .735), (e * .10, -.93, .735)]), .011, ch, 7), tube([(e * .10, -.86, .735), (e * .095, -.665, .33)], .009, ch, 6)]
# tank: a teardrop on the beam, chrome cap, chrome side flash and knee rubber
tk = lathe((0, 0, 0), [(.001, -.235), (.055, -.222), (.096, -.17), (.120, -.08), (.128, .02), (.122, .11), (.098, .18), (.055, .222), (.001, .235)], b, 30); tk.scale = (.84, .96, 1); tk.rotation_euler = (-1.5708 + .52, 0, 0); tk.location = (0, .175, .615); o.append(tk)
o += [lathe((0, .175, .715), [(.034, 0), (.034, .016), (.026, .024), (.001, .025)], ch, 20)]
for e in (-1, 1): o += [tube([(e * .101, .02 + .05 * i, .545 + .0285 * i) for i in range(7)], lambda t: .004 + .006 * math.sin(math.pi * t), ch, 8)]
# saddle: wide at the back, on two coil springs
sd = obj('sd', *(lambda n, k: ([((.045 + .105 * (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (i / n - .15) / .5)))) * math.cos(6.2832 * j / k) * (1 if i not in (0, n) else .55), -.06 - .36 * i / n + (.0 if 0 < i < n else (.012 if i else -.012)), .905 + .018 * math.cos(i / n * 5) + (.034 if math.sin(6.2832 * j / k) > 0 else .030) * math.sin(6.2832 * j / k) * (1 if i not in (0, n) else .5)) for i in range(n + 1) for j in range(k)], [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)] + [tuple(range(k)), tuple(n * k + j for j in range(k - 1, -1, -1))]))(14, 20), M_((.055, .028, .018), .5), True); o.append(sd)
o += [tube([(.15 * math.cos(a) * (.55 + .45 * (a > 0)), -.24 - .175 * math.sin(a), .897) for a in [0, .4, .8, 1.2, 1.57, 1.95, 2.35, 2.75, 3.1416]], .006, ch, 5)]
for e in (-1, 1): o += [tube([(e * .085 + .024 * math.cos(i * .9), -.345 + .024 * math.sin(i * .9), .795 + .0024 * i) for i in range(38)], .0055, ch, 5), tube([(e * .085, -.345, .79), (0, -.262, .80)], .010, ch, 6)]
# engine: crankcase, finned barrel and head leaning forward, carburettor, magneto cover, leather boot pipe
o += [lathe_x((0, -.055, .325), .1, .1, al, [(.001, -.085), (.075, -.085), (.092, -.07), (.096, -.03), (.096, .03), (.092, .07), (.075, .085), (.001, .085)]), lathe_x((.098, -.055, .325), .1, .1, ch, [(.001, .030), (.045, .028), (.070, .012), (.074, -.015)]), lathe_x((-.10, -.055, .325), .1, .1, blk, [(.074, .015), (.070, -.012), (.05, -.03), (.001, -.032)])]
ax = Vector((0, .90, .28)).normalized(); rot = ax.to_track_quat('Z', 'Y').to_euler(); c0 = Vector((0, .02, .345))
for i in range(8): q = lathe(tuple(c0 + ax * (.045 + .0205 * i)), [(.030, -.004), (.064 if i < 5 else .070, -.0035), (.064 if i < 5 else .070, .0035), (.030, .004)], al, 22); q.rotation_euler = rot; q.scale = (1, .92, 1); o.append(q)
q = lathe(tuple(c0), [(.042, .0), (.042, .205), (.03, .215), (.001, .216)], al, 18); q.rotation_euler = rot; o.append(q); o += [tube([tuple(c0 + ax * .205), tuple(c0 + ax * .262)], .010, M_((.75, .73, .68), .3), 8), tube(cat_([tuple(c0 + ax * .262), (.03, .30, .52), (.03, .14, .50), (.02, .0, .44)]), .006, rb, 5)]
o += [lathe((-.055, .035, .425), [(.001, -.03), (.022, -.03), (.022, .03), (.016, .04), (.001, .042)], al, 12), ell((-.055, -.02, .43), (.028, .034, .028), DK, .4, 12)]
# exhaust: bend under the barrel, long chrome silencer on the right
o += [tube(cat_([(.02, .13, .345), (.06, .16, .27), (.10, .09, .215), (.125, -.06, .215), (.13, -.20, .235)]), .0165, ch, 10), tube([(.13, -.18, .232), (.131, -.23, .240), (.135, -.50, .275), (.138, -.74, .305), (.139, -.80, .313)], lambda t: .019 + .020 * min(1, t * 7) - .012 * max(0, t - .9) * 10, ch, 16), tube([(.139, -.79, .312), (.140, -.86, .320)], .013, blk, 10)]
# chain case and belt cover on the left, sprocket, pedals with rubber blocks, stand
o += [side([(-.03, .255), (.03, .285), (.045, .335), (.02, .385), (-.05, .40), (-.40, .375), (-.66, .375), (-.70, .33), (-.66, .285), (-.40, .275)], -.118, -.088, b, .012), side([(-.10, .300), (-.05, .300), (-.05, .36), (-.10, .36), (-.40, .345), (-.60, .345), (-.60, .315), (-.40, .305)], -.122, -.117, ch, .002)]
for e in (-1, 1): a = 0 if e > 0 else math.pi; py, pz = -.055 + .13 * math.cos(a), .325 + .13 * math.sin(a); o += [tube([(e * .115, -.055, .325), (e * .148, -.055, .325), (e * .150, py, pz), (e * .162, py, pz)], .0095, ch, 8), box((e * .205, py, pz), (.085, .060, .024), rb, .006), tube([(e * .15, py, pz), (e * .25, py, pz)], .007, ch, 6)]
o += [tube([(-.06, -.12, .30), (-.085, -.24, .10), (-.13, -.26, .085)], .010, blk, 7)]
# front fork: two legs with exposed springs, axle nuts
for e in (-1, 1): o += [tube([(e * .068, .505, .775), (e * .068, .625, .50)], .019, b, 12), tube([(e * .068, .622, .505), (e * .064, .716, .325)], .0125, ch, 10), tube([(e * .068 + .021 * math.cos(i * .85), .627 + .0021 * i + .021 * math.sin(i * .85) * .9, .495 - .0046 * i) for i in range(20)], .0045, ch, 5), lathe_x((e * .078, .718, .322), .02, .012, ch), lathe_x((e * .098, -.66, .33), .02, .012, ch)]
o += [box((0, .512, .768), (.172, .060, .030), b, .012), box((0, .468, .955), (.15, .055, .024), b, .010)] + [tube([(e * .068, .505, .775), (e * .062, .468, .955)], .016, b, 10) for e in (-1, 1)]
# deep painted mudguards with chrome stays
o += [ribbon(arcyz(.72, .32, .365, .05, 2.45), .062, b), ribbon(arcyz(-.66, .33, .365, .45, 3.45), .066, b)] + [tube([(e * .062, .72 + .36 * math.cos(a), .32 + .36 * math.sin(a)), (e * .075, .72, .322)], .005, ch, 5) for e in (-1, 1) for a in (.35, 2.1)] + [tube([(e * .066, -.66 + .36 * math.cos(a), .33 + .36 * math.sin(a)), (e * .09, -.66, .33)], .005, ch, 5) for e in (-1, 1) for a in (2.9,)]
# headlamp, speedometer, handlebar with grips, levers, cables, round mirrors, bell
o += [lathe_y((0, .545, .925), [(.001, -.085), (.045, -.07), (.072, -.03), (.078, .012)], b, 26), lathe_y((0, .545, .925), [(.078, .010), (.086, .016), (.084, .034), (.070, .034)], ch, 26), lathe_y((0, .545, .925), [(.072, .030), (.045, .042), (.001, .047)], M_((.80, .78, .66), .03), 24), lathe((0, .49, 1.012), [(.030, -.03), (.036, .005), (.033, .012)], ch, 20), lathe((0, .49, 1.012), [(.033, .010), (.001, .011)], M_((.85, .82, .72), .2), 20)]
hb = cat_([(-.325, .235, 1.085), (-.20, .315, 1.10), (-.075, .43, 1.06), (0, .448, 1.015), (.075, .43, 1.06), (.20, .315, 1.10), (.325, .235, 1.085)]); o += [tube(hb, .0125, ch, 10)]
for e in (-1, 1):
    g0, g1 = Vector((e * .215, .305, 1.099)), Vector((e * .335, .229, 1.083)); dd = (g1 - g0)
    o += [tube([tuple(g0 + dd * t) for t in (0, .08, .92, 1)], lambda t: .0195 if .03 < t < .97 else .024, rb, 12), tube([tuple(g0 + Vector((-e * .02, .025, -.008))), tuple(g0 + Vector((e * .03, .05, -.018))), tuple(g1 + Vector((-e * .01, .050, -.030)))], lambda t: .008 - .003 * t, ch, 7), tube(cat_([tuple(g0 + Vector((-e * .02, .028, -.01))), (e * .15, .50, 1.03), (e * .07, .56, .84), (e * .045, .50, .66) if e > 0 else (e * .078, .67, .45)]), .0045, rb, 5)]
    o += [tube(cat_([(e * .185, .325, 1.10), (e * .215, .35, 1.19), (e * .255, .345, 1.255)]), .006, ch, 6), lathe_y((e * .262, .345, 1.275), [(.001, .020), (.030, .017), (.048, .004), (.050, -.008), (.046, -.010)], M_(CH, .12), 22), lathe_y((e * .262, .345, 1.275), [(.046, -.009), (.001, -.0092)], M_((.30, .40, .50), .02), 22)]
# rear: rack, tail lamp, plate, and the reed basket of bread under a red cloth
o += [box((0, -.70, .745), (.24, .50, .014), ch, .004), lathe_y((0, -1.005, .60), [(.001, -.034), (.022, -.03), (.032, -.012), (.034, .012)], M_((.55, .01, .008), .08), 18), lathe_y((0, -.995, .60), [(.036, .0), (.038, .012), (.030, .03)], ch, 18), box((0, -1.012, .49), (.17, .008, .085), M_(DK, .5), .004), box((0, -.985, .545), (.03, .03, .12), blk, .004)]
bk = M_((.50, .33, .14), .9); bk2 = M_((.34, .20, .075), .9); z0 = .756
for i in range(9): u = i / 8; w_, l_ = .215 + .030 * u, .205 + .030 * u; o.append(tube([(w_ * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), -.70 + l_ * math.copysign(abs(math.sin(a)) ** .55, math.sin(a)), z0 + .012 + .0245 * i) for a in [6.2832 * j / 28 for j in range(29)]], .0155 if i < 8 else .020, bk if i % 2 else bk2, 6))
for j in range(28): a = 6.2832 * (j + .5) / 28; ca, sa_ = math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), math.copysign(abs(math.sin(a)) ** .55, math.sin(a)); o.append(tube([(.222 * ca, -.70 + .212 * sa_, z0), (.255 * ca, -.70 + .245 * sa_, z0 + .205)], .009, bk2, 4))
o += [box((0, -.70, .88), (.40, .38, .02), bk2)]
for e in (-1, 1): o += [tube([(e * .10, -.955, .93), (e * .10, -.965, .80), (e * .10, -.95, .74)], .010, M_((.20, .09, .035), .6), 6)]
for i in range(6):
    x, y, r_, tl = [(-.135, -.70, .10, .05), (-.045, -.73, -.06, .10), (.05, -.69, .08, .05), (.14, -.72, -.10, .08), (-.085, -.69, .30, .16), (.07, -.71, -.28, .17)][i]
    L_b = .215; q = lathe((x, y, .955 + (.055 if i > 3 else 0)), [(.001, -L_b), (.016, -L_b * .95), (.036, -L_b * .7), (.045, -L_b * .3), (.046, L_b * .3), (.036, L_b * .7), (.016, L_b * .95), (.001, L_b)], M_((.60, .31, .09), .62), 14); q.rotation_euler = (1.5708 + tl, 0, r_); q.scale = (1, .85, 1); o.append(q)
    for k_ in range(4): t_ = -.6 + .4 * k_; dv = Euler((1.5708 + tl, 0, r_)).to_matrix() @ Vector((0, 0, t_ * L_b * -1)); o.append(ell((x + dv.x, y + dv.y, .955 + (.055 if i > 3 else 0) + dv.z + .030), (.034, .009, .012), (.74, .50, .22), .85, 8, (0, 0, r_ + .6)))
def mopc(p, n, c):
    if c == M_BREAD: return tuple(x * (1 + .5 * noise.noise(p * 26)) for x in c)
    return c
M_BREAD = (.60, .31, .09); take('moped', o, mopc, dist=.35)
# the spoked wheel: tread blocks, chrome rim, crossed spokes, brake drum
wp = [(.262, -.030), (.285, -.036), (.308, -.030), (.320, -.014), (.323, 0), (.320, .014), (.308, .030), (.285, .036), (.262, .030), (.262, -.030)]; ty = lathe((0, 0, 0), wp, rb, 44); ty.rotation_euler = (0, 1.5708, 0); ri = lathe((0, 0, 0), [(.266, -.026), (.270, -.030), (.262, -.031), (.250, -.020), (.248, 0), (.250, .020), (.262, .031), (.270, .030), (.266, .026)], ch, 44); ri.rotation_euler = (0, 1.5708, 0); w_ = [ty, ri]
for i in range(44): a = 6.2832 * i / 44; w_ += [box((e * .013, .3225 * math.cos(a + e * .03), .3225 * math.sin(a + e * .03)), (.020, .030, .008), rb, 0, (a + math.pi / 2, 0, e * .25)) for e in (-1, 1)]
for i in range(28): e = 1 if i % 2 else -1; a = 6.2832 * i / 28; s_ = .55 if (i // 2) % 2 else -.55; w_.append(tube([(e * .030, .040 * math.cos(a + s_ * 2.4), .040 * math.sin(a + s_ * 2.4)), (e * .004, .252 * math.cos(a), .252 * math.sin(a))], .0034, ch, 4))
w_ += [lathe_x((0, 0, 0), .05, .05, al, [(.001, -.046), (.030, -.046), (.046, -.038), (.046, -.030), (.022, -.022), (.022, .022), (.058, .026), (.060, .044), (.030, .050), (.001, .050)])]; take('wire', w_, ao=False)
# ---- flying carpet
n, m = 22, 12; rugc = lambda p, n_, c: (lambda u, v: RD if max(u, v) > .93 else GO if max(u, v) > .84 else (.05, .07, .22) if max(u, v) > .70 else (GO if abs((abs(p.y) * 3.2) % 1 - .5) + u < .55 else (.50, .03, .025)))(abs(p.x) / .8, abs(p.y) / 1.3)
c = obj('cp', [(-.8 + 1.6 * i / m, -1.3 + 2.6 * j / n, .10 * math.sin(j * .75) + .10 * (abs(i / m - .5) * 2) ** 3) for j in range(n + 1) for i in range(m + 1)], [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(n) for i in range(m)], M_(RD, .95), True); q = c.modifiers.new('s', 'SOLIDIFY'); q.thickness = .05; q = c.modifiers.new('u', 'SUBSURF'); q.levels = 1; q.subdivision_type = 'SIMPLE'
take('rugf', [c] + [tube([(-.75 + .125 * i, e * 1.3, .05), (-.75 + .125 * i, e * 1.46, .0)], .016, M_(CR), 4) for i in range(13) for e in (-1, 1)], rugc)
# ---- attacks
take('melon', [ell((0, 0, 0), (.42, .48, .42), GN, .25, 30)], lambda p, n, c: (.30, .46, .13) if math.sin(math.atan2(p.z, p.x) * 9 + .8 * math.sin(p.y * 16)) > .25 else (.025, .13, .035), ao=False)
take('can', [lathe((0, 0, 0), [(.001, -.26), (.19, -.26), (.20, -.25), (.20, .25), (.19, .26), (.001, .26)], M_((.72, .04, .02), .2), 24), lathe((0, 0, 0), [(.205, -.14), (.207, .14)], M_((.88, .66, .12), .4), 24)] + [lathe((0, 0, z), [(.195, -.012), (.212, 0), (.195, .012)], M_(CH, .15), 24) for z in (-.25, .25)] + [tube([(-.05, .208, -.08), (.03, .213, -.02), (.05, .212, .06), (.02, .212, .10)], lambda t: .012 + .035 * t * (1 - t) * 4 * .8, M_((.75, .03, .01), .2), 8), tube([(.02, .212, .09), (-.01, .212, .125)], .010, M_(GN), 5)], ao=False)
take('oilj', [lathe((0, 0, -.28), [(.001, 0), (.10, .0), (.17, .10), (.18, .22), (.13, .36), (.06, .44), (.055, .54), (.075, .56), (.001, .57)], M_((.38, .36, .03), .08), 22), lathe((0, 0, .27), [(.05, 0), (.05, .06), (.001, .065)], M_(BR), 12), lathe((0, 0, -.28), [(.183, .12), (.186, .26)], M_(CR), 22)] + [ell((.05 * e, .18, -.08 + .02 * e), (.035, .015, .05), (.10, .22, .03), .3, 10, (0, e * .4, 0)) for e in (-1, 1)], ao=False)
take('jas', [lathe((0, 0, -.36), [(.02, 0), (.03, .30), (.09, .42), (.001, .44)], M_((.35, .24, .10)), 12)] + [ell((.15 * math.cos(i * 2.4) * math.sqrt(i / 26), .15 * math.sin(i * 2.4) * math.sqrt(i / 26), .14 - .14 * (i / 26)), (.045, .045, .075), (.95, .93, .86), .5, 8) for i in range(26)] + [tube([(0, 0, -.1 + .03 * i), (.06, 0, -.1 + .03 * i)], .004, M_(RD), 3) for i in range(3)], ao=False)
pal = [(-.15, -.05), (-.17, .10), (-.15, .22)]; h = [ell((0, 0, -.06), (.19, .05, .18), BL, .15, 20)] + [tube([(x, 0, -.02), (x * 1.05, 0, z)], r, M_(BL, .15), 10) for x, z, r in ((-.095, .27, .05), (0, .33, .053), (.095, .27, .05))] + [ell((x, 0, z), (r, .05, .06), BL, .15, 10) for x, z, r in ((-.10, .28, .05), (0, .34, .053), (.10, .28, .05))] + [tube([(e * .14, 0, -.10), (e * .24, 0, .0), (e * .25, 0, .09)], .045, M_(BL, .15), 9) for e in (-1, 1)] + [ell((0, e * .05, -.05), (.085, .012, .055), W, .2, 14) for e in (-1, 1)] + [ell((0, e * .062, -.05), (.035, .01, .035), (.02, .25, .6), .1, 12) for e in (-1, 1)]; take('khamsa', h, ao=False)
# mystery crate: glazed tile cube with gold edges
take('mbox', [box((0, 0, 0), (.86, .86, .86), M_((.9, .9, .85), .1), .03)] + [box((a * .43, b_ * .43, 0) if k == 0 else (a * .43, 0, b_ * .43) if k == 1 else (0, a * .43, b_ * .43), (.09, .09, .94) if k == 0 else (.09, .94, .09) if k == 1 else (.94, .09, .09), M_(GO, .15), .02) for k in range(3) for a in (-1, 1) for b_ in (-1, 1)] + [box((x, e * .44, z), (w_, .03, h_), M_((.95, .25, .02), .2), .01) for e in (-1, 1) for x, z, w_, h_ in ((0, .24, .30, .08), (.13, .14, .08, .22), (.05, .04, .20, .08), (0, -.06, .08, .16), (0, -.23, .09, .09))], lambda p, n, c: (((.03, .20, .45) if (int((p.x + .43) * 7) + int((p.y + .43) * 7) + int((p.z + .43) * 7)) % 2 else (.85, .82, .70)) if c[0] > .88 and c[1] > .8 else c), ao=False)
take('trophy', [lathe((0, 0, 0), [(.001, 0), (.22, 0), (.22, .10), (.14, .13), (.05, .20), (.045, .34), (.10, .40), (.22, .55), (.27, .78), (.28, .92), (.26, .92), (.24, .78), (.001, .5)], M_((.80, .52, .10), .1), 32)] + [tube([(e * .25, 0, .82), (e * .42, 0, .80), (e * .40, 0, .62), (e * .22, 0, .54)], .028, M_((.80, .52, .10), .1), 9) for e in (-1, 1)], ao=False)
ONLY = os.environ.get('ONLY')
if ONLY: [P.pop(k) for k in list(P) if k not in ONLY.split(',')]
bake([[k] for k in P])
for k, n in (('taxi', 3400), ('louage', 3600), ('moped', 3400), ('wire', 420), ('tyre', 420)): k in P and lighter(k, n)
pack()
if len(sys.argv) > 2:
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH': bpy.data.objects.remove(o)
    vc = bpy.data.materials.new('vc'); vc.use_nodes = True; at = vc.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; bb = next(x for x in vc.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); vc.node_tree.links.new(at.outputs[0], bb.inputs['Base Color'])
    rows = [['taxi', 'louage', 'moped'], [], []] if len(sys.argv) > 3 else [['taxi', 'louage', 'moped', 'rugf', 'tyre', 'wire'], ['fennec', 'flamingo', 'jmal', 'octopus', 'turtle', 'boar', 'catd'], ['melon', 'can', 'oilj', 'jas', 'khamsa', 'mbox', 'trophy']]
    for r, sp, dz in zip(rows, (2.2, 1.7, 1.7), (2.6, 0, -2)):
        for i, k in enumerate(r):
            V, N, C_, I, *_ = P[k]; o = obj(k, [tuple(p) for p in V], [tuple(I[a:a + 3]) for a in range(0, len(I), 3)], vc, True); a = o.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); [setattr(a.data[j], 'color', (*c[:3], 1)) for j, c in enumerate(C_)]; o.location = ((i - (len(r) - 1) / 2) * sp, 0, dz); o.rotation_euler = (0, 0, .55)
    cam((0, 40, 7), (81, 0, 180), ortho=13.5 if len(sys.argv) < 4 else 6.6); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1; render(sys.argv[2], 1700, 950)
