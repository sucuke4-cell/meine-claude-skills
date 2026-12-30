#!/usr/bin/env python3
"""stars_textures.py <out folder> [name ...]: pictures for Stars.luau. stars_chart (sky map on the floor), stars_claw (four rakes of a paw), stars_ripple (rings on water that carry light), stars_star (a star with fine rays)"""
import sys, os, numpy as np
from wonder_textures import A, st, fbm, rng, xy, put, small, look, ramp, over, C, TAU
from scipy.ndimage import gaussian_filter as gf
F = {}
def tex(f): F[f.__name__] = f; return f
W = lambda x: np.ones((*x.shape, 3), np.float32)
g1 = lambda d, w: np.exp(-(d / w) ** 2)
def seg(x, y, a, b): a, b = np.array(a), np.array(b); d = b - a; u = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(x - a[0] - u * d[0], y - a[1] - u * d[1])
@tex
def stars_chart():
    x, y = xy(2048); r = np.hypot(x, y); t = np.arctan2(y, x); a = np.zeros_like(x)
    for q, w, k in ((.96, .004, 1), (.90, .002, .8), (.70, .002, .55), (.46, .002, .5), (.22, .0025, .7)): a += k * g1(r - q, w) + .22 * k * g1(r - q, .014)
    for n, r0, r1, w, k in ((72, .90, .93, .003, .8), (24, .90, .955, .004, 1), (12, .22, .90, .0016, .32)): d = np.abs((t * n / TAU + .5) % 1 - .5) * TAU / n * r; a += k * g1(d, w) * st(r0 - .004, r0, r) * st(r1 + .004, r1, r)
    e = np.hypot(x - .17, y + .10); a += .7 * g1(e - .66, .0026) * (r < .9) + .15 * g1(e - .66, .012) * (r < .9)   # the path of the sun
    g = rng(5); figs = [[(-.62, .30), (-.50, .40), (-.38, .38), (-.27, .32), (-.22, .20), (-.04, .22), (-.05, .36), (-.27, .32)], [(.30, .52), (.38, .40), (.47, .50), (.55, .36), (.66, .44)], [(.30, -.20), (.42, -.32), (.36, -.48), (.52, -.56), (.42, -.32), (.60, -.24)], [(-.60, -.20), (-.48, -.34), (-.52, -.52), (-.34, -.46), (-.48, -.34)], [(-.06, -.36), (.02, -.52), (.10, -.38), (.06, -.62)]]
    for f in figs:
        for p, q in zip(f, f[1:]): d = seg(x, y, p, q); a += .55 * g1(d, .0028) * (np.minimum(np.hypot(x - p[0], y - p[1]), np.hypot(x - q[0], y - q[1])) > .028)
        for p in f: d = np.hypot(x - p[0], y - p[1]); s = g.uniform(.7, 1.2); a += g1(d, .011 * s) + .35 * g1(d, .030 * s) + .6 * g1((x - p[0]) * (y - p[1]), .00005) * g1(d, .026 * s)
    for i in range(230): q, w = np.sqrt(g.uniform(.01, .78)), g.uniform(0, TAU); px, py = q * np.cos(w), q * np.sin(w); ix, iy = int((px + 1) * 1024), int((py + 1) * 1024); s = slice(max(0, iy - 24), iy + 24), slice(max(0, ix - 24), ix + 24); a[s] += g.uniform(.3, .9) * g1(np.hypot(x[s] - px, y[s] - py), g.uniform(.0025, .006))
    a += .05 * st(.96, .3, r) * (r < .96); put('stars_chart', *small(W(x), np.clip(a * st(.995, .975, r), 0, 1).astype(np.float32), 2))
@tex
def stars_claw():   # runs from the left (thin, old) to the right (fresh, wide)
    x, y = xy(1024); u = (x + 1) / 2; a = np.zeros_like(x); c = np.zeros_like(x)
    for i, (y0, l, w) in enumerate(((-.62, .10, .8), (-.22, .02, 1.), (.20, .0, 1.05), (.60, .08, .85))):
        v = np.clip((u - l) / (.97 - l), 0, 1); mid = y0 - .26 * (1 - v) ** 2 + .02 * np.sin(v * 7 + i); wide = .085 * w * v ** 1.1 * np.clip((1 - v) * 9, 0, 1) ** .7 + 1e-4; d = np.abs(y - mid) / wide; rough = .25 * look(fbm(512, 9 + i, 9, 4), u * 2.2, y * 9) * (1 - v); body = st(1, .55, d + rough) * (u > l); a = np.maximum(a, body * (.35 + .65 * v)); a = np.maximum(a, .30 * g1(np.abs(y - mid), .10 * w * v + 1e-3) * v * (v < .999)); c = np.maximum(c, st(.7, .1, d) * v)
    put('stars_claw', ramp(np.clip(c, 0, 1), (0, '#7fc4ff'), (.5, '#cfeaff'), (1, '#ffffff')), np.clip(a, 0, 1).astype(np.float32))
@tex
def stars_ripple():
    x, y = xy(1024); r = np.hypot(x, y); t = np.arctan2(y, x); n = look(fbm(512, 4, 6, 4), np.cos(t) * .5, np.sin(t) * .5); a = 0
    for q, w, k in ((.93, .010, 1), (.80, .008, .65), (.68, .007, .5), (.55, .006, .35), (.42, .005, .22)): e = r - q - .010 * np.sin(t * 9 + q * 40) - .010 * n; a = a + k * g1(e, w) * (.55 + .45 * np.sin(t * 23 + q * 70 + 3 * n)) + .25 * k * g1(e, w * 4)
    put('stars_ripple', W(x), np.clip(a * st(1, .97, r), 0, 1).astype(np.float32))
@tex
def stars_star():
    x, y = xy(1024); r = np.hypot(x, y); a = g1(r, .055) * 1.3 + .45 * g1(r, .13) + .16 * g1(r, .34); f = st(1, .1, r)
    for k, l, w, b in ((0, 1, .013, 1), (np.pi / 4, .5, .009, .6)): p, q = x * np.cos(k) + y * np.sin(k), -x * np.sin(k) + y * np.cos(k); a += sum(b * np.exp(-np.abs(m) / (.30 * l)) * np.exp(-(o / (w * np.clip(1.1 - np.abs(m) / l, .02, 2))) ** 2) for m, o in ((p, q), (q, p)))
    put('stars_star', *small(W(x), np.clip(a * f, 0, 1).astype(np.float32), 2))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True)
    for k in sys.argv[2:] or F: F[k]()
