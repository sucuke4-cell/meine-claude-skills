"""step 2: baked.blend -> rt/set.bin + set.json for three.js (geometry, materials, baked vertex light)"""
import bpy, os, json, time, numpy as np
from PIL import Image
WORK = os.environ.get("FILM3D_WORK", "/home/user/p1work"); W = WORK + "/rt"; t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=WORK + "/baked.blend")
O = {o.name: o for o in bpy.data.objects if o.type == "MESH" and o.name[:3] in ("lm:", "vc:") and "|" not in o.name}; MINE = set(json.load(open(WORK + "/mine.json")))
blob = bytearray(); meta = dict(groups={}, mats={})
def put(a): 
    o = len(blob); blob.extend(a.tobytes()); blob.extend(b'\0' * (-len(blob) % 4)); return [o, int(a.size)]
def imgname(i):
    f = bpy.path.abspath(i.filepath); n = os.path.splitext(os.path.basename(f))[0]
    if f.startswith(W + '/tex/'): return os.path.basename(f)
    ext = '.png' if f.endswith('.png') else '.jpg'; d = f'{W}/tex/{n}{ext}'
    if not os.path.exists(d):
        if f.endswith('.exr'):
            i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * i.channels, np.float32); i.pixels.foreach_get(a); a = a.reshape(h, w, -1)[::-1, :, :3]; a = a if a.shape[2] == 3 else np.repeat(a[..., :1], 3, 2)
            Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(d, quality=92)
        else: import shutil; shutil.copy(f, d) if f.endswith(ext) else Image.open(f).convert('RGB').save(d)
    return n + ext
def walk(sock, d=0):
    if d > 6 or not sock.links: return None
    n = sock.links[0].from_node
    if n.type == 'TEX_IMAGE': return n.image
    for i in n.inputs:
        r = walk(i, d + 1)
        if r: return r
for g, o in O.items():
    for m in [x.material for x in o.material_slots if x.material]:
        if m.name in meta['mats']: continue
        p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p is None or not (walk(p.inputs['Base Color']) or m.name in MINE):   # leaf shaders of the library: take the pictures by name
            q = {k: next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and t_ in n.image.filepath), None) for k, t_ in (('map', '_diff'), ('nor', '_nor'), ('rmap', '_rough'), ('alpha', '_alpha'))}
            meta['mats'][m.name] = dict(color=[.1, .1, .1], rough=.6, metal=0, **{k: imgname(i) for k, i in q.items() if i}); print('by name', m.name, list(meta['mats'][m.name])); continue
        I = p.inputs; d = dict(color=list(I['Base Color'].default_value)[:3], rough=I['Roughness'].default_value, metal=I['Metallic'].default_value)
        for k, q in (('map', 'Base Color'), ('nor', 'Normal'), ('rmap', 'Roughness'), ('alpha', 'Alpha')):
            i = walk(I[q]); 
            if i: d[k] = imgname(i)
        i = walk(I['Emission Color']); e = I['Emission Strength'].default_value
        if i: d['emap'] = imgname(i); d['emit'] = e
        elif e > 0 and max(I['Emission Color'].default_value[:3]) > 0 and m.name in ('lampglass', 'boothlight', 'lampsh'): d['ecol'] = list(I['Emission Color'].default_value)[:3]; d['emit'] = e
        meta['mats'][m.name] = d
    me = o.data; me.calc_loop_triangles(); nl = len(me.loops); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', T); tm = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', tm)
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; no = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
    def uv(n): a = np.empty(nl * 2, np.float32); me.uv_layers[n].data.foreach_get('uv', a); return a.reshape(-1, 2)
    A = [co, no, uv('UVMap')]
    if g.startswith('lm:'): A.append(uv('LM'))
    else:
        for v in [x.name for x in me.color_attributes if x.name.startswith('irr')]: c = np.empty(len(me.vertices) * 4, np.float32); me.color_attributes[v].data.foreach_get('color', c); A.append(c.reshape(-1, 4)[vi, :3])
    K = np.round(np.hstack(A), 4); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    e = dict(loc=list(o.location), rot=o.rotation_euler.z, n=len(ix), pos=put(A[0][ix].astype('<f4')), nor=put(A[1][ix].astype('<f4')), uv=put(A[2][ix].astype('<f4')), parts=[]); e['uv1' if g.startswith('lm:') else 'irr'] = put(A[3][ix].astype('<f4'))
    if len(A) > 4: e['irr_day'] = put(A[4][ix].astype('<f4'))
    for k in np.unique(tm): e['parts'].append([o.material_slots[int(k)].material.name, *put(inv[T.reshape(-1, 3)[tm == k].ravel()].astype('<u4'))])
    meta['groups'][g] = e
open(f'{W}/set.bin', 'wb').write(blob); json.dump(meta, open(f'{W}/set.json', 'w')); print('export', len(blob) >> 20, 'MB', round(time.time() - t0), 's')
