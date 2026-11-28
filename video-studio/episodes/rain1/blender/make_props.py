"""Blender (headless) prop builder for 'It Only Rains on Sad People'. Run: blender -b -P blender/make_props.py -- models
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

# ---------- 1. open umbrella (canopy material 'canopy' is recoloured in three.js) ----------
reset()
can = material('canopy', srgb(0xffd23a), 0.0, 0.45); metal = material('metal', srgb(0xc8c8cc), 0.9, 0.3); handle = material('handle', srgb(0x5a3a22), 0.0, 0.5)
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.0, depth=0.42, location=(0, 0, 1.92)); o = bpy.context.object; finish(o, can, 0.0)
md = o.modifiers.new('sub', 'SUBSURF'); md.levels = 1; md.render_levels = 1
for i in range(8):
    a = i / 8 * math.tau; sphere(0.025, (math.cos(a) * 0.98, math.sin(a) * 0.98, 1.7), metal, 8)
cyl(0.018, 1.95, (0, 0, 1.0), 10, metal); sphere(0.04, (0, 0, 2.15), metal, 10)
arc(0.09, math.pi, math.tau, (0.09, 0, 0.05), 0.03, handle, rot=(math.pi / 2, 0, 0))
cyl(0.03, 0.25, (0, 0, 0.17), 10, handle)
export('umbrella_open')
# ---------- 2. closed umbrella ----------
reset()
can = material('canopy', srgb(0x3a6ad0), 0.0, 0.5); metal = material('metal', srgb(0xc8c8cc), 0.9, 0.3); handle = material('handle', srgb(0x5a3a22), 0.0, 0.5)
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.09, radius2=0.02, depth=0.9, location=(0, 0, 0.75)); finish(bpy.context.object, can)
cyl(0.015, 1.4, (0, 0, 0.8), 8, metal); arc(0.08, math.pi, math.tau, (0.08, 0, 0.05), 0.025, handle, rot=(math.pi / 2, 0, 0)); cyl(0.025, 0.2, (0, 0, 0.15), 8, handle)
box((0.03, 0.2, 0.06), (0.06, 0, 0.75), material('strap', srgb(0x2a2a2a), 0, 0.6))
export('umbrella_closed')
# ---------- 3. ice-cream cart ----------
reset()
body = material('cart', srgb(0xf4f0e8), 0.1, 0.35); pink = material('cart_pink', srgb(0xff8ab0), 0, 0.5); mint = material('cart_mint', srgb(0x8ae0c0), 0, 0.5)
box((1.8, 0.9, 1.0), (0, 0, 0.75), body, 0.06); box((1.84, 0.94, 0.12), (0, 0, 0.32), pink, 0.03); box((1.84, 0.94, 0.08), (0, 0, 1.22), mint, 0.02)
for x in (-0.6, 0.6): cyl(0.22, 0.08, (x, -0.5, 0.25), 24, material('tyre', srgb(0x2a2a2a), 0, 0.8), rot=(math.pi / 2, 0, 0))
metal = material('metal', srgb(0xc8c8cc), 0.9, 0.3)
for x in (-0.8, 0.8): cyl(0.03, 1.3, (x, 0.35, 1.9), 8, metal)
for i in range(8): box((0.25, 1.1, 0.06), (-0.875 + i * 0.25, 0.1, 2.55), pink if i % 2 else body, 0.01, rot=(0.15, 0, 0))
for i, c in enumerate([0xffe0a0, 0xff9ab0, 0x9ae0c0]):
    cyl(0.11, 0.12, (-0.4 + i * 0.4, 0, 1.32), 16, material('tub%d' % i, srgb(0xd0d0d0), 0.6, 0.3)); sphere(0.1, (-0.4 + i * 0.4, 0, 1.42), material('scoop%d' % i, srgb(c), 0, 0.6), 16)
box((0.9, 0.04, 0.35), (0, -0.48, 0.8), material('cart_sign', srgb(0xff5a8a), 0, 0.5), 0.01); text('ICE CREAM', 0.13, (0, -0.51, 0.8), material('cart_txt', srgb(0xffffff), 0, 0.5), 0.006)
export('icecream')
# ---------- 4. moving truck ----------
reset()
red = material('truck', srgb(0x3a7ad0), 0.2, 0.4); white = material('truck_box', srgb(0xf4f4f0), 0, 0.5); glass = material('truck_glass', srgb(0x2a3a4a), 0.6, 0.15); tyre = material('tyre', srgb(0x1a1a1a), 0, 0.8)
box((5.0, 2.4, 2.6), (-0.8, 0, 1.9), white, 0.08); box((1.8, 2.3, 1.9), (2.6, 0, 1.4), red, 0.12); box((0.06, 1.9, 0.8), (3.5, 0, 1.9), glass, 0.02)
for x in (-2.6, -0.6, 2.6):
    for y in (-1.15, 1.15): cyl(0.48, 0.36, (x, y, 0.48), 24, tyre, rot=(math.pi / 2, 0, 0))
box((4.4, 0.04, 0.7), (-0.8, -1.22, 2.3), material('truck_band', srgb(0xff8a3a), 0, 0.5), 0.02)
text('MOVING CO.', 0.42, (-0.8, -1.25, 2.3), material('truck_txt', srgb(0xffffff), 0, 0.5), 0.02)
export('truck')
# ---------- 5. park bench ----------
reset()
wood = material('bench_wood', srgb(0xa86a3a), 0, 0.7); iron = material('bench_iron', srgb(0x2a2e34), 0.7, 0.4)
for i in range(4): box((2.4, 0.16, 0.06), (0, -0.25 + i * 0.17, 0.9), wood, 0.02)
for i in range(3): box((2.4, 0.06, 0.14), (0, 0.35, 1.2 + i * 0.2), wood, 0.02, rot=(0.15, 0, 0))
for x in (-1.05, 1.05): box((0.08, 0.8, 0.9), (x, 0.05, 0.45), iron, 0.02); box((0.08, 0.1, 0.8), (x, 0.38, 1.3), iron, 0.02, rot=(0.15, 0, 0))
export('bench')
# ---------- 6. rocking chair ----------
reset()
w2 = material('chair_wood', srgb(0x8a5a32), 0, 0.6)
for y in (-0.35, 0.35): arc(1.0, math.pi * 1.35, math.pi * 1.65, (0, y, 1.0), 0.05, w2, rot=(math.pi / 2, 0, 0))
box((0.9, 0.9, 0.08), (0, 0, 0.55), w2, 0.02); box((0.9, 0.08, 1.1), (0, 0.45, 1.05), w2, 0.02, rot=(-0.2, 0, 0))
for x in (-0.4, 0.4):
    for y in (-0.35, 0.35): box((0.06, 0.06, 0.5), (x, y, 0.3), w2)
box((0.9, 0.06, 0.06), (0, -0.4, 0.85), w2)
box((0.8, 0.75, 0.1), (0, 0.05, 0.63), material('cushion', srgb(0x3a6a5a), 0, 0.9), 0.04)
export('rocker')
