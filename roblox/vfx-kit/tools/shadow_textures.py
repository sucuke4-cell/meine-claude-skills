"""Shadow for auras, computed in 3D (solver of blast3d.py), lit from behind: thin smoke lets the light through and glows, thick smoke is black. White = light, black = no light: the colour comes from the emitter.
  python3 tools/shadow_textures.py <folder>      -> flip_ink_a_4x4, flip_ink_b_4x4 (leans the other way), flip_ink_c_4x4, flip_tendril_a_4x4, flip_tendril_b_4x4 (.png), about 70 s
ink = heavy rolling ink with curls   arm = one long tendril that whips, smoke peels off it (closed loop of 16 pictures)"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, numba as nb, blast3d as B
from scipy.ndimage import gaussian_filter as gf, zoom
from PIL import Image
f = np.float32
SET = dict(ink=dict(rise=.17, whirl=.42, amp=1.5, keep=.990, loss=.0035, warm=120, every=3, dens=.16), arm=dict(rise=.05, whirl=.28, amp=.95, keep=.83, loss=.022, warm=48, every=3, dens=.30))
def curve(p, seed):   # the tendril at phase p (0..1, closed): points x, y, z and thickness, all in box units
    t = np.linspace(0, 1, 120); a = 2 * np.pi * p; k = (1, -1)[seed % 2]
    q = np.clip(t - .5, 0, 1) / .5; h = (1, -1)[seed % 2]; x = .40 + .16 * t * h + t ** 1.1 * .095 * np.sin(2 * np.pi * .95 * t - a + 1.7 * seed) + h * .15 * (1 - np.cos(q * 1.9 + .3 * np.sin(a) * q)) + (.16 if h < 0 else 0); y = .05 + .80 * t ** .92 - .11 * q ** 2.5; z = .5 + .07 * np.sin(2 * np.pi * .8 * t - a)
    return x, y, z, .036 * (1 - t) ** .85 * (1 + .12 * np.sin(17 * t + 2 * seed - a) * t) + .004
def tube(s, p, seed):
    n = s.n; x, y, z, r = curve(p, seed); g = np.zeros((n,) * 3, f); w = int(.075 * n) + 2
    for a, b, c, q in zip(x * n, y * n, z * n, r * n):
        i, j, k = int(a), int(b), int(c); I = [slice(max(0, m - w), min(n, m + w)) for m in (i, j, k)]; X, Y, Z = np.ogrid[I[0], I[1], I[2]]; d = np.sqrt((X - a) ** 2 + (Y - b) ** 2 + (Z - c) ** 2); g[tuple(I)] = np.maximum(g[tuple(I)], np.clip((q - d) * 1.1 + .5, 0, 1))
    return g
def picture(D, dens, kind):   # from behind comes light. What we see = light that gets through + a little from above on the skin
    D = np.clip(gf(D, .5) - .03, 0, 1.3); D = zoom(D, 2, order=1); th = D.sum(2) * dens; A = 1 - np.exp(-1.9 * th); rim = np.exp(-1.05 * th) * (1 - np.exp(-3.2 * th)) * 2.1                       # bright where thin, black where thick
    H = gf(D, 1.2).sum(2) * dens; gy = np.gradient(gf(H, 1.1), axis=1); gx = np.gradient(gf(H, 1.1), axis=0); N_ = np.sqrt(gx ** 2 + gy ** 2 + .0016); top = np.clip((-gy * .8 - gx * .45) / N_, 0, 1) * np.clip(N_ * 7, 0, 1)
    side = np.clip(.5 + .5 * (-gy * .75 - gx * .66) / np.sqrt(gx ** 2 + gy ** 2 + 4e-5), 0, 1); side = .10 + .90 * gf(side, 2.2) ** 1.7      # light from behind and above left: never the same line all round, that is a neon outline
    F = np.sqrt(gx ** 2 + gy ** 2); fold = np.clip((F - gf(F, 6)) * 7, 0, 1) * np.exp(-.10 * th); veil = np.exp(-.55 * th) * (1 - np.exp(-1.1 * th)) * .62
    L = np.clip(1.05 * rim * side + veil * (.35 + .65 * side) + .34 * top * np.exp(-.10 * th) + .55 * fold * side, 0, 1) ** 1.3; A = A ** .9
    turn = lambda q: np.flip(np.swapaxes(q, 0, 1), 0); return turn(L), turn(A)
def run(kind, n, seed, mirror=False):
    p = SET[kind]; s = B.Box(n, seed); k = n / 96; out = []; t0 = time.time(); x, y, z = s.x / n - .5, s.y / n, s.z / n - .5; tot = p['warm'] + 16 * p['every']
    R, yb = dict(ink=(.17, .17), arm=(0, 0))[kind]; base = np.clip((R - np.sqrt(x ** 2 + z ** 2 * 1.5 + ((y - yb) * 1.5) ** 2)) * 22, 0, 1) if kind != 'arm' else None
    for i in range(tot):
        if i % 5 == 0: ns = [s.noise(n * .06) for _ in range(3)]; nz = s.noise(n * .075)
        if kind == 'arm':
            g = tube(s, (i / (16 * p['every'])) % 1, seed); s.T = np.maximum(s.T, g * 1.15); m = np.clip(s.T, 0, 1)
            s.u += (ns[0] * m * p['amp'] * .1 * k).astype(f); s.v += (ns[1] * m * p['amp'] * .1 * k + .03 * m).astype(f)
        else:
            s.T = np.maximum(s.T, base * np.clip(.55 + .75 * nz, 0, 1)).astype(f); m = np.clip(s.T * 1.6, 0, 1) * p['amp'] * .14 * k
            s.u += (ns[0] * m).astype(f); s.v += (ns[1] * m * .5).astype(f); s.w += (ns[2] * m).astype(f); s.u -= (.06 * k * np.clip(x / .3, -1, 1) * m).astype(f); s.T *= 1 - .07 * np.clip((y - .72) / .2, 0, 1)
        s.step(rise=p['rise'] * k, whirl=p['whirl'], burn=0., cool=p['keep'], loss=p['loss'], drag=.99, chill=0.)
        if kind == 'arm': s.T = np.maximum(s.T, g * 1.15).astype(f)
        if i >= p['warm'] and (i - p['warm']) % p['every'] == 0: out.append(picture(s.T[::-1] if mirror else s.T, p['dens'] / k, kind))
    print(kind, n, seed, f'{time.time() - t0:.0f} s', 'cover', round(max(float(a.max()) for _, a in out), 2), 'edge', round(max(float(max(a[:3].max(), a[:, :3].max(), a[:, -3:].max())) for _, a in out), 2)); return out
def sheet(P, path, cell=256, foot=.16, side=.07):
    o = np.zeros((cell * 4, cell * 4, 4), f); y = np.linspace(0, 1, cell)[:, None]; x = np.linspace(0, 1, cell)[None]; sm = lambda b: b * b * (3 - 2 * b); e = sm(np.clip(y / (side + .03), 0, 1)) * sm(np.clip((.97 - y) / foot, 0, 1)) * sm(np.clip(np.minimum(x, 1 - x) / side, 0, 1))
    for i, (l, a) in enumerate(P):
        l, a = (np.asarray(Image.fromarray(q.astype(f)).resize((cell, cell), Image.LANCZOS)) for q in (l, a)); Y, X = i // 4 * cell, i % 4 * cell; o[Y:Y + cell, X:X + cell] = np.dstack([np.clip(l, 0, 1)] * 3 + [np.clip(a, 0, 1) * e])
    Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(path, optimize=True)
def one(q):
    name, kind, n, seed, mirror, D = q; nb.set_num_threads(1); P = run(kind, n, seed, mirror); ink = kind != 'arm'; sheet(P[8:] + P[:8] if mirror else P, f'{D}/{name}_4x4.png', foot=.16 if ink else .12, side=.17 if ink else .07)
if __name__ == '__main__':
    from multiprocessing import Pool; D = sys.argv[1]; os.makedirs(D, exist_ok=True)      # n = 72 for ink: a finer box turns it into a cauliflower; tendrils need 96 for clean edges
    with Pool(4) as P: P.map(one, [(*q, D) for q in (('flip_tendril_a', 'arm', 96, 1, False), ('flip_tendril_b', 'arm', 96, 2, False), ('flip_ink_a', 'ink', 72, 1, False), ('flip_ink_b', 'ink', 72, 1, True), ('flip_ink_c', 'ink', 72, 2, False))], chunksize=1)
