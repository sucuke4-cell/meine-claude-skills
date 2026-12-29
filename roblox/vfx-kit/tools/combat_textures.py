#!/usr/bin/env python3
"""combat_textures.py <out folder> [name ...]: our own pictures for fights (slashes, impacts, shock rings, cartoon smoke, flames, rocks), drawn from numbers, seed 1229.
Works like aura_textures.py (same helpers). White shape, softness in the alpha, empty border. Black or grey inside: *_ink, *_toon, crack_web, ink_burst, flip_rockspin."""
import sys, math, numpy as np
import aura_textures as A
from aura_textures import xy, st, rng, fbm, book, edge, save, down, SS
from scipy.ndimage import map_coordinates, gaussian_filter
F = {}; TAU = 2 * math.pi
def tex(f): F[f.__name__] = f; return f
def pol(n): x, y = xy(n); return x, y, np.hypot(x, y), np.arctan2(y, x)
def PN(s, cells, octv=4, gain=.5):   # noise round a circle: N(angle, r * k + shift)
    m = fbm(512, s, cells, octv, gain); return lambda t, r: map_coordinates(m, [(r * 512) % 512, (t / TAU * 512) % 512], order=1, mode='grid-wrap')
def saw(s, n, lo=.2):   # jagged line round the circle: n teeth, uneven height and width, wraps
    R = rng(s); a = np.sort(np.arange(n) + R.uniform(-.32, .32, n)) / n * TAU; h = R.uniform(lo, 1, n); m = (a + np.roll(a, -1) + np.where(np.arange(n) == n - 1, TAU, 0)) / 2; X = np.r_[a, m]; Y = np.r_[h, np.zeros(n)]; o = np.argsort(X); X, Y = X[o], Y[o]; X = np.r_[X - TAU, X, X + TAU]; Y = np.r_[Y, Y, Y]; return lambda t: np.interp(t % TAU, X, Y)
grow = lambda k, a=.35, p=2.6: 1 - (1 - np.clip(k / a, 0, 1)) ** p
def kite(x, y, a, r0, r1, w, bend=0):   # splinter that points outward: 1 inside, soft rim
    c, s = math.cos(a), math.sin(a); u = (x * c + y * s - r0) / (r1 - r0); v = -x * s + y * c - bend * (u - .3) ** 2; q = np.where(u < .3, u / .3, (1 - u) / .7); return st(0, .22, q - np.abs(v) / w) * (u > 0) * (u < 1)
# ---------- rings
@tex
def ring_wind(): x, y, r, t = pol(512); N = PN(1, 5); M = PN(2, 3, 2); d = r - .70 - .035 * M(t, 0 * r); a = np.exp(-(np.abs(d) / .13) ** 1.6) * np.clip(.42 + .34 * N(t * 1, r * .9 + .06 * M(t, r)), 0, 1.2) * (.62 + .38 * M(t + 1, r * 0)).clip(.15, 1.3); save('ring_wind', a * st(.99, .9, r))
def spikes(nm, s, r0, out, inn, n, clump, soft): x, y, r, t = pol(512); S, S2, C = saw(s, n), saw(s + 50, n * 2, .1), PN(s + 9, 5, 2); h = (S(t) ** 1.7 * .8 + S2(t) ** 2 * .3) * (1 - clump + clump * (C(t, r * 0) * .55 + .5).clip(0, 1.4)); a = np.where(r > r0, np.clip(1 - (r - r0) / (out * h + .012), 0, 1) ** soft, np.clip(1 - (r0 - r) / (inn * h + .03), 0, 1) ** soft); save(nm, a * st(.985, .93, r))
@tex
def ring_spikes(): spikes('ring_spikes', 10, .55, .42, .16, 34, .35, 1.1)
@tex
def ring_spikes_in(): spikes('ring_spikes_in', 14, .88, .05, .40, 60, .4, 1.5)
@tex
def ring_spikes_clump(): spikes('ring_spikes_clump', 18, .40, .55, .10, 26, .95, .9)
def crescent(nm, r0, w, p, base, nois, s): x, y, r, t = pol(512); N = PN(s, 6, 3); k = ((.5 - .5 * np.cos(t)) ** p) * (1 - base) + base; W = w * k * (1 + nois * N(t, r * 0)).clip(.05, 2); a = st(r0 + .008, r0 - .006, r) * np.clip(1 - (r0 - r) / (W + .004), 0, 1) ** 1.3 * (k ** .55); save(nm, a)
@tex
def ring_moon(): crescent('ring_moon', .93, .30, 2.2, .03, .25, 21)
@tex
def ring_thinmoon(): crescent('ring_thinmoon', .93, .075, 1.1, .12, .5, 22)
@tex
def ring_arcs(): x, y, r, t = pol(512); N = PN(23, 11, 3); q = .75 * np.sin(4 * t + 1) + .6 * np.sin(7 * t + 2.2) + .5 * np.sin(11 * t) + .25 * N(t + 1, r * .3); a = np.exp(-((r - .84 - .014 * N(t + 2, r * 0)) / (.005 + .024 * np.clip(q + .2, 0, 1.6))) ** 2) * st(-.3, .5, q); save('ring_arcs', a)
@tex
def ring_bubble(): x, y, r, t = pol(512); N = PN(24, 3, 3); a = st(.945, .925, r) * (np.clip(1 - (.93 - r) / .055, 0, 1) ** 1.2 + .42 * np.clip(1 - (.93 - r) / .42, 0, 1) ** 2.2) * (.72 + .22 * N(t, r * .5)); save('ring_bubble', a)
@tex
def ring_jag(): x, y, r, t = pol(512); a = st(.0, .012, r - (.70 + .05 * saw(25, 38)(t))) * st(0, .012, (.77 + .16 * saw(26, 30)(t)) - r); save('ring_jag', a)
@tex
def ring_flare(): x, y, r, t = pol(512); N = PN(27, 9, 3); a = np.exp(-((r - .80) / .022) ** 2) + .55 * np.clip(1 - np.abs(r - .78) / .30, 0, 1) ** 1.8 * (.55 + .4 * N(t, r * .12)).clip(0) + sum(kite(x, y, b, .55, .985, .035) * .9 for b in (.4, 1.9, 2.7, 4.3, 5.4)); save('ring_flare', a * st(1, .93, r))
@tex
def swoosh2():
    x, y, r, t = pol(512); N = PN(28, 5, 3); a = 0
    for b, z in ((.3, 1), (3.5, .82)): u = ((t - b) % TAU) / 2.5; c = .64 + .16 * u; w = .20 * z * np.clip(1 - u, 0, 1) ** 1.1 * st(0, .12, u); a = np.maximum(a, np.clip(1 - np.abs(r - c) / (w + 1e-3), 0, 1) ** .9 * (u < 1) * (.75 + .35 * N(t * 1, r * 1.1)))
    save('swoosh2', a)
@tex
def swirl_arms():
    x, y, r, t = pol(512); a = 0
    for i in range(7): b = i * TAU / 7 * 1.03; L = (1.9, 1.2, 1.6)[i % 3]; u = ((t - b) % TAU) / L; c = (.86, .72, .60)[i % 3] - .20 * u; w = (.075, .05, .06)[i % 3] * np.clip(1 - u, 0, 1) ** .8 * np.clip(u / .22, 0, 1) ** .5; a = np.maximum(a, st(1.05, .75, np.abs(r - c) / (w + 1e-4)) * (u < 1))
    save('swirl_arms', a)
# ---------- bursts, specks, stars
def shards(nm, s, cnt, l0, l1, w, soft=1): x, y = xy(512); R = rng(s); a = 0; g = np.arange(5) / 5 * TAU + R.uniform(-.35, .35, 5); [a := np.maximum(a, kite(x, y, g[i % 5] + R.normal(0, .22), (q := R.uniform(*l0)), min(.95, q + R.uniform(*l1)), R.uniform(*w), R.normal(0, .06)) * R.uniform(.7, 1)) for i in range(cnt)]; save(nm, gaussian_filter(a, soft))
@tex
def burst_shards(): shards('burst_shards', 31, 24, (.32, .62), (.12, .42), (.015, .06))
@tex
def burst_shards_few(): shards('burst_shards_few', 34, 9, (.36, .55), (.2, .42), (.03, .085), .6)
@tex
def burst_splinters(): shards('burst_splinters', 37, 60, (.10, .75), (.05, .3), (.006, .022), .5)
@tex
def specks():
    x, y = xy(512); R = rng(38); a = 0
    for _ in range(110): b, q, w = R.uniform(0, TAU), .9 * R.uniform(.05, 1) ** .6, R.uniform(.004, .018) ; a = np.maximum(a, st(1.2, .7, np.hypot(x - q * math.cos(b), (y - q * math.sin(b)) * R.uniform(.7, 1.3)) / w) * R.uniform(.4, 1))
    save('specks', a)
def spiky(nm, s, n, lo, w): x, y, r, t = pol(512); S = saw(s, n, lo)(t); a = st(0, .03, w + (.95 - w) * S ** 2.2 - r); save(nm, a * .97 + .0)
@tex
def star_uneven(): spiky('star_uneven', 41, 11, .35, .16)
@tex
def star_many(): spiky('star_many', 43, 26, .25, .10)
@tex
def flash_torn():
    x, y = xy(512); R = rng(44); a = 0
    for _ in range(15): c = R.normal(0, .10); m = R.normal(0, .16); l = R.uniform(.35, .78) * (1 - abs(c) * 1.8); w = R.uniform(.015, .06); a = np.maximum(a, st(1.08, .8, np.abs(y - c) / (w * np.clip(1 - np.abs(x - m) / l, 0, 1) ** .7 + 1e-4)) * (np.abs(x - m) < l))
    save('flash_torn', a * edge(512))
@tex
def diamond(): x, y = xy(256); save('diamond', st(.92, .88, np.abs(x) + np.abs(y)))
@tex
def shard_poly():
    x, y = xy(256); P = [(-.12, -.86), (.52, -.10), (.20, .80), (-.56, .30)]; a = 9
    for (x1, y1), (x2, y2) in zip(P, P[1:] + P[:1]): a = np.minimum(a, ((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) / math.hypot(x2 - x1, y2 - y1))
    save('shard_poly', st(-.01, .02, a), .82 + .18 * st(-.2, .2, x + y * .4))
@tex
def cone_flare(): x, y = xy(512); N = fbm(512, 46, 5, 3); u = (x + .9) / 1.8; w = .06 + .55 * np.clip(u, 0, 1) ** .7; v = np.abs(y) / w; q = map_coordinates(N, [((y / w) * 60 + 256) % 512, (u * 90) % 512], order=1, mode='grid-wrap'); a = np.exp(-(v / .55) ** 2.2) * np.clip(1 - u, 0, 1) ** 1.1 * (.8 + .28 * q) * st(-.02, .06, u) * 1.25; save('cone_flare', a.T)   # tip up: with VelocityParallel it points where it flies
def vor(n, s, k):   # distance to the edge between cells
    x, y = xy(n); R = rng(s); P = R.uniform(-1, 1, (k, 2)); d = np.stack([np.hypot(x - a, y - b) for a, b in P]); d.sort(0); return x, y, d[1] - d[0]
@tex
def crack_web(): x, y, e = vor(512, 47, 46); r = np.hypot(x, y); N = fbm(512, 48, 6); w = .028 * st(.95, .1, r + .08 * N) + .003; a = st(1.3, .6, e / w) * st(.95, .5, r + .10 * N); g = np.exp(-(e / .06) ** 2) * st(.9, .2, r) * .35; save('crack_web', np.maximum(a, g), np.where(a > .3, 1, .55))
@tex
def ink_burst(): x, y, r, t = pol(512); S, Q = saw(49, 24, .2), saw(50, 9, .4); N = PN(51, 8, 4); b = st(0, .05, .16 + .72 * S(t) ** 2.4 * (.8 + .25 * N(t, r * .3)) - r); w = st(0, .025, .08 + .34 * Q(t) ** 2.2 - r); save('ink_burst', np.maximum(b * .96, w), w)
# ---------- strips (repeat left to right)
def strip(nm, s, mode):
    W, H = 1024, 256; y = (np.arange(H)[:, None] + .5) / H; X = np.arange(W) / W * TAU; S1, S2, S3 = saw(s, 21, .15), saw(s + 1, 47, .1), saw(s + 2, 9, .3); h = .52 * S1(X) + .22 * S2(X) + .26 * S3(X); g = .55 * S1(X + 1.3) + .3 * S2(X + 2.1) + .2 * S3(X + .5)
    if mode == 'flame': a = st(0, .16, .12 + .82 * h - y) * (1 - .45 * y) * st(0, .02, y); a = a[::-1] if False else a
    elif mode == 'wave': a = st(0, .10, .05 + .46 * h - np.maximum(0, .5 - y)) * st(0, .10, .05 + .46 * g - np.maximum(0, y - .5))
    else: c = (.5 + .5 * np.sin(X * 60 + 5 * S3(X))) ; a = np.clip(h * 1.25 - .12, 0, 1) ** 1.4 * st(0, .25, y) * st(1, .55 + 0 * y, y + .25 * (1 - h)) * (.55 + .45 * S2(X))
    save(nm, np.broadcast_to(a, (H, W))[::-1] if mode == 'flame' else np.broadcast_to(a, (H, W)))
@tex
def strip_flame(): strip('strip_flame', 53, 'flame')
@tex
def strip_wave(): strip('strip_wave', 57, 'wave')
@tex
def strip_curtain(): strip('strip_curtain', 61, 'curtain')
# ---------- slashes: 16 frames, head runs to frame 6, then the tail follows and it tears
def slash(nm, s, W, sp, coarse, ink=False, rim=.93, fray=.35, ts=.5):
    n = 256 * SS; x, y, r, t = pol(n); N = PN(s, coarse, 4, .55); M = PN(s + 1, 14, 3); fr = []; T0 = -math.pi / 2 - sp / 2
    for i in range(16):
        k = i / 15; h = grow(k + .10, .42, 2.2); q = np.clip((k - .30) / .7, 0, 1) ** 1.3 * .92; u = ((t - T0) % TAU) / sp; v = (u - q) / max(1e-3, h - q); ins = (v > 0) * (v < 1) * (u < 1); prof = np.where(v > .68, np.clip((1 - v) / .32, 0, 1) ** .55, np.clip(v / .68, 0, 1) ** 1.15); w = W * prof * (1 - .45 * st(.35, 1, k)); d = rim - r; nn = N(t * .5 + .1, d * 1.5 - .15 * k) * .5 + M(t * .5, d * 2.4) * .24
        inn = st(0, .03 + .10 * ts, w * (1 + fray * nn).clip(.1, 1.45) - d) * st(-.006, .008, d); er = st(-.10, .10, nn + 1.15 - 2.5 * st(.32, 1.0, k + .12 * (1 - v))); a = inn * ins * er * st(0, .02, w)
        if ink: e = np.maximum(st(.030, .012, d), .9 * st(.05, .015, np.abs(w * (1 + fray * nn).clip(.1, 1.45) - d - .01)) * .8); val = e * st(.0, .3, prof)
        else: val = np.clip(.80 + .25 * st(.4, 0, d / (w + 1e-3)) + .10 * nn, .6, 1); a = a * np.clip(.62 + .5 * st(.9, .1, d / (w + 1e-3)) + .12 * nn, 0, 1)
        a = a * edge(n); fr.append(np.dstack([down(val * a) / np.maximum(down(a), 1e-3), down(a)]))
    B = book(fr, 4); save(nm, B[..., 1], B[..., 0])
@tex
def flip_slashfat_4x4(): slash('flip_slashfat_4x4', 70, .46, 3.9, 9)
@tex
def flip_slashthin_4x4(): slash('flip_slashthin_4x4', 72, .11, 4.6, 7, fray=.2, ts=.15)
@tex
def flip_slashtorn_4x4(): slash('flip_slashtorn_4x4', 74, .36, 4.2, 15, fray=1.5, ts=.05, rim=.90)
@tex
def flip_slashink_4x4(): slash('flip_slashink_4x4', 76, .42, 3.6, 10, ink=True, fray=.5, ts=.05)
@tex
def flip_crescent_4x4():   # shape stands at once, opens and tears from inside
    n = 256 * SS; x, y, r, t = pol(n); N = PN(78, 9, 4); fr = []
    for i in range(16): k = i / 15; g = .72 + .22 * grow(k, .5); d = g - r; c = (.5 + .5 * np.sin(t)) ** 1.5; w = .52 * c * (1 - .55 * k); nn = N(t * .5 + .2, d * 1.3 + .1 * k); a = st(0, .06, w * (1 + .2 * nn) - d) * st(-.004, .008, d) * st(-.1, .1, nn * .5 + 1.05 - 2.2 * st(.25, 1, k)) * st(0, .12, k + .06) * (.7 + .3 * st(1, .2, d / (w + .01))); fr.append(down(a * edge(n)))
    save('flip_crescent_4x4', book(fr, 4))
# ---------- impacts
def impact(nm, s, n0, r1, hol, bits, ring, grey=0):   # star or ring with teeth, opens from the middle, flies apart
    n = 256 * SS; x, y, r, t = pol(n); S, S2, H, C = saw(s, n0, .25), saw(s + 1, n0 * 2 + 3, .1), saw(s + 2, 12, .2), PN(s + 3, 7, 3); R = rng(s + 5); B = [(R.uniform(0, TAU), R.uniform(.45, .8), R.uniform(.10, .3), R.uniform(.012, .05), R.uniform(.5, 1)) for _ in range(bits)]; fr = []
    for i in range(16):
        k = i / 15; g = .30 + .70 * grow(k, .4); lift = st(.08, .75, k); o = (ring * .62 + (1 - ring) * .20 + r1 * S(t) ** 2.2 + .10 * S2(t) ** 2) * g; h = (ring * .50 * g + (hol * lift) * (.35 + .75 * H(t)) + .12 * lift * C(t, r * .4)) * (1 if ring else st(.05, .2, k)); th = st(1.15, .25, k); a = st(0, .02, o * (1 - .25 * k) - r) * st(0, .02, r - np.minimum(h, 2)); a *= st(-.15, .1, C(t + 2, r * .7) * .45 + 1.1 - 2.3 * st(.3, 1.02, k))
        for b, l, z, w, f in B: q = l * (.45 + .75 * grow(k, .8)); a = np.maximum(a, kite(x, y, b, q, q + z * th, w * th + 1e-3) * (k < f) * st(.02, .1, k))
        e = st(.12, .02, r - h) * st(.1, .5, k) * grey; fr.append(np.dstack([down((1 - .6 * e) * a) / np.maximum(down(a), 1e-3), down(a * edge(n))]))
    B = book(fr, 4); save(nm, B[..., 1], B[..., 0])
@tex
def flip_starburst_4x4(): impact('flip_starburst_4x4', 90, 11, .74, .80, 14, 0)
@tex
def flip_ringburst_4x4(): impact('flip_ringburst_4x4', 100, 16, .34, .22, 18, 1, 1)
@tex
def flip_needleburst_4x4(): impact('flip_needleburst_4x4', 110, 34, .66, .75, 26, 0)
@tex
def flip_ringopen_4x4(): n = 256 * SS; x, y, r, t = pol(n); save('flip_ringopen_4x4', book([down(st(.92, .905, r) * st(0, .02, r - (.95 * grow(i / 15, 1, 1.9) - .02))) for i in range(16)], 4))
@tex
def flip_shardhit_4x4():   # one torn flash to a side
    n = 256 * SS; x, y = xy(n); R = rng(120); P = [(-.5 + R.normal(0, .55), R.uniform(.45, .9), R.uniform(.08, .2), R.normal(0, .12)) for _ in range(7)]; N = fbm(n, 121, 7, 3); fr = []
    for i in range(16): k = i / 15; g = .35 + .65 * grow(k, .35); a = 0; q = st(.1, .9, k); [a := np.maximum(a, kite(x + .30 * math.cos(b), y + .30 * math.sin(b), b, .55 * q * l, l * g * 1.25, w * (1 - .8 * q), c)) for b, l, w, c in P]; fr.append(down(a * st(-.1, .1, N * .4 + 1.05 - 2 * st(.35, 1.02, k)) * edge(n)))
    save('flip_shardhit_4x4', book(fr, 4))
# ---------- cartoon smoke and flames
def toon(nm, s, cnt, swirl, col):   # balls that swell, shaded on the lower right side, holes eat them from the middle
    n = 256 * SS; x, y = xy(n); R = rng(s); P = [(i / cnt * TAU + R.uniform(-.3, .3), R.uniform(.24, .50), R.uniform(.20, .38), R.uniform(-.25, .25)) for i in range(cnt)] + [(0, 0, .36, 0)]; fr = []
    for i in range(16):
        k = i / 15; g = .35 + .65 * grow(k, .5); e = st(.30, 1, k); body = np.full_like(x, -9.); lit = body.copy(); hole = body.copy()
        for b, l, q, z in P:
            aa = b + swirl * grow(k, .8); px, py = l * g * math.cos(aa), l * g * math.sin(aa); R0 = q * g * (1 - .25 * e); body = np.maximum(body, R0 - np.hypot(x - px, y - py)); lit = np.maximum(lit, R0 - np.hypot(x + .10 * g - px, y + .13 * g - py)); hole = np.maximum(hole, q * 1.6 * e ** .8 - np.hypot(x - px * (.55 - .3 * e) - .16 * math.cos(aa + 1.5), y - py * (.55 - .3 * e) - .16 * math.sin(aa + 1.5)))
        a = st(-.006, .008, body) * st(.006, -.008, hole) * edge(n); val = 1 - col * st(.03, .015, lit) - .12 * st(.13, .115, lit); fr.append(np.dstack([down(val * a) / np.maximum(down(a), 1e-3), down(a)]))
    B = book(fr, 4); save(nm, B[..., 1], B[..., 0])
@tex
def flip_puff_toon_4x4(): toon('flip_puff_toon_4x4', 130, 6, .25, .34)
@tex
def flip_swirl_toon_4x4():   # ring of commas that turns, thins out and breaks
    n = 256 * SS; x, y, r, t = pol(n); R = rng(133); P = [(i / 7 * TAU + R.uniform(-.2, .2), R.uniform(1.0, 2.2), (.80, .58, .34)[i % 3] + R.uniform(-.05, .05), R.uniform(.12, .2)) for i in range(9)]; fr = []
    for i in range(16):
        k = i / 15; g = .45 + .55 * grow(k, .5); a = 0
        for b, L, c, w in P: L2 = L * (1 - .55 * k); u = ((t - b - 1.6 * k) % TAU) / L2; cc = (c - .16 * u) * g; ww = w * g * np.clip(1 - u, 0, 1) ** .7 * st(0, .10, u) ** .5 * (1.25 - 1.2 * st(.2, 1, k)); a = np.maximum(a, st(1.03, .93, np.abs(r - cc) / (ww + 1e-4)) * (u < 1))
        fr.append(down(a * edge(n)))
    save('flip_swirl_toon_4x4', book(fr, 4))
def flame(nm, s, hard, ink=0, wide=.55):   # five pointed tongues with a common foot; they rise, bend, neck off and tear
    n = 256 * SS; x, y = xy(n); m = fbm(512, s, 4, 3, .5); R = rng(s + 5); up = (.92 - y) / 1.80; fr = []; P = [((j - 2) * .42 * wide + R.uniform(-.05, .05), (.62, .80, 1.0, .74, .55)[j] * R.uniform(.88, 1.05), R.uniform(.15, .22) * (1.25 if j == 2 else 1), R.uniform(0, 6)) for j in range(5)]
    for i in range(16):
        k = i / 15; g = grow(k + .06, .42); die = st(.40, 1.02, k); q = map_coordinates(m, [(y * 80 + k * 300) % 512, (x * 110 + 256) % 512], order=1, mode='grid-wrap'); v = np.full_like(x, -9.)
        for c, h, w, f in P: H = h * g; u = up / H; bend = .14 * np.sin(u * 3.4 + f - k * 6.5) * u + .055 * q * (.2 + u); W = w * wide / .5 * (np.clip(1 - u, 0, 1) ** .85) * 1.4 * np.clip(u * 3.4, 0, 1) ** .5 * (1 - .35 * u); v = np.maximum(v, np.where((u > 0) & (u < 1), W - np.abs(x - c * (1 - .35 * u) - bend), -9))
        v = v - .24 * die * (1 + .8 * q).clip(.35, 2.2) - .10 * die ** 2; a = st(-.004, hard, v) * edge(n); val = st(.030, .045, v) if ink else np.clip(.72 + 3 * v, .5, 1); fr.append(np.dstack([down(val * a) / np.maximum(down(a), 1e-3), down(a)]))
    B = book(fr, 4); save(nm, B[..., 1], B[..., 0])
@tex
def flip_flame_toon_4x4(): flame('flip_flame_toon_4x4', 140, .012)
@tex
def flip_flame_soft_4x4(): flame('flip_flame_soft_4x4', 143, .13, 0, .62)
@tex
def flip_flame_ink_4x4(): flame('flip_flame_ink_4x4', 146, .012, 1, .5)
@tex
def flip_crackleball_4x4():   # net of light in a ball, jumps
    n = 256 * SS; N = fbm(n, 150, 5); fr = []
    for i in range(16): k = i / 15; x, y, e = vor(n, 151 + i // 2, 34); r = np.hypot(x, y); L = st(0, .15, k + .05) * st(1, .55, k); a = (st(1.25, .55, e / (.030 * (.4 + .6 * L))) + .28 * np.exp(-(e / .07) ** 2)) * st(.88, .70, r + .06 * N) * (.35 + .65 * st(.1, .8, r)) * L; fr.append(down(a * edge(n)))
    save('flip_crackleball_4x4', book(fr, 4))
@tex
def flip_rockspin_4x4():   # one broken stone that tumbles, flat faces
    n = 256 * SS; x, y = xy(n); R = rng(160); j = np.arange(20) + .5; D = np.stack([np.sqrt(1 - (1 - j / 10) ** 2) * np.cos(j * 2.4), 1 - j / 10, np.sqrt(1 - (1 - j / 10) ** 2) * np.sin(j * 2.4)], 1) + R.normal(0, .16, (20, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); H = R.uniform(.55, .76, 20); L = np.array([-.45, .75, .5]); L /= np.linalg.norm(L); fr = []
    for i in range(16):
        w = i / 16 * TAU; c, s = math.cos(w), math.sin(w); M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[1, 0, 0], [0, .93, -.37], [0, .37, .93]]); N = D @ M.T; zlo, zhi, idx = np.full_like(x, -9), np.full_like(x, 9), np.zeros_like(x, int)
        for j, (nx, ny, nz) in enumerate(N):
            q = (H[j] - nx * x + ny * y)   # y down
            if nz > 1e-4: z = q / nz; idx = np.where(z < zhi, j, idx); zhi = np.minimum(zhi, z)
            elif nz < -1e-4: zlo = np.maximum(zlo, q / nz)
        a = (zhi > zlo).astype(np.float32); lam = np.clip(N @ L, 0, 1)[idx] * .72 + .24 + .05 * np.clip(N @ np.array([.7, -.2, .4]), 0, 1)[idx]; fr.append(np.dstack([down(lam * a) / np.maximum(down(a), 1e-3), down(a)]))
    B = book(fr, 4); save('flip_rockspin_4x4', B[..., 1], B[..., 0])
if __name__ == '__main__':
    import os; from multiprocessing import Pool; os.makedirs(A.OUT, exist_ok=True); want = sys.argv[2:] or list(F)
    with Pool(4) as p: [r.get() for r in [p.apply_async(F[k]) for k in want]]
    print(len(want), 'pictures in', A.OUT)
