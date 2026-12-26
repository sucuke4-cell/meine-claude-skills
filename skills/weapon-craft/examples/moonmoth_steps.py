"""Pictures of the making-of: python moonmoth_steps.py FOLDER OUT.png clay|paint|done|size [samples]"""
import math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "..", "kit"))
from weapon_kit import *
SRC, OUT, MODE = sys.argv[1:4]; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 16
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(SRC + "/Moonmoth.blend")); meshes = [o for o in bpy.data.objects if o.type == "MESH"]
def flat(name, col, rough=.6): m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = lin(col); p.inputs["Roughness"].default_value = rough; return m
for m in bpy.data.materials:
    if m.use_nodes and "Principled BSDF" in m.node_tree.nodes: m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = {"paint": 0, "done": 2.2, "size": 1.3}.get(MODE, 0)
if MODE == "clay":
    clay, wire = flat("clay", "C9CDD6"), flat("wire", "2B3350")
    for o in meshes:
        o.data.materials.clear(); o.data.materials.append(clay); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons)); w = o.copy(); w.data = o.data.copy(); bpy.context.collection.objects.link(w); w.data.materials.clear(); w.data.materials.append(wire); w.data.polygons.foreach_set("material_index", [0] * len(w.data.polygons)); k = w.modifiers.new("w", "WIREFRAME"); k.thickness = .0035; k.use_replace = True; k.use_even_offset = False
if MODE == "size":                                         # a plain block figure of 5 studs, the usual game height, holds it
    g = flat("figure", "8B93A8", .8); dark = flat("figure2", "5E667C", .8)
    def box(c, s, m, rot=None): bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = s; b = o.modifiers.new("b", "BEVEL"); b.width = .06; b.segments = 3; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m); o.matrix_world = Matrix.Translation(c) @ (rot or Matrix()); return o
    # figure stands along world Z; faces -Y
    box((0, 0, 3), (2, 1, 2), g); box((0, 0, 4.6), (1.2, 1.2, 1.2), g); box((-.5, 0, 1), (.98, .98, 2), dark); box((.5, 0, 1), (.98, .98, 2), dark); box((1.5, 0, 3), (.98, .98, 2), g)
    d = Vector((-.70, -.42, -.58)).normalized(); a = (-d).to_track_quat("Z", "Y").to_matrix().to_4x4(); sh = Vector((-1.35, 0, 3.65)); hand = sh + (a @ Vector((0, 0, -1.45))); box(sh + (a @ Vector((0, 0, -.6))), (.98, .98, 2), g, a)
    root = bpy.data.objects["Weapon"]; up = Vector((-.34, -.10, 1)).normalized(); face = Vector((-.45, -1, 0)); face = (face - up * face.dot(up)).normalized(); z = face.cross(up); M = Matrix((face, up, z)).transposed().to_4x4(); root.matrix_world = Matrix.Translation(hand + Vector((0, 0, 0))) @ M
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(flat("floor", "4C5870", .9)); cam = studio((1080, 1350), SPP, ("8FA0BE", .75))
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.location.z < 0: o.hide_render = True                # it would leave a bright patch on the floor
        elif o.type == "LIGHT": o.location = o.location * 1.6 + Vector((0, -5, 6)); o.data.energy *= 4.2; o.rotation_euler = (Vector((0, 0, 4)) - o.location).to_track_quat("-Z", "Y").to_euler()
    sc = bpy.context.scene; cam.location = (-4.5, -19, 5.0); cam.rotation_euler = (Vector((-1.75, 0, 4.35)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 56; sc.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
else:
    cam = studio((1500, 860), SPP, {"done": ("16203A", .55)}.get(MODE, ("5B6B85", .55))); shoot(cam, os.path.abspath(OUT), (1, .22, .30), Vector((0, 2.12, 0)), 15.2)
print("OK")
