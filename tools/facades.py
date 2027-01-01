"""Path-traced canal-side facades (10 x 14 m). usage: facades.py <out dir> [0..3]"""
from blib import *
OUT = sys.argv[1]; W, H = 10., 14.
def wallmat(pl, amount, seed):
    """plaster peeling off brick, damp streaks, algae at the water line"""
    m = mat('wall', rough=.9, tex='brick', scale=2.4); nt = m.node_tree; n = nt.nodes; L = nt.links; b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); brick = mult(nt, b.inputs['Base Color'].links[0].from_socket, (.85, .8, .78))
    g = n.new('ShaderNodeNewGeometry'); 
    def noi(s, d=8, sc=(1, 1, 1), off=0):
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; mp.inputs['Location'].default_value = (seed * 7 + off, 0, seed * 3); L.new(g.outputs['Position'], mp.inputs[0]); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = s; t.inputs['Detail'].default_value = d; t.inputs['Roughness'].default_value = .62; L.new(mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
    def rng(s, a, b_, c=0, d=1): r = n.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L.new(s, r.inputs[0]); [setattr(r.inputs[i + 1], 'default_value', v) for i, v in enumerate((a, b_, c, d))]; return r.outputs[0]
    def mx(f, a, b_):
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(f, x.inputs[0]); 
        for i, s in ((6, a), (7, b_)):
            if isinstance(s, tuple): x.inputs[i].default_value = (*s, 1)
            else: L.new(s, x.inputs[i])
        return x.outputs[2]
    z = n.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], z.inputs[0]); z = z.outputs[2]
    zt = rng(z, .3, 5.5, -.13, .03); ad = n.new('ShaderNodeMath'); L.new(noi(.55), ad.inputs[0]); L.new(zt, ad.inputs[1]); mask = rng(ad.outputs[0], .5 - amount, .515 - amount)
    tone = mx(rng(noi(.8, 9, off=40), .3, .7), tuple(c * .68 for c in pl), tuple(c * 1.15 for c in pl)); tone = mx(rng(noi(3, 6, (1, 1, .07), 9), .48, .75, 0, .65), tone, tuple(c * .42 for c in pl)); tone = mx(rng(noi(14, 9), .35, .7, 0, .35), tone, tuple(min(1, c * 1.3) for c in pl))
    col = mx(mask, brick, tone); damp = rng(z, .5, 2.6, .78, 0); col = mx(damp, col, (.10, .085, .065)); al = n.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; L.new(rng(z, .35, 1.0, 1, 0), al.inputs[0]); L.new(rng(noi(5), .3, .5), al.inputs[1]); col = mx(al.outputs[0], col, (.045, .07, .022)); L.new(col, b.inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .03; h = n.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L.new(mask, h.inputs[0]); h.inputs[1].default_value = 1.1; L.new(noi(9), h.inputs[2]); L.new(h.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m
def build(k):
    r = random.Random(k * 31 + 4); pl, am = [((.50, .215, .14), .06), ((.52, .36, .22), .10), ((.50, .30, .22), -.06), ((.50, .28, .215), .13)][k]
    wm = wallmat(pl, am, k); st = mat('stone', (.56, .53, .47), .8, tex='stone', scale=2, tint=(1, 1, 1)); dark = mat('dark', (.012, .012, .012), .5); gl = mat('glass', (.02, .028, .03), .08); fr = mat('frame', (.20, .15, .10), .6); iron = mat('iron', (.03, .03, .03), .5)
    sc = [(.025, .085, .065), (.05, .10, .055), (.10, .055, .03), (.03, .07, .085)][k]; sh = [mat(f'sh{i}', tuple(c * f for c in sc), .6) for i, f in enumerate((.8, 1, 1.35))]; leaf = [mat('lf', (.05, .12, .03), .6, var=.5), mat('fl', (.62, .07, .10), .6, var=.4), mat('fl2', (.7, .30, .32), .6, var=.4)]
    nb = [4, 3, 4, 3][k]; xs = [W * (i + .5) / nb - W / 2 for i in range(nb)]; op = []
    for f, (z0, hh) in enumerate(((1.1, 1.9), (4.5, 2.5), (8.1, 2.3), (11.2, 1.55))):
        for i, x in enumerate(xs):
            w = 1.05 if f else .9; kind = 'win'
            if f == 0:
                if i == [1, 0, 2, 1][k]: kind, z, h_, w = 'door', .55, 2.9, 1.35; op.append((x, z, w, h_, kind, f)); continue
                if r.random() < .3: continue
            op.append((x, z0, w, hh, kind, f))
    X = sorted({-W / 2, W / 2, *(round(o[0] + s * o[2] / 2, 4) for o in op for s in (-1, 1))}); Z = sorted({-.5, H, *(o[1] for o in op), *(o[1] + o[3] for o in op)}); v, fa = [], []
    for a, b in zip(X, X[1:]):
        for c, d in zip(Z, Z[1:]):
            mxx, mz = (a + b) / 2, (c + d) / 2
            if any(abs(mxx - o[0]) < o[2] / 2 and o[1] < mz < o[1] + o[3] for o in op): continue
            i = len(v); v += [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)]; fa.append((i, i + 1, i + 2, i + 3))
    obj('wall', v, fa, wm); D = .34
    for x, z, w, h, kind, f in op:
        for sx in (-1, 1): box((x + sx * (w / 2 + .03), D / 2, z + h / 2), (.06, D, h), st)
        box((x, D / 2, z + h + .03), (w + .1, D, .06), st); goth = (k in (0, 2) and f in (1, 2)) or kind == 'door'; t = .15
        for sx in (-1, 1): box((x + sx * (w / 2 + t / 2 - .01), -.03, z + h / 2), (t, .14, h + .1), st, .015)
        box((x, -.08, z - .07), (w + .5, .3, .13), st, .02); box((x, -.05, z + h + .1), (w + .36, .2, .2), st, .02)
        if goth:  # pointed arch infill
            for sx in (-1, 1):
                ho = .75 if kind != 'door' else .6; pts = [(x + sx * w / 2, z + h)]
                for i in range(9): u = i / 8; pts.append((x + sx * w / 2 * (1 - u ** 1.9), z + h - ho + ho * math.sin(u * math.pi / 2)))
                n = len(pts); obj('arch', [(p, .02, q) for p, q in pts] + [(p, .16, q) for p, q in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], st)
        if kind == 'door':
            box((x, D, z + h / 2), (w, .05, h), sh[0])
            for i in range(5): box((x - w / 2 + w * (i + .5) / 5, D - .04, z + h / 2), (w / 5 - .03, .04, h), sh[2], .01)
            for i in range(3): box((x, -.25 - .28 * i, .42 - .26 * i), (w + .7, .6, .24), st, .03)
            continue
        state = r.random(); box((x, D, z + h / 2), (w, .03, h), gl)
        for sx in (-1, 0, 1): box((x + sx * (w / 2 - .04), D - .05, z + h / 2), (.07, .07, h), fr)
        for j in range(4): box((x, D - .05, z + .04 + (h - .08) * j / 3), (w, .05, .05), fr)
        if r.random() < .5: box((x, D - .018, z + h * .5), (w * .98, .01, h), mat('cur', (.30, .27, .22), .9))
        if f and state < .9:
            hh = h if not goth else h - .3
            for sx in (-1, 1):
                clo = state < .2; sw = w / 2; cx = x + sx * (w / 4 if clo else w / 2 + sw / 2 + .17); cy = .05 if clo else -.09; ms = r.choice(sh); rz = 0 if clo else sx * r.uniform(-.12, .05)
                for e in (-1, 1): box((cx + e * (sw / 2 - .04), cy - .004, z + hh / 2), (.08, .05, hh), ms)
                for e in (0, .5, 1): box((cx, cy, z + .05 + (hh - .1) * e), (sw, .05, .1), ms)
                for j in range(int(hh / .085)): box((cx, cy + .005, z + .05 + j * .085), (sw - .12, .012, .085), ms, rot=(-.6, 0, 0))
        if f and r.random() < .42:
            box((x, -.3, z - .02), (w + .3, .28, .2), mat('pot', (.35, .15, .08))); 
            for i in range(420): q = (x + r.uniform(-.7, .7), -.32 + r.gauss(0, .11), z + .1 + r.gauss(.1, .14) - (.35 * r.random() if r.random() < .35 else 0)); o = obj('l', [(-.05, 0, 0), (0, .01, -.045), (.05, 0, 0), (0, -.02, .06)], [(0, 1, 2, 3)], r.choice([leaf[0]] * 3 + leaf[1:])); o.location = q; o.rotation_euler = [r.uniform(-1.2, 1.2) for _ in range(3)]; o.scale = [r.uniform(.7, 1.6)] * 3
    for z in (4.0, 7.55): box((0, -.05, z), (W, .18, .16), st, .03)
    for i in range(26): box((-W / 2 + W * (i + .5) / 26, -.14, H - .42), (.17, .34, .24), st, .02)
    box((0, -.2, H - .15), (W, .55, .3), st, .03); box((0, -.06, .02), (W, .22, .75), st, .03)
    for px in ([-4.72, 4.3][k % 2],): tube([(px, -.12, z * 14 / 10 + .5) for z in range(10)], .065, mat('pipe', (.16, .12, .09), .5, .3)); [box((px, -.1, z), (.2, .1, .05), iron) for z in (2, 5, 8, 11)]
    if k in (1, 3): tube([(-W / 2, -.1, 7.2), (-1, -.1, 7.0), (2, -.1, 7.1), (W / 2, -.1, 7.25)], .018, iron)
for k in map(int, sys.argv[2:] or range(4)):
    s = reset(28, (.86, .92, 1), 1.05, 1.6, (48, 0, 24)); s.render.film_transparent = False; build(k); c = cam((0, -50, H / 2), (90, 0, 0), H)
    render(f'{OUT}/facade{k}.png', 900, 1260); print('facade', k, flush=True)
