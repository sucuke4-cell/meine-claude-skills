"""Render a generic blocky avatar in 4 poses on a transparent background (for VFX concept sheets)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../video-studio/roblox/blender"))
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
import shard_kit as K
OUT = os.environ.get("W", ".") + "/vfxprev"; os.makedirs(OUT, exist_ok=True)   # W = work folder, same as in setup_cloud.sh. Run with a Python that has bpy

def limb(name, size, pivot, rot, offset, mat):
    """Box hanging from a pivot (shoulder/hip), rotated (deg) around it."""
    o = K.box((0, 0, 0), size, name, mat)
    o.location = pivot
    o.rotation_euler = [math.radians(a) for a in rot]
    for v in o.data.vertices:
        v.co += Vector(offset)
    return o

def avatar(pose):
    skin = K.mat("skin", "#E9B98C", 0.6); shirt = K.mat("shirt", "#2B2F3A", 0.7); pants = K.mat("pants", "#1C1F27", 0.7)
    belt = K.mat("belt", "#B8862E", 0.4)
    P = {"idle": dict(la=(0, 8, 0), ra=(0, -8, 0), ll=(0, 0, 0), rl=(0, 0, 0), crouch=0, tilt=0),
         "slash": dict(la=(-35, 25, 0), ra=(-150, -40, 20), ll=(20, 0, 0), rl=(-25, 0, 0), crouch=0.3, tilt=-12),
         "uppercut": dict(la=(30, 15, 0), ra=(-170, -10, 0), ll=(-30, 0, 0), rl=(15, 0, 0), crouch=0.2, tilt=-8),
         "crouch": dict(la=(-60, 30, 0), ra=(-60, -30, 0), ll=(-55, 0, 0), rl=(-55, 0, 0), crouch=1.1, tilt=15),
         "rise": dict(la=(0, 70, 0), ra=(0, -70, 0), ll=(0, 0, 0), rl=(0, 0, 0), crouch=-0.6, tilt=0)}[pose]
    c = P["crouch"]; parts = []
    hip = 2.0 - c
    parts.append(limb("LL", (0.95, 1, 2), (-0.5, 0, hip), P["ll"], (0, 0, -1), pants))
    parts.append(limb("RL", (0.95, 1, 2), (0.5, 0, hip), P["rl"], (0, 0, -1), pants))
    torso = K.box((0, 0, hip + 1), (2, 1, 2), "T", shirt); parts.append(torso)
    parts.append(K.box((0, -0.02, hip + 0.15), (2.02, 1.02, 0.25), "Belt", belt))
    parts.append(limb("LA", (0.95, 1, 2), (-1.5, 0, hip + 1.9), P["la"], (0, 0, -0.95), skin))
    parts.append(limb("RA", (0.95, 1, 2), (1.5, 0, hip + 1.9), P["ra"], (0, 0, -0.95), skin))
    head = K.box((0, 0, hip + 2.65), (1.25, 1.2, 1.25), "H", skin); parts.append(head)
    dark = K.mat("eye", "#15161C", 0.3)
    for sx in (-0.28, 0.28):
        parts.append(K.box((sx, -0.61, hip + 2.75), (0.16, 0.04, 0.26), "E", dark))
    for o in parts:
        o.rotation_euler.x += math.radians(P["tilt"]) if o.name not in ("LL", "RL") else 0
    return parts

for pose in ("idle", "slash", "uppercut", "crouch", "rise"):
    K.reset()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 900
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("W"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.28, 0.4, 1)
    sun = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN")); sun.data.energy = 3
    sun.rotation_euler = (math.radians(50), 0, math.radians(-40)); sc.collection.objects.link(sun)
    rim = bpy.data.objects.new("R", bpy.data.lights.new("R", "SUN")); rim.data.energy = 2; rim.data.color = (0.6, 0.8, 1)
    rim.rotation_euler = (math.radians(70), 0, math.radians(160)); sc.collection.objects.link(rim)
    avatar(pose)
    cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = 50
    cam.location = (9, -15, 5.2); target = Vector((0, 0, 2.6))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{OUT}/pose_{pose}.png"
    bpy.ops.render.render(write_still=True)
print("poses done")
