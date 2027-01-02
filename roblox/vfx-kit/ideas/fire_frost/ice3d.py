"""Real ice, lit and refracting, one picture with cover: bvenv/bin/python ice3d.py <out.png> <seed> [needles]"""
import bpy, sys, math, random, mathutils as M
out, seed = sys.argv[1], int(sys.argv[2]); N = int(sys.argv[3]) if len(sys.argv) > 3 else 9; r = random.Random(seed)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(name, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for a, v in k.items(): b.inputs[a].default_value = v
    return m, b
ice, b = mat('ice', **{'Base Color': (.62, .86, 1, 1), 'Roughness': .06, 'IOR': 1.31, 'Transmission Weight': .82, 'Emission Color': (.10, .42, .85, 1), 'Emission Strength': .05})
T = ice.node_tree; n1 = T.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 5; n1.inputs['Detail'].default_value = 9; rp = T.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .50; rp.color_ramp.elements[1].position = .72; T.links.new(n1.outputs['Fac'], rp.inputs['Fac'])
mx = T.nodes.new('ShaderNodeMapRange'); mx.inputs['To Min'].default_value = .88; mx.inputs['To Max'].default_value = .25; T.links.new(rp.outputs['Color'], mx.inputs['Value']); T.links.new(mx.outputs['Result'], b.inputs['Transmission Weight'])   # milky clouds and cracks inside
mr = T.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .04; mr.inputs['To Max'].default_value = .55; T.links.new(rp.outputs['Color'], mr.inputs['Value']); T.links.new(mr.outputs['Result'], b.inputs['Roughness'])
bp = T.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .16; n2 = T.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 22; n2.inputs['Detail'].default_value = 5; T.links.new(n2.outputs['Fac'], bp.inputs['Height']); T.links.new(bp.outputs['Normal'], b.inputs['Normal'])
rime, _ = mat('rime', **{'Base Color': (.86, .95, 1, 1), 'Roughness': .7, 'Subsurface Weight': .2, 'Emission Color': (.3, .6, .9, 1), 'Emission Strength': .12})
def crystal(base, d, L, w):   # six unequal sides, a slanted point: how ice and quartz grow
    V, F = [], []; k = 6; a0 = r.random() * 6; W = [w * r.uniform(.72, 1.15) for _ in range(k)]; sh = r.uniform(.62, .80); tip = (r.uniform(-.3, .3) * w, r.uniform(-.3, .3) * w, L)
    for h, q in ((0, .72), (L * .3, 1), (L * sh, .74)):
        for i in range(k): a = a0 + i * math.tau / k; V.append((math.cos(a) * W[i] * q, math.sin(a) * W[i] * q, h + (r.uniform(-.07, .07) * L if h > L * .5 else 0)))
    V.append(tip)
    for j in range(2):
        for i in range(k): e = (i + 1) % k; F.append((j * k + i, j * k + e, j * k + k + e, j * k + k + i))
    for i in range(k): F.append((2 * k + i, 2 * k + (i + 1) % k, 3 * k))
    F.append(tuple(range(k))[::-1]); me = bpy.data.meshes.new('c'); me.from_pydata(V, [], F); o = bpy.data.objects.new('c', me); sc.collection.objects.link(o); o.data.materials.append(ice); q = M.Vector((0, 0, 1)).rotation_difference(M.Vector(d).normalized()); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.location = base
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = w * .05; bv.segments = 1; return o, q, W, L
Vr, Fr = [], []
def needle(p, d, l, w):       # one thin needle of hoar frost
    d = M.Vector(d).normalized(); s = d.orthogonal().normalized() * w; t = d.cross(s).normalized() * w; i = len(Vr); Vr.extend([p + s, p - s * .5 + t * .87, p - s * .5 - t * .87, p + d * l]); Fr.extend([(i, i + 1, i + 3), (i + 1, i + 2, i + 3), (i + 2, i, i + 3)])
if N == 0:                    # hoar frost grown in the air: bent stems, side needles at 60 degrees, longest in the middle, every branch in its own plane
    def frond(p, d, L, side, lv):
        d = M.Vector(d).normalized(); n = int((7, 5, 0)[lv] + L * (9, 16, 0)[lv]); bend = M.Vector((r.gauss(0, .10), r.gauss(0, .1), r.gauss(0, .04))); q = p.copy(); st = L / max(n, 1)
        for i in range(n):
            u = i / n; d = (d + bend / n * 3).normalized(); needle(q, d, st * 1.7, (.016, .010)[lv] * (1.15 - u)); q = q + d * st
            l = L * (.30, .36)[lv] * math.sin(math.pi * min(1, .22 + u * .78)) ** .8 * r.uniform(.45, 1.1)
            for s in (-1, 1):
                if r.random() < .10: continue
                e = d * .5 + side * s * .87 + M.Vector((r.gauss(0, .09), r.gauss(0, .22), r.gauss(0, .09)))
                if lv == 0 and l > .1: frond(q, e, l, e.cross(M.Vector((0, -1, 0))).normalized(), 1)
                else: needle(q, e, l, .0085)
    for a, L in ((-1.0, 1.15), (-.56, 1.6), (-.12, 2.05), (.34, 1.75), (.82, 1.3)): a += r.uniform(-.1, .1); d = M.Vector((math.sin(a), r.uniform(-.3, .3), math.cos(a))); frond(M.Vector((a * .25, 0, 0)), d, L * r.uniform(.85, 1.1), d.cross(M.Vector((0, -1, 0))).normalized(), 0)
else:
    for i in range(N):
        u = (i + .5) / N * 2 - 1; ang = u * 1.0 + r.uniform(-.13, .13); big = 1 - .55 * abs(u) ** 1.2; L = 2.25 * big * r.uniform(.66, 1.05); w = .15 * r.uniform(.75, 1.3) * (.5 + .5 * big); d = M.Vector((math.sin(ang), r.uniform(-.4, .4), math.cos(ang))); base = M.Vector((u * .42, r.uniform(-.16, .16), -.05)); o, q, W, L = crystal(base, d, L, w)
        for _ in range(900):       # rime: thick at the foot, thin to the tip, needles stand off at about 60 degrees and point outwards
            h = r.random() ** 2.4 * .6; a = r.random() * math.tau; f = .70; p = q @ M.Vector((math.cos(a) * w * f, math.sin(a) * w * f, h * L)) + base; e = q @ M.Vector((math.cos(a) * .87 + r.gauss(0, .25), math.sin(a) * .87 + r.gauss(0, .25), .5)); needle(p, e, r.uniform(.05, .17) * (1.1 - h), .0055)
            if r.random() < .25: c = p + e.normalized() * .05; needle(p + e.normalized() * .06, e + M.Vector((r.gauss(0, .8), r.gauss(0, .8), r.gauss(0, .8))), .05, .0035)
me = bpy.data.meshes.new('r'); me.from_pydata(Vr, [], Fr); o = bpy.data.objects.new('r', me); sc.collection.objects.link(o); me.materials.append(rime)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .26, .55, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
def area(loc, size, power, col): l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (M.Vector((0, 0, .9)) - M.Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
area((-3, -3, 4), 1.2, 170, (1, 1, 1)); area((3.2, 1.5, 2.5), .8, 300, (.45, .75, 1)); area((0, 3, -.5), 2, 110, (.15, .45, 1)); area((1, -4, .5), .5, 45, (.7, .9, 1))
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 2.75; o = bpy.data.objects.new('c', c); o.location = (0, -8, 1.08); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o); sc.camera = o
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.render.film_transparent = True; sc.cycles.film_transparent_glass = False; sc.render.resolution_x = sc.render.resolution_y = 512; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
try: bpy.ops.render.render(write_still=True)
except Exception as e: print(e); sc.cycles.use_denoising = False; bpy.ops.render.render(write_still=True)
