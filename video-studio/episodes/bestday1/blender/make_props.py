"""Blender (headless) prop builder for 'Countdown to Your Best Day'. Run: blender -b -P blender/make_props.py -- models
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

# ---------- 1. retro CRT TV on a little cabinet (with VCR) ----------
reset()
wood = material('tv_wood', srgb(0x7a4a2a), 0.0, 0.55); plast = material('tv_plastic', srgb(0x2a2a2e), 0.1, 0.45)
scr = material('tv_screen', srgb(0x1a2a2a), 0.0, 0.15, emit=srgb(0x6ab0c8), strength=0.0)
box((1.6, 1.0, 0.9), (0, 0, 0.45), wood, 0.03)
box((1.2, 0.8, 1.0), (0, 0.05, 1.42), plast, 0.08)
box((0.92, 0.04, 0.68), (-0.08, -0.47, 1.45), scr, 0.06)
for i in range(3): cyl(0.045, 0.04, (0.46, -0.47, 1.65 - i * 0.16), 16, material('knob', srgb(0xc8c8c8), 0.8, 0.3), rot=(math.pi / 2, 0, 0))
box((0.9, 0.5, 0.14), (0, -0.05, 1.0), plast, 0.02); box((0.4, 0.04, 0.03), (-0.1, -0.31, 1.0), material('slot', srgb(0x0a0a0a), 0, 0.5))
cyl(0.01, 0.6, (-0.2, 0.1, 2.08), 6, plast, rot=(0, 0.5, 0)); cyl(0.01, 0.6, (0.2, 0.1, 2.08), 6, plast, rot=(0, -0.5, 0))
export('tv')
# ---------- 2. sofa ----------
reset()
fab = material('sofa', srgb(0xc86a4a), 0.0, 0.9); leg = material('sofa_leg', srgb(0x3a2a1a), 0.0, 0.6)
box((3.2, 1.2, 0.5), (0, 0, 0.55), fab, 0.12); box((3.2, 0.35, 1.0), (0, 0.45, 1.1), fab, 0.14)
for x in (-1.7, 1.7): box((0.35, 1.25, 0.75), (x, 0, 0.75), fab, 0.14)
for x in (-0.78, 0.78): box((1.5, 1.0, 0.22), (x, -0.08, 0.88), fab, 0.1)
for x in (-1.5, 1.5):
    for y in (-0.45, 0.45): cyl(0.05, 0.3, (x, y, 0.15), 10, leg)
box((0.5, 0.18, 0.45), (-1.1, 0.25, 1.05), material('pillow', srgb(0xf2d38a), 0, 0.9), 0.08, rot=(0.3, 0, 0.2))
export('sofa')
# ---------- 3. VHS tape with handwritten label ----------
reset()
box((1.9, 1.05, 0.25), (0, 0, 0.125), material('vhs', srgb(0x1a1a1a), 0.1, 0.4), 0.02)
box((1.3, 0.04, 0.12), (0, -0.53, 0.13), material('vhs_win', srgb(0x3a3a3a), 0.2, 0.2), 0.005)
box((1.4, 0.6, 0.02), (0, 0.05, 0.26), material('label', srgb(0xfff8e0), 0, 0.9), 0.005)
text('MAY 14', 0.22, (0, 0.12, 0.28), material('pen', srgb(0x1a3a8a), 0, 0.6), 0.004, rot=(0, 0, 0))
text('best day ever', 0.13, (0, -0.1, 0.28), material('pen2', srgb(0xc0392b), 0, 0.6), 0.004, rot=(0, 0, 0))
export('vhs')
# ---------- 4. finish-line arch ----------
reset()
pole = material('pole', srgb(0xf0f0f0), 0.3, 0.4); banner = material('banner', srgb(0x2a6ad0), 0, 0.6)
for x in (-3.2, 3.2): cyl(0.12, 4.2, (x, 0, 2.1), 16, pole)
box((6.8, 0.12, 0.9), (0, 0, 3.9), banner, 0.04)
text('FINISH', 0.6, (0, -0.08, 3.9), material('banner_txt', srgb(0xffffff), 0, 0.5), 0.03)
for i in range(16): box((0.42, 0.04, 0.42), (-3.15 + i * 0.42, 0, 4.55), material('chk%d' % (i % 2), srgb(0x111111 if i % 2 else 0xffffff), 0, 0.6))
export('finish')
# ---------- 5. office desk with name plate ----------
reset()
dw = material('desk', srgb(0x8a6a4a), 0, 0.5)
box((2.6, 1.2, 0.08), (0, 0, 1.2), dw, 0.02); box((2.5, 0.06, 1.1), (0, -0.55, 0.62), dw, 0.01)
for x in (-1.2, 1.2): box((0.1, 1.1, 1.18), (x, 0, 0.6), dw, 0.01)
box((0.9, 0.12, 0.25), (0.6, -0.4, 1.36), material('plate', srgb(0xe8c860), 0.9, 0.3), 0.01, rot=(-0.4, 0, 0))
text('FAMILY SERVICES', 0.07, (0.6, -0.47, 1.37), material('plate_txt', srgb(0x2a1a0a), 0, 0.5), 0.004, rot=(math.pi / 2 - 0.4, 0, 0))
box((0.5, 0.4, 0.04), (-0.5, -0.1, 1.26), material('papers', srgb(0xffffff), 0, 0.8), 0.005)
export('desk')
