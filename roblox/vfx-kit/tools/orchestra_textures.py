#!/usr/bin/env python3
"""orchestra_textures.py <out folder> [name ...]: pictures for Orchestra.luau. orch_violin (front, 1 : 2), orch_cymbal (struck side of turned bronze), orch_clef, orch_fan (sound that leaves a horn), orch_hall (rings that shiver)"""
import sys, os, numpy as np
from wonder_textures import A, st, fbm, rng, xy, put, small, look, ramp, over, C, TAU, book
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
from PIL import Image, ImageDraw
F = {}
def tex(f): F[f.__name__] = f; return f
def poly(w, h, P): im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in P], fill=255); return np.asarray(im) / 255.
col = lambda s, h: np.ones((*s, 3), np.float32) * np.array(C(h), np.float32)
@tex
def orch_violin():
    w, h = 1024, 2048; x, y = np.meshgrid(np.arange(w) / w * 2 - 1, np.arange(h) / h * 4); yb = (y - 2.62) / 1.30   # body from yb -1 (top) to 1
    prof = np.sqrt(np.clip(1 - yb ** 2, 0, 1)) ** .62 * (.83 + .12 * yb - .30 * np.exp(-((yb + .08) / .20) ** 2)); d = np.abs(x) - prof; m = st(.008, -.008, d); ed = edt(m > .5) / 512; lt = .52 + .30 * np.clip(ed / .16, 0, 1) - .22 * x - .10 * yb; grain = .05 * np.sin(x * 190 + 1.6 * np.sin(y * 1.3)) + .05 * look(fbm(512, 5, 5, 4), x * 2, y * .2)
    c = ramp(np.clip(lt + grain, 0, 1), (0, '#3a1206'), (.35, '#8a3a10'), (.62, '#cc741e'), (.85, '#f2b04a'), (1, '#ffe2a0')); a = m.copy(); pur = np.exp(-((ed - .055) / .008) ** 2); c = c * (1 - .85 * pur[..., None] * m[..., None]); rim = st(.035, .0, ed) * m; c = c * (1 - rim[..., None]) + col(x.shape, '#ffd890') * rim[..., None] * (.55 + .45 * np.clip(-x - yb * .5 + .5, 0, 1))[..., None]
    for s in (-1, 1):   # sound holes
        v = (yb - .10) / .30; cx = s * (.33 + .05 * v) + .07 * np.sin(v * 2.6) * s; f = st(.016, .004, np.abs(x - cx) - .026 * (1 - .5 * v ** 2)) * (np.abs(v) < 1); f = np.maximum(f, st(.055, .045, np.hypot(x - s * .245, (y - (2.62 + 1.3 * -.17)) ))); f = np.maximum(f, st(.062, .050, np.hypot(x - s * .42, (y - (2.62 + 1.3 * .37))))); c, a = over(c, a, col(x.shape, '#1c0a06'), f.astype(np.float32))
    def bar(x0, x1, y0, y1, h1, h2, r=.01): k = st(r, -r, np.maximum(np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2)); l = np.clip(.5 - (x - (x0 + x1) / 2) / (x1 - x0), 0, 1); return ramp(l, (0, h1), (1, h2)), k
    for q in ((-.10, .10, .42, 2.50, '#0c0810', '#4a3a40'), (-.085, .085, .30, .60, '#6a2a0c', '#d88a3a'), (-.12, .12, 3.12, 3.74, '#0c0810', '#54424a'), (-.27, .27, 2.86, 2.95, '#c08a3a', '#ffe8b0')): c, a = over(c, a, *bar(*q))
    sc = st(.17, .155, np.hypot(x, (y - .24))); c, a = over(c, a, ramp(np.clip(.6 - x * 2 - (y - .24) * 1.5 + .28 * np.sin(np.hypot(x, y - .24) * 90), 0, 1), (0, '#5a220a'), (.6, '#d88a3a'), (1, '#ffe0a0')), sc)
    for i in range(4): s = -1 if i % 2 else 1; yy = .50 + .10 * i; c, a = over(c, a, *bar(min(0, s * .27), max(0, s * .27), yy - .025, yy + .025, '#1c1214', '#5a464c')); c, a = over(c, a, col(x.shape, '#2a1a1c'), st(.05, .04, np.hypot((x - s * .30) * .8, y - yy)))
    for i in range(4): cx = (-.054 + .036 * i) * (1 + .5 * st(.5, 2.9, y)); c, a = over(c, a, col(x.shape, '#fff6d8'), (st(.0075, .003, np.abs(x - cx)) * (y > .46) * (y < 3.16)).astype(np.float32))
    put('orch_violin', *small(c.astype(np.float32), a.astype(np.float32), 2))
@tex
def orch_cymbal():
    x, y = xy(2048); r = np.hypot(x, y); t = np.arctan2(y, x); g = rng(3); prof = np.interp(np.linspace(0, 1, 4096), np.linspace(0, 1, 260), g.standard_normal(260)); gr = np.interp(r, np.linspace(0, 1, 4096), gf(prof, 3)); f = np.interp(r, np.linspace(0, 1, 4096), g.standard_normal(4096) * .5 + .5 * np.sin(np.linspace(0, 1, 4096) * 900))
    an = sum(a * np.exp(-(((t - p + np.pi) % TAU - np.pi) / w) ** 2) for p, w, a in ((-.75, .30, .85), (-.75 + np.pi, .30, .70), (.75, .20, .35), (.75 + np.pi, .20, .40), (-.15, .10, .30), (-.15 + np.pi, .10, .30))); l = .34 + .06 * gr + .035 * f + an * (.62 + .10 * gr + .05 * f)
    bell = r < .235; nx, ny = x / .235, y / .235; l = np.where(bell, .40 + .42 * np.clip(-(nx + ny) * .7, -.6, 1) * np.clip(r / .235, 0, 1) + .55 * np.exp(-((nx + .38) ** 2 + (ny + .38) ** 2) / .05), l); l = l * (1 - .55 * np.exp(-((r - .245) / .016) ** 2)) + .30 * np.exp(-((r - .272) / .010) ** 2); l = l + .35 * st(.965, .985, r) * (.5 + .5 * np.clip(-(x + y), 0, 1))
    c = ramp(np.clip(l, 0, 1), (0, '#2c1204'), (.22, '#7a3e0c'), (.42, '#b8741c'), (.62, '#e8aa3c'), (.82, '#ffe08a'), (1, '#fffbe6')); a = st(.997, .990, r); hole = st(.034, .028, r); c = c * (1 - hole[..., None]) + col(x.shape, '#3a1418') * hole[..., None]; put('orch_cymbal', *small(c.astype(np.float32), a.astype(np.float32), 2))
@tex
def orch_clef():
    w, h = 1024, 1792; P = np.array([[-.02, -1.50], [-.26, -1.44], [-.34, -1.70], [-.05, -1.95], [.24, -1.66], [.14, -.7], [-.04, .5], [-.14, 1.25], [.08, 1.86], [.30, 1.52], [.12, .95], [-.44, .34], [-.66, -.22], [-.34, -.76], [.20, -.78], [.52, -.36], [.28, .12], [-.10, .08], [-.26, -.22], [-.06, -.44]]); n = len(P); Q = []
    for i in range(n - 1):
        a, b, c_, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for q in np.linspace(0, 1, 40, endpoint=False): Q.append(.5 * (2 * b + (c_ - a) * q + (2 * a - 5 * b + 4 * c_ - d) * q * q + (3 * b - a - 3 * c_ + d) * q ** 3))
    Q = np.array(Q); u = np.linspace(0, 1, len(Q)); W = np.interp(u, [0, .10, .32, .55, .72, .9, 1], [.10, .055, .075, .06, .13, .09, .05]); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); s = 400
    for (px, py), r in zip(Q, W): X, Y = w / 2 + (px + .05) * s, h / 2 - (py + .03) * s; r = r * s; d.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
    X, Y = w / 2 - .02 * s, h / 2 + 1.50 * s; d.ellipse([X - 62, Y - 62, X + 62, Y + 62], fill=255); m = gf(np.asarray(im) / 255., 1.2); H = gf(m, 16); gy, gx = np.gradient(H); l = np.clip(.62 - (gx + gy) * 14, 0, 1); c = ramp(l, (0, '#8a4408'), (.45, '#ffb63c'), (.8, '#ffe49a'), (1, '#fffbe8')); o = np.clip(gf(m, 7) * 2.4, 0, 1); a = np.maximum(m, o * .95); c = c * m[..., None] + col(m.shape, '#3a1a10') * (1 - m[..., None]); put('orch_clef', *small(c.astype(np.float32), a.astype(np.float32), 2))
@tex
def orch_fan():   # apex at the left edge in the middle, runs to the right
    x, y = xy(1024); X, Y = (x + 1) / 2, y / 2; r = np.hypot(X, Y); t = np.arctan2(Y, X); a = np.zeros_like(x)
    for i, q in enumerate((.18, .33, .48, .63, .78, .92)): a += np.exp(-((r - q - .010 * np.sin(t * 30 + i)) / (.007 + .004 * i)) ** 2) * (1 - .09 * i) + .25 * np.exp(-((r - q) / .035) ** 2)
    ray = .16 * (.5 + .5 * look(fbm(512, 9, 9, 3), t * .9, r * .06)) * st(0, .2, r) * st(1, .6, r); a = (a + ray) * st(.46, .36, np.abs(t)) * st(1, .93, r); put('orch_fan', col(x.shape, '#ffffff'), np.clip(a, 0, 1).astype(np.float32))
@tex
def orch_hall():
    x, y = xy(1024); r = np.hypot(x, y); t = np.arctan2(y, x); a = np.zeros_like(x)
    for i, q in enumerate((.93, .82, .70, .57, .43)): e = q + .010 * np.sin(t * (40 - 5 * i) + i) * np.sin(t * 3 + i); a += np.exp(-((r - e) / .006) ** 2) * (1 - .13 * i) + .28 * np.exp(-((r - e) / .03) ** 2)
    put('orch_hall', col(x.shape, '#ffffff'), np.clip(a * st(1, .975, r), 0, 1).astype(np.float32))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True)
    for k in sys.argv[2:] or F: F[k]()
