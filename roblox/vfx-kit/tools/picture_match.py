#!/usr/bin/env python3
"""Which of OUR pictures comes closest to a foreign one? python3 picture_match.py <picture or folder> [--own textures folder] [--sheet out.jpg] [--best 3]
For rebuilding an effect with our own pictures: compares shape and brightness, also turned, mirrored and in another size. Flipbooks: the grid is read from the name (4x4), else one picture.
Under 0.75 = we have nothing like it, draw an own one. Only for finding, the foreign picture never goes into a repo or game."""
import glob, os, re, sys
from multiprocessing import Pool
import cv2, numpy as np
S = 64; H = os.path.dirname(os.path.abspath(__file__))
def opt(k, d): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
def best_frame(p):
    a = cv2.imdecode(np.fromfile(p, np.uint8), -1)
    if a is None: return None
    a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255); a = np.dstack([a] * 3) if a.ndim == 2 else a; A = a[..., 3] * a[..., :3].max(-1) if a.shape[2] == 4 else a[..., :3].max(-1)
    m = re.search(r'(\d)x(\d)', os.path.basename(p)); gx, gy = (int(m[1]), int(m[2])) if m else (1, 1); h, w = A.shape; F = [cv2.resize(A[y * h // gy:(y + 1) * h // gy, x * w // gx:(x + 1) * w // gx], (S, S), interpolation=cv2.INTER_AREA) for y in range(gy) for x in range(gx)]
    f = max(F, key=lambda q: q.sum()); return f if f.sum() > .5 else None
soft = lambda q: cv2.GaussianBlur(q, (0, 0), 2)
fine = lambda q: cv2.GaussianBlur(q, (0, 0), .7)
def norm(q): q = q - q.mean(); return (q / (np.linalg.norm(q) + 1e-6)).ravel()
def views(f):
    o = []
    for fl in (0, 1):
        for sc in (.7, .85, 1, 1.2, 1.45):
            for an in range(0, 360, 12): M = cv2.getRotationMatrix2D(((S - 1) / 2,) * 2, an, sc); q = cv2.warpAffine(f[:, ::-1] if fl else f, M, (S, S), flags=cv2.INTER_LINEAR); o.append((norm(soft(q)), (an, sc, fl)))
    return np.array([v for v, _ in o], np.float32), [k for _, k in o]
def one(p):
    f = best_frame(p)
    if f is None: return p, None
    X, k = views(f); R = X @ OWN.T; R[:] = np.nan_to_num(R); i = R.argmax(0); s = R.max(0); o = []
    for j in np.argsort(-s)[:25]:   # second look at the best ones: fine turns, less blur, so that details count
        a0, z0, m = k[i[j]]; g = f[:, ::-1] if m else f; own = norm(fine(RAW[j])); b = (-1, None)
        for z in (z0 * .92, z0, z0 * 1.09):
            for a in range(a0 - 8, a0 + 9, 2):
                M = cv2.getRotationMatrix2D(((S - 1) / 2,) * 2, a, z); v = float(norm(fine(cv2.warpAffine(g, M, (S, S), flags=cv2.INTER_LINEAR))) @ own)
                if v > b[0]: b = (v, (a % 360, round(z, 2), m))
        o.append((b[0], N[j], b[1]))
    return p, sorted(o, key=lambda q: -q[0])[:int(opt('--best', 3))]
D = opt('--own', H + '/../textures'); N, O, RAW = [], [], []
for p in sorted(glob.glob(D + '/*.png')):
    if os.path.basename(p)[0] != '_' and (f := best_frame(p)) is not None: N.append(p); O.append(norm(soft(f))); RAW.append(f)
OWN = np.array(O, np.float32)
if __name__ == '__main__':
    q = sys.argv[1]; P = sorted(f for f in glob.glob(q + '/*') if re.search(r'\.(png|jpe?g|webp|tga)$', f, re.I)) if os.path.isdir(q) else [q]; rows = []
    with Pool(min(4, len(P))) as W: L = W.map(one, P)
    for p, r in L:
        if r is None: print(os.path.basename(p), '-> empty or not readable'); continue
        print(os.path.basename(p), '->', '  '.join(f'{os.path.basename(n)[:-4]} {s:.2f} (turn {a}, size {z}{", mirrored" if m else ""})' for s, n, (a, z, m) in r), '' if r[0][0] >= .75 else ' NOTHING LIKE IT')
        rows.append(np.hstack([cv2.resize(best_frame(x), (128, 128)) for x in [p] + [n for _, n, _ in r]]))
    if '--sheet' in sys.argv and rows: cv2.imencode('.jpg', np.vstack(rows) * 255)[1].tofile(opt('--sheet', ''))
