"""python test_art.py   tests paint(art=...): a drawing on the side of a plate arrives at the right place in the baked atlas"""
import os, sys, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from weapon_kit import *; import numpy as np; from PIL import Image
d = tempfile.mkdtemp(); a = np.zeros((64, 128, 3), "u1"); a[:32, :64], a[:32, 64:], a[32:, :64], a[32:, 64:] = (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0); Image.fromarray(a).save(d + "/art.png")
reset(); m = paint("p", "808080", "808080", vary=0, art=(d + "/art.png", -1, 1, 0, 1)); part("P", [plate("P", [(-1, 0), (1, 0), (1, 1), (-1, 1)], 0, .3, m, .02)]); done = join_parts(); bake(done, d, "t", 256, samples=8)
im = np.asarray(Image.open(d + "/t_Color.png").convert("RGB")).astype(int); o = done["P"]; U = o.data.uv_layers.active.data; bad = n = rim = 0
from mathutils.geometry import barycentric_transform as bt
o.data.calc_loop_triangles()
for t in o.data.loop_triangles:
    A, B, C_ = (o.data.vertices[i].co for i in t.vertices); ua, ub, uc = (Vector((*U[i].uv, 0)) for i in t.loops); r = np.random.RandomState(t.index)
    for _ in range(40 if t.area > .05 else 0):
        u, v = r.rand(2); u, v = (1 - u, 1 - v) if u + v > 1 else (u, v); p = A + (B - A) * u + (C_ - A) * v; q = bt(p, A, B, C_, ua, ub, uc); c = im[min(255, int((1 - q.y) * 256)), min(255, int(q.x * 256))]
        if abs(t.normal.x) > .9:
            if min(abs(p.y), abs(p.z - .5), p.z, 1 - p.z, 1 - abs(p.y)) < .08: continue
            w = ((255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0))[(p.y > 0) + 2 * (p.z < .5)]; n += 1; bad += max(abs(c - np.array(w))) > 60
        elif abs(t.normal.x) < .1: rim += 1; bad += max(c) - min(c) > 40
print(f"drawing: {n} points on the side, {rim} on the narrow faces, {bad} wrong"); assert n > 30 and rim > 10 and bad == 0; print("PASS")
