"""Misty panoramic backdrops with alpha. usage: backdrops.py <out> <plants dir> highland|city|jungle"""
from blib import *
OUT, PL = sys.argv[1], sys.argv[2]
def mist(m, col, near, far, top=None):
    nt = m.node_tree; n = nt.nodes; L = nt.links; o = next(x for x in n if x.type == 'OUTPUT_MATERIAL'); s = o.inputs[0].links[0].from_socket
    c = n.new('ShaderNodeCameraData'); r = n.new('ShaderNodeMapRange'); L.new(c.outputs['View Distance'], r.inputs[0]); r.inputs[1].default_value = near; r.inputs[2].default_value = far; r.inputs[4].default_value = .93
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); x = n.new('ShaderNodeMixShader'); L.new(r.outputs[0], x.inputs[0]); L.new(s, x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m
def fb(x, y, s, o=7): return noise.fractal(Vector((x / s, y / s, 3.1)), 1.0, 2.1, o)
def terrain(hf, x0, x1, y0, y1, n, m): 
    nx, ny = n; v = [(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    return obj('t', [(x, y, hf(x, y)) for x, y in v], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], m, True)
def tree(col, kind):
    m = mat('tr', col, .9, var=.4); r = random.Random(1); v, f = [], []
    for k in range(7 if kind else 5):
        if kind: c = Vector((r.gauss(0, .3), r.gauss(0, .3), r.uniform(.3, .9))); R_ = .42; pr = [(R_ * math.sin(a * math.pi / 5), -R_ * math.cos(a * math.pi / 5)) for a in range(6)]
        else: c = Vector((0, 0, k * .2)); R_ = .32 * (1 - k * .17); pr = [(R_, 0), (.01, .42)]
        for j, (q, z) in enumerate(pr):
            for i in range(8): a = i * math.pi / 4; qq = q * r.uniform(.75, 1.25); v.append((c.x + qq * math.cos(a), c.y + qq * math.sin(a), c.z + z))
        b = len(v) - 8 * len(pr)
        for j in range(len(pr) - 1): f += [(b + j * 8 + i, b + j * 8 + (i + 1) % 8, b + j * 8 + 8 + (i + 1) % 8, b + j * 8 + 8 + i) for i in range(8)]
    o = obj('tr', v, f, m); me = o.data; bpy.data.objects.remove(o); return me, m
which = sys.argv[3]; r = random.Random(4)
if which == 'highland':
    F = (.53, .58, .62); s = reset(40, (.8, .88, 1), 1, 2.2, (55, 0, 60)); g = mist(mat('g', (.14, .17, .06), .95, tex='grass', scale=90, tint=(.8, .85, .7)), F, 300, 3400)
    def hf(x, y): 
        ridge = 250 * max(0, (y - 900) / 2100) ** 1.1 * (1 + .9 * fb(x, y, 900)); base = 18 * fb(x, y, 260) + 60 * abs(x / 900) ** 1.2 * (1 + .5 * fb(x, y, 400)); hill = 92 * math.exp(-((x - 30) / 210) ** 2 - ((y - 820) / 190) ** 2); return ridge + base + hill + 10 * fb(x + 50, y, 70) - 14
    terrain(hf, -2300, 2300, 260, 3300, (340, 230), g); me, tm = tree((.035, .06, .028), 0); mist(tm, F, 300, 3400); me2, tm2 = tree((.07, .09, .03), 1); mist(tm2, F, 300, 3400)
    for i in range(7000):
        y = 300 + 1500 * r.random() ** 1.5; x = r.uniform(-1, 1) * (250 + y * .75)
        if fb(x, y, 170, 3) > .02 and math.hypot(x - 30, y - 820) > 60: h = r.uniform(9, 19); inst(me if r.random() < .6 else me2, Matrix.Translation((x, y, hf(x, y) - 1)) @ Matrix.Diagonal((h, h, h * r.uniform(.9, 1.3), 1)))
    st = mist(mat('st', rough=.9, tex='wall', scale=14, tint=(1.0, .95, .85)), F, 200, 3400); rf = mist(mat('rf', (.07, .08, .10), .7), F, 200, 3400); wi = mat('wi', (0, 0, 0), emit=(1, .62, .22, 2.2)); z0 = hf(30, 820) - 6
    def tower(x, y, rad, h, cone=1.5):
        lathe((30 + x, 820 + y, z0), [(rad * 1.08, 0), (rad, h * .2), (rad, h * .9), (rad * 1.2, h * .93), (rad * 1.2, h)], st, 14); lathe((30 + x, 820 + y, z0 + h), [(rad * 1.34, 0), (rad * .55, rad * cone * 1.2), (.05, rad * cone * 2.7)], rf, 14)
        for k in range(4): a = -1.57 + r.uniform(-.8, .8); box((30 + x + rad * 1.01 * math.cos(a), 820 + y + rad * 1.01 * math.sin(a), z0 + h * r.uniform(.35, .85)), (.9, .9, 2.4), wi)
    tower(0, 0, 9, 78); tower(-20, 4, 6, 56); tower(19, 6, 6.5, 62); tower(-38, -4, 7, 38); tower(40, -2, 7.5, 42); tower(-9, -14, 4, 50, 1.9); tower(11, -12, 3.6, 46, 2); tower(-60, 4, 6, 26); tower(64, 6, 5.5, 28); tower(29, 16, 4, 70, 2.1)
    for x, w, h in ((0, 52, 34), (-38, 42, 22), (42, 46, 22)):
        box((30 + x, 826, z0 + h / 2), (w, 18, h), st); obj('gab', [(30 + x + a * w / 2, 826 + b * 10, z0 + h + c * 13) for a in (-1, 1) for b, c in ((-1, 0), (1, 0), (0, 1))], [(0, 2, 5, 3), (1, 4, 5, 2), (0, 1, 2), (3, 5, 4)], rf)
        for k in range(int(w / 5)): box((30 + x - w / 2 + 3 + k * 5, 816.8, z0 + h * r.uniform(.35, .75)), (1, .5, 2.6), wi)
    cam((0, 0, 26), (90.5, 0, 0), lens=18)
elif which == 'city':
    F = (.66, .71, .73); s = reset(40, (.9, .95, 1), 1.1, .9, (45, 0, 30)); fm = []
    for k in range(4):
        m = mat(f'f{k}', rough=.9); nt = m.node_tree; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath(f'{PL}/../fa/facade{k}.png')); nt.links.new(im.outputs[0], next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']); fm.append(mist(m, F, 60, 800))
    rf = mist(mat('rf', (.3, .15, .09), .9, tex='roof', scale=7), F, 60, 800); br = mist(mat('br', rough=.9, tex='brick', scale=5), F, 60, 800); wh = mist(mat('wh', (.6, .58, .54), .8), F, 60, 800); gr = mist(mat('gn', (.16, .26, .22), .6), F, 60, 800)
    def house(x, y, n, h, k):
        w = 10 * n; d = 14; o = obj('h', [(x - w / 2, y, 0), (x + w / 2, y, 0), (x + w / 2, y, h), (x - w / 2, y, h), (x - w / 2, y + d, 0), (x - w / 2, y + d, h), (x + w / 2, y + d, 0), (x + w / 2, y + d, h)], [(0, 1, 2, 3), (4, 0, 3, 5), (1, 6, 7, 2)], fm[k]); uv = o.data.uv_layers.new()
        for i, c in enumerate([(0, 0), (n, 0), (n, 1), (0, 1), (0, 0), (1.4, 0), (1.4, 1), (0, 1), (0, 0), (1.4, 0), (1.4, 1), (0, 1)]): uv.data[i].uv = c
        e = .7; obj('r', [(x - w / 2 - e, y - e, h), (x + w / 2 + e, y - e, h), (x + w / 2 + e, y + d + e, h), (x - w / 2 - e, y + d + e, h), (x - w / 2 + 3, y + d / 2, h + 3.2), (x + w / 2 - 3, y + d / 2, h + 3.2)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], rf)
        for j in range(n * 2): box((x + r.uniform(-.4, .4) * w, y + r.uniform(3, 11), h + 2.8), (.9, .9, 2.6), br)
    for row in range(13):
        y = 120 + row * 45; x = -(y * 1.35 + 60)
        while x < y * 1.35 + 60: n = r.choice((1, 1, 2, 2, 3)); house(x + n * 5, y + r.uniform(-9, 9), n, r.uniform(11, 17) + row * .35, r.randrange(4)); x += n * 10 + r.choice((0, 0, 0, .5, 4))
    def camp(x, y, h, w=9):
        box((x, y, h / 2), (w, w, h), br); [box((x + i * w * .3, y - w / 2, h / 2), (w * .12, .6, h), br) for i in (-1.5, -.5, .5, 1.5)]; box((x, y, h + .5), (w * 1.15, w * 1.15, 1.4), wh); [box((x + i * w * .22, y - j * w * .4, h + 4.5), (w * .09, w * .09, 7), wh) for i in (-2, -1, 0, 1, 2) for j in (-1, 1)]; box((x, y, h + 4.5), (w * .7, w * .7, 7), br)
        box((x, y, h + 8.6), (w * 1.15, w * 1.15, 1.2), wh); box((x, y, h + 11), (w * .9, w * .9, 4), br); obj('p', [(x + a * w * .5, y + b * w * .5, h + 13) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x, y, h + 27)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], gr)
    def dome(x, y, R_, z): lathe((x, y, 0), [(R_ * 1.02, 0), (R_ * 1.02, z), (R_ * 1.12, z), (R_ * 1.12, z + 1.5), (R_, z + 1.5)], wh, 24); lathe((x, y, z + 1.5), [(R_ * math.cos(a * math.pi / 20), R_ * 1.15 * math.sin(a * math.pi / 20)) for a in range(10)], gr, 24); lathe((x, y, z + R_ * 1.15), [(R_ * .2, 0), (R_ * .2, R_ * .4), (R_ * .24, R_ * .4), (.02, R_ * .75)], wh, 12)
    camp(-46, 330, 66, 12); camp(150, 470, 48); camp(-250, 430, 50); camp(300, 380, 40, 7); dome(95, 390, 15, 26); dome(128, 405, 9, 22); dome(-170, 480, 14, 26); cam((0, 0, 34), (90, 0, 0), lens=18)
else:
    F = (.44, .50, .50); s = reset(40, (.8, .9, 1), .9, 1, (50, 0, 40)); g = mist(mat('g', (.03, .05, .02), .95), F, 120, 1700)
    def hf(x, y): v = max(0, (y - 250) / 1500); k = .5 + .5 * math.sin(x / 190 + 1.3 * fb(x, y, 500)); return 430 * v * (.25 + 1.1 * k ** 2.2) * (1 + .4 * fb(x, y, 260)) + 30 * abs(x / 300) ** 1.3 + 9 * fb(x, y, 60) - 5
    terrain(hf, -1700, 1700, 130, 1800, (300, 200), g); me, tm = tree((.035, .065, .022), 1); mist(tm, F, 120, 1700)
    for i in range(26000):
        y = 140 + 1500 * r.random() ** 1.6; x = r.uniform(-1, 1) * (160 + y * 1.1); h = r.uniform(11, 24) * (1 + .5 * (r.random() < .06)); inst(me, Matrix.Translation((x, y, hf(x, y) - 3)) @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Diagonal((h * .8, h * .8, h, 1)))
    cam((0, 0, 20), (91, 0, 0), lens=18)
s.camera.data.shift_y = .16; render(f'{OUT}/bd_{which}.png', 2048, 1024); print(which, flush=True)
