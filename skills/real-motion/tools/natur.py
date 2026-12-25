"""Learn from real recordings where the elbow is for every place of the hand.
python3 natur.py out.json clip.bvh ...   ->  list of [hand xyz, elbow xyz, shoulder shift xyz, spread degrees], all in chest space, divided by the arm length, left arm (+x = outside, +y up, +z front). Mirror x for the right arm."""
import sys, json, numpy as np, bvh
from scipy.cluster.vq import kmeans2


def arms(c):
    i0 = {n: k for k, n in enumerate(c.names)}; P0 = c.rest[0]; ch = np.einsum('nij,kj->nik', c.R[:, i0['Spine1']], c.rest[1][i0['Spine1']]); o = c.p('Spine1'); X = []
    for s, m in (('Left', 1), ('Right', -1)):
        a, b, h = (c.p(s + q) for q in ('Arm', 'ForeArm', 'Hand')); L = np.linalg.norm(P0[i0[s + 'ForeArm']] - P0[i0[s + 'Arm']]) + np.linalg.norm(P0[i0[s + 'Hand']] - P0[i0[s + 'ForeArm']])
        loc = lambda v: np.einsum('nji,nj->ni', ch, v) / L * [m, 1, 1]
        X.append(np.hstack([loc(h - a), loc(b - a), loc(a - o) - (P0[i0[s + 'Arm']] - P0[i0['Spine1']]) / L * [m, 1, 1]]))
    return np.concatenate(X)


def main():
    X = np.concatenate([arms(bvh.load(f, 20)) for f in sys.argv[2:]]); rng = np.random.default_rng(1)
    # every region of the reach counts the same, however often people visit it
    key = np.floor(X[:, :3] / .12).astype(int); _, inv, n = np.unique(key, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); w = 1 / n[inv]; S = X[rng.choice(len(X), min(20000, len(X)), p=w / w.sum())]
    C, lab = kmeans2(S[:, :3], 700, seed=2, minit='++'); T = []
    for k in range(len(C)):
        q = S[lab == k]
        if len(q) < 4: continue
        h = q[:, :3].mean(0); u = h / np.linalg.norm(h); e = q[:, 3:6]; pe = e - (e @ u)[:, None] * u; pe /= np.linalg.norm(pe, axis=1)[:, None] + 1e-9; m = pe.mean(0); m /= np.linalg.norm(m) + 1e-9
        T.append([*h, *np.median(e, 0), *np.median(q[:, 6:9], 0), float(np.degrees(np.percentile(np.arccos(np.clip(pe @ m, -1, 1)), 80)))])
    json.dump([[round(float(x), 3) for x in r] for r in T], open(sys.argv[1], 'w'), separators=(',', ':')); T = np.array(T)
    print(len(X), 'arm poses ->', len(T), 'places; spread median', np.median(T[:, 9]).round(1), 'deg')
    lo = X[:, 1] < -.2; print('hand below the shoulder: elbow above the shoulder in %.2f %% of all frames' % (100 * (X[lo, 4] > .05).mean()), '| shoulder shift 95 %%: %s arm lengths' % np.percentile(np.linalg.norm(X[:, 6:9], axis=1), 95).round(2))


if __name__ == '__main__': main()
