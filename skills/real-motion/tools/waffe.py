"""Find the path of a two-handed weapon that a real body can swing. All frames are solved together: both hands stay in places real people reach (natur.json), the shaft stays out of trunk, head and legs, the wrists stay straight, the path is smooth, and at the strike the blade points where we want it.
solve(frames, want) ; frames: dict(ch, Ch, sh{L,R}, hips, neck, head, legs[(a,b)...], arm) arrays over time; want: dict(d, wd, mid, hR, hL, two, staff, g, tip, wtip, calm). Returns g (origin of the weapon), d (direction of the blade), hR, hL."""
import os, json, numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
NAT = np.array(json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/natur.json'))); TREE = cKDTree(NAT[:, :3])
_h = NAT[:, :3]; _p = NAT[:, 3:6] - _h * ((NAT[:, 3:6] * _h).sum(1) / (_h * _h).sum(1))[:, None]; SIDE = _p / (np.linalg.norm(_p, axis=1)[:, None] + 1e-9)  # to which side the elbow points
nrm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
pos = lambda x: np.maximum(0, x)


def elbow(q):
    d, i = TREE.query(q, 24); w = np.exp(-d * d / .02) + 1e-9; s = (w[..., None] * SIDE[i]).sum(1); r = np.linalg.norm(q, axis=1)[:, None]; u = q / (r + 1e-9); s = nrm(s - u * (s * u).sum(1)[:, None]); c = np.minimum(r, .998) / 2; return u * c + s * np.sqrt(np.maximum(0, .25 - c * c)), d[:, 0]


def solve(F, W, lo=-7.6, hi=16., back=.94, fat=(2.3, 1.75, 1.7), rounds=40, talk=1, cache=None):
    n = len(F['ch']); arm = F['arm']; S = np.linspace(0, 1, 26); base = nrm(W['d']); mid0 = W['mid']
    segs = [(F['hips'], F['neck'], fat[0]), (F['head'], F['head'] + np.einsum('nij,j->ni', F['Ch'], [0, 1.6, 0]), fat[1])] + [(a, b, fat[2]) for a, b in F['legs']]

    def parts(x):
        x = x.reshape(n, 8); return x[:, :3], x[:, 3:6], x[:, 6], x[:, 7]

    def res(x):
        m, d3, hR, hL = parts(x); d = nrm(d3); c = (hR + hL) / 2; g = m - d * c[:, None]; pad = lambda v: np.vstack([v[:1], v, v[-1:]]); ac = lambda v: np.diff(pad(v), 2, axis=0); R = []; add = lambda v: R.append(np.asarray(v).reshape(n, -1))
        for s, h, k in ((1, hL, W['two']), (-1, hR, np.ones(n))):
            pt = g + d * h[:, None]; v = pt - F['sh']['L' if s > 0 else 'R']; f = nrm(v - d * (v * d).sum(1)[:, None]); w = pt - f * back; q = np.einsum('nji,nj->ni', F['Ch'], w - F['sh']['L' if s > 0 else 'R']) / arm * [s, 1, 1]
            e, near = elbow(q); r = np.linalg.norm(q, axis=1); fa = nrm(q - e); dl = np.einsum('nji,nj->ni', F['Ch'], d) * [s, 1, 1]; add(10 * k * pos(near - .05)); add(14 * k * pos(r - .9)); add(8 * k * pos(.42 - r)); add(7 * k * pos(abs((fa * dl).sum(1)) - .45)); add(4 * k[:, None] * W['calm'][:, None] * ac(e))
        add(1.2 * W['two'] * pos(W.get('gap', 3.2) - (hR - hL))); add(W.get('whR', .18) * (hR - W['hR'])); add(.18 * (hL - W['hL'])); add(.5 * pos(lo + 1 - hL)); add(.07 * (m - mid0)); add((W['wd'][:, None] * (d - base))); add(2 * (np.linalg.norm(d3, axis=1) - 1))
        X = g[:, None] + d[:, None] * (lo + (hi - lo) * S)[None, :, None]
        for a, b, r in segs:
            ab = b - a; t = np.clip(((X - a[:, None]) * ab[:, None]).sum(2) / ((ab * ab).sum(1)[:, None] + 1e-9), 0, 1); add(1.6 * pos(r - np.linalg.norm(X - (a[:, None] + t[..., None] * ab[:, None]), axis=2).min(1)))
        lowest = X[..., 1].min(1); add(2 * pos(.15 - lowest) * (1 - W['staff'])); add(W['wtip'] * (X[:, -1, 1] - .1))
        add(5 * W['staff'][:, None] * (g - W['g'])); add(12 * W['staff'][:, None] * (d - W['ds']))
        k = W['calm'][:, None]
        add(1.1 * k * ac(m)); add(9 * k * ac(d)); add(.9 * k * ac(np.stack([hR, hL], 1))); return np.hstack(R)

    x = np.hstack([mid0, base, W['hR'][:, None], W['hL'][:, None]]).ravel()
    if cache and os.path.exists(cache):  # start from the last answer: 3 times faster while you tune
        y = np.load(cache); x = y if y.shape == x.shape else x
    r0 = res(x); M = r0.shape[1]; Sp = lil_matrix((n * M, n * 8), dtype=int)
    for i in range(n):
        for j in (i - 1, i, i + 1):
            if 0 <= j < n: Sp[i * M:(i + 1) * M, j * 8:(j + 1) * 8] = 1
    o = least_squares(lambda y: res(y).ravel(), x, jac_sparsity=Sp.tocsr(), method='trf', x_scale=1, max_nfev=rounds, ftol=float(os.environ.get("FTOL", 1e-3)), loss='linear', diff_step=1e-4, tr_solver='lsmr'); m, d, hR, hL = parts(o.x); cache and np.save(cache, o.x); d = nrm(d)
    if talk: print('weapon path: cost %.1f -> %.1f in %d rounds' % ((r0 ** 2).sum() / 2, o.cost, o.nfev))
    return m - d * ((hR + hL) / 2)[:, None], d, hR, hL
