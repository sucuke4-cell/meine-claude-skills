"""Writes out/shapes.glb (upload) from src/Shapes/*.luau, the same data the game shows. Needs only numpy, takes 1 s.
Roblox turns every mesh half a turn around the upright axis on import (measured 2026-12-28), so the file holds them turned the other way.
  python3 tools/shapes_glb.py"""
import base64, glob, json, os, re, struct
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p):
    s = open(p, encoding='utf-8').read(); v, f = (int(re.search(rf'\b{k} = (\d+)', s)[1]) for k in 'vf'); lo, hi = (np.array([float(x) for x in re.search(rf'\b{k} = {{ (.*?) }}', s)[1].split(',')]) for k in ('lo', 'hi')); b = base64.b64decode(re.search(r'\bd = "(.*?)"', s)[1])
    q = np.frombuffer(b[:v * 10], np.uint8).reshape(v, 10); w = lo + q[:, :6].copy().view('<u2') / 65535 * (hi - lo); N = q[:, 6:9].copy().view('i1') / 127.; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    return os.path.basename(p)[:-5], w.astype('f4'), np.frombuffer(b[v * 10:], '<u2').reshape(f, 3).astype('i4'), N.astype('f4'), (q[:, 9] / 255).astype('f4')
def glb(ms, out):
    b, views, acc, meshes, nodes = b'', [], [], [], []
    for i, (n, w, f, N, c) in enumerate(ms):
        ids = []
        for a, ct, ty, tg in ((w, 5126, 'VEC3', 34962), (N, 5126, 'VEC3', 34962), (np.repeat(c[:, None], 3, 1).astype('f4'), 5126, 'VEC3', 34962), (f.reshape(-1).astype('<u4'), 5125, 'SCALAR', 34963)):
            views.append(dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes, target=tg)); e = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty)
            if len(ids) == 0: e.update(min=[float(x) for x in w.min(0)], max=[float(x) for x in w.max(0)])
            acc.append(e); ids.append(len(acc) - 1); b += a.tobytes()
        meshes.append(dict(name=n, primitives=[dict(attributes=dict(POSITION=ids[0], NORMAL=ids[1], COLOR_0=ids[2]), indices=ids[3])])); nodes.append(dict(name=n, mesh=i, translation=[(i % 7) * 4.5, 0, (i // 7) * 6.]))
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(b))])).encode(); j += b' ' * (-len(j) % 4)
    open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)
if __name__ == '__main__':
    turn = np.array([-1, 1, -1], 'f4'); ms = [(n, w * turn, f, N * turn, c) for n, w, f, N, c in (read(p) for p in sorted(glob.glob(f'{ROOT}/src/Shapes/*.luau')))]; glb(ms, f'{ROOT}/out/shapes.glb'); print(len(ms), 'shapes', sum(len(m[2]) for m in ms), 'triangles', os.path.getsize(f'{ROOT}/out/shapes.glb') // 1024, 'KB')
