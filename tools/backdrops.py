"""Hazy panoramic backdrops with alpha. usage: backdrops.py <out> <plants dir> ain|tunis|carthage|sidi|eljem|djerba|sahara"""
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
if which == 'ain':  # Kroumirie: cork-oak mountains, villages with red tile roofs
    F = (.55, .67, .76); s = reset(40, (.75, .88, 1), .9, 2.6, (52, 0, 50)); g = mist(mat('g', (.14, .17, .06), .95, tex='grass', scale=90, tint=(.9, .95, .6)), F, 300, 3600)
    def hf(x, y):
        ridge = 330 * max(0, (y - 800) / 2200) ** .9 * (1 + .7 * fb(x, y, 800)); base = 20 * fb(x, y, 260) + 70 * abs(x / 900) ** 1.2 * (1 + .5 * fb(x, y, 400)); hill = 95 * math.exp(-((x + 90) / 300) ** 2 - ((y - 900) / 220) ** 2); return ridge + base + hill + 9 * fb(x + 50, y, 70) - 14
    terrain(hf, -2300, 2300, 260, 3300, (340, 230), g); me, tm = tree((.045, .085, .025), 1); mist(tm, F, 300, 3600); me2, tm2 = tree((.085, .12, .03), 1); mist(tm2, F, 300, 3600)
    for i in range(17000):
        y = 300 + 2000 * r.random() ** 1.5; x = r.uniform(-1, 1) * (250 + y * .75)
        if math.hypot((x + 90) / 1.9, y - 850) > 75 or r.random() < .25: h = r.uniform(11, 22); inst(me if r.random() < .6 else me2, Matrix.Translation((x, y, hf(x, y) - 2)) @ Matrix.Diagonal((h, h, h * r.uniform(.8, 1.1), 1)))
    wl = mist(mat('wl', (.84, .81, .74), .9), F, 300, 4600); rf = mist(mat('rf', (.42, .11, .045), .85), F, 300, 4600); dk = mist(mat('dk', (.05, .07, .09), .5), F, 300, 4600)
    for i in range(190):
        x, y = r.gauss(-90, 110), r.gauss(840, 60); z = hf(x, y); w, d, h = r.uniform(10, 18), r.uniform(9, 12), r.uniform(6, 11); box((x, y, z + h / 2 - 2), (w, d, h + 4), wl); e = .9; obj('r', [(x + a * (w / 2 + e), y + b_ * (d / 2 + e), z + h + c_) for a in (-1, 1) for b_, c_ in ((-1, 0), (1, 0), (0, d * .42))], [(0, 2, 5, 3), (1, 4, 5, 2), (0, 1, 2), (3, 5, 4)], rf); [box((x + w * q, y - d / 2 - .05, z + h * .5), (1.2, .2, 1.9), dk) for q in (-.3, 0, .3)]
    cam((0, 0, 26), (90.5, 0, 0), lens=18)
elif which == 'eljem':  # the olive plain of the Sahel, far hills and the sea haze
    F = (.72, .75, .74); s = reset(40, (.72, .85, 1), .75, 2.8, (50, 0, 60)); g = mist(mat('g', rough=.95, tex='sand', scale=70, tint=(.92, .80, .62)), F, 250, 3600); far = mist(mat('far', (.20, .19, .16), .95), F, 800, 5200)
    def hf(x, y): return 7 * fb(x, y, 400) + 2 * fb(x, y, 80) + 26 * max(0, (y - 900) / 1800) + .010 * max(0, abs(x) - 250) - 12
    terrain(hf, -3000, 3000, 130, 2900, (260, 160), g); terrain(lambda x, y: (150 + 190 * fb(x, 0, 1100) + 60 * fb(x, 5, 260)) * math.exp(-((y - 4300) / 500) ** 2) + 8, -5200, 5200, 3700, 4600, (460, 20), far)
    me, tm = tree((.10, .125, .065), 1); mist(tm, F, 250, 3600)
    for j in range(105):
        y = 210 + j * 15 * (1 + j / 90)
        for i in range(-62, 63):
            x = i * 15 * (1 + j / 110) + r.uniform(-2, 2)
            if fb(x, y, 330, 2) > -.16: h = r.uniform(5.5, 8); inst(me, Matrix.Translation((x, y + r.uniform(-2, 2), hf(x, y) - .8)) @ Matrix.Diagonal((h * 1.1, h * 1.1, h, 1)))
    wl = mist(mat('wl', (.80, .75, .64), .9), F, 250, 4300)
    for cx, cy, n in ((-420, 1100, 70), (560, 1350, 60)):
        for i in range(n): x, y = cx + r.gauss(0, 110), cy + r.gauss(0, 40); h = r.uniform(5, 10); box((x, y, hf(x, y) + h / 2), (r.uniform(10, 18), 12, h), wl)
        box((cx, cy, hf(cx, cy) + 18), (7, 7, 36), wl)
    cam((0, 0, 30), (90, 0, 0), lens=18)
elif which == 'tunis':  # white terraces to the horizon, minarets, the two horns of Boukornine
    F = (.62, .72, .80); s = reset(40, (.72, .86, 1), .75, 2.5, (50, 0, 42)); wl = mist(mat('wl', (.82, .79, .72), .9, var=.10), F, 200, 2600); bl = mist(mat('bl', (.03, .15, .30), .5), F, 200, 2600); oc = mist(mat('oc', (.58, .42, .24), .9), F, 200, 2800); gn = mist(mat('gn', (.05, .26, .16), .4), F, 200, 2800); far = mist(mat('far', (.13, .17, .19), .95), F, 800, 5600); gd = mist(mat('gd', (.5, .46, .40), .9), F, 200, 2600)
    terrain(lambda x, y: -1, -4000, 4000, 100, 4600, (4, 4), gd)
    def mt(x, y): q = (x - 300) / 1.0; return max(-5, 560 * math.exp(-(q / 400) ** 2) + 510 * math.exp(-((q - 780) / 370) ** 2) + 200 * math.exp(-((q - 350) / 1700) ** 2) + 120 * fb(x, y, 500) * math.exp(-((q - 350) / 1500) ** 2) - 24) * math.exp(-((y - 5200) / 700) ** 2) - 2
    terrain(mt, -3000, 3600, 4200, 6000, (420, 50), far)
    def hz(x, y): return 30 * math.exp(-((x + 260) / 300) ** 2 - ((y - 900) / 330) ** 2)
    for i in range(5200):
        y = 150 + 1700 * r.random() ** 1.4; x = r.uniform(-1, 1) * (160 + y * 1.15); w, d, h = r.uniform(9, 22), r.uniform(9, 18), r.uniform(5, 11); z = hz(x, y); box((x, y, z + h / 2 - 3), (w, d, h + 6), wl); q = r.random()
        if q < .25: box((x + r.uniform(-3, 3), y, z + h + 1.2), (w * .35, d * .4, 2.6), wl)
        elif q < .31: lathe((x, y, z + h), [(4 * math.cos(a * math.pi / 14), 4 * math.sin(a * math.pi / 14)) for a in range(8)], wl if r.random() < .7 else gn, 14)
        if y < 600: [box((x + w * b_, y - d / 2 - .05, z + h * .6), (1.1, .2, 1.7), bl) for b_ in (-.3, 0, .3) if r.random() < .6]
    def min_(x, y, h, w=7, m=wl): z = hz(x, y); box((x, y, z + h / 2), (w, w, h), m); box((x, y, z + h + .6), (w * 1.15, w * 1.15, 1.4), wl); box((x, y, z + h + 5), (w * .5, w * .5, 9), m); lathe((x, y, z + h + 9.5), [(w * .36, 0), (.05, 5)], gn, 4); [box((x + e * w * .22, y - w / 2 - .1, z + h * .84), (w * .16, .2, h * .1), bl) for e in (-1, 0, 1)]
    min_(-150, 520, 46, 10, oc); min_(210, 700, 38, 8, oc); min_(70, 950, 40); min_(-420, 820, 42); min_(480, 560, 30, 6)
    for x, y in ((-300, 620), (330, 900)): z = hz(x, y); lathe((x, y, z), [(3.4, 0), (3.4, 32), (4.6, 33), (4.6, 35), (2.6, 35), (2.6, 42), (.05, 50)], wl, 8)
    cam((0, 0, 32), (90, 0, 0), lens=18)
elif which == 'carthage':  # gulf of Tunis, Boukornine, Byrsa hill with its white cathedral
    F = (.60, .74, .85); s = reset(40, (.7, .85, 1), .75, 2.6, (48, 0, 40)); wl = mist(mat('wl', (.84, .82, .77), .9), F, 300, 4600); ro = mist(mat('ro', (.45, .16, .08), .9), F, 300, 4600); bl = mist(mat('bl', (.03, .12, .25), .5), F, 300, 4600); g = mist(mat('g', (.17, .19, .075), .95, tex='grass', scale=60, tint=(1.0, .95, .7)), F, 250, 4300); far = mist(mat('far', (.13, .17, .19), .95), F, 800, 5600); sea = mist(mat('sea', (.014, .14, .24), .25), F, 500, 4600); me, tm = tree((.04, .07, .028), 1); mist(tm, F, 300, 4800); me2, tm2 = tree((.022, .045, .022), 0); mist(tm2, F, 300, 4800)
    obj('sea', [(-6000, 100, 0), (6000, 100, 0), (6000, 9000, 0), (-6000, 9000, 0)], [(0, 1, 2, 3)], sea)
    def mt(x, y): q = x - 950; return max(-5, 640 * math.exp(-(q / 420) ** 2) + 590 * math.exp(-((q - 820) / 380) ** 2) + 210 * math.exp(-((q - 350) / 1500) ** 2) + 120 * fb(x, y, 500) * math.exp(-((q - 350) / 1500) ** 2) - 24) * math.exp(-((y - 5200) / 700) ** 2) - 2
    terrain(mt, -2600, 4200, 4200, 6000, (420, 50), far)
    def hl(x, y): return 74 * math.exp(-((x + 420) / 330) ** 2 - ((y - 900) / 260) ** 2) * (1 + .12 * fb(x, y, 130)) + 14 * math.exp(-((x + 700) / 700) ** 4 - ((y - 900) / 420) ** 4) + 2 * fb(x, y, 40) - 7
    terrain(hl, -1900, 300, 400, 1700, (260, 180), g)
    for i in range(1700):
        x, y = r.gauss(-560, 380), r.gauss(880, 210); z = hl(x, y)
        if z > 3 and math.hypot(x + 420, y - 880) > 60: h = r.uniform(6, 13); inst(me if r.random() < .6 else me2, Matrix.Translation((x, y, z - 1)) @ Matrix.Scale(h, 4))
    for i in range(230):
        x, y = r.gauss(-520, 300), r.gauss(800, 130); z = hl(x, y)
        if z < 5 or math.hypot(x + 420, y - 880) < 60: continue
        w, h = r.uniform(11, 22), r.uniform(6, 10); box((x, y, z + h / 2 - 2), (w, 13, h + 4), wl); [box((x + w * q, y - 6.6, z + h * .55), (1.5, .2, 2.2), bl) for q in (-.3, 0, .3)]
        if r.random() < .4: box((x, y, z + h + .4), (w + 1, 14, .8), ro)
    x, y = -420, 880; z = hl(x, y) - 2  # Saint Louis cathedral
    box((x, y + 14, z + 12), (34, 44, 26), wl); [(box((x + e * 15, y - 8, z + 18), (11, 11, 38), wl), box((x + e * 15, y - 8, z + 38), (12.5, 12.5, 1.5), wl), [box((x + e * 15 + a * 4, y - 8 + b * 4, z + 40.5), (2.4, 2.4, 4), wl) for a in (-1, 1) for b in (-1, 1)], [box((x + e * 15 + a, y - 13.6, z + 29), (1.8, .3, 7), bl) for a in (-2, 2)]) for e in (-1, 1)]; lathe((x, y + 24, z + 25), [(9, 0), (9, 7)] + [(9 * math.cos(a * math.pi / 16), 7 + 10 * math.sin(a * math.pi / 16)) for a in range(9)], wl, 20); lathe((x, y - 7.6, z + 24), [(.1, 0), (4, 0), (4.6, .01)], bl, 20).rotation_euler = (math.pi / 2, 0, 0)
    for i in range(14): x, y = r.uniform(0, 1700), r.uniform(700, 2600); obj('sail', [(x, y, 1), (x + 9, y, 1), (x + 1, y, 19)], [(0, 1, 2)], wl); box((x + 3, y, 1), (14, 3, 2), bl)
    cam((0, 0, 30), (90, 0, 0), lens=18)
elif which == 'sidi':
    F = (.60, .73, .84); s = reset(40, (.7, .85, 1), .75, 2.6, (48, 0, 40)); wl = mist(mat('wl', (.84, .82, .77), .9), F, 300, 5200); bl = mist(mat('bl', (.03, .15, .46), .5), F, 300, 5200); g = mist(mat('g', (.17, .19, .075), .95, tex='grass', scale=60, tint=(1.0, .95, .7)), F, 250, 4300); far = mist(mat('far', (.13, .17, .19), .95), F, 800, 5600); sea = mist(mat('sea', (.018, .15, .24), .25), F, 500, 4600); me, tm = tree((.05, .085, .03), 1); mist(tm, F, 300, 5200); me2, tm2 = tree((.035, .065, .028), 0); mist(tm2, F, 300, 5200)
    obj('sea', [(-6000, 100, 0), (6000, 100, 0), (6000, 9000, 0), (-6000, 9000, 0)], [(0, 1, 2, 3)], sea)
    def mt(x, y): q = (x - 700) / 1.0; return max(-5, 640 * math.exp(-(q / 420) ** 2) + 590 * math.exp(-((q - 820) / 380) ** 2) + 210 * math.exp(-((q - 350) / 1500) ** 2) + 120 * fb(x, y, 500) * math.exp(-((q - 350) / 1500) ** 2) - 24) * math.exp(-((y - 5200) / 700) ** 2) - 2   # Boukornine, the two-horned mountain
    terrain(mt, -2600, 4200, 4200, 6000, (420, 50), far)
    def hl(x, y): q = math.exp(-((x + 520) / 420) ** 2 - ((y - 900) / 330) ** 2); return 205 * q ** .8 * (1 + .16 * fb(x, y, 130)) + 3 * fb(x, y, 40) - 9
    terrain(hl, -1500, 400, 420, 1700, (260, 180), g)
    for i in range(2600):
        x, y = r.gauss(-520, 330), r.gauss(880, 200); z = hl(x, y)
        if z > 4: h = r.uniform(6, 13); inst(me if r.random() < .8 else me2, Matrix.Translation((x, y, z - 1)) @ Matrix.Scale(h, 4))
    def cube(x, y, z, a, b, h): box((x, y, z + h / 2 - 3), (a, b, h + 6), wl); box((x, y, z + h + .25), (a + .5, b + .5, .5), wl); [box((x + a * (j - .5) * .8, y - b / 2 - .05, z + h * q), (1.3, .2, 1.9), bl) for j in (.15, .5, .85) for q in (.3, .72) if r.random() < .7]
    for i in range(420):
        x, y = r.gauss(-500, 165), r.gauss(800, 110); z = hl(x, y)
        if z > 25: cube(x, y, z, r.uniform(9, 19), r.uniform(9, 16), r.uniform(6, 12)); 
        if z > 25 and r.random() < .13: lathe((x, y, z + 11), [(5.2 * math.cos(a * math.pi / 16), 5 * math.sin(a * math.pi / 16)) for a in range(9)], wl, 18)
    x, y = -480, 790; z = hl(x, y); box((x, y, z + 20), (9, 9, 44), wl); box((x, y, z + 42.5), (11, 11, 1.5), wl); box((x, y, z + 48), (5, 5, 11), wl); lathe((x, y, z + 53.5), [(3.6, 0), (.05, 6)], mist(mat('gt', (.05, .26, .16), .4), F, 300, 5200), 4); [box((x + q * 2.4, y - 4.6, z + 34), (1.6, .3, 6), bl) for q in (-1, 0, 1)]
    for i in range(16): x, y = r.uniform(-250, 1500), r.uniform(700, 2600); obj('sail', [(x, y, 1), (x + 9, y, 1), (x + 1, y, 19)], [(0, 1, 2)], wl); box((x + 3, y, 1), (14, 3, 2), bl)
    cam((0, 0, 30), (90, 0, 0), lens=18)
elif which == 'djerba':  # open sea, a low palm shore and a small white mosque
    F = (.58, .76, .86); s = reset(40, (.7, .85, 1), .7, 2.8, (52, 0, 40)); wl = mist(mat('wl', (.84, .82, .77), .9), F, 300, 3800); sea = mist(mat('sea', (.016, .22, .27), .25), F, 400, 4200); g = mist(mat('g', rough=.95, tex='sand', scale=40, tint=(1.0, .97, .9)), F, 250, 3600); bl = mist(mat('bl', (.03, .15, .46), .5), F, 300, 3800); fm = mist(mat('pf', (.07, .11, .04), .8), F, 250, 3600); tk = mist(mat('tk', (.12, .08, .05), .9), F, 250, 3600)
    obj('sea', [(-6000, 100, 0), (6000, 100, 0), (6000, 9000, 0), (-6000, 9000, 0)], [(0, 1, 2, 3)], sea)
    def hf(x, y): return 9 * math.exp(-((x + 820) / 620) ** 4 - ((y - 900) / 190) ** 2) * (1 + .5 * fb(x, y, 120)) - 1.5
    terrain(hf, -1900, 200, 600, 1300, (220, 90), g)
    for i in range(330):
        x, y = r.uniform(-1450, -190), r.gauss(880, 70); z = hf(x, y)
        if z < 1: continue
        h = r.uniform(9, 17); tube([(x, y, z - 2), (x + .5, y, z + h)], .35, tk, 5)
        for k in range(11): a = k * 2.4; q = [(x + .5 + math.cos(a) * u * 4.2, y + math.sin(a) * u * 4.2, z + h + 2.2 * u - 4.6 * u * u) for u in (0, .33, .66, 1)]; obj('fr', [(p[0], p[1], p[2] + e * .5 * (1 - i / 4)) for i, p in enumerate(q) for e in (-1, 1)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], fm)
    def dome(x, y, z, R_): lathe((x, y, z), [(R_ * math.cos(a * math.pi / 16), R_ * math.sin(a * math.pi / 16)) for a in range(9)], wl, 20)
    for i in range(42):
        x, y = r.uniform(-1250, -260), r.gauss(850, 30); z = hf(x, y); w, h = r.uniform(9, 17), r.uniform(5, 8); box((x, y, z + h / 2), (w, 11, h + 3), wl); [box((x + w * q, y - 5.6, z + h * .5), (1.3, .2, 2), bl) for q in (-.3, .3)]
        if r.random() < .5: dome(x, y, z + h + 1.3, 4)
    box((-420, 800, 9), (26, 20, 18), wl); dome(-424, 800, 18, 8); lathe((-402, 796, 0), [(4.4, 0), (3.6, 32), (4.4, 32), (4.4, 34), (2.4, 34), (2.4, 41), (.05, 47)], wl, 16)
    for i in range(18): x, y = r.uniform(-100, 1700), r.uniform(600, 2600); obj('sail', [(x, y, 1), (x + 9, y, 1), (x + 1, y, 19)], [(0, 1, 2)], wl); box((x + 3, y, 1), (14, 3, 2), bl)
    cam((0, 0, 30), (90, 0, 0), lens=18)
elif which == 'sahara':
    F = (.83, .66, .47); s = reset(40, (.75, .85, 1), .7, 3.0, (62, 0, 70)); g = mist(mat('g', rough=.95, tex='sand', scale=40, tint=(1.0, .93, .85)), F, 250, 3800); rk = mist(mat('rk', rough=.95, tex='sandstone', scale=90, tint=(.95, .80, .66)), F, 400, 4300)
    def rid(x, y, s_): v = noise.noise(Vector((x / s_, y / s_ * .75, 2.2))); return (1 - min(1, abs(v) * 2.1)) ** 1.5
    def hf(x, y): d = min(1, max(0, (y - 120) / 500)); return d * (62 * rid(x + 30 * fb(x, y, 200, 3), y, 330) + 20 * rid(x + 90, y + 40, 120)) * (.75 + .5 * y / 2000) + .25 * abs(x) ** .8 - 22
    terrain(hf, -2100, 2100, 130, 2100, (520, 300), g)
    def mt(x, y): return max(0, (y - 2500) / 900) * (210 + 150 * fb(x, 0, 800)) * (1 + .25 * abs(noise.noise(Vector((x / 90, y / 300, 0))))) - 20
    terrain(lambda x, y: min(mt(x, y), 300 + 30 * fb(x, 7, 300)), -4200, 4200, 2400, 3500, (420, 60), rk)
    wl = mist(mat('wl', rough=.95, tex='sandstone', scale=12, tint=(1.0, .85, .68)), F, 250, 3800); dk = mist(mat('dk', (.05, .03, .02), .9), F, 250, 3800)  # ksar: stacked ghorfas
    for lx, ly, N_ in ((-330, 760, 20), (420, 980, 14)):
        for i in range(N_):
            for j in range(r.choice((2, 3, 3, 4))): x = lx + i * 7.2; z = hf(lx + N_ * 3.6, ly) + 3 + j * 6.5; box((x, ly + 5, z + 1.6), (7.1, 10, 6.6), wl); o = lathe((x, ly, z + 4.9), [(3.5, 0), (3.5, 10)], wl, 16); o.rotation_euler = (-math.pi / 2, 0, 0); box((x, ly - .2, z + 1.6), (2.0, .4, 3.4), dk)
    fm = mist(mat('pf', (.09, .12, .04), .8), F, 250, 3800); tk = mist(mat('tk', (.12, .08, .05), .9), F, 250, 3800)
    for i in range(230):
        c = r.choice(((-250, 700), (-200, 690), (480, 930), (90, 560))); x, y = c[0] + r.gauss(0, 60), c[1] + r.gauss(0, 22); z = hf(x, y); h = r.uniform(9, 17); tube([(x, y, z - 2), (x + .5, y, z + h)], .35, tk, 5)
        for k in range(13): a = k * 2.4; q = [(x + .5 + math.cos(a) * u * 4.2, y + math.sin(a) * u * 4.2, z + h + 2.2 * u - 4.6 * u * u) for u in (0, .33, .66, 1)]; obj('fr', [(p[0], p[1], p[2] + e * .5 * (1 - i / 4)) for i, p in enumerate(q) for e in (-1, 1)] , [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], fm)
    cam((0, 0, 34), (90, 0, 0), lens=18)
s.camera.data.shift_y = .16; render(f'{OUT}/bd_{which}.png', 2048, 1024); print(which, flush=True)
