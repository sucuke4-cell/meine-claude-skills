# blender -b -P game.py -- <which> <outdir>   -> one light mesh (GLB), colour picture, glow picture, facts (json)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["LITE"] = "1"
import numpy as np
A = sys.argv[sys.argv.index("--")+1:]; WHICH, OUT = A[:2]; KEEP = (WHICH, OUT); HERE = os.path.dirname(os.path.abspath(__file__)); BUDGET = dict(gulp=9500).get(sys.argv[-2], 7500); TEX = 1024
if WHICH == "lava":
    src = open(HERE+"/../lava_umbrella.py", encoding="utf8").read().split("# ============ jobs")[0]; sys.argv = sys.argv[:sys.argv.index("--")+1]+["none", "x"]; exec(src.replace("__file__", "HERE+'/../lava_umbrella.py'"))
else:
    from parts import *; exec(open(HERE+"/u_%s.py" % WHICH, encoding="utf8").read())
WHICH, OUT = KEEP; DROP = ("Loose", "Bubble", "Shine", "Cog", "Firefly", "Rain", "Pearl", "Snow", "Splinters", "Spark", "Ember", "Backdrop"); LEAFY = ("StemLeaf", "L1", "L2", "TailFin", "TailLight")
LIFT = dict(lava=.5, lotus=1.0, deep=1.5).get(WHICH, 1.3); GRIP = Vector((0, 0, -2.9 if WHICH == "lava" else -3.1))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); S = bpy.context.scene; parts = []
def clean(n): return n.split(".")[0].rstrip("0123456789")
for o in list(S.objects):
    if o.type not in ("MESH", "CURVE") or clean(o.name) in DROP: continue
    ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world); names = [s.material.name if s.material else "" for s in ev.material_slots] or [""]
    if len(me.polygons): parts.append((o.name, me, names))
# colours: what the light of the pictures did is painted on, glow goes into its own mask
allv, allt = [], []
for _, me, _ in parts: b = len(allv); allv += [v.co.copy() for v in me.vertices]; me.calc_loop_triangles(); allt += [tuple(b+i for i in t.vertices) for t in me.loop_triangles]
bvh = BVHTree.FromPolygons(allv, allt, all_triangles=True); DIR = [Vector((math.cos(i*2.39996)*math.sqrt(1-((i+.5)/12)**2), math.sin(i*2.39996)*math.sqrt(1-((i+.5)/12)**2), (i+.5)/12)) for i in range(12)]
def occ(p, n, cache={}):
    k = (round(p.x, 1), round(p.y, 1), round(p.z, 1), round(n.x), round(n.y), round(n.z))
    if k not in cache: q = n.to_track_quat("Z", "Y"); s = p+n*.03; cache[k] = 1-.55*sum(1 for d in DIR if bvh.ray_cast(s, q @ d, .8)[0])/12
    return cache[k]
def smooth(x): x = max(0, min(1, x)); return x*x*(3-2*x)
high, low = [], []; bm_ = bpy.data.materials.new("Bake"); bm_.use_nodes = True
for name, me, names in parts:
    vc = me.color_attributes.get("Col"); C_, E_ = [], []
    for p in me.polygons:
        inf = VIEWMAT.get(names[min(p.material_index, len(names)-1)], dict(kind="flat", base=(.5, .5, .5), metal=0, emit=(0, 0, 0))); kd = inf["kind"]
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index; v = tuple(vc.data[vi if vc.domain == "POINT" else li].color)[:3] if vc else (0, 0, 0); col, e = inf["base"], inf["emit"]
            if kd in ("rock", "hotrock"): col = facing(col, p.normal)
            if kd == "vcol": e = tuple(x*inf["es"] for x in v); col = tuple(x*inf["diff"] for x in v)
            if kd[:3] == "hot": e = v; col = lerp(col, (.03, .008, .002), min(1, v[0]))
            g = max(e) if (kd != "vcol" or inf["es"] >= .3) else 0; a = occ(me.vertices[vi].co, p.normal if not p.use_smooth else me.vertices[vi].normal); a = a+(1-a)*min(1, g)
            c = [x*1.12*a+y for x, y in zip(col, e)]; m = max(1, max(c)); C_.append((*(x/m for x in c), 1)); g = min(1, g*.9) if g > .12 else 0; E_.append((g, g, g, 1))
    for q, D in (("ColorB", C_), ("GlowB", E_)): at = me.color_attributes.new(q, "FLOAT_COLOR", "CORNER"); at.data.foreach_set("color", np.array(D, dtype=np.float32).ravel())
    if vc: me.color_attributes.remove(me.color_attributes["Col"])
    for v in me.vertices:      # longer pole, so the canopy sits above the player's head
        far = math.hypot(v.co.x, v.co.y) > .72 and not name.startswith(LEAFY); v.co.z += LIFT if far and v.co.z > (-2.35 if WHICH != "lava" else -1.5) else LIFT*smooth((v.co.z+2.3)/1.5)
    me.materials.clear(); me.materials.append(bm_)
tri = lambda me: sum(len(p.vertices)-2 for p in me.polygons); big = [x for x in parts if tri(x[1]) >= 150]; small = sum(tri(x[1]) for x in parts)-sum(tri(x[1]) for x in big); ratio = min(1, (BUDGET-small)/max(1, sum(tri(x[1]) for x in big)))
print("PLAN", WHICH, "all", small+sum(tri(x[1]) for x in big), "small", small, "ratio %.2f" % ratio)
if small > BUDGET*.75: ratio = min(1, BUDGET/(small+sum(tri(x[1]) for x in big))); big = parts
for o in list(S.objects): bpy.data.objects.remove(o)
def join(L, name):
    obs = []
    for n, me in L: o = bpy.data.objects.new(n, me); S.collection.objects.link(o); obs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); obs[0].name = name; obs[0].data.name = name; return obs[0]
bigset = {x[0] for x in big}; L = []
for n, me, _ in parts:
    c = me.copy()
    if n in bigset and ratio < .98:
        import bmesh; b = bmesh.new(); b.from_mesh(c); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004); b.to_mesh(c); b.free()
        o = bpy.data.objects.new("t", c); S.collection.objects.link(o); d = o.modifiers.new("D", "DECIMATE"); d.ratio = ratio; d.use_collapse_triangulate = True; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); bpy.data.objects.remove(o)
        ang = math.radians(38); b = bmesh.new(); b.from_mesh(c)      # soft where it is round, hard at real edges
        for e in b.edges: e.smooth = e.calc_face_angle(3) < ang
        for f in b.faces: f.smooth = True if any(p.use_smooth for p in me.polygons[:3]) else f.smooth
        b.to_mesh(c); b.free()
    if n in bigset and len(L) < 400 and len(c.polygons) == 0: print('EMPTY', n, len(me.polygons))
    L.append((n, c))
H = join([(n+"_h", me) for n, me, _ in parts], "High"); O = join(L, WHICH)
bpy.ops.object.select_all(action="DESELECT"); O.select_set(True); bpy.context.view_layer.objects.active = O
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.quads_convert_to_tris(); 
while O.data.uv_layers: bpy.ops.object.mode_set(mode="OBJECT"); O.data.uv_layers.remove(O.data.uv_layers[0]); bpy.ops.object.mode_set(mode="EDIT")
O.data.uv_layers.new(name="UVMap"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0022, area_weight=.2); bpy.ops.object.mode_set(mode="OBJECT")
S.render.engine = "CYCLES"; S.cycles.samples = 4; S.cycles.use_denoising = False; S.render.bake.margin = 6
N = bm_.node_tree.nodes; N.clear(); at = N.new("ShaderNodeVertexColor"); em = N.new("ShaderNodeEmission"); ou = N.new("ShaderNodeOutputMaterial"); link(bm_, at.outputs["Color"], em.inputs[0]); link(bm_, em.outputs[0], ou.inputs[0]); tx = N.new("ShaderNodeTexImage"); N.active = tx
def bake(layer, s2a):
    im = bpy.data.images.new(layer+str(s2a), TEX, TEX, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0); tx.image = im; at.layer_name = layer; bpy.ops.object.select_all(action="DESELECT"); O.select_set(True)
    if s2a: H.select_set(True)
    bpy.context.view_layer.objects.active = O; H.hide_render = not s2a; bpy.ops.object.bake(type="EMIT", use_selected_to_active=s2a, cage_extrusion=.05, max_ray_distance=.12, use_clear=True); a = np.empty(TEX*TEX*4, np.float32); im.pixels.foreach_get(a); return a.reshape(TEX, TEX, 4)
def save(a, path):
    from_lin = np.where(a <= .0031308, a*12.92, 1.055*np.power(np.maximum(a, 1e-9), 1/2.4)-.055); im = bpy.data.images.new("o", TEX, TEX, alpha=False); q = np.ones((TEX, TEX, 4), np.float32); q[..., :3] = np.clip(from_lin, 0, 1); im.pixels.foreach_set(q.ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save()
for layer, f in (("ColorB", "color"), ("GlowB", "glow")):
    l = bake(layer, False)
    if ratio < .98: h = bake(layer, True); k = (h[..., 3:] > .98) & ((h[..., :3].sum(-1, keepdims=True) > .004) | (l[..., :3].sum(-1, keepdims=True) < .02)); l = np.where(k, h, l)
    a = l[..., :3]; save(a if f == "color" else np.clip(a, 0, 1)**2.2, "%s/%s_%s.png" % (OUT, WHICH, f))
bpy.data.objects.remove(H); me = O.data
for c in list(me.color_attributes): me.color_attributes.remove(me.color_attributes[c.name if hasattr(c, "name") else c])
me.transform(Matrix.Translation(-GRIP)); co = np.array([v.co for v in me.vertices], dtype=float); lo, hi = co.min(0), co.max(0); c = (lo+hi)/2
O.select_set(True); m = bpy.data.materials.new(WHICH+"Mat"); m.use_nodes = True; me.materials.clear(); me.materials.append(m)
bpy.ops.object.select_all(action="DESELECT"); O.select_set(True); bpy.ops.export_scene.gltf(filepath="%s/%s.glb" % (OUT, WHICH), use_selection=True, export_materials="EXPORT", export_vertex_color="NONE")
json.dump(dict(id=WHICH, tris=len(me.polygons), centre=[round(float(c[0]), 4), round(float(c[2]), 4), round(float(-c[1]), 4)], size=[round(float(hi[0]-lo[0]), 4), round(float(hi[2]-lo[2]), 4), round(float(hi[1]-lo[1]), 4)]), open("%s/%s.json" % (OUT, WHICH), "w"))
# proof picture: the light mesh with only the two pictures on it
N = m.node_tree.nodes; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .7
t1, t2 = N.new("ShaderNodeTexImage"), N.new("ShaderNodeTexImage"); t1.image = bpy.data.images.load("%s/%s_color.png" % (OUT, WHICH)); t2.image = bpy.data.images.load("%s/%s_glow.png" % (OUT, WHICH)); t2.image.colorspace_settings.name = "Non-Color"
link(m, t1.outputs[0], b.inputs["Base Color"]); link(m, t1.outputs[0], b.inputs["Emission Color"]); link(m, t2.outputs[0], b.inputs["Emission Strength"]); studio(shadow_y=None)
for i, (y, p) in enumerate(((0, 9), (150, 25), (30, -28))): aim(y, p, fit=True); render("%s/%s_p%d.png" % (OUT, WHICH, i), 420, 8)
print("GAME", WHICH, len(me.polygons), "tris", os.path.getsize("%s/%s.glb" % (OUT, WHICH))//1000, "KB")
