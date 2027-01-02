"""Clear glacier ice for auras, rendered in Blender (Cycles): deep blue where it is thick, white chipped edges, cracks, strings of bubbles, hoar frost at the foot, light from behind.
  python3 tools/ice_textures.py <folder> <python with bpy>      -> glacier_a, glacier_b (blocks) and splinter_a, splinter_b (flying pieces), all .png 512, clear background, about 90 s.   python with bpy: pip install bpy in an own venv, or blender's own
One picture alone, run by that python: ice_textures.py <out.png> <seed> <cluster|one>   (one = a single splinter with two points)"""
import sys, os, subprocess
if len(sys.argv) == 3:
    import numpy as np; from PIL import Image; D = sys.argv[1]; ALL = [(f'{t}_{n}', s, kind) for t, kind in (('glacier', 'cluster'), ('splinter', 'one')) for n, s in (('a', '1'), ('b', '2'))]; os.makedirs(D, exist_ok=True); jobs = [subprocess.Popen([sys.argv[2], os.path.abspath(__file__), os.path.abspath(f'{D}/{n}.png'), s, kind], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for n, s, kind in ALL]
    if any([j.wait() for j in jobs]): sys.exit('Blender failed: start one picture alone to see why')
    for n, s, kind in ALL:   # the last pixels fade to nothing: Roblox repeats a picture at its edge, else thin dotted lines show
        p = f'{D}/{n}.png'; a = np.array(Image.open(p).convert('RGBA')).astype(float); h, w = a.shape[:2]; y, x = np.arange(h)[:, None], np.arange(w)[None]; a[..., 3] *= np.clip((np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) - 2) / 5, 0, 1) * (np.clip((h - 3 - y) / (.10 * h), 0, 1) if kind == 'cluster' else 1); a[a[..., 3] < 3] = 0; Image.fromarray(a.astype(np.uint8)).save(p, optimize=True); print(p)
    sys.exit()
import bpy, sys, math, random, mathutils as M
out, seed, kind = sys.argv[1], int(sys.argv[2]), sys.argv[3]; r = random.Random(seed); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
ice = bpy.data.materials.new('ice'); ice.use_nodes = True; T = ice.node_tree; L = T.links; b = T.nodes['Principled BSDF']; N = T.nodes.new
def put(n, **k):
    for a, v in k.items(): n.inputs[a].default_value = v
    return n
put(b, **{'Base Color': (.55, .82, 1, 1), 'IOR': 1.31}); tc = N('ShaderNodeTexCoord')
def noise(scale, detail=6, dist=0.): n = put(N('ShaderNodeTexNoise'), Scale=scale, Detail=detail, Distortion=dist); L.new(tc.outputs['Object'], n.inputs['Vector']); return n.outputs['Fac']
def rng(x, a, c, lo, hi): m = put(N('ShaderNodeMapRange'), **{'From Min': a, 'From Max': c, 'To Min': lo, 'To Max': hi}); m.interpolation_type = 'SMOOTHSTEP'; L.new(x, m.inputs['Value']); return m.outputs['Result']
def op(k, x, y): m = N('ShaderNodeMath'); m.operation = k; m.use_clamp = k == 'ADD'; L.new(x, m.inputs[0]); (L.new(y, m.inputs[1]) if not isinstance(y, (int, float)) else setattr(m.inputs[1], 'default_value', y)); return m.outputs[0]
bv = N('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = .035; g = N('ShaderNodeNewGeometry'); d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L.new(bv.outputs['Normal'], d.inputs[0]); L.new(g.outputs['True Normal'], d.inputs[1])
edge = op('MULTIPLY', rng(d.outputs['Value'], .995, .90, 0, 1), rng(noise(9, 8), .38, .60, 0, 1))                       # edges are chipped white, but not everywhere
v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 2.3; mixv = N('ShaderNodeVectorMath'); mixv.operation = 'ADD'; L.new(tc.outputs['Object'], mixv.inputs[0]); nn = put(N('ShaderNodeTexNoise'), Scale=3., Detail=5); L.new(tc.outputs['Object'], nn.inputs['Vector']); L.new(nn.outputs['Color'], mixv.inputs[1]); L.new(mixv.outputs[0], v.inputs['Vector'])
crack = op('MULTIPLY', rng(v.outputs['Distance'], .028, .0, 0, 1), rng(noise(1.7), .45, .62, 0, .8)); cloud = rng(noise(2.6, 9, .6), .50, .74, 0, .55); snow = op('MULTIPLY', rng(noise(14, 9), .42, .62, 0, 1), rng(g.outputs['Position'], 0, 1, 0, 0))
sep = N('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0]); foot = op('MULTIPLY', rng(sep.outputs['Z'], .55 if kind != 'one' else .22, .0, 0, 1), rng(noise(7, 9), .36, .58, 0, 1))      # hoar frost creeps up from the foot
white = op('ADD', op('ADD', edge, crack), op('ADD', cloud, foot)); L.new(rng(white, 0, 1, .97, .12), b.inputs['Transmission Weight']); L.new(rng(white, 0, 1, .05, .75), b.inputs['Roughness'])
cr = N('ShaderNodeMix'); cr.data_type = 'RGBA'; cr.inputs[6].default_value = (.60, .86, 1, 1); cr.inputs[7].default_value = (.90, .97, 1, 1); L.new(white, cr.inputs[0]); L.new(cr.outputs[2], b.inputs['Base Color'])
bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22; bp.inputs['Distance'].default_value = .05; L.new(noise(5, 9, .3), bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
ab = put(N('ShaderNodeVolumeAbsorption'), Color=(.10, .50, .95, 1), Density=4.6); L.new(ab.outputs[0], T.nodes['Material Output'].inputs['Volume'])                                 # the thicker, the bluer: that is how glaciers get their colour
bub = bpy.data.materials.new('bub'); bub.use_nodes = True; put(bub.node_tree.nodes['Principled BSDF'], **{'Base Color': (.85, .95, 1, 1), 'Roughness': .5, 'Emission Color': (.5, .8, 1, 1), 'Emission Strength': .25})
def shard(base, d, H, w, flat):   # a splintered slab: uneven plan, broken slanted top, one shoulder broken off
    k = r.choice((5, 6, 6, 7)); a0 = r.random() * 6; A = sorted(a0 + (i + r.uniform(-.28, .28)) * math.tau / k for i in range(k)); W = [w * r.uniform(.7, 1.2) for _ in A]; V, F = [], []; lean = (r.uniform(-.5, .5) * w, 0); zz = [r.uniform(.50, .86) for _ in A]
    for h, q in ((-.1, .8), (.30, 1.), (None, .62)) if kind != 'one' else ((.10, .42), (.42, 1.), (None, .62)):
        for i, a in enumerate(A): z = (h if h is not None else zz[i]); V.append((math.cos(a) * W[i] * q + lean[0] * max(z, 0), math.sin(a) * W[i] * q * flat, z * H))
    V.append((lean[0] * 1.3 + r.uniform(-.25, .25) * w, 0, H))
    for j in range(2):
        for i in range(k): e = (i + 1) % k; F.append((j * k + i, j * k + e, j * k + k + e, j * k + k + i))
    for i in range(k): F.append((2 * k + i, 2 * k + (i + 1) % k, 3 * k))
    if kind == 'one': V.append((lean[0] * -.4, 0, -.06 * H)); F += [(i, 3 * k + 1, (i + 1) % k) for i in range(k)]
    else: F.append(tuple(range(k))[::-1])
    me = bpy.data.meshes.new('s'); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new('s', me); sc.collection.objects.link(o); me.materials.append(ice); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = M.Vector((0, 0, 1)).rotation_difference(M.Vector(d).normalized()); o.location = base
    m = o.modifiers.new('b', 'BEVEL'); m.width = w * .045; m.segments = 2; m.limit_method = 'NONE'
    for _ in range(int(26 * H)):     # bubbles in strings
        z = r.uniform(.05, .6) * H; q = o.rotation_quaternion @ M.Vector((r.gauss(0, .2) * w + lean[0] * z / H, r.gauss(0, .2) * w * flat, z)) + M.Vector(base); bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=r.uniform(.15, 1) ** 2 * .016, location=q); bpy.context.object.data.materials.append(bub)
if kind == 'one': shard((0, 0, .05), (r.uniform(-.1, .1), 0, 1), 1.95, .30, .75); aim, orth = (0, 0, 1.0), 2.3
else:
    P = [(-.02, 0, 2.3, .30), (.30, .30, 1.5, .24), (-.34, -.34, 1.25, .21), (.52, .66, .85, .15), (-.10, -.16, .72, .15), (.14, .12, .55, .13)] if seed % 2 else [(.05, .06, 2.15, .33), (-.33, -.28, 1.65, .25), (.38, .42, .95, .18), (-.52, -.66, .7, .14), (.15, .22, .6, .15)]
    for i, (x, a, H, w) in enumerate(P): a += r.uniform(-.06, .06); shard((x * .8, (i % 3 - 1) * .2 - (.25 if H < .8 else 0), .02), (math.sin(a), r.uniform(-.14, .14), math.cos(a)), H, w, .8)
    aim, orth = (0, 0, 1.12), 2.55
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; B = w.node_tree; gr = B.nodes.new('ShaderNodeTexGradient'); t2 = B.nodes.new('ShaderNodeTexCoord'); mp = B.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0); B.links.new(t2.outputs['Generated'], mp.inputs[0]); B.links.new(mp.outputs[0], gr.inputs[0]); rr = B.nodes.new('ShaderNodeValToRGB'); e = rr.color_ramp.elements; e[0].color = (.5, .8, 1, 1); e[1].color = (.01, .05, .16, 1); e[1].position = .62; B.links.new(gr.outputs[0], rr.inputs[0]); B.links.new(rr.outputs[0], B.nodes['Background'].inputs[0]); B.nodes['Background'].inputs[1].default_value = .42
def area(loc, sx, sy, p, c): l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = p; l.color = c; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (M.Vector((0, 0, 1)) - M.Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
area((-2.6, 2.6, 2.6), .6, 3, 520, (.75, .92, 1)); area((3, 2.2, 1.2), .5, 2.5, 420, (.35, .72, 1)); area((-2.5, -3, 3.2), .4, 2.4, 95, (1, 1, 1)); area((2.5, -4, .6), 1, 1, 18, (.5, .8, 1))
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = orth; o = bpy.data.objects.new('c', c); o.location = (0, -8, aim[2]); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 12; sc.cycles.transmission_bounces = 10; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 512; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
bpy.ops.render.render(write_still=True)
