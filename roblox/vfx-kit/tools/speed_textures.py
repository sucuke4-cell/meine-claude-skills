#!/usr/bin/env python3
"""speed_textures.py <out folder> [name ...]: pictures for Speed.luau (speed lightning). Painted in colour: use them with Color = white.
  volt_m1 _m2 _m3 (magenta), volt_v1 _v2 (violet), volt_c1 (ice blue)   512 x 256: a piece of lightning with white core, coloured edge, teeth and forks. It starts and ends in the middle
                of the short sides, so any piece fits to any other: a chain of them = one long bolt along any way, with one beam per piece
  volt_web      1024: the ground under the push-off foot: white-hot branches that run out from the middle, thinner and more violet outside
  volt_scorch   1024: the same place afterwards: dark burnt branches with a dull red edge
  volt_track    256 x 512, closes along its length: track of a glowing sole (grooves of the shoe, torn edge)
  volt_hit      1024: a blow stopped in time: hard splinters of light, thin ring, no comic star
  volt_skin     4 x 4: little arcs that crawl over a body"""
import sys, os, numpy as np
from scipy.ndimage import gaussian_filter as gf
from wonder_textures import A, st, fbm, rng, xy, put, small, look as pick, ramp, over, C, TAU, book
F = {}
def tex(f): F[f.__name__] = f; return f
import cv2
def kink(r, p0, p1, bend, depth=6):   # broken line between two points: the middle is pushed aside, again and again (big bends first, teeth last)
    P = [np.array(p0, float), np.array(p1, float)]
    for d in range(depth):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]): v = b - a; n = np.array([-v[1], v[0]]); Q += [(a + b) / 2 + n * r.normal(0, bend * (.82 ** d)) + v * r.uniform(-.12, .12), b]
        P = Q
    return np.array(P)
def fit(P, m, lim): d = P[:, 1] - m / 2; return np.stack([P[:, 0], m / 2 + d * min(1, lim * m / np.abs(d).max())], 1)   # pressed flatter, never cut off
def draw(m, P, w0, w1, v=1.):   # line that gets thinner; 4 more bits for soft placing
    n = len(P) - 1
    for i in range(n): w = w0 + (w1 - w0) * i / n; cv2.line(m, tuple(int(x * 16) for x in P[i]), tuple(int(x * 16) for x in P[i + 1]), float(v), max(1, int(round(w))), cv2.LINE_AA, 4)
def lit(core, fine, col, mid, deep, s=1.):   # white core, coloured edge, wide dim glow -> straight colour and alpha
    c = np.clip(gf(core, 1.0 * s) * 1.25, 0, 1); g1 = np.clip(gf(core + .8 * fine, 3.2 * s) * 2.3, 0, 1); g2 = np.clip(gf(core + .5 * fine, 11 * s) * 3.2, 0, 1); g3 = np.clip(gf(core, 30 * s) * 4.2, 0, 1); f = np.clip(gf(fine, .8 * s) * 1.3, 0, 1)
    a = np.clip(np.maximum.reduce([c, .92 * f, .85 * g1, .42 * g2, .20 * g3]), 0, 1); q = np.clip(np.maximum(c, .75 * f) + .25 * g1, 0, 1)[..., None]; k = np.clip(g1, 0, 1)[..., None]; return (C(deep) * (1 - k) + C(col) * k) * (1 - q) + (C(mid) * (1 - q) + C('#ffffff') * q) * q, a
def piece(name, seed, col, mid, deep, forks=5):
    n, m = 2048, 1024; r = rng(seed); core = np.zeros((m, n), np.float32); fine = np.zeros((m, n), np.float32); P = kink(r, (0, m / 2), (n, m / 2), .20, 6); P = fit(P, m, .24); draw(core, P, 15, 15)
    for j in range(forks):   # they leave it forwards at a flat angle and die out
        i = int(r.uniform(.06, .80) * len(P)); s = 1 if (j + seed) % 2 else -1; L = r.uniform(.14, .36) * n; e = P[i] + np.array([L, s * r.uniform(.30, .75) * L]); e[1] = np.clip(e[1], .07 * m, .93 * m); B = kink(r, P[i], e, .17, 5); draw(fine, B, 9, 2)
        for _ in range(2): b = B[int(r.uniform(.2, .8) * len(B))]; e2 = b + np.array([r.uniform(.05, .13) * n, s * r.uniform(-.05, .16) * n]); e2[1] = np.clip(e2[1], .06 * m, .94 * m); draw(fine, kink(r, b, e2, .2, 4), 5, 1)
    Q = kink(r, (0, m / 2), (n, m / 2), .26, 5); Q = fit(Q, m, .32); draw(fine, Q, 4, 4)   # a thin companion that winds round it
    im, a = lit(core, fine, col, mid, deep, 2.6); y = np.abs(np.linspace(-1, 1, m))[:, None]; a = a * st(1., .72, y); put(name, *small(small(np.clip(im, 0, 1).astype(np.float32), a.astype(np.float32))[0], small(im.astype(np.float32), a.astype(np.float32))[1]))
for nm, sd, co in (('volt_m1', 11, 'm'), ('volt_m2', 12, 'm'), ('volt_m3', 17, 'm'), ('volt_v1', 14, 'v'), ('volt_v2', 15, 'v'), ('volt_c1', 16, 'c')):
    F[nm] = lambda nm=nm, sd=sd, co=co: piece(nm, sd, *{'m': ('#ff3fd0', '#ffb8f2', '#a81ed8'), 'v': ('#9560ff', '#d8c4ff', '#5a2ae0'), 'c': ('#58d4ff', '#d4f6ff', '#4a5cff')}[co])
def branches(n, seed, k=9):
    r = rng(seed); core = np.zeros((n, n), np.float32); fine = np.zeros((n, n), np.float32); c = np.array([n / 2, n / 2])
    for i in range(k):
        a = TAU * (i + r.uniform(-.3, .3)) / k; L = n * r.uniform(.28, .46); P = kink(r, c, c + L * np.array([np.cos(a), np.sin(a)]), .15, 6); draw(core, P, 15, 2)
        for j in range(7):
            q = r.uniform(.12, .9); b = P[int(q * (len(P) - 1))]; e = a + r.choice([-1, 1]) * r.uniform(.35, 1.1); l = L * (1.05 - q) * r.uniform(.25, .6); B = kink(r, b, b + l * np.array([np.cos(e), np.sin(e)]), .17, 5); draw(fine, B, 7, 1)
            for _ in range(3): b2 = B[int(r.uniform(.2, .95) * (len(B) - 1))]; e2 = e + r.uniform(-1, 1); draw(fine, kink(r, b2, b2 + l * .4 * np.array([np.cos(e2), np.sin(e2)]), .2, 4), 4, 1)
    return core, fine
@tex
def volt_web():
    n = 2048; core, fine = branches(n, 41); x, y = xy(n); r = np.hypot(x, y); im, a = lit(core, fine, '#ff3fd0', '#ffc4f4', '#8a2af0', 2.2); k = st(.25, .85, r)[..., None]; im = im * (1 - .55 * k) + C('#8c5cff') * (.55 * k) * im.max(-1, keepdims=True); put('volt_web', *small(np.clip(im, 0, 1).astype(np.float32), (a * st(1., .8, r)).astype(np.float32)))
@tex
def volt_scorch():
    n = 2048; core, fine = branches(n, 41); x, y = xy(n); r = np.hypot(x, y); c = np.clip(gf(core + .8 * fine, 3) * 1.5, 0, 1); e = np.clip(gf(core + .6 * fine, 9) * 2.4, 0, 1); f = fbm(1024, 43, 6, 5); soot = .55 * np.exp(-(r / .20) ** 2) * np.clip(.8 + .4 * pick(f, x, y), 0, 1); a = np.clip(np.maximum.reduce([.95 * c, .5 * e, soot]), 0, 1) * st(1., .8, r); im = C('#5a2038') * (1 - c[..., None]) + C('#120a16') * c[..., None]; put('volt_scorch', *small(im.astype(np.float32), a.astype(np.float32)))
@tex
def volt_track():
    n, m = 1024, 2048; f, g = fbm(1024, 51, 8, 5), fbm(1024, 52, 4, 4); x = np.linspace(-1, 1, n)[None]; v = (np.arange(m) + .5)[:, None] / m; X, Vv = np.broadcast_to(x, (m, n)), np.broadcast_to(v, (m, n)); edge = .62 + .14 * pick(f, Vv, .2 + .1 * np.sign(X)) + .10 * pick(g, Vv, .7 + .2 * np.sign(X)); body = st(edge, edge - .12, np.abs(X)); gro = .5 + .5 * np.cos(X * 15); lines = np.clip(.72 + .28 * pick(f, X * .9, Vv) , 0, 1)   # streaks along the way
    s = fbm(1024, 53, 24, 3); lines = lines * (.78 + .34 * pick(s, X * 1.2, Vv * .08)); hot = body * np.clip(.35 + .75 * gro, 0, 1) * lines; a = np.clip(np.maximum(hot, .34 * np.exp(-(np.abs(X) / .62) ** 4)), 0, 1) * st(1., .82, np.abs(X)); im = ramp(np.clip(hot * 1.05, 0, 1), (0, '#7a1ed8'), (.35, '#ff3fd0'), (.7, '#ff9cea'), (1, '#fff4ff')); put('volt_track', *small(im.astype(np.float32), a.astype(np.float32)))
@tex
def volt_hit():
    n = 2048; x, y = xy(n); r = np.hypot(x, y) + 1e-5; t = np.arctan2(y, x); q = rng(61); a = 0 * x; w = 0 * x
    for i in range(46):   # splinters: a long thin wedge, the wide end near the middle, broken off at uneven lengths
        an = q.uniform(0, TAU); big = i < 9; L = q.uniform(.62, .95) if big else q.uniform(.25, .7); s = q.uniform(.03, .10) if big else q.uniform(.08, .30); half = (q.uniform(.012, .022) if big else q.uniform(.004, .010)); u = x * np.cos(an) + y * np.sin(an); v = -x * np.sin(an) + y * np.cos(an); k = np.clip((u - s) / (L - s), 0, 1); hw = half * (1 - k) ** .8 * st(0, .10, k) + 1e-5; z = np.exp(-(v / hw) ** 2) * (u > s) * (u < L); a = np.maximum(a, z * (1 - .5 * k)); w = np.maximum(w, z * (1 - k))
    core = np.exp(-(r / .07) ** 2); glow = .5 * np.exp(-(r / .20) ** 1.4); f = fbm(1024, 62, 5, 4); hoop = .75 * np.exp(-((r - .56 - .012 * pick(f, t / TAU, .3)) / (.010 + .008 * np.clip(pick(f, t / TAU, .6), 0, 1))) ** 2) * np.clip(.55 + .9 * pick(f, t / TAU * 1., .9), 0, 1); al = np.clip(np.maximum.reduce([a, core, glow, hoop]), 0, 1) * st(1., .9, r); v = np.clip(w + core + .35 * hoop, 0, 1); im = ramp(v, (0, '#a83cff'), (.3, '#ff4ad6'), (.65, '#ffb4f0'), (1, '#ffffff')); put('volt_hit', *small(im.astype(np.float32), al.astype(np.float32)))
@tex
def volt_skin():
    n = 512; out = np.zeros((4 * n, 4 * n, 3), np.float32); al = np.zeros((4 * n, 4 * n), np.float32)
    for j in range(16):
        r = rng(700 + j); core = np.zeros((n, n), np.float32); fine = np.zeros((n, n), np.float32)
        for _ in range(2): a = r.uniform(0, TAU); R = n * r.uniform(.28, .40); a2 = a + r.uniform(1.2, 2.6); p = [np.array([n / 2, n / 2]) + R * np.array([np.cos(z), np.sin(z)]) for z in (a, (a + a2) / 2, a2)]; P = np.concatenate([kink(r, p[0], p[1], .20, 5), kink(r, p[1], p[2], .20, 5)]); draw(core, P, 6, 3); b = P[int(r.integers(len(P)))]; e = r.uniform(0, TAU); draw(fine, kink(r, b, b + n * .13 * np.array([np.cos(e), np.sin(e)]), .2, 4), 3, 1)
        im, a_ = lit(core, fine, '#ff4ad6' if j % 3 else '#8c6cff', '#ffc8f4', '#8a2af0', .9); x, y = xy(n); s = (slice((j // 4) * n, (j // 4 + 1) * n), slice((j % 4) * n, (j % 4 + 1) * n)); out[s] = im; al[s] = a_ * st(1., .82, np.hypot(x, y))
    put('volt_skin', *small(np.clip(out, 0, 1), np.clip(al, 0, 1)))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
