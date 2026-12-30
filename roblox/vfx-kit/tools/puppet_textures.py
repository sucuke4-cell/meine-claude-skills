#!/usr/bin/env python3
"""puppet_textures.py <out folder> [name ...]: pictures for Puppet.luau (threads). In colour: use them with Color = white.
  thread_red     256 x 512, closes along its length: a twisted thread with a light inside, soft red glow at both sides
  thread_loop    1024: five turns of thread round something, seen along it (lies across an arm, a leg, the chest)
  thread_circle  1024: a circle sewn into the floor: stitches, crosses, a star with seven points
  thread_needle  256 x 1024: a needle, tip at the top, golden eye below
  thread_bits    4 x 4: short ends of thread that curl up
  thread_snip    1024: the cut: two crossing strokes of light, ends of thread fly off"""
import sys, os, numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf
from wonder_textures import A, st, fbm, rng, xy, put, small, look as pick, ramp, over, C, TAU, book
F = {}
def tex(f): F[f.__name__] = f; return f
def line(m, P, w, v=1.):
    for i in range(len(P) - 1): k = w(i / (len(P) - 1)) if callable(w) else w; cv2.line(m, tuple(int(x * 16) for x in P[i]), tuple(int(x * 16) for x in P[i + 1]), float(v), max(1, int(round(k))), cv2.LINE_AA, 4)
def yarn(core, s, red='#ff2f48', hot='#ffd9cc', deep='#8a0a24', glow=1.):  # a lit thread out of a mask: light core, red skin, dim halo
    c = np.clip(core, 0, 1); g1 = np.clip(gf(core, 2.2 * s) * 1.6, 0, 1); g2 = np.clip(gf(core, 9 * s) * 2.6, 0, 1) * glow; e = np.clip(gf(core, .9 * s) ** 2 * 1.2, 0, 1)[..., None]; k = g1[..., None]
    return (C(deep) * (1 - k) + C(red) * k) * (1 - e) + C(hot) * e, np.clip(np.maximum.reduce([c, .8 * g1, .38 * g2]), 0, 1)
def half(name, im, a): put(name, *small(np.clip(im, 0, 1).astype(np.float32), np.clip(a, 0, 1).astype(np.float32)))
@tex
def thread_red():
    n, m = 512, 1024; x = np.linspace(-1, 1, n)[None]; v = ((np.arange(m) + .5) / m)[:, None]; X = np.broadcast_to(x, (m, n)); r = .17; q = X / r; body = 1 - st(.86, 1.06, np.abs(q)); tw = .5 + .5 * np.sin(TAU * (v * 10 + q * .38)); tw2 = .5 + .5 * np.sin(TAU * (v * 40 + q * 1.4)); rnd = np.sqrt(np.clip(1 - q * q, 0, 1))
    lum = np.clip((.30 + .75 * tw ** .7) * (.45 + .6 * rnd) + .12 * tw2 * rnd, 0, 1); im = ramp(lum, (0, '#7a0a20'), (.4, '#f0283e'), (.75, '#ff8a80'), (1, '#fff0e4')); g = np.exp(-(np.abs(X) / .30) ** 1.6) * .55 * (1 - st(.7, 1, np.abs(X))); fz = np.zeros((m, n), np.float32); R = rng(3)
    for _ in range(26): y = R.uniform(60, m - 60); s = R.choice([-1, 1]); a = R.uniform(.05, .13) * n; line(fz, [(n / 2 + s * r * n / 2 * .9, y), (n / 2 + s * (r * n / 2 + a * .6), y - 12), (n / 2 + s * (r * n / 2 + a), y - 40 * R.uniform(-1, 1))], 2)
    a = np.maximum.reduce([body, g, .7 * gf(fz, .8)]); im = im * body[..., None] + C('#ff3a50') * (1 - body[..., None]); half('thread_red', im, a)
@tex
def thread_loop():
    n = 2048; core = np.zeros((n, n), np.float32)
    for j in range(5):
        t = np.linspace(0, TAU, 240); R_ = n * (.36 + .018 * j) + n * .010 * np.sin(t * (2 + j % 3) + j * 1.7); ox, oy = n * .012 * np.cos(j * 2.1), n * .012 * np.sin(j * 2.1); line(core, np.stack([n / 2 + ox + R_ * np.cos(t), n / 2 + oy + R_ * np.sin(t)], 1), 11)
    half('thread_loop', *yarn(core, 3.2))
@tex
def thread_circle():
    n = 2048; red, gold = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32); c = n / 2; pt = lambda a, r: (c + np.cos(a) * r * n, c + np.sin(a) * r * n)
    for r, k in ((.44, 60), (.365, 48), (.12, 18)):
        for i in range(k): a = TAU * i / k; b = a + TAU / k * .62; line(red, [pt(a + (b - a) * q, r) for q in np.linspace(0, 1, 6)], 13)
    for i in range(28):
        a = TAU * i / 28
        for s in (-1, 1): line(gold, [pt(a - s * .032, .385), pt(a + s * .032, .42)], 9)
    for i in range(7):
        p, q = np.array(pt(TAU * i / 7 - TAU / 4, .35)), np.array(pt(TAU * (i + 3) / 7 - TAU / 4, .35))
        for j in range(17): line(red, [p + (q - p) * (j + .1) / 17, p + (q - p) * (j + .74) / 17], 11)
        cv2.circle(gold, tuple(int(v) for v in p), 22, 1., -1, cv2.LINE_AA)
    im, a = yarn(red, 3.); i2, a2 = yarn(gold, 3., '#ffb648', '#fff4d0', '#8a4a10'); x, y = xy(n); r = np.hypot(x, y); im, a = over(im, a, i2, a2); g = .20 * np.exp(-((r - .8) / .16) ** 2) * (1 - st(.93, 1, r)); im = np.where((a > g)[..., None], im, C('#e0203a')); half('thread_circle', im, np.maximum(a, g))
@tex
def thread_needle():
    n, m = 512, 2048; x = np.linspace(-1, 1, n)[None]; v = ((np.arange(m) + .5) / m)[:, None]; w = np.interp(v, [.03, .12, .30, .70, .80, .90, .955, .97], [0, .05, .10, .115, .13, .15, .10, 0]); X = np.broadcast_to(x, (m, n)); q = X / np.maximum(w, 1e-4); a = (1 - st(.92, 1.04, np.abs(q))) * (w > .002)
    lum = np.clip(.34 + .55 * np.exp(-((q + .35) / .28) ** 2) + .22 * np.exp(-((q - .62) / .16) ** 2), 0, 1); im = ramp(lum, (0, '#3c4460'), (.35, '#8c98b8'), (.7, '#e8eefc'), (1, '#ffffff')); gd = ramp(lum, (0, '#6a3a08'), (.4, '#d08a24'), (.8, '#ffe08a'), (1, '#fffbe0')); k = st(.775, .785, v)[..., None]; im = im * (1 - k) + gd * k
    eye = 1 - st(.85, 1.1, np.hypot(X / .055, (v - .90) / .035)); a = a * (1 - eye); g = .42 * np.exp(-(np.maximum(0, np.abs(X) - w) / .13) ** 1.3) * st(0, .06, v) * (1 - st(.94, 1, v)) * (1 - st(.75, 1, np.abs(X))); im = np.where((a > .5)[..., None], im, C('#ff5a60')); half('thread_needle', im, np.maximum(a, g))
def bit(i):
    n = 512; r = rng(70 + i // 4); m = np.zeros((n, n), np.float32); k = i % 4; L = 190; t = np.linspace(-1, 1, 60); b = r.uniform(1.5, 3.4) * (.4 + .35 * k) * r.choice([-1, 1]); d = t * b + r.uniform(0, 6); P = np.cumsum(np.stack([np.cos(d + .5 * b * t * t), np.sin(d + .5 * b * t * t)], 1), 0) * L * 2 / 60; P = P - P.mean(0) + n / 2; line(m, P, 11); im, a = yarn(m, 1.8); return small(im.astype(np.float32), a.astype(np.float32))
@tex
def thread_bits(): fr = [bit(i) for i in range(16)]; put('thread_bits', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def thread_snip():
    n = 2048; x, y = xy(n); a = 0 * x; im = np.zeros((n, n, 3), np.float32)
    for s in (-1, 1): u = (x * .5 + s * y) / 1.118; v = (y * .5 - s * x) / 1.118 + .06 * u * u * s; L = np.clip(1 - np.abs(u) / .92, 0, 1); w = .030 * L ** .8 + 1e-4; c = np.exp(-(v / w) ** 2) * (L > 0); g = .5 * np.exp(-(np.abs(v) / (w * 3.6)) ** 1.2) * L; a = np.maximum.reduce([a, c, g]); im = np.maximum(im, C('#fff6ea') * c[..., None] + C('#ff5a5a') * (g * (1 - c))[..., None] * 1.6)
    m = np.zeros((n, n), np.float32); r = rng(88)
    for i in range(26): t = r.uniform(0, TAU); q = r.uniform(.16, .40); l = r.uniform(.05, .12); b = r.uniform(-1.6, 1.6); line(m, [(n / 2 + n * (q * np.cos(t) + l * z * np.cos(t + b * z)), n / 2 + n * (q * np.sin(t) + l * z * np.sin(t + b * z))) for z in np.linspace(0, 1, 14)], 9)
    i2, a2 = yarn(m, 2.6); col = im / np.maximum(im.max(-1, keepdims=True), 1e-3) * np.clip(im.max(-1, keepdims=True), .9, 1); im, a = over(i2, a2, col, np.clip(a, 0, 1)); half('thread_snip', im, a)
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
