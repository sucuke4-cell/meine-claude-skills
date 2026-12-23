"""step 1: build the set and bake its light (Cycles) -> rt/lm_*.npy + baked.blend.  bake_light.py <map size> <samples>   env FILM_SET=fog1 (default phone1)
a set may have VARIANTS (e.g. night and day): one light map per variant, names end with the variant"""
import sys, os, json, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/../film3d']
from film_tools import *; reset()
import numpy as np, importlib; NAME = os.environ.get('FILM_SET', 'phone1'); S = importlib.import_module('set_' + NAME)
if NAME == 'phone1': import lights_phone1; add_lights = lambda v: lights_phone1.add_lights(S)
else: add_lights = S.add_lights
VAR = getattr(S, 'VARIANTS', [''])
RES = int(sys.argv[1]); SPP = int(sys.argv[2]); W = S.OUT; s = bpy.context.scene; t0 = time.time(); O = S.build(); print('build', time.time() - t0, flush=True)
s.cycles.samples = SPP; s.cycles.use_adaptive_sampling = False; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; s.cycles.sample_clamp_indirect = 3; s.cycles.caustics_reflective = False; s.render.use_persistent_data = True
b = s.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 6; big = getattr(S, 'BIG', None) or dict(zip(['lm:street', 'lm:far', 'lm:h_fruit', 'lm:h_books', 'lm:booth'], [1.5, 1, 1, 1, .5]))
def sel(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
SPP_ = bpy.context.scene.cycles.samples
for v in VAR:
  add_lights(v)
  for g, o in O.items():
    t = time.time(); bpy.context.scene.cycles.samples = getattr(S, 'SPP', {}).get(g, SPP_); sel(o); me = o.data
    if g.startswith('lm:'):
        n = int(RES * big.get(g, .5) // 4 * 4)
        if 'LM' not in me.uv_layers: u = me.uv_layers.new(name='LM'); me.uv_layers.active = u; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=2.5 / n, area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
        im = bpy.data.images.new(g, n, n, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; tmp = []
        for m in {x.material for x in o.material_slots if x.material}: k = m.node_tree.nodes.new('ShaderNodeTexImage'); k.image = im; m.node_tree.nodes.active = k; tmp.append((m, k))
        bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES', uv_layer='LM'); [m.node_tree.nodes.remove(k) for m, k in tmp]
        a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{W}/lm_{g[3:]}{v}.npy', a.reshape(n, n, 4)[..., :3]); bpy.data.images.remove(im)
    else:
        if v == VAR[0]: [me.color_attributes.remove(a) for a in list(me.color_attributes)]
        c = me.color_attributes.new('irr' + v, 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = c; bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS')
    if 'plank' not in g: print(g + v, len(me.polygons), round(time.time() - t, 1), 's', flush=True)
json.dump(list(S.MATS), open(S.WORK + '/mine.json', 'w')); bpy.ops.wm.save_as_mainfile(filepath=S.WORK + '/baked.blend'); print('baked', round(time.time() - t0), 's', flush=True)
