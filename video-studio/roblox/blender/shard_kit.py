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


def blob(elements, name, material, tris_target=1500, res=0.35, seed=0):
    """Melt metaball elements into one faceted low-poly mesh (the 'body clay')."""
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
    lowpoly(ob, tris_target, jitter=0.06, seed=seed)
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
            samples=20, prefix=None):
    """Render stills on a Roblox-style blue baseplate with sky (Cycles CPU, works without a GPU)."""
    os.makedirs(out_dir, exist_ok=True)
    sc = bpy.context.scene
    bpy.context.view_layer.update()          # matrix_world is stale after moving objects in a script
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = False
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
    _baseplate()
    for o in sc.objects:
        if o.type == "MESH" and o.name != "Baseplate":
            o.hide_render = o not in objs
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    ctr = (lo + hi) / 2; dim = hi - lo; sz = max(dim)
    cam = bpy.data.objects.get("PrevCam")
    if not cam:
        cam = bpy.data.objects.new("PrevCam", bpy.data.cameras.new("PrevCam")); sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.lens = 50
    paths = []
    for vname, ang, elev in views:
        a = math.radians(ang - 90)
        d = sz * 1.85
        e = math.radians(elev)
        cam.location = ctr + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * d
        cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(out_dir, f"{prefix or objs[0].name}_{vname}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    return paths
