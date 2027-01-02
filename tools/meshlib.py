"""Mesh parts with baked ambient occlusion and the .bin writer, shared by props.py and people.py. First argument: output file.
Modelled z-up, facing +y; exported y-up, facing -z. Vertex: float32 pos, int8 normal, uint8 rgb + gloss."""
from blib import *
import numpy as np, json
from mathutils.bvhtree import BVHTree
OUT = sys.argv[1]; P = {}; KINDS = {}; SIDES = {}; R = random.Random(2)
def arrays(o):
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh(); me.transform(o.matrix_world); me.calc_loop_triangles(); return ev, me
def take(name, objs, colf=None, ao=True, dist=.5, pivot=(0, 0, 0), smooth=None):
    """merge objects → one part; material base colour → vertex colour, roughness → gloss"""
    bpy.context.view_layer.update(); V, N, C, I, K_ = [], [], [], [], []
    for o in objs:
        ev, me = arrays(o); mt = [s.material for s in o.material_slots]; base = len(V); key = {}
        for t in me.loop_triangles:
            m = mt[t.material_index] if mt else None; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED') if m else None; c = tuple(b.inputs['Base Color'].default_value)[:3] if b else (.5, .5, .5); gl = 1 - b.inputs['Roughness'].default_value if b else .2
            if b and b.inputs['Emission Strength'].default_value > 0: gl = 1.0; c = tuple(b.inputs['Emission Color'].default_value)[:3]
            for li, vi in zip(t.loops, t.vertices):
                n = me.corner_normals[li].vector; k = (o.name, vi, round(n.x, 2), round(n.y, 2), round(n.z, 2), t.material_index)
                if k not in key:
                    key[k] = len(V); co = me.vertices[vi].co.copy(); V.append(co); N.append(n.copy()); C.append((colf(co, n, c) if colf else c) + (gl,)); K_.append(m.get('kind', 0) if m else 0)
                I.append(key[k])
        ev.to_mesh_clear()
    P[name] = [V, N, C, I, Vector(pivot), dist if ao else 0]; KINDS[name] = K_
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
def blob(name, prims, vox=.02, smooth=8, ratio=1, pivot=(0, 0, 0), sharp=40, mix=.03, gloss=.15, tweak=None, kind=0):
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
    me.materials.append(mat('m' + name, rough=1 - gloss)); me.materials[0]['kind'] = kind; take(name, [o], col, pivot=pivot, dist=.35); return o
def hull(L, W_, H_, rise, m, n=28, pw=.55):
    v, f = [], []; k = 11
    for i in range(n + 1):
        e = 2 * i / n - 1; w = W_ / 2 * max(.02, (1 - abs(e) ** 2.3)) ** pw; z = rise * abs(e) ** 3
        for j in range(k): a = math.pi * j / (k - 1); v.append((-w * math.cos(a), L * e / 2, z + H_ - H_ * math.sin(a) ** .7))
    for i in range(n): f += [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for j in range(k - 1)]
    o = obj('h', v, f, m, True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .05; s.offset = 1; return o, [(v[i * k], v[i * k + k - 1]) for i in range(n + 1)]
def lighter(name, tris=2600):
    """name_lo: the same part with few triangles for the distance; colour, normal and kind come from the nearest original vertex"""
    from mathutils.kdtree import KDTree
    V, N, C, I, pv, d = P[name]; n = len(I) // 3
    if n <= tris * 1.3: return
    o = obj('lo', [tuple(v) for v in V], [tuple(I[i:i + 3]) for i in range(0, len(I), 3)]); w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .0004; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles()
    t = KDTree(len(V)); [t.insert(v, i) for i, v in enumerate(V)]; t.balance(); ix = [t.find(v.co)[1] for v in me.vertices]; fl = []
    for a in me.loop_triangles: q = list(a.vertices); nn = N[ix[q[0]]] + N[ix[q[1]]] + N[ix[q[2]]]; fl += q if a.normal.dot(nn) >= 0 else q[::-1]
    P[name + '_lo'] = [[v.co.copy() for v in me.vertices], [N[i] for i in ix], [C[i] for i in ix], fl, pv, 0]; K_ = KINDS.get(name); KINDS[name + '_lo'] = [K_[i] for i in ix] if K_ else []; bpy.data.objects.remove(o)
def pack():
    hd, blobs, off = {}, [], 0
    for k, (V, N, C, I, pv, _) in P.items():
        V = np.array([v - pv for v in V], np.float32)[:, [0, 2, 1]] * [1, 1, -1]; N = np.array(N, np.float32)[:, [0, 2, 1]] * [1, 1, -1]; C = np.array(C, np.float32); C[:, :3] = np.clip(C[:, :3], 0, 1) ** (1 / 2.2)
        a = V.astype('<f4').tobytes() + np.hstack([np.clip(N * 127, -127, 127), np.array(KINDS.get(k) or [0] * len(N), np.float32)[:, None] * 30]).astype('i1').tobytes() + (np.clip(C, 0, 1) * 255).round().astype('u1').tobytes() + np.array(I, '<u4').tobytes()
        hd[k] = dict(o=off, v=len(V), i=len(I), p=[round(pv.x, 4), round(pv.z, 4), round(-pv.y, 4)]); off += len(a); blobs.append(a)
    js = json.dumps(hd, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(OUT, 'wb').write(len(js).to_bytes(4, 'little') + js + b''.join(blobs)); print({k: h['i'] // 3 for k, h in hd.items()}, off)
    S_ = {k: v for k, v in globals().get('SIDES', {}).items() if k in P}; S_ and json.dump(S_, open(OUT + '.json', 'w'))
