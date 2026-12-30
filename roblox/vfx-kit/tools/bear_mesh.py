#!/usr/bin/env python3
"""bear_mesh.py <out BearData.luau> [picture.png]: the Great Bear as few large faces, one closed form for every bone (they overlap at the joints). x = where it looks, y up, z = its right. Built with round forms -> marching cubes -> fewer faces.
Stars.luau turns every face into two WedgeParts and moves the bones. Two sizes: PC and phone."""
import sys, numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
V = lambda *a: np.array(a, float)
def cap(p, a, b, ra, rb): ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - a - h[..., None] * ab, axis=-1) - (ra + (rb - ra) * h)
def ell(p, c, r): return (np.linalg.norm((p - c) / r, axis=-1) - 1) * min(r)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def join(*d): e = d[0]; [e := smin(e, x, .7) for x in d[1:]]; return e
J = dict(hip=V(-3.3, 3.9, 0), neck=V(1.2, 8.0, 0), head=V(2.7, 8.5, 0), jaw=V(2.9, 7.95, 0), sh=V(.7, 7.0, 1.3), el=V(2.3, 5.4, 1.9), pa=V(4.2, 4.5, 1.8), hi=V(-3.1, 3.7, 1.15), kn=V(-1.8, 1.95, 1.5), an=V(-2.7, .75, 1.5))
H = J['head']
B = {
 'torso': (lambda p: join(ell(p, V(-3.3, 3.8, 0), V(1.8, 1.75, 1.65)), ell(p, V(-1.6, 5.2, 0), V(2.25, 2.25, 1.95)), ell(p, V(.2, 6.9, 0), V(1.75, 1.95, 1.7)), ell(p, V(-.6, 8.1, 0), V(1.35, 1.05, 1.05)), cap(p, V(.2, 6.9, 0), V(1.5, 8.1, 0), 1.6, 1.3), ell(p, V(-4.95, 4.4, 0), V(.45, .42, .42))), 74, 26),
 'head': (lambda p: join(ell(p, H, V(1.35, 1.25, 1.35)), ell(p, H + V(.25, .55, 0), V(.95, .70, 1.0)), cap(p, H + V(.8, -.28, 0), H + V(1.55, -.38, 0), .66, .52), ell(p, H + V(-.7, -.5, 0), V(1.1, 1.3, 1.4))), 70, 28),
 'jaw': (lambda p: join(cap(p, J['jaw'] + V(.1, -.45, 0), J['jaw'] + V(1.1, -.62, 0), .55, .38)), 14, 6),
 'arm': (lambda p: join(cap(p, J['sh'], J['el'], 1.08, .78), ell(p, J['sh'], V(1.2, 1.25, 1.0))), 20, 8),
 'paw': (lambda p: join(cap(p, J['el'], J['pa'], .85, .75), ell(p, J['pa'] + V(.35, -.15, 0), V(1.0, .80, 1.0))), 30, 10),
 'leg': (lambda p: join(cap(p, J['hi'], J['kn'], 1.4, 1.0)), 18, 6),
 'foot': (lambda p: join(cap(p, J['kn'], J['an'], .92, .72), cap(p, J['an'], J['an'] + V(1.2, -.2, 0), .66, .60)), 22, 8),
}
def few(v, t, n):   # edge by edge: always the shortest edge whose loss moves the surface least (quadrics), until n faces are left
    a = np.array(v, float); b = np.array(t); F = [tuple(x) for x in b]
    def Q(a, b, c): m = np.cross(b - a, c - a); l = np.linalg.norm(m); m = m / (l + 1e-12); q = np.append(m, -m @ a); return np.outer(q, q) * l
    q = np.zeros((len(a), 4, 4))
    for x in F:
        k = Q(*a[list(x)]); [q.__setitem__(i, q[i] + k) for i in x]
    while len(F) > n:
        E = np.array(sorted({tuple(sorted((x[i], x[(i + 1) % 3]))) for x in F for i in range(3)})); I, K = E.T
        M = q[I] + q[K]; m = (a[I] + a[K]) / 2; long_ = np.linalg.norm(a[I] - a[K], axis=1); p_ = np.linalg.solve(M[:, :3, :3] + np.eye(3) * 1e-3, (1e-3 * m - M[:, :3, 3])[..., None])[..., 0]
        p_ = np.where((np.linalg.norm(p_ - m, axis=1) > long_)[:, None], m, p_); h_ = np.concatenate([p_, np.ones((len(E), 1))], 1); c_ = np.einsum('ni,nij,nj->n', h_, M, h_) + 2e-3 * long_ ** 2; o_ = np.argsort(c_)
        best = [(c_[k], int(I[k]), int(K[k]), p_[k]) for k in o_[:80]]
        for c, i, j, p in best:
            ni = {k for x in F if i in x for k in x} - {i}; nj = {k for x in F if j in x for k in x} - {j}
            if len((ni & nj)) != 2: continue
            ok = True
            for x in F:
                if (i in x) != (j in x):
                    o = a[list(x)]; w = np.array([p if k in (i, j) else a[k] for k in x]); n0, n1 = np.cross(o[1] - o[0], o[2] - o[0]), np.cross(w[1] - w[0], w[2] - w[0])
                    if n0 @ n1 < .15 * np.linalg.norm(n0) * np.linalg.norm(n1): ok = False; break
            if ok: break
        else: break
        a[i] = p; q[i] = q[i] + q[j]; F = [y for y in (tuple(i if k == j else k for k in x) for x in F) if len(set(y)) == 3]
    use = sorted({k for x in F for k in x}); at = {k: i for i, k in enumerate(use)}; return a[use], np.array([[at[k] for k in x] for x in F])
h = .2; ax = [np.arange(a, b, h) for a, b in ((-6, 6.2), (-.2, 11), (-3, 4))]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1); out, shots, tot = [], [], [0, 0]
for k, (f, big, small) in B.items():
    v, t, _, _ = marching_cubes(f(P), 0, spacing=(h, h, h)); v = v + V(*[a[0] for a in ax]); sets = []
    a, b = fs.simplify(v.astype(np.float32), t.astype(np.int32), target_count=min(300, len(t) - 2), agg=2)
    for q, n in enumerate((big, small)):
        a, b = few(a, b, n); tot[q] += len(b) * (2 if k in ('arm', 'paw', 'leg', 'foot') else 1); sets.append((a, b))
        # vertex star when many faces meet at a sharp place: edges with a strong bend get a line of light
    s = []
    for a, b in sets:
        e = {}
        for tri in b:
            n = np.cross(a[tri[1]] - a[tri[0]], a[tri[2]] - a[tri[0]]); n = n / (np.linalg.norm(n) + 1e-9)
            for i, j in ((0, 1), (1, 2), (2, 0)): e.setdefault(tuple(sorted((int(tri[i]), int(tri[j])))), []).append(n)
        bend = sorted(((float(1 - q[0] @ q[1]) if len(q) == 2 else 1) * np.linalg.norm(a[i] - a[j]) ** .5, i, j) for (i, j), q in e.items())[::-1][:max(3, len(b) // 3)]
        s.append('{ v = { %s }, f = { %s }, e = { %s } }' % (', '.join(str(int(round(x * 100))) for x in a.ravel()), ', '.join(str(int(x) + 1) for x in b.ravel()), ', '.join(f'{i + 1}, {j + 1}' for _, i, j in bend)))
    out.append(f'	{k} = {{\n		pc = {s[0]},\n		phone = {s[1]},\n	}},'); shots.append((k, sets))
j = '\n'.join(f'		{k} = Vector3.new({x[0]:g}, {x[1]:g}, {x[2]:g}),' for k, x in J.items())
open(sys.argv[1], 'w').write('--!strict\n-- made by tools/bear_mesh.py, do not edit: corners in hundredths of a stud, faces (3 corners each), bright edges (2 corners each). x = ahead, y up, z = its right side\nlocal BONES: { [string]: { [string]: { v: { number }, f: { number }, e: { number } } } } = {\n' + '\n'.join(out) + '\n}\nreturn {\n	bones = BONES,\n	joints = {\n' + j + '\n	},\n}\n')
print('faces', tot)
if len(sys.argv) > 2:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(14, 7))
    for q in (0, 1):
        axx = fig.add_subplot(1, 2, q + 1, projection='3d')
        for k, sets in shots:
            a, b = sets[q]
            for m in ((1, -1) if k in ('arm', 'paw', 'leg', 'foot') else (1,)):
                T = a[b] * V(1, 1, m); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * m; n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9); l = .35 + .6 * np.clip(n @ V(.4, .6, .7), 0, 1); axx.add_collection3d(Poly3DCollection(T[:, :, [0, 2, 1]] * V(1, -1, 1), facecolors=np.stack([l * .3, l * .55, l], 1), edgecolors='#7ac0ff', linewidths=.4))
        axx.set_xlim(-4, 4); axx.set_ylim(-4, 4); axx.set_zlim(1, 9); axx.view_init(12, -70); axx.set_axis_off()
    plt.tight_layout(); plt.savefig(sys.argv[2], dpi=80)
