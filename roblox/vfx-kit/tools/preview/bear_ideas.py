"""the bear of stars for the idea picture: python3 bear_ideas.py <out.json>. Round forms melted together, surface found with marching cubes, then made few and large faces.
x = where it looks (towards -x in the picture, see ideas_stars.js), y up, z = its left. Height at the shoulder about 5"""
import sys, json, numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
V = lambda *a: np.array(a, float)
def cap(p, a, b, ra, rb):   # round bone from a to b, thickness ra -> rb
    ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - h[..., None] * ab, axis=-1) - (ra + (rb - ra) * h)
def ell(p, c, r): q = (p - c) / r; k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
# rearing: hind legs stand, one front paw strikes down, the other is raised
J = dict(hip=V(-3.3, 3.6, 0), belly=V(-1.7, 5.0, 0), chest=V(.2, 6.9, 0), hump=V(-.5, 8.1, 0), neck=V(1.4, 8.2, .1), head=V(2.75, 8.55, .25))
yaw, pit = np.radians(34), np.radians(-6); RH = np.array([[np.cos(yaw), 0, -np.sin(yaw)], [0, 1, 0], [np.sin(yaw), 0, np.cos(yaw)]]) @ np.array([[np.cos(pit), -np.sin(pit), 0], [np.sin(pit), np.cos(pit), 0], [0, 0, 1]]); hd = lambda x, y, z=0: J['head'] + RH @ V(x, y, z)   # the head looks a little to the camera
J.update(shL=V(.7, 7.0, 1.35), elL=V(2.3, 5.5, 2.2), paL=V(4.3, 4.7, 2.0), shR=V(.8, 7.1, -1.35), elR=V(1.5, 9.5, -2.4), paR=V(2.5, 12.1, -2.3), hiL=V(-3.0, 3.6, 1.2), knL=V(-1.7, 1.9, 1.7), anL=V(-2.7, .75, 1.6), toL=V(-1.3, .38, 1.7), hiR=V(-3.5, 3.6, -1.2), knR=V(-2.7, 1.9, -1.7), anR=V(-4.1, .75, -1.6), toR=V(-2.7, .38, -1.7))
def field(p):
    j = J; d = ell(p, j['hip'], V(1.75, 1.7, 1.6)); add = lambda e, k=.9: smin(d, e, k)
    d = add(ell(p, j['belly'], V(1.95, 1.8, 1.65)), 1.2); d = add(ell(p, j['chest'], V(1.75, 1.9, 1.65)), 1.2); d = add(ell(p, j['hump'], V(1.25, 1.0, 1.0)), 1.0); d = add(cap(p, j['chest'], j['neck'], 1.65, 1.5), 1.0)
    q = (p - j['head']) @ RH; d = add(ell(q, V(0, 0, 0), V(1.2, 1.02, 1.12)), .7); d = add(cap(q, V(.6, -.18, 0), V(1.62, -.34, 0), .78, .56), .35); d = add(ell(q, V(2.08, -.02, 0), V(.24, .24, .34)), .12); d = add(ell(q, V(.75, .52, 0), V(.55, .30, .80)), .3)
    for s in (1, -1): d = add(ell(q, V(-.30, 1.02, .90 * s), V(.26, .48, .50)), .2); d = add(ell(q, V(.05, -.42, .72 * s), V(.75, .62, .50)), .4)
    d = add(cap(q, V(.30, -.86, 0), V(1.40, -1.36, 0), .50, .32), .22)
    for s in 'LR':
        d = add(cap(p, j['sh' + s], j['el' + s], 1.05, .74), .8); d = add(cap(p, j['el' + s], j['pa' + s], .72, .55), .5); u = j['pa' + s] - j['el' + s]; u /= np.linalg.norm(u); d = add(ell(p, j['pa' + s] + u * .35, V(.72, .62, .78)), .4)
        d = add(cap(p, j['hi' + s], j['kn' + s], 1.25, .85), .8); d = add(cap(p, j['kn' + s], j['an' + s], .80, .52), .5); d = add(cap(p, j['an' + s], j['to' + s], .52, .46), .4)
    return add(ell(p, j['hip'] + V(-1.6, .45, 0), V(.42, .40, .40)), .5)
h = .13; lo, hi = V(-6.2, -.4, -4.2), V(6.6, 13.6, 4.2); ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); F = field(P)
v, f, _, _ = marching_cubes(F, 0, spacing=(h, h, h)); v = v + lo; 
J.update(nose=hd(2.2, .0), eyL=hd(1.02, .24, .60), eyR=hd(1.02, .24, -.60), **{f't{k}{s}': hd(1.80 - .28 * k, -.80 + .02 * k, (.28 + .10 * k) * z) for k in range(4) for s, z in (('L', 1), ('R', -1))}, **{f'u{k}{s}': hd(1.46 - .27 * k, -1.08 + .12 * k, (.16 + .07 * k) * z) for k in range(3) for s, z in (('L', 1), ('R', -1))})
def few(keep, count): g = f[keep(v[f].mean(1))]; return fs.simplify(v.astype(np.float32), g.astype(np.int32), target_count=count, agg=4)
near_ = lambda c: np.linalg.norm((c - J['head'] - RH @ V(.5, .1, 0)) / V(2.15, 2.1, 1.95), axis=1) < 1
va, fa = few(lambda c: ~near_(c), 820); vb, fb = few(near_, 700); v2, f2 = np.concatenate([va, vb]), np.concatenate([fa, fb + len(va)])   # the head keeps more and smaller faces
e = {}
for a, b, c in f2:
    n = np.cross(v2[b] - v2[a], v2[c] - v2[a]); n = n / (np.linalg.norm(n) + 1e-9)
    for i, k in ((a, b), (b, c), (c, a)): e.setdefault((min(i, k), max(i, k)), []).append(n)
edges = [[int(i), int(k), round(float(1 - (n[0] @ n[1])) if len(n) == 2 else 1, 3)] for (i, k), n in e.items()]
json.dump(dict(v=np.round(v2, 3).tolist(), f=f2.tolist(), e=edges, j={k: x.tolist() for k, x in J.items()}), open(sys.argv[1], 'w'), separators=(',', ':')); print(len(v2), 'corners', len(f2), 'faces')
