"""weapon_kit: fantasy weapons and hand items for Roblox games, built by script (bpy, free, no credits).

Space while building: 1 unit = 1 stud, +Y = muzzle / blade tip, +Z = up, x = 0 is the mirror plane, origin = middle of the grip.
Only the half x >= 0 is built and painted; finish() mirrors it, so both sides share one texture and get twice the sharpness.
After export: muzzle -Z, up +Y, origin = grip, as Roblox tools expect.
"""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

PARTS, POINTS = {}, {}      # part name -> {"objs", "pivot"} ; attachment name -> Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); PARTS.clear(); POINTS.clear()


def lin(h):
    c = [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], 1)


def ramp_(N, L, sock, a, b):                               # a..b becomes 0..1, straight
    n = N("ShaderNodeMapRange"); n.clamp = False; L(sock, n.inputs[0]); n.inputs[1].default_value, n.inputs[2].default_value = a, b; return n.outputs[0]


# ------------------------------------------------------------------ materials: painted by nodes, baked later
def paint(name, base, deep, edge=None, rough=.4, metal=0., glow=0., vary=.12, grain=3., art=None):
    """base = the colour, deep = colour in gaps and under plates, edge = worn / lit rims. glow > 0 = light source.
    art = (picture file, y0, y1, z0, z1): your OWN drawing of the side view, laid over the shape from the side. Narrow faces keep `base`.
    Fill the background of the drawing with the neighbouring colours, or its rim shows as a seam."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    def mix(a, b, f):
        n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.clamp_factor = True
        for i, v in ((6, a), (7, b), (0, f)):
            if hasattr(v, "links"): L(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[2]
    def ramp(sock, a, b, lo=0., hi=1.):
        n = N("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; L(sock, n.inputs[0])
        for i, v in enumerate((a, b, lo, hi)): n.inputs[i + 1].default_value = v
        return n.outputs[0]
    ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .22; ao.samples = 8
    geo, noise, tex = N("ShaderNodeNewGeometry"), N("ShaderNodeTexNoise"), N("ShaderNodeTexCoord")
    noise.inputs["Scale"].default_value = grain; L(tex.outputs["Object"], noise.inputs["Vector"])
    tint = N("ShaderNodeVertexColor"); tint.layer_name = "tint"                       # optional second colour painted per corner, alpha = how much
    col = mix(lin(base), tint.outputs["Color"], tint.outputs["Alpha"])
    if art:
        f, y0, y1, z0, z1 = art; sep, xyz, im, nrm, side = N("ShaderNodeSeparateXYZ"), N("ShaderNodeCombineXYZ"), N("ShaderNodeTexImage"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMath"); L(tex.outputs["Object"], sep.inputs[0])
        L(ramp_(N, L, sep.outputs[1], y0, y1), xyz.inputs[0]); L(ramp_(N, L, sep.outputs[2], z0, z1), xyz.inputs[1]); im.image = bpy.data.images.load(os.path.abspath(f), check_existing=True); im.extension = "EXTEND"; im.interpolation = "Cubic"; L(xyz.outputs[0], im.inputs[0])
        L(geo.outputs["Normal"], nrm.inputs[0]); side.operation = "ABSOLUTE"; L(nrm.outputs[0], side.inputs[0]); drawn = N("ShaderNodeMath"); drawn.operation = "MULTIPLY"; L(ramp(side.outputs[0], .25, .55), drawn.inputs[0]); L(im.outputs[1], drawn.inputs[1]); col = mix(col, im.outputs[0], drawn.outputs[0])
    if vary: col = mix(col, lin(deep), ramp(noise.outputs["Fac"], .45, .8, 0, vary))
    if not glow: col = mix(lin(deep), col, ramp(ao.outputs["AO"], .2, .9))
    if edge:                                            # real edges only. "Pointiness" would call every small piece one single edge and wash the colour out
        bev, dot = N("ShaderNodeBevel"), N("ShaderNodeVectorMath"); bev.samples = 4; bev.inputs["Radius"].default_value = .012; dot.operation = "DOT_PRODUCT"
        L(bev.outputs[0], dot.inputs[0]); L(geo.outputs["Normal"], dot.inputs[1]); col = mix(col, lin(edge), ramp(dot.outputs["Value"], .995, .90, 0, .8))
    chan = {"color": col, "rough": ramp(noise.outputs["Fac"], .3, .7, rough - .06, rough + .1), "metal": metal, "glow": glow}
    p, out = N("ShaderNodeBsdfPrincipled"), N("ShaderNodeOutputMaterial"); L(col, p.inputs["Base Color"]); L(chan["rough"], p.inputs["Roughness"]); p.inputs["Metallic"].default_value = metal
    if glow: L(col, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    L(p.outputs[0], out.inputs[0])
    e = N("ShaderNodeEmission"); e.name = "BAKE"; m["chan"] = json.dumps({"metal": metal, "glow": 1. if glow else 0.})
    for k in ("color", "rough"): r = N("NodeReroute"); r.name = "SRC_" + k; L(chan[k], r.inputs[0])
    m.diffuse_color = lin(base); return m


# ------------------------------------------------------------------ shapes
def _new(name, bm, mat, smooth=35):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(smooth)); return o


def spline(pts, n=6, closed=False):
    """Soft line through the points. A point written twice stays a sharp corner."""
    P = [Vector(p) for p in pts]; out = []; m = len(P)
    for i in range(m if closed else m - 1):
        a, b = P[i], P[(i + 1) % m]
        if (a - b).length < 1e-6: continue
        z, c = (P[i - 1] if closed or i else a), (P[(i + 2) % m] if closed or i + 2 < m else b)
        for k in range(n):
            t = k / n; out.append(.5 * (2 * a + (b - z) * t + (2 * z - 5 * a + 4 * b - c) * t * t + (3 * a - z - 3 * b + c) * t ** 3))
    if not closed: out.append(P[-1].copy())
    return out


def plate(name, outline, x0, x1, mat, bevel=.03, crown=0., steps=2):
    """A side outline [(y, z), ...] with thickness from x0 to x1. crown lifts the middle of the outside, so light runs over it."""
    bm = bmesh.new(); low = [bm.verts.new((x0, y, z)) for y, z in outline]; top = [bm.verts.new((x1, y, z)) for y, z in outline]; n = len(low)
    bm.faces.new(low[::-1]); cap = bm.faces.new(top)
    for i in range(n): bm.faces.new((low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]))
    bm.normal_update()
    if bevel: bmesh.ops.bevel(bm, geom=list(cap.edges), offset=bevel, segments=steps, profile=.6, affect="EDGES", clamp_overlap=True)
    if crown:
        f = max((f for f in bm.faces if f.normal.x > .9), key=lambda f: f.calc_area()); r = bmesh.ops.inset_region(bm, faces=[f], thickness=bevel * 1.6, use_even_offset=True); del r
        for v in f.verts: v.co.x += crown
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); return _new(name, bm, mat)


def loft(name, rings, mat, sides=12, close=(True, True), smooth=40):
    """Round body along Y, half of it (x >= 0). rings = [(y, z middle, half width, half height up, half height down), ...]"""
    bm = bmesh.new(); R = []
    for y, z, w, up, dn in rings:
        R.append([bm.verts.new((max(0, w * math.cos(a)), y, z + (up if math.sin(a) > 0 else dn) * math.sin(a))) for a in (math.pi / 2 - math.pi * k / sides for k in range(sides + 1))])
    for a, b in zip(R, R[1:]):
        for k in range(sides): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    for ring, on in ((R[0], close[0]), (R[-1], close[1])):
        if on: bm.faces.new(ring)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); return _new(name, bm, mat, smooth)


def turned(name, profile, z, mat, sides=10, smooth=40):
    """Turned part around the bore axis at height z: profile = [(y, radius), ...] (half of it)."""
    return loft(name, [(y, z, r, r, r) for y, r in profile], mat, sides, smooth=smooth)


def sweep(name, path, radius, mat, sides=6, flat=1., half=False):
    """Tube through the points; radius = number or one per point. flat < 1 squeezes it in x. half = the path lies on the mirror plane."""
    P = [Vector(p) for p in path]; n = len(P); rad = radius if isinstance(radius, (list, tuple)) else [radius] * n; bm = bmesh.new(); R = []; side = Vector((1, 0, 0))
    span = [math.pi / 2 - math.pi * k / sides for k in range(sides + 1)] if half else [2 * math.pi * k / sides for k in range(sides)]
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); side = (side - d * side.dot(d)).normalized(); up = d.cross(side); r = max(rad[i], .002)
        R.append([bm.verts.new(p + side * r * flat * math.cos(a) + up * r * math.sin(a)) for a in span])
    m = len(span) - (1 if half else 0)
    for a, b in zip(R, R[1:]):
        for k in range(m): bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return _new(name, bm, mat, 50)


def scales(name, body, rows, size, mat, lift=.012, color=None, skip=None):
    """Overlapping scales / shingles / feathers on a body. rows = [(y, count, z middle), ...] from the tail to the head: each row covers the root of the one before.
    color(point) -> (r, g, b, amount) paints a second colour; skip(point) -> True leaves a place free."""
    tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get()); bm = bmesh.new(); tint = bm.loops.layers.float_color.new("tint")
    for r, (y, count, z) in enumerate(rows):
        for k in range(count + 1):
            a = math.pi / 2 - math.pi * (k + (.5 if r % 2 else 0)) / count
            if a < -math.pi / 2 - .01: continue
            hit, nor, *_ = tree.ray_cast(Vector((math.cos(a) * 3, y, z + math.sin(a) * 3)), Vector((-math.cos(a), 0, -math.sin(a))))
            if hit is None or (skip and skip(hit)): continue
            back = Vector((0, -1, 0)); back = (back - nor * back.dot(nor)).normalized(); side = back.cross(nor); s = size * (1 + .06 * math.sin(k * 7.1 + r * 3.7)); c = (*color(hit),) if color else (1, 1, 1, 0)
            lift_k = lift + (.05 * s if k % 2 else 0); shape = [(-.50, -.35, 0), (.50, -.35, 0), (.56, .25, .55), (.36, .62, .9), (0, .78, 1), (-.36, .62, .9), (-.56, .25, .55)]   # across, along the body, how far the tip stands out
            up = [bm.verts.new(hit + side * u * s + back * v * s + nor * (lift_k + .16 * s * w)) for u, v, w in shape]; low = [bm.verts.new(p.co - nor * (.10 * s)) for p in up]
            mid = bm.verts.new(hit + back * .15 * s + nor * (lift_k + .19 * s)); n = len(up)
            F = [bm.faces.new((up[i], up[(i + 1) % n], mid)) for i in range(n)] + [bm.faces.new((up[(i + 1) % n], up[i], low[i], low[(i + 1) % n])) for i in range(1, n - 1)]
            for f in F:
                for l in f.loops: l[tint] = c
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(38)); return o


def fin(name, root, tips, mat, thick=.06, wave=.05, across=5, scallop=.10):
    """A fin or wing in the mirror plane: root = points along the body, tips = one end per ray [(y, z), ...]. Thick at the root, thin and wavy at the hem."""
    n = len(tips); R = spline([(0, *p) for p in root], 4); pick = [R[round(i * (len(R) - 1) / (n - 1))] for i in range(n)]; bm = bmesh.new(); grid = []
    cols = (n - 1) * 4 + 1
    for c in range(cols):
        i, f = divmod(c / 4, 1); i = int(i); j = min(i + 1, n - 1); a = pick[i].lerp(pick[j], f); b = Vector((0, *tips[i])).lerp(Vector((0, *tips[j])), f); hang = 4 * f * (1 - f); line = []
        for k in range(across + 1):
            v = k / across; p = a.lerp(b, v * (1 - scallop * hang)); t = thick * (1 - .78 * v) * (1 - .45 * hang)
            line.append(bm.verts.new((max(t, .012), p.y, p.z)))
        grid.append(line)
    for a, b in zip(grid, grid[1:]):
        for k in range(across): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    rim = [l[0] for l in grid] ; hem = [l[-1] for l in grid] ; loop = rim + grid[-1][1:-1] + hem[::-1] + grid[0][1:-1][::-1]
    zero = [bm.verts.new((0, v.co.y, v.co.z)) for v in loop]
    for i in range(len(loop)): bm.faces.new((loop[i], loop[(i + 1) % len(loop)], zero[(i + 1) % len(loop)], zero[i]))
    return _new(name, bm, mat, 30)


def rays(name, root, tips, mat, r=.03, out=.05):
    """The bones of a fin(): one tapering rod per ray, lying on its surface."""
    n = len(tips); R = spline([(0, *p) for p in root], 4); objs = []
    for i in range(n):
        a, b = R[round(i * (len(R) - 1) / (n - 1))], Vector((0, *tips[i])); path = [a.lerp(b, t) + Vector((out * (1 - .75 * t), 0, 0)) for t in (0, .33, .66, 1.02)]; objs.append(sweep(f"{name}{i}", path, [r, r * .85, r * .6, r * .25], mat, 6))
    return objs


def tint(objs, color):
    """Second colour by place: color(point) -> (r, g, b, amount). For gradients on fins, petals, blades, crystals."""
    for o in (objs if isinstance(objs, list) else [objs]):
        a = o.data.color_attributes.get("tint") or o.data.color_attributes.new("tint", "FLOAT_COLOR", "CORNER")
        for l, d in zip(o.data.loops, a.data): d.color = color(o.data.vertices[l.vertex_index].co)
    return objs


# ------------------------------------------------------------------ parts, texture, files
def part(name, objs, pivot=(0, 0, 0)):
    """One MeshPart. Everything that turns, slides, glows on its own or falls off is its own part with its own pivot."""
    flat = []
    for o in objs: flat += o if isinstance(o, list) else [o]
    PARTS[name] = {"objs": flat, "pivot": Vector(pivot)}


def point(name, y, z, x=0): POINTS[name] = Vector((x, y, z))


def join_parts():
    done = {}
    for name, p in PARTS.items():
        for o in p["objs"]:
            if "tint" not in o.data.color_attributes: a = o.data.color_attributes.new("tint", "FLOAT_COLOR", "CORNER"); a.data.foreach_set("color", [1, 1, 1, 0] * len(o.data.loops))
        bpy.ops.object.select_all(action="DESELECT")
        for o in p["objs"]: o.select_set(True)
        bpy.context.view_layer.objects.active = p["objs"][0]
        if len(p["objs"]) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; done[name] = o
        bm = bmesh.new(); bm.from_mesh(o.data)          # what lies on the mirror plane is never seen
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(v.co.x) < 1e-5 for v in f.verts)], context="FACES"); bm.to_mesh(o.data); bm.free()
    return done


def bake(done, folder, name, size=1024, focus={}, samples=12):
    """One atlas for all parts. focus = {"Core": 1.6} gives a part more pixels per stud."""
    os.makedirs(folder, exist_ok=True); sc = bpy.context.scene; objs = list(done.values())
    for o in objs:
        if "UVMap" not in o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.002); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
        k = focus.get(o.name, 1); L = o.data.uv_layers.active.data; area = sum(p.area for p in o.data.polygons)
        uva = sum(abs(sum(L[i].uv.x * L[j].uv.y - L[j].uv.x * L[i].uv.y for i, j in zip(p.loop_indices, list(p.loop_indices)[1:] + [p.loop_start]))) / 2 for p in o.data.polygons); s = k * math.sqrt(area / max(uva, 1e-9)) * .1
        for l in L: l.uv *= s
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(margin=.0035, rotate=True, scale=True); bpy.ops.object.mode_set(mode="OBJECT")
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.render.bake.margin = max(1, size // 600); imgs = {}; mats = {s.material for o in objs for s in o.material_slots}
    for ch in ("Color", "Roughness", "Metalness", "Emissive"):
        im = bpy.data.images.new(f"{name}_{ch}", size, size); im.colorspace_settings.name = "sRGB" if ch in ("Color", "Emissive") else "Non-Color"; imgs[ch] = im
        for m in mats:
            nt = m.node_tree; e = nt.nodes["BAKE"]; k = json.loads(m["chan"]); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); inp = e.inputs[0]
            for l in list(inp.links): nt.links.remove(l)
            if ch in ("Color", "Roughness"): nt.links.new(nt.nodes["SRC_" + ("color" if ch == "Color" else "rough")].outputs[0], inp)
            elif ch == "Emissive" and k["glow"]: nt.links.new(nt.nodes["SRC_color"].outputs[0], inp)
            else: inp.default_value = (*[k["metal"] if ch == "Metalness" else 0] * 3, 1)
            nt.links.new(e.outputs[0], out.inputs[0]); t = nt.nodes.get("TARGET") or nt.nodes.new("ShaderNodeTexImage"); t.name = "TARGET"; t.image = im; nt.nodes.active = t
        sc.cycles.samples = samples if ch == "Color" else 1
        bpy.ops.object.bake(type="EMIT"); im.filepath_raw = f"{folder}/{name}_{ch}.png"; im.file_format = "PNG"; im.save()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    for ch, s in (("Color", "Base Color"), ("Roughness", "Roughness"), ("Metalness", "Metallic"), ("Emissive", "Emission Color")): t = nt.nodes.new("ShaderNodeTexImage"); t.image = imgs[ch]; nt.links.new(t.outputs[0], b.inputs[s])
    b.inputs["Emission Strength"].default_value = 1.6
    for o in objs: o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))


def finish(done):
    """Mirror to the full body, triangulate, put every part on its pivot, add the attachment points."""
    root = bpy.data.objects.new("Weapon", None); bpy.context.scene.collection.objects.link(root)
    for name, o in done.items():
        bm = bmesh.new(); bm.from_mesh(o.data); geo = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
        for v in geo:
            if isinstance(v, bmesh.types.BMVert): v.co.x = -v.co.x
        bmesh.ops.reverse_faces(bm, faces=[f for f in geo if isinstance(f, bmesh.types.BMFace)]); mid = [v for v in bm.verts if abs(v.co.x) < 1e-5]
        bmesh.ops.remove_doubles(bm, verts=mid, dist=1e-4); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.dissolve_degenerate(bm, dist=2e-5, edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 2e-9], context="FACES_ONLY"); p = PARTS[name]["pivot"]
        for v in bm.verts: v.co -= p
        bm.to_mesh(o.data); bm.free(); o.location = p; o.parent = root
    for n, p in POINTS.items(): e = bpy.data.objects.new("Att_" + n, None); e.empty_display_size = .1; e.location = p; e.parent = root; bpy.context.scene.collection.objects.link(e)
    bpy.context.view_layer.update(); return root


def export(folder, name):
    bpy.ops.object.select_all(action="SELECT"); kw = dict(use_selection=True)
    bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}.glb", export_format="GLB", export_yup=True, **kw)
    bpy.ops.wm.save_as_mainfile(filepath=f"{folder}/{name}.blend", compress=True)


def studio(size=(1500, 700), samples=32, world=("7F8CA3", .5), engine="CYCLES"):
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = lin(world[0]); bg.inputs[1].default_value = world[1]
    for p, e, s, c in (((5, 3, 5), 300, 3, "FFF1DC"), ((-5, 1, 3), 170, 4, "CFE0FF"), ((1, -5, 4), 190, 2, "FFFFFF"), ((3, 5, -3), 70, 3, "BFD8FF")):
        l = bpy.data.lights.new("key", "AREA"); l.energy, l.size, l.color = e, s, lin(c)[:3]; o = bpy.data.objects.new("key", l); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70
    sc.view_settings.view_transform = "Standard"; sc.render.engine = engine; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = size; return cam


def shoot(cam, path, direction, target, dist):
    d = Vector(direction).normalized(); cam.location = Vector(target) + d * dist; cam.rotation_euler = (-d).to_track_quat("-Z", "X" if abs(d.z) > .95 else "Y").to_euler(); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
