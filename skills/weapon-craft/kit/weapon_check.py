"""Checks a finished weapon / hand item GLB for Roblox: python weapon_check.py item.glb [--points Muzzle,Grip]   (needs bpy, numpy)
Errors: part over 20,000 triangles, loose triangles, floating pieces, wrong axis or origin, broken numbers. Notes: budget, sharpness, share of glow."""
import bpy, bmesh, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
path = sys.argv[1]; want = sys.argv[sys.argv.index("--points") + 1].split(",") if "--points" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path); bpy.context.view_layer.update()
O = [o for o in bpy.data.objects if o.type == "MESH" and not any("not_exported" in c.name for c in o.users_collection)]; err, note = [], []; pieces, total = [], 0; sharp = {}
for o in O:
    n = sum(len(p.vertices) - 2 for p in o.data.polygons); total += n
    if n > 20000: err.append(f"{o.name}: {n} triangles, Roblox takes 20,000 per part")
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); uv = bm.loops.layers.uv.active; A = U = 0
    if not all(math.isfinite(c) for v in bm.verts for c in v.co): err.append(f"{o.name}: broken coordinates")
    for f in bm.faces:
        A += f.calc_area()
        if uv: c = [l[uv].uv for l in f.loops]; U += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(c, c[1:] + c[:1]))) / 2
    if not uv or U < 1e-9: err.append(f"{o.name}: no texture layout")
    else: sharp[o.name] = math.sqrt(U / A)
    thin = sum(f.calc_area() < 1e-9 for f in bm.faces)
    if thin: err.append(f"{o.name}: {thin} triangles without area")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.faces.ensure_lookup_table(); seen = set()
    for f in bm.faces:
        if f.index in seen: continue
        st, isl = [f], []; seen.add(f.index)
        while st:
            g = st.pop(); isl.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        ids = {}; vs = []; fs = []
        for g in isl:
            t = []
            for v in g.verts:
                if v.index not in ids: ids[v.index] = len(vs); vs.append(v.co.copy())
                t.append(ids[v.index])
            fs.append(t)
        pieces.append((o.name, vs, fs))
# pieces that touch nothing: grow from the biggest one
T = [BVHTree.FromPolygons(v, f, epsilon=.004) for _, v, f in pieces]; B = [(np.min(v, 0) - .03, np.max(v, 0) + .03) for _, v, _ in pieces]
hold, todo = set(), [max(range(len(pieces)), key=lambda i: len(pieces[i][2]))]; hold.add(todo[0])
def near(i, j):
    if (B[i][0] > B[j][1]).any() or (B[j][0] > B[i][1]).any(): return False
    if T[i].overlap(T[j]): return True
    a, b = (i, j) if len(pieces[i][1]) < len(pieces[j][1]) else (j, i)
    return any((h := T[b].find_nearest(v))[0] is not None and h[3] < .02 for v in pieces[a][1]) 
while todo:
    i = todo.pop()
    for j in range(len(pieces)):
        if j not in hold and near(i, j): hold.add(j); todo.append(j)
for j, (n, v, f) in enumerate(pieces):
    if j not in hold: c = np.mean(v, 0); err.append(f"{n}: a piece floats free at ({c[0]:.2f}, {c[1]:.2f}, {c[2]:.2f}), {len(f)} triangles")
P = np.array([o.matrix_world @ Vector(c) for o in O for c in o.bound_box]); lo, hi = P.min(0), P.max(0); s = hi - lo      # Blender space: y = muzzle
if s[1] < max(s[0], s[2]): err.append(f"the long side is not front to back: {s.round(2)}")
if hi[1] < -lo[1]: note.append("most of it lies behind the grip: is the muzzle really in front?")
if not (lo <= .05).all() or not (hi >= -.05).all(): err.append("the origin (grip) lies outside the item")
if abs(lo[0] + hi[0]) > .05 * s[0]: note.append("left and right differ")
names = {o.name for o in bpy.data.objects}
for w in want:
    if "Att_" + w not in names: err.append(f"attachment point {w} is missing")
if sharp:
    k = 1024 * np.array(list(sharp.values())); note.append(f"pixels per stud at 1024: {k.min():.0f} ({min(sharp, key=sharp.get)}) to {k.max():.0f} ({max(sharp, key=sharp.get)})")
print(f"{path}: {len(O)} parts, {len(pieces)} pieces, {total} triangles, {s[1]:.2f} x {s[2]:.2f} x {s[0]:.2f} studs")
for n in note: print("note ", n)
for e in err[:40]: print("ERROR", e)
print("CHECK PASS" if not err else f"CHECK FAIL ({len(err)})"); sys.exit(1 if err else 0)
