"""Blender (headless) — detailed props for the Roblox fight scene.
Run:  blender -b -P make_fight_props.py -- <out_dir>
Makes 6 models in Roblox stud units (1 Blender unit = 1 stud; Roblox scale is fixed after import),
renders a preview PNG of each + a group shot, and exports one GLB per model (colours as plain materials, no textures).
Front of every model = -Y in Blender.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.abspath("fight_props")
os.makedirs(OUT, exist_ok=True)
random.seed(7)

# ---------- scene reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"


def mat(name, rgb, rough=0.6, metal=0.0, emit=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 3.0
    return m


def srgb(r, g, b):  # 0-255 sRGB -> linear
    f = lambda c: (c / 255 / 12.92) if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b))


M_HOOD = mat("HoodFabric", srgb(30, 32, 40), 0.9)
M_HOOD_IN = mat("HoodLining", srgb(18, 19, 24), 0.95)
M_SCARF = mat("ScarfGlow", srgb(40, 130, 255), 0.5, emit=srgb(20, 90, 220))
M_SCARF.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.6
M_PAD = mat("PadMetal", srgb(110, 24, 28), 0.35, 0.8)
M_RIVET = mat("RivetGold", srgb(200, 160, 80), 0.3, 1.0)
M_BAND = mat("BandCloth", srgb(236, 236, 236), 0.8)
M_HAIR = mat("HairBlack", srgb(22, 20, 24), 0.7)
M_STONE = mat("PillarStone", srgb(118, 114, 122), 0.9)
M_STONE_D = mat("PillarStoneDark", srgb(78, 75, 82), 0.95)
M_IRON = mat("BrazierIron", srgb(45, 38, 34), 0.5, 0.9)
M_EMBER = mat("BrazierEmber", srgb(255, 120, 40), 0.5, emit=srgb(255, 110, 30))
M_CRATER = mat("CraterStone", srgb(70, 72, 80), 0.95)
M_CRACK = mat("CraterCrack", srgb(30, 30, 34), 1.0)


def obj_from_bm(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def add_mod(o, kind, **kw):
    m = o.modifiers.new(kind.lower(), kind)
    for k, v in kw.items():
        setattr(m, k, v)
    return m


def apply_all(o):
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name; o.data.name = name
    return o


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True


# ---------- 1. Hero hood (fits a 1.2-stud cube head centred at origin) ----------
def make_hood():
    # soft shell around the head: face opening at -Y, point at the back-top, drapes onto the shoulders
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0)
    h = bpy.context.active_object
    h.name = h.data.name = "HeroHood"
    bm = bmesh.new(); bm.from_mesh(h.data)
    for v in bm.verts:
        x, y, z = v.co
        v.co.x = x * 0.9
        v.co.y = y * 0.92 + (0.35 * max(0, y) * max(0, z) ** 1.5)          # back-top point
        v.co.z = z * 0.92 - (0.35 if z < -0.2 and y > -0.2 else 0) * (-z)   # drape down at the back/sides
    opening = [f for f in bm.faces if f.calc_center_median().y < -0.45 and -0.62 < f.calc_center_median().z < 0.6]
    bmesh.ops.delete(bm, geom=opening, context="FACES")
    below = [f for f in bm.faces if f.calc_center_median().z < -0.95]
    bmesh.ops.delete(bm, geom=below, context="FACES")
    bm.to_mesh(h.data); bm.free()
    h.location = (0, 0.05, 0.08)
    add_mod(h, "SOLIDIFY", thickness=0.08, offset=1)
    add_mod(h, "SUBSURF", levels=1, render_levels=1)
    apply_all(h)
    h.data.materials.append(M_HOOD)
    smooth(h)
    return h


# ---------- 2. Hero scarf (neck ring + flowing tail), torso top at z=0 ----------
def make_scarf():
    bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.2, major_segments=40, minor_segments=12)
    ring = bpy.context.active_object
    ring.scale = (1.55, 0.92, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    # wobble so it looks wrapped
    for v in ring.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        v.co.z += 0.05 * math.sin(a * 3)
    ring.data.materials.append(M_SCARF)
    # tail: a long strip bent backwards and down
    bpy.ops.mesh.primitive_plane_add(size=1)
    t = bpy.context.active_object
    t.scale = (0.5, 2.4, 1)
    bpy.ops.object.transform_apply(scale=True)
    add_mod(t, "SUBSURF", levels=4, subdivision_type="SIMPLE")
    apply_all(t)
    for v in t.data.vertices:
        u = min(1.0, max(0.0, (v.co.y + 1.2) / 2.4))  # 0..1 along tail (clamped: tiny negatives broke u ** 1.6)
        # leaves the back of the ring, flies back and down like in wind
        v.co.y = 0.5 + 1.5 * u
        v.co.z = 0.05 - 1.1 * u ** 1.6 + 0.14 * math.sin(u * 7)
        v.co.x += 0.3 + 0.25 * math.sin(u * 4)
        if u > 0.93:  # frayed end
            v.co.y += random.uniform(-0.05, 0.06)
    add_mod(t, "SOLIDIFY", thickness=0.06)
    apply_all(t)
    t.data.materials.append(M_SCARF)
    o = join([ring, t], "HeroScarf")
    smooth(o)
    return o


# ---------- 3. Rival shoulder pad (3 overlapping lames + rivets), sits on a 1x2x1 arm top ----------
def make_pad():
    parts = []
    for i in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=0.78)
        s = bpy.context.active_object
        bm = bmesh.new(); bm.from_mesh(s.data)
        cut = [v for v in bm.verts if v.co.z < 0.05]
        bmesh.ops.delete(bm, geom=cut, context="VERTS")
        bm.to_mesh(s.data); bm.free()
        s.scale = (1.0 - i * 0.08, 0.95 - i * 0.06, 0.55)
        s.location = (0.08 * i, 0, -0.18 * i)
        s.rotation_euler = (0, math.radians(18 + i * 8), 0)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        add_mod(s, "SOLIDIFY", thickness=0.07, offset=1)
        add_mod(s, "BEVEL", width=0.02, segments=2)
        apply_all(s)
        s.data.materials.append(M_PAD)
        smooth(s)
        parts.append(s)
    for k in range(7):
        a = math.radians(-60 + k * 20)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.055,
                                             location=(0.55 * math.cos(a) + 0.12, 0.55 * math.sin(a) * 0.8, 0.28))
        r = bpy.context.active_object
        r.data.materials.append(M_RIVET)
        parts.append(r)
    return join(parts, "RivalPad")


# ---------- 4. Rival hair + headband with knot and tails (1.2-stud head at origin) ----------
def make_rival_head():
    parts = []
    bpy.ops.mesh.primitive_cube_add(size=1)
    b = bpy.context.active_object
    b.scale = (1.3, 1.3, 0.24); b.location = (0, 0, 0.32)
    bpy.ops.object.transform_apply(location=True, scale=True)
    bm = bmesh.new(); bm.from_mesh(b.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) > 0.9], context="FACES")
    bm.to_mesh(b.data); bm.free()
    add_mod(b, "SOLIDIFY", thickness=0.05, offset=1)
    add_mod(b, "BEVEL", width=0.03, segments=2)
    apply_all(b)
    b.data.materials.append(M_BAND); parts.append(b)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(0, 0.7, 0.32))
    k = bpy.context.active_object; k.scale = (1.3, 0.8, 1); k.data.materials.append(M_BAND); parts.append(k)
    for side in (-1, 1):
        bpy.ops.mesh.primitive_plane_add(size=1)
        t = bpy.context.active_object
        t.scale = (0.18, 0.9, 1); bpy.ops.object.transform_apply(scale=True)
        add_mod(t, "SUBSURF", levels=3, subdivision_type="SIMPLE"); apply_all(t)
        for v in t.data.vertices:
            u = (v.co.y + 0.45) / 0.9
            v.co.y = 0.75 + 0.55 * u
            v.co.z = 0.3 - 0.75 * u * u + 0.05 * math.sin(u * 8 + side)
            v.co.x += side * (0.08 + 0.25 * u)
        add_mod(t, "SOLIDIFY", thickness=0.04); apply_all(t)
        t.data.materials.append(M_BAND); parts.append(t)
    # hair cap + spikes
    bpy.ops.mesh.primitive_cube_add(size=1)
    cap = bpy.context.active_object
    cap.scale = (1.32, 1.32, 0.42); cap.location = (0, 0.03, 0.62)
    bpy.ops.object.transform_apply(location=True, scale=True)
    add_mod(cap, "BEVEL", width=0.1, segments=3); apply_all(cap)
    cap.data.materials.append(M_HAIR); parts.append(cap)
    # swept-back spikes (anime style): long flattened cones lying back over the cap
    for i, (x, z, ln, tilt) in enumerate(((0.0, 0.86, 1.15, 62), (-0.35, 0.82, 1.0, 66), (0.35, 0.82, 1.0, 66),
                                          (-0.55, 0.65, 0.8, 75), (0.55, 0.65, 0.8, 75), (-0.18, 0.9, 0.9, 50), (0.2, 0.9, 0.85, 52))):
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.26, depth=ln, location=(0, 0, 0))
        c = bpy.context.active_object
        c.scale = (1.0, 0.55, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        for v in c.data.vertices:  # move pivot to the cone base
            v.co.z += ln / 2
        c.rotation_euler = (math.radians(tilt), 0, math.radians(-x * 40))
        c.location = (x, -0.15, z)
        c.data.materials.append(M_HAIR); parts.append(c)
    return join(parts, "RivalHeadGear")


# ---------- 5. Pillar with fluted shaft + brazier (3 x 18 studs, base at z=0) ----------
def make_pillar():
    parts = []
    bpy.ops.mesh.primitive_cube_add(size=1)
    base = bpy.context.active_object; base.scale = (3.6, 3.6, 1.0); base.location = (0, 0, 0.5)
    bpy.ops.object.transform_apply(location=True, scale=True)
    add_mod(base, "BEVEL", width=0.12, segments=2); apply_all(base)
    base.data.materials.append(M_STONE_D); parts.append(base)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.25, depth=14, location=(0, 0, 8))
    sh = bpy.context.active_object
    for v in sh.data.vertices:  # flutes
        a = math.atan2(v.co.y, v.co.x)
        r = 1.25 - 0.12 * (0.5 + 0.5 * math.cos(a * 12))
        v.co.x, v.co.y = r * math.cos(a), r * math.sin(a)
    add_mod(sh, "BEVEL", width=0.05, segments=1); apply_all(sh)
    sh.data.materials.append(M_STONE); parts.append(sh)
    # chips: a few missing chunks via displaced verts
    for v in sh.data.vertices:
        if random.random() < 0.04:
            v.co.x *= 0.93; v.co.y *= 0.93
    for z, s in ((15.2, 3.2), (15.8, 3.6)):
        bpy.ops.mesh.primitive_cube_add(size=1)
        c = bpy.context.active_object; c.scale = (s, s, 0.6); c.location = (0, 0, z)
        bpy.ops.object.transform_apply(location=True, scale=True)
        add_mod(c, "BEVEL", width=0.1, segments=2); apply_all(c)
        c.data.materials.append(M_STONE_D); parts.append(c)
    # brazier bowl on three legs
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.7, radius2=1.3, depth=0.9, location=(0, 0, 17.0))
    bowl = bpy.context.active_object
    add_mod(bowl, "SOLIDIFY", thickness=0.12); apply_all(bowl)
    bowl.data.materials.append(M_IRON); parts.append(bowl)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.3, minor_radius=0.08, location=(0, 0, 17.45))
    rim = bpy.context.active_object; rim.data.materials.append(M_IRON); parts.append(rim)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.15, depth=0.1, location=(0, 0, 17.3))
    emb = bpy.context.active_object; emb.data.materials.append(M_EMBER); parts.append(emb)
    for k in range(3):
        a = k * 2 * math.pi / 3
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=1.1,
                                            location=(0.9 * math.cos(a), 0.9 * math.sin(a), 16.55))
        l = bpy.context.active_object
        l.rotation_euler = (math.cos(a + math.pi / 2) * 0.35, math.sin(a + math.pi / 2) * -0.35, 0)
        l.data.materials.append(M_IRON); parts.append(l)
    o = join(parts, "ArenaPillar")
    return o


# ---------- 6. Impact crater (12 studs wide, top of rim at ~0.6) ----------
def make_crater():
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=96, y_subdivisions=96, size=12)
    g = bpy.context.active_object
    for v in g.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        a = math.atan2(v.co.y, v.co.x)
        noise = 0.06 * math.sin(a * 7 + r * 3) + 0.04 * math.sin(a * 13 - r * 5)
        if r < 3.2:
            v.co.z = -0.55 * (1 - (r / 3.2) ** 2) + noise
        elif r < 4.6:
            v.co.z = 0.45 * math.sin((r - 3.2) / 1.4 * math.pi) + noise
        else:
            v.co.z = noise * 0.3 * max(0, 1 - (r - 4.6) / 1.4)
    g.data.materials.append(M_CRATER)
    smooth(g)
    # radial cracks: thin dark wedges sitting on the surface
    cracks = []
    for k in range(9):
        a = k * 2 * math.pi / 9 + random.uniform(-0.2, 0.2)
        ln = random.uniform(2.2, 3.6)
        bpy.ops.mesh.primitive_cube_add(size=1)
        c = bpy.context.active_object
        c.scale = (ln, 0.09, 0.08)
        c.rotation_euler = (0, 0, a)
        c.location = ((3.6 + ln / 2) * math.cos(a), (3.6 + ln / 2) * math.sin(a), 0.03)
        c.data.materials.append(M_CRACK)
        cracks.append(c)
    # loose rocks on the rim
    for k in range(14):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(3.4, 5.2)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.15, 0.4),
                                              location=(r * math.cos(a), r * math.sin(a), 0.3))
        s = bpy.context.active_object
        s.scale = (1, random.uniform(0.6, 1), random.uniform(0.5, 0.8))
        s.data.materials.append(M_STONE_D)
        cracks.append(s)
    return join([g] + cracks, "ImpactCrater")


MAKERS = [make_hood, make_scarf, make_pad, make_rival_head, make_pillar, make_crater]
objs = []
for mk in MAKERS:
    bpy.ops.object.select_all(action="DESELECT")
    o = mk()
    for m in list(o.modifiers):
        pass
    objs.append(o)

# ---------- report triangles + size ----------
report = []
for o in objs:
    o.data.calc_loop_triangles()
    tris = len(o.data.loop_triangles)
    ws = [o.matrix_world @ v.co for v in o.data.vertices]
    size = [max(p[i] for p in ws) - min(p[i] for p in ws) for i in range(3)]
    report.append(f"{o.name}: {tris} tris, size {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} studs")
with open(os.path.join(OUT, "report.txt"), "w") as f:
    f.write("\n".join(report))
print("\n".join(report))

# ---------- export one GLB per model ----------
for o in objs:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    old = o.location.copy(); o.location = (0, 0, 0)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, o.name + ".glb"), export_format="GLB",
                              use_selection=True, export_apply=True)
    o.location = old

# ---------- preview renders ----------
eng = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
scene.render.engine = eng
scene.render.resolution_x = 900; scene.render.resolution_y = 900
scene.render.film_transparent = False
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.12, 0.13, 0.17, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
try:
    scene.view_settings.view_transform = "AgX"
except Exception:
    pass

cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scene.collection.objects.link(cam); scene.camera = cam
for name, loc, energy, col in (("Key", (4, -5, 6), 900, (1, 0.92, 0.85)), ("Rim", (-5, 4, 5), 700, (0.6, 0.75, 1)), ("Fill", (-4, -4, 2), 250, (1, 1, 1))):
    L = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); L.data.energy = energy; L.data.size = 4; L.data.color = col
    scene.collection.objects.link(L)
    L["base"] = loc


def frame(objs_in_shot, out_png, yaw=-35, pitch=22):
    pts = [o.matrix_world @ Vector(c) for o in objs_in_shot for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2; rad = (hi - lo).length / 2
    d = rad / math.tan(math.radians(22)) * 1.05
    yr, pr = math.radians(yaw), math.radians(pitch)
    cam.location = ctr + Vector((math.sin(yr) * math.cos(pr), -math.cos(yr) * math.cos(pr), math.sin(pr))) * d
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens_unit = "FOV"; cam.data.angle = math.radians(44)
    for L in [o for o in scene.objects if o.type == "LIGHT"]:
        L.location = ctr + Vector(L["base"]) * max(rad, 1) * 0.6
        L.rotation_euler = (ctr - L.location).to_track_quat("-Z", "Y").to_euler()
        L.data.energy = {"Key": 900, "Rim": 700, "Fill": 250}[L.name] * max(rad, 1) ** 2 * 0.25
    for o in objs:
        o.hide_render = o not in objs_in_shot
    scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)


for o in objs:
    frame([o], os.path.join(OUT, f"preview_{o.name}.png"))

# ---------- assembled previews on R6 block bodies (bodies are NOT exported) ----------
M_SKIN_H = mat("SkinHero", srgb(176, 122, 90), 0.7)
M_SKIN_R = mat("SkinRival", srgb(205, 158, 128), 0.7)
M_DARK = mat("HoodieDark", srgb(32, 34, 40), 0.85)
M_PANTS = mat("PantsBlue", srgb(45, 48, 60), 0.85)
M_RED = mat("JacketRed", srgb(150, 28, 32), 0.7)
M_BLACK = mat("PantsBlack", srgb(28, 26, 30), 0.85)
M_EYE_B = mat("EyeBlue", srgb(80, 190, 255), 0.4, emit=srgb(80, 190, 255))
M_EYE_R = mat("EyeRed", srgb(255, 60, 50), 0.4, emit=srgb(255, 60, 50))


def block(size, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    b = bpy.context.active_object; b.scale = size
    b.data.materials.append(m)
    return b


def body(x0, skin, top, pants, eye):
    bs = [block((1.2, 1.2, 1.2), (x0, 0, 0), skin), block((2, 1, 2), (x0, 0, -1.6), top),
          block((1, 1, 2), (x0 + 1.5, 0, -1.6), top), block((1, 1, 2), (x0 - 1.5, 0, -1.6), top),
          block((1, 1, 2), (x0 + 0.5, 0, -3.6), pants), block((1, 1, 2), (x0 - 0.5, 0, -3.6), pants)]
    for ex in (-0.27, 0.27):
        bs.append(block((0.26, 0.05, 0.12), (x0 + ex, -0.61, 0.08), eye))
    return bs


def inst(o, loc, sx=1.0):
    c = o.copy(); scene.collection.objects.link(c)
    c.location = loc; c.scale = (sx, 1, 1)
    return c


by = {o.name: o for o in objs}
hero = body(0, M_SKIN_H, M_DARK, M_PANTS, M_EYE_B) + [inst(by["HeroHood"], (0, 0, 0)), inst(by["HeroScarf"], (0, 0, -0.6))]
rival = body(0, M_SKIN_R, M_RED, M_BLACK, M_EYE_R) + [inst(by["RivalHeadGear"], (0, 0, 0)),
                                                     inst(by["RivalPad"], (1.45, 0, -0.75)), inst(by["RivalPad"], (-1.45, 0, -0.75), -1.0)]
objs = objs + hero + rival  # so frame() can hide them


def frame2(shot, png, yaw, pitch=15):
    frame(shot, png, yaw, pitch)


frame2(hero, os.path.join(OUT, "assembled_Hero_front.png"), -30)
frame2(hero, os.path.join(OUT, "assembled_Hero_back.png"), 150)
frame2(rival, os.path.join(OUT, "assembled_Rival_front.png"), -30)
frame2(rival, os.path.join(OUT, "assembled_Rival_back.png"), 150)
print("DONE", OUT)
