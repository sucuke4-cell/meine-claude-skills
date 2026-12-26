"""The show picture: the sword stands in a rock under a full moon. python moonmoth_scene.py FOLDER_OF_MOONMOTH OUT.png [scale] [samples]
The same place for a film in the browser: python moonmoth_scene.py FOLDER_OF_MOONMOTH STAGE_FOLDER --stage   -> stage.glb with baked moonlight, pictures, stage.json"""
import math, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(D, "..", "kit"), D, os.path.join(D, "..", "..", "..", "video-studio", "scene_kit")]
STAGE = "--stage" in sys.argv; sys.argv = [a for a in sys.argv if a != "--stage"]
import bpy, json; from mathutils import Vector as V, Matrix, noise
from breach import mesh, glow, streaks, web, crack_mesh, lin
import moonmoth_art as A
from PIL import Image
SRC, OUT = sys.argv[1:3]; SC = float(sys.argv[3]) if len(sys.argv) > 3 else .4; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 16; OUT = os.path.abspath(OUT); r = np.random.RandomState(3)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(SRC + "/Moonmoth.blend")); sc = bpy.context.scene; root = bpy.data.objects["Weapon"]; TOP = 1.05
for m in bpy.data.materials:
    if m.name.startswith("Moonmoth"): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5
M = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1)))                    # blade down, flat side to the camera
root.matrix_world = Matrix.Translation((0, 0, TOP + 4.75)) @ Matrix.Rotation(math.radians(-7), 4, "Y") @ Matrix.Rotation(math.radians(24), 4, "Z") @ M; bpy.context.view_layer.update()

def nmat(name, col, dark, rough, scale, bump, coat=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; N, L = n.nodes.new, n.links.new; p = n.nodes["Principled BSDF"]; t, rp, b, g = N("ShaderNodeTexNoise"), N("ShaderNodeValToRGB"), N("ShaderNodeBump"), N("ShaderNodeTexCoord"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 9; t.inputs["Roughness"].default_value = .62; L(g.outputs["Object"], t.inputs[0]); L(t.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[1].position = .36, .66; e[0].color, e[1].color = lin(dark), lin(col); L(rp.outputs[0], p.inputs["Base Color"]); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .12; L(t.outputs[0], b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"]); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; return m
ROCK = nmat("rock", "5C6684", "20243A", .55, 1.7, .8, .15); GROUND = nmat("ground", "27363F", "10171F", .95, 1.2, .5); GRASS = nmat("grass", "3F7A6C", "1C4048", .7, .8, 0); MOSS = nmat("moss", "3E7F66", "1D4746", .9, 6, .6)
def hill(x, y): return .35 * noise.noise(V((x * .22, y * .22, 1))) + .10 * noise.noise(V((x * .9, y * .9, 5))) - .10
nx = 70; g = [(x, y, hill(x, y) - .012 * max(0, y) ** 1.5) for y in np.linspace(-9, 24, nx) for x in np.linspace(-14, 14, nx)]; mesh("ground", g, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nx - 1) for i in range(nx - 1)], GROUND, True)
def rock(c, s, seed, mat=ROCK, sub=5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object
    for v in o.data.vertices:
        p = v.co.copy(); q = p * 1.15 + V((seed * 7.1, 3, 1)); d = 1 + .34 * noise.noise(q) + .13 * noise.noise(q * 2.7) + .05 * noise.noise(q * 7); cell = noise.voronoi(q * 1.3)[0]; d -= .22 * max(0, .35 - (cell[1] - cell[0])); p = p * d; p.z = min(p.z, .80 + .05 * noise.noise(q * 2)); v.co = V((p.x * s[0], p.y * s[1], p.z * s[2]))
    o.location = c; o.data.materials.append(mat); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(38)); return o
big = rock((.35, .1, .12), (1.75, 1.35, 1.12), 1); [rock((x, y, hill(x, y) + .05), (s, s * .9, s * .7), 3 + i, sub=4) for i, (x, y, s) in enumerate(((-2.3, -.5, .55), (2.6, .6, .7), (1.75, -1.5, .42), (-1.45, -1.55, .30), (-3.6, 1.8, .9), (4.2, 3.0, 1.1), (.4, -2.1, .2)))]
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def onrock(x, y):
    ok, p, n, *_ = big.ray_cast(big.matrix_world.inverted() @ V((x, y, 6)), V((0, 0, -1))); return None if not ok else (big.matrix_world @ p + V((0, 0, .008)), n)
tip = root.matrix_world @ V((0, 4.65, 0)); crack_mesh("cracks", [web(5, 10, 1.05, 3)], lambda x, y: onrock(tip.x + x, tip.y + y * .9), 1.0, .013, glow("crack", "7DF5CF", 7))
# grass and small flowers of light
v, f = [], []
for i in range(9000):
    x, y = (r.rand() - .5) * 15, -6 + 15 * r.rand() ** 1.2
    if math.hypot((x - .35) / 1.65, (y - .1) / 1.3) < 1: continue
    z = hill(x, y) - .012 * max(0, y) ** 1.5 - .02; h = (.14 + .30 * r.rand() ** 2) * (1.15 if noise.noise(V((x * .7, y * .7, 9))) > 0 else .6); a = r.rand() * 6.28; w = .011 + .010 * r.rand(); bx, by = .32 * h * math.cos(a) + .10 * h, .32 * h * math.sin(a); sx, sy = -math.sin(a) * w, math.cos(a) * w; k = len(v)
    v += [(x - sx, y - sy, z), (x + sx, y + sy, z), (x + bx * .4 + sx * .7, y + by * .4 + sy * .7, z + h * .6), (x + bx * .4 - sx * .7, y + by * .4 - sy * .7, z + h * .6), (x + bx, y + by, z + h)]; f += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
mesh("grass", v, f, GRASS)
def tuft_line(n, seed):
    q = np.random.RandomState(seed); L = []
    for _ in range(n): x, y = (q.rand() - .5) * 11, -4.5 + 9 * q.rand(); z = hill(x, y); (math.hypot((x - .35) / 1.8, (y - .1) / 1.45) > 1) and L.append(V((x, y, z + .22 + .16 * q.rand())))
    return L
buds = tuft_line(70, 5); streaks("stems", [(p - V((0, 0, .34)), p, .006) for p in buds], GRASS); streaks("buds", [(p, p + V((0, 0, .035)), .020 + .012 * r.rand()) for p in buds], glow("bud", "9BFFE0", 5))

# ------------------------------------------------------------ sky: moon with seas, thin clouds, stars, mountains
def picture(name, a, strength):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=True, float_buffer=True); im.pixels.foreach_set(a[::-1].astype("f4").ravel()); im.pack(); m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); N, L = n.nodes.new, n.links.new; t, e, tr, mx, o = N("ShaderNodeTexImage"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial"); t.image = im; L(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = strength; L(t.outputs[1], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
CARDS = []
def card(name, c, w, h, mat, X=(1, 0, 0), Z=(0, 0, 1)):
    CARDS.append(dict(name=name, at=list(c), w=w, h=h, image=mat.name))
    c, X, Z = V(c), V(X), V(Z); o = mesh(name, [c - X * w - Z * h, c + X * w - Z * h, c + X * w + Z * h, c - X * w + Z * h], [(0, 1, 2, 3)], mat); o.data.uv_layers.new().data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); o.visible_shadow = o.visible_diffuse = False; return o
def fbm(n, seed, base=4, oct=6, sx=1.):
    q = np.random.RandomState(seed); a = np.zeros((n, n))
    for k in range(oct): b = base * 2 ** k; a += np.asarray(Image.fromarray((q.rand(b, max(2, int(b * sx))) * 255).astype("u1")).resize((n, n), Image.BICUBIC)) / 255 * .55 ** k
    return (a - a.min()) / np.ptp(a)
n = 1024; y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j]; d = np.hypot(x, y); s = np.clip((fbm(n, 4, 3) - .52) * 5, 0, 1); body = .92 - .30 * s - .10 * fbm(n, 8, 24, 3)
q = np.random.RandomState(2)
for _ in range(130):
    a, R_ = q.rand() * 6.28, .93 * math.sqrt(q.rand()); cr = .012 + .05 * q.rand() ** 3; dd = np.hypot(x - R_ * math.cos(a), y - R_ * math.sin(a)) / cr; body += .10 * np.exp(-((dd - 1) / .22) ** 2) - .07 * (dd < .9)
body *= .80 + .20 * np.sqrt(np.clip(1 - d * d, 0, 1)); moon = np.stack([body ** 1.7 * .80, body ** 1.5 * .98, body ** 1.4 * 1.0, np.clip((1 - d) * 180, 0, 1)], -1); card("moon", (.55, 40, 14.5), 8.6, 8.6, picture("moon", moon, .62))
halo = np.exp(-(d / .46) ** 2) * .55 + np.exp(-(d / .24) ** 2) * .3; card("halo", (.55, 41, 14.5), 30, 30, picture("halo", np.stack([halo * .25, halo * .62, halo * .78, np.clip(halo, 0, 1) * np.clip((1 - d) * 4, 0, 1)], -1), .7))
cl = fbm(n, 11, 3, 6, .5) * np.clip(1 - np.abs(y) ** 2, 0, 1) * np.clip((1 - np.abs(x)) * 4, 0, 1); al = np.clip((cl - .42) * 2.2, 0, 1) ** 1.3
for c, w, h, k in (((-7, 36, 8.5), 15, 3.0, .75), ((9, 37, 20.5), 14, 2.6, .55), ((2, 30, 5.5), 22, 3.6, .8)): card("cloud", c, w, h, picture("cloud", np.stack([.16 + .25 * cl, .27 + .38 * cl, .40 + .42 * cl, al * k], -1), .55))
stars = [V(((q.rand() - .5) * 60, 45, 2 + 40 * q.rand())) for _ in range(420)]; streaks("stars", [(p, p + V((0, 0, .03)), .018 + .045 * q.rand() ** 4) for p in stars], glow("star", "DFF6FF", 2.5))
for k, (yy, hh, col) in enumerate(((34, 5.2, "20395A"), (28, 3.4, "152A45"))):
    P = [(xx, yy, 1.0 + hh * (.35 + .8 * abs(noise.noise(V((xx * .11, k * 9 + 2, 0)))) + .16 * noise.noise(V((xx * .5, k, 3))))) for xx in np.linspace(-32, 32, 160)]; mesh("mountain", P + [(p[0], yy, -6) for p in P], [(i, i + 1, 161 + i, 160 + i) for i in range(159)], glow("mt", col, .55))
fog = fbm(n, 21, 2, 5, .6) * np.clip(1 - y * y, 0, 1) ** 1.2 * np.clip((1 - np.abs(x)) * 3, 0, 1)
for c, w, h, k in (((-1, 9, .9), 14, 1.9, .55), ((2, 4.2, .35), 10, 1.1, .32), ((-2, -2.6, -.05), 8, .55, .16)): card("mist", c, w, h, picture("mist", np.stack([.35 * np.ones_like(fog), .62 * np.ones_like(fog), .72 * np.ones_like(fog), np.clip(fog * 1.3 - .25, 0, 1) * k], -1), .5))

# ------------------------------------------------------------ small moths, drawn with the same wings
def mothpic():
    P = 200; im = Image.new("RGBA", (int(4 * P), int(2.1 * P))); [im.alpha_composite(a, (int((y0 + 1.3) * P), int((2.1 - z1) * P))) for name, y0, y1, z1, poly in (("hind", -1.3, 1.4, 1.6, [A.HIND_ROOT] + A.HIND), ("fore", 1.0, 2.6, 2.1, [A.FORE_ROOT] + A.FORE)) for a in [cut(name, y0, y1, z1, poly, P)]]; return np.asarray(im) / 255.
def cut(name, y0, y1, z1, poly, P):
    from PIL import ImageDraw
    a = Image.open(f"{SRC}/art/{name}.png").convert("RGBA").resize((int((y1 - y0) * P), int(z1 * P))); m = Image.new("L", a.size); ImageDraw.Draw(m).polygon([((p[0] - y0) * P, (z1 - p[1]) * P) for p in poly], fill=255); a.putalpha(m); return a
wm = picture("smallmoth", mothpic() ** np.array([1.7, 1.7, 1.7, 1]), .42); body_m = glow("mb", "E8F2DC", .5)
for (px, py, pz), s, head, up, bank in (((-2.35, -1.2, 5.2), .20, 50, 38, 12), ((2.55, -.6, 3.7), .24, 125, 50, -15), ((-1.75, .4, 2.75), .15, 80, 25, 10), ((1.75, 1.0, 7.75), .15, 60, 55, 5), ((-3.0, 2.0, 7.3), .12, 20, 40, 0), ((.95, -1.6, 1.85), .16, 145, 62, 20)):
    B = Matrix.Translation((px, py, pz)) @ Matrix.Rotation(math.radians(head), 4, "Y") @ Matrix.Rotation(math.radians(bank + 70), 4, "X")
    for sg in (1, -1): R_ = B @ Matrix.Rotation(sg * math.radians(up), 4, "X"); X = R_.to_3x3() @ V((1, 0, 0)); Z = R_.to_3x3() @ V((0, 0, sg)); card("wing", R_.translation + Z * 1.05 * s, 2.0 * s, 1.05 * s, wm, X, Z)
    X = B.to_3x3() @ V((1, 0, 0)); streaks("mbody", [(V((px, py, pz)) - X * .35 * s, V((px, py, pz)) + X * .7 * s, .16 * s)], body_m)
q = np.random.RandomState(9); P = [V((q.normal() * 1.7, q.normal() * 1.2, 1 + 7.5 * q.rand())) for _ in range(150)]; streaks("dust", [(p, p + V((.012, 0, .03)), .006 + .012 * q.rand() ** 2) for p in P], glow("dust", "A9FFDC", 6))

# ------------------------------------------------------------ light and camera
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = lin("0B1B33"); w.node_tree.nodes["Background"].inputs[1].default_value = .9
def area(p, at, e, s, c): l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = e, s, lin(c)[:3]; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (V(at) - V(p)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
area((3.5, 8, 11), (0, 0, 4), 2100, 3, "BFE9FF"); area((-6, -7, 8), (0, 0, 4.5), 420, 3, "D9ECFF"); area((5, -6, 3), (0, 0, 4), 110, 3, "FFE2BE"); area((-5, 4, 5), (0, 0, 5), 420, 2, "7DF5CF")
l = bpy.data.lights.new("p", "POINT"); l.energy, l.color, l.shadow_soft_size = 26, lin("7DF5CF")[:3], .2; o = bpy.data.objects.new("p", l); o.location = tip + V((0, -.45, .35)); sc.collection.objects.link(o); o.visible_camera = o.visible_glossy = False
if STAGE:
    os.makedirs(OUT, exist_ok=True); keep = [o for o in bpy.data.objects if o.type == "MESH"]
    for m in bpy.data.materials:
        for t in (m.node_tree.nodes if m.use_nodes else []):
            if t.type == "TEX_IMAGE" and t.image and m.name.split(".")[0] in ("moon", "halo", "cloud", "mist", "smallmoth"): a = np.empty(t.image.size[0] * t.image.size[1] * 4, "f4"); t.image.pixels.foreach_get(a); a = a.reshape(t.image.size[1], t.image.size[0], 4)[::-1]; Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")).save(f"{OUT}/{m.name}.png")
    for x in [root] + [k for k in root.children_recursive]: bpy.data.objects.remove(x)
    for x in list(bpy.data.objects):
        if x.type == "MESH" and x.name.split(".")[0] in ("wing", "mbody", "dust", "stars", "buds", "stems", "moon", "halo", "cloud", "mist"): bpy.data.objects.remove(x)
    bpy.data.objects.remove(o); cr = [x for x in bpy.data.objects if x.name.startswith("cracks")]; [setattr(x, "hide_render", True) for x in cr]
    rocks = [x for x in bpy.data.objects if x.type == "MESH" and x.data.materials and x.data.materials[0] == ROCK]; bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in rocks]; bpy.context.view_layer.objects.active = big; bpy.ops.object.join(); big.name = "Rocks"
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004); bpy.ops.object.mode_set(mode="OBJECT")
    c = sc.cycles; sc.render.engine = "CYCLES"; c.samples = 48; c.use_denoising = False; sc.render.bake.margin = 6
    im = bpy.data.images.new("rocks_lit", 1024, 1024, float_buffer=True); n = ROCK.node_tree; t = n.nodes.new("ShaderNodeTexImage"); t.image = im; n.nodes.active = t; bpy.ops.object.bake(type="COMBINED"); a = np.empty(1024 * 1024 * 4, "f4"); im.pixels.foreach_get(a); a = a.reshape(1024, 1024, 4)[::-1, :, :3]; import cv2; a = cv2.bilateralFilter(np.clip(a, 0, 1).astype("f4"), 5, .06, 2); Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype("u1")).save(OUT + "/rocks.png")
    g = bpy.data.objects["ground"]; g.data.color_attributes.new("Lit", "FLOAT_COLOR", "POINT"); g.data.color_attributes.active_color = g.data.color_attributes["Lit"]; g.data.materials[0].node_tree.nodes; bpy.ops.object.select_all(action="DESELECT"); g.select_set(True); bpy.context.view_layer.objects.active = g; gr = bpy.data.objects["grass"]; gr.hide_render = True; sc.render.bake.target = "VERTEX_COLORS"; c.samples = 128; bpy.ops.object.bake(type="COMBINED")
    q = gr.data.color_attributes.new("Lit", "FLOAT_COLOR", "POINT")
    for i, v_ in enumerate(gr.data.vertices): k = (0, 0, .55, .55, 1)[i % 5]; b = .75 + .5 * noise.noise(v_.co * .8); q.data[i].color = (*[(d_ * (1 - k) + l_ * k) * b for d_, l_ in zip((.006, .016, .024), (.045, .150, .150))], k)      # alpha = how far it swings
    out = [big, g, gr] + cr + [x for x in bpy.data.objects if x.name.startswith("mountain")]; bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in out]; plain = bpy.data.materials.new("plain")
    for x in out: x.hide_render = False; x.data.materials.clear(); x.data.materials.append(plain)
    bpy.ops.export_scene.gltf(filepath=OUT + "/stage.glb", export_format="GLB", use_selection=True, export_vertex_color="ACTIVE", export_all_vertex_colors=True, export_materials="NONE")
    json.dump(dict(cards=[k for k in CARDS if k["name"] != "wing"], stars=[[round(x_, 3) for x_ in p] for p in stars], buds=[[round(x_, 3) for x_ in p] for p in buds], tip=list(tip), top=TOP), open(OUT + "/stage.json", "w")); print("STAGE OK"); sys.exit()
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, -17.5, 2.6); cam.rotation_euler = (V((.05, 0, 4.0)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(29); cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 17.4; cam.data.dof.aperture_fstop = 1.2
R = sc.render; R.engine = "CYCLES"; c = sc.cycles; c.samples = SPP; c.use_denoising = True; c.transparent_max_bounces = 32; c.max_bounces = 6; c.sample_clamp_indirect = 5; R.resolution_x, R.resolution_y = int(1080 * SC), int(1440 * SC); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = .25; R.filepath = OUT; bpy.ops.render.render(write_still=True)
import cv2; im = cv2.imread(OUT).astype("f4") / 255; im = np.clip(im.mean(2, keepdims=True) + (im - im.mean(2, keepdims=True)) * 1.38, 0, 1); H, W = im.shape[:2]; k = H / 1440; hot = im * np.clip((im.max(2) - .68) / .32, 0, 1)[..., None] ** 1.5; gl = sum(cv2.GaussianBlur(hot, (0, 0), s * k) * w for s, w in ((4, .30), (16, .24), (60, .16))); im = 1 - (1 - im) * (1 - np.clip(gl, 0, 1) * .65); yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; im *= (1 - .32 * np.clip(xx * xx * .6 + yy * yy * .7 - .35, 0, 2))[..., None]; cv2.imwrite(OUT, np.clip(im * 255, 0, 255).astype("u1")); print("OK")
