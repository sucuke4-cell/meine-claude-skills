import bpy, sys, os
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[-1]
IDS = dict(gulp="lantern_brolly", lava="ember_wing", lotus="lotus_light", deep="deep_sea", time="clockwork", wood="forest_spirit", drencher="drencher_brolly", wreck="wreck_brolly", rime="rime_brolly", moor="moor_brolly", glacier="glacier_brolly")
bpy.ops.wm.read_factory_settings(use_empty=True)
for i, (n, uid) in enumerate(IDS.items()):
    bpy.ops.import_scene.gltf(filepath=f"{H}/game/{n}.glb"); o = [x for x in bpy.context.selected_objects if x.type == "MESH"][0]; o.name = uid; o.data.name = uid
    m = bpy.data.materials.new(uid); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Metallic"].default_value = 0; b.inputs["Roughness"].default_value = .7
    t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{H}/game/{n}_color.png"); t.image.name = uid; m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); o.data.materials.clear(); o.data.materials.append(m)
    o.location.x += i*14
    print("PART", uid, len(o.data.polygons), len(o.data.uv_layers))
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_yup=True); print("SIZE", os.path.getsize(OUT)//1000, "KB")
