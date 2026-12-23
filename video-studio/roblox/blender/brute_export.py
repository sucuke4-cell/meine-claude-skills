"""Glacier Brute parts -> one GLB for Roblox: every limb is one mesh, its plain material colours become swatches of one
small palette texture (no change of shape or colour); the glowing pieces stay separate meshes (<limb>_Glow).
blender -b GlacierBrute_Parts.blend --python brute_export.py -- <out dir>"""
import bpy, bmesh, sys, os, json
from mathutils import Vector
OUT = sys.argv[-1]; os.makedirs(OUT, exist_ok=True)
objs = [o for o in bpy.data.objects if o.type == "MESH"]
mats = sorted({m.name for o in objs for m in o.data.materials})
def srgb(c): return 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
N, S = 4, 64
img = bpy.data.images.new("GlacierBrute_Palette", N * S, N * S); px = [0.0] * (4 * (N * S) ** 2); info = {}
for i, n in enumerate(mats):
    b = bpy.data.materials[n].node_tree.nodes["Principled BSDF"]; c = b.inputs["Base Color"].default_value
    e = b.inputs["Emission Color"].default_value; info[n] = [round(srgb(c[k]) * 255) for k in range(3)] + [b.inputs["Emission Strength"].default_value] + [round(srgb(e[k]) * 255) for k in range(3)]
    for y in range((i // N) * S, (i // N + 1) * S):
        for x in range((i % N) * S, (i % N + 1) * S):
            q = 4 * (y * N * S + x); px[q:q + 4] = [srgb(c[0]), srgb(c[1]), srgb(c[2]), 1]
img.pixels = px; img.filepath_raw = os.path.join(OUT, "GlacierBrute_Palette.png"); img.file_format = "PNG"; img.save(); img.pack()
pal = bpy.data.materials.new("GlacierBrute_Palette"); pal.use_nodes = True
t = pal.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img; bs = pal.node_tree.nodes["Principled BSDF"]
pal.node_tree.links.new(t.outputs[0], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .8
glow = bpy.data.materials.new("GlacierBrute_Glow"); glow.use_nodes = True; glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
groups, before = {}, sum(len(o.data.polygons) for o in objs)
for o in objs:
    names = [m.name for m in o.data.materials]; uv = o.data.uv_layers.new(name="UV") if not o.data.uv_layers else o.data.uv_layers[0]
    limb = o.name.split("_")[0]
    for p in o.data.polygons:
        i = mats.index(names[p.material_index])
        for l in p.loop_indices: uv.data[l].uv = ((i % N + .5) / N, (i // N + .5) / N)
    for kind in ("", "_Glow"):
        c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c)
        bm = bmesh.new(); bm.from_mesh(c.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (names[f.material_index] == "gb_glow") != (kind != "")], context="FACES")
        for f in bm.faces: f.material_index = 0
        bm.to_mesh(c.data); bm.free()
        if not c.data.polygons: bpy.data.objects.remove(c); continue
        c.data.materials.clear(); c.data.materials.append(glow if kind else pal); groups.setdefault(limb + kind, []).append(c)
for o in objs: bpy.data.objects.remove(o)
boxes, total = {}, 0
for n, l in groups.items():
    if len(l) > 1:
        with bpy.context.temp_override(active_object=l[0], object=l[0], selected_objects=l, selected_editable_objects=l): bpy.ops.object.join()
    o = l[0]; o.name = o.data.name = n; v = [o.matrix_world @ q.co for q in o.data.vertices]; total += len(o.data.polygons)
    boxes[n] = [[round(min(q[i] for q in v), 4) for i in range(3)], [round(max(q[i] for q in v), 4) for i in range(3)], len(o.data.polygons)]
for o in bpy.data.objects: o.select_set(o.type == "MESH")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "GlacierBrute_Parts.glb"), use_selection=True, export_format="GLB")
J = json.load(open(os.path.join(os.path.dirname(bpy.data.filepath), "GlacierBrute_Parts.json")))["joints"]
json.dump({"joints": J, "boxes": boxes, "colours": info}, open(os.path.join(OUT, "GlacierBrute_Parts.json"), "w"), indent=1)
print("EXPORT", before, total, json.dumps(boxes), json.dumps(info))
