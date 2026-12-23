"""photo3d: helpers to turn ONE picture into a complete 3D object in Blender (all sides, not a relief).
Picture pixels are only used to MEASURE. Every part is then built as a closed solid around the object's own axis.
World: X right, -Y towards the viewer (front), Z up. 100 px = 1 m by default."""
import bpy, math, os, sys, json, base64
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
LITE = os.environ.get("LITE") == "1"          # light mesh for the browser viewer / game
C = {}                                        # camera of the picture
VIEWMAT = {}                                  # how the viewer shows each material
def start(yaw=0, pitch=8, cx=627, cy=627, scale=100):
    """yaw/pitch: from which direction the picture shows the object (degrees)"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t, p = math.radians(yaw), math.radians(pitch); C.update(t=t, p=p, ct=math.cos(t), st=math.sin(t), cp=math.cos(p), sp=math.sin(p), cx=cx, cy=cy, s=scale)
def P(x, y, d=0):
    """picture pixel + depth (px towards the viewer, 0 = middle of the object) -> 3D point"""
    X = (x-C["cx"]-d*C["st"])/C["ct"]; return Vector((X, -d, (C["cy"]-y-X*C["st"]*C["sp"]+d*C["ct"]*C["sp"])/C["cp"]))/C["s"]
def pixel(v):
    X, d = v[0]*C["s"], -v[1]*C["s"]; return C["cx"]+X*C["ct"]+d*C["st"], C["cy"]-(v[2]*C["s"]*C["cp"]+X*C["st"]*C["sp"]-d*C["ct"]*C["sp"])
def mid(y, d): return (C["cx"]+d*C["st"], y, d)     # a point on the middle line (x = 0) at that depth
# ------------------------------------------------------------ colour
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)
def srgb(c): return tuple(max(0, min(1, 12.92*x if x <= .0031308 else 1.055*x**(1/2.4)-.055)) for x in c)
def lerp(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b))
def ramp(stops, t):
    t = max(stops[0][0], min(stops[-1][0], t))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b: return lerp(lin(ca), lin(cb), (t-a)/(b-a))
FACING = (("x",-.25,-.85,.35,"3d4766"),("x",.35,.9,.3,"5c4c4a"),("z",.12,.8,.6,"46404a"),("z",.02,-.5,.85,"140e10"))
def facing(col, n):
    for ax, lo, hi, amt, c in FACING: col = lerp(col, lin(c), amt*max(0, min(1, ((n.x if ax == "x" else n.z)-lo)/(hi-lo))))
    return col
def link(m, a, b): m.node_tree.links.new(a, b)
def mat(name, base, rough=.5, metal=0, emit=None, es=0, kind="flat"):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(base), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*lin(emit), 1); b.inputs["Emission Strength"].default_value = es
    VIEWMAT[name] = dict(kind=kind, base=lin(base), rough=rough, metal=metal, emit=tuple(x*es for x in lin(emit)) if emit else (0, 0, 0)); return m
def painted(m, dark, light, scale=1.6, tops=False):
    """uneven hand painted colour; tops=True: lighter on top, bluish left, dark below, dark in corners"""
    N = m.node_tree.nodes; t = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 3
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68
    for e, c in zip(r.color_ramp.elements, (dark, light)): e.color = (*lin(c), 1)
    link(m, t.outputs["Object"], n.inputs["Vector"]); link(m, n.outputs["Fac"], r.inputs["Fac"]); last = r.outputs["Color"]
    VIEWMAT[m.name].update(base=lerp(lin(dark), lin(light), .5), kind="rock" if tops else "flat")
    if tops:
        g = N.new("ShaderNodeNewGeometry"); x = N.new("ShaderNodeSeparateXYZ"); link(m, g.outputs["True Normal"], x.inputs[0])
        for ax, lo, hi, amt, c in FACING:
            q = N.new("ShaderNodeMapRange"); q.inputs[1].default_value = lo; q.inputs[2].default_value = hi; q.inputs[4].default_value = amt; k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; k.inputs[7].default_value = (*lin(c), 1)
            link(m, x.outputs[ax.upper()], q.inputs[0]); link(m, q.outputs[0], k.inputs[0]); link(m, last, k.inputs[6]); last = k.outputs[2]
        ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.inputs["Distance"].default_value = .45; mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .35; mr.inputs[2].default_value = .95; mr.inputs[3].default_value = .28
        k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; k.blend_type = "MULTIPLY"; k.inputs[0].default_value = 1; link(m, ao.outputs["AO"], mr.inputs[0]); link(m, last, k.inputs[6]); link(m, mr.outputs[0], k.inputs[7]); last = k.outputs[2]
    link(m, last, N["Principled BSDF"].inputs["Base Color"])
def glowpaint(name, es, rough=.45, diff=.1):
    """colour comes from vertex colours ('Col') and glows"""
    m = mat(name, "000000", rough); N = m.node_tree.nodes; a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; b = N["Principled BSDF"]
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (diff, diff, diff, 1)
    link(m, a.outputs["Color"], mx.inputs[6]); link(m, mx.outputs[2], b.inputs["Base Color"]); link(m, a.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = es
    if diff < .4: b.inputs["Specular IOR Level"].default_value = .15
    VIEWMAT[name].update(kind="vcol", es=es, diff=diff); return m
def hotrock(name, base, dark=None, light=None):
    """rock with glowing cracks: glow is painted into 'Col' by lava()"""
    m = mat(name, base, .48); N = m.node_tree.nodes; b = N["Principled BSDF"]
    if dark: painted(m, dark, light, 1.6, True)
    VIEWMAT[name]["kind"] = "hotrock" if dark else "hotedge"
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "Col"; link(m, a.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1
    sx = N.new("ShaderNodeSeparateColor"); link(m, a.outputs["Color"], sx.inputs[0]); k = N.new("ShaderNodeMix"); k.data_type = "RGBA"; k.inputs[7].default_value = (.03, .008, .002, 1); link(m, sx.outputs[0], k.inputs[0])
    q = N.new("ShaderNodeMapRange"); q.inputs[3].default_value = .5; q.inputs[4].default_value = .02; link(m, sx.outputs[0], q.inputs[0]); link(m, q.outputs[0], b.inputs["Specular IOR Level"])
    if dark: link(m, b.inputs["Base Color"].links[0].from_socket, k.inputs[6])
    else: k.inputs[6].default_value = (*lin(base), 1)
    link(m, k.outputs[2], b.inputs["Base Color"]); return m
# ------------------------------------------------------------ shapes
def bevelmod(o, w, second):
    b = o.modifiers.new("Bevel", "BEVEL"); b.width = w; b.segments = 1 if LITE else 2; b.limit_method = "ANGLE"; b.angle_limit = math.radians(24); b.material = 1 if second else -1; b.harden_normals = True; o.modifiers.new("Normals", "WEIGHTED_NORMAL")      # soft light along the edges
def obj(name, verts, faces, mats, bevel=0, mirror=False, cols=None, smooth=False, solid=0, fix=True):
    """mesh object; mats[1] (optional) colours the bevelled edges; cols = one linear colour per vertex"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if cols:
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        for i, c in enumerate(cols): ca.data[i].color = (*c, 1)
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if fix:
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    if mirror: x = o.modifiers.new("Mirror", "MIRROR"); x.use_clip = True; x.merge_threshold = .004
    if solid: k = o.modifiers.new("Solid", "SOLIDIFY"); k.thickness = solid; k.offset = 0
    if bevel: bevelmod(o, bevel, len(mats) > 1)
    return o
def loft(name, rings, mats, bevel=.016, mirror=False, tip=None, cap=True, cols=None, **k):
    """closed solid through cross sections (all with the same number of points); tip = end in a point"""
    n = len(rings[0]); V = [v for r in rings for v in r]; F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(rings)-1) for j in range(n)]; b = (len(rings)-1)*n
    if tip is not None: q = len(V); V.append(tip); F += [(b+j, b+(j+1) % n, q) for j in range(n)]
    else: F.append(tuple(range(b, b+n)))
    if cap: F.append(tuple(range(n))[::-1])
    return obj(name, V, F, mats, bevel, mirror, cols, **k)
def turned(name, prof, mats, sides=32, bevel=0, rot=0, smooth=True, tip=None, cols=None):
    """round part around the Z axis; prof = [(z, radius), ...] in metres"""
    o = loft(name, [[Vector((r*math.cos(a), r*math.sin(a), z)) for a in [math.tau*i/sides+rot for i in range(sides)]] for z, r in prof], mats, bevel, tip=tip, smooth=smooth, cols=cols)
    if smooth: o.modifiers.new("Split", "EDGE_SPLIT").split_angle = math.radians(35)
    return o
def sweep(name, path, section, sizes, mats, up, bevel=.02, tip=None):
    """beam along a path. section = [(side, height)], up = direction that counts as 'height' at each path point"""
    R = []
    for i, p in enumerate(path):
        t = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized(); s = t.cross(up[i]).normalized(); h = s.cross(t).normalized(); R.append([p+s*(a*sizes[i])+h*(b*sizes[i]) for a, b in section])
    return loft(name, R, mats, bevel, tip=tip)
def tube(name, pts, r, m, closed=False, taper=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 0 if LITE else 2; s = cu.splines.new("POLY"); s.points.add(len(pts)-1); s.use_cyclic_u = closed; cu.materials.append(m)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = taper(i/(len(pts)-1)) if taper else 1
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); return o
def spline(pts, n):
    """n+1 evenly spaced samples of a smooth curve through the points"""
    pts = [Vector(p) for p in pts]; L = [0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1]+max(1e-6, (b-a).length))
    out = []; e = len(pts)-1
    for i in range(n+1):
        t = L[-1]*i/n; k = max(j for j in range(e) if L[j] <= t+1e-9); u = (t-L[k])/(L[k+1]-L[k]); g = lambda j: (pts[min(j+1, e)]-pts[max(j-1, 0)])/(L[min(j+1, e)]-L[max(j-1, 0)])*(L[k+1]-L[k])
        out.append((2*u**3-3*u**2+1)*pts[k]+(u**3-2*u**2+u)*g(k)+(-2*u**3+3*u**2)*pts[k+1]+(u**3-u**2)*g(k+1))
    return out
def refine(rings, times):
    """extra (outer, inner, depth, halfdepth) sections on a smooth curve through the given ones"""
    q = [[Vector((*o, 0)), Vector((*i, 0)), Vector((d, h, 0))] for o, i, d, h in rings]
    for _ in range(times):
        out = []
        for b in range(len(q)-1): p = [q[max(b-1, 0)], q[b], q[b+1], q[min(b+2, len(q)-1)]]; out += [p[1], [(9*(y+z)-x-w)/16 for x, y, z, w in zip(*p)]]
        q = out+[q[-1]]
    return [((a.x, a.y), (b.x, b.y), c.x, c.y) for a, b, c in q]
def lava(name, rings, tip, cracks, heat, mats, start=(), wide=2.7, step=None):
    """horn/hook measured in the picture. rings: (outer px, inner px, depth, half thickness). cracks: polylines in picture px"""
    R = []; step = step or (.058 if LITE else .021)
    for (ox, oy), (ix, iy), d, h in list(start)+refine(rings, 1 if LITE else 2):
        a, b = [(ox+(ix-ox)*t, oy+(iy-oy)*t) for t in (.24, .66)]; R.append([P(ox, oy, d), P(*a, d+h*.86), P(*b, d+h), P(ix, iy, d), P(*b, d-h), P(*a, d-h*.86)])
    o = loft(name, R, mats, .017, tip=tip and P(*tip)); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="Bevel")
    import bmesh; me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(8):
        e = [e for e in bm.edges if e.calc_length() > step]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1); bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); ends = [p for c in cracks for p in c]; wid = lambda c, i: wide if 0 < i < len(c)-1 or ends.count(c[i]) > 1 else .5
    segs = [(c[i], c[i+1], wid(c, i), wid(c, i+1)) for c in cracks for i in range(len(c)-1)]; hot = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    def sd(px, py, a, b, wa, wb): dx, dy = b[0]-a[0], b[1]-a[1]; t = max(0, min(1, ((px-a[0])*dx+(py-a[1])*dy)/(dx*dx+dy*dy+1e-9))); return math.hypot(px-a[0]-t*dx, py-a[1]-t*dy), wa+(wb-wa)*t
    for v in me.vertices:
        px, py = pixel(v.co); dist, core = min((sd(px, py, *q) for q in segs), key=lambda z: z[0]-z[1]); g = math.exp(-max(0, dist-core)/6.5); k = max(0, min(1, (core+.8-dist)/1.6))
        hot.data[v.index].color = (*lerp(ramp([(0,"000000"),(.2,"360b04"),(.5,"b92c04"),(.8,"f75e04"),(1,"ff8d06"),(1.27,"ffc81a")], max(heat(px, py), g*.62)), lin("ffc208"), k), 1)
    return o
def mirrored(o):
    """real mirrored copy on the other side"""
    import bmesh; c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); c.data.flip_normals(); return c
# ------------------------------------------------------------ studio, pictures
def area(name, pos, size, power, col, rig, target=(0, 0, 2)):
    l = bpy.data.lights.new(name, "AREA"); l.size = size; l.energy = power; l.color = lin(col); o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.parent = rig
def studio(width=12.54, sky=("24314b","2a3a5b","24334f"), shadow_y=None):
    """camera like the picture, lights that turn with the camera (so the back is as well lit as the front), backdrop, glow"""
    S = bpy.context.scene; rig = bpy.data.objects.new("Rig", None); S.collection.objects.link(rig)
    area("SkyLeft", (-9,-5,11), 5, 2300, "b9ccf5", rig); area("SkyRight", (8,-6,10), 5, 1300, "ffdcd6", rig); area("Front", (1,-13,3), 7, 260, "ffe9e4", rig); area("RimLeft", (-9,4,1), 4, 520, "8fb2ff", rig); area("RimRight", (9,4,2), 4, 380, "e7c6d8", rig)
    S.world = bpy.data.worlds.new("World"); S.world.use_nodes = True; b = S.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (*lin("3a4a72"), 1); b.inputs[1].default_value = .2
    c = bpy.data.cameras.new("Camera"); c.type = "ORTHO"; c.ortho_scale = width; cam = bpy.data.objects.new("Camera", c); S.collection.objects.link(cam); S.camera = cam; c.clip_end = 100
    m = bpy.data.materials.new("Backdrop"); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); t = N.new("ShaderNodeUVMap"); x = N.new("ShaderNodeSeparateXYZ"); r = N.new("ShaderNodeValToRGB"); e = N.new("ShaderNodeEmission"); o = N.new("ShaderNodeOutputMaterial")
    link(m, t.outputs[0], x.inputs[0]); link(m, x.outputs["Y"], r.inputs[0]); link(m, e.outputs[0], o.inputs[0]); last = r.outputs[0]
    r.color_ramp.elements[0].color = (*lin(sky[2]), 1); r.color_ramp.elements[1].color = (*lin(sky[0]), 1); r.color_ramp.elements.new(.36).color = (*lin(sky[1]), 1)
    if shadow_y is not None:
        a = N.new("ShaderNodeVectorMath"); a.operation = "SUBTRACT"; a.inputs[1].default_value = (.5, shadow_y, 0); k = N.new("ShaderNodeVectorMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = (2.35, 13, 0); l = N.new("ShaderNodeVectorMath"); l.operation = "LENGTH"
        q = N.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHERSTEP"; q.inputs[2].default_value = 1.05; q.inputs[3].default_value = .25; u = N.new("ShaderNodeMix"); u.data_type = "RGBA"; u.blend_type = "MULTIPLY"; u.inputs[0].default_value = 1
        link(m, t.outputs[0], a.inputs[0]); link(m, a.outputs[0], k.inputs[0]); link(m, k.outputs[0], l.inputs[0]); link(m, l.outputs["Value"], q.inputs[0]); link(m, last, u.inputs[6]); link(m, q.outputs[0], u.inputs[7]); last = u.outputs[2]
    link(m, last, e.inputs[0]); h = width/2; bd = obj("Backdrop", [(-h,-h,-28),(h,-h,-28),(h,h,-28),(-h,h,-28)], [(0,1,2,3)], [m], fix=False); bd.parent = cam; bd.visible_diffuse = bd.visible_glossy = bd.visible_shadow = False
    uv = bd.data.uv_layers.new()
    for l in bd.data.loops: uv.data[l.index].uv = ((0,0),(1,0),(1,1),(0,1))[l.vertex_index]
    S.render.engine = "CYCLES"; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.adaptive_threshold = .02; S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "PNG"
    g = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); S.compositing_node_group = g; g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); rl = g.nodes.new("CompositorNodeRLayers"); gl = g.nodes.new("CompositorNodeGlare"); go = g.nodes.new("NodeGroupOutput")
    for k, v in dict(Type="Bloom", Quality="High", Threshold=.5, Strength=.7, Size=.22, Tint=(1, .36, .1, 1)).items(): gl.inputs[k].default_value = v
    g.links.new(rl.outputs["Image"], gl.inputs["Image"]); g.links.new(gl.outputs["Image"], go.inputs[0]); aim()
def aim(yaw=None, pitch=None, centre=(0, 0, 0), fit=False):
    """turn the camera; without values: exactly the picture's view. fit=True: frame the whole object, whatever its size"""
    t = C["t"] if yaw is None else math.radians(yaw); p = C["p"] if pitch is None else math.radians(pitch); S = bpy.context.scene
    f = Vector((-math.sin(t)*math.cos(p), math.cos(t)*math.cos(p), -math.sin(p))); r = Vector((math.cos(t), math.sin(t), 0)); u = r.cross(f)
    S.camera.matrix_world = Matrix.Translation(Vector(centre)-f*18) @ Matrix((r, u, -f)).transposed().to_4x4(); bpy.data.objects["Rig"].rotation_euler.z = t
    if fit:
        bpy.context.view_layer.update(); pts = [m @ v.co for o in S.objects if o.type == "MESH" and o.name != "Backdrop" for m in (o.matrix_world,) for v in o.data.vertices]; a, b = [p.dot(r) for p in pts], [p.dot(u) for p in pts]; w = 1.12*max(max(a)-min(a), max(b)-min(b))
        S.camera.matrix_world = Matrix.Translation(r*((max(a)+min(a))/2)+u*((max(b)+min(b))/2)-f*18) @ Matrix((r, u, -f)).transposed().to_4x4(); k = w/S.camera.data.ortho_scale; S.camera.data.ortho_scale = w; q = bpy.data.objects["Backdrop"].scale; q.x *= k; q.y *= k
def render(path, size=700, spp=24):
    S = bpy.context.scene; S.cycles.samples = spp; S.render.resolution_x = S.render.resolution_y = size; S.render.filepath = path; bpy.ops.render.render(write_still=True)
VIEWS = [("front", 0, 8), ("side", 90, 8), ("back", 180, 8), ("top", 0, 90), ("under", 0, -90), ("front34", 40, 28), ("back34", 145, 28), ("low34", 35, -30)]
# ------------------------------------------------------------ export: turnable page + GLB
def triangles():
    """every visible triangle with colour, glow, normal and corner darkening"""
    import numpy as np
    dg = bpy.context.evaluated_depsgraph_get(); pos, nor, base, emi, met = [], [], [], [], []
    for o in bpy.context.scene.objects:
        if o.type not in ("MESH", "CURVE") or o.name.startswith("Backdrop"): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); W = o.matrix_world; ca = me.color_attributes.get("Col"); names = [s.material.name if s.material else "" for s in ev.material_slots] or [""]
        for t in me.loop_triangles:
            inf = VIEWMAT.get(names[min(t.material_index, len(names)-1)], dict(kind="flat", base=(.5, .5, .5), metal=0, emit=(0, 0, 0))); smooth = me.polygons[t.polygon_index].use_smooth
            for k, (li, vi) in enumerate(zip(t.loops, t.vertices)):
                n = me.corner_normals[li].vector if smooth else t.normal; col = inf["base"]; e = inf["emit"]; vc = tuple(ca.data[vi if ca.domain == "POINT" else li].color)[:3] if ca else (0, 0, 0)
                if names[min(t.material_index, len(names)-1)].endswith("Edge") and inf["kind"] != "vcol" and not any(e): col = tuple(x*.7 for x in col)
                if inf["kind"] in ("rock", "hotrock"): col = facing(col, t.normal)
                if inf["kind"] == "vcol": e = tuple(x*inf["es"] for x in vc); col = tuple(x*inf["diff"] for x in vc)
                if inf["kind"][:3] == "hot": e = vc; col = lerp(col, (.03, .008, .002), min(1, vc[0]))
                pos.append(tuple(W @ me.vertices[vi].co)); nor.append(tuple(n)); base.append(srgb(col)); emi.append(tuple(math.sqrt(max(0, min(4, x))/4) for x in e)); met.append(inf["metal"])
        ev.to_mesh_clear()
    return [np.array(a, dtype=float) for a in (pos, nor, base, emi, met)]
def export_glb(path, name):
    """one mesh with the finished colours painted on the corners (other programs do not know our Blender materials)"""
    import bmesh, numpy as np
    pos, nor, base, emi, met = triangles(); n = len(pos); me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in pos], [], [(i, i+1, i+2) for i in range(0, n, 3)])
    ca = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER"); col = np.ones((n, 4)); col[:, :3] = np.clip(np.maximum(base*1.25, np.minimum(1, emi*2)), 0, 1); ca.data.foreach_set("color_srgb", col.ravel()); me.color_attributes.active_color = ca
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bm.to_mesh(me); bm.free(); m = bpy.data.materials.new(name); m.use_nodes = True; a = m.node_tree.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Color"; link(m, a.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); me.materials.append(m)
    for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.select_set(True); bpy.ops.export_scene.gltf(filepath=path, use_selection=True); print("GLB", path, len(me.polygons), "triangles")
def export_page(path, title, sub=""):
    """one self-contained HTML file: turn, zoom, front/side/back/top/under. No internet needed."""
    import numpy as np
    pos, nor, base, emi, met = triangles(); n = len(pos); tri = np.arange(n).reshape(-1, 3); bvh = BVHTree.FromPolygons([tuple(p) for p in pos], [tuple(map(int, t)) for t in tri]); ao = np.ones(n); cache = {}
    dirs = [Vector((math.cos(i*2.39996)*math.sqrt(1-((i+.5)/14)**2), math.sin(i*2.39996)*math.sqrt(1-((i+.5)/14)**2), (i+.5)/14)) for i in range(14)]
    for i in range(n):
        key = (*pos[i].round(2), *nor[i].round(1))
        if key not in cache:
            N = Vector(nor[i]); q = N.to_track_quat("Z", "Y"); p = Vector(pos[i])+N*.02; cache[key] = 1-.8*sum(1 for d in dirs if bvh.ray_cast(p, q @ d, .7)[0])/14
        ao[i] = cache[key]
    lo, hi = pos.min(0), pos.max(0); c = (lo+hi)/2; size = float(max(np.linalg.norm((pos-c)[:, :2], axis=1).max()*2, hi[2]-lo[2])); dt = np.dtype([("p", "<i2", 3), ("ao", "u1"), ("m", "u1"), ("n", "i1", 3), ("x", "u1"), ("b", "u1", 3), ("y", "u1"), ("e", "u1", 3), ("z", "u1")]); d = np.zeros(n, dt)
    d["p"] = np.round((pos-c)/size*60000).clip(-32767, 32767); d["ao"] = ao*255; d["m"] = met*255; d["n"] = (nor*127).clip(-127, 127); d["b"] = base*255; d["e"] = emi*255
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer.html"), encoding="utf8").read(); t = t.replace("__TITLE__", title).replace("__SUB__", sub).replace("__DATA__", base64.b64encode(d.tobytes()).decode())
    open(path, "w", encoding="utf8").write(t); print("PAGE", path, n//3, "triangles")
