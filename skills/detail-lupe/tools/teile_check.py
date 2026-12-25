"""Finds modelling mistakes in a posed figure: python teile_check.py figure.dump [--gap .18]
figure.dump = text from lupe.js dump(). Needs numpy and scipy. Reports: floating pieces, limbs that do not touch, missing left/right twins,
needles from bad skin weights, points under the floor, bent wrists (if given in the head), parts hidden or cut in the picture (if given)."""
import sys, json, base64, re, collections
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
gap = float(sys.argv[sys.argv.index('--gap') + 1]) if '--gap' in sys.argv else .18
h, b = open(sys.argv[1]).read().split('\n', 1); H = json.loads(h); T = np.frombuffer(base64.b64decode(b), np.float32).reshape(-1, 3, 3).astype(float); bad = []; rng = np.random.default_rng(1)
own = np.repeat(np.arange(len(H['parts'])), [int(n) for _, n in H['parts']]); names = [n for n, _ in H['parts']]
# islands: triangles that share corner points inside one part
key = np.round(T.reshape(-1, 3), 3); _, vi = np.unique(np.c_[key, np.repeat(own, 3)], axis=0, return_inverse=True); vi = vi.reshape(-1, 3); n = vi.max() + 1
g = coo_matrix((np.ones(len(vi) * 2), (np.r_[vi[:, 0], vi[:, 1]], np.r_[vi[:, 1], vi[:, 2]])), (n, n)); _, lab = connected_components(g, directed=False); isl = np.unique(lab[vi[:, 0]], return_inverse=True)[1]; N = isl.max() + 1
# points on the surfaces, dense enough to find a rivet in the middle of a big plate
A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; k = np.maximum(1, np.minimum(400, (A * 90).astype(int))); ti = np.repeat(np.arange(len(T)), k); u = rng.random((len(ti), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]
P = np.r_[T[ti, 0] + u[:, :1] * (T[ti, 1] - T[ti, 0]) + u[:, 1:] * (T[ti, 2] - T[ti, 0]), T.reshape(-1, 3)]; pi = np.r_[isl[ti], np.repeat(isl, 3)]; po = np.r_[own[ti], np.repeat(own, 3)]
pr = cKDTree(P).query_pairs(gap, output_type='ndarray') if len(P) < 60000 else None
if pr is None:  # large model: only the nearest neighbours of another island count
    tr = cKDTree(P); rows = []
    for i in range(0, len(P), 40000): d, j = tr.query(P[i:i + 40000], k=24, distance_upper_bound=gap, workers=-1); r = np.repeat(np.arange(i, i + len(d)), 24); j = j.ravel(); m = j < len(P); r, j = r[m], j[m]; m = pi[r] != pi[j]; rows.append(np.c_[r[m], j[m]])
    pr = np.concatenate(rows)
e = np.unique(np.sort(pi[pr], axis=1), axis=0); _, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (N, N)), directed=False); size = np.bincount(c[isl]); main = size.argmax()
for q in np.flatnonzero(np.arange(len(size)) != main):
    m = c[isl] == q
    if all(names[o].startswith(tuple(H.get('mayFloat') or ['?'])) for o in own[m]): continue
    pt = T[m].reshape(-1, 3); rest = cKDTree(P[c[pi] == main]); d = rest.query(pt)[0].min(); bad.append((d, f'FLOATS {d:.2f} away: {", ".join(sorted(set(names[o] for o in own[m]))[:4])} at {np.round(pt.mean(0), 1)} size {np.ptp(pt, axis=0).max():.2f}'))
bad.sort(key=lambda x: -x[0]); bad = [x for _, x in bad]
# every limb must touch its neighbour
bone = np.array([re.split('__', x)[0] for x in names]); pb = bone[po]; have = set(bone)
for a, b in H.get('chain') or [(x + s, y + s) for s in 'LR' for x, y in (('Elb', 'Arm'), ('Hand', 'Elb'), ('Knee', 'Leg'), ('Foot', 'Knee'))] + [('ArmL', 'Chest'), ('ArmR', 'Chest'), ('Neck', 'Chest'), ('Head', 'Neck')]:
    if a in have and b in have: d = cKDTree(P[pb == a]).query(P[pb == b])[0].min(); d > gap and bad.append(f'LIMB OFF {a} - {b}: {d:.2f}')
for k, w in H.get('holds') or []:  # fingers and palm really on the handle, on more than one finger
    t = cKDTree(P[pb == w]); f = {b: t.query(P[pb == b])[0].min() for b in have if re.match(rf'(F{k}\d|Hand{k}$)', b)}; tips = sorted(f.items(), key=lambda q: q[1]); n = sum(v < .3 for v in f.values()); n < 5 and bad.append(f'NOT HOLDING hand {k} - {w}: nearest {tips[0][0]} {tips[0][1]:.2f} away, {n} pieces touch')
for x in sorted(have):  # left and right twins
    y = re.sub(r'L(?=\d|$|[abc]$)', 'R', x, count=1) if re.match(r'^(Arm|Elb|Hand|Leg|Knee|Foot|Toe|F|T|Roof|Lamp|Clav|Sk|Mir)L', x) else None
    if y and y != x: ta, tb = (sum(int(n) for (nm, n), bb in zip(H['parts'], bone) if bb == q) for q in (x, y)); (not tb or not .6 < ta / tb < 1.6) and bad.append(f'TWIN {x} {ta} triangles, {y} {tb}')
L = np.linalg.norm(T - np.roll(T, 1, 1), axis=2); thin = (L.max(1) > 2.5) & (2 * A / np.maximum(L.max(1), 1e-9) < .02)
for o in np.unique(own[thin]): cnt = (thin & (own == o)).sum(); cnt > 6 and bad.append(f'NEEDLES {names[o]}: {cnt} long thin triangles')
low = T[:, :, 1].min(); low < H.get('floor', 0) - .12 and bad.append(f'UNDER THE FLOOR {low:.2f}: {names[own[T[:, :, 1].min(1).argmin()]]}')
for k, v in (H.get('bend') or {}).items(): v > (25 if any(k == q[0] for q in H.get('holds') or []) else 45) and bad.append(f'WRIST {k} bent {v:.0f} degrees')  # an open hand may bend more than a fist
for k, v in (H.get('grip') or {}).items(): v > .35 and bad.append(f'HAND {k} is {v:.2f} away from what it holds')
for k, v in (H.get('visible') or {}).items():
    if not v['pixels'] and v['outside'] < 1: bad.append(f'EMPTY {k}: not a single pixel')
    elif v['seen'] < (H.get('mustShow') or {}).get(k, .25) and k not in H.get('mayHide', []): bad.append(f'HIDDEN {k}: only {v["seen"] * 100:.0f}% can be seen')
    if v['outside'] > .004 and k not in H.get('mayCut', []): bad.append(f'CUT {k}: {v["outside"] * 100:.0f}% outside the picture')
print(f'{len(T)} triangles, {len(names)} parts, {N} pieces'); print('\n'.join('✗ ' + x for x in bad) if bad else '✓ nothing found'); sys.exit(bool(bad))
