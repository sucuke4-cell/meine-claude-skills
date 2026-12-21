"""rain_sim_preview — preview stills for the "Rain Catcher Simulator" Roblox idea (2026-12-21).

Builds 3 small scenes in classic blocky simulator style (studs, chunky SmoothPlastic, neon only where you interact)
and renders them with Cycles CPU:
  hub      the town square: water tower (sell), terraced houses, bus stop, zone gates, rain, player with umbrella
  brollies the 5 umbrella tiers on numbered pads
  pets     3 "Puddle Pets": frog in a rubber boot, cloud snail, puddle fish in a water bubble
Run:  python rain_sim_preview.py --out <dir> [--only hub,brollies,pets] [--samples 24]
Models are previews only (not game-ready meshes yet).
"""
import sys, os, math, random, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import shard_kit as K

M = K.mat
rng = random.Random(7)


# ------------------------------------------------------------------------------------------------ small builders
def cyl(c, r, h, name, mat, sides=16, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r if r2 is None else r2, depth=h,
                          matrix=Matrix.Translation(Vector(c) + Vector((0, 0, h / 2))))
    return K._obj_from_bm(bm, name, [mat])


def bx(c, s, name, mat, rot=(0, 0, 0)):
    """Box standing on c (c = bottom centre)."""
    return K.box((c[0], c[1], c[2] + s[2] / 2), s, name, mat, rot=rot)


def roof(c, w, d, h, name, mat):
    """Gable roof prism, ridge along X, bottom centre c."""
    bm = bmesh.new()
    x0, x1 = c[0] - w / 2, c[0] + w / 2
    y0, y1 = c[1] - d / 2, c[1] + d / 2
    z0, z1 = c[2], c[2] + h
    v = [bm.verts.new(p) for p in ((x0, y0, z0), (x0, y1, z0), (x0, c[1], z1), (x1, y0, z0), (x1, y1, z0), (x1, c[1], z1))]
    for f in ((0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return K._obj_from_bm(bm, name, [mat])


def text(s, c, size, name, mat, rot=(90, 0, 0), extrude=0.08, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = s; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = "CENTER"
    ob = bpy.data.objects.new(name, cu)
    ob.location = c; ob.rotation_euler = [math.radians(a) for a in rot]
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def umbrella(c, R, canopy_mats, shaft_mat, name, ribs=8, lift=6.0, tilt=(0, 0, 0), accent=None):
    """Classic umbrella: scalloped canopy in alternating panel colours, shaft, J-handle. c = handle bottom."""
    parts = []
    top = Vector((0, 0, lift + R * 0.42))
    bm = bmesh.new()
    tv = bm.verts.new(top)
    rim = []
    for i in range(ribs * 2):
        a = math.pi * i / ribs
        rr = R if i % 2 == 0 else R * 0.93
        z = lift + (0 if i % 2 == 0 else R * 0.07)
        rim.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, z)))
    mid = []
    for i in range(ribs * 2):
        a = math.pi * i / ribs
        mid.append(bm.verts.new((math.cos(a) * R * 0.6, math.sin(a) * R * 0.6, lift + R * 0.30)))
    for i in range(ribs * 2):
        j = (i + 1) % (ribs * 2)
        panel = (i // 2) % len(canopy_mats)
        f1 = bm.faces.new((tv, mid[i], mid[j])); f1.material_index = panel
        f2 = bm.faces.new((mid[i], rim[i], rim[j], mid[j])); f2.material_index = panel
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.12)
    can = K._obj_from_bm(bm, name + "_Canopy", canopy_mats)
    parts.append(can)
    parts.append(cyl((0, 0, lift + R * 0.42 - 0.05), 0.12, 0.6, name + "_Tip", shaft_mat, sides=8))
    parts.append(cyl((0, 0, 0.9), 0.1, lift + R * 0.3 - 0.9, name + "_Shaft", shaft_mat, sides=8))
    hook = [Vector((0, 0, 1.0)), Vector((0, 0, 0.35)), Vector((0.12, 0, 0.0)), Vector((0.5, 0, -0.08)),
            Vector((0.82, 0, 0.12)), Vector((0.9, 0, 0.45))]
    parts.append(K.tube(hook, [0.16] * 6, name + "_Handle", accent or shaft_mat, sides=8))
    for i in range(ribs):        # rib tips
        a = 2 * math.pi * i / ribs
        parts.append(K.ico((math.cos(a) * R, math.sin(a) * R, lift - 0.05), 0.12, name + f"_RibTip{i}", shaft_mat))
    ob = K.join(parts, name)
    ob.rotation_euler = [math.radians(a) for a in tilt]
    ob.location = c
    return ob


def avatar(c, shirt, pants, skin="#F2C79A", name="Player", face=0):
    """Generic blocky avatar (not a Roblox default character), arm raised to hold an umbrella. c = feet."""
    x, y, z = c
    p = []
    sk = M("skin_" + skin, skin, 0.6)
    p.append(bx((x - 0.5, y, z), (0.95, 1.0, 2.0), name + "LL", M("pants_" + pants, pants)))
    p.append(bx((x + 0.5, y, z), (0.95, 1.0, 2.0), name + "LR", M("pants_" + pants, pants)))
    p.append(bx((x, y, z + 2.0), (2.0, 1.0, 2.0), name + "T", M("shirt_" + shirt, shirt)))
    p.append(bx((x - 1.5, y, z + 2.0), (0.95, 1.0, 2.0), name + "AL", sk))
    p.append(bx((x + 1.5, y, z + 3.0), (0.95, 1.0, 2.0), name + "AR", sk, rot=(0, 0, 0)))
    p.append(bx((x, y, z + 4.0), (1.3, 1.2, 1.25), name + "H", sk))
    dark = M("eyeblack", "#1B1B22", 0.3)
    for sx in (-0.28, 0.28):
        p.append(K.box((x + sx, y - 0.61, z + 4.72), (0.16, 0.04, 0.26), name + "E", dark))
    p.append(K.box((x, y - 0.61, z + 4.35), (0.42, 0.04, 0.08), name + "M", dark))
    return p


def rain(center, size, count, name, mat, seed=1):
    r = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        p = Vector((center[0] + r.uniform(-1, 1) * size[0] / 2, center[1] + r.uniform(-1, 1) * size[1] / 2,
                    center[2] + r.uniform(0, 1) * size[2]))
        L = r.uniform(0.7, 1.3)
        m = Matrix.Translation(p) @ Euler((math.radians(8), 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((0.05, 0.05, L / 2, 1))
        bmesh.ops.create_cube(bm, size=2, matrix=m)
    return K._obj_from_bm(bm, name, [mat])


def cloud(c, s, name, mat, seed=1):
    r = random.Random(seed)
    parts = []
    for i in range(7):
        parts.append(K.ico((c[0] + r.uniform(-2.2, 2.2) * s, c[1] + r.uniform(-0.8, 0.8) * s, c[2] + r.uniform(-0.3, 0.6) * s),
                           r.uniform(1.2, 1.9) * s, f"{name}{i}", mat, subdiv=2, scale=(1, 1, 0.75)))
    return K.join(parts, name)


def puddle(c, r, name, mat, seed=1):
    o = cyl(c, r, 0.06, name, mat, sides=20)
    rr = random.Random(seed)
    o.scale = (1, rr.uniform(0.55, 0.85), 1)
    return o


# ------------------------------------------------------------------------------------------------ render helpers
def setup(sky="#9EC3E6", sun_e=2.6, samples=24, res=(1280, 720)):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    try:
        sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("Sky"); sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*K.hex_rgb(sky), 1); bg.inputs[1].default_value = 1.0
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = sun_e; sun.data.angle = math.radians(12)
    sun.rotation_euler = (math.radians(42), 0, math.radians(-30)); sc.collection.objects.link(sun)
    fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", "SUN"))
    fill.data.energy = 0.8; fill.data.color = (0.8, 0.88, 1.0)
    fill.rotation_euler = (math.radians(60), 0, math.radians(160)); sc.collection.objects.link(fill)


def shoot(path, loc, target, lens=35):
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    cam = bpy.data.objects.get("Cam")
    if not cam:
        cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def studify(objs):
    for o in objs:
        if o.type != "MESH" or o.name.startswith(("Cloud", "Rain")):
            continue
        for m in o.data.materials:
            if m:
                K.apply_studs(m, studs_per_unit=1.0, strength=0.25)


# ------------------------------------------------------------------------------------------------ palette
GRASS = "#5B9A4C"; PATH = "#C9B48A"; SLATE = "#3E4452"; WATER = "#3F8FD0"; NEON = "#00E5FF"


def ground_plate(size=140):
    g = bx((0, 0, -1), (size, size, 1), "Ground", M("grass", GRASS, 0.85))
    return [g]


# ------------------------------------------------------------------------------------------------ scene 1: hub
def scene_hub(out, samples):
    K.reset(); setup(sky="#A9C4DE", sun_e=2.2, samples=samples)
    objs = ground_plate()
    pathm = M("path", PATH, 0.6)
    objs.append(bx((0, 0, -0.02), (44, 44, 0.06), "Plaza", M("plaza", "#B8B2A6", 0.5)))
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        objs.append(bx((math.sin(a) * 45, -math.cos(a) * 45, -0.03), (14 if ang % 180 == 0 else 46, 46 if ang % 180 == 0 else 14, 0.05),
                       f"Path{ang}", pathm))
    # water tower (sell) in the centre-back
    steel = M("steel", "#6F7C8A", 0.4, 0.3)
    for sx, sy in ((-3, -3), (3, -3), (-3, 3), (3, 3)):
        objs.append(cyl((sx, 10 + sy, 0), 0.45, 11, "Leg", steel, sides=8))
    objs.append(cyl((0, 10, 11), 5.5, 6, "Tank", M("tank", "#2E78C2", 0.45), sides=24))
    objs.append(cyl((0, 10, 17), 5.9, 1.8, "TankRoof", M("tankroof", "#E05A47", 0.5), sides=24, r2=0.6))
    objs.append(cyl((0, 10, 13.3), 5.62, 1.2, "TankBand", M("neon", NEON, 0.3, emit=4), sides=24))
    objs.append(text("SELL WATER", (0, 4.25, 14), 1.25, "SellTxt", M("white", "#FFFFFF", 0.4)))
    objs.append(cyl((0, 10, 0), 4.5, 0.4, "SellPad", M("neonpad", "#18D26E", 0.3, emit=2.5), sides=24))
    # terraced houses (pastel fronts, slate roofs) along the left and right
    fronts = ["#F2A7B8", "#F6D776", "#8FC9E8", "#A8DDB5", "#F4B183", "#C9B6E4"]
    slate = M("slate", SLATE, 0.7)
    for side in (-1, 1):
        for i in range(5):
            y = -16 + i * 7.2
            x = side * 28
            col = fronts[(i + (side > 0) * 3) % len(fronts)]
            objs.append(bx((x, y, 0), (7.2, 7, 8), f"House{side}{i}", M("front" + col, col, 0.7), rot=(0, 0, 90)))
            objs.append(roof((x, y, 8), 7.2, 7.8, 3.2, f"Roof{side}{i}", slate))
            # door + windows facing the plaza
            fx = x - side * 3.55
            objs.append(K.box((fx, y + 1.6, 1.6), (0.2, 1.4, 3.2), "Door", M("door", "#3B5B8C", 0.5)))
            for wy, wz in ((-1.2, 2.2), (-1.2, 5.6), (1.6, 5.6)):
                objs.append(K.box((fx, y + wy, wz), (0.2, 1.6, 1.6), "Win", M("win", "#FFE7A3", 0.3, emit=1.2)))
            objs.append(K.box((x + side * 1.5, y - 2, 10.2), (1, 1, 2.4), "Chimney", M("brick", "#8C4A3A")))
    # rotate roofs correctly: built along X -> turn 90 degrees around each house centre
    for o in [o for o in objs if o.name.startswith("Roof")]:
        me = o.data
        cx = sum(v.co.x for v in me.vertices) / len(me.vertices); cy = sum(v.co.y for v in me.vertices) / len(me.vertices)
        for v in me.vertices:
            dx, dy = v.co.x - cx, v.co.y - cy
            v.co.x, v.co.y = cx - dy, cy + dx
        o.rotation_euler = (0, 0, 0)
    # bus stop (left front)
    objs.append(bx((-15, -14, 0), (6, 0.3, 3.4), "BusBack", M("glassish", "#8DB7CF", 0.2)))
    objs.append(bx((-15, -15.3, 3.4), (6.6, 3, 0.3), "BusRoof", M("busred", "#C8323A", 0.5)))
    for sx in (-17.9, -12.1):
        objs.append(bx((sx, -15.3, 0), (0.25, 0.25, 3.4), "BusPost", steel))
    objs.append(bx((-15, -14.6, 0.9), (5, 0.9, 0.25), "Bench", M("wood", "#8A5A35")))
    # zone gates at the three exits
    gates = [((0, -38), 0, "STORM COAST", "#0D69AC", "#5CC8FF"), ((38, 0), 90, "FROST PEAK", "#80BBDB", "#BFF3FF"),
             ((-38, 0), -90, "MOONLIT MOOR", "#5B3F8C", "#C9A2FF")]
    for (gx, gy), rot, label, col, glow in gates:
        a = math.radians(rot)
        ux, uy = math.cos(a), math.sin(a)
        gm = M("gate" + col, col, 0.5)
        for s in (-1, 1):
            objs.append(bx((gx + ux * s * 8, gy + uy * s * 8, 0), (2, 2, 12), "GatePost", gm))
        beam = bx((gx, gy, 12), (18 if rot == 0 else 2, 2 if rot == 0 else 18, 2.4), "GateBeam", gm)
        objs.append(beam)
        t = text(label, (gx - uy * 1.1 * (1 if rot == 0 else 0) + (ux * 0), gy - 1.1 if rot == 0 else gy, 13.2), 1.3,
                 "GateTxt", M("glow" + glow, glow, 0.3, emit=3), rot=(90, 0, 0))
        if rot != 0:
            t.rotation_euler = (math.radians(90), 0, math.radians(-rot))
            t.location = (gx - math.copysign(1.1, gx), gy, 13.2)
        objs.append(t)
        objs.append(bx((gx, gy, -0.01), (14 if rot == 0 else 3, 3 if rot == 0 else 14, 0.12), "Barrier",
                       M("barrier" + glow, glow, 0.2, emit=1.5)))
    # lamp posts, puddles, rain barrels
    for lx, ly in ((-9, -9), (9, -9), (-9, 6), (9, 6)):
        objs.append(cyl((lx, ly, 0), 0.25, 7, "Lamp", M("lampdark", "#2C3038"), sides=8))
        objs.append(K.ico((lx, ly, 7.4), 0.8, "LampGlow", M("lampglow", "#FFD27A", emit=3)))
    pm = M("puddle", WATER, 0.05, 0.1)
    for i, (px, py, r) in enumerate(((-5, -6, 2.2), (6, -2, 1.6), (-12, 3, 2.8), (12, -18, 2.0), (3, -20, 2.4))):
        objs.append(puddle((px, py, 0.02), r, f"Puddle{i}", pm, seed=i))
    for bxp in (-6.5, 6.5):
        objs.append(cyl((bxp, 3.5, 0), 1.0, 2.0, "Barrel", M("barrel", "#7A5230", 0.7), sides=12))
        objs.append(cyl((bxp, 3.5, 1.95), 0.9, 0.08, "BarrelWater", pm, sides=12))
    # players catching rain
    players = [((-3, -12, 0), "#E8473C", "#2B3A67", ("#E8473C", "#FFFFFF")),
               ((4, -9, 0), "#2F9E5B", "#3A3A3A", ("#FFC93C", "#FFC93C")),
               ((10, -14, 0), "#7B4FC9", "#1F2B44", ("#3C8DE8", "#1E5FAF"))]
    for i, (p, shirt, pants, cols) in enumerate(players):
        objs += avatar(p, shirt, pants, name=f"P{i}")
        u = umbrella((p[0] + 1.5, p[1], p[2] + 3.4), 3.3, [M("u" + c, c, 0.5) for c in cols], M("ushaft", "#33363D", 0.4),
                     f"Umb{i}", lift=3.6)
        objs.append(u)
    # giant team umbrella with 3 small avatars under it (team bonus)
    tu = umbrella((-17, 8, 0), 7.5, [M("uT1", "#FFB000", 0.5), M("uT2", "#FF5A5F", 0.5)], M("ushaft", "#33363D"), "TeamUmb",
                  lift=9)
    objs.append(tu)
    for i, (dx, dy) in enumerate(((-2.5, -1.5), (2.2, -2), (0, 2.5))):
        objs += avatar((-17 + dx, 8 + dy, 0), ["#3CB4E8", "#F2A7B8", "#F6D776"][i], "#333C55", name=f"T{i}")
    objs.append(text("TEAM x2", (-17, 2, 14.8), 1.4, "TeamTxt", M("teamglow", "#FFE066", 0.3, emit=3)))
    # clouds and rain
    cm = M("cloud", "#E4E9F0", 0.9)
    for i, (cx, cy, cz, s) in enumerate(((-20, -5, 30, 2.6), (10, 8, 33, 3.0), (25, -25, 28, 2.2), (-5, -30, 27, 2.0),
                                          (0, 25, 34, 3.2))):
        objs.append(cloud((cx, cy, cz), s, f"Cloud{i}", cm, seed=i))
    objs.append(rain((0, -5, 0), (80, 70, 28), 2600, "Rain", M("rain", "#B9E2FF", 0.1, emit=0.6), seed=3))
    # little floating "+1" drops near the players
    for i, (dx, dz) in enumerate(((0.5, 9.8), (-1, 10.8), (1.8, 11.5))):
        objs.append(K.ico((-1.5 + dx, -12, dz), 0.35, "Drop", M("dropneon", "#4FD8FF", 0.2, emit=3), subdiv=2, scale=(0.8, 0.8, 1.25)))
    objs.append(text("+3", (0.8, -12.3, 12.4), 1.2, "Plus", M("plusw", "#FFFFFF", 0.3, emit=1)))
    studify(objs)
    a = shoot(os.path.join(out, "hub_wide.png"), (0, -72, 34), (0, -2, 4), lens=30)
    b = shoot(os.path.join(out, "hub_close.png"), (14, -30, 9), (0, -10, 5), lens=32)
    return [a, b]


# ------------------------------------------------------------------------------------------------ scene 2: umbrella tiers
def scene_brollies(out, samples):
    K.reset(); setup(sky="#A9C4DE", sun_e=2.8, samples=samples)
    objs = ground_plate(120)
    shaft = M("shaft", "#33363D", 0.4)
    tiers = [
        ("STARTER", "10", ["#E8473C", "#FFFFFF"], None, 2.6),
        ("BIG BROLLY", "40", ["#FFC93C", "#FF9F1C"], None, 3.2),
        ("STORM", "150", ["#1E3A8A", "#3C8DE8"], "#5CF2FF", 3.8),
        ("FROST", "600", ["#CDEFFF", "#80BBDB"], "#BFF3FF", 4.3),
        ("MOON GOLD", "2.5K", ["#F5C542", "#2B1F4F"], "#FFE27A", 4.9),
    ]
    xs = [-22, -11, 0, 11.5, 24]
    for i, ((name, cap, cols, glow, R), x) in enumerate(zip(tiers, xs)):
        pad = cyl((x, 0, 0), R * 0.9, 0.6, f"Pad{i}", M(f"pad{i}", "#3A3F4A", 0.6), sides=24)
        objs.append(pad)
        objs.append(K.ring((x, 0, 0.66), R * 0.9 - 0.15, 0.12, f"PadRim{i}", M(f"rim{i}", glow or "#9AA3B5", 0.3,
                                                                          emit=3 if glow else 0), sides=24, thick=0.2))
        u = umbrella((x, 0, 0.7), R, [M(f"t{i}{c}", c, 0.45) for c in cols], shaft, f"Tier{i}", lift=R * 1.6,
                     accent=M(f"acc{i}", glow, 0.3, emit=2) if glow else None)
        objs.append(u)
        if i == 2:       # storm: lightning zig-zags on top
            pts = [Vector((x - 0.6, -0.4, R * 1.6 + R * 0.55)), Vector((x + 0.3, -0.4, R * 1.6 + R * 0.95)),
                   Vector((x - 0.2, -0.4, R * 1.6 + R * 1.05)), Vector((x + 0.7, -0.4, R * 1.6 + R * 1.6))]
            objs.append(K.tube(pts, [0.14] * 4, "Bolt", M("bolt", "#5CF2FF", 0.2, emit=5), sides=5))
        if i == 3:       # frost: ice shards on the rim
            for k in range(8):
                a = 2 * math.pi * (k + 0.5) / 8
                objs.append(K.spike(Vector((x + math.cos(a) * R * 0.97, math.sin(a) * R * 0.97, 0.7 + R * 1.6 + 0.05)),
                                    Vector((0, 0, -1)), 1.1, 0.25, f"Ice{k}", M("ice", "#BFF3FF", 0.15, emit=0.8)))
        if i == 4:       # moon gold: crescent moon on top + stars
            objs.append(K.ico((x, 0, 0.7 + R * 1.6 + R * 0.42 + 1.2), 0.9, "Moon", M("moon", "#FFE27A", 0.2, emit=3), subdiv=2))
            for k in range(6):
                a = 2 * math.pi * k / 6
                objs.append(K.ico((x + math.cos(a) * R * 0.6, math.sin(a) * R * 0.6, 0.7 + R * 1.6 + R * 0.3 + 0.12), 0.2,
                                  "Star", M("star", "#FFF4B0", emit=4)))
        objs.append(bx((x, -R * 0.9 - 1.2, 0), (4.6, 0.3, 2.3), f"Sign{i}", M("sign", "#2A2F3A", 0.6)))
        objs.append(text(name, (x, -R * 0.9 - 1.4, 1.62), 0.62, f"Name{i}", M("white", "#FFFFFF", 0.4)))
        objs.append(text(f"holds {cap}", (x, -R * 0.9 - 1.4, 0.78), 0.55, f"Cap{i}", M("capc", "#4FD8FF", 0.3, emit=2)))
    studify(objs)
    return [shoot(os.path.join(out, "brollies.png"), (1, -52, 12), (1, 0, 4.5), lens=33)]


# ------------------------------------------------------------------------------------------------ scene 3: puddle pets
def big_eye(c, r, name, white=False):
    """Cute 3D eye: glossy dark ball + white highlight ball (not painted on)."""
    if white:
        return [K.ico(c, r, name, M("eyewhiteglow", "#FFFFFF", 0.2, emit=1.5), subdiv=2)]
    e = K.ico(c, r, name, M("eyeball", "#15161C", 0.08), subdiv=2)
    h = K.ico((c[0] - r * 0.35, c[1] - r * 0.75, c[2] + r * 0.4), r * 0.32, name + "H", M("eyehl", "#FFFFFF", 0.1, emit=1), subdiv=1)
    return [e, h]


def soft(objs):
    for o in objs:
        if o.type == "MESH" and o.name.split(".")[0] in ("Boot", "Frog", "SnailBody", "SnailCloud", "Fish", "Tail", "Fin"):
            for poly in o.data.polygons:
                poly.use_smooth = True
            md = o.modifiers.new("sub", "SUBSURF"); md.levels = md.render_levels = 1
    return objs


def pet_frog(x):
    p = []
    boot = M("boot", "#FFD23F", 0.35)
    p.append(K.blob([K.ell((x, 0.3, 1.4), (1.5, 1.7, 1.4)), K.ell((x, -1.2, 0.6), (1.5, 1.6, 0.65)),
                     K.ell((x, 0.3, 3.0), (1.55, 1.45, 1.6))], "Boot", boot, tris_target=1600))
    p.append(cyl((x, 0.3, 4.2), 1.6, 0.4, "BootRim", M("bootrim", "#F28C28", 0.4), sides=20))
    p.append(K.box((x, -1.0, 0.12), (3.0, 3.6, 0.25), "Sole", M("sole", "#7A4A2A")))
    green = M("frog", "#59C25A", 0.5)
    p.append(K.blob([K.ell((x, 0.2, 5.0), (1.5, 1.3, 1.15)), K.ell((x - 0.75, -0.1, 5.9), (0.55, 0.55, 0.55)),
                     K.ell((x + 0.75, -0.1, 5.9), (0.55, 0.55, 0.55))], "Frog", green, tris_target=1600))
    for s in (-1, 1):
        p += big_eye((x + s * 0.75, -0.52, 6.05), 0.36, "FrogEye")
        p.append(K.ico((x + s * 1.45, -0.6, 4.4), 0.42, "Hand", green, subdiv=2, scale=(1, 0.8, 0.6)))
    p.append(K.surface_line(p[3], [Vector((x - 0.6, -1.2, 4.75)), Vector((x, -1.35, 4.55)), Vector((x + 0.6, -1.2, 4.75))],
                            0.06, "Smile", M("smile", "#1E5A23", 0.5)))
    p.append(K.ico((x - 0.95, -1.05, 4.9), 0.22, "Blush", M("blush", "#FF8FA3", 0.6), scale=(1, 0.3, 0.7)))
    p.append(K.ico((x + 0.95, -1.05, 4.9), 0.22, "Blush2", M("blush", "#FF8FA3", 0.6), scale=(1, 0.3, 0.7)))
    return p


def pet_snail(x):
    p = []
    body = M("snailbody", "#8FB8E8", 0.4)
    p.append(K.blob([K.ell((x, 0.4, 0.55), (1.1, 2.6, 0.6)), K.ell((x, -1.7, 1.5), (0.85, 0.85, 1.3))], "SnailBody",
                    body, tris_target=1600))
    cloudm = M("snailcloud", "#FFFFFF", 0.85)
    shell = [K.ell((x, 0.9, 2.6), (1.5, 1.5, 1.4))]
    rr = random.Random(4)
    for i in range(7):
        a = 2 * math.pi * i / 7
        shell.append(K.ell((x + math.cos(a) * 1.2, 0.9 + math.sin(a) * 1.0, 2.5 + rr.uniform(-0.2, 0.7)), (0.9, 0.9, 0.85)))
    p.append(K.blob(shell, "SnailCloud", cloudm, tris_target=2400))
    for s in (-1, 1):       # eye stalks
        p.append(K.tube([Vector((x + s * 0.35, -1.8, 2.5)), Vector((x + s * 0.6, -1.9, 3.3))], [0.13, 0.11], "Stalk", body))
        p += big_eye((x + s * 0.62, -1.95, 3.5), 0.3, "SnailEye")
    p.append(K.surface_line(p[0], [Vector((x - 0.35, -2.5, 1.35)), Vector((x, -2.62, 1.2)), Vector((x + 0.35, -2.5, 1.35))],
                            0.05, "SnailSmile", M("smile2", "#4A5A78", 0.5)))
    rain_m = M("snailrain", "#7FD3FF", 0.1, emit=1.2)
    for i in range(9):
        p.append(K.ico((x + rr.uniform(-1.6, 1.6), 0.9 + rr.uniform(-1, 1), rr.uniform(0.3, 1.2) + 0.0 + 0.4), 0.12, "SR",
                       rain_m, scale=(0.7, 0.7, 1.6)))
    return p


def pet_fish(x):
    p = []
    bubble_m = bpy.data.materials.new("bubble"); bubble_m.use_nodes = True
    b = bubble_m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*K.hex_rgb("#E2F7FF"), 1)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Transmission Weight"].default_value = 0.9
    b.inputs["IOR"].default_value = 1.2
    bubble_m["studs"] = 1
    p.append(K.ico((x, 0, 3.0), 2.4, "Bubble", bubble_m, subdiv=3))
    fish = M("fish", "#FF8A3D", 0.35, emit=0.25)
    p.append(K.blob([K.ell((x, 0, 3.0), (1.2, 0.8, 0.95))], "Fish", fish, tris_target=900))
    p.append(K.blob([K.ell((x + 1.35, 0, 3.0), (0.25, 0.5, 0.75))], "Tail", M("fin", "#FFB347", 0.45), tris_target=300))
    p.append(K.blob([K.ell((x + 0.1, 0, 3.85), (0.5, 0.15, 0.35))], "Fin", M("fin", "#FFB347"), tris_target=200))
    p += big_eye((x - 0.55, -0.6, 3.2), 0.28, "FishEye")
    p.append(K.ico((x - 1.15, -0.25, 2.9), 0.16, "Mouth", M("mouth", "#8C2E1E"), scale=(0.6, 1, 1)))
    for i, (dx, dz, r) in enumerate(((0.9, 4.6, 0.25), (1.3, 5.2, 0.18), (0.6, 5.6, 0.13))):
        p.append(K.ico((x + dx, -0.4, dz), r, "MiniBubble", bubble_m, subdiv=2))
    p.append(cyl((x, 0, 0), 1.5, 0.6, "Stand", M("stand", "#3A3F4A"), sides=20))
    return p


def scene_pets(out, samples):
    K.reset(); setup(sky="#A9C4DE", sun_e=3.0, samples=samples)
    objs = ground_plate(80)
    specs = [(-9, pet_frog, "BOOT FROG", "Common", "#9AA3B5"),
             (0, pet_snail, "CLOUD SNAIL", "Rare", "#3C8DE8"),
             (9, pet_fish, "PUDDLE FISH", "Epic", "#B06CFF")]
    for x, fn, name, rarity, col in specs:
        objs += soft(fn(x))
        objs.append(cyl((x, -0.3, 0), 3.4, 0.3, "PetPad", M("pad", "#3A3F4A", 0.6), sides=28))
        objs.append(K.ring((x, -0.3, 0.36), 3.2, 0.12, "PetRing", M("rar" + col, col, 0.3, emit=2.5), sides=28, thick=0.2))
        objs.append(text(name, (x, -0.5, 7.6), 0.8, "PetName", M("white", "#FFFFFF", 0.4, emit=0.6)))
        objs.append(text(rarity, (x, -0.5, 6.75), 0.6, "Rarity", M("rar" + col, col, 0.3, emit=2.5)))
    studify([o for o in objs if o.name.startswith(("Ground", "PetPad"))])   # pets stay smooth, no studs
    return [shoot(os.path.join(out, "pets.png"), (0, -31, 8), (0, 0, 4.0), lens=36)]


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out/rain_sim")
    ap.add_argument("--only", default="hub,brollies,pets")
    ap.add_argument("--samples", type=int, default=24)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    for s in a.only.split(","):
        print(s, {"hub": scene_hub, "brollies": scene_brollies, "pets": scene_pets}[s](a.out, a.samples))
