"""Render quick preview stills of every mesh collection in a .blend (Workbench, flat colors).

Usage (Blender):  blender -b FILE.blend -P creature_preview.py -- OUT_DIR [frame]
Usage (bpy pip):  python creature_preview.py FILE.blend OUT_DIR [frame]
Writes OUT_DIR/<collection>_<view>.png for views front34, side, back.
Never runs scripts stored in the .blend (bpy loads with autoexec off).
"""
import sys, math, os
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
if argv and argv[0].endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=argv.pop(0), load_ui=False, use_scripts=False)
out = argv[0] if argv else "preview"
frame = int(argv[1]) if len(argv) > 1 else 1
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.frame_set(frame)
# Cycles on CPU: works headless without a GPU (cloud containers, pip bpy).
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 24
sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = 700, 700
sun = bpy.data.objects.new("PrevSun", bpy.data.lights.new("PrevSun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
sc.collection.objects.link(sun)
sc.render.film_transparent = False
if sc.world is None:
    sc.world = bpy.data.worlds.new("W")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.35, 0.37, 0.42, 1)
    bg.inputs[1].default_value = 0.8

cam = bpy.data.objects.new("PrevCam", bpy.data.cameras.new("PrevCam"))
sc.collection.objects.link(cam)
sc.camera = cam
dg = bpy.context.evaluated_depsgraph_get()

def bounds(objs):
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        ev = o.evaluated_get(dg)
        for c in ev.bound_box:
            w = ev.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi

cols = [c for c in bpy.data.collections if any(o.type == "MESH" for o in c.all_objects)] or [sc.collection]
for col in cols:
    meshes = [o for o in col.all_objects if o.type == "MESH"]
    for o in sc.objects:
        if o.type == "MESH":
            o.hide_render = o not in meshes
    lo, hi = bounds(meshes)
    ctr = (lo + hi) / 2; size = max(hi - lo)
    tris = sum(len(p.vertices) - 2 for o in meshes for p in o.evaluated_get(dg).data.polygons)
    print(f"[preview] {col.name}: {len(meshes)} meshes, ~{tris} tris, size {tuple(round(v,1) for v in (hi-lo))}")
    for view, ang in (("front34", -35), ("side", -90), ("back", 160)):
        a = math.radians(ang - 90)  # Blender front = -Y
        d = size * 1.9
        cam.location = ctr + Vector((math.cos(a) * d, math.sin(a) * d, size * 0.25))
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 50
        sc.render.filepath = os.path.join(out, f"{col.name}_{view}.png")
        bpy.ops.render.render(write_still=True)
print("[preview] done ->", out)
