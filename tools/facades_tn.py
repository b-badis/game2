"""Path-traced Tunisian facades (10 x 8 m): 0-2 white and blue village houses, 3 Tozeur patterned brick. usage: facades_tn.py <out> [n]"""
from blib import *
OUT = sys.argv[1]; W, H = 10., 8.
def studs(pts, m, r_=.022):
    for p in pts: o = lathe(p, [(r_, 0), (r_ * .8, r_ * .6), (.001, r_)], m, 6); o.rotation_euler = (math.pi / 2, 0, 0)
def horseshoe(w, h, k=1.0, n=22):
    """outline of a round-horseshoe opening, from bottom left to bottom right"""
    R_ = w / 2 * 1.08; zc = h - R_; a0 = math.asin(min(1, (w / 2) / R_)); lo = math.pi + (math.pi / 2 - a0) * k; return [(-w / 2, 0)] + [(R_ * math.cos(lo - (2 * lo - math.pi) * i / n), zc + R_ * math.sin(lo - (2 * lo - math.pi) * i / n)) for i in range(n + 1)] + [(w / 2, 0)]
def slab(pts, x, z, y0, y1, m):
    n = len(pts); return obj('s', [(x + a, y0, z + b) for a, b in pts] + [(x + a, y1, z + b) for a, b in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m)
def ring(a, b, x, z, y0, y1, m):
    n = len(a); v = [(x + p, y, z + q) for s in (a, b) for y in (y0, y1) for p, q in s]; f = []
    for i in range(n - 1): f += [(i, i + 1, 2 * n + i + 1, 2 * n + i), (2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i), (i, n + i, n + i + 1, i + 1)]
    return obj('r', v, f, m)
def build(k):
    r = random.Random(k + 40); st = mat('st', (.50, .37, .22), .85, tex='sandstone', scale=2.4, tint=(1.0, .98, .92)); iron = mat('ir', (.03, .03, .03), .4, .6); dark = mat('dk', (.01, .012, .016), .4)
    if k == 3:
        br = mat('br', (.52, .34, .17), .9, var=.22); ba = mat('ba', (.36, .22, .11), .95); wd = mat('wd', (.20, .10, .045), .6); box((0, .2, H / 2), (W, .2, H + 1), ba); ops = [(-3, 2.7, 1.9), (3.1, 4.4, .9), (0, 4.4, .9), (-3, 4.6, .9), (3.1, 1.2, .8)]
        for j in range(int(H / .105) + 1):
            for i in range(44):
                x = -W / 2 + (i + .5 * (j % 2)) * .234; z = .05 + j * .105; u, w = (x + 50) % 2.0 - 1, z; b_ = int(z / .9); rel = 0
                if 2.9 < z < 3.9: rel = .07 * ((abs(u) * 1.0 + abs((z - 3.4)) * 2) % .42 < .2)
                elif z > 6.1 and z < 7.3: rel = .07 * ((abs(u) + abs(z - 6.7) * 1.5) % .5 < .25)
                elif abs(z - 2.75) < .06 or abs(z - 4.05) < .06 or abs(z - 5.95) < .06 or z > 7.45: rel = .09
                elif 4.2 < z < 5.8 and abs(abs(x - 1.55) - .0) < .5: rel = .06 * ((abs(x - 1.55) + abs(z - 5)) % .36 < .18)
                if any(abs(x - ox) < ww / 2 + .02 and ((z < 2.6 if oz == 2.7 else 0 <= z - oz < 1.25)) for ox, oz, ww in ops): continue
                o = box((x, .1 - rel / 2, z), (.222, .12 + rel, .092), br)
        for ox, oz, ww in ops:
            if oz == 2.7:
                box((ox, .12, 1.3), (ww, .1, 2.6), wd); [box((ox - ww / 2 + ww * (i + .5) / 8, .05, 1.3), (ww / 8 - .02, .05, 2.55), wd) for i in range(8)]; studs([(ox - ww / 2 + .16 + i * .226, .02, .3 + j * .42) for i in range(8) for j in range(6)], iron, .03); box((ox, 0, 2.66), (ww + .5, .34, .14), wd)
            else: box((ox, .16, oz + .6), (ww, .05, 1.3), dark); [box((ox - ww / 2 + i * ww / 5, .04, oz + .6), (.035, .035, 1.3), wd) for i in range(6)]; [box((ox, .04, oz + .1 + i * .3), (ww, .035, .035), wd) for i in range(5)]; box((ox, .0, oz + 1.29), (ww + .4, .34, .11), wd)
        return
    wl = mat('wl', (.80, .785, .74), .95); nt = wl.node_tree; n = nt.nodes; b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); g = n.new('ShaderNodeNewGeometry')
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.1; t.inputs['Detail'].default_value = 9; nt.links.new(g.outputs['Position'], t.inputs['Vector']); rm = n.new('ShaderNodeValToRGB'); rm.color_ramp.elements[0].position = .32; rm.color_ramp.elements[0].color = (.66, .62, .55, 1); rm.color_ramp.elements[1].position = .56; rm.color_ramp.elements[1].color = (.84, .825, .79, 1); nt.links.new(t.outputs[0], rm.inputs[0])
    sz = n.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], sz.inputs[0]); mr = n.new('ShaderNodeMapRange'); nt.links.new(sz.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .9; mr.inputs[3].default_value = .74; mr.inputs[4].default_value = 1; cb = n.new('ShaderNodeCombineColor'); [nt.links.new(mr.outputs[0], cb.inputs[i]) for i in range(3)]; nt.links.new(mult(nt, rm.outputs[0], cb.outputs[0]), b.inputs['Base Color'])
    t2 = n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value = 5; t2.inputs['Detail'].default_value = 8; nt.links.new(g.outputs['Position'], t2.inputs['Vector']); bp = n.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .035; nt.links.new(t2.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    bl = [mat(f'bl{i}', c, .45) for i, c in enumerate(((.022, .125, .40), (.030, .17, .50), (.016, .09, .30)))]; ti = mat('ti', rough=.25, tex='zellige', scale=1.28)
    dx, dw, dh = [(-2.6, 1.7, 3.0), (2.5, 1.5, 2.8), (0, 1.9, 3.2)][k]; wins = [[(1.2, 1.2, 1.0, 1.5), (3.6, 1.2, 1.0, 1.5), (-2.6, 4.9, 1.1, 1.5), (3.6, 5.0, .9, 1.4)], [(-2.9, 1.3, 1.15, 1.5), (-.2, 1.3, .9, 1.3), (-.2, 5.0, 1.0, 1.4), (2.5, 5.0, 1.0, 1.4)], [(-3.4, 1.3, 1.0, 1.5), (3.4, 1.3, 1.0, 1.5), (3.3, 5.0, 1.0, 1.4), (-3.3, 5.0, 1.0, 1.4)]][k]
    X = sorted({-W / 2, W / 2, dx - dw * .75, dx + dw * .75, *(round(a + s * c / 2, 4) for a, _, c, _ in wins for s in (-1, 1))}); Z = sorted({-.5, H, 0, dh + .3, *(z for _, z, _, _ in wins), *(z + h for _, z, _, h in wins)}); v, f = [], []
    for a, b_ in zip(X, X[1:]):
        for c, d in zip(Z, Z[1:]):
            p, q = (a + b_) / 2, (c + d) / 2
            if abs(p - dx) < dw * .75 and 0 < q < dh + .3 or any(abs(p - wx) < ww / 2 and wz < q < wz + wh for wx, wz, ww, wh in wins): continue
            i = len(v); v += [(a, 0, c), (b_, 0, c), (b_, 0, d), (a, 0, d)]; f.append((i, i + 1, i + 2, i + 3))
    obj('wall', v, f, wl); O = horseshoe(dw, dh); # door: stone surround, studded double leaf
    big = [(-dw * .75, 0), *[(-dw * .75, (dh + .3) * min(1, i / 8)) if i <= 8 else ((-dw * .75) + dw * 1.5 * (i - 8) / 7, dh + .3) if i <= 15 else (dw * .75, (dh + .3) * (1 - (i - 15) / 7)) for i in range(23)], (dw * .75, 0)]; ring(O, big, dx, 0, -.10, .25, st); ring([(a * 1.10, c if c == 0 else c + .05) for a, c in O], [(a * 1.24, c if c == 0 else c + .13) for a, c in O], dx, 0, -.16, -.08, st)
    slab(O, dx, 0, .14, .20, bl[1]); box((dx, .12, dh * .36), (.03, .05, dh * .7), bl[2]); box((dx, .10, dh * .70), (dw, .09, .09), bl[2]); ps = []
    for s in (-1, 1):
        cx = dx + s * dw / 4
        for j in range(8): ps += [(cx - dw * .2 + dw * .4 * i / 6, .14, .18 + j * (dh * .62) / 7) for i in range(7) if j in (0, 7) or i in (0, 6)]
        for i in range(20): a = i * math.pi / 10; ps += [(cx + .24 * dw / 1.7 * math.cos(a), .14, dh * .40 + .34 * math.sin(a))]
        for i in range(8): a = i * math.pi / 4; ps += [(cx + .11 * math.cos(a), .14, dh * .40 + .16 * math.sin(a))]
        for i in range(5): ps += [(cx, .14, dh * .12 + i * .09), (cx + (i - 2) * .07, .14, dh * .12 + .18)]
        q = [(.075 * math.cos(a) + cx - s * dw * .14, .10, dh * .48 + .075 * math.sin(a)) for a in [i * math.pi / 6 for i in range(13)]]; tube(q, .014, iron, 5)
    ps += [(dx + dw * .34 * math.cos(a), .14, dh * .70 + .05 + dw * .30 * math.sin(a)) for a in [math.pi * i / 14 for i in range(1, 14)]]; studs(ps, iron, .030); box((dx, -.25, .0), (dw * 1.7, .6, .22), st, .03)
    for wi_, (x, z, w, h) in enumerate(wins):
        box((x, .30, z + h / 2), (w, .03, h), dark)
        for e in (-1, 1): box((x + e * (w / 2 + .01), .15, z + h / 2), (.03, .3, h), wl); box((x + e * w * .27, .22, z + h / 2), (w * .44, .04, h * .97), bl[wi_ % 3]); [box((x + e * w * .27, .195, z + h * (.14 + .24 * j)), (w * .32, .02, h * .17), bl[2]) for j in range(4)]
        box((x, .15, z + .01), (w, .3, .04), wl); box((x, -.02, z - .05), (w + .3, .24, .10), st, .01)
        if (wi_ + k) % 2 == 0 or z < 3:  # bulging wrought-iron grille with scrolls
            nb = 8
            for i in range(nb + 1): u = i / nb - .5; tube([(x + u * w * 1.12, -.05 - .26 * math.sin(math.pi * min(1, max(0, (.62 - t_) / .62))) ** .8 if t_ < .62 else -.05, z - .06 + (h + .12) * t_) for t_ in [j / 16 for j in range(17)]], .013, bl[1], 5)
            for t_ in (0, .31, .62, 1): yy = -.05 - (.26 if t_ == .31 else 0); box((x, yy, z - .06 + (h + .12) * t_), (w * 1.16, .025, .04), bl[1])
            for i in range(nb): cx = x + (i + .5 - nb / 2) * w * 1.12 / nb; [tube([(cx + rr_ * .05 * math.cos(a), -.055, z + h * zz + .075 * rr_ * math.sin(a)) for a, rr_ in [(s_ * i_ * .55, 1 - i_ * .07) for i_ in range(11)]], .007, bl[1], 4) for zz, s_ in ((.74, 1), (.90, -1))]
        else:  # blue lattice bay (gannariya)
            box((x, -.38, z + h * .5), (w + .35, .72, h + .25), bl[2]); box((x, -.38, z + h + .2), (w + .55, .9, .12), bl[0], .02); box((x, -.38, z - .18), (w + .55, .9, .14), bl[0], .02); [box((x + s_ * (w / 2 - .05), -.3, z - .42), (.12, .55, .4), bl[0], .02, (.5, 0, 0)) for s_ in (-1, 1)]
            for i in range(15): box((x - w / 2 - .15 + i * (w + .3) / 14, -.76, z + h * .5), (.022, .03, h + .2), bl[1])
            for j in range(int((h + .2) / .085)): box((x, -.765, z - .08 + j * .085), (w + .32, .03, .022), bl[1])
            for i in (0, 1, 2, 3): box((x - w / 2 - .16 + i * (w + .32) / 3, -.77, z + h * .5), (.06, .06, h + .25), bl[0])
            box((x, -.77, z + h * .42), (w + .34, .06, .06), bl[0])
    if k == 1: box((-1.55, -.01, .55), (4.4, .04, 1.1), ti); box((-1.55, -.03, 1.13), (4.44, .08, .06), st)
    if k == 2: [box((s_ * 3.1, -.01, .5), (3.6, .04, 1.0), ti) for s_ in (-1, 1)]; box((0, -.02, 4.15), (4.2, .05, .62), ti); [box((0, -.04, 4.15 + s_ * .34), (4.3, .1, .07), st) for s_ in (-1, 1)]
    box((0, -.07, H - .55), (W, .18, .09), wl, .02); box((0, -.05, H - .06), (W, .22, .14), wl, .03); [box((W * (i + .5) / 3 - W / 2, -.22, H - .75), (.10, .5, .10), mat('sp', (.35, .2, .1))) for i in range(3)]
for k in map(int, sys.argv[2:] or range(4)):
    s = reset(28, (.74, .84, 1.0), .62 if k < 3 else .9, 2.1 if k < 3 else 2.6, (52, 0, 34)); s.render.film_transparent = False; build(k); cam((0, -50, H / 2), (90, 0, 0), W); render(f'{OUT}/tn{k}.png', 1120, 896); print('tn', k, flush=True)
