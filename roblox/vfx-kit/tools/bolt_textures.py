#!/usr/bin/env python3
"""bolt_textures.py <out folder> [name ...]: pictures for Bolts.luau (sky, arc, black), painted in colour (use Color = white) unless it says grey. The way of a beam runs from top (attachment 0) to bottom.
  sky_leader_lo/_up, sky_main_lo/_up, sky_again_lo, sky_beads_lo   ONE flash in its true order: feeler with all its branches, the strike on the same way, a weaker strike, the channel that falls into beads. lo = lowest 16 x 16 studs, up = 32 x 32 studs above it
  fern_scorch     grey: burnt fern (Lichtenberg figure) that lightning leaves in the grass
  arc_a .. arc_d  256 x 1024: four shapes of one current between two points | plasma_4x4   ball of current in a hand, a loop
  thorn_a .. _c   512 x 1536: black lightning that stands like a thorn, red-hot rim | thorn_vein_a .. _c   grey: light in its cracks | thorn_bits   4 x 4 different splinters (still)
  rift_floor      512 x 2048: the same black lightning flat on the floor | rift_vein   grey: its light"""
import sys, os, numpy as np
from wonder_textures import A, st, fbm, rng, xy, put, small, look, ramp, over, C, TAU, book
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
from PIL import Image, ImageDraw
_put = put
def put(name, rgb, a):  # a beam repeats its picture: a foot that is cut off at the lower edge showed as a hair line at the upper edge
    if name.startswith(('thorn_', 'rift')) and name != 'thorn_bits': a = a.copy(); a[:3] = 0; a[-3:] = 0
    _put(name, rgb, a)
F = {}
def tex(f): F[f.__name__] = f; return f

# ---------- a flash as lines: every run is short, bends to the other side than the one before, forks go down and get thinner
def walk(r, p, ang, ln, w, lo=.45, hi=1.5, bend=(.16, .62), to=None, thin=1.4):  # points (x, y down), width at every point. to = x of the end: the whole way is led there softly, its corners stay
    P, W, side, L = [np.array(p, float)], [w], r.choice([-1, 1]), 0.
    while L < ln:
        s = min(r.uniform(lo, hi) * (1 if r.random() < .72 else .45), ln - L + 1e-3); k = L / ln; a = ang + side * r.uniform(*bend); side = -side if r.random() < .88 else side; L += s; P.append(P[-1] + s * np.array([np.sin(a), np.cos(a)])); W.append(w * (1 - .97 * min(1, L / ln) ** thin if to is None else 1.) * r.uniform(.72, 1.22))
    P = np.array(P)
    if to is not None: k = (P[:, 1] - P[0, 1]) / np.ptp(P[:, 1]); P[:, 0] += (to - P[-1, 0]) * k ** 1.5
    return P, np.array(W)
def tree(seed, H=48., w=.27, x0=-5.):
    r = rng(seed); main = walk(r, (x0, 0), 0, H, w, .5, 1.7, (.18, .70), to=0.); main[0][:, 1] *= H / main[0][-1, 1]; o = [(0, *main)]
    def fork(P, W, lev, n, L):
        side = r.choice([-1, 1])
        for i in np.sort(r.choice(np.arange(1, len(P) - 2), min(n, len(P) - 3), replace=False)):
            d = P[i] - P[i - 1]; base = np.arctan2(d[0], d[1]); side = -side; q = walk(r, P[i], base * .25 + side * r.uniform(.42, .95), L * r.uniform(.35, 1.2), W[i] * r.uniform(.40, .66), .35 / lev ** .4, 1.15 / lev ** .4); o.append((lev, *q)); lev < 3 and len(q[0]) > 5 and fork(q[0], q[1], lev + 1, 3 if lev == 1 else 2, L * .42)
    fork(*main, 1, 15, 8.); return o
def draw(im, runs, s, off, k=1., spike=1., grow=0.):  # polygons: a corner shoots a little over like a splinter
    d = ImageDraw.Draw(im)
    for lev, P, W in runs:
        X = (P - off) * s; w = np.maximum(W * s * k + grow, .01); t = np.gradient(X, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6; n = np.stack([-t[:, 1], t[:, 0]], 1)
        for i in range(len(X) - 1):
            if max(w[i], w[i + 1]) < .35: continue
            d.polygon([tuple(v) for v in (X[i] + n[i] * w[i], X[i + 1] + n[i + 1] * w[i + 1], X[i + 1] - n[i + 1] * w[i + 1], X[i] - n[i] * w[i])], fill=255); e = X[i + 1] - X[i]; e = e / (np.linalg.norm(e) + 1e-6); m = np.array([-e[1], e[0]]); q = w[i + 1] * 2.6 * spike
            if spike and i % 2 == 0: d.polygon([tuple(v) for v in (X[i + 1] + m * w[i + 1] * .8, X[i + 1] + e * q, X[i + 1] - m * w[i + 1] * .8)], fill=255)
    return im
TREE = {}
def flash(kind, up):
    if 0 not in TREE: TREE[0] = tree(2211)
    n = 2048; size = 32. if up else 16.; s = n / size; off = np.array([-size / 2, 0. if up else 32.]); runs = TREE[0]; g = lambda rr, k, sp=1., grow=0.: np.asarray(draw(Image.new('L', (n, n)), rr, s, off, k, sp, grow), np.float32) / 255
    f = fbm(512, 2212, 5, 4); x, y = xy(n); v = (y + 1) / 2
    if kind == 'leader': body, core = g(runs, .42, .6, .6), g(runs, .18, 0, .3); hal, H2 = gf(body, .10 * s) * 2.0, gf(body, .42 * s) * 2.0; a = np.clip(np.maximum(gf(body, 1.1), .62 * np.clip(hal, 0, 1) + .30 * np.clip(H2, 0, 1)), 0, 1); c = ramp(np.clip(gf(core, 1.2) * 1.2 + .45 * gf(body, 1.) + .25 * hal, 0, 1), (0, '#5a35c8'), (.35, '#8f6cf0'), (.7, '#d8c8ff'), (1, '#ffffff'))
    elif kind in ('main', 'again'):
        big = kind == 'main'; rr = [(l, P, W * (1.0 if l == 0 else .62 if l == 1 else .5)) for l, P, W in runs if big or l == 0]; m0 = [q for q in rr if q[0] == 0]; k = 1. if big else .40; body, core, hot = g(rr, 1.0 * k, 1.), g(rr, .60 * k, .8), g(m0, 1.7 * k, 1.2); w_ = g(m0, 2.6 * k, 1.5) if big else hot
        h1, h2, h3 = gf(body, .09 * s), gf(hot, .30 * s), gf(w_, 1.0 * s); a = np.clip(np.maximum.reduce([gf(body, .9), .95 * np.clip(h1 * 1.8, 0, 1), .62 * np.clip(h2 * 1.7, 0, 1), .44 * np.clip(h3 * 2.2, 0, 1)]), 0, 1); q = np.clip(gf(core, 1.0) * .62 + .30 * gf(body, .9) + .34 * np.clip(h1 * 1.6, 0, 1) + .10 * np.clip(h2 * 1.4, 0, 1), 0, 1)
        c = ramp(q, (0, '#7a2fd0'), (.10, '#c24a6a'), (.24, '#ff8a1e'), (.44, '#ffc02e'), (.68, '#ffee9a'), (.88, '#fffbe8'), (1, '#ffffff')) if big else ramp(q, (0, '#6a3ad8'), (.25, '#b48af8'), (.55, '#ffe0a0'), (1, '#ffffff'))
    else:  # beads: the hot channel pinches off
        r = rng(2213); P = runs[0][1]; seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); L = seg[-1] - 18
        while L < seg[-1]:
            l = r.uniform(.14, .55); u = np.linspace(L, min(L + l, seg[-1]), 7); X = (np.stack([np.interp(u, seg, P[:, 0]), np.interp(u, seg, P[:, 1])], 1) - off) * s; w = .15 * r.uniform(.5, 1.1) * np.sin(np.pi * np.linspace(.04, .96, 7)) ** .7 * s
            for i in range(6): d.line([tuple(X[i]), tuple(X[i + 1])], fill=255, width=max(1, int(w[i] + w[i + 1])))
            L += l + r.uniform(.10, .34)
        body = np.asarray(im, np.float32) / 255; h1, h2 = gf(body, .10 * s), gf(body, .4 * s); a = np.clip(np.maximum.reduce([gf(body, 1.4), .8 * np.clip(h1 * 1.7, 0, 1), .4 * np.clip(h2 * 1.8, 0, 1)]), 0, 1); c = ramp(np.clip(gf(body, 3) * .8 + .35 * h1, 0, 1), (0, '#8a1f6a'), (.25, '#e0401a'), (.55, '#ff9a2a'), (.85, '#fff0b0'), (1, '#ffffff'))
    a = a * st(1, .97, np.abs(x)) * (1 if not up else st(0, .10, v)) * (1 if up else 1 - st(.80, .97, v) * st(.045, .10, np.abs(x))); a = np.where(a < .012, 0, a); return small(c.astype(np.float32), a)
for k, ups in (('leader', (0, 1)), ('main', (0, 1)), ('again', (0,)), ('beads', (0,))):
    for u in ups: F[f'sky_{k}_{"up" if u else "lo"}'] = (lambda k=k, u=u: put(f'sky_{k}_{"up" if u else "lo"}', *flash(k, u)))

@tex
def fern_scorch():  # runs away from the middle, forks at every step, thinner and thinner: the pattern of a real strike in grass and on skin
    n = 2048; im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); r = rng(2221); c = n / 2
    def go(p, a, L, w, lev):
        m = max(3, int(L / (n * .012))); st_ = L / m; s = 1
        for i in range(m):
            a += r.normal(0, .17); q = p + st_ * np.array([np.cos(a), np.sin(a)]); k = 1 - i / m; d.line([tuple(p), tuple(q)], fill=255, width=max(1, int(round(w * (.25 + .75 * k))))); w * k > 3 and d.ellipse([q[0] - w * k * .45, q[1] - w * k * .45, q[0] + w * k * .45, q[1] + w * k * .45], fill=255); p = q
            if lev < 4 and i > 0 and r.random() < (.62 if lev < 3 else .5): s = -s; go(p, a + s * r.uniform(.45, .95), L * k * r.uniform(.22, .52), w * (.3 + .4 * k) * .62, lev + 1)
    for i in range(11): a = TAU * (i + r.uniform(-.28, .28)) / 11; go(np.array([c, c]) + 26 * np.array([np.cos(a), np.sin(a)]), a, n * r.uniform(.30, .46), 23 * r.uniform(.7, 1.2), 1)
    b = np.asarray(im, np.float32) / 255; x, y = xy(n); R = np.hypot(x, y); f = fbm(n, 2222, 7, 5); a = np.clip(np.maximum(gf(b, 1.2), .55 * np.clip(gf(b, 9) * 1.6, 0, 1)), 0, 1); a = np.maximum(a, st(.17, .05, R + .035 * f)); a = a * st(.98, .86, R); put('fern_scorch', *small(np.ones((n, n, 3), np.float32), a))

# ---------- current
CY = ((0, '#1238c8'), (.20, '#1f7cf0'), (.45, '#3fd8f4'), (.70, '#b4fff4'), (.88, '#f2fffc'), (1, '#ffffff'))
def current(seed):   # one thick cord that wanders in loops, thin threads that leave it and come back, sparks at the corners
    n, m = 512, 2048; r = rng(seed); im, co = Image.new('L', (n * 2, m * 2)), Image.new('L', (n * 2, m * 2)); runs = []; K = 58
    def cord(amp, w, big, v0=0., v1=1., x0=0., x1=0.):
        v = np.sort(np.r_[v0, v1, r.uniform(v0, v1, int(K * (v1 - v0)))]); k = (v - v0) / (v1 - v0); env = np.sin(np.pi * np.clip(k, 0, 1)) ** .55; slow = sum(r.uniform(-1, 1) * np.sin(np.pi * j * k + r.uniform(0, 6)) / j for j in range(1, 4)); z = r.uniform(-1, 1, len(v)) * (np.arange(len(v)) % 2 * 2 - 1); x = x0 + (x1 - x0) * k + env * (amp * slow + big * z); return np.stack([(x * .5 + .5) * n * 2, v * m * 2], 1), np.full(len(v), w) * r.uniform(.6, 1.25, len(v)) * (.45 + .55 * env)
    M, w = cord(.34, 17, .17); runs.append((0, M, w)); xs = lambda v: float(np.interp(v * m * 2, M[:, 1], M[:, 0]) / n - 1)
    for i in range(5): a = r.uniform(.03, .7); b = min(.98, a + r.uniform(.14, .42)); runs.append((1, *cord(.46, 5.2, .16, a, b, xs(a), xs(b))))
    for i in range(18): j = int(r.integers(3, len(M) - 3)); q = walk(r, M[j], r.choice([-1, 1]) * r.uniform(.7, 1.6), r.uniform(70, 260), w[j] * .42, 14, 46); runs.append((2, *q))
    draw(im, runs, 1., np.zeros(2), 1., 1.); draw(co, runs, 1., np.zeros(2), .5, .7); d2 = lambda i: np.asarray(i.resize((n, m), Image.BOX), np.float32) / 255; b, c = d2(im), d2(co); h1, h2 = gf(b, 5), gf(b, 20); a = np.clip(np.maximum.reduce([b, .85 * np.clip(h1 * 1.7, 0, 1), .42 * np.clip(h2 * 2.2, 0, 1)]), 0, 1); x, y = xy(n, m); q = np.clip(.62 * c + .32 * b + .34 * np.clip(h1 * 1.5, 0, 1), 0, 1); return small(ramp(q, *CY).astype(np.float32), a * st(1, .86, np.abs(x)))
for i, l in enumerate('abcd'): F[f'arc_{l}'] = (lambda i=i, l=l: put(f'arc_{l}', *current(2231 + i)))
@tex
def plasma_4x4():  # a glass-clear ball full of current: threads run from the middle to the skin and crawl along it
    n = 512; x, y = xy(n); R = np.hypot(x, y); r = rng(2241); N = [fbm(n, 2242 + i, 3 + i, 4, z=2.2, depth=16) for i in range(3)]; fr = []; th = r.uniform(0, TAU, 11); sp = r.uniform(-1, 1, 11)
    for i in range(16):
        im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); p = i / 16
        for j in range(11):
            g = rng(2300 + j * 7 + (i + j) // 2 % 8 * 31); a = th[j] + sp[j] * np.sin(TAU * p + j) * .9; q = np.linspace(.06, .80, 9); w = a + np.r_[0, g.uniform(-.34, .34, 7), 0] * np.linspace(1, .5, 9); X = np.stack([(q * np.cos(w) * .5 + .5) * n, (q * np.sin(w) * .5 + .5) * n], 1); d.line([tuple(v) for v in X], fill=255, width=4 if j % 3 else 7)
            e = X[-1]; b = a; s = g.choice([-1, 1]); Y = [tuple(e)]; [Y.append(((.80 * np.cos(b + s * .13 * k + g.uniform(-.03, .03)) * .5 + .5) * n, (.80 * np.sin(b + s * .13 * k) * .5 + .5) * n)) for k in range(1, int(g.integers(3, 7)))]; d.line(Y, fill=255, width=4)
        b = np.asarray(im, np.float32) / 255; h = gf(b, 6); skin = np.exp(-((R - .80 - .015 * N[0][i]) / .028) ** 2) * (.45 + .35 * N[1][i]); core = st(.40, .06, R + .05 * N[2][i]); ball = .20 * st(.82, .3, R); q = np.clip(gf(b, .8) * .85 + .5 * h + core + .55 * np.clip(skin, 0, 1) + ball, 0, 1); a = np.clip(np.maximum.reduce([gf(b, .8), .8 * h * 1.5, core, np.clip(skin, 0, 1), ball * 1.6, .34 * st(.98, .74, R) * st(.6, .8, R)]), 0, 1) * st(.99, .92, R); fr.append(small(ramp(q, *CY).astype(np.float32), a))
    put('plasma_4x4', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))

# ---------- black lightning
def black(im_shape, runs, seed, s, halo=1., sp=1.15):  # from the outside to the inside: red air, hairline of white heat, red-hot rim, black glass with flat faces and glowing cracks
    m, n = im_shape; im = Image.new('L', (n, m)); draw(im, runs, 1., np.zeros(2), 1., sp); b = np.asarray(im) > 127; di, do = edt(b), edt(~b); f = look(fbm(512, seed + 5, 4, 4), *[q * .5 for q in xy(n, m)]); x, y = xy(n, m); g = rng(seed + 9)
    pts = np.stack([g.uniform(0, n, 260), g.uniform(0, m, 260)], 1); from_ = np.zeros((m, n), np.int32); best = np.full((m, n), 1e9, np.float32); sec = best.copy(); Y, X = np.mgrid[0:m, 0:n].astype(np.float32)   # flat faces = cells, long along the thorn
    for i, (px, py) in enumerate(pts):
        d = np.hypot((X - px) * 1.9, (Y - py) * .62); c = d < best; sec = np.where(c, best, np.minimum(sec, d)); from_ = np.where(c, i, from_); best = np.where(c, d, best)
    tone = g.uniform(0, 1, 260)[from_]; line = np.exp(-((sec - best) / (2.6 * s)) ** 2); face = ramp(np.clip(.55 * tone + .16 * f + .10, 0, 1), (0, '#040308'), (.4, '#0d0a16'), (.75, '#1e1830'), (1, '#3a2f55')); rim = np.exp(-((di - 1.5 * s) / (3.4 * s)) ** 2) * b; c = face * (1 - rim[..., None]) + ramp(np.clip(rim, 0, 1), (0, '#4a0212'), (.5, '#d8102c'), (1, '#ff4a3c')) * rim[..., None]
    hair = np.exp(-((do - 1.2 * s) / (1.7 * s)) ** 2) * ~b; glow = np.exp(-do / (13. * s)) * ~b * halo; c = np.where(b[..., None], c, ramp(np.clip(np.maximum(hair, glow * .5), 0, 1), (0, '#c00820'), (.45, '#f01a2c'), (.8, '#ff9a80'), (1, '#fff0ea'))); a = np.where(b, 1., np.clip(np.maximum(hair, .50 * glow), 0, 1)); vein = np.where(b, np.clip(line * st(1.5 * s, 6 * s, di) * (.35 + .65 * (tone > .35)) + .85 * rim, 0, 1), .7 * glow); return small(c.astype(np.float32), a.astype(np.float32)), small(np.ones((m, n, 3), np.float32), np.clip(vein + .45 * np.clip(gf(vein, 5 * s) * 1.4, 0, 1), 0, 1).astype(np.float32))
TH = {}
def thorn(i):  # stands on a broad foot, climbs in hard bends; every bend throws one long curved spike upwards
    if i in TH: return TH[i]
    n, m = 1024, 3072; r = rng(2251 + i * 3); H = 2930.; y = [m + 60.]; x = [n / 2 + r.uniform(-30, 30)]; w = [235.]; side = r.choice([-1, 1]); k = 0.
    while y[-1] > m - H + 40: st_ = r.uniform(230, 500) * (1.15 - .45 * k); a = side * r.uniform(.24, .60) * (1 - .45 * k); side = -side; y.append(max(m - H, y[-1] - st_ * np.cos(a))); x.append(np.clip(x[-1] + st_ * np.sin(a) + (n / 2 - x[-1]) * .22, 270, n - 270)); k = (m - y[-1]) / H; w.append(250 * (1 - k) ** .72 * r.uniform(.85, 1.1) + 1)
    P = np.stack([x, y], 1); w[-1] = 1.; runs = [(0, P, np.array(w) * .52)]
    def spike(p, a, L, w0, s): u = np.linspace(0, 1, 6); an = a * (1 - .75 * u); q = np.cumsum(np.r_[[[0, 0]], (L / 5 * np.stack([s * np.sin(an), -np.cos(an)], 1))[1:]], 0) + p; q[:, 0] = np.clip(q[:, 0], 26, n - 26); runs.append((1, q, w0 * (1 - u) ** .8 + .2))
    for j in range(1, len(P) - 1):
        d = P[j] - P[j - 1]; s = np.sign(d[0]) or 1
        if j == len(P) - 2: break
        L = max(620 - 85 * j, 170) * r.uniform(.75, 1.1); spike(P[j], r.uniform(.9, 1.25), L, w[j] * .46, s); j % 2 == 1 and spike((P[j] + P[j - 1]) / 2, r.uniform(.8, 1.1), L * .45, w[j] * .30, -s)
    for s in (-1, 1):  # claws at the foot
        for q in range(4): spike(np.array([n / 2 + s * (70 + 92 * q), m + 40.]), r.uniform(.1, .35) + .05 * q, r.uniform(330, 640) * (1 - .17 * q), 66 - 8 * q, s)
    TH[i] = black((m, n), runs, 2260 + i * 11, 2.4, sp=0.); return TH[i]
for i, l in enumerate('abc'): F[f'thorn_{l}'] = (lambda i=i, l=l: put(f'thorn_{l}', *thorn(i)[0])); F[f'thorn_vein_{l}'] = (lambda i=i, l=l: put(f'thorn_vein_{l}', *thorn(i)[1]))
def rift():  # runs from the hand (top) to the target (bottom)
    if 'r' in TH: return TH['r']
    n, m = 1024, 4096; r = rng(2291); M = walk(r, (n / 2, -40), 0, m + 60, 40, 120, 330, (.30, .85), to=n / 2); M[0][:, 0] = n / 2 + (M[0][:, 0] - n / 2) * .8; M[0][:, 1] = (M[0][:, 1] + 40) * (m + 120) / np.ptp(M[0][:, 1]) - 40; runs = [(0, M[0], M[1] * (.55 + .6 * np.sin(np.pi * np.linspace(.08, .92, len(M[1])))))]
    for j in range(1, len(M[0]) - 1):
        for q in range(2): s = r.choice([-1, 1]); b = walk(r, M[0][j], s * r.uniform(.6, 1.3), r.uniform(160, 460), M[1][j] * .5, 45, 120); runs.append((1, *b)); len(b[0]) > 3 and runs.append((2, *walk(r, b[0][2], s * r.uniform(.1, .6), r.uniform(80, 200), b[1][2] * .6, 30, 70)))
    TH['r'] = black((m, n), runs, 2295, 1.9, .9); return TH['r']
F['rift_floor'] = lambda: put('rift_floor', *(lambda c, a: (c, a * st(0, .02, (xy(512, 2048)[1] + 1) / 2) * st(1, .97, (xy(512, 2048)[1] + 1) / 2) * st(1, .9, np.abs(xy(512, 2048)[0]))))(*rift()[0])); F['rift_vein'] = lambda: put('rift_vein', *(lambda c, a: (c, a * st(1, .9, np.abs(xy(512, 2048)[0]))))(*rift()[1]))
@tex
def thorn_bits():
    fr = []
    for i in range(16):
        r = rng(2301 + i); n = 512; k = r.integers(3, 6); a = np.sort(r.uniform(0, TAU, k)); ln = r.uniform(.5, .95); X = np.stack([np.cos(a) * r.uniform(.10, .26, k), np.sin(a) * ln * r.uniform(.6, 1, k)], 1); t = r.uniform(-.5, .5); X = X @ np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]); im = Image.new('L', (n, n)); ImageDraw.Draw(im).polygon([tuple(v) for v in (X * .48 + .5) * n], fill=255); b = np.asarray(im) > 127; di, do = edt(b), edt(~b); x, y = xy(n); rim = np.exp(-((di - 2) / 7) ** 2) * b; fa = ramp(np.clip(.3 + .9 * (x * .7 - y * .3) + .2 * (x > .03 * i - .2), 0, 1), (0, '#06040a'), (.6, '#171224'), (1, '#4a3d68')); c = fa * (1 - rim[..., None]) + C('#e8182c') * rim[..., None]; gl = np.exp(-do / 14) * ~b; c = np.where(b[..., None], c, C('#ff2a34')); fr.append(small(c.astype(np.float32), np.where(b, 1., .5 * gl).astype(np.float32) * st(1, .92, np.maximum(np.abs(x), np.abs(y)))))
    put('thorn_bits', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
