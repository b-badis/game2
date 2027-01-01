"""Shared Blender helpers (module: bpy from PyPI, Cycles CPU)."""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix, Euler, noise
TEX = os.environ.get('TEX', 'tex')
def reset(samples=48, sky=(.80, .88, 1.0), strength=1.0, sun=1.2, sunrot=(50, 0, 30)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 12
    s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    out = w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = (*sky, 1); bg.inputs[1].default_value = strength
    if sun:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = .5; o = bpy.data.objects.new('sun', l); s.collection.objects.link(o); o.rotation_euler = [math.radians(a) for a in sunrot]
    return s
def cam(loc, rot, ortho=None, lens=50):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    c.clip_end = 20000
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    else: c.lens = lens
    bpy.context.scene.camera = o; return o
def render(path, w, h):
    r = bpy.context.scene.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)
def mat(name, color=(.5, .5, .5), rough=.8, metal=0, emit=None, trans=0, var=0, tex=None, scale=1, tint=None, nrm=None):
    """principled material; var = random per-object value variation; tex = box-projected tile; trans = leaf translucency"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; L = nt.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Base Color'].default_value = (*color, 1)
    src = None
    if tex:
        g = n.new('ShaderNodeNewGeometry'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / scale,) * 3; L.new(g.outputs['Position'], mp.inputs[0])
        im = n.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath(f'{TEX}/{tex}.webp'), check_existing=True); im.projection = 'BOX'; im.projection_blend = .2; L.new(mp.outputs[0], im.inputs[0]); src = im.outputs[0]
        if tint: src = mult(nt, src, tint)
    if var:
        oi = n.new('ShaderNodeObjectInfo'); h = n.new('ShaderNodeHueSaturation'); mr = n.new('ShaderNodeMapRange'); L.new(oi.outputs['Random'], mr.inputs[0]); mr.inputs[3].default_value = 1 - var; mr.inputs[4].default_value = 1 + var
        L.new(mr.outputs[0], h.inputs['Value']); hm = n.new('ShaderNodeMapRange'); L.new(oi.outputs['Random'], hm.inputs[0]); hm.inputs[3].default_value = .5 - var * .06; hm.inputs[4].default_value = .5 + var * .06; L.new(hm.outputs[0], h.inputs['Hue'])
        if src: L.new(src, h.inputs['Color'])
        else: h.inputs['Color'].default_value = (*color, 1)
        src = h.outputs[0]
    if src: L.new(src, b.inputs['Base Color'])
    if emit: b.inputs['Emission Color'].default_value = (*emit[:3], 1); b.inputs['Emission Strength'].default_value = emit[3]
    if trans:
        t = n.new('ShaderNodeBsdfTranslucent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = trans
        if src: L.new(src, t.inputs[0])
        else: t.inputs[0].default_value = (*color, 1)
        o = next(x for x in n if x.type == 'OUTPUT_MATERIAL'); L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    return m
def mult(nt, sock, tint, fac=1):
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = fac; nt.links.new(sock, x.inputs[6])
    if isinstance(tint, tuple): x.inputs[7].default_value = (*tint, 1)
    else: nt.links.new(tint, x.inputs[7])
    return x.outputs[2]
def obj(name, verts, faces, m=None, smooth=False, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def box(c, s, m=None, bevel=0, rot=(0, 0, 0)):
    x, y, z = s[0] / 2, s[1] / 2, s[2] / 2
    o = obj('box', [(a * x, b * y, d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    o.location = c; o.rotation_euler = rot
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return o
def lathe(c, prof, m=None, seg=16, smooth=True):
    """prof: [(radius, z)]"""
    v, f = [], []
    for r, z in prof: v += [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    for j in range(len(prof) - 1): f += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    o = obj('lathe', v, f, m, smooth); o.location = c; return o
def tube(pts, rad, m=None, seg=7):
    """tapered tube through points"""
    v, f = [], []; n = len(pts); up = Vector((.13, .97, .2))
    for i, p in enumerate(pts):
        t = (Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)])).normalized(); a = t.cross(up).normalized(); b = t.cross(a); r = rad(i / (n - 1)) if callable(rad) else rad
        v += [tuple(Vector(p) + (a * math.cos(k * 2 * math.pi / seg) + b * math.sin(k * 2 * math.pi / seg)) * r) for k in range(seg)]
    for i in range(n - 1): f += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    return obj('tube', v, f, m, True)
def inst(me, M):
    o = bpy.data.objects.new('i', me); o.matrix_world = M; bpy.context.scene.collection.objects.link(o); return o
def orient(p, d, roll=0, s=1):
    q = Vector(d).to_track_quat('Y', 'Z').to_matrix().to_4x4(); return Matrix.Translation(p) @ q @ Matrix.Rotation(roll, 4, 'Y') @ Matrix.Scale(s, 4)
