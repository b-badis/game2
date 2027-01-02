"""Smooth sculpting with distance fields: bodies made of tapered limbs and ellipsoids that melt into each other, with exact normals,
a surface kind for the shader (1 fur, 2 cloth), eyes with iris and lids, hands and paws. Needs numpy, scipy and scikit-image."""
from meshlib import *
from skimage.measure import marching_cubes
def q3(e): return np.array(Euler(e).to_matrix())
def E_(c, r, col, e=(0, 0, 0), k=.03): return ('e', np.array(c, float), np.array(r, float), q3(e), col, k)
def L_(a, b, ra, rb, col, k=.03): return ('l', np.array(a, float), np.array(b, float), ra, rb, col, k)
def limb(pts, rs, col, k=.03): return [L_(pts[i], pts[i + 1], rs[i], rs[i + 1], col, k) for i in range(len(pts) - 1)]
def cutE(c, r, e=(0, 0, 0), k=.015, col=None): return ('x', np.array(c, float), np.array(r, float), q3(e), col, k)
def curve(pts, n):
    """smooth line through points"""
    p = [np.array(q, float) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; o = []
    for i in range(n + 1):
        u = i / n * (len(p) - 3); j = min(int(u), len(p) - 4); t = u - j; a, b, c, d = p[j:j + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o
def dist1(q, p):
    if q[0] in 'ex': v = (p - q[1]) @ q[3]; a = np.linalg.norm(v / q[2], axis=-1); b = np.linalg.norm(v / q[2] ** 2, axis=-1); return a * (a - 1) / np.maximum(b, 1e-6)
    a, b, ra, rb = q[1:5]; ab = b - a; t = np.clip(((p - a) @ ab) / max(1e-9, ab @ ab), 0, 1); return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
def field(pr, p):
    d = np.full(p.shape[:-1], 9.)
    for q in pr:
        e = dist1(q, p); k = q[-1]
        if q[0] == 'x': h = np.maximum(k - np.abs(-e - d), 0) / k; d = np.maximum(d, -e) + h * h * k / 4
        else: h = np.maximum(k - np.abs(e - d), 0) / k; d = np.minimum(d, e) - h * h * k / 4
    return d
TRI = [1.0] # more or fewer triangles for every sculpted part
def sculpt(name, pr, vox=.012, tris=6000, paint=None, gloss=.10, kind=1, mix=.02, var=.10, dist=.35, pivot=(0, 0, 0), bump=None, clip=None):
    lo = np.min([np.minimum(q[1], q[2]) - max(q[3], q[4]) if q[0] == 'l' else q[1] - q[2].max() for q in pr if q[0] != 'x'], 0) - .04; hi = np.max([np.maximum(q[1], q[2]) + max(q[3], q[4]) if q[0] == 'l' else q[1] + q[2].max() for q in pr if q[0] != 'x'], 0) + .04
    n = np.ceil((hi - lo) / vox).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + vox * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).astype(np.float32); f = np.concatenate([field(pr, s) for s in np.array_split(g, max(1, n[0] // 24))], 0)
    if bump: f = f + bump(g)
    F = lambda p: (lambda a: np.maximum(a, clip(p)) if clip else a)(field(pr, p) + (bump(p) if bump else 0))
    if clip: f = np.maximum(f, clip(g))
    v, t, _, _ = marching_cubes(f, 0); v = lo + v * vox; o = obj(name, [tuple(a) for a in v], [tuple(int(i) for i in a) for a in t]); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris * TRI[0] / len(t)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles()
    v = np.array([a.co[:] for a in me.vertices]); t = np.array([a.vertices[:] for a in me.loop_triangles]); h = vox * .6; N = np.stack([(lambda e: F(v + e) - F(v - e))(np.eye(3)[i] * h) for i in range(3)], -1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; flip = np.sum(np.cross(b - a, c - a) * N[t].sum(1), 1) < 0; t[flip] = t[flip][:, ::-1]
    cs = [q for q in pr if q[-2] is not None and not isinstance(q[-2], np.ndarray)]; W_ = np.stack([np.abs(dist1(q, v)) if q[0] == 'x' else dist1(q, v) for q in cs], -1); W_ = np.exp(-(W_ - W_.min(1, keepdims=True)) / (mix * .35)); W_ /= W_.sum(1, keepdims=True); C = W_ @ np.array([q[-2][:3] for q in cs])
    out = []
    kd = []
    for p, n_, c in zip(v, N, C):
        p, n_ = Vector(p), Vector(n_); x = 1 + var * (noise.noise(p * 14) + .6 * noise.noise(Vector((p.x * 46, p.y * 46, p.z * 17)))); c = tuple(x * a for a in c); g_, kk = gloss, kind
        if paint:
            r = paint(p, n_, c)
            if len(r) == 5: c, g_, kk = r[:3], r[3], r[4]
            else: c = r
        out.append((*c, g_)); kd.append(kk)
    P[name] = [[Vector(a) for a in v], [Vector(a) for a in N], out, [int(i) for i in t.ravel()], Vector(pivot), dist]; KINDS[name] = kd; bpy.data.objects.remove(o); return name
EYES, SIDE = [], SIDES
def join(name, parts, pivot=None):
    """several parts → one; the vertex count of each part and the eyes are kept for rig.py"""
    SIDE[name] = dict(parts=[[k, len(P[k][0])] for k in parts], eyes=EYES[:]); EYES.clear()
    V, N, C, I, K_ = [], [], [], [], []; d = pv = None
    for k in parts: a = P.pop(k); b = len(V); V += a[0]; N += a[1]; C += a[2]; I += [i + b for i in a[3]]; K_ += KINDS.pop(k, [0] * len(a[0])); pv = pv or a[4]; d = d or a[5]
    P[name] = [V, N, C, I, Vector(pivot) if pivot else pv, d]; KINDS[name] = K_
def cap(a0, a1, r, m, seg=18, n=4): return lathe((0, 0, 0), [(max(.0001, r * math.sin(a0 + (a1 - a0) * i / n)), r * math.cos(a0 + (a1 - a0) * i / n)) for i in range(n + 1)], m, seg)
def eye(c, r, d, iris, mt, lid, sc=(.80, .76, .70), ai=.62, ap=.34, slit=1, up=1.05, low=.55, tilt=0, lash=None, seg=18):
    """eyeball looking along d: pupil, iris with dark edge, white, upper and lower lid. ai/ap: half angle of iris/pupil; up/low: how far the lids stay open (radians from the gaze)"""
    EYES.append([[round(float(q), 4) for q in c], r, [round(float(q), 4) for q in Vector(d).normalized()], up, low]); R_ = Vector(d).normalized().to_track_quat('Z', 'Y'); o = [cap(.001, ap, r * 1.004, mt((.006, .005, .005), .04), seg, 3), cap(ap, ap + (ai - ap) * .55, r * 1.002, mt(tuple(x * 1.35 for x in iris), .06), seg, 2), cap(ap + (ai - ap) * .55, ai * .93, r, mt(iris, .06), seg, 2), cap(ai * .93, ai * 1.06, r, mt(tuple(x * .18 for x in iris), .06), seg, 1), cap(ai * 1.06, 1.9, r * .998, mt(sc, .10), seg, 5 if seg > 12 else 3)]
    for i in (0, 1, 2): o[i].scale = (slit if i == 0 else 1, 1, 1)
    o.append(ell_((r * .28, r * .24, r * .915), (r * .15, r * .15, r * .05), mt((.95, .95, .95), .05)))
    for s_, op in ((1, up), (-1, low)):
        # a lid is a slice of a slightly larger sphere, turned about the eye's side axis
        v, f = [], []; na, nb = (12, 4) if seg > 12 else (8, 3); back = 2.75 if s_ > 0 else 1.75; nb += 3 if s_ > 0 else 0 # the upper lid reaches far back, so that it can close
        for i in range(na + 1):
            th = math.pi * i / na
            for j in range(nb + 1): e = op * math.sin(th) ** .55 + (back - op * math.sin(th) ** .55) * j / nb; rr = r * (1.10 if j else 1.02); x, y, z = rr * math.cos(th), rr * math.sin(th) * math.sin(e), rr * math.sin(th) * math.cos(e); v.append((x, s_ * y, z))
        for i in range(na): f += [(i * (nb + 1) + j, (i + 1) * (nb + 1) + j, (i + 1) * (nb + 1) + j + 1, i * (nb + 1) + j + 1)[::(1 if s_ > 0 else -1)] for j in range(nb)]
        o.append(obj('lid', v, f, mt(lid if s_ > 0 else tuple(x * .9 for x in lid), .7), True))
    if lash: o.append(tube([(r * 1.08 * math.cos(a), r * 1.10 * math.sin(a) * math.sin(up), r * 1.12 * math.sin(a) * math.cos(up)) for a in [.25 + 2.64 * i / 10 for i in range(11)]], r * .07, mt(lash, .5), 4))
    for q in o: # every face looks away from the eye's centre
        if q.location.length < 1e-6:
            bm = bmesh.new(); bm.from_mesh(q.data); bm.normal_update(); w = [f for f in bm.faces if f.normal.dot(f.calc_center_median()) < 0]
            if lash is None or q is not o[-1]: bmesh.ops.reverse_faces(bm, faces=w); bm.to_mesh(q.data)
    M = Matrix.Translation(c) @ R_.to_matrix().to_4x4() @ Matrix.Rotation(tilt, 4, 'Z'); bpy.context.view_layer.update()
    for q in o: q.matrix_world = M @ q.matrix_world
    return o
def ell_(c, r, m, seg=12, e=(0, 0, 0)):
    n = max(6, seg * 2 // 3); o = lathe(c, [(max(.0005, math.sin(math.pi * i / n)), -math.cos(math.pi * i / n)) for i in range(n + 1)], m, seg); o.scale = r; o.rotation_euler = e; return o
def paw(c, d, r, col, toes=4, k=.012, side=1, claw=None):
    """a paw closed on a grip: palm and toes curled over, pointing along d"""
    d = Vector(d).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); u = s.cross(d); c = Vector(c); o = [E_(c, (r, r * 1.05, r * .72), col, d.to_track_quat('Y', 'Z').to_euler(), .03)]
    for i in range(toes): a = c + s * r * (1.45 * i / (toes - 1) - .725) + d * r * .70; b = a + d * r * .50 - u * r * .30; o.append(L_(a, b, r * .34, r * .30, col, k)); o.append(L_(b, b - u * r * .55 - d * r * .12, r * .30, r * .22, col, k))
    o.append(L_(c - s * side * r * .8 + d * r * .1, c - s * side * r * .75 + d * r * .75 - u * r * .5, r * .30, r * .24, col, k)); return o
