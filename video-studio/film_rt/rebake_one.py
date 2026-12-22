"""rebake_one.py lm:booth 1536 96 : bake one light map again, finer (same UVs, set.bin stays valid); then run denoise_lm.py"""
import bpy, sys, os, time, numpy as np
W = os.environ.get('FILM3D_WORK', '/home/user/p1work'); g, n, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); bpy.ops.wm.open_mainfile(filepath=W + '/baked.blend'); s = bpy.context.scene; s.cycles.samples = spp; o = bpy.data.objects[g]; t = time.time()
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; im = bpy.data.images.new(g, n, n, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; o.data.uv_layers.active = o.data.uv_layers['LM']
for m in {x.material for x in o.material_slots if x.material}: k = m.node_tree.nodes.new('ShaderNodeTexImage'); k.image = im; m.node_tree.nodes.active = k
s.render.bake.margin = 6; bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES', uv_layer='LM'); a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{W}/rt/lm_{g[3:]}.npy', a.reshape(n, n, 4)[..., :3]); print('rebaked', g, round(time.time() - t))
