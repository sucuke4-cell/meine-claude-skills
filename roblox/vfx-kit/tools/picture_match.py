#!/usr/bin/env python3
"""Which of OUR pictures comes closest to a foreign one? python3 picture_match.py <picture or folder> [--own textures folder] [--sheet out.jpg] [--best 3] | --test [how many]
For rebuilding an effect with our own pictures. Finds it turned by any angle, mirrored, bigger or smaller, a little off the middle, brighter or darker, in another colour. Flipbooks (4x4 in the name): every single picture is compared, "#5" = the fifth.
The number: 1 = the same. The answer says SAME, CLOSE, SIMILAR or NOTHING LIKE IT (then draw an own one). --test turns own pictures at random and counts how often they are found again.
Only for finding: the foreign picture never goes into a repo or a game."""
import glob, os, re, sys
from multiprocessing import Pool
import cv2, numpy as np
cv2.setNumThreads(1); S, A, H = 96, 128, os.path.dirname(os.path.abspath(__file__)); RR = np.arange(1, S // 2, 1.5)
def opt(k, d): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv and len(sys.argv) > sys.argv.index(k) + 1 else d
def frames(p):   # (number, picture S x S) for every picture in the file
    a = cv2.imdecode(np.fromfile(p, np.uint8), -1)
    if a is None: return []
    a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255); a = np.dstack([a] * 3) if a.ndim == 2 else a; a = a[..., 3] * a[..., :3].max(-1) if a.shape[2] == 4 else a[..., :3].max(-1)
    m = re.search(r'(\d)x(\d)', os.path.basename(p)); gx, gy = (int(m[1]), int(m[2])) if m else (1, 1); h, w = a.shape; o = []
    for i in range(gx * gy):
        x, y = i % gx, i // gx; f = cv2.resize(a[y * h // gy:(y + 1) * h // gy, x * w // gx:(x + 1) * w // gx], (S, S), interpolation=cv2.INTER_AREA)
        if f.mean() > .004: o.append((i + 1 if m else 0, f))
    return o
def middle(f):   # centre of light, so a picture that sits off the middle is found too
    g = np.clip(f - f.min() - .1 * np.ptp(f), 0, None); y, x = np.mgrid[:S, :S]; t = g.sum() + 1e-6; return (g * x).sum() / t, (g * y).sum() / t
def polar(f, c, z):   # rings around c, z = how much smaller the rings are; outside the picture = not known
    an = np.arange(A) * 2 * np.pi / A; X = (c[0] + np.outer(RR / z, np.cos(an))).astype(np.float32); Y = (c[1] + np.outer(RR / z, np.sin(an))).astype(np.float32)
    return cv2.remap(f, X, Y, cv2.INTER_LINEAR, borderValue=0), ((RR / z) <= S / 2 + 1)
soft = lambda q: cv2.GaussianBlur(q, (0, 0), 1.6)
def turned(f, a, z, c, s=(0, 0)): M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), a, z); M[:, 2] += (S - 1) / 2 - np.array(c) + s; return cv2.warpAffine(f, M, (S, S), flags=cv2.INTER_LINEAR), cv2.warpAffine(np.ones_like(f), M, (S, S)) > .99
def alike(q, o, m):
    if m.sum() < 400: return -1.
    a, b = q[m] - q[m].mean(), o[m] - o[m].mean(); return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-6))
Z = 1.13 ** np.arange(-4, 5)
def fine(g, c, j, a0, z0):   # try small turns, sizes and shifts around the guess
    own, co = RAW[j], MID[j] if c[1] else ((S - 1) / 2,) * 2; s = np.array(co) - (S - 1) / 2; best = (-1, a0, z0, s); blur = lambda q: cv2.GaussianBlur(q, (0, 0), .8); own = blur(own)
    for da, dz, ds in ((3, .06, 2.), (1.2, .025, 1.), (.5, .01, .5)):
        for _ in range(3):
            v0, a0, z0, s0 = best
            for a, z, x, y in [(0, 0, 0, 0), (da, 0, 0, 0), (-da, 0, 0, 0), (0, dz, 0, 0), (0, -dz, 0, 0), (0, 0, ds, 0), (0, 0, -ds, 0), (0, 0, 0, ds), (0, 0, 0, -ds)]:
                q, m = turned(g, a0 + a, z0 * (1 + z), c[0], s0 + (x, y)); v = alike(blur(q), own, m)
                if v > best[0] + 1e-4: best = (v, a0 + a, z0 * (1 + z), s0 + (x, y))
            if best[0] <= v0 + 1e-4: break
    return best
def query(f, keep=30):
    C = []
    for fl in (0, 1):
        g = f[:, ::-1].copy() if fl else f; gs = soft(g)
        for k, c in enumerate((((S - 1) / 2,) * 2, middle(g))):
            for z in Z:
                P, ok = polar(gs, c, z); w = (RR * ok)[:, None]; W = w.sum() * A; P = P - (P * w).sum() / W; e = np.sqrt((P * P * w).sum()) + 1e-6; Q = np.fft.rfft(P * w, axis=1)
                r = np.fft.irfft(np.einsum('rf,nrf->nf', Q.conj(), FO[k]), n=A, axis=1); wr = RR * ok; mo = (OM[k] * wr).sum(1) / wr.sum(); eo = np.sqrt(np.maximum((OE[k] * wr).sum(1) - mo ** 2 * W, 1e-9)); r = r / (e * eo[:, None]) * min(1, .8 + .2 * ok.mean())
                i = r.argmax(1); v = r[np.arange(len(i)), i]; C += [(float(v[j]), j, fl, k, -i[j] * 360 / A, z) for j in np.argsort(-v)[:keep]]
    C.sort(key=lambda q: -q[0]); seen, o = {}, []
    for v, j, fl, k, a, z in C:
        if seen.get(j, 0) >= 3 or len(o) >= 80: continue
        seen[j] = seen.get(j, 0) + 1; g = f[:, ::-1].copy() if fl else f; b = fine(g, (((S - 1) / 2,) * 2 if not k else middle(g), k), j, a, z); o.append((b[0], j, round(b[1] % 360), round(b[2], 2), fl))
    o.sort(key=lambda q: -q[0]); return o
def load(D):
    global N, RAW, MID, FO, OM, OE
    N, RAW = [], []
    for p in sorted(glob.glob(D + '/*.png')):
        if os.path.basename(p)[0] != '_':
            for i, f in frames(p): N.append((p, i)); RAW.append(f)
    MID = [middle(f) for f in RAW]; FO, OM, OE = [], [], []
    for k in (0, 1):
        P = np.array([polar(soft(f), MID[j] if k else ((S - 1) / 2,) * 2, 1)[0] for j, f in enumerate(RAW)], np.float32); FO.append(np.fft.rfft(P, axis=2).astype(np.complex64)); OM.append(P.mean(2)); OE.append((P ** 2).sum(2))
def one(p):
    F = p if isinstance(p, list) else frames(p)
    if not F: return p, None, None
    n, f = max(F, key=lambda q: q[1].sum()); R, seen = [], set()
    for v, j, a, z, fl in query(f):
        if N[j][0] not in seen: seen.add(N[j][0]); R.append((v, j, a, z, fl))
    return p, f, R
word = lambda v: 'SAME' if v >= .97 else 'CLOSE' if v >= .88 else 'SIMILAR' if v >= .75 else 'NOTHING LIKE IT'
short = lambda j: os.path.basename(N[j][0])[:-4] + (f'#{N[j][1]}' if N[j][1] else '')
def test(n):
    r = np.random.default_rng(5); J = r.choice(len(N), n, replace=False); Q = []
    for j in J:
        i = N[j][1]; a = cv2.imdecode(np.fromfile(N[j][0], np.uint8), -1).astype(np.float32) / 255; a = np.dstack([a] * 3) if a.ndim == 2 else a; a = a[..., 3] * a[..., :3].max(-1) if a.shape[2] == 4 else a[..., :3].max(-1)
        if i: g = int(re.search(r'(\d)x', os.path.basename(N[j][0]))[1]); s = a.shape[0] // g; a = a[(i - 1) // g * s:((i - 1) // g + 1) * s, (i - 1) % g * s:((i - 1) % g + 1) * s]
        a = cv2.resize(a, (256, 256)); a = a[:, ::-1].copy() if r.random() < .5 else a; M = cv2.getRotationMatrix2D((128, 128), r.uniform(0, 360), r.uniform(.65, 1.35)); M[:, 2] += r.uniform(-20, 20, 2); a = cv2.warpAffine(a, M, (256, 256)) ** r.uniform(.8, 1.25) * r.uniform(.6, 1) + r.normal(0, .025, (256, 256))
        Q.append([(0, cv2.resize(np.clip(a, 0, 1).astype(np.float32), (S, S), interpolation=cv2.INTER_AREA))])
    with Pool(os.cpu_count()) as W: L = W.map(one, Q)
    ra = [next((k for k, x in enumerate(R) if N[x[1]][0] == N[j][0]), 99) if R else 99 for j, (_, _, R) in zip(J, L)]; print(f'{n} own pictures turned, mirrored, moved, resized, with noise: found again in first place {sum(k == 0 for k in ra)}, in the best three {sum(k < 3 for k in ra)}')
    for k, j, (_, _, R) in zip(ra, J, L):
        if k: print('  ', short(j), 'place', k + 1 if k < 99 else '-', '| first:', *(f'{short(x[1])} {x[0]:.2f}' for x in (R or [])[:2]))
if __name__ == '__main__':
    load(opt('--own', H + '/../textures')); print(f'{len(set(p for p, _ in N))} own files, {len(N)} pictures')
    if '--test' in sys.argv: test(int(opt('--test', 60))); sys.exit()
    q = sys.argv[1]; P = sorted(f for f in glob.glob(q + '/*') if re.search(r'\.(png|jpe?g|webp|tga)$', f, re.I)) if os.path.isdir(q) else [q]; rows = []; b = int(opt('--best', 3))
    with Pool(min(os.cpu_count(), len(P))) as W: L = W.map(one, P, chunksize=1)
    for p, f, r in L:
        if not r: print(os.path.basename(p), '-> empty or not readable'); continue
        print(f'{word(r[0][0]):15} {os.path.basename(p)} ->', '  '.join(f'{short(j)} {s:.2f} (turn {a}, size {z}{", mirrored" if m else ""})' for s, j, a, z, m in r[:b])); rows.append(np.hstack([cv2.resize(x, (160, 160)) for x in [f] + [RAW[x[1]] for x in r[:b]] + [f * 0] * (b - len(r[:b]))]))
    if '--sheet' in sys.argv and rows: cv2.imencode('.jpg', np.vstack(rows) * 255)[1].tofile(opt('--sheet', ''))
