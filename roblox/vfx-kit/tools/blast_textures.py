#!/usr/bin/env python3
"""blast_textures.py <out folder> [blast|billow|rock|cracks|ring|all] [--n 96] [--seed 3]
Our own pictures for a heavy blow, computed instead of painted (1024, grey light and dark, colour comes from Roblox).
  flip_blast_4x4   earth thrown out of the ground: many strands in a cone, spiky first, round later, falls apart from the thin ends
  flip_billow_4x4  one heavy ball of smoke that rolls and falls apart (for skirts, trails, rests)
  flip_rock_4x4    a broken stone that turns once in 16 pictures (endless loop)
  crack_floor      cracks that wander and fork, with a broken hole in the middle, seen from above
  ring_wave        pressure wave: hard thin front, torn streaks behind it
Why: painted puffs are flat. Here the light and dark folds come from the shape itself, so three brightness steps are in the picture before any colour is added.
Needs numpy, scipy, numba, pillow. About 20 s per picture on 4 cores."""
import sys, os, numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image
OUT = sys.argv[1]; WHAT = next((a for a in sys.argv[2:] if a in ('blast', 'billow', 'rock', 'cracks', 'ring', 'all')), 'all'); opt = lambda k, d: type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
N = opt('--n', 96); SEED = opt('--seed', 3)
@njit(parallel=True, fastmath=True, cache=False)
def advect(f, u, v, w, dt):   # f at the place the gas came from (x, y up, z)
    X, Y, Z = f.shape; o = np.empty_like(f)
    for i in prange(X):
        for j in range(Y):
            for k in range(Z):
                x = min(max(i - dt * u[i, j, k], 0.), X - 1.001); y = min(max(j - dt * v[i, j, k], 0.), Y - 1.001); z = min(max(k - dt * w[i, j, k], 0.), Z - 1.001); a, b, c = int(x), int(y), int(z); p, q, r = x - a, y - b, z - c
                o[i, j, k] = ((f[a, b, c] * (1 - p) + f[a + 1, b, c] * p) * (1 - q) + (f[a, b + 1, c] * (1 - p) + f[a + 1, b + 1, c] * p) * q) * (1 - r) + ((f[a, b, c + 1] * (1 - p) + f[a + 1, b, c + 1] * p) * (1 - q) + (f[a, b + 1, c + 1] * (1 - p) + f[a + 1, b + 1, c + 1] * p) * q) * r
    return o
@njit(parallel=True, fastmath=True)
def project(u, v, w, p, n):   # takes out what would squeeze the gas; the floor (y = 0) is solid
    X, Y, Z = u.shape; d = np.zeros_like(u)
    for i in prange(1, X - 1):
        for j in range(1, Y - 1):
            for k in range(1, Z - 1): d[i, j, k] = .5 * (u[i + 1, j, k] - u[i - 1, j, k] + v[i, j + 1, k] - v[i, j - 1, k] + w[i, j, k + 1] - w[i, j, k - 1])
    for it in range(n):
        for c in range(2):
            for i in prange(1, X - 1):
                for j in range(1, Y - 1):
                    for k in range(1 + (i + j + c) % 2, Z - 1, 2):
                        below = p[i, j - 1, k] if j > 1 else p[i, j, k]
                        p[i, j, k] += 1.7 * ((p[i + 1, j, k] + p[i - 1, j, k] + p[i, j + 1, k] + below + p[i, j, k + 1] + p[i, j, k - 1] - d[i, j, k]) / 6 - p[i, j, k])
    for i in prange(1, X - 1):
        for j in range(1, Y - 1):
            for k in range(1, Z - 1): u[i, j, k] -= .5 * (p[i + 1, j, k] - p[i - 1, j, k]); v[i, j, k] -= .5 * (p[i, j + 1, k] - (p[i, j - 1, k] if j > 1 else p[i, j, k])); w[i, j, k] -= .5 * (p[i, j, k + 1] - p[i, j, k - 1])
    v[:, 0, :] = 0; v[:, 1, :] = np.maximum(v[:, 1, :], 0)
def curl(u, v, w):
    g = lambda a, x: (np.roll(a, -1, x) - np.roll(a, 1, x)) * .5
    return g(w, 1) - g(v, 2), g(u, 2) - g(w, 0), g(v, 0) - g(u, 1)
def confine(u, v, w, e):   # gives small whirls back that the coarse grid eats
    a, b, c = curl(u, v, w); m = np.sqrt(a * a + b * b + c * c); gx, gy, gz = np.gradient(m); l = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-5; gx /= l; gy /= l; gz /= l
    u += e * (gy * c - gz * b); v += e * (gz * a - gx * c); w += e * (gx * b - gy * a)
@njit(parallel=True, fastmath=True)
def look(d, sig, light, bounce):   # camera looks along z; light from upper left; returns brightness and cover
    X, Y, Z = d.shape; sh = np.zeros_like(d); L = light
    for i in prange(X):
        for j in range(Y):
            for k in range(Z):
                if d[i, j, k] < .004: continue
                s = 0.; x, y, z = float(i), float(j), float(k)
                for q in range(40):
                    x += L[0] * 2; y += L[1] * 2; z += L[2] * 2
                    if x < 0 or y < 0 or z < 0 or x > X - 1 or y > Y - 1 or z > Z - 1: break
                    s += d[int(x), int(y), int(z)] * 2
                sh[i, j, k] = np.exp(-sig * .42 * s) * .86 + .14 * np.exp(-sig * .07 * s)
    im = np.zeros((X, Y), np.float32); al = np.zeros((X, Y), np.float32)
    for i in prange(X):
        for j in range(Y):
            T = 1.; c = 0.
            for k in range(Z):
                a = 1 - np.exp(-sig * d[i, j, k])
                if a > 1e-4: c += T * a * (sh[i, j, k] + bounce * (1 - j / Y)); T *= 1 - a
                if T < .003: break
            im[i, j] = c; al[i, j] = 1 - T
    return im, al
def noise(shape, s, rng): n = gaussian_filter(rng.standard_normal(shape).astype(np.float32), s, mode='wrap'); return n / n.std()
@njit(parallel=True, fastmath=True)
def stamp(d, P):   # soft balls (x, y, z, radius, weight) into the grid; one slice per thread, so nothing is written twice
    X, Y, Z = d.shape
    for i in prange(X):
        for a in range(P.shape[0]):
            q = P[a, 3]; dx = i - P[a, 0]
            if abs(dx) > 2.4 * q: continue
            for j in range(max(0, int(P[a, 1] - 2.4 * q)), min(Y, int(P[a, 1] + 2.4 * q) + 2)):
                for k in range(max(0, int(P[a, 2] - 2.4 * q)), min(Z, int(P[a, 2] + 2.4 * q) + 2)): d[i, j, k] += P[a, 4] * np.exp(-(dx * dx + (j - P[a, 1]) ** 2 + (k - P[a, 2]) ** 2) / (q * q))
def thrown():   # ejecta: every ball flies its own arc, fast ones far, slow ones make the dense foot. t = 0..1 of the picture book
    rng = np.random.default_rng(SEED); M = N; n1, n2 = noise((M, M, M), M * .03, rng), noise((M, M, M), M * .012, rng); B = []
    for s in range(46):
        lean = (.05 + .74 * rng.random() ** .9) * (1 if s else 0); side = s * 2.399 + rng.uniform(-.4, .4); top = rng.uniform(.5, 1.) * (1 - .22 * lean) if s % 4 else rng.uniform(.95, 1.2); thick = rng.uniform(.42, .95)
        for f in np.linspace(.05, 1, 34): j = rng.normal(0, .028, 3) * (1.2 - .6 * f); B.append((np.sin(lean) * np.cos(side) + j[0], np.cos(lean) + j[1] * .4, np.sin(lean) * np.sin(side) + j[2], top * f, thick * (1.3 - .85 * f), rng.random()))
    B = np.array(B); shots = []
    for t in np.linspace(.035, 1, 16) ** 1.25:
        way = (1 - np.exp(-7.5 * t)) * 1.0; P = np.zeros((len(B), 5), np.float32); l = B[:, 3] * way * .74; fall = .30 * t * t * (.35 + B[:, 3])
        P[:, 0] = (.5 + B[:, 0] * l * 1.05) * M; P[:, 2] = (.5 + B[:, 2] * l * 1.05) * M; P[:, 1] = (.012 + B[:, 1] * l - fall) * M; g = (.016 + .058 * (1 - np.exp(-3.2 * t)) * (1.15 - .55 * B[:, 3])) * B[:, 4] * M; P[:, 3] = g; P[:, 4] = np.minimum(1.1, .75 * (.030 * M / g) ** .55) * (B[:, 5] > (t - .5) * 1.1 * (.4 + B[:, 3]))
        d = np.zeros((M, M, M), np.float32); stamp(d, P[P[:, 4] > 0]); sh = int(t * M * .10); w1, w2 = np.roll(n1, sh, 1), np.roll(n2, sh // 2, 1)
        d = d * (1 + .42 * w1 + .30 * w2) - np.clip(.17 + .14 * w2, .03, 1) - max(0, t - .42) * np.clip(.8 + .7 * w1, .05, 3); shots.append(np.clip(d * 1.25, 0, 1.5).astype(np.float32))
    return shots, noise, rng
def run(kind):
    if kind == 'blast': shots, _, rng = thrown(); return write(kind, shots, rng)
    rng = np.random.default_rng(SEED + 8); X = Z = N; Y = int(N * 1.0); I = [a.astype(np.float32) for a in np.meshgrid(np.arange(X), np.arange(Y), np.arange(Z), indexing='ij')]; cx = (X - 1) / 2; x, y, z = (I[0] - cx) / N, I[1] / N, (I[2] - cx) / N
    big, mid = noise((X, Y, Z), N * .055, rng), noise((X, Y, Z), N * .022, rng); u = np.zeros((X, Y, Z), np.float32); v = u.copy(); w = u.copy(); p = u.copy(); d = u.copy(); h = u.copy(); shots = []
    steps = 88; keep = np.unique(np.round(np.linspace(0, 1, 16) ** 1.1 * (steps - 4) + 3).astype(int))
    for s in range(steps):
        if s < 7:
            m = gaussian_filter(((np.sqrt(x * x + (y - .30) ** 2 + z * z) < .15 * (1 + .22 * big)) & (y > .03)).astype(np.float32), 1.2); d = np.maximum(d, m); h = np.maximum(h, m * .8)
            q = np.sqrt(x * x + (y - .30) ** 2 + z * z) + 1e-3; u += m * N * .006 * x / q * (1 + .6 * mid); v += m * N * .006 * (y - .30) / q * (1 + .6 * mid) + m * N * .003; w += m * N * .006 * z / q * (1 + .6 * mid)
        v += h * N * .00035; confine(u, v, w, .34)
        if s % 4 == 0: k = N * .0011; u += k * mid * d; w += k * np.roll(mid, N // 3, 1) * d
        project(u, v, w, p, 26); u, v, w = (advect(a, u, v, w, 1.) for a in (u, v, w)); d, h = advect(d, u, v, w, 1.), advect(h, u, v, w, 1.) * .985; u *= .985; v *= .985; w *= .985
        e = s / steps; d = np.clip(d - max(0, e - .42) * .055 * np.clip(.75 + .6 * big + .35 * mid, .04, 3), 0, 2).astype(np.float32)   # late: holes eat into it instead of a fade
        d = np.maximum(0, d - .5 * np.clip((y - .84) * 7, 0, 1) * (1 + .4 * mid)).astype(np.float32)   # frays before it can hit the lid of the box
        if s in keep: shots.append(d.copy())
    write(kind, shots, rng)
def write(kind, shots, rng):
    # cut to what is really used, the same square for all sixteen (the blast keeps its foot on the lower edge)
    U = np.max([g.max(2) for g in shots], 0) > .1; X = shots[0].shape[0]; Z = X; xs, ys = np.where(U.any(1))[0], np.where(U.any(0))[0]; side = min(X, int(max(xs[-1] - xs[0], ys[-1] - (0 if kind == 'blast' else ys[0])) * 1.06) + 3); x0 = int(np.clip((xs[0] + xs[-1] - side) // 2, 0, X - side)); y0 = 0 if kind == 'blast' else int(np.clip((ys[0] + ys[-1] - side) // 2, 0, X - side)); print(kind, 'uses', side, 'of', X); shots = [g[x0:x0 + side, y0:y0 + side] for g in shots]; X = Y = side
    sheet = np.zeros((1024, 1024, 4), np.uint8); sheet[..., :3] = 255; L = np.array([-.42, .82, -.39]); L /= np.linalg.norm(L); L[2] /= 2; F = []   # half as many slices in depth
    fine = zoom(noise((120, 120, 60), 1.3, rng), 2, order=1).clip(-2, 2)
    for g in shots:
        g = zoom(g, (240 / X, 240 / Y, 120 / Z), order=1); g = np.clip((g - .06) * 1.25, 0, 1.4) * (1 + .22 * fine).astype(np.float32); g = g[:240, :240]; F.append(look(g, .23 * 80 / 240 * 3 * side / Z, L, .10))
    top = np.percentile(np.concatenate([f[0][f[1] > .6] / f[1][f[1] > .6] for f in F]), 98)
    for i, (c, a) in enumerate(F):
        b = np.clip(c / np.maximum(a, 1e-3) / top, 0, 1); b = .10 + .90 * b ** .85; a = np.clip((a - .05) / .82, 0, 1); g = np.zeros((256, 256, 4), np.float32); g[..., :3] = 1; q = g[8:248, 8:248]; q[..., :3] = b.T[::-1, :, None]; q[..., 3] = a.T[::-1]
        if kind == 'blast': h = np.arange(256)[::-1, None] / 255 - .03; xx = np.arange(256)[None]; lip = .045 + .03 * np.sin(xx * .11 + 1) + .02 * np.sin(xx * .31); g[..., 3] *= np.clip((h - lip * .3) / (lip + .05), 0, 1) ** 1.3   # ragged soft foot: a straight cut shows as soon as the picture is tilted
        if i == 15: g[..., 3] *= .6
        yy, xx = divmod(i, 4); sheet[yy * 256:yy * 256 + 256, xx * 256:xx * 256 + 256] = (g * 255).round().astype(np.uint8)
    os.makedirs(OUT, exist_ok=True); im = Image.fromarray(sheet); im.save(f'{OUT}/flip_{kind}_4x4.png', optimize=True); a = sheet[..., 3] / 255; rim = max(a[k * 256 + e, :].max() for k in range(4) for e in (0, 255)); print(kind, len(shots), 'pictures, cover', [round(float(f[1].mean()), 2) for f in F][::3], 'rim', round(float(rim), 2))
def rock():   # a convex broken stone = many flat cuts; every pixel asks which cut is in front
    rng = np.random.default_rng(SEED); n = rng.normal(size=(26, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; off = rng.uniform(.62, .92, 26); q = np.array([1., .78, .9]); n2 = n / q; l = np.linalg.norm(n2, axis=1); n, off = n2 / l[:, None], off / l
    sheet = np.zeros((1024, 1024, 4), np.uint8); g = np.linspace(-1.12, 1.12, 512); X, Y = np.meshgrid(g, -g); L = np.array([-.45, .78, .44]); L /= np.linalg.norm(L); ax = np.array([.42, .80, -.43]); ax /= np.linalg.norm(ax); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); tone = rng.uniform(.88, 1.08, 26); dirt = gaussian_filter(rng.standard_normal((512, 512)), 3) * 5 + gaussian_filter(rng.standard_normal((512, 512)), 14) * 16
    for f in range(16):
        a = f / 16 * 2 * np.pi; m = n @ (np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K).T; hi = np.full(X.shape, 9.); lo = np.full(X.shape, -9.); who = np.zeros(X.shape, int); second = hi.copy()
        for i, (v, d) in enumerate(zip(m, off)):
            z = (d - v[0] * X - v[1] * Y) / (v[2] if abs(v[2]) > 1e-4 else 1e-4)
            if v[2] > 0: c = z < hi; second = np.where(c, hi, np.minimum(second, z)); who = np.where(c, i, who); hi = np.where(c, z, hi)
            else: lo = np.maximum(lo, z)
        b = np.clip(m @ L, 0, 1) * .78 + .20 + .10 * np.clip(-m[:, 1], 0, 1) * .4; b = (b * tone)[who] * (1 + .10 * np.roll(dirt, f * 9, 1)); b += .16 * np.exp(-((second - hi) / .035) ** 2) * (m[who, 1] > -.2)   # worn edges catch light
        im = np.stack([np.clip(b, .06, 1)] * 3 + [(hi > lo).astype(float)], -1); im[..., :3] *= im[..., 3:]; im = im.reshape(256, 2, 256, 2, 4).mean((1, 3)); im[..., :3] /= np.maximum(im[..., 3:], 1e-3); im[..., :3][im[..., 3] == 0] = .5; yy, xx = divmod(f, 4); sheet[yy * 256:yy * 256 + 256, xx * 256:xx * 256 + 256] = (im * 255).round().astype(np.uint8)
    Image.fromarray(sheet).save(f'{OUT}/flip_rock_4x4.png', optimize=True); print('rock 16 pictures')
def cracks():
    import cv2; rng = np.random.default_rng(SEED + 2); S = 2048; al = np.zeros((S, S), np.uint8); C = S / 2
    def walk(x, y, a, length, w0, depth):   # wanders, always pulled back to its first direction, thinner to the end, forks
        P = [(x, y)]; A = a; n = max(4, int(length / 34)); W = [w0]
        for i in range(n):
            a += rng.normal(0, .42) + (A - a) * .45; st = 34 * rng.uniform(.5, 1.5); x += np.cos(a) * st; y += np.sin(a) * st; k = (i + 1) / n; w = w0 * (1 - k) ** .8 * rng.uniform(.65, 1.25); P.append((x, y)); W.append(w)
            if depth < 2 and rng.random() < .30 and .08 < k < .85: walk(x, y, a + rng.choice([-1, 1]) * rng.uniform(.35, 1.0), length * (1 - k) * rng.choice([.28, .4, .8], p=[.45, .35, .2]), w * .72, depth + 1)
        P = np.array(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-6; N_ = np.stack([-D[:, 1], D[:, 0]], 1); W = np.array(W)[:, None] / 2; cv2.fillPoly(al, [np.concatenate([P + N_ * W, (P - N_ * W)[::-1]]).round().astype(np.int32)], 255, cv2.LINE_AA)
    k = 9; base = np.sort((np.arange(k) + rng.uniform(-.33, .33, k)) / k * 2 * np.pi)
    for a in base: walk(C + np.cos(a) * 110, C + np.sin(a) * 110, a, rng.uniform(520, 800), rng.uniform(26, 48), 0)
    m = 30; t = np.arange(m) / m * 2 * np.pi; rr = 150 * rng.uniform(.72, 1.25, m) + 55 * sum(np.exp(-(np.angle(np.exp(1j * (t - a))) / .12) ** 2) for a in base); cv2.fillPoly(al, [np.stack([C + np.cos(t) * rr, C + np.sin(t) * rr], 1).round().astype(np.int32)], 255, cv2.LINE_AA)
    al = cv2.GaussianBlur(cv2.resize(al, (1024, 1024), interpolation=cv2.INTER_AREA), (0, 0), .8); im = np.full((1024, 1024, 4), 255, np.uint8); im[..., 3] = al; Image.fromarray(im).save(f'{OUT}/crack_floor.png', optimize=True); print('cracks, rim', al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max())
def ring():   # pressure wave from above: hard thin front, behind it torn streaks that thin out towards the middle. Stays sharp at 70 studs
    rng = np.random.default_rng(SEED); S = 1024; g = (np.arange(S) - S / 2 + .5) / (S / 2); X, Y = np.meshgrid(g, g); r = np.hypot(X, Y); a = np.arctan2(Y, X)
    def around(k, seed): R = np.random.default_rng(seed); q = sum(R.normal() * np.sin(a * m + R.uniform(0, 6.283)) / m ** .55 for m in range(1, k)); return q / q.std()
    n1, n2, n3 = around(9, 1), around(60, 2), around(160, 3); edge = .955 + .010 * n1 + .004 * n2; d = edge - r; front = np.exp(-np.clip(d, 0, 9) / (.010 + .004 * np.clip(n1, -1, 2))) * (d > -.004); long = np.clip(.035 + .016 * n1 + .022 * n3, .008, .10); tail = np.exp(-np.clip(d, 0, 9) / long) * (d > 0) * np.clip(.62 + .30 * n3 + .18 * n2, 0, 1)
    al = gaussian_filter(np.clip(np.maximum(front, tail) * (d > -.006), 0, 1), .7); im = np.full((S, S, 4), 255, np.uint8); im[..., 3] = (al * 255).round(); Image.fromarray(im).save(f'{OUT}/ring_wave.png', optimize=True); print('ring, rim', round(float(max(al[0].max(), al[:, 0].max())), 3))
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in ('rock', 'cracks', 'ring', 'blast', 'billow') if WHAT == 'all' else (WHAT,): dict(rock=rock, cracks=cracks, ring=ring).get(k, lambda: run(k))()
