"""Blender props for yaga1: chicken leg (rigged in three.js by parts), hut, broom, lantern, pot. Run: blender -b -P blender/make_props.py -- models"""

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


PI = math.pi
def named(o, n): o.name = n; return o
def wheel(r, loc, tyre, rim, spokes, name):
    """bicycle wheel lying in the XZ plane, axle along Y; joined into one object with origin at the hub (rotates around Y)"""
    objs = []
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.022, major_segments=48, minor_segments=10, location=loc, rotation=(PI / 2, 0, 0)); objs.append(finish(bpy.context.object, tyre))
    bpy.ops.mesh.primitive_torus_add(major_radius=r - 0.03, minor_radius=0.008, major_segments=48, minor_segments=6, location=loc, rotation=(PI / 2, 0, 0)); objs.append(finish(bpy.context.object, rim))
    for i in range(12):
        a = i / 12 * PI
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0025, depth=2 * (r - 0.03), location=loc, rotation=(0, a, 0)); objs.append(finish(bpy.context.object, spokes, smooth=False))
    objs.append(cyl(0.025, 0.06, loc, 12, rim, rot=(PI / 2, 0, 0)))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); w = bpy.context.object
    bpy.context.scene.cursor.location = loc; bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); bpy.context.scene.cursor.location = (0, 0, 0)
    return named(w, name)
def join(objs, name, origin=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.object
    if origin is not None: bpy.context.scene.cursor.location = origin; bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); bpy.context.scene.cursor.location = (0, 0, 0)
    return named(o, name)



# ---------- 1. the hut (log cabin body, pointed roof, round window, door) — legs are built in three.js so they can walk ----------
reset()
log = material('hut_log', srgb(0x6a4a2e), 0, 0.85); dark = material('hut_dark', srgb(0x3a2614), 0, 0.8); roof = material('hut_roof', srgb(0x4a5a2a), 0, 0.9); glow = material('hut_glow', srgb(0xffc060), 0, 0.5, emit=srgb(0xffa030), strength=4)
for i in range(9): cyl(0.16, 3.6, (0, -1.3, 0.16 + i * 0.3), 14, log if i % 2 else dark, rot=(0, PI / 2, 0)); cyl(0.16, 3.6, (0, 1.3, 0.16 + i * 0.3), 14, log if i % 2 else dark, rot=(0, PI / 2, 0))
for i in range(9): cyl(0.16, 2.9, (-1.65, 0, 0.31 + i * 0.3), 14, dark if i % 2 else log, rot=(PI / 2, 0, 0)); cyl(0.16, 2.9, (1.65, 0, 0.31 + i * 0.3), 14, dark if i % 2 else log, rot=(PI / 2, 0, 0))
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.9, depth=2.0, location=(0, 0, 3.8), rotation=(0, 0, PI / 4)); finish(bpy.context.object, roof)
box((0.7, 0.08, 1.4), (0.5, -1.48, 0.9), dark, 0.02); cyl(0.32, 0.1, (-0.8, -1.48, 1.8), 20, glow, rot=(PI / 2, 0, 0)); cyl(0.36, 0.08, (-0.8, -1.47, 1.8), 20, dark, rot=(PI / 2, 0, 0))
box((0.3, 0.3, 1.0), (1.0, 0.6, 4.4), dark, 0.03)
export('hut')
# ---------- 2. broom ----------
reset()
stick = material('broom_stick', srgb(0x8a5a32), 0, 0.6); straw = material('broom_straw', srgb(0xd8b060), 0, 0.9)
cyl(0.025, 1.4, (0, 0, 0.9), 8, stick); bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.2, radius2=0.05, depth=0.5, location=(0, 0, 0.25)); finish(bpy.context.object, straw)
export('broom')
# ---------- 3. the lantern that never goes out ----------
reset()
iron = material('lan_iron', srgb(0x3a3a40), 0.8, 0.35); glass = material('lan_glow', srgb(0xffd890), 0, 0.3, emit=srgb(0xffb040), strength=8)
cyl(0.12, 0.03, (0, 0, 0.0), 16, iron); cyl(0.1, 0.25, (0, 0, 0.15), 16, glass); bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.13, depth=0.12, location=(0, 0, 0.33)); finish(bpy.context.object, iron)
for a in range(4): cyl(0.01, 0.27, (math.cos(a * PI / 2) * 0.11, math.sin(a * PI / 2) * 0.11, 0.15), 6, iron)
arc(0.07, 0, PI, (0, 0, 0.42), 0.012, iron, rot=(PI / 2, 0, 0))
export('lantern')
# ---------- 4. big iron pot ----------
reset()
iron = material('pot_iron', srgb(0x2a2a2e), 0.7, 0.4); soup = material('soup', srgb(0xc8702a), 0, 0.3)
sphere(0.45, (0, 0, 0.42), iron, 28, (1, 1, 0.8)); cyl(0.4, 0.02, (0, 0, 0.66), 28, soup)
bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.04, location=(0, 0, 0.68)); finish(bpy.context.object, iron)
export('pot')
