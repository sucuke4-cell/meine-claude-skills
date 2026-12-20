"""Clean a raw AI/scanned 3D creature into a Roblox-ready low-poly mesh (5 steps, in order).

  1. Merge by Distance        (welds duplicate vertices)
  2. Decimate to N triangles  (default 7000; Roblox limit is 20000 per MeshPart)
  3. Recolor with K flat colors (palette from --palette hex list, else k-means of the texture/vertex colors)
  4. Cut in half and mirror   (perfect left/right symmetry, X = 0 plane; skip with --no-mirror)
  5. Degenerate Dissolve + Delete Loose, then Shade Smooth by Angle (30 deg)

Then scales so the creature is --height studs tall (1 Blender unit = 1 stud), puts the feet on Z = 0,
and writes OUT.glb + OUT.blend.

Blender:   blender -b -P creature_cleanup.py -- IN.(glb|gltf|fbx|obj) OUT [options]
pip bpy:   python creature_cleanup.py IN OUT [options]
Options:   --tris 7000  --colors 6  --palette F2ECE2,DADAE4,CB2244  --height 20  --no-mirror  --glow FFE08A
           --keep-side +x|-x   (which half to keep before mirroring, default +x)
"""
import sys, os, math, argparse, random
import bpy, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--tris", type=int, default=7000)
ap.add_argument("--colors", type=int, default=6)
ap.add_argument("--palette", default="")
ap.add_argument("--height", type=float, default=0, help="target height in studs (0 = keep)")
ap.add_argument("--no-mirror", action="store_true")
ap.add_argument("--keep-side", default="+x", choices=["+x", "-x"])
ap.add_argument("--glow", default="", help="palette hex colours that become glowing (Neon in Roblox), e.g. FFE08A")
a = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
ext = os.path.splitext(a.inp)[1].lower()
if ext in (".glb", ".gltf"):
    bpy.ops.import_scene.gltf(filepath=a.inp)
elif ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=a.inp)
elif ext == ".obj":
    bpy.ops.wm.obj_import(filepath=a.inp)
else:
    sys.exit(f"unsupported input {ext}")

meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not meshes:
    sys.exit("no mesh in input")
for o in bpy.context.scene.objects:
    o.select_set(o in meshes)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
# bake object transforms (glTF/FBX often import with rotation/scale on the object)
ob.parent = None
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

def tri_count(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)

def log(msg):
    print(f"[cleanup] {msg}", flush=True)

log(f"input: {len(ob.data.vertices)} verts, {tri_count(ob)} tris")

# ---------- colour sampling (before topology changes, so UVs/textures still match) ----------
def srgb(c):
    return [((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]

def to_srgb(c):
    return [(12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055) for x in c]

def material_image(mat):
    if not mat or not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and n.image.size[0] > 0:
            return n.image
    return None

def material_base(mat):
    if not mat:
        return [0.8, 0.8, 0.8]
    if mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                return list(n.inputs["Base Color"].default_value)[:3]
    return list(mat.diffuse_color)[:3]

me = ob.data
uv = me.uv_layers.active
vcol = me.color_attributes.active_color if me.color_attributes else None
img_cache = {}
face_col = []
for p in me.polygons:
    mat = ob.material_slots[p.material_index].material if ob.material_slots else None
    img = material_image(mat)
    col = None
    if img and uv:
        if img.name not in img_cache:
            # byte images store sRGB values in .pixels; float/non-colour ones are linear
            is_srgb = (not img.is_float) and img.colorspace_settings.name.lower().startswith("srgb")
            img_cache[img.name] = (img.size[0], img.size[1], img.pixels[:], is_srgb)
        w, h, px, is_srgb = img_cache[img.name]
        acc = [0.0, 0.0, 0.0]
        for li in p.loop_indices:  # average texture colour over the face corners + centre
            u, v = uv.data[li].uv
            x = int((u % 1.0) * (w - 1)); y = int((v % 1.0) * (h - 1))
            i = (y * w + x) * 4
            for k in range(3):
                acc[k] += px[i + k]
        col = [c / len(p.loop_indices) for c in acc]
        if is_srgb:
            col = srgb(col)
    elif vcol is not None:
        acc = [0.0, 0.0, 0.0]
        data = vcol.data
        idx = p.loop_indices if vcol.domain == "CORNER" else p.vertices
        for i in idx:
            c = data[i].color
            for k in range(3):
                acc[k] += c[k]
        col = [c / len(idx) for c in acc]
    else:
        col = material_base(mat)
    face_col.append(col)

# ---------- palette ----------
def hex2lin(h):
    h = h.strip().lstrip("#")
    return srgb([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(to_srgb(a), to_srgb(b)))

if a.palette:
    palette = [hex2lin(h) for h in a.palette.split(",") if h.strip()]
else:  # k-means in sRGB space on face colours (area-weighted by repetition is overkill here)
    random.seed(1)
    pts = face_col if len(face_col) < 6000 else random.sample(face_col, 6000)
    # k-means++ style start: always pick the colour farthest from the ones already chosen
    palette = [list(pts[0])]
    while len(palette) < min(a.colors, len(pts)):
        palette.append(list(max(pts, key=lambda c: min(dist(c, q) for q in palette))))
    for _ in range(20):
        groups = [[] for _ in palette]
        for c in pts:
            groups[min(range(len(palette)), key=lambda i: dist(c, palette[i]))].append(c)
        palette = [[sum(c[k] for c in g) / len(g) for k in range(3)] if g else palette[i]
                   for i, g in enumerate(groups)]
# drop near-duplicate colours (two clusters that ended on the same shade)
uniq = []
for c in palette:
    if all(dist(c, q) > 0.002 for q in uniq):
        uniq.append(c)
palette = uniq
log("palette (sRGB hex): " + ", ".join(
    "#%02X%02X%02X" % tuple(max(0, min(255, round(x * 255))) for x in to_srgb(c)) for c in palette))

# one flat material per palette colour, assign each face to its nearest colour
me.materials.clear()
for i, c in enumerate(palette):
    m = bpy.data.materials.new(f"Flat_{i}")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*c, 1)
    bsdf.inputs["Roughness"].default_value = 0.8
    m.diffuse_color = (*c, 1)
    if a.glow and any(dist(c, hex2lin(g)) < 0.002 for g in a.glow.split(",") if g.strip()):
        bsdf.inputs["Emission Color"].default_value = (*c, 1)
        bsdf.inputs["Emission Strength"].default_value = 3.0
        m.name = f"Glow_{i}"
    me.materials.append(m)
for p, c in zip(me.polygons, face_col):
    p.material_index = min(range(len(palette)), key=lambda i: dist(c, palette[i]))
for ca in list(me.color_attributes):
    me.color_attributes.remove(ca)

# ---------- 1. merge by distance ----------
bm = bmesh.new(); bm.from_mesh(me)
size = max(ob.dimensions) or 1.0
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=size * 1e-4)
bm.to_mesh(me); bm.free()
log(f"1 merged: {len(me.vertices)} verts")

# ---------- 2. decimate ----------
cur = tri_count(ob)
if cur > a.tris:
    mod = ob.modifiers.new("Dec", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = max(0.001, a.tris / cur)
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
log(f"2 decimated: {tri_count(ob)} tris")

# ---------- 3. (colours already flat) ----------
log(f"3 recolored: {len(palette)} flat materials")

# ---------- 4. cut in half + mirror ----------
if not a.no_mirror:
    bm = bmesh.new(); bm.from_mesh(me)
    keep_pos = a.keep_side == "+x"
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(1, 0, 0),
                           clear_inner=keep_pos, clear_outer=not keep_pos, dist=size * 1e-5)
    for v in bm.verts:  # snap the cut seam exactly onto X = 0
        if abs(v.co.x) < size * 1e-4:
            v.co.x = 0.0
    bm.to_mesh(me); bm.free()
    mod = ob.modifiers.new("Mir", "MIRROR")
    mod.use_axis[0] = True
    mod.use_clip = True
    mod.use_mirror_merge = True
    mod.merge_threshold = size * 1e-4
    bpy.ops.object.modifier_apply(modifier=mod.name)
    log(f"4 mirrored: {tri_count(ob)} tris")

# ---------- 5. degenerate dissolve, delete loose, smooth by angle ----------
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=size * 1e-5)
loose_v = [v for v in bm.verts if not v.link_faces]
bmesh.ops.delete(bm, geom=loose_v, context="VERTS")
loose_e = [e for e in bm.edges if not e.link_faces]
bmesh.ops.delete(bm, geom=loose_e, context="EDGES")
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.to_mesh(me); bm.free()
try:
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
except Exception:  # older Blender
    bpy.ops.object.shade_smooth(use_auto_smooth=True, auto_smooth_angle=math.radians(30))
log(f"5 cleaned: {len(me.vertices)} verts, {tri_count(ob)} tris")

# ---------- Roblox size + feet on the ground ----------
if a.height > 0 and ob.dimensions.z > 0:
    s = a.height / ob.dimensions.z
    ob.scale = (s, s, s)
    bpy.ops.object.transform_apply(scale=True)
zmin = min(v.co.z for v in me.vertices)
for v in me.vertices:
    v.co.z -= zmin
ob.name = me.name = os.path.basename(a.out)
log("size (studs): %.1f x %.1f x %.1f" % tuple(ob.dimensions))
if tri_count(ob) > 20000:
    log("WARNING: over 20000 triangles - Roblox will refuse this MeshPart")

os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=a.out + ".glb", export_format="GLB", use_selection=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.out + ".blend"))
log(f"wrote {a.out}.glb and {a.out}.blend")
