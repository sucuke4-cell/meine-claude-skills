"""Render the poses of GlacierBrute_Parts.blend: blender -b <blend> --python brute_pose.py -- <out> idle,raise"""
import bpy, sys, json, math, os
from mathutils import Vector, Matrix
OUT, WANT = sys.argv[-2], sys.argv[-1].split(",")
JOINT = json.load(open(os.path.join(OUT, "GlacierBrute_Parts.json")))["joints"]
objs = {}
for o in bpy.data.objects:
    if o.type == "MESH": objs.setdefault(o.name.split("_")[0], []).append(o)
sc = bpy.context.scene
ids = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in ids else "BLENDER_EEVEE_NEXT"
sc.render.resolution_x, sc.render.resolution_y = 720, 720
try: sc.eevee.taa_render_samples = 16
except Exception: pass
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.010, .022, .07, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.6
def sun(rot, e, col):
    l = bpy.data.lights.new("s", "SUN"); l.energy = e; l.color = col; o = bpy.data.objects.new("s", l); o.rotation_euler = [math.radians(a) for a in rot]; sc.collection.objects.link(o)
sun((52, 0, 28), 3.0, (.85, .93, 1)); sun((60, 0, -125), 5.5, (.15, .85, 1)); sun((65, 0, 150), 2.5, (.55, .35, 1))
def mat(name, col, rough=.3, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
bpy.ops.mesh.primitive_circle_add(radius=60, fill_type="NGON"); bpy.context.object.data.materials.append(mat("floor", (.03, .10, .20), .3))
ice, ice2 = mat("ice", (.06, .33, .6), .15), mat("ice2", (.10, .75, .95), .2, .9)
import random
random.seed(4)
for i in range(30):  # the crystal ring of the arena, behind it
    a = math.radians(-20 + i * 7.6); h = random.uniform(7, 17); r = random.uniform(22, 27)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=random.uniform(1.3, 2.4), depth=h, location=(math.cos(a) * r, math.sin(a) * r, h / 2 - .5), rotation=(random.uniform(-.2, .2), random.uniform(-.2, .2), random.random() * 3))
    bpy.context.object.data.materials.append(ice if i % 3 else ice2)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
def look(p, t): cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
R = lambda x=0, y=0, z=0: Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")
I = Matrix.Identity(4)
boulder = None
CAM = ((11, -25, 10), (0, -1, 7.2))
POSES = {  # x < 0 lifts a limb forward (towards -Y)
 "idle": ({}, I, CAM),
 "raise": ({"ArmL": R(-150, 0, 12), "ArmR": R(-150, 0, -12), "Head": R(-14), "LegL": R(-8), "LegR": R(10)}, R(8), ((13, -31, 10), (0, -1, 9.4))),
 "slam": ({"ArmL": R(-62, 0, 14), "ArmR": R(-62, 0, -14), "Head": R(-20), "LegL": R(-34), "LegR": R(-34)}, Matrix.Translation((0, 0, -1.1)) @ R(34), ((14, -30, 11), (0, -4, 5.6))),
 "throw": ({"ArmR": R(-165, 0, -10), "ArmL": R(-40, -25, 0), "Head": R(-6, 0, 8), "LegL": R(-16), "LegR": R(16)}, R(-4, 0, 14), ((13, -33, 9), (0, -1, 10.2))),
 "roar": ({"ArmL": R(-30, -50, 0), "ArmR": R(-30, 50, 0), "Head": R(-9), "LegL": R(0, -6), "LegR": R(0, 6)}, R(-3), ((10, -30, 7), (0, -1, 7.6))),
}
for name, (pose, root, cm) in POSES.items():
    if name not in WANT: continue
    look(*cm)
    for n in objs:
        for o in objs[n]: o.matrix_world = root @ Matrix.Translation(Vector(JOINT[n])) @ pose.get(n, I)
    if name == "throw":
        p = root @ Matrix.Translation(Vector(JOINT["ArmR"])) @ pose["ArmR"] @ Vector((-1.4, -1.4, -9.6))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=2.3, location=p); boulder = bpy.context.object; boulder.scale = (1, .85, .9); boulder.data.materials.append(ice2)
    elif boulder: boulder.hide_render = True
    sc.render.filepath = os.path.join(OUT, name + ".png"); bpy.ops.render.render(write_still=True)
print("POSES_OK")
