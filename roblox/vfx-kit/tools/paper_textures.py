#!/usr/bin/env python3
"""paper_textures.py <out folder> [name ...]: pictures for Paper.luau. In colour: use them with Color = white and LightEmission 0.
  paper_page    512 x 512: one written page with a red seal, fold lines, worn edges (fills the whole picture, show it 3 wide : 4 long)
  paper_tumble  4 x 4: a page that turns and bends once round, loop
  paper_crane   4 x 4: a folded crane, one beat of the wings, loop (flies to the right)
  paper_scrap   4 x 4: torn corners, folded strips
  paper_star    1024: a hit as folded paper: sharp folds, light and dark side
  paper_floor   1024: the floor is creased from the middle like a sheet that was pushed in"""
import sys, os, numpy as np, cv2
from scipy.ndimage import gaussian_filter as gf
from wonder_textures import A, st, fbm, rng, xy, put, small, over, C, TAU, book
F = {}
def tex(f): F[f.__name__] = f; return f
def tri(im, al, P, c, a=1.):  # a flat piece of paper; later pieces lie on top
    p = np.round(np.array(P) * 16).astype(np.int32); m = np.zeros(al.shape, np.float32); cv2.fillPoly(m, [p], 1., cv2.LINE_AA, 4); m *= a; im[:] = im * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]; al[:] = np.maximum(al, m)
def ln(im, al, P, c, w, a=1.): m = np.zeros(al.shape, np.float32); cv2.polylines(m, [np.round(np.array(P) * 16).astype(np.int32)], False, 1., w, cv2.LINE_AA, 4); m *= a * al; im[:] = im * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
W_, INK, RED, GOLD = C('#fdf9ee'), C('#3a4260'), C('#d8402c'), C('#e8b04a'); LIT = np.array([-.4, .75, .55]) / np.linalg.norm([-.4, .75, .55])
def page(n):
    x, y = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n); g = fbm(n, 5, 4)[..., None]; im = W_ * (.965 + .035 * np.clip(g, -1, 1)) - .10 * (st(.86, 1, np.maximum(np.abs(x * 2 - 1), np.abs(y * 2 - 1))))[..., None] * C('#8a7a50'); al = np.ones((n, n), np.float32); r = rng(6)
    for k in (.335, .665): im *= 1 - .10 * np.exp(-((y - k) * n / 5) ** 2)[..., None]; im += .06 * np.exp(-((y - k - .012) * n / 5) ** 2)[..., None]
    for i in range(7):  # columns of invented signs: strokes, no real letters
        cx = n * (.84 - .105 * i); y0 = .10 * n
        for j in range(int(r.integers(8, 13)) if i < 6 else 5):
            s = n * .030
            for _ in range(int(r.integers(2, 5))): a = np.array([cx, y0]) + r.uniform(-1, 1, 2) * s; b = a + [(s * 1.5, 0), (0, s * 1.5), (s, s), (-s, s)][int(r.integers(4))] * np.array(r.uniform(.5, 1.)); ln(im, al, [a, b], INK, max(1, int(n * .0085)), .85)
            y0 += n * .066
    m = np.zeros((n, n), np.float32); c = (int(n * .19), int(n * .80)); q = int(n * .075); cv2.rectangle(m, (c[0] - q, c[1] - q), (c[0] + q, c[1] + q), 1., -1); [cv2.line(m, (c[0] + int(q * a), c[1] + int(q * b)), (c[0] + int(q * d), c[1] + int(q * e)), 0., max(1, n // 80), cv2.LINE_AA) for a, b, d, e in ((-.6, -.5, .6, -.5), (0, -.8, 0, .7), (-.6, .1, .6, .1), (-.5, .7, .5, .7))]; m *= .72 + .28 * st(.35, .6, fbm(n, 24, 9)); return np.clip(im * (1 - m[..., None]) + RED * m[..., None], 0, 1), al
@tex
def paper_page(): im, a = page(1024); put('paper_page', *small(im.astype(np.float32), a))
def rot(ax, a): c, s = np.cos(a), np.sin(a); return np.array({0: [[1, 0, 0], [0, c, -s], [0, s, c]], 1: [[c, 0, s], [0, 1, 0], [-s, 0, c]], 2: [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def tumble(i):
    n = 512; pg = (page(256)[0]); im, al = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); a = TAU * i / 16; M = rot(2, .5 + .35 * np.sin(a)) @ rot(1, .5 * np.cos(a)) @ rot(0, a); K = 14; Q = []
    for j in range(K):
        f = lambda v, u: M @ np.array([u * .54, (v - .5) * 1.44, .20 * np.sin(v * 3.1 + a) + .10 * u * np.sin(v * 6 + a)]); P = [f(j / K, -1), f(j / K, 1), f((j + 1) / K, 1), f((j + 1) / K, -1)]; nn = np.cross(P[1] - P[0], P[3] - P[0]); nn /= np.linalg.norm(nn); nn = nn if nn[2] > 0 else -nn; back = np.cross(P[1] - P[0], P[3] - P[0])[2] < 0; Q.append((np.mean([p[2] for p in P]), j, P, .76 + .28 * max(0, nn @ LIT), back))
    for z, j, P, b, back in sorted(Q, key=lambda q: q[0]):
        s = lambda p: np.array([n / 2 + p[0] * n * .46 / (1 - .22 * p[2]), n / 2 - p[1] * n * .46 / (1 - .22 * p[2])]); D = np.float32([s(p) for p in P]); src = np.float32([[0, 256 * j / K], [256, 256 * j / K], [256, 256 * (j + 1) / K], [0, 256 * (j + 1) / K]]); t = pg if not back else np.full_like(pg, .97) * C('#f6ead0'); H = cv2.getPerspectiveTransform(src, D); w = cv2.warpPerspective(t.astype(np.float32), H, (n, n), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = np.zeros((n, n), np.float32); cv2.fillPoly(m, [np.round(D * 16).astype(np.int32)], 1., cv2.LINE_AA, 4); im = im * (1 - m[..., None]) + np.clip(w * b, 0, 1) * m[..., None]; al = np.maximum(al, m)
    return small(im.astype(np.float32), al)
def flip(name, f): fr = [f(i) for i in range(16)]; put(name, book([q[0] for q in fr], 4), book([q[1] for q in fr], 4))
@tex
def paper_tumble(): flip('paper_tumble', tumble)
def crane(i):
    n = 512; im, al = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); a = TAU * i / 16; up = .55 + .85 * np.sin(a); by = -.05 * np.sin(a - .6); M = rot(0, .42) @ rot(1, -.55); s = lambda p: (lambda q: (n / 2 + q[0] * n * .285, n / 2 - (q[1] + by) * n * .285))(M @ np.array(p, float))
    L = []
    def add(P, c, bias=0): P = [np.array(p, float) for p in P]; k = np.cross(P[1] - P[0], P[2] - P[0]); k = k / max(1e-6, np.linalg.norm(k)); k = k if (M @ k)[2] > 0 else -k; L.append((np.mean([(M @ p)[2] for p in P]) + bias, P, np.clip(c * (.56 + .50 * max(0, k @ LIT)), 0, 1)))
    for m in (-1, 1): w1 = (.05, .30 + .55 * up, .95 * m); w2 = (-.35, .15 + 1.0 * up - .25 * np.cos(a), 1.75 * m); add([(.55, .1, 0), (-.5, .1, 0), w1], W_, .3 * m); add([(.55, .1, 0), w1, w2], W_ * .97, .3 * m); add([(-.5, .1, 0), w1, w2], RED * .5 + W_ * .5, .3 * m); add([(.6, 0, 0), (-.6, 0, 0), (0, -.42, .16 * m)], C('#efe6d2'))
    add([(.30, .16, .05), (.42, -.16, -.05), (1.35, .95, 0)], W_, .1); add([(1.35, .95, 0), (1.18, .78, 0), (1.72, .66, 0)], RED, .12); add([(-.28, .16, .05), (-.42, -.16, -.05), (-1.5, .85 - .1 * np.sin(a), 0)], C('#f4ecd8'), -.1)
    for z, P, c in sorted(L, key=lambda q: q[0]): tri(im, al, [s(p) for p in P], c); ln(im, al, [s(p) for p in P + [P[0]]], c * .72, 2, .5)
    return small(im, al)
@tex
def paper_crane(): flip('paper_crane', crane)
def scrap(i):
    n = 512; r = rng(400 + i); im, al = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); c = [W_, W_ * .96, C('#ea7c62'), GOLD][i % 4]; t = r.uniform(0, TAU)
    if i % 2: k = 5; P = [np.array([(j / k - .5) * 1.5, .16 * (-1) ** j]) for j in range(k + 1)]; R_ = rot(2, t)[:2, :2]; [tri(im, al, [n / 2 + n * .30 * (R_ @ q) for q in (P[j] - [0, .2], P[j + 1] - [0, .2], P[j + 1] + [0, .2], P[j] + [0, .2])], c * (1. if j % 2 else .74)) for j in range(k)]   # a strip in zigzag
    else: k = 13; p = np.array([[np.cos(t + a) * q, np.sin(t + a) * q * .8] for a, q in zip(np.linspace(0, TAU, k)[:-1], r.uniform(.5, 1., k - 1))]) * n * .32 + n / 2; tri(im, al, p, c * .92); d = np.array([np.cos(t), np.sin(t)]); h = [q for q in p if (q - n / 2) @ d > -8]; tri(im, al, h, c * .72) if len(h) > 2 else None; ln(im, al, list(p) + [p[0]], [1, 1, 1], 4, .8)
    return small(im, al)
@tex
def paper_scrap(): flip('paper_scrap', scrap)
@tex
def paper_star():
    n = 2048; im, al = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); r = rng(31)
    for l, (k, R0, c) in enumerate(((13, .47, W_), (11, .36, C('#f6b8a0')), (9, .27, W_), (9, .17, C('#ffe2a0')))):
        o = r.uniform(0, TAU)
        for j in range(k): a = o + TAU * (j + r.uniform(-.2, .2)) / k; q = R0 * r.uniform(.72, 1.05); w = TAU / k * .42; p = lambda a, q: (n / 2 + n * q * np.cos(a), n / 2 + n * q * np.sin(a)); tip, L, M, Rr = p(a, q), p(a - w, q * .42), p(a, q * .30), p(a + w, q * .42); tri(im, al, [(n / 2, n / 2), L, tip], c * .98); tri(im, al, [(n / 2, n / 2), tip, Rr], c * .76)
    put('paper_star', *small(im, al))
@tex
def paper_floor():
    n = 1024; x, y = xy(n); r = rng(12); h = np.zeros((n, n)); a = np.arctan2(y, x); q = np.hypot(x, y); aa = np.sort(r.uniform(0, TAU, 17)); d = np.stack([np.abs((a - k + np.pi) % TAU - np.pi) for k in aa]); m = np.sort(d, 0); lines = np.exp(-(m[0] * (q + .08) / .012) ** 2); side = np.sign(((a - aa[np.argmin(d, 0)] + np.pi) % TAU) - np.pi); im = np.where(side[..., None] > 0, C('#ffffff'), C('#5a4a3c')); fall = np.exp(-(m[0] * (q + .06) / .075)); al = .42 * fall
    for k in (.30, .52, .74): z = q * (1 + .16 * np.sin(a * 7 + k * 9) + .07 * np.sin(a * 13)); e = np.exp(-((z - k) / .010) ** 2) * st(.2, .5, fbm(n, 6, int(k * 100))); im = np.where((e > al)[..., None], C('#fff6e4'), im); al = np.maximum(al, .7 * e)
    im = np.where((lines > .45)[..., None], C('#fffaf0'), im); al = np.maximum(al, .85 * lines) * (1 - st(.62, 1., q + .12 * np.sin(a * 9))) * st(0, .06, q); put('paper_floor', im.astype(np.float32), al.astype(np.float32))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
