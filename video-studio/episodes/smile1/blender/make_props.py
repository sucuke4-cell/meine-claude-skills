"""Blender (headless) prop builder for 'Every Smile Costs $1'. Run: blender -b -P blender/make_props.py -- models
Builds bevelled, smooth-shaded hero props with real 3D text and exports each as GLB for three.js."""
import bpy, sys, math, os
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'models'
os.makedirs(OUT, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name, color, metal=0.0, rough=0.5, emit=None, strength=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.blend_method = 'BLEND'
    return m

def srgb(h):  # hex -> linear rgb
    c = [((h >> s) & 255) / 255 for s in (16, 8, 0)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

GOLD = lambda: material('gold', srgb(0xf2c230), 1.0, 0.22)
def finish(o, mat=None, bevel=0.0, seg=3, smooth=True):
    if mat: o.data.materials.clear(); o.data.materials.append(mat)
    if bevel:
        md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'
    if smooth and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
        o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(35)
    return o

def cyl(r, d, loc, verts=48, mat=None, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot); return finish(bpy.context.object, mat, bevel)
def box(size, loc, mat=None, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(scale=True); return finish(o, mat, bevel)
def sphere(r, loc, mat=None, seg=32, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc); o = bpy.context.object; o.scale = scale; bpy.ops.object.transform_apply(scale=True); return finish(o, mat)
def text(body, size, loc, mat, extrude=0.02, rot=(math.pi / 2, 0, 0), font_bold=True):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object
    o.data.body = body; o.data.size = size; o.data.extrude = extrude; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'
    o.data.bevel_depth = extrude * 0.25; o.data.bevel_resolution = 2
    bpy.ops.object.convert(target='MESH'); o = bpy.context.object; return finish(o, mat, smooth=False)
def arc(radius, a0, a1, loc, thick, mat, rot=(math.pi / 2, 0, 0), n=24):
    cu = bpy.data.curves.new('arc', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(n - 1)
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1); sp.points[i].co = (math.cos(a) * radius, math.sin(a) * radius, 0, 1)
    cu.bevel_depth = thick; cu.bevel_resolution = 4; cu.use_fill_caps = True
    o = bpy.data.objects.new('arc', cu); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); return finish(bpy.context.object, mat)

def export(name):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    print('exported', name)

def smiley(r, loc, depth_y, mat_face, mat_ink, flip=1):
    """smiley relief on a coin face that looks toward -Y*flip"""
    x, y, z = loc
    for s in (-1, 1): sphere(r * 0.11, (x + s * r * 0.33, y - flip * depth_y, z + r * 0.25), mat_ink, scale=(1, 0.45, 1.35))
    arc(r * 0.5, math.pi * 1.15, math.pi * 1.85, (x, y - flip * depth_y, z + r * 0.05), r * 0.06, mat_ink)

# ---------- 1. the smile jar (hero prop of the twist) ----------
reset()
glass = material('glass', srgb(0xd8f0ff), 0.0, 0.05, alpha=0.28)
paper = material('paper', srgb(0xf4ead2), 0.0, 0.9)
ink = material('ink', srgb(0x3a2410), 0.0, 0.6)
coinM = material('coin', srgb(0xf0be30), 1.0, 0.3)
cyl(0.5, 1.2, (0, 0, 0.6), 64, glass, 0.04)
cyl(0.43, 0.05, (0, 0, 1.24), 64, glass)
cyl(0.47, 0.16, (0, 0, 1.3), 64, GOLD(), 0.03)
import random; random.seed(4)
for i in range(70):  # coin heap inside: a few layers of tilted coins
    lay = i // 14; a = random.random() * math.tau; rr = random.random() ** 0.5 * 0.34
    cyl(0.085, 0.022, (math.cos(a) * rr, math.sin(a) * rr, 0.05 + lay * 0.07 + random.random() * 0.03), 24, coinM, rot=(random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), 0))
box((0.62, 0.02, 0.42), (0, -0.505, 0.62), paper, 0.005)
text('FOR PIP', 0.15, (0, -0.522, 0.7), ink, 0.006)
text("'s smiles", 0.1, (0, -0.522, 0.52), ink, 0.006)
export('jar')

# ---------- 2. birthday cake ----------
reset()
sponge = material('frost_pink', srgb(0xff9ec4), 0.0, 0.55)
cream = material('frost_white', srgb(0xfff6ea), 0.0, 0.45)
plate = material('plate', srgb(0xffffff), 0.0, 0.2)
flame = material('flame', srgb(0xffc040), 0.0, 0.5, emit=srgb(0xffa020), strength=6)
wax = material('wax', srgb(0x7ad0ff), 0.0, 0.5)
cyl(0.9, 0.06, (0, 0, 0.03), 64, plate, 0.01)
cyl(0.72, 0.5, (0, 0, 0.31), 64, sponge, 0.05)
cyl(0.5, 0.4, (0, 0, 0.76), 64, cream, 0.05)
for i in range(22):
    a = i / 22 * math.tau; sphere(0.07, (math.cos(a) * 0.71, math.sin(a) * 0.71, 0.5 - (i % 3) * 0.05), cream, 16, (1, 1, 1.6))
for i in range(16):
    a = i / 16 * math.tau; sphere(0.06, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.95), sponge, 16)
for i in range(10):
    a = i / 10 * math.tau; cx, cy = math.cos(a) * 0.32, math.sin(a) * 0.32
    cyl(0.025, 0.26, (cx, cy, 1.1), 12, wax); sphere(0.04, (cx, cy, 1.27), flame, 12, (1, 1, 1.8))
text('10', 0.3, (0, 0, 1.22), GOLD(), 0.04, rot=(math.pi / 2, 0, 0))
export('cake')

# ---------- 3. town-square statue: the Smile Tax coin ----------
reset()
stone = material('stone', srgb(0xa8a49a), 0.0, 0.85)
plaqueM = material('plaque', srgb(0x2a2a2a), 0.4, 0.4)
inkGold = material('ink_dark', srgb(0x5a3a08), 0.6, 0.4)
box((2.4, 1.6, 1.0), (0, 0, 0.5), stone, 0.06)
box((1.9, 1.2, 0.5), (0, 0, 1.25), stone, 0.05)
cyl(1.3, 0.28, (0, 0, 2.95), 96, GOLD(), 0.05, rot=(math.pi / 2, 0, 0))
cyl(1.12, 0.06, (0, -0.15, 2.95), 96, material('gold_inner', srgb(0xffd860), 1.0, 0.18), rot=(math.pi / 2, 0, 0))
smiley(1.12, (0, -0.15, 2.95), 0.02, None, inkGold)
box((1.5, 0.05, 0.42), (0, -0.83, 0.62), plaqueM, 0.01)
text('SMILE TAX  $1', 0.2, (0, -0.86, 0.62), GOLD(), 0.01)
box((0.5, 0.06, 0.08), (0, -0.62, 1.32), plaqueM)  # coin slot
export('statue')

# ---------- 4. hill mansion ----------
reset()
wallM = material('mansion_wall', srgb(0xfff4dc), 0.0, 0.6)
colM = material('column', srgb(0xffffff), 0.0, 0.4)
winM = material('window', srgb(0xffe8a0), 0.0, 0.3, emit=srgb(0xffd070), strength=1.5)
roofM = material('roof', srgb(0x3a4a7a), 0.0, 0.5)
box((6, 4, 3.2), (0, 0, 1.6), wallM, 0.05)
box((6.4, 4.4, 0.25), (0, 0, 3.3), GOLD(), 0.03)
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.4, depth=1.6, location=(0, 0, 4.2), rotation=(0, 0, math.pi / 4)); o = bpy.context.object; o.scale = (1.0, 0.72, 1); bpy.ops.object.transform_apply(scale=True); finish(o, roofM, 0.04)
sphere(1.0, (0, 0, 4.9), GOLD(), 48, (1, 1, 1.1))
cyl(0.05, 0.9, (0, 0, 6.3), 12, GOLD()); sphere(0.18, (0, 0, 6.8), GOLD(), 24)
for i in range(6):
    x = -2.5 + i; cyl(0.16, 3.0, (x, -2.35, 1.6), 24, colM, 0.02); box((0.42, 0.42, 0.14), (x, -2.35, 3.12), colM, 0.02); box((0.42, 0.42, 0.14), (x, -2.35, 0.08), colM, 0.02)
for x in (-2.0, -0.7, 0.7, 2.0):
    for z in (1.1, 2.5): box((0.7, 0.06, 0.9), (x, -2.01, z), winM, 0.01); box((0.84, 0.05, 0.08), (x, -2.03, z - 0.5), GOLD())
box((1.0, 0.08, 1.7), (0, -2.02, 0.85), material('door', srgb(0x6a3a1a), 0.0, 0.5), 0.02)
for s in range(3): box((3.2 - s * 0.3, 0.5, 0.15), (0, -2.75 + s * 0.25, 0.075 + s * 0.15), colM, 0.01)
export('mansion')

# ---------- 5. a single smile coin (for meters / flying coins) ----------
reset()
cyl(0.5, 0.09, (0, 0, 0), 64, GOLD(), 0.02, rot=(math.pi / 2, 0, 0))
text('$', 0.55, (0, -0.06, 0), material('coin_mark', srgb(0xb88a10), 1.0, 0.3), 0.03)
text('$', 0.55, (0, 0.06, 0), material('coin_mark', srgb(0xb88a10), 1.0, 0.3), 0.03, rot=(math.pi / 2, 0, math.pi))
export('coin')
