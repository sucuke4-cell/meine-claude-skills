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
def paint(name, base, deep, edge=None, rough=.4, metal=0., glow=0., vary=.12, grain=3., art=None, lit=None):
    """base = the colour, deep = colour in gaps and under plates, edge = worn / lit rims. glow > 0 = light source.
    art = (picture file, y0, y1, z0, z1): your OWN drawing of the side view, laid over the shape from the side. Narrow faces keep `base`.
    Fill the background of the drawing with the neighbouring colours, or its rim shows as a seam.
    lit = second picture in the same frame: what glows, on black (runes, eye spots, veins)."""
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
        if lit: im2 = N("ShaderNodeTexImage"); im2.image = bpy.data.images.load(os.path.abspath(lit), check_existing=True); im2.extension = "EXTEND"; L(xyz.outputs[0], im2.inputs[0]); lit_col = mix((0, 0, 0, 1), im2.outputs[0], ramp(side.outputs[0], .25, .55))
    if vary: col = mix(col, lin(deep), ramp(noise.outputs["Fac"], .45, .8, 0, vary))
    if not glow: col = mix(lin(deep), col, ramp(ao.outputs["AO"], .2, .9))
    if edge:                                            # real edges only. "Pointiness" would call every small piece one single edge and wash the colour out
        bev, dot = N("ShaderNodeBevel"), N("ShaderNodeVectorMath"); bev.samples = 4; bev.inputs["Radius"].default_value = .012; dot.operation = "DOT_PRODUCT"
        L(bev.outputs[0], dot.inputs[0]); L(geo.outputs["Normal"], dot.inputs[1]); col = mix(col, lin(edge), ramp(dot.outputs["Value"], .995, .90, 0, .8))
    chan = {"color": col, "rough": ramp(noise.outputs["Fac"], .3, .7, rough - .06, rough + .1), "metal": metal, "glow": glow}
    p, out = N("ShaderNodeBsdfPrincipled"), N("ShaderNodeOutputMaterial"); L(col, p.inputs["Base Color"]); L(chan["rough"], p.inputs["Roughness"]); p.inputs["Metallic"].default_value = metal
    if glow: L(col, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow
    if lit: L(lit_col, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 2.; r = N("NodeReroute"); r.name = "SRC_lit"; L(lit_col, r.inputs[0])
    L(p.outputs[0], out.inputs[0])
    e = N("ShaderNodeEmission"); e.name = "BAKE"; m["chan"] = json.dumps({"metal": metal, "glow": 1. if glow else 0.})
    for k in ("color", "rough"): r = N("NodeReroute"); r.name = "SRC_" + k; L(chan[k], r.inputs[0])
    m.diffuse_color = lin(base); return m


# ------------------------------------------------------------------ shapes
def _new(name, bm, mat, smooth=35):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)      # Blender guesses wrong on shapes that end in a point; inside out = black texture
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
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


def fan(name, root, edge, mat, lift=lambda u, v: 0., thick=lambda u, v: .03, nv=8):
    """A wing, leaf or petal that stands free: closed sheet from the point root (y, z) to the outline edge [(y, z), ...]. lift(u, v) = distance from the mirror plane, thick(u, v) = half thickness;
    u runs along the edge, v from root to edge. The mirrored half becomes a second sheet, so from the front the wings open like a book."""
    bm = bmesh.new(); n = len(edge); G = []
    for i, (y, z) in enumerate(edge):
        u = i / (n - 1); line = []
        for k in range(1, nv + 1):
            v = (k / nv) ** .85; p = (root[0] + (y - root[0]) * v, root[1] + (z - root[1]) * v); c, t = lift(u, v), thick(u, v); line.append((bm.verts.new((max(c + t, .001), *p)), bm.verts.new((max(c - t, 0), *p))))
        G.append(line)
    a0 = (bm.verts.new((lift(.5, 0) + thick(.5, 0), *root)), bm.verts.new((max(lift(.5, 0) - thick(.5, 0), 0), *root)))
    for i in range(n - 1):
        A, B = G[i], G[i + 1]; bm.faces.new((a0[0], A[0][0], B[0][0])); bm.faces.new((a0[1], B[0][1], A[0][1])); bm.faces.new((A[-1][0], A[-1][1], B[-1][1], B[-1][0]))
        for k in range(nv - 1): bm.faces.new((A[k][0], A[k + 1][0], B[k + 1][0], B[k][0])); bm.faces.new((A[k][1], B[k][1], B[k + 1][1], A[k + 1][1]))
    for L in (G[0], G[-1]):
        bm.faces.new((a0[0], a0[1], L[0][1], L[0][0]))
        for k in range(nv - 1): bm.faces.new((L[k][0], L[k][1], L[k + 1][1], L[k + 1][0]))
    return _new(name, bm, mat, 40)


def ribbon(name, path, width, mat, thick=.02):
    """A flat band through the points (x, y, z) that lies in the picture plane: tails, straps, tongues of flame. width = one per point."""
    P = [Vector(p) for p in path]; bm = bmesh.new(); R = []; n = len(P)
    for i, p in enumerate(P):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; s = Vector((0, -d.z, d.y)).normalized() * max(width[i], .004); up = Vector((thick * min(1, width[i] / .05), 0, 0)); R.append([bm.verts.new(q) for q in (p - s, p + up, p + s, p - up)])
    for a, b in zip(R, R[1:]):
        for k in range(4): bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return _new(name, bm, mat, 50)


def blade(name, stations, profile, mat):
    """stations = [(y, half width), ...] to the tip; profile = [(place across 0..1, half thickness), ...] from the middle to the cutting edge. Real bevels and a fuller."""
    pr = [(-f, x) for f, x in profile[:0:-1]] + list(profile); bm = bmesh.new(); w0 = max(w for _, w in stations)
    R = [[bm.verts.new((x * min(1, (w / w0) * 1.6 + .02), y, f * w)) for f, x in pr] for y, w in stations]
    for a, b in zip(R, R[1:]):
        for k in range(len(pr) - 1): bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    low = [bm.verts.new((0, v.co.y, v.co.z)) for v in R[0]]
    for k in range(len(pr) - 1): bm.faces.new((R[0][k + 1], R[0][k], low[k], low[k + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:]); return _new(name, bm, mat, 18)


def fur(name, body, rows, length, width, mat, stand=.45, color=None):
    """Pointed tufts in overlapping rows: rows = [(y, count, z middle), ...] from the tail to the head. Every tuft bends back and has its own length."""
    tree = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get()); bm = bmesh.new(); tint = bm.loops.layers.float_color.new("tint")
    for r, (y, count, z) in enumerate(rows):
        for k in range(count):
            q = abs(math.sin(k * 12.9 + r * 78.2) * 43758.5) % 1; a = math.pi / 2 - math.pi * (k + (.25 if r % 2 else .75)) / count; hit, nor, *_ = tree.ray_cast(Vector((math.cos(a) * 3, y, z + math.sin(a) * 3)), Vector((-math.cos(a), 0, -math.sin(a))))
            if hit is None: continue
            back = Vector((0, -1, 0)); back = (back - nor * back.dot(nor)).normalized(); side = back.cross(nor); s = length * (.75 + .5 * q); w = width * (.85 + .3 * q); sway = side * (q - .5) * .35 * s; c = (*color(hit),) if color else (1, 1, 1, 0); R = []
            for v, fat, up in ((-.12, .80, -.06), (.22, 1., .50), (.60, .50, .92)): p = hit + back * v * s + nor * up * stand * s + sway * v * v; R.append([bm.verts.new(p + side * w * fat), bm.verts.new(p + nor * w * fat * .6), bm.verts.new(p - side * w * fat)])
            tip = bm.verts.new(hit + back * s + nor * .85 * stand * s + sway); F = [bm.faces.new(R[0][::-1])]
            for a_, b_ in zip(R, R[1:]): F += [bm.faces.new((a_[i], a_[(i + 1) % 3], b_[(i + 1) % 3], b_[i])) for i in range(3)]
            F += [bm.faces.new((R[-1][i], R[-1][(i + 1) % 3], tip)) for i in range(3)]
            for f in F:
                for l in f.loops: l[tint] = c
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return o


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


def bake(done, folder, name, size=1024, focus={}, samples=12, tiny={}):
    """One atlas for all parts. focus = {"Core": 1.6} gives a part more pixels per stud. tiny = {"fur": .4}: the same per material, for hundreds of small pieces without a drawing."""
    os.makedirs(folder, exist_ok=True); sc = bpy.context.scene; objs = list(done.values())
    for o in objs:
        if "UVMap" not in o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.002); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
        k = focus.get(o.name, 1); L = o.data.uv_layers.active.data; area = sum(p.area for p in o.data.polygons)
        uva = sum(abs(sum(L[i].uv.x * L[j].uv.y - L[j].uv.x * L[i].uv.y for i, j in zip(p.loop_indices, list(p.loop_indices)[1:] + [p.loop_start]))) / 2 for p in o.data.polygons); s = k * math.sqrt(area / max(uva, 1e-9)) * .1
        for l in L: l.uv *= s
        for p in o.data.polygons:
            q = tiny.get(o.material_slots[p.material_index].material.name, 1)
            if q != 1:
                for i in p.loop_indices: L[i].uv *= q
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
            elif ch == "Emissive" and "SRC_lit" in nt.nodes: nt.links.new(nt.nodes["SRC_lit"].outputs[0], inp)
            else: inp.default_value = (*[k["metal"] if ch == "Metalness" else 0] * 3, 1)
            nt.links.new(e.outputs[0], out.inputs[0]); t = nt.nodes.get("TARGET") or nt.nodes.new("ShaderNodeTexImage"); t.name = "TARGET"; t.image = im; nt.nodes.active = t
        sc.cycles.samples = samples if ch == "Color" else 1
        bpy.ops.object.bake(type="EMIT"); im.filepath_raw = f"{folder}/{name}_{ch}.png"; im.file_format = "PNG"; im.save()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    for ch, s in (("Color", "Base Color"), ("Roughness", "Roughness"), ("Metalness", "Metallic"), ("Emissive", "Emission Color")): t = nt.nodes.new("ShaderNodeTexImage"); t.image = imgs[ch]; nt.links.new(t.outputs[0], b.inputs[s])
    b.inputs["Emission Strength"].default_value = 1.6
    for o in objs: o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))


def twin(done, name, new):
    """After bake(): the part once more, mirrored up and down. It shares the texture, so both are twice as sharp."""
    o = done[name].copy(); o.data = done[name].data.copy(); bpy.context.scene.collection.objects.link(o); o.name = o.data.name = new; bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts: v.co.z = -v.co.z
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); p = PARTS[name]["pivot"]; PARTS[new] = {"objs": [], "pivot": Vector((p.x, p.y, -p.z))}; done[new] = o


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


def region(objs, name):
    """Before join_parts(): marks pieces, so rig() can hang them on another chain than the rest of their part (the tail of a wing)."""
    for o in objs: g = o.vertex_groups.new(name="reg_" + name); g.add(range(len(o.data.vertices)), 1, "REPLACE")


def rig(done, chains):
    """After finish(): bones, so thin things bend softly instead of folding like boards. chains = {"Fore": dict(part="WingUp", twin="WingLow", path=[(x, y, z), ...], region=None, parent=None)}
    The path is the middle line of the upper front piece. Every chain exists four times: U / L = up / down, F / B = x > 0 / x < 0. Bone names: ForeUF1, ForeUF2 ... parent = ("Hind", 2) hangs a chain on bone 2 of another one."""
    root = bpy.data.objects["Weapon"]; arm = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig")); bpy.context.scene.collection.objects.link(arm); arm.parent = root; bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); E = arm.data.edit_bones
    flip = lambda p, z, x: Vector((p[0] * x, p[1], p[2] * z)); base = E.new("Body"); base.head, base.tail = (0, 0, 0), (0, .5, 0); base.use_deform = False
    for n, c in chains.items():
        for a, z in (("U", 1), ("L", -1)):
            for b, x in (("F", 1), ("B", -1)):
                last = E[f"{c['parent'][0]}{a}{b}{c['parent'][1]}"] if c.get("parent") else base
                for i in range(len(c["path"]) - 1): e = E.new(f"{n}{a}{b}{i + 1}"); e.head, e.tail = flip(c["path"][i], z, x), flip(c["path"][i + 1], z, x); e.parent = last; last = e
    bpy.ops.object.mode_set(mode="OBJECT"); by = {}
    for n, c in chains.items():
        for key, a in ((c["part"], "U"), (c.get("twin"), "L")):
            if key: by.setdefault(key, []).append((n, c, a))
    for key, L in by.items():
        o = done[key]; me = o.data; P = o.location.copy(); reg = {g.index: g.name[4:] for g in o.vertex_groups if g.name.startswith("reg_")}; todo = []
        for v in me.vertices:
            w = v.co + P; r = next((reg[g.group] for g in v.groups if g.group in reg and g.weight > .5), None); n, c, a = next((q for q in L if q[1].get("region") == r and (q[2] == "U" or len({k[2] for k in L}) == 1)), L[0])
            if c.get("twin") == key: a = "L"
            if c.get("both"): a = "U" if w.z > 0 else "L"
            path = [Vector(p) for p in c["path"]]; q = Vector((abs(w.x), w.y, abs(w.z))); best = (9e9, 0)
            for i, (s, t) in enumerate(zip(path, path[1:])):
                d = t - s; u = (q - s).dot(d) / d.length_squared; k = max(0, min(1, u)); far = (s + d * k - q).length
                if far < best[0]: best = (far, i + k)
            m = len(path) - 1; s = best[1]; j = round(s); todo.append((v.index, n + a + ("F" if w.x >= 0 else "B"), s, j, m))
        for g in list(o.vertex_groups): o.vertex_groups.remove(g)
        for i, name, s, j, m in todo:                       # soft change of .4 of a bone on both sides of every joint
            u = max(0, min(1, (s - j + .4) / .8)); u = u * u * (3 - 2 * u)
            for k, f in (((j, 1 - u), (j + 1, u)) if 0 < j < m else ((max(1, min(m, int(s) + 1)), 1),)):
                if f > 1e-4: (o.vertex_groups.get(f"{name}{k}") or o.vertex_groups.new(name=f"{name}{k}")).add([i], f, "REPLACE")
        mw = o.matrix_world.copy(); o.parent = arm; o.matrix_world = mw; o.modifiers.new("Rig", "ARMATURE").object = arm
    bpy.context.view_layer.update(); return arm


def spine(done, chains):
    """After finish(): bones for everything that is not a pair of wings (fish, snake, dragon, cloth, whip). chains = {"Spine": dict(parts=["Body", "Tail"], path=[(x, y, z), ...], mirror=False, region=None, parent=None)}
    One chain may run through several parts, so there is no step between them. What lies before its first point stays stiff (bone "Body"). mirror=True: a second chain for x < 0 (names SideF1.., SideB1..). region: only pieces marked with region() move, the rest of the part stays stiff."""
    root = bpy.data.objects["Weapon"]; arm = bpy.data.objects.new("Rig", bpy.data.armatures.new("Rig")); bpy.context.scene.collection.objects.link(arm); arm.parent = root; bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT"); E = arm.data.edit_bones
    base = E.new("Body"); base.head, base.tail = (0, 0, 0), (0, .5, 0)
    for n, c in chains.items():
        for side, x in ((("F", 1), ("B", -1)) if c.get("mirror") else (("", 1),)):
            last = E[c["parent"]] if c.get("parent") else base
            for i, (p, q) in enumerate(zip(c["path"], c["path"][1:])): e = E.new(f"{n}{side}{i + 1}"); e.head, e.tail = (p[0] * x, *p[1:]), (q[0] * x, *q[1:]); e.parent = last; last = e
    bpy.ops.object.mode_set(mode="OBJECT"); by = {}
    for n, c in chains.items(): [by.setdefault(k, []).append((n, c)) for k in c["parts"]]
    for key, L in by.items():
        o = done[key]; P = o.location.copy(); reg = {g.index: g.name[4:] for g in o.vertex_groups if g.name.startswith("reg_")}; todo = []
        for v in o.data.vertices:
            w = v.co + P; r = next((reg[g.group] for g in v.groups if g.group in reg and g.weight > .5), None); hit = next(((n, c) for n, c in L if c.get("region") == r), None)
            if not hit: todo.append((v.index, {"Body": 1.})); continue
            n, c = hit; path = [Vector(p) for p in c["path"]]; q = Vector((abs(w.x), w.y, w.z)) if c.get("mirror") else w; best = (9e9, 0)
            for i, (a, b) in enumerate(zip(path, path[1:])):
                d = b - a; u = (q - a).dot(d) / d.length_squared; k = max(0, min(1, u)); far = (a + d * k - q).length
                if far < best[0] - 1e-6: best = (far, i + (u if (i == 0 and u < 0) else k))
            x = best[1]; m = len(path) - 1; name = lambda i: "Body" if i < 1 else f"{n}{('F' if w.x >= 0 else 'B') if c.get('mirror') else ''}{min(i, m)}"; j = round(x); u = max(0, min(1, (x - j + .45) / .9)); u = u * u * (3 - 2 * u); g = {}      # soft change on both sides of every joint, also at the first one
            for i, f in ((j, 1 - u), (j + 1, u)): g[name(i)] = g.get(name(i), 0) + f
            todo.append((v.index, g))
        for g in list(o.vertex_groups): o.vertex_groups.remove(g)
        for i, G in todo:
            for k, f in G.items():
                if f > 1e-4: (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i], f, "REPLACE")
        mw = o.matrix_world.copy(); o.parent = arm; o.matrix_world = mw; o.modifiers.new("Rig", "ARMATURE").object = arm
    bpy.context.view_layer.update(); return arm


def export(folder, name):
    for o in bpy.data.objects:                             # the paint helpers are baked in; left in the file they would tint the item a second time
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name == name:
            for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
    bpy.ops.object.select_all(action="SELECT"); kw = dict(use_selection=True)
    bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}.glb", export_format="GLB", export_yup=True, **kw)
    bpy.data.orphans_purge(do_recursive=True)              # the drawings are baked in now
    for i in bpy.data.images:                              # textures next to the .blend, so the folder can be moved
        if i.source == "FILE" and i.filepath and os.path.exists(f"{folder}/{os.path.basename(i.filepath)}"): i.filepath = "//" + os.path.basename(i.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f"{folder}/{name}.blend"), compress=True, relative_remap=False)


def studio(size=(1500, 700), samples=32, world=("7F8CA3", .5), engine="CYCLES"):
    sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = lin(world[0]); bg.inputs[1].default_value = world[1]
    for p, e, s, c in (((5, 3, 5), 300, 3, "FFF1DC"), ((-5, 1, 3), 170, 4, "CFE0FF"), ((1, -5, 4), 190, 2, "FFFFFF"), ((3, 5, -3), 70, 3, "BFD8FF")):
        l = bpy.data.lights.new("key", "AREA"); l.energy, l.size, l.color = e, s, lin(c)[:3]; o = bpy.data.objects.new("key", l); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70
    sc.view_settings.view_transform = "Standard"; sc.render.engine = engine; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = size; return cam


def shoot(cam, path, direction, target, dist):
    d = Vector(direction).normalized(); cam.location = Vector(target) + d * dist; cam.rotation_euler = (-d).to_track_quat("-Z", "X" if abs(d.z) > .95 else "Y").to_euler(); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
