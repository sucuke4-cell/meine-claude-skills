"""Pictures of a scene without Studio: python tools/run.py dump <luau> scene.luau /tmp/s.json 1,3,5 ; python tools/storyboard.py /tmp/s.json out.jpg [columns]
Needs bpy and Pillow. Shows place, size, colour, camera and picture format of all Parts. It does NOT show Roblox light, particles, meshes or screen effects."""
import bpy, json, math, os, sys, tempfile
from mathutils import Matrix
src, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3
R = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Roblox y up -> Blender z up
def mat4(c): x, y, z, *r = c; return R @ Matrix(((r[0], r[1], r[2], x), (r[3], r[4], r[5], y), (r[6], r[7], r[8], z), (0, 0, 0, 1)))
frames, W, H, tmp, pics = json.load(open(src)), 640, 360, tempfile.mkdtemp(), []
for i, f in enumerate(frames):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    me = bpy.data.meshes.new("cube"); v = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); mats = {}
    for p in f["parts"]:
        c, glow = tuple(round(x, 2) for x in p["color"]), p["mat"] in ("Neon", "ForceField")
        if (c, glow) not in mats:
            m = bpy.data.materials.new("m"); b = m.node_tree.nodes["Principled BSDF"] if m.node_tree else None
            if b is None: m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
            lin = [x ** 2.2 for x in c]; b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = .8
            if glow: b.inputs["Emission Color"].default_value = (*lin, 1); b.inputs["Emission Strength"].default_value = 1.6
            mats[c, glow] = m
        o = bpy.data.objects.new("p", me.copy()); o.data.materials.append(mats[c, glow]); o.matrix_world = mat4(p["cf"]) @ Matrix.Diagonal((*p["size"], 1)); sc.collection.objects.link(o)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.16, .2, .32, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = 2.2; s.data.color = (1, .82, .62); s.rotation_euler = (math.radians(58), 0, math.radians(140)); sc.collection.objects.link(s)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); cam.matrix_world = mat4(f["cam"]); cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(f["fov"]); cam.data.clip_end = 3000; sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.samples = 20; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath = W, H, f"{tmp}/{i:03}.png"; bpy.ops.render.render(write_still=True); pics.append((sc.render.filepath, f["t"]))
from PIL import Image, ImageDraw
sheet = Image.new("RGB", (cols * W, -(-len(pics) // cols) * H))
for i, (p, t) in enumerate(pics):
    im = Image.open(p).convert("RGB"); ImageDraw.Draw(im).text((10, 8), f"{t:.2f} s", fill=(255, 255, 255)); sheet.paste(im, (i % cols * W, i // cols * H))
sheet.save(out, quality=88); print(out)
