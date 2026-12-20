"""shard_kit — build low-poly 'shard fur' creatures for Roblox in Blender with Python (free, no AI credits).

Look (studied 2026-12-20 from a TikTok of AI-made Roblox frost monsters): faceted low-poly bodies, fur made of
many pointed plates hanging downward, big silhouettes (antlers, horns, spikes, tails), 2-3 main colours +
1 glowing accent, studs material added later in Roblox Studio.

Units: 1 Blender unit = 1 stud. Z up, front of every creature = -Y. Feet on Z = 0.
Use from another script:
    import sys; sys.path.insert(0, "<this folder>"); import shard_kit as K
    K.reset()
    body = K.blob([K.ell((0,0,6),(2,3,2)), K.cap((0,-3,7),(0,-5,8),1.2)], "Body", K.mat("fur","#E8EEF6"), tris=1500)
    fur  = K.shards(body, 300, 1.2, 0.5, [K.mat("fur","#E8EEF6"), K.mat("fur2","#B9C8E0")])
    K.preview([body, fur], "out/prev")
Every builder returns a mesh object. Keep each creature under 20,000 triangles (Roblox MeshPart limit).
"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

# ----------------------------------------------------------------------------------------------- scene / materials
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "NONE"


def hex_rgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def mat(name, hexcol, rough=0.75, metal=0.0, emit=0.0):
    """Flat material. emit > 0 = glowing part (becomes Neon in Roblox)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    rgb = hex_rgb(hexcol)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    return m


def _obj_from_bm(bm, name, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = False
    return ob


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

# ----------------------------------------------------------------------------------------------- organic blobs
def ell(co, size, rot=(0, 0, 0)):
    """Ellipsoid metaball element: co = centre, size = half-extent x,y,z, rot = euler degrees."""
    return ("ELLIPSOID", Vector(co), Vector(size), rot)


def cap(p1, p2, r):
    """Capsule (limb) metaball element from point p1 to p2 with radius r."""
    return ("CAPSULE", Vector(p1), Vector(p2), r)


def ball(co, r):
    return ("BALL", Vector(co), r, None)


ORGANIC = False   # True = smooth, sculpted look (finer metaballs, no jitter, smooth shading, subdivided lofts)


def blob(elements, name, material, tris_target=1500, res=0.35, seed=0):
    """Melt metaball elements into one faceted low-poly mesh (the 'body clay').
    With ORGANIC = True: finer surface, 2.5x the triangles, no jitter, smooth shading (no blocky facets)."""
    if ORGANIC:
        res = min(res, 0.16); tris_target = int(tris_target * 2.5)
    mb = bpy.data.metaballs.new(name + "_mb")
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = 0.1
    k = 1.37   # metaball surface sits at ~0.73 x radius at threshold 0.1 -> scale so sizes mean real half-extents
    for kind, a, b, c in elements:
        e = mb.elements.new()
        if kind == "ELLIPSOID":
            e.type = "ELLIPSOID"
            e.co = a
            e.radius = k
            e.size_x, e.size_y, e.size_z = b.x, b.y, b.z
            e.rotation = Matrix.Rotation(0, 4, "X").to_quaternion() if c == (0, 0, 0) else \
                __import__("mathutils").Euler([math.radians(v) for v in c]).to_quaternion()
        elif kind == "CAPSULE":
            e.type = "CAPSULE"
            d = b - a
            e.co = (a + b) / 2
            e.radius = c * k
            e.size_x = max(d.length / 2, 0.01)
            e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())
        else:
            e.type = "BALL"
            e.co = a
            e.radius = b * k
    mob = bpy.data.objects.new(name + "_mb", mb)
    bpy.context.scene.collection.objects.link(mob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mob.evaluated_get(dg))
    bpy.data.objects.remove(mob)
    bpy.data.metaballs.remove(mb)
    me.name = name
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material)
    lowpoly(ob, tris_target, jitter=0.0 if ORGANIC else 0.06, seed=seed)
    if ORGANIC:
        smooth(ob)
    return ob


def smooth(ob, subdiv=0, angle=50):
    """Smooth shading by angle (keeps hard edges only where the surface really folds) + optional subdivision."""
    if subdiv:
        m = ob.modifiers.new("sub", "SUBSURF"); m.levels = subdiv; m.render_levels = subdiv
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier=m.name)
    for p in ob.data.polygons:
        p.use_smooth = True
    try:
        ob.data.set_sharp_from_angle(angle=math.radians(angle))
    except Exception:
        pass
    return ob


def lowpoly(ob, target, jitter=0.0, seed=0):
    """Decimate to ~target triangles and add a tiny jitter so facets catch light like hand-made low-poly."""
    cur = tris(ob)
    if cur > target:
        m = ob.modifiers.new("dec", "DECIMATE")
        m.ratio = target / cur
        m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = ob
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier=m.name)
    if jitter:
        rnd = random.Random(seed)
        for v in ob.data.vertices:
            v.co += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * jitter
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob

# ----------------------------------------------------------------------------------------------- tubes: horns, antlers, tails, staffs
def _frames(pts):
    """Parallel-transport frames along a polyline."""
    tans = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        tans.append((b - a).normalized())
    up = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
    n = tans[0].cross(up).normalized()
    out = []
    for i, t in enumerate(tans):
        if i:
            q = tans[i - 1].rotation_difference(t)
            n = (q @ n).normalized()
        out.append((t, n, t.cross(n).normalized()))
    return out


def tube(pts, radii, name, material, sides=6, cap_start=True, twist=0.0, bm=None, mat_index=0):
    """Low-poly tapered tube along points. radius 0 at the end = sharp tip. Returns object (or adds to bm)."""
    pts = [Vector(p) for p in pts]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    own = bm is None
    if own:
        bm = bmesh.new()
    rings = []
    for i, (p, (t, n, b)) in enumerate(zip(pts, _frames(pts))):
        r = radii[i]
        if r <= 1e-4:
            rings.append([bm.verts.new(p)])
            continue
        ring = []
        for s in range(sides):
            a = 2 * math.pi * s / sides + twist * i
            ring.append(bm.verts.new(p + (n * math.cos(a) + b * math.sin(a)) * r))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        if len(r0) == 1 and len(r1) == 1:
            continue
        if len(r1) == 1:
            for s in range(len(r0)):
                f = bm.faces.new((r0[s], r0[(s + 1) % len(r0)], r1[0])); f.material_index = mat_index
        elif len(r0) == 1:
            for s in range(len(r1)):
                f = bm.faces.new((r1[(s + 1) % len(r1)], r1[s], r0[0])); f.material_index = mat_index
        else:
            for s in range(len(r0)):
                f = bm.faces.new((r0[s], r0[(s + 1) % len(r0)], r1[(s + 1) % len(r1)], r1[s])); f.material_index = mat_index
    if cap_start and len(rings[0]) > 2:
        f = bm.faces.new(list(reversed(rings[0]))); f.material_index = mat_index
    if len(rings[-1]) > 2:
        f = bm.faces.new(rings[-1]); f.material_index = mat_index
    if own:
        return _obj_from_bm(bm, name, [material])


def curve_pts(start, direction, length, bend=(0, 0, 0), steps=6, curl=0.0):
    """Points of a bending/curling path: direction rotates by `bend` (deg per step around x,y,z) and curls."""
    p = Vector(start); d = Vector(direction).normalized(); out = [p.copy()]
    seg = length / steps
    rot = __import__("mathutils").Euler([math.radians(v) for v in bend])
    for i in range(steps):
        d = (rot.to_matrix() @ d).normalized()
        if curl:
            d = (d + Vector((0, 0, -curl * i / steps))).normalized()
        p = p + d * seg
        out.append(p.copy())
    return out


def horn(base, direction, length, r, name, material, bend=(0, 0, 18), steps=7, sides=6):
    pts = curve_pts(base, direction, length, bend, steps)
    radii = [r * (1 - i / steps) ** 0.9 for i in range(steps + 1)]
    radii[-1] = 0
    return tube(pts, radii, name, material, sides=sides)


def antler(base, direction, length, r, name, material, depth=3, seed=1, spread=38, bm=None, rise=0.35):
    """Branching antler (recursive tines). Returns one object."""
    rnd = random.Random(seed)
    own = bm is None
    if own:
        bm = bmesh.new()

    def grow(p, d, L, rad, lvl):
        steps = 4
        pts = [p]
        dd = d.normalized()
        for i in range(steps):
            dd = (dd + Vector((rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), rise * 0.25))).normalized()
            pts.append(pts[-1] + dd * (L / steps))
        rr = [rad * (1 - i / (steps + 0.6)) for i in range(steps + 1)]
        rr[-1] = 0 if lvl == depth else rr[-1]
        tube(pts, rr, "", None, sides=5, bm=bm, cap_start=(lvl == 0))
        if lvl < depth:
            for k, frac in enumerate((0.35, 0.65)):
                i = int(frac * steps)
                side = 1 if k % 2 == 0 else -1
                nd = Matrix.Rotation(math.radians(spread * side + rnd.uniform(-10, 10)), 3, dd.cross(Vector((0, 0, 1))).normalized() if abs(dd.z) < .95 else "X") @ dd
                nd = (nd + Vector((0, 0, rise))).normalized()
                grow(pts[i], nd, L * 0.55, rr[i] * 0.7, lvl + 1)
            # main beam continues
            grow(pts[-2], dd, L * 0.6, rr[-2], lvl + 1) if lvl < depth - 1 else None

    grow(Vector(base), Vector(direction), length, r, 0)
    if own:
        return _obj_from_bm(bm, name, [material])


def spike(base, direction, length, r, name, material, sides=4, bm=None):
    d = Vector(direction).normalized()
    return tube([Vector(base), Vector(base) + d * length * 0.35, Vector(base) + d * length],
                [r, r * 0.7, 0], name, material, sides=sides, bm=bm)

# ----------------------------------------------------------------------------------------------- shard fur
def shards(base, count, length, width, mats, seed=3, down=0.8, out=0.3, region=None,
           len_var=0.35, name="Fur", thick=0.12, along=None):
    """Scatter pointed plates over a mesh: the signature 'shard fur'.
    region(p, n) -> weight 0..1 (0 = no fur there). mats = list of materials picked at random.
    down = how much tips hang downward, out = how much they stick out of the surface.
    along = optional vector the tips lean towards (e.g. backwards along a mane)."""
    rnd = random.Random(seed)
    me = base.data
    mw = base.matrix_world
    polys = [(p, p.area) for p in me.polygons]
    total = sum(a for _, a in polys)
    cum = []
    acc = 0
    for p, a in polys:
        acc += a; cum.append(acc)
    bm = bmesh.new()
    import bisect
    made = 0; tries = 0
    while made < count and tries < count * 8:
        tries += 1
        poly = polys[bisect.bisect_left(cum, rnd.uniform(0, total))][0]
        vs = [me.vertices[i].co for i in poly.vertices]
        w = [rnd.random() for _ in vs]; s = sum(w)
        p = mw @ sum((v * (wi / s) for v, wi in zip(vs, w)), Vector())
        n = (mw.to_3x3() @ poly.normal).normalized()
        weight = region(p, n) if region else 1.0
        if rnd.random() > weight:
            continue
        L = length * (1 + rnd.uniform(-len_var, len_var))
        tipdir = n * out + Vector((0, 0, -1)) * down
        if along is not None:
            tipdir += Vector(along)
        tipdir = (tipdir + Vector((rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), 0))).normalized()
        side = n.cross(tipdir)
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        W = width * (1 + rnd.uniform(-.3, .3))
        root = p - tipdir * L * 0.15 - n * 0.05
        a = bm.verts.new(root + side * W * 0.35)
        b = bm.verts.new(root - side * W * 0.35)
        mid = root + tipdir * L * 0.4 + n * thick * W
        ml = bm.verts.new(mid + side * W * 0.5)
        mr = bm.verts.new(mid - side * W * 0.5)
        ridge = bm.verts.new(root + tipdir * L * 0.45 + n * thick * W * 2.2)   # ridge gives the plate volume
        t = bm.verts.new(root + tipdir * L)
        mi = rnd.randrange(len(mats))
        for f in ((a, ml, ridge), (ml, t, ridge), (t, mr, ridge), (mr, b, ridge), (b, a, ridge),
                  (a, b, mr, ml), (ml, mr, t)):
            ff = bm.faces.new(f); ff.material_index = mi
        made += 1
    return _obj_from_bm(bm, name, mats)

# ----------------------------------------------------------------------------------------------- small parts
def box(center, size, name, material, rot=(0, 0, 0), bm=None, mat_index=0):
    own = bm is None
    if own:
        bm = bmesh.new()
    m = Matrix.Translation(Vector(center)) @ __import__("mathutils").Euler([math.radians(v) for v in rot]).to_matrix().to_4x4() \
        @ Matrix.Diagonal((*[s / 2 for s in size], 1))
    res = bmesh.ops.create_cube(bm, size=2, matrix=m)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mat_index
    if own:
        return _obj_from_bm(bm, name, [material])


def ring(center, radius, height, name, material, sides=8, axis=(0, 0, 1), thick=0.25):
    """Band / bracer / belt: an open cylinder with thickness."""
    ax = Vector(axis).normalized()
    q = Vector((0, 0, 1)).rotation_difference(ax)
    bm = bmesh.new()
    rings = []
    for z, rr in ((-height / 2, radius + thick), (height / 2, radius + thick), (height / 2, radius), (-height / 2, radius)):
        rings.append([bm.verts.new(Vector(center) + q @ Vector((math.cos(2 * math.pi * s / sides) * rr,
                                                                 math.sin(2 * math.pi * s / sides) * rr, z)))
                      for s in range(sides)])
    for i in range(4):
        r0, r1 = rings[i], rings[(i + 1) % 4]
        for s in range(sides):
            bm.faces.new((r0[s], r0[(s + 1) % sides], r1[(s + 1) % sides], r1[s]))
    return _obj_from_bm(bm, name, [material])


def ico(center, r, name, material, subdiv=1, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r,
                               matrix=Matrix.Translation(Vector(center)) @ Matrix.Diagonal((*scale, 1)))
    return _obj_from_bm(bm, name, [material])


def mirror_x(ob):
    """Duplicate an object mirrored on X (for left/right parts built once)."""
    me = ob.data.copy()
    for v in me.vertices:
        v.co.x = -v.co.x
    me.flip_normals()
    o2 = bpy.data.objects.new(ob.name + "_R", me)
    bpy.context.scene.collection.objects.link(o2)
    return o2

# ----------------------------------------------------------------------------------------------- assembly / export
def join(objs, name):
    objs = [o for o in objs if o]
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, object=objs[0]):
        bpy.ops.object.join()
    ob = objs[0]
    ob.name = ob.data.name = name
    # (Blender join already merges identical materials; never clear() materials: that resets face indices)
    return ob


def ground(ob):
    zmin = min((ob.matrix_world @ v.co).z for v in ob.data.vertices)
    ob.location.z -= zmin
    return ob


def collect(name, objs):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    for o in objs:
        for c in o.users_collection:
            c.objects.unlink(o)
        col.objects.link(o)
    return col


def export_glb(objs, path):
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True)

# ----------------------------------------------------------------------------------------------- preview (Roblox-like baseplate)
def _baseplate():
    if "Baseplate" in bpy.data.objects:
        return
    bpy.ops.mesh.primitive_plane_add(size=400)
    pl = bpy.context.object
    pl.name = "Baseplate"
    m = bpy.data.materials.new("BaseplateMat"); m.use_nodes = True
    nt = m.node_tree
    chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 100
    chk.inputs["Color1"].default_value = (*hex_rgb("#4F5684"), 1)
    chk.inputs["Color2"].default_value = (*hex_rgb("#5A6292"), 1)
    nt.links.new(chk.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    pl.data.materials.append(m)


def preview(objs, out_dir, views=(("front34", -35, 12), ("front", 0, 6), ("side", -90, 8), ("back34", 145, 14)), size=760,
            samples=28, prefix=None, studs=True, zoom=1.85, focus=None, studio=None):
    """Render stills on a Roblox-style blue baseplate with sky (Cycles CPU, works without a GPU)."""
    os.makedirs(out_dir, exist_ok=True)
    sc = bpy.context.scene
    bpy.context.view_layer.update()          # matrix_world is stale after moving objects in a script
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    try:
        sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        sc.cycles.use_denoising = False
    if studs:
        for o in objs:
            for m in o.data.materials:
                if m:
                    apply_studs(m)
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.view_settings.view_transform = "Standard"
    if not sc.world:
        sc.world = bpy.data.worlds.new("Sky")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*hex_rgb("#7FB3E8"), 1); bg.inputs[1].default_value = 0.9
    if "PrevSun" not in bpy.data.objects:
        sun = bpy.data.objects.new("PrevSun", bpy.data.lights.new("PrevSun", "SUN"))
        sun.data.energy = 3.2; sun.data.angle = math.radians(8)
        sun.rotation_euler = (math.radians(48), 0, math.radians(-35))
        sc.collection.objects.link(sun)
        fill = bpy.data.objects.new("PrevFill", bpy.data.lights.new("PrevFill", "SUN"))
        fill.data.energy = 0.9; fill.data.color = (0.75, 0.82, 1.0)
        fill.rotation_euler = (math.radians(65), 0, math.radians(150))
        sc.collection.objects.link(fill)
    _baseplate()
    if studio:   # plain design-sheet studio: one colour for sky and floor
        bg.inputs[0].default_value = (*hex_rgb(studio), 1)
        bp = bpy.data.objects["Baseplate"]
        m = bp.data.materials[0]; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*hex_rgb(studio), 1)
        for l in list(m.node_tree.links):
            if l.to_socket.name == "Base Color":
                m.node_tree.links.remove(l)
    for o in sc.objects:
        if o.type == "MESH" and o.name != "Baseplate":
            o.hide_render = o not in objs
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    ctr = (lo + hi) / 2; dim = hi - lo; sz = max(dim)
    if focus:                                  # (centre, size) for close-ups, e.g. the face
        ctr = Vector(focus[0]); sz = focus[1]
    cam = bpy.data.objects.get("PrevCam")
    if not cam:
        cam = bpy.data.objects.new("PrevCam", bpy.data.cameras.new("PrevCam")); sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.lens = 50
    paths = []
    for vname, ang, elev in views:
        a = math.radians(ang - 90)
        d = sz * zoom
        e = math.radians(elev)
        cam.location = ctr + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * d
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(out_dir, f"{prefix or objs[0].name}_{vname}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    return paths


# =============================================================================================== v2: high-detail parts
# Added 2026-12-20 after the user asked for MUCH more detail ("like the video"). Close-up study of the reference:
# - fur = thick crystal PYRAMIDS in overlapping rows (not thin plates), big on mane/shoulders, small on face/legs
# - Roblox studs texture on every surface (fine bumps) -> studs_material()/apply_studs() for previews + a PNG for Studio
# - leather strap wraps with metal buckle frames, chain links, small skulls, muscle shapes (pecs/abs) under the fur
def crystal_fur(base, count, size, mats, seed=3, region=None, size_fn=None, down=0.6, out=0.75,
                sides=4, aspect=1.05, along=None, name="Fur", jitter=0.25, flat=0.85):
    """Crystal-pyramid fur. size = base width of a shard; length = size * aspect (* size_fn(p, n)).
    Shards are sorted top-down so higher rows overlap lower ones like real fur/feathers."""
    import bisect
    rnd = random.Random(seed)
    me = base.data; mw = base.matrix_world; m3 = mw.to_3x3()
    polys = list(me.polygons)
    cum = []; acc = 0
    for p in polys:
        acc += p.area; cum.append(acc)
    pts = []
    tries = 0
    while len(pts) < count and tries < count * 10:
        tries += 1
        poly = polys[bisect.bisect_left(cum, rnd.uniform(0, acc))]
        vs = [me.vertices[i].co for i in poly.vertices]
        w = [rnd.random() for _ in vs]; s = sum(w)
        p = mw @ sum((v * (wi / s) for v, wi in zip(vs, w)), Vector())
        n = (m3 @ poly.normal).normalized()
        if region and rnd.random() > region(p, n):
            continue
        pts.append((p, n))
    pts.sort(key=lambda t: t[0].z)          # low rows first, high rows drawn over them
    bm = bmesh.new()
    for p, n in pts:
        k = size_fn(p, n) if size_fn else 1.0
        if k <= 0:
            continue
        W = size * k * (1 + rnd.uniform(-jitter, jitter))
        L = W * aspect * (1 + rnd.uniform(-jitter, jitter))
        tip = n * out + Vector((0, 0, -down))
        if along is not None:
            tip += Vector(along)
        tip = (tip + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), rnd.uniform(-.1, .1)))).normalized()
        # base polygon in the plane perpendicular to the tip direction, a bit sunk into the body
        u = tip.cross(n if abs(tip.dot(n)) < 0.95 else Vector((1, 0, 0))).normalized()
        v = tip.cross(u).normalized()
        root = p - n * W * 0.15
        rot0 = rnd.uniform(0, math.pi)
        ring = []
        for i in range(sides):
            a = rot0 + 2 * math.pi * i / sides
            rr = W * 0.5 * (1.0 if i % 2 == 0 else flat)     # slightly flattened diamond = chunky crystal facets
            ring.append(bm.verts.new(root + (u * math.cos(a) + v * math.sin(a)) * rr))
        t = bm.verts.new(root + tip * L)
        mi = rnd.randrange(len(mats))
        for i in range(sides):
            f = bm.faces.new((ring[i], ring[(i + 1) % sides], t)); f.material_index = mi
    return _obj_from_bm(bm, name, mats)


def torus(center, normal, R, r, name, material, seg=10, sides=5, bm=None, mat_index=0):
    """Low-poly torus (chain link, ring, halo)."""
    own = bm is None
    if own:
        bm = bmesh.new()
    q = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c = Vector((math.cos(a) * R, math.sin(a) * R, 0))
        d = c.normalized()
        rings.append([bm.verts.new(Vector(center) + q @ (c + d * math.cos(2 * math.pi * j / sides) * r
                                                          + Vector((0, 0, math.sin(2 * math.pi * j / sides) * r))))
                      for j in range(sides)])
    for i in range(seg):
        r0, r1 = rings[i], rings[(i + 1) % seg]
        for j in range(sides):
            f = bm.faces.new((r0[j], r0[(j + 1) % sides], r1[(j + 1) % sides], r1[j])); f.material_index = mat_index
    if own:
        return _obj_from_bm(bm, name, [material])


def chain(p0, p1, link, thick, name, material):
    """Chain of alternating links from p0 to p1."""
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
    n = max(2, int(d.length / (link * 1.5)))
    bm = bmesh.new()
    side = d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < .9 else Vector((1, 0, 0))).normalized()
    for i in range(n + 1):
        c = p0 + d * (i / n)
        nrm = side if i % 2 == 0 else d.cross(side).normalized()
        # stretch link along the chain by building it as torus then scaling is overkill: use slightly larger R
        torus(c, nrm, link * 0.75, thick, "", None, seg=8, sides=4, bm=bm)
    return _obj_from_bm(bm, name, [material])


def buckle(center, normal, w, h, name, material, thick=0.09, bm=None):
    """Rectangular metal buckle frame with a prong."""
    own = bm is None
    if own:
        bm = bmesh.new()
    nrm = Vector(normal).normalized()
    up = Vector((0, 0, 1)) if abs(nrm.z) < 0.9 else Vector((0, 1, 0))
    x = up.cross(nrm).normalized(); y = nrm.cross(x).normalized()
    c = Vector(center) + nrm * thick
    rot = Matrix((x, y, nrm)).transposed().to_4x4()
    for (cx, cy, sx, sy) in ((0, h / 2, w, thick), (0, -h / 2, w, thick), (w / 2, 0, thick, h), (-w / 2, 0, thick, h),
                             (0, 0, w * 0.75, thick * 0.6)):
        m = Matrix.Translation(c + x * cx + y * cy) @ rot @ Matrix.Diagonal((sx / 2, sy / 2, thick / 2, 1))
        bmesh.ops.create_cube(bm, size=2, matrix=m)
    if own:
        return _obj_from_bm(bm, name, [material])


def strap_wrap(center, radius, height, axis, bands, name, leather, metal, buckle_dir=(0, -1, 0), tilt=8,
               thick=0.16, seed=0):
    """Forearm/leg wrap: several slightly tilted leather bands, each with a buckle on the front."""
    rnd = random.Random(seed)
    ax = Vector(axis).normalized()
    parts = []
    for i in range(bands):
        off = (i - (bands - 1) / 2) * height / bands
        c = Vector(center) + ax * off
        t = Matrix.Rotation(math.radians(rnd.uniform(-tilt, tilt)), 3, ax.cross(Vector(buckle_dir)).normalized()) @ ax
        r = radius * (1 + rnd.uniform(-0.04, 0.06))
        parts.append(ring(c, r, height / bands * 0.82, name + "_band", leather, sides=10, axis=t, thick=thick))
        bd = Vector(buckle_dir).normalized()
        bd = (bd - ax * bd.dot(ax)).normalized()
        parts.append(buckle(c + bd * (r + thick), bd, height / bands * 0.75, height / bands * 0.62, name + "_buckle", metal))
    return parts


def skull(center, size, facing, name, bone, dark):
    """Small skull trinket: cranium, cheek box, two dark sockets, nose hole, teeth row."""
    f = Vector(facing).normalized()
    up = Vector((0, 0, 1))
    side = f.cross(up).normalized()
    c = Vector(center)
    parts = [ico(c, size * 0.55, name, bone, subdiv=1, scale=(1, 1, 0.95)),
             tube([c + f * size * 0.15 - up * size * 0.25, c + f * size * 0.42 - up * size * 0.45],
                  [size * 0.38, size * 0.3], name + "_jaw", bone, sides=6)]
    for s in (1, -1):
        parts.append(ico(c + f * size * 0.47 + side * s * size * 0.21 + up * size * 0.02, size * 0.15, name + "_eye", dark,
                         subdiv=0))
    parts.append(ico(c + f * size * 0.55 - up * size * 0.2, size * 0.07, name + "_nose", dark, subdiv=0))
    return parts


# ---- Roblox studs look -------------------------------------------------------------------------------------------
def studs_image(path=None, px=128):
    """Make (and optionally save) a seamless stud tile: one round stud per tile, as a height map.
    The PNG can also be used in Roblox Studio as a MaterialVariant normal/height reference."""
    img = bpy.data.images.get("StudsTile")
    if img:
        return img
    img = bpy.data.images.new("StudsTile", px, px, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"     # set BEFORE writing pixels (changing it later clears them)
    import array
    data = array.array("f", [0.0] * (px * px * 4))
    for y in range(px):
        for x in range(px):
            dx = (x + 0.5) / px - 0.5; dy = (y + 0.5) / px - 0.5
            d = math.sqrt(dx * dx + dy * dy)
            h = 1.0 if d < 0.30 else (max(0.0, 1 - (d - 0.30) / 0.05) if d < 0.35 else 0.0)
            if d < 0.30:
                h = 1.0 - (d / 0.30) ** 6 * 0.15
            i = (y * px + x) * 4
            data[i] = data[i + 1] = data[i + 2] = 0.35 + 0.65 * h
            data[i + 3] = 1.0
    img.pixels[:] = data
    img.update()
    img.pack()
    if path:
        img.filepath_raw = path; img.file_format = "PNG"; img.save()
    return img


def apply_studs(material, studs_per_unit=7.0, strength=0.4):
    """Add the stud bump (box-projected, object space) to a material, for previews that look like Roblox."""
    if material.get("studs") or material.node_tree is None:
        return
    nt = material.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    if bsdf.inputs["Emission Strength"].default_value > 0:
        return
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (studs_per_unit,) * 3
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = studs_image(); tx.projection = "BOX"; tx.projection_blend = 0.25
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = 0.05
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    base = bsdf.inputs["Base Color"]
    if not base.is_linked:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 0.35            # Factor
        mix.inputs[6].default_value = base.default_value[:]   # A (colour)
        nt.links.new(tx.outputs["Color"], mix.inputs[7])      # B (colour)
        nt.links.new(mix.outputs[2], base)                    # Result (colour)
    material["studs"] = 1


def surface_line(base, pts, r, name, material, lift=0.05, sides=4):
    """Glowing rune / tattoo line lying ON a body: projects each point onto the closest surface point."""
    bvh = BVHTree.FromObject(base, bpy.context.evaluated_depsgraph_get())
    mw = base.matrix_world; inv = mw.inverted()
    out = []
    for p in pts:
        loc, nrm, _, _ = bvh.find_nearest(inv @ Vector(p))
        if loc is None:
            continue
        out.append(mw @ (loc + nrm * lift))
    if len(out) < 2:
        return None
    return tube(out, [r] * len(out), name, material, sides=sides)


def leaf(base, direction, length, width, name, material, bend=0.0, bm=None):
    """Long pointed leaf/ear/feather shape with a centre crease (ears, cloth strips, feathers)."""
    d = Vector(direction).normalized()
    side = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized()
    nrm = side.cross(d).normalized()
    own = bm is None
    if own:
        bm = bmesh.new()
    b0 = Vector(base)
    pts = [b0 + d * length * t + nrm * bend * length * t * t for t in (0, 0.35, 0.7, 1.0)]
    wid = [width * 0.5, width, width * 0.7, 0]
    left = [bm.verts.new(p + side * w / 2) for p, w in zip(pts[:3], wid[:3])]
    right = [bm.verts.new(p - side * w / 2) for p, w in zip(pts[:3], wid[:3])]
    mid = [bm.verts.new(p + nrm * w * 0.18) for p, w in zip(pts[:3], wid[:3])]
    tip = bm.verts.new(pts[3])
    for i in range(2):
        bm.faces.new((left[i], left[i + 1], mid[i + 1], mid[i]))
        bm.faces.new((mid[i], mid[i + 1], right[i + 1], right[i]))
    bm.faces.new((left[2], tip, mid[2])); bm.faces.new((mid[2], tip, right[2]))
    if own:
        return _obj_from_bm(bm, name, [material])


def on_surface(base, p, lift=0.0):
    """Closest point on a body (world space) + its normal: use it to stick eyes, gems, runes ON the skin."""
    bvh = BVHTree.FromObject(base, bpy.context.evaluated_depsgraph_get())
    mw = base.matrix_world
    loc, nrm, _, _ = bvh.find_nearest(mw.inverted() @ Vector(p))
    n = (mw.to_3x3() @ nrm).normalized()
    return mw @ loc + n * lift, n


def eye_on(base, p, r, name, material, socket=None, squash=(1.5, 0.55, 0.6)):
    """Glowing eye placed on the head surface (plus optional dark socket behind it)."""
    loc, n = on_surface(base, p)
    out = []
    if socket is not None:
        out.append(ico(loc - n * r * 0.2, r * 1.45, name + "_socket", socket, subdiv=1, scale=squash))
    out.append(ico(loc + n * r * 0.25, r, name, material, subdiv=1, scale=squash))
    return out


# =============================================================================================== v3: designed faces
# Added 2026-12-20 after the user said every face except the hooded warden was "ugly". Lesson: metaball heads are
# lumpy potatoes. Good faces = CLEAN symmetric planes built from cross-sections, BIG readable eyes (about 1/5 of the
# head width) with a dark socket shape + bright iris + dark slit pupil, a clear profile (brow -> bridge -> nose tip),
# and strong contrast (dark mask on a light face or glow on dark).
def loft(sections, name, material, sides=10, cap=True, bm=None, mat_index=0):
    """Clean head/snout/skull from cross-sections along Y (front = -Y).
    section = (y, half_width, half_height, z_centre, squareness=2.5, bottom=1.0)
    squareness 2 = ellipse, 4+ = boxy; bottom < 1 makes the lower half flatter (jaw line)."""
    own = bm is None
    if own:
        bm = bmesh.new()
    rings = []
    for sec in sections:
        y, hw, hh, zc = sec[:4]
        sq = sec[4] if len(sec) > 4 else 2.5
        bot = sec[5] if len(sec) > 5 else 1.0
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides + math.pi / 2
            c, s_ = math.cos(a), math.sin(a)
            x = hw * math.copysign(abs(c) ** (2 / sq), c)
            z = hh * math.copysign(abs(s_) ** (2 / sq), s_) * (bot if s_ < 0 else 1.0)
            ring.append(bm.verts.new((x, y, zc + z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(sides):
            f = bm.faces.new((r0[i], r0[(i + 1) % sides], r1[(i + 1) % sides], r1[i])); f.material_index = mat_index
    if cap:
        f = bm.faces.new(rings[0]); f.material_index = mat_index
        f = bm.faces.new(list(reversed(rings[-1]))); f.material_index = mat_index
    if own:
        ob = _obj_from_bm(bm, name, [material])
        bm2 = bmesh.new(); bm2.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces); bm2.to_mesh(ob.data); bm2.free()
        if ORGANIC:
            smooth(ob, subdiv=1)
        return ob


def _eye_basis(n):
    n = Vector(n).normalized()
    up = Vector((0, 0, 1)) - n * n.z
    up = up.normalized() if up.length > 1e-3 else Vector((0, 1, 0))
    side = up.cross(n).normalized()
    return n, up, side


def almond_eye(center, normal, w, h, tilt, name, iris, socket, pupil=None, side_sign=1, depth=0.06, pupil_w=0.22,
               socket_scale=1.45):
    """Big expressive eye: dark socket shape, glowing almond iris, dark slit pupil.
    tilt in degrees: positive = outer corner UP (angry/sly when the inner corner is low). side_sign = +1 right, -1 left."""
    n, up, side = _eye_basis(normal)
    side = side * side_sign
    t = math.radians(tilt)
    def P(u, v, scale=1.0, push=0.0):
        uu = u * math.cos(t) - v * math.sin(t); vv = u * math.sin(t) + v * math.cos(t)
        return Vector(center) + side * uu * w * scale + up * vv * h * scale + n * push
    shape = [(-1, 0), (-0.55, 0.62), (0.15, 0.95), (0.7, 0.62), (1, 0.05), (0.55, -0.55), (-0.2, -0.62), (-0.7, -0.38)]
    parts = []
    for (sc, push, mat_, nm) in ((socket_scale, -depth, socket, "_socket"), (1.0, 0.0, iris, "_iris")):
        bm = bmesh.new()
        front = [bm.verts.new(P(u, v, sc, push + depth)) for u, v in shape]
        back = [bm.verts.new(P(u, v, sc, push - depth)) for u, v in shape]
        bm.faces.new(front)
        bm.faces.new(list(reversed(back)))
        for i in range(len(shape)):
            j = (i + 1) % len(shape)
            bm.faces.new((front[j], front[i], back[i], back[j]))
        parts.append(_obj_from_bm(bm, name + nm, [mat_]))
    if pupil is not None:
        bm = bmesh.new()
        pts = [(0, 0.82), (pupil_w, 0), (0, -0.7), (-pupil_w, 0)]
        vs = [bm.verts.new(P(u + 0.05, v, 1.0, depth * 1.6)) for u, v in pts]
        bm.faces.new(vs)
        parts.append(_obj_from_bm(bm, name + "_pupil", [pupil]))
    # glint: tiny bright square top-left of the iris (makes eyes look alive)
    bm = bmesh.new()
    g = [bm.verts.new(P(-0.35 + du, 0.35 + dv, 1.0, depth * 1.9)) for du, dv in ((0, 0), (0.16, 0), (0.16, 0.16), (0, 0.16))]
    bm.faces.new(g)
    parts.append(_obj_from_bm(bm, name + "_glint", [mat(name + "_glintmat", "#FFFFFF", emit=12)]))
    return parts


def wedge(p_inner, p_outer, thick, depth, normal, name, material):
    """Brow wedge / plate between two points: a slanted bar that gives the face its expression."""
    a = Vector(p_inner); b = Vector(p_outer); n = Vector(normal).normalized()
    d = (b - a); up = n.cross(d).normalized()
    if up.z < 0:
        up = -up
    bm = bmesh.new()
    pts = []
    for base in (a, b):
        for du, dn in ((thick * 0.5, 0), (-thick * 0.5, 0), (-thick * 0.35, depth), (thick * 0.35, depth)):
            pts.append(bm.verts.new(base + up * du + n * dn))
    q = pts
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([q[i] for i in f])
    ob = _obj_from_bm(bm, name, [material])
    bm2 = bmesh.new(); bm2.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces); bm2.to_mesh(ob.data); bm2.free()
    return ob


# =============================================================================================== v4: face detail tools
def decal(base, outline, name, material, lift=0.025, centre=None):
    """Flat shape painted ON the skin (face markings, eyeliner, nostril holes, nasal cavity, cracks as areas).
    outline = list of world points roughly on the surface; each is projected onto the body."""
    bvh = BVHTree.FromObject(base, bpy.context.evaluated_depsgraph_get())
    mw = base.matrix_world; inv = mw.inverted(); m3 = mw.to_3x3()
    def proj(p):
        loc, nrm, _, _ = bvh.find_nearest(inv @ Vector(p))
        return mw @ loc + (m3 @ nrm).normalized() * lift
    pts = [proj(p) for p in outline]
    c = proj(centre if centre is not None else sum((Vector(p) for p in outline), Vector()) / len(outline))
    bm = bmesh.new()
    cv = bm.verts.new(c)
    vs = [bm.verts.new(p) for p in pts]
    for i in range(len(vs)):
        bm.faces.new((cv, vs[i], vs[(i + 1) % len(vs)]))
    ob = _obj_from_bm(bm, name, [material])
    # make every face point outward (same side as the surface normal)
    for p in ob.data.polygons:
        loc, nrm, _, _ = bvh.find_nearest(inv @ p.center)
        if p.normal.dot(m3 @ nrm) < 0:
            p.flip()
    return ob


def blade_mark(base, start, end, width, name, material, curve=0.0, lift=0.03):
    """Tapered blade / flame marking between two points on the skin (wide at start, sharp at end)."""
    s = Vector(start); e = Vector(end); d = e - s
    side = d.cross(Vector((0, 0, 1)) if abs(d.normalized().z) < 0.9 else Vector((1, 0, 0))).normalized()
    up = d.cross(side).normalized()
    pts = []
    for t in (0, 0.25, 0.5, 0.75):
        w = width * (1 - t) * (0.6 + 0.4 * math.sin(math.pi * min(t * 2, 1)))
        pts.append(s + d * t + up * curve * math.sin(math.pi * t) + side * w)
    tip = [e]
    back = [s + d * t + up * curve * math.sin(math.pi * t) - side * width * (1 - t) * 0.5 for t in (0.75, 0.5, 0.25, 0)]
    return decal(base, pts + tip + back, name, material, lift=lift)


def eye_detail(base, approx, w, h, tilt, name, iris, liner, pupil, socket=None, side_sign=1, wing=0.35,
               lid=None, lid_cover=0.0, out_dir=None):
    """Complete expressive eye ON a head: optional sunk socket, almond iris, slit/round pupil, glint, dark eyeliner
    ring with a sharp outer wing, optional upper lid (lid_cover 0..0.6 = sleepy/angry heavy lid)."""
    loc, n = on_surface(base, approx)
    if out_dir is not None:
        n = (n + Vector(out_dir)).normalized()
    parts = []
    if socket is not None:
        parts.append(ico(loc - n * h * 0.6, max(w, h) * 1.25, name + "_socket", socket, subdiv=1, scale=(1.4, 0.6, 0.9)))
    parts += almond_eye(loc + n * 0.015, n, w, h, tilt, name, iris, liner, pupil=pupil, side_sign=side_sign,
                        depth=0.025, socket_scale=1.3)
    # eyeliner wing: thin blade from the outer corner backwards along the tilt
    nn, up, side = _eye_basis(n); side = side * side_sign
    t = math.radians(tilt)
    outer = loc + (side * math.cos(t) + up * math.sin(t)) * w * 1.15
    wing_end = outer + (side * math.cos(t + 0.35) + up * math.sin(t + 0.35)) * w * wing * 2
    parts.append(tube([outer + n * 0.03, wing_end + n * 0.01], [h * 0.22, 0.0], name + "_wing", liner, sides=4))
    if lid is not None and lid_cover > 0:
        # upper lid: a curved plate covering the top of the eye (angry = more cover at the inner corner)
        pts = []
        for k in range(7):
            u = -1.15 + k * (2.3 / 6)
            v = 1.0 - lid_cover * (1.6 if u < 0 else 1.0) * (1 - abs(u) * 0.3)
            uu = u * math.cos(t) - v * math.sin(t); vv = u * math.sin(t) + v * math.cos(t)
            pts.append(loc + side * uu * w + up * vv * h + n * 0.06)
        top = [p + up * h * 0.55 + n * 0.02 for p in reversed(pts)]
        parts.append(decal(base, pts + top, name + "_lid", lid, lift=0.06))
    return parts


# =============================================================================================== v5: designed snout heads
# 2026-12-20: the user said snout faces (elk, skull, crawler) still look bad; only the flat brute face works.
# Construction rules learned (wolf/werewolf drawing + sculpting guides): a snout head is a cranium + a BOXY muzzle with
# clear planes (top / side / front), a STOP (step) between forehead and muzzle, a brow ridge that overhangs the eyes,
# eyes at the stop looking forward (predators) under the brow, cheekbones (zygomatic) at the widest point, a SEPARATE
# lower jaw, a lip line, a block-shaped nose. Muzzle about 1/3 of the head length (wolf) - longer for deer/reptiles.
# Menace: brows down towards the nose, upper lip curled up showing gums + fangs, wrinkles on top of the snout, ears back.
def loft_profile(sections, name, material, cap_front=True, cap_back=True, mat_index=0):
    """Designed head from hand-made cross-sections along Y (front = -Y).
    section = (y, [(x, z), ...]) = RIGHT half from the top centre (x = 0) around to the bottom centre (x = 0).
    Every section needs the same number of points. The left half is mirrored. This gives real planes (flat top,
    angled cheeks, lip line) instead of round tubes."""
    bm = bmesh.new()
    rings = []
    for y, half in sections:
        full = list(half) + [(-x, z) for (x, z) in reversed(half[1:-1])]
        rings.append([bm.verts.new((x, y, z)) for (x, z) in full])
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            f = bm.faces.new((r0[i], r1[i], r1[(i + 1) % n], r0[(i + 1) % n])); f.material_index = mat_index
    if cap_back:
        bm.faces.new(rings[0])
    if cap_front:
        bm.faces.new(list(reversed(rings[-1])))
    ob = _obj_from_bm(bm, name, [material])
    bm2 = bmesh.new(); bm2.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces); bm2.to_mesh(ob.data); bm2.free()
    return ob


def transform(ob, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, pivot=(0, 0, 0)):
    """Move/rotate/scale a built part's vertices (rot in degrees, around pivot), e.g. to open a jaw or place a head."""
    from mathutils import Euler
    R = Euler([math.radians(v) for v in rot]).to_matrix()
    pv = Vector(pivot)
    for v in ob.data.vertices:
        v.co = R @ ((v.co - pv) * scale) + pv + Vector(loc)
    ob.data.update()
    return ob


# =============================================================================================== v6: soft fur tufts
def soft_fur(base, count, size, mats, seed=3, region=None, size_fn=None, down=0.9, out=0.18, along=None,
             aspect=2.2, curl=0.25, name="SoftFur", jitter=0.3):
    """Soft painted-looking fur: flat, wide, slightly curled leaf tufts lying ON the body and overlapping like the
    fur on a concept painting (user 2026-12-21: the pyramid crystal fur looked 'too spiky').
    Each tuft = 6 triangles. size = tuft width, length = size * aspect."""
    import bisect
    rnd = random.Random(seed)
    me = base.data; mw = base.matrix_world; m3 = mw.to_3x3()
    polys = list(me.polygons); cum = []; acc = 0
    for p in polys:
        acc += p.area; cum.append(acc)
    pts = []; tries = 0
    while len(pts) < count and tries < count * 10:
        tries += 1
        poly = polys[bisect.bisect_left(cum, rnd.uniform(0, acc))]
        vs = [me.vertices[i].co for i in poly.vertices]
        w = [rnd.random() for _ in vs]; s_ = sum(w)
        p = mw @ sum((v * (wi / s_) for v, wi in zip(vs, w)), Vector())
        n = (m3 @ poly.normal).normalized()
        if region and rnd.random() > region(p, n):
            continue
        pts.append((p, n))
    pts.sort(key=lambda t: t[0].z)
    bm = bmesh.new()
    for p, n in pts:
        k = size_fn(p, n) if size_fn else 1.0
        if k <= 0:
            continue
        W = size * k * (1 + rnd.uniform(-jitter, jitter)); L = W * aspect * (1 + rnd.uniform(-jitter, jitter))
        d = Vector((0, 0, -down)) + n * out
        if along is not None:
            d += Vector(along)
        d = (d + Vector((rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), 0))).normalized()
        d = (d - n * d.dot(n) * 0.7).normalized()          # mostly tangent: the tuft lies on the body
        side = d.cross(n).normalized()
        root = p - d * L * 0.1
        c = curl * L
        P = lambda t, u, lift: root + d * L * t + side * u + n * (lift + c * t * t)
        a = bm.verts.new(P(0, W * 0.32, 0.02)); b = bm.verts.new(P(0, -W * 0.32, 0.02))
        ml = bm.verts.new(P(0.42, W * 0.5, 0.06)); mr = bm.verts.new(P(0.42, -W * 0.5, 0.06))
        mc = bm.verts.new(P(0.45, 0, 0.12))               # centre crease
        t = bm.verts.new(P(1.0, W * rnd.uniform(-0.15, 0.15), 0.05))
        mi = rnd.randrange(len(mats))
        for f in ((a, mc, ml), (a, b, mc), (b, mr, mc), (ml, mc, t), (mc, mr, t), (a, ml, mc)):
            try:
                ff = bm.faces.new(f); ff.material_index = mi
            except ValueError:
                pass
    ob = _obj_from_bm(bm, name, mats)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    return ob


def squash_y(objs, y0, k):
    """Shorten (k < 1) everything in front of y0 (front = -Y): e.g. a shorter muzzle, keeping teeth/lips in place."""
    for o in objs:
        for v in o.data.vertices:
            if v.co.y < y0:
                v.co.y = y0 + (v.co.y - y0) * k
        o.data.update()


def paint_faces(ob, material, region):
    """Colour a mesh's own faces (no decal): every face whose centre passes region(p, n) gets `material`.
    Clean colour borders that follow the geometry (face masks, muzzle, chest patches)."""
    me = ob.data
    names = [m.name for m in me.materials]
    if material.name not in names:
        me.materials.append(material)
        names.append(material.name)
    idx = names.index(material.name)
    mw = ob.matrix_world; m3 = mw.to_3x3()
    for p in me.polygons:
        if region(mw @ p.center, (m3 @ p.normal).normalized()):
            p.material_index = idx
    return ob


# =============================================================================================== v7: real ears
def cup_ear(base, up, opening, height, width, depth, name, outer_mat, inner_mat, side_sign=1, rows=6, seg=8,
            lean=0.0):
    """Thick, cupped animal ear (wolf/fox/cat) instead of a flat leaf (user 2026-12-21: 'the ears look like a leaf').
    base = centre of the ear root, up = direction to the tip, opening = direction the hollow faces (usually forward
    + a bit outward). Outer shell bulges BACK (depth), inner hollow is shallower and dark; rim where both meet.
    Returns [outer, inner] objects."""
    b = Vector(base); v = Vector(up).normalized()
    w = Vector(opening); w = (w - v * w.dot(v)).normalized()          # opening, perpendicular to up
    u = v.cross(w).normalized()                                        # width direction
    def ring(t, scale_w, scale_d, back=True):
        W = width * 0.5 * (1 - t) ** 0.85 * scale_w
        D = depth * (1 - t) ** 0.9 * scale_d
        c = b + v * height * t + w * lean * t * t * height
        pts = []
        for i in range(seg + 1):
            a = math.pi * i / seg
            pts.append(c + u * math.cos(a) * W - w * math.sin(a) * D)
        return pts
    objs = []
    for mat_, sw, sd, nm in ((outer_mat, 1.0, 1.0, "_outer"), (inner_mat, 0.86, 0.45, "_inner")):
        bm = bmesh.new()
        grid = [[bm.verts.new(p) for p in ring(r / rows, sw, sd)] for r in range(rows)]
        tip = bm.verts.new(b + v * height + w * lean * height)
        for r0, r1 in zip(grid, grid[1:]):
            for i in range(seg):
                bm.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
        for i in range(seg):
            bm.faces.new((grid[-1][i], grid[-1][i + 1], tip))
        # close the base (outer only) so the ear has a solid root
        if nm == "_outer":
            bm.faces.new(list(reversed(grid[0])))
        ob = _obj_from_bm(bm, name + nm, [mat_])
        # outer normals must point away from the hollow, inner normals into the opening
        bm2 = bmesh.new(); bm2.from_mesh(ob.data)
        for f in bm2.faces:
            cen = f.calc_center_median()
            want = (cen - (b + v * height * 0.3)).dot(-w) if nm == "_outer" else (cen - (b + v * height * 0.3)).dot(w) - 1e9 * 0
            if nm == "_outer" and f.normal.dot(cen - (b + v * height * 0.3)) < 0:
                f.normal_flip()
            if nm == "_inner" and f.normal.dot(w) < 0:
                f.normal_flip()
        bm2.to_mesh(ob.data); bm2.free()
        for p in ob.data.polygons:
            p.use_smooth = True
        objs.append(ob)
    # inner sits a hair in front of the outer shell's rim so it never z-fights
    for vtx in objs[1].data.vertices:
        vtx.co += w * 0.01 * height
    return objs
