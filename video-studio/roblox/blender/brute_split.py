"""Glacier Brute (approved by the user, face must not change): cut the finished model into moving parts, whole loose
pieces only; no vertex or colour is changed. Then pose it for the preview.
blender -b --python brute_split.py -- <glacier_brute.glb> <out dir>      model faces -Y, +X is its left side, z up"""
import bpy, bmesh, sys, json, math, os
from mathutils import Vector, Matrix
SRC, OUT = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
src = [o for o in bpy.data.objects if o.type == "MESH"]
JOINT = {"Body": (0, 0, 6.6), "Head": (0, -2.1, 10.2), "ArmL": (2.75, -.3, 10.3), "ArmR": (-2.75, -.3, 10.3),
         "LegL": (1.35, -.1, 6.1), "LegR": (-1.35, -.1, 6.1)}
V = lambda *p: [Vector(q) for q in p]
CAPS = {"Body": (V((0, .2, 6), (0, .2, 10.6)), 2.6), "Arm": (V((2.8, -.3, 10.6), (3.4, -.6, 8), (3.95, -1, 5.5), (4.1, -1.2, 3)), 1.35),
        "Leg": (V((1.3, -.1, 5.6), (1.5, -.3, 3), (1.5, -.5, .4)), 1.05), "Head": (V((0, -2.9, 10.4), (0, -4.6, 9.5)), 1.4)}
def dist(p, line):
    best = 1e9
    for a, b in zip(line, line[1:]):
        t = max(0, min(1, (p - a).dot(b - a) / (b - a).length_squared)); best = min(best, (a + (b - a) * t - p).length)
    return best
def part(mesh, c, lo, hi, n):
    side = "L" if c.x > 0 else "R"
    if mesh == "Body":
        if n > 1000: return "Body"
        if c.z > 8.5 and c.y < -2.3 and abs(c.x) < 4.2: return "Head"
        return ("Leg" if (c.z < 1.4 or (hi.z < 7.2 and lo.z < .3)) else "Arm") + side
    if mesh == "Gear":
        if c.z > 8 and c.y < -2.9 and abs(c.x) < 4.8: return "Head"
        if c.z < 1.4: return "Leg" + side
        return "Arm" + side if abs(c.x) > 2.55 and c.z < 8 else "Body"
    q = Vector((abs(c.x), c.y, c.z))
    b = min(CAPS, key=lambda k: dist(q, CAPS[k][0]) - CAPS[k][1])
    return b + side if b in ("Arm", "Leg") else b
objs, count = {}, {}
for ob in src:
    me = ob.data; mw = ob.matrix_world.copy(); base = ob.name.split("_")[-1]
    key, vid = {}, [] 
    for v in me.vertices: vid.append(key.setdefault(tuple(round(x, 4) for x in v.co), len(key)))
    par = list(range(len(key)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for p in me.polygons:
        a = find(vid[p.vertices[0]])
        for w in p.vertices[1:]: par[find(vid[w])] = a
    isl = {}
    for p in me.polygons: isl.setdefault(find(vid[p.vertices[0]]), []).append(p.index)
    owner = {}
    for ps in isl.values():
        ids = {vid[i] for q in ps for i in me.polygons[q].vertices}
        pts = [mw @ me.vertices[i].co for q in ps for i in me.polygons[q].vertices]
        lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
        nme = part(base, (lo + hi) / 2, lo, hi, len(ids))
        for q in ps: owner[q] = nme
    for n in sorted(set(owner.values())):
        c = ob.copy(); c.data = me.copy(); bpy.context.scene.collection.objects.link(c)
        bm = bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if owner[f.index] != n], context="FACES")
        bm.to_mesh(c.data); bm.free()
        j = Vector(JOINT[n]); c.data.transform(Matrix.Translation(-j) @ mw); c.parent = None; c.matrix_world = Matrix.Translation(j)
        c.name = c.data.name = f"{n}_{base}"; objs.setdefault(n, []).append(c); count[c.name] = len(c.data.polygons)
total = sum(len(o.data.polygons) for o in src)
print("SPLIT", total, sum(count.values()), count)
for o in src: bpy.data.objects.remove(o)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "GlacierBrute_Parts.blend"))
json.dump({"joints": JOINT, "faces": count}, open(os.path.join(OUT, "GlacierBrute_Parts.json"), "w"), indent=1)
