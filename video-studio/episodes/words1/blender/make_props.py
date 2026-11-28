"""Blender (headless) prop builder for 'You Can Only Say 100 Words a Day'. Run: blender -b -P blender/make_props.py -- models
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

import random

# ---------- 1. Quietmoor clock tower (town square landmark) ----------
reset()
brick = material('brick', srgb(0xc87a5a), 0.0, 0.85)
stoneT = material('stone_trim', srgb(0xe8e0d0), 0.0, 0.7)
roofT = material('tower_roof', srgb(0x2f5a6a), 0.2, 0.5)
faceM = material('clock_face', srgb(0xfff8e8), 0.0, 0.4, emit=srgb(0xfff0c8), strength=0.6)
handM = material('clock_hand', srgb(0x1a1a1a), 0.3, 0.4)
box((3.2, 3.2, 0.6), (0, 0, 0.3), stoneT, 0.05)
box((2.6, 2.6, 9.0), (0, 0, 5.1), brick, 0.04)
for z in (3.0, 6.0, 9.6): box((2.85, 2.85, 0.25), (0, 0, z), stoneT, 0.03)
box((2.4, 2.4, 2.4), (0, 0, 10.9), stoneT, 0.05)
for rot in range(4):
    a = rot * math.pi / 2; dx, dy = math.sin(a), -math.cos(a)
    cyl(0.95, 0.12, (dx * 1.22, dy * 1.22, 10.9), 64, faceM, 0.02, rot=(math.pi / 2, 0, -a))
    cyl(1.05, 0.1, (dx * 1.2, dy * 1.2, 10.9), 64, GOLD(), 0.02, rot=(math.pi / 2, 0, -a))
    hx, hy = -dy, dx
    for k in range(12):
        b = k / 12 * math.tau; px, pz = math.sin(b) * 0.78, math.cos(b) * 0.78
        box((0.06, 0.04, 0.16 if k % 3 else 0.26), (dx * 1.3 + hx * px, dy * 1.3 + hy * px, 10.9 + pz), handM, rot=(0, -b if dy < 0 or dx > 0 else b, -a) if False else (0, 0, -a))
    box((0.07, 0.05, 0.62), (dx * 1.33, dy * 1.33, 10.9 + 0.3), handM, rot=(0, 0, -a))
    box((0.45, 0.05, 0.07), (dx * 1.33 + hx * 0.2, dy * 1.33 + hy * 0.2, 10.9), handM, rot=(0, 0, -a))
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.1, depth=3.0, location=(0, 0, 13.6), rotation=(0, 0, math.pi / 4)); finish(bpy.context.object, roofT, 0.05)
cyl(0.06, 1.2, (0, 0, 15.6), 12, GOLD()); sphere(0.2, (0, 0, 16.2), GOLD(), 24)
box((1.0, 0.08, 2.0), (0, -1.31, 1.6), material('tower_door', srgb(0x5a3a22), 0.0, 0.6), 0.03)
export('clocktower')

# ---------- 2. market stall with striped awning ----------
reset()
wood = material('wood', srgb(0x9a6a40), 0.0, 0.75)
stripeA = material('awning_a', srgb(0xe85a5a), 0.0, 0.6); stripeB = material('awning_b', srgb(0xfff4e4), 0.0, 0.6)
box((3.0, 1.2, 0.12), (0, 0, 1.0), wood, 0.02); box((3.0, 0.08, 0.9), (0, -0.56, 0.5), wood, 0.02)
for x in (-1.4, 1.4):
    for y in (-0.55, 0.55): box((0.12, 0.12, 2.6), (x, y, 1.3), wood, 0.02)
for i in range(8):
    box((3.2 / 8, 1.5, 0.06), (-1.6 + 0.2 + i * 0.4, -0.15, 2.5), stripeA if i % 2 == 0 else stripeB, 0.01, rot=(-0.25, 0, 0))
    sphere(0.12, (-1.6 + 0.2 + i * 0.4, -0.88, 2.28), stripeA if i % 2 == 0 else stripeB, 16, (1.6, 1, 0.8))
random.seed(3)
fruitCols = [0xe84a3a, 0xf0a030, 0x7ac040, 0xf0d040]
for i in range(26):
    sphere(0.1, (random.uniform(-1.3, 1.3), random.uniform(-0.45, 0.4), 1.14 + random.random() * 0.06), material('fruit%d' % (i % 4), srgb(fruitCols[i % 4]), 0.0, 0.4), 16)
box((1.0, 0.04, 0.45), (0, -0.62, 0.75), material('stall_sign', srgb(0x2a3a2a), 0.0, 0.8), 0.01)
text('FRESH', 0.22, (0, -0.65, 0.75), material('chalk', srgb(0xf4f4e8), 0.0, 0.9), 0.008)
export('stall')

# ---------- 3. town welcome sign ----------
reset()
board = material('sign_board', srgb(0x2a5a4a), 0.0, 0.6); white = material('sign_text', srgb(0xfff8e8), 0.0, 0.5)
wood2 = material('wood', srgb(0x9a6a40), 0.0, 0.75)
for x in (-2.1, 2.1): box((0.18, 0.18, 3.0), (x, 0, 1.5), wood2, 0.02)
box((4.6, 0.16, 2.0), (0, 0, 2.2), board, 0.06)
box((4.75, 0.12, 2.15), (0, 0.04, 2.2), GOLD(), 0.04)
text('QUIETMOOR', 0.52, (0, -0.1, 2.75), white, 0.03)
text('100 WORDS A DAY', 0.3, (0, -0.1, 2.15), material('sign_gold', srgb(0xf2c230), 1.0, 0.3), 0.025)
text('spend them wisely', 0.22, (0, -0.1, 1.65), white, 0.02)
export('townsign')

# ---------- 4. Theo's notebook (open, pages are a separate material 'page' so three.js can paint tally marks) ----------
reset()
cover = material('cover', srgb(0x3a5a9a), 0.0, 0.6); page = material('page', srgb(0xfffaf0), 0.0, 0.9)
box((1.0, 1.4, 0.05), (-0.52, 0, 0.025), cover, 0.01); box((1.0, 1.4, 0.05), (0.52, 0, 0.025), cover, 0.01)
box((0.94, 1.32, 0.06), (-0.49, 0, 0.07), page, 0.005); box((0.94, 1.32, 0.06), (0.49, 0, 0.07), page, 0.005)
cyl(0.04, 1.4, (0, 0, 0.06), 16, cover, rot=(math.pi / 2, 0, 0))
export('notebook')
