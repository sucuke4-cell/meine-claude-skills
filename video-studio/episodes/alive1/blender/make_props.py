"""Blender (headless) props for alive1: piano (named parts), toaster, bicycle, teapot, clock, armchair, lamp, mailbox.
Run: blender -b -P blender/make_props.py -- models"""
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

# ---------- 1. upright piano (named parts animated in three.js: fallboard = mouth, key_* press, front = where the eyes go) ----------
# front of the piano looks toward -Y (three.js +Z after export_yup). Sizes in metres.
reset()
wood = material('piano_wood', srgb(0x5a2e1c), 0.0, 0.32); dark = material('piano_dark', srgb(0x2e160c), 0.0, 0.4)
ivory = material('ivory', srgb(0xf6efe0), 0.0, 0.25); ebony = material('ebony', srgb(0x161210), 0.0, 0.2); brass = material('brass', srgb(0xd8a840), 1.0, 0.28)
felt = material('felt', srgb(0x8a1a2a), 0.0, 0.9)
named(box((1.5, 0.56, 1.24), (0, 0.06, 0.72), wood, 0.02), 'body')                       # main case 0.10..1.34
named(box((1.56, 0.62, 0.05), (0, 0.06, 1.365), dark, 0.015), 'top')                     # top lid (overhangs, above the case)
for x in (-0.735, 0.735): box((0.07, 0.44, 0.06), (x, -0.36, 0.62), wood, 0.01); box((0.07, 0.07, 0.56), (x, -0.55, 0.30), wood, 0.012)  # cheek blocks + front legs
for x in (-0.735, 0.735): sphere(0.04, (x, -0.55, 0.03), brass, 12)                     # castors
named(box((1.4, 0.32, 0.05), (0, -0.37, 0.655), dark, 0.008), 'keybed')                  # key bed (keys sit on it)
# upper front panel with two raised frames (the eyes are placed inside them in three.js)
for x in (-0.36, 0.36): box((0.56, 0.012, 0.36), (x, -0.226, 1.04), dark, 0.004)
box((1.3, 0.02, 0.05), (0, -0.25, 0.82), dark, 0.006)                                    # music rail
named(box((0.9, 0.04, 0.03), (0, -0.27, 0.865), dark, 0.005), 'musicLedge')
for x in (-0.6, 0.6): cyl(0.012, 0.16, (x, -0.29, 1.18), 8, brass, rot=(PI / 2, 0, 0)); cyl(0.03, 0.05, (x, -0.38, 1.2), 12, brass)   # candle holders
for i, x in enumerate((-0.08, 0, 0.08)): cyl(0.012, 0.09, (x, -0.33, 0.14), 8, brass, rot=(PI / 2 - 0.3, 0, 0))  # pedals
# keys: 29 white (C to C over 4 octaves), black keys in the 2-3 pattern. Each key its own object, origin at its back end (press = rotate)
WK = 29; ww = 1.3 / WK; x0 = -0.65 + ww / 2
for i in range(WK):
    x = x0 + i * ww; o = box((ww - 0.004, 0.2, 0.024), (x, -0.43, 0.692), ivory, 0.003)
    bpy.context.scene.cursor.location = (x, -0.33, 0.692); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); named(o, 'key_w_%02d' % i)
bi = 0
for i in range(WK - 1):
    if i % 7 in (2, 6): continue                                                          # no black key after E and B
    x = x0 + (i + 0.5) * ww; o = box((ww * 0.55, 0.12, 0.024), (x, -0.39, 0.715), ebony, 0.003)
    bpy.context.scene.cursor.location = (x, -0.33, 0.715); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); named(o, 'key_b_%02d' % bi); bi += 1
bpy.context.scene.cursor.location = (0, 0, 0)
box((1.4, 0.012, 0.03), (0, -0.536, 0.68), felt, 0.002)                                   # felt strip in front of the keys
# fallboard (the mouth): hinged at the back of the key slip, closed = lies over the keys
fb = box((1.36, 0.2, 0.025), (0, -0.43, 0.745), dark, 0.006); text('JUNE & ELI', 0.035, (0, -0.43, 0.759), brass, 0.002, rot=(0, 0, 0))
o = bpy.context.selected_objects[0] if False else None
fbo = join([fb, bpy.data.objects[[n.name for n in bpy.data.objects if n.name.startswith('Text') or n.name.startswith('JUNE')][-1]]], 'fallboard', origin=(0, -0.33, 0.745))
# bench
named(box((0.9, 0.36, 0.08), (0, -1.0, 0.5), felt, 0.03), 'bench_seat'); box((0.86, 0.32, 0.06), (0, -1.0, 0.43), wood, 0.01)
for x in (-0.38, 0.38):
    for y in (-0.86, -1.14): cyl(0.025, 0.42, (x, y, 0.21), 10, wood)
export('piano')

# ---------- 2. toaster (lever + two toasts as separate parts) ----------
reset()
chrome = material('chrome', srgb(0xd8dce4), 1.0, 0.12); black = material('toaster_black', srgb(0x1a1a1a), 0, 0.5); red = material('toaster_red', srgb(0xe04a3a), 0.2, 0.3)
bread = material('toast', srgb(0xd09050), 0, 0.85); crust = material('crust', srgb(0x8a4a20), 0, 0.8)
named(box((0.34, 0.2, 0.2), (0, 0, 0.13), red, 0.05), 'toaster_body'); box((0.36, 0.22, 0.03), (0, 0, 0.035), chrome, 0.01)
for y in (-0.045, 0.045): box((0.26, 0.035, 0.012), (0, y, 0.233), black, 0.004)
named(box((0.03, 0.05, 0.03), (0.183, 0, 0.18), black, 0.008), 'lever')
for i, y in enumerate((-0.045, 0.045)):
    t = box((0.2, 0.022, 0.2), (0, y, 0.2), bread, 0.02); c = box((0.21, 0.018, 0.21), (0, y, 0.2), crust, 0.025)
    join([t, c], 'toast%d' % i, origin=(0, y, 0.2))
for x in (-0.12, 0.12): sphere(0.018, (x, -0.075, 0.012), black, 10)
export('toaster')

# ---------- 3. bicycle (wheels separate, rotate around their hub) ----------
reset()
paint = material('bike_paint', srgb(0x2a8a6a), 0.3, 0.35); tyre = material('tyre', srgb(0x1a1a1a), 0, 0.8); rim = material('rim', srgb(0xc8ccd4), 0.9, 0.25)
leather = material('saddle', srgb(0x6a3a1a), 0, 0.6); spokes = material('spoke', srgb(0xb0b4bc), 0.9, 0.3); basket = material('basket', srgb(0xc8a060), 0, 0.8)
wheel(0.34, (-0.52, 0, 0.36), tyre, rim, spokes, 'wheel_back'); wheel(0.34, (0.52, 0, 0.36), tyre, rim, spokes, 'wheel_front')
def tube(a, b, r=0.022, m=paint):
    import mathutils
    A, B = mathutils.Vector(a), mathutils.Vector(b); d = B - A
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=d.length, location=(A + B) / 2)
    o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return finish(o, m)
P = dict(bb=(-0.05, 0, 0.36), seat=(-0.18, 0, 0.82), head=(0.38, 0, 0.84), rear=(-0.52, 0, 0.36), front=(0.52, 0, 0.36))
tube(P['bb'], P['seat']); tube(P['bb'], P['head']); tube(P['seat'], (0.36, 0, 0.8)); tube(P['bb'], P['rear'], 0.014); tube(P['seat'], P['rear'], 0.014)
tube(P['head'], P['front'], 0.018); tube(P['head'], (0.36, 0, 1.0), 0.018, rim)
tube((0.36, -0.24, 1.02), (0.36, 0.24, 1.02), 0.016, rim); cyl(0.024, 0.1, (0.36, -0.27, 1.02), 10, leather, rot=(PI / 2, 0, 0)); cyl(0.024, 0.1, (0.36, 0.27, 1.02), 10, leather, rot=(PI / 2, 0, 0))
tube((-0.2, 0, 0.82), (-0.2, 0, 0.9), 0.012, rim); box((0.24, 0.12, 0.05), (-0.2, 0, 0.92), leather, 0.03)
cyl(0.07, 0.03, P['bb'], 20, rim, rot=(PI / 2, 0, 0))
box((0.28, 0.26, 0.18), (0.56, 0, 0.98), basket, 0.02)                                   # front basket (where the eyes go)
cyl(0.05, 0.03, (0.43, 0, 0.92), 16, material('bell', srgb(0xe8c040), 1.0, 0.2))        # bell
export('bicycle')

# ---------- 4. teapot ----------
reset()
china = material('china', srgb(0x7ab0e0), 0.0, 0.18); gold = material('china_gold', srgb(0xe8c050), 1.0, 0.25)
sphere(0.16, (0, 0, 0.15), china, 32, (1, 1, 0.82)); cyl(0.09, 0.03, (0, 0, 0.285), 24, gold, 0.004); sphere(0.07, (0, 0, 0.3), china, 20, (1, 1, 0.55)); sphere(0.022, (0, 0, 0.345), gold, 12)
tube = None
bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.04, radius2=0.018, depth=0.2, location=(0.2, 0, 0.2), rotation=(0, 0.9, 0)); finish(bpy.context.object, china)
arc(0.08, -PI * 0.55, PI * 0.55, (-0.17, 0, 0.16), 0.018, china, rot=(PI / 2, 0, PI))
cyl(0.1, 0.02, (0, 0, 0.01), 24, gold, 0.004)
export('teapot')

# ---------- 5. mantel clock ----------
reset()
cw = material('clock_wood', srgb(0x7a4a2a), 0, 0.4); brass = material('brass', srgb(0xd8a840), 1.0, 0.28)
box((0.42, 0.16, 0.5), (0, 0, 0.27), cw, 0.03); bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.21, depth=0.16, location=(0, 0, 0.52), rotation=(PI / 2, 0, 0)); finish(bpy.context.object, cw, 0.02)
cyl(0.16, 0.02, (0, -0.085, 0.5), 40, brass, 0.004, rot=(PI / 2, 0, 0)); box((0.48, 0.2, 0.04), (0, 0, 0.02), cw, 0.01)
export('clock')

# ---------- 6. armchair ----------
reset()
fab = material('chair_fabric', srgb(0x4a7a6a), 0, 0.95); cw = material('chair_wood', srgb(0x5a3a22), 0, 0.5)
box((0.86, 0.8, 0.24), (0, 0, 0.44), fab, 0.08); box((0.86, 0.22, 0.75), (0, 0.33, 0.85), fab, 0.1)
for x in (-0.46, 0.46): box((0.16, 0.8, 0.42), (x, 0, 0.56), fab, 0.07)
for x in (-0.36, 0.36):
    for y in (-0.32, 0.32): cyl(0.03, 0.32, (x, y, 0.16), 10, cw)
export('armchair')

# ---------- 7. floor lamp ----------
reset()
brass = material('brass', srgb(0xd8a840), 1.0, 0.28); shade = material('lampshade', srgb(0xf4dca8), 0, 0.9, emit=srgb(0xffc070), strength=1.5)
cyl(0.18, 0.03, (0, 0, 0.015), 24, brass, 0.005); cyl(0.015, 1.5, (0, 0, 0.78), 10, brass)
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.26, radius2=0.15, depth=0.3, location=(0, 0, 1.62), end_fill_type='NOTHING'); o = bpy.context.object; finish(o, shade)
md = o.modifiers.new('sol', 'SOLIDIFY'); md.thickness = 0.008
export('lamp')

# ---------- 8. mailbox on a post ----------
reset()
mb = material('mailbox', srgb(0x3a6ad0), 0.3, 0.35); post = material('post', srgb(0x6a4a2a), 0, 0.8); flag = material('mail_flag', srgb(0xe8303a), 0.2, 0.4)
box((0.09, 0.09, 1.0), (0, 0, 0.5), post, 0.01); box((0.24, 0.46, 0.2), (0, 0, 1.1), mb, 0.02)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.12, depth=0.46, location=(0, 0, 1.2), rotation=(PI / 2, 0, 0)); finish(bpy.context.object, mb)
named(box((0.02, 0.04, 0.2), (0.13, 0.12, 1.22), flag, 0.004), 'mailflag')
named(box((0.235, 0.015, 0.29), (0, -0.236, 1.13), mb, 0.01), 'maildoor')
export('mailbox')
