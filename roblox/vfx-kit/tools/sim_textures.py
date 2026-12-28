#!/usr/bin/env python3
"""Real smoke, fire and energy: a small fluid simulation (air that moves, heat that rises, whirls) filmed into 8 x 8 flipbooks for ParticleEmitters.
  python3 tools/sim_textures.py <folder> [names]      names: flame burst smoke wisp ring starfire stardust  and galaxy blade (one picture) slash (four)  (each about 20 s, one process each)
2048 px (256 per picture) for films; Roblox shows 1024. Our own code and pictures. Use: FlipbookLayout Grid8x8, LightEmission 1 for light, 0 for smoke."""
import os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image
f32 = np.float32
class Air:
    def __init__(s, n, seed):
        s.n = n; s.u = np.zeros((n, n), f32); s.v = np.zeros((n, n), f32); s.T = np.zeros((n, n), f32); s.D = np.zeros((n, n), f32); s.r = np.random.default_rng(seed)
        s.y, s.x = np.mgrid[0:n, 0:n].astype(f32); k = np.fft.fftfreq(n) * 2 * np.pi; s.kx, s.ky = np.fft.rfftfreq(n)[None] * 2 * np.pi, k[:, None]; q = s.kx ** 2 + s.ky ** 2; q[0, 0] = 1; s.q = q
        e = np.minimum(np.minimum(s.x, n - 1 - s.x), np.minimum(s.y, n - 1 - s.y)) / (n * .09); s.edge = np.clip(e, 0, 1).astype(f32)
    def move(s, a, dt, keep=False):
        X, Y = s.x - dt * s.u, s.y - dt * s.v; b = map_coordinates(a, [Y, X], order=1, mode='constant' if not keep else 'nearest')
        c = map_coordinates(b, [s.y + dt * s.v, s.x + dt * s.u], order=1, mode='nearest'); d = b + .5 * (a - c)                                       # there and back again: keeps the fine threads sharp
        lo = map_coordinates(np.minimum(np.minimum(a, np.roll(a, 1, 0)), np.minimum(np.roll(a, 1, 1), np.roll(a, -1, 1))), [Y, X], order=0, mode='constant'); hi = map_coordinates(np.maximum(np.maximum(a, np.roll(a, 1, 0)), np.maximum(np.roll(a, 1, 1), np.roll(a, -1, 1))), [Y, X], order=0, mode='constant'); return np.clip(d, lo, hi).astype(f32)
    def noise(s, scale, seed=None):
        r = s.r if seed is None else np.random.default_rng(seed); w = np.fft.irfft2(np.fft.rfft2(r.standard_normal((s.n, s.n))) * np.exp(-s.q * (scale ** 2) / 2), s=(s.n, s.n)); return (w / w.std()).astype(f32)
    def step(s, dt, rise=0., whirl=.3, cool=.99, thin=.995, grow=None, drag=.999):
        s.v -= dt * rise * s.T
        w = (np.roll(s.v, -1, 1) - np.roll(s.v, 1, 1) - np.roll(s.u, -1, 0) + np.roll(s.u, 1, 0)) / 2; a = abs(w); gx, gy = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) / 2, (np.roll(a, -1, 0) - np.roll(a, 1, 0)) / 2; m = np.sqrt(gx * gx + gy * gy) + 1e-5
        s.u += dt * whirl * gy / m * w; s.v -= dt * whirl * gx / m * w
        U, V = np.fft.rfft2(s.u), np.fft.rfft2(s.v); d = 1j * (s.kx * U + s.ky * V)
        if grow is not None: d = d - np.fft.rfft2(grow)
        p = -d / s.q; p[0, 0] = 0; U -= 1j * s.kx * p; V -= 1j * s.ky * p; s.u, s.v = np.fft.irfft2(U, s=(s.n, s.n)).astype(f32), np.fft.irfft2(V, s=(s.n, s.n)).astype(f32)
        u, v = s.move(s.u, dt, 1), s.move(s.v, dt, 1); T, D = s.move(s.T, dt), s.move(s.D, dt); s.u, s.v = u * drag * (.6 + .4 * s.edge), v * drag * (.6 + .4 * s.edge); s.T, s.D = T * cool, D * thin
RAMP = [(0, (26, 10, 84)), (.16, (58, 26, 176)), (.34, (92, 70, 255)), (.55, (84, 156, 255)), (.76, (150, 226, 255)), (.92, (232, 250, 255)), (1, (255, 255, 255))]
def ramp(t, stops=RAMP): return np.stack([np.interp(t, [a for a, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
def light(a): return np.dstack([ramp(np.clip(a, 0, 1)), 255 * np.clip(a * 1.9, 0, 1) ** 1.15])                                                      # energy: colour from heat
def smoke(D, T, x=-.6, y=-.8, body=((18, 15, 34), (92, 88, 134), (190, 196, 236))):                                                                 # thick smoke with light from the upper left, heat glows through it
    d = np.clip(D, 0, 1.6); s = np.zeros_like(d); q = d
    for i in range(1, 9): q = np.roll(np.roll(d, int(round(-x * i * 3)), 1), int(round(-y * i * 3)), 0); s += q
    gy, gx = np.gradient(gaussian_filter(d, 1.2)); side = np.clip(.5 + 5 * (gx * -x + gy * -y) * -1, 0, 1); b = np.clip(np.exp(-s * .28) * .75 + side * .4, 0, 1)
    c = np.stack([np.interp(b, [0, .55, 1], [p[i] for p in body]) for i in range(3)], -1); h = np.clip(T, 0, 1)[..., None]; c = c * (1 - h) + ramp(np.clip(T, 0, 1)) * h; return np.dstack([c, 255 * (1 - np.exp(-d * 2.6))])
def fit(img, cell):  return np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((cell, cell), Image.LANCZOS))
def frame_edge(n, k=.06): y, x = np.mgrid[0:n, 0:n] / (n - 1); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); return np.clip(e / k, 0, 1)[..., None]
def sheet(imgs, out, cell=256, crop=None):                   # crop = (left, top, size), parts of the picture
    if crop: m = imgs[0].shape[0]; x, y, z = (int(v * m) for v in crop); imgs = [i[y:y + z, x:x + z] for i in imgs]
    n = imgs[0].shape[0]; e = frame_edge(n); S = np.zeros((8 * cell, 8 * cell, 4), np.uint8)
    for i, a in enumerate(imgs[:64]): a = a.astype(f32); a[..., 3:] *= e; S[i // 8 * cell:(i // 8 + 1) * cell, i % 8 * cell:(i % 8 + 1) * cell] = fit(a, cell)
    Image.fromarray(S).save(out)
def flame(out, n=288, seed=3):                               # a tongue of energy that burns on for ever (loop)
    a = Air(n, seed); F = []; N = 64; over = 20; pre = 60; c = n / 2
    for i in range(pre + N + over):
        for _ in range(3):
            t = (i * 3 + _) / 3; g = np.exp(-(abs(a.x - c - 6 * np.sin(t * .16)) / (n * .15)) ** 3 - ((a.y - n * .86) / (n * .045)) ** 2); m = np.clip(.86 + .4 * np.sin(a.x * .11 + t * .37) * np.sin(t * .27 + a.x * .05), 0, 1.3)
            a.T = np.maximum(a.T, (g * m).astype(f32)); a.u += (.3 * a.noise(18) * g).astype(f32); a.u -= .0011 * (a.x - c) * np.clip(a.T * 4, 0, 1); a.step(1.0, rise=.1, whirl=.16, cool=.9865, drag=.991); a.T = np.maximum(0, a.T - .0018)
        if i >= pre: F.append(np.clip(a.T, 0, 1).copy())
    for j in range(over): k = j / over; F[j] = F[j] * k + F[N + j] * (1 - k)
    foot = np.clip((n * .885 - a.y) / (n * .07), 0, 1) ** 1.3; sheet([light(np.clip(gaussian_filter(x, .7) * 1.2, 0, 1) ** 1.12 * foot) for x in F[:N]], out, crop=(.17, .27, .66))
def burst(out, n=288, seed=8):                               # bright ball that tears open into threads and smoke
    a = Air(n, seed); c = n / 2; r = np.hypot(a.x - c, a.y - c); th = np.arctan2(a.y - c, a.x - c); w = a.noise(9); F = []
    a.T = (np.exp(-(r / (n * .05)) ** 2) * 1.2).astype(f32); a.D = a.T.copy(); w2 = a.noise(5)
    for i in range(64):
        for s in range(3):
            k = i * 3 + s; grow = np.exp(-(r / (n * .055)) ** 2) * (1 + .55 * w + .35 * w2) * 4.6 * np.exp(-k / 9) if k < 40 else None
            if k < 15: a.T = np.maximum(a.T, (np.exp(-(r / (n * .045)) ** 2) * 1.3).astype(f32)); a.D = np.maximum(a.D, a.T)
            a.step(1.0, rise=.012, whirl=.42, cool=.988 if i < 12 else .972, thin=.9935, grow=grow, drag=.985)
        h = np.clip(a.T * (1.5 if i < 14 else 1.35), 0, 1); im = smoke(a.D * 1.1, h ** .8); k = max(0, 1 - i / 63) ** .7; im[..., 3] = np.maximum(im[..., 3], 255 * np.clip(h * 2, 0, 1)) * min(1, (64 - i) / 26); F.append(im)
    sheet(F, out)
def puff(out, n=288, seed=5):                                # thick dark smoke that rolls up: pushed from the middle like the burst, but slower and without heat
    a = Air(n, seed); c = n / 2; r = np.hypot(a.x - c, a.y - c * 1.06); w, w2 = a.noise(11), a.noise(5); F = []; a.D = np.clip(np.exp(-(r / (n * .05)) ** 2) * 1.2, 0, 1).astype(f32)
    for i in range(64):
        for s in range(3):
            k = i * 3 + s; g = np.exp(-(r / (n * .06)) ** 2) * np.exp(.55 * w + .4 * w2) * 2.3 * np.exp(-k / 15) if k < 60 else None
            if k < 12: a.D = np.maximum(a.D, np.exp(-(r / (n * .045)) ** 2)).astype(f32)
            a.step(1.0, rise=.0, whirl=.42, thin=.9945, grow=g, drag=.985); a.v -= .0035 * a.D * (k < 120)
        im = smoke(a.D * 1.1, np.zeros_like(a.D)); im[..., 3] *= min(1, (i + 1) / 4) * min(1, (64 - i) / 36); F.append(im)
    sheet(F, out)
def wisp(out, n=288, seed=11):                               # thin threads of light, like ink in water
    a = Air(n, seed); c = n / 2; F = []; r = np.hypot(a.x - c, a.y - c); th = np.arctan2(a.y - c, a.x - c)
    a.u = (a.noise(20) * 1.5).astype(f32); a.v = (a.noise(20) * 1.5).astype(f32); a.u -= 2.2 * (a.y - c) / (r + 30); a.v += 2.2 * (a.x - c) / (r + 30)
    for j, (q, s) in enumerate(((.12, 1.), (.17, .8), (.21, .6))): a.T += (s * np.exp(-((r - n * q - 9 * np.sin(th * 3 + j * 2)) / 3.2) ** 2) * (.55 + .45 * np.sin(th * 2 + j * 2.1))).astype(f32)
    for i in range(64):
        for s in range(3): a.step(1.0, whirl=.22, cool=.9972, drag=.996)
        F.append(light(np.clip(a.T * 1.25, 0, 1) * min(1, (i + 1) / 6) * min(1, (64 - i) / 30)))
    sheet(F, out)
def ring(out, n=288, seed=21):                               # wave over the floor, seen from above: bright front, torn threads behind it
    a = Air(n, seed); c = n / 2; r = np.hypot(a.x - c, a.y - c); th = np.arctan2(a.y - c, a.x - c); w = a.noise(7); F = []; a.T = (np.exp(-((r - n * .06) / 5) ** 2) * (1 + .4 * w)).astype(f32); a.D = a.T.copy()
    for i in range(64):
        for s in range(3): k = i * 3 + s; a.T *= 1 - .5 * np.exp(-(r / (n * .05)) ** 2); a.D *= 1 - .5 * np.exp(-(r / (n * .05)) ** 2); a.T = np.maximum(a.T, (np.exp(-((r - n * .075) / 4.5) ** 2) * (.9 + .5 * w) * (k < 16)).astype(f32)); a.D = np.maximum(a.D, a.T); a.step(1.0, whirl=.3, cool=.9895, thin=.9935, grow=np.exp(-(r / (n * .05)) ** 2) * (1 + .45 * w) * 4.2 * np.exp(-k / 20) if k < 90 else None, drag=.992)
        h = np.clip(a.T * 1.5, 0, 1); im = smoke(a.D * .8, h ** .8); im[..., 3] = np.maximum(im[..., 3] * .8, 255 * np.clip(h * 2, 0, 1)) * min(1, (64 - i) / 34); F.append(im)
    sheet(F, out)
def galaxy(out, n=1024, seed=4):                             # one picture, not a flipbook: blue arms, dark dust on their inner side, pink clouds, warm middle, thousands of stars
    a = Air(n, seed); c = n / 2; X, Y = (a.x - c) / c, (a.y - c) / c; r = np.hypot(X, Y) + 1e-6; th = np.arctan2(Y, X); ph = th * 2 - np.log(r + .03) * 5.6 * 1.05; f1, f2, f3, f4 = a.noise(26), a.noise(9), a.noise(3.2), a.noise(1.3); f = f1 * .5 + f2 * .3 + f3 * .22 + f4 * .13
    q = ph + .32 * f1 + .16 * f2; arm = np.clip(.5 + .5 * np.cos(q), 0, 1) ** 2.6; small = np.clip(.5 + .5 * np.cos(q * 2 + 1.1 + .4 * f1), 0, 1) ** 4 * .35; dust = np.clip(.5 + .5 * np.cos(q + 1.15 + .3 * f2), 0, 1) ** 9 * np.clip(1.15 - r, 0, 1); disc = np.exp(-(r / .43) ** 1.7) * np.clip((1 - r) / .16, 0, 1) ** 1.3
    gas = (arm + small) * disc * np.exp(.55 * f) * 1.25 + .10 * disc; gas *= 1 - .8 * dust * (r > .05); core = np.exp(-(r / .085) ** 1.25) * 1.35 + .33 * np.exp(-(r / .22) ** 1.5); pink = np.clip(f2 * .6 + f3 * .5 - 1.0, 0, 1.6) * arm * disc * 1.6
    C = gas[..., None] * np.stack([.34 + .25 * (1 - r), .46 + .2 * (1 - r), 1. + 0 * r], -1) + core[..., None] * np.array([1., .82, .62]) + pink[..., None] * np.array([1., .32, .72])
    R = a.r; k = 5200; w = (gas + .02).ravel(); i = R.choice(n * n, k, p=w / w.sum()); s = np.zeros((n, n), f32); s.ravel()[i] = R.uniform(0, 1, k) ** 7 * 5 + .5; big = np.zeros_like(s); j = i[:46]; big.ravel()[j] = R.uniform(8, 30, 46); st = gaussian_filter(s, .55) * 2.2 + gaussian_filter(big, 1.3) * 1.7 + gaussian_filter(big, 5) * 1.6
    C = C + st[..., None] * np.array([.86, .93, 1.]); C = 1 - np.exp(-C * 1.55); A_ = np.clip(C.max(-1), 0, 1) * np.clip((1 - r) / .05, 0, 1); Image.fromarray((np.dstack([C / (C.max(-1, keepdims=True) + 1e-6), A_]) * 255).clip(0, 255).astype(np.uint8)).save(out.replace('_8x8', ''))
def slash(out, n=512, seed=14):                              # what a blade leaves in the air: it runs from the left over the top to the right in 5 pictures, then the light tears into threads. Four stages, one picture each
    a = Air(n, seed); c = n / 2; r = np.hypot(a.x - c, a.y - c); th = (np.arctan2(a.y - c, a.x - c) + np.pi) % (2 * np.pi); w = a.noise(14); w2 = a.noise(5); R0 = n * .40; F = {}                      # th: 0 = left, pi/2 = top, pi = right
    for i in range(40):
        for s in range(3):
            k = (i * 3 + s) / 15; old = max(0, k - 1 / 15) * 3.5 - .15; new = min(k, 1) * 3.5 - .15
            if k <= 1.05:
                on = 1 / (1 + np.exp(-(th - old) * 26)) * 1 / (1 + np.exp(np.clip((th - new) * 60, -60, 60))); far = r - R0; g = np.where(far > 0, np.exp(-(far / (n * .006)) ** 2), np.exp(far / (n * .05)) * (.62 + .3 * w2 * .5) + np.exp(far / (n * .013)) * .7) * on; a.T = np.maximum(a.T, np.clip(g, 0, 1.25)).astype(f32)
                a.u += (-np.sin(th - np.pi) * g * 2.6 * -1 * -1 + np.cos(th - np.pi) * g * -.5 * w).astype(f32); a.v += (np.cos(th - np.pi) * g * 2.6 + np.sin(th - np.pi) * g * -.5 * w).astype(f32)
            a.step(1.0, whirl=.34, cool=.985, drag=.985); a.T = np.maximum(0, a.T - .0022)
        if i in (3, 6, 12, 22): F[i] = np.clip(a.T, 0, 1).copy()
    for j, i in enumerate((3, 6, 12, 22)): Image.fromarray((light(np.clip(F[i] * (1.15, 1.3, 1.7, 2.3)[j], 0, 1)) * np.concatenate([np.ones((n, n, 3)), frame_edge(n)], -1)).clip(0, 255).astype(np.uint8)).save(out.replace('_8x8', str(j + 1)))
def blade(out, n=512, seed=6):                               # burning edge of a weapon, lying: left = handle, right = point. White core, blue threads that tear off
    a = Air(n, seed); y, x = np.mgrid[0:n, 0:n] / (n - 1); f = np.stack([map_coordinates(a.noise(q), [a.y, (a.x * .16) % n], order=1, mode='wrap') for q in (24, 9, 4)]); d = (y - .5 - .010 * f[0] * x) * 2; end = np.clip(x / .05, 0, 1) * np.clip((1 - x) / .32, 0, 1) ** .62
    core = np.exp(-(d / (.062 * end + 1e-3)) ** 2) * 1.2; fire = np.exp(-abs(d) / (.15 * end + 1e-3)) * np.clip(.62 + .42 * f[1] + .3 * f[2], 0, 1.5) * .8; Image.fromarray(np.clip(light(np.clip((core + fire) * end, 0, 1)) * np.concatenate([np.ones((n, n, 3)), frame_edge(n, .03)], -1), 0, 255).astype(np.uint8)).resize((n, n // 2), Image.LANCZOS).save(out.replace('_8x8', ''))
def crack(out, n=1024, seed=9):                             # broken floor with light in the gaps, seen from above: small pieces in the middle, long gaps outside, nothing is filled. Two pictures: the light, and the gaps alone (tint it dark)
    from scipy.spatial import cKDTree
    a = Air(n, seed); c = n / 2; R = a.r; X, Y = (a.x - c) / c, (a.y - c) / c; wx, wy = a.noise(60) * .02 + a.noise(20) * .006 + a.noise(7) * .0016, a.noise(70) * .02 + a.noise(22) * .006 + a.noise(8) * .0016
    rad = R.uniform(0, 1, 230) ** 1.15 * 1.25; an = R.uniform(0, 2 * np.pi, 230); P = np.stack([rad * np.cos(an), rad * np.sin(an)], -1); q = np.stack([X + wx, Y + wy], -1).reshape(-1, 2); d, i = cKDTree(P).query(q, k=2)
    A_, B = P[i[:, 0]], P[i[:, 1]]; way = B - A_; m = np.linalg.norm(way, axis=1); gap = ((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * m)).reshape(n, n); r = np.hypot(X, Y)  # distance to the edge between two pieces
    out_ = q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-6); along = 1 - np.abs((way / m[:, None] * out_).sum(1)).reshape(n, n)  # 1 = the gap runs outwards, 0 = round the middle
    lot = R.uniform(0, 1, (230, 230)); lot = ((lot + lot.T) / 2)[i[:, 0], i[:, 1]].reshape(n, n); end = np.clip((1.0 - r) / .55, 0, 1) ** .8; stay = np.clip((along * .75 + lot * .7 + end * .75 - 1.12) / .16, 0, 1) * np.clip((.97 - r) / .1, 0, 1)
    wide = (.0018 + .0056 * end ** 1.6 * (.5 + lot)) * stay + 1e-5; line = np.exp(-(gap / wide) ** 2) * stay; halo = gaussian_filter(line, 7) * 1.5 + gaussian_filter(line, 26) * 1.6; heat = np.clip(line * (.55 + .5 * end) + halo * .42 * end ** .5, 0, 1)
    Image.fromarray(np.clip(light(heat), 0, 255).astype(np.uint8)).save(out.replace('_8x8', '')); dark = np.exp(-(gap / (wide * 1.7)) ** 2) * stay
    Image.fromarray((np.dstack([np.ones((n, n, 3)), np.clip(dark, 0, 1)]) * 255).astype(np.uint8)).save(out.replace('crack_8x8', 'gaps'))
COSMOS = [(0, (14, 6, 52)), (.2, (44, 22, 140)), (.42, (74, 62, 236)), (.66, (104, 150, 255)), (.86, (186, 218, 255)), (1, (255, 250, 240))]
class Stars:                                                 # points of light that swim along in the moving air and twinkle; born anew where `where` allows it
    def __init__(s, a, k, where): s.a, s.k = a, k; s.r = np.random.default_rng(77); s.p = np.zeros((k, 2)); s.big = s.r.uniform(0, 1, k) ** 5; s.ph = s.r.uniform(0, 6.28, k); s.age = s.r.uniform(0, 1, k); s.new(np.ones(k, bool), where)
    def new(s, m, where): q = np.maximum(where, 0).ravel().astype(np.float64); i = s.r.choice(q.size, int(m.sum()), p=q / q.sum()); s.p[m] = np.stack([i % s.a.n, i // s.a.n], -1) + s.r.uniform(-.5, .5, (int(m.sum()), 2))
    def move(s, dt=1.): x, y = s.p.T; at = [y, x]; s.p[:, 0] += dt * map_coordinates(s.a.u, at, order=1, mode='nearest'); s.p[:, 1] += dt * map_coordinates(s.a.v, at, order=1, mode='nearest')
    def draw(s, t, up=2):                                    # `up` times finer than the air, so that a star stays a point
        n = s.a.n * up; m = np.zeros((n, n), f32); x, y = (s.p * up).T; i, j = x.round().astype(int), y.round().astype(int); ok = (i > 1) & (j > 1) & (i < n - 2) & (j < n - 2); tw = .55 + .45 * np.sin(t * .5 + s.ph); np.add.at(m, (j[ok], i[ok]), ((.5 + 4.5 * s.big) * tw)[ok]); return gaussian_filter(m, .85) * 2.4 + gaussian_filter(m * (m > 2.2), 2.1) * 2.1
def cosmos(T, hue, pts, a=1., stops=COSMOS):                 # gas of a galaxy: dark violet at the edge, blue arms, warm where it is thickest, pink clouds, dark dust, stars on top
    T, hue = (np.asarray(Image.fromarray(q.astype(f32)).resize(pts.shape, Image.BICUBIC)) for q in (T, hue)); T = np.clip(T, 0, 1); pink = np.clip(hue * .75 - .35, 0, 1)[..., None] * np.clip(T * 2.2, 0, 1)[..., None]; dust = np.clip(-hue * .8 - .55, 0, .75)
    c = ramp(T, stops); c = c * (1 - .85 * pink) + .85 * pink * np.array([255, 84, 190]) * (.45 + .75 * T[..., None]); dust = dust * 1.1; c = c * (1 - dust)[..., None] + dust[..., None] * np.array([52, 30, 150]); al = np.clip(T * 1.9, 0, 1) ** 1.15 * (1 - .45 * dust); st = 1 - np.exp(-1.5 * pts * np.clip(T * 7 - .12, 0, 1)); c = c + (255 - c) * st[..., None]; return np.dstack([c, 255 * np.clip(np.maximum(al, st), 0, 1) * a])
def starfire(out, n=288, seed=31):                           # the flame again, but a galaxy burns in it: same tongue, colours of gas clouds, stars that rise with it (loop)
    a = Air(n, seed); F = []; N = 64; over = 16; pre = 60; c = n / 2; hue = a.noise(13) * .7 + a.noise(5) * .45; S = None
    for i in range(pre + N + over):
        for _ in range(3):
            t = (i * 3 + _) / 3; g = np.exp(-(abs(a.x - c - 6 * np.sin(t * .16)) / (n * .15)) ** 3 - ((a.y - n * .86) / (n * .045)) ** 2); m = np.clip(.86 + .4 * np.sin(a.x * .11 + t * .37) * np.sin(t * .27 + a.x * .05), 0, 1.3)
            a.T = np.maximum(a.T, (g * m).astype(f32)); a.u += (.3 * a.noise(18) * g).astype(f32); a.u -= .0011 * (a.x - c) * np.clip(a.T * 4, 0, 1); a.step(1.0, rise=.1, whirl=.16, cool=.9885, drag=.991); a.T = np.maximum(0, a.T - .0014)
            hue = a.move(hue, 1., 1); fresh = np.clip(g * 1.4, 0, 1); hue = hue * (1 - .12 * fresh) + .12 * fresh * (1.25 * np.sin(t * .13 + a.x * .045) + .55 * np.sin(t * .31 - a.x * .09))
            if S is None and t > 30: S = Stars(a, 210, a.T + .001)
            if S: S.move(); q = map_coordinates(a.T, S.p.T[::-1], order=1, mode='constant'); S.age += .006 + .02 * (q < .05); old = (S.age > 1) | (q < .015); S.age[old] = 0; S.new(old, a.T * np.clip((a.y / n - .3) * 2, .15, 1) + 1e-6)
        if i >= pre:
            foot = np.clip((n * .885 - a.y) / (n * .07), 0, 1) ** 1.3; F.append(cosmos(np.clip(gaussian_filter(a.T, .7) * 1.04, 0, 1) ** 1.12 * foot * (1 - .5 * np.exp(-((a.y - n * .86) / (n * .11)) ** 2)), hue, S.draw(i)))
    for j in range(over): k = j / over; F[j] = F[j] * k + F[N + j] * (1 - k)
    sheet(F[:N], out, crop=(.17, .27, .66))
def stardust(out, n=512, seed=36):                           # a piece of a spiral arm: threads of gas full of stars that wind up, spread and go out. Computed directly, not with the air
    a = Air(n, seed); c = n / 2; X, Y = (a.x - c) / c, (a.y - c) / c; big, mid, low, fine, h1, h2 = (a.noise(q) for q in (46, 20, 34, 6, 40, 13)); R = a.r; k = 230; F = []
    sr, sa, sb, sp = R.uniform(0, 1, k) ** .7 * .62, R.uniform(0, 6.283, k), R.uniform(0, 1, k) ** 5, R.uniform(0, 6.28, k)
    def at(f, x, y): return map_coordinates(f, [((y + 1) * c) % n, ((x + 1) * c) % n], order=1, mode='wrap')
    for i in range(64):
        t = i / 63; g = 1 / (.78 + .34 * t ** .6); x, y = X * g, Y * g; r = np.hypot(x, y); wind = (.5 + 2.1 * t) * np.exp(-(r / .42) ** 1.5); co, si = np.cos(wind), np.sin(wind); x, y = x * co + y * si, y * co - x * si
        wx, wy = at(low, x, y + .2 * t) * .085, at(big, x + .3, y - .17 * t) * .085; p, q = x + wx, y + wy; n1, n2, n3 = at(mid, p, q), at(big, p + .11, q - .06 * t), at(fine, p + .04 * t, q)
        thread = np.exp(-abs(n1 + .25 * n3) * 2.6) * .85 + np.exp(-abs(n2 + .12 * n3) * 3.4) * .6; env = np.exp(-((r + .06 * at(low, x, y)) / .47) ** 2.6); body = np.clip(.34 + .30 * at(low, p * 1.3, q * 1.3) + .16 * n1 + .10 * n3, 0, 1); T = np.clip(env * (thread * (.55 + .16 * n2) + body * .75) - .04 - .30 * t ** 2, 0, 1)
        v = (.5 + 2.1 * t) * np.exp(-(sr / .42) ** 1.5); px, py = sr * np.cos(sa + v) / g, sr * np.sin(sa + v) / g; m = np.zeros((n, n), f32); ix, iy = ((px + 1) * c).astype(int), ((py + 1) * c).astype(int); np.add.at(m, (iy.clip(2, n - 3), ix.clip(2, n - 3)), (.5 + 4.5 * sb) * (.55 + .45 * np.sin(i * .5 + sp)))
        pts = gaussian_filter(m, .85) * 2.6 + gaussian_filter(m * (m > 2.2), 2) * 3.4; F.append(cosmos(gaussian_filter(np.clip(T, 0, 1), .6), at(h1, p, q) * .8 + at(h2, p, q) * .5, pts * np.clip((.8 - np.hypot(X, Y)) * 5, 0, 1), min(1, (i + 1) / 9) * min(1, (64 - i) / 30)))
    sheet(F, out)
ALL = dict(starfire=starfire, stardust=stardust, crack=crack, slash=slash, blade=blade, galaxy=galaxy, flame=flame, burst=burst, smoke=puff, wisp=wisp, ring=ring)
def one(a): ALL[a[0]](f'{a[1]}/sim_{a[0]}_8x8.png'); return a[0]
if __name__ == '__main__':
    os.environ['OMP_NUM_THREADS'] = '1'; names = sys.argv[2:] or list(ALL)
    with ProcessPoolExecutor(4) as ex: print(*ex.map(one, [(n, sys.argv[1]) for n in names]))
