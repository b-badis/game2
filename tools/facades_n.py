"""Relief (normal) maps of the facades, from the same models as facades_tn.py. usage: facades_n.py <tmp dir> <www dir> render <k>... | facades_n.py <tmp dir> <www dir> join"""
import sys, os
OUT, WW, job, *ks = sys.argv[1:]
if job == 'render':
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'facades_tn.py')).read().split('\nfor k in map(int')[0]; sys.argv = ['x', OUT]; exec(src)
    for k in map(int, ks):
        s = reset(6, (1, 1, 1), 1, 0); build(k); cam((0, -50, H / 2), (90, 0, 0), W); nm = bpy.data.materials.new('nm'); nm.use_nodes = True; nt = nm.node_tree; nt.nodes.clear(); g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); a = nt.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5)
        nt.links.new(g.outputs['Normal'], a.inputs[0]); nt.links.new(a.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0]); [bpy.data.objects.remove(l) for l in [x for x in bpy.data.objects if x.type == 'LIGHT']]
        s.view_layers[0].material_override = nm; s.view_settings.view_transform = 'Raw'; s.cycles.use_denoising = False; s.render.film_transparent = False; s.cycles.max_bounces = 0; render(f'{OUT}/fn{k}.png', 1120, 896)
else:
    import numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    for name, ks in (('facades_tn', range(4)), ('facades_md', range(4, 8))):
        c = np.asarray(Image.open(f'{WW}/tex/{name}.webp').convert('RGB')) / 255.; out = np.zeros((2048, 2048, 3))
        for j, k in enumerate(ks):
            n = np.asarray(Image.open(f'{OUT}/fn{k}.png').convert('RGB').resize((1024, 1024), Image.LANCZOS)) / 255. * 2 - 1; x0, y0 = j % 2 * 1024, j // 2 * 1024; l = c[y0:y0 + 1024, x0:x0 + 1024] @ np.array([.3, .6, .1])
            h = gaussian_filter(l, 1.2) - gaussian_filter(l, 14); a = 5.5 if k == 3 else 2.2 if k < 5 else 0; gx = -(np.roll(h, -1, 1) - np.roll(h, 1, 1)) * a; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * a  # plaster and bricks: dark joints lie deeper
            v = np.stack([n[..., 0] + gx, n[..., 2] + gy, np.maximum(-n[..., 1], .15)], -1); out[y0:y0 + 1024, x0:x0 + 1024] = v / np.linalg.norm(v, axis=-1, keepdims=True)
        Image.fromarray(((out * .5 + .5) * 255).astype('u1')).resize((1536, 1536), Image.LANCZOS).save(f'{WW}/tex/{name}_n.webp', quality=86, method=6)
