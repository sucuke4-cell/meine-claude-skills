#!/usr/bin/env python3
"""marvel_textures.py <out folder> [name ...]: pictures for Marvels.luau (mirror, swarm, tide, shade). Painted in colour: use them with Color = white.
  mirror_sheen     streaks of light over the whole mirror | mirror_shard     a piece of mirror with polished edges, for flat beams with four free corners | silver_lip   upper edge of liquid silver
  raven_wing       wing from above, shoulder at the top, tip at the bottom, front edge left (one bent beam = one wing) | raven_top, raven_side   body | raven_fly 4 x 4: two beats of the wings, for the far birds | raven_feather
  wave_face        256 x 1024: wall of water, light falls through the upper part | wave_streak 256 x 1024, closes upwards: water that is pulled up the wall | wave_lip   the falling edge: thin green water, foam fingers at the bottom
  foam_sheet       net of foam on the floor | foam_burst 4 x 4: white water that is thrown up, falls apart into drops
  shade_smoke 4 x 4, shade_pool, shade_arms 4 x 4 (arms come out of the floor, grasp, sink)"""
import sys, os, numpy as np
import wonder_textures as Wd
from wonder_textures import A, st, fbm, rng, xy, put, small, look, ramp, over, C, TAU, book, cells
from scipy.ndimage import gaussian_filter, map_coordinates
F = {}
def tex(f): F[f.__name__] = f; return f
full = lambda n, h, m=None: np.ones((m or n, n, 3), np.float32) * C(h)

# ---------- mirror
@tex
def mirror_shard():
    n = 512; x, y = xy(n); e = 1 - np.maximum(np.abs(x), np.abs(y)); d = x * .8 + y * .55; v = .30 + .16 * (1 - y) * .5 + .20 * np.exp(-((d + .35) / .13) ** 2) + .12 * np.exp(-((d - .05) / .05) ** 2) + .16 * np.exp(-((d - .62) / .20) ** 2) + .012 * fbm(n, 951, 3, 4)
    side = np.where(np.abs(x) > np.abs(y), np.where(x < 0, .95, .30), np.where(y < 0, 1.0, .22)); bev = st(.085, .070, e); v = v * (1 - bev) + side * bev; line = np.exp(-((e - .078) / .010) ** 2) + np.exp(-(e / .012) ** 2) * .8; v = np.clip(v + .55 * line, 0, 1.1)
    c = ramp(v, (0, '#0e1a2c'), (.25, '#34506e'), (.5, '#7f9fc0'), (.75, '#c4dcf0'), (1.1, '#ffffff')); put('mirror_shard', *small(c.astype(np.float32), np.clip(.50 + .5 * v + bev, 0, 1)))
@tex
def mirror_sheen(): x, y = xy(1024); d = x * .62 + y * .78 + .02 * np.sin(y * 3); a = .34 * np.exp(-((d + .42) / .11) ** 4) + .20 * np.exp(-((d + .16) / .030) ** 2) + .26 * np.exp(-((d - .50) / .15) ** 4) + .14 * np.exp(-((d - .74) / .022) ** 2); e = 1 - np.maximum(np.abs(x), np.abs(y)); a = a + .55 * np.exp(-(e / .012) ** 2) + .16 * np.exp(-e / .07); put('mirror_sheen', *small(full(1024, '#e8f4ff'), np.clip(a, 0, 1)))
@tex
def silver_lip():   # the wall of silver ends in a bead that hangs and drips; below it is full
    n, m = 1024, 512; x, y = xy(n, m); u = x * np.pi; top = -.30 + .10 * np.sin(2 * u + .4) + .06 * np.sin(5 * u + 2) + .035 * np.sin(9 * u); r = rng(41)
    for i in range(7): cx, h, w = -1 + (i + .5) * 2 / 7 + r.uniform(-.06, .06), r.uniform(.12, .42), r.uniform(.022, .045); top = top - h * np.exp(-(((x - cx + 1) % 2 - 1) / w) ** 2 * .5) * .9
    d = (y - top) / np.sqrt(1 + (np.gradient(top, axis=1) * n / 4) ** 2 * .25); a = st(-.004, .010, d); bead = np.exp(-((d - .055) / .035) ** 2); shine = np.exp(-((d - .028) / .012) ** 2); v = .42 + .10 * np.sin(u * 3 + y * 5) + .30 * bead - .34 * np.exp(-((d - .125) / .04) ** 2) + .9 * shine; c = ramp(np.clip(v, 0, 1.1), (0, '#101c30'), (.3, '#3c5a7a'), (.55, '#8fb0d0'), (.8, '#d2e6f6'), (1.1, '#ffffff'))
    for i in range(9): cx, cy, s = r.uniform(-.95, .95), r.uniform(-.92, -.62), r.uniform(.012, .028); q = np.hypot(x - cx, (y - cy) * .5) / s; b = st(1.05, .95, q); lt = np.clip(1 - np.hypot(x - cx + s * .3, (y - cy) * .5 + s * .3) / s, 0, 1); c, a = over(c, a, ramp(lt, (0, '#2c4460'), (.5, '#a8c4de'), (1, '#ffffff')), b)
    put('silver_lip', *small(c.astype(np.float32), a * st(1, .86, y)))

# ---------- ravens
INK = lambda v: ramp(np.clip(v, 0, 1), (0, '#05060c'), (.3, '#10131f'), (.55, '#232b45'), (.78, '#4c5f92'), (1, '#b4c8f4'))
def quill(c, a, x, y, px, py, an, L, W, tone, curve=.0, sh=.55, tip=.55):  # one feather, a shadow on what lies below it, light along the shaft
    ca, sa = np.cos(an), np.sin(an); u = ((x - px) * ca + (y - py) * sa) / L; v = (-(x - px) * sa + (y - py) * ca) - curve * L * np.clip(u, 0, 1.2) ** 2; w = W * np.clip(u * 7, 0, 1) ** .6 * np.clip((1 - u) / (1 - tip), 0, 1) ** .55 + 1e-5; z = v / w; m = st(1, .93, np.abs(z)) * (u > 0) * (u < 1); s = np.clip(1.6 - np.abs((v - W * .30) / (w + .012)), 0, 1) * (u > 0) * (u < 1.02); c = c * (1 - sh * s[..., None] * (a[..., None] > .2))
    barb = .035 * np.sin((u * 60 + np.abs(z) * 9)); li = tone + .16 * np.exp(-((z + .45) / .33) ** 2) - .14 * (z > .05) * np.clip(z, 0, 1) + barb - .05 * u + .20 * st(.90, .99, np.abs(z)) * (z < 0); q = INK(li); rb = st(.10, .05, np.abs(z)) * (u < .93); q = q * (1 - .5 * rb[..., None]) + INK(np.clip(tone + .40 - .3 * u, 0, 1)) * (.5 * rb[..., None]); return over(c, a, q, m)
def wing_pic(n):
    x, y = xy(n); c, a = np.zeros((n, n, 3)), np.zeros((n, n)); r = rng(52)     # arm along x = -.35 from the shoulder at the top to the wrist, hand feathers fan out
    arm = lambda s: (-.42 - .20 * np.sin(np.pi * min(1, s * 1.1)), -.98 + 1.02 * s)
    for i in range(11): s = (i + .3) / 11; px, py = arm(s * .98); c, a = quill(c, a, x, y, px, py, np.radians(12 + 24 * s), .98 - .10 * abs(s - .5), .105, .26 + .04 * (i % 2) + r.uniform(-.02, .02))
    P = [(1.12, 38), (1.18, 47), (1.24, 56), (1.27, 64), (1.27, 71.5), (1.23, 78.5), (1.16, 85), (1.02, 91), (.84, 97)]
    for i, (L, d) in enumerate(P): px, py = arm(1.0 - .012 * i); c, a = quill(c, a, x, y, px + .03 * (8 - i) / 8, py, np.radians(d), L * .80, .066, .24 + .035 * (i % 2), .05, tip=.70)
    for row, (L, W, k) in enumerate(((.52, .085, .34), (.32, .07, .42), (.19, .055, .52))):
        N = 14 + 3 * row
        for i in range(N): s = (i + .2 * row) / N; px, py = arm(s * 1.02); c, a = quill(c, a, x, y, px - .01, py, np.radians(18 + 34 * s), L * (1 - .25 * s), W, k + r.uniform(-.03, .03), sh=.4, tip=.4)
    yy = np.clip((y + .98) / 1.04, 0, 1); ax = -.42 - .20 * np.sin(np.pi * np.minimum(1, yy * 1.1)); d = np.abs(x - ax) - .062 * (1 - .4 * yy); m = st(.006, -.006, d) * (y < .08); c, a = over(c, a, INK(.62 - (x - ax) / .07 * .35 + .05 * np.sin(y * 70)), m); return c.astype(np.float32), a
@tex
def raven_wing(): put('raven_wing', *small(*wing_pic(1024)))
def top_pic(n):
    x, y = xy(n); c, a = np.zeros((n, n, 3)), np.zeros((n, n))
    for i in (4, -4, 3, -3, 2, -2, 1, -1, 0): c, a = quill(c, a, x, y, .012 * i, .20, np.radians(90 + 5.2 * i), .74 - .022 * abs(i), .052, .26 + .05 * (i % 2), tip=.82)
    body = np.sqrt((x / (.20 * np.clip(1 - ((y + .02) / .52) ** 2, 1e-4, 1) ** .5)) ** 2); m = st(1, .95, body) * (np.abs(y + .02) < .52); f = fbm(n, 957, 26, 2); c, a = over(c, a, INK(.52 - .95 * np.abs(x + .05) / .2 * .35 + .05 * f + .10 * np.sin(y * 60 + np.abs(x) * 30)), m)
    h = np.hypot(x / .125, (y + .56) / .155); c, a = over(c, a, INK(.64 - .5 * np.hypot((x + .04) / .125, (y + .60) / .155) + .04 * f), st(1, .94, h)); bw = .055 * np.clip((y + .985) / .32, 0, 1) ** .7; m = st(1, .9, np.abs(x) / (bw + 1e-4)) * (y > -.985) * (y < -.66); c, a = over(c, a, ramp(.5 - x / .055 * .4, (0, '#0a0b12'), (.6, '#3a4056'), (1, '#aab4cc')), m); return c.astype(np.float32), a
@tex
def raven_top(): put('raven_top', *small(*top_pic(1024)))
def side_pic(n):   # flies to the left
    x, y = xy(n); c, a = np.zeros((n, n, 3)), np.zeros((n, n))
    for i in range(6): c, a = quill(c, a, x, y, .24, -.01 + .012 * i, np.radians(4 + 3.2 * i), .72 - .02 * i, .050, .24 + .05 * (i % 2), tip=.84)
    mid = .02 + .05 * np.sin((x + .4) * 2.2); hw = .185 * np.clip(1 - ((x + .10) / .50) ** 2, 1e-4, 1) ** .62; z = (y - mid) / hw; f = fbm(n, 957, 26, 2); m = st(1, .95, np.abs(z)) * (np.abs(x + .10) < .5); c, a = over(c, a, INK(.44 - .34 * z + .05 * f + .07 * np.sin(x * 55 - np.abs(z) * 4)), m)
    h = np.hypot((x + .56) / .165, (y + .045) / .135); c, a = over(c, a, INK(.50 - .5 * (y + .06) / .135 * .6 + .04 * f), st(1, .94, h)); u = np.clip((x + .995) / .32, 0, 1); cy = -.02 + .05 * (1 - u) ** 2; bw = .058 * u ** .62; m = st(1, .9, np.abs(y - cy) / (bw + 1e-4)) * (x > -.995) * (x < -.675); c, a = over(c, a, ramp(.55 - (y - cy) / .058 * .45, (0, '#07080e'), (.55, '#363c52'), (1, '#b4bed6')), m); c, a = over(c, a, full(n, '#07080e'), st(.005, .002, np.abs(y - cy - .006)) * (x > -.96) * (x < -.67) * .8)
    c, a = over(c, a, full(n, '#05060a'), st(.036, .031, np.hypot(x + .605, y + .065))); c, a = over(c, a, full(n, '#ff4a5a'), st(.026, .021, np.hypot(x + .605, y + .065))); c, a = over(c, a, full(n, '#fff0f0'), st(.010, .006, np.hypot(x + .612, y + .073))); return c.astype(np.float32), a
@tex
def raven_side(): put('raven_side', *small(*side_pic(1024)))
@tex
def raven_fly():   # the same bird put together in space and seen a little from the side; each wing in two pieces, the hand comes later than the arm
    N = 512; wc, wa = wing_pic(512); tc, ta = top_pic(512); sc, sa = side_pic(512); pm = lambda c, a: np.dstack([c * a[..., None], a]); W, T, Sd = pm(wc, wa), pm(tc, ta), pm(sc, sa); x, y = xy(N); fr = []; az, el = np.radians(-128), np.radians(24)
    ex = np.array([np.cos(az), 0, np.sin(az)]); fw = np.array([-np.sin(az) * np.cos(el), -np.sin(el), np.cos(az) * np.cos(el)]); ey = np.cross(fw, ex); ey = ey if ey[1] < 0 else -ey     # picture right, picture down, view
    def plane(im, o, eu, ev, v0=-1., v1=1.):  # picture im lies in space: middle o, right edge eu, lower edge ev
        a_, b_, c_, d_ = eu @ ex, ev @ ex, eu @ ey, ev @ ey; D = a_ * d_ - b_ * c_
        if abs(D) < .004: return np.zeros((N, N, 4))   # seen exactly from the edge: nothing to see
        X, Y = x * 1.18 - o @ ex, y * 1.18 - o @ ey; u, v = (X * d_ - Y * b_) / D, (Y * a_ - X * c_) / D; h = im.shape[0]; q = np.stack([map_coordinates(im[..., i], [(v + 1) / 2 * h - .5, (u + 1) / 2 * h - .5], order=1) for i in range(4)], -1); return q * ((v >= v0) & (v < v1) & (np.abs(u) < 1))[..., None]
    for i in range(16):
        p = i / 8 * TAU; up = 38 * np.cos(p) + 8; hand = up * .25 + 44 * np.cos(p - 1.1); s = .16 * np.sin(p); L = []; fold = 1 - .22 * np.clip(np.sin(p - .3 + np.pi), 0, 1); b0 = np.array([0, s * .5, 0]); f3 = np.array([0, 0, -1.])     # flies to -z
        for m in (-1, 1):
            d1 = np.array([m * np.cos(np.radians(up)), np.sin(np.radians(up)), 0]); d2 = np.array([m * np.cos(np.radians(up + hand)), np.sin(np.radians(up + hand)), 0]); sp = .62; o1 = b0 + np.array([0, .05, -.05]) + d1 * sp * fold; eu = -f3 * .52; L.append((((o1 + d1 * -.3) @ fw), plane(W, o1, eu, d1 * sp * fold, -1, .001))); e = o1; L.append((((o1 + d2 * .3) @ fw), plane(W, e, eu, d2 * sp * fold, 0, 1)))
        L.append((b0 @ fw, plane(T, b0, np.array([.62, 0, 0]), -f3 * .62))); L.append((b0 @ fw - .01, plane(Sd, b0, -f3 * .62, np.array([0, -.62, 0])))); o = np.zeros((N, N, 4))
        for _, q in sorted(L, key=lambda z: -z[0]): o = o * (1 - q[..., 3:]) + q
        al = o[..., 3]; rgb = (o[..., :3] / np.maximum(al, 1e-3)[..., None]).astype(np.float32); fr.append(small(rgb, al))
    put('raven_fly', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def raven_feather():   # one feather that fell: bent shaft, vanes with gaps, down at the root
    n = 512; x, y = xy(n); u = (y + .93) / 1.62; ax = .16 * np.sin(u * 1.9) - .10; X = x - ax; s = np.sign(X); w = (.215 + .045 * s) * np.clip(np.sin(np.pi * np.clip(u, 0, 1) ** .80), 0, 1) ** .62 + 1e-4; g = fbm(n, 953, 5, 3); slit = 0 * x
    for c0, sd, k in ((.30, 1, .5), (.52, -1, .62), (.71, 1, .4), (.80, -1, .5)): slit = np.maximum(slit, np.exp(-((u + np.abs(X) * .55 - c0 - .10) / .008) ** 2) * (s == sd) * st(k * .5, k, np.abs(X) / w))
    z = np.abs(X) / w; a = st(1, .93, z + .03 * g * z) * (u > 0) * (u < 1) * (1 - slit); barb = np.sin((u + np.abs(X) * .55) * 250) * .05; v = .40 + barb + .20 * np.exp(-((X + .09) / .05) ** 2) * (1 - .5 * u) - .16 * (X > 0) + .22 * st(.90, .98, z) * (X < 0) + .05 * g; c = INK(v); down = 0 * x; c, a = over(c, a, INK(.5 + 0 * x), down * (1 - a)); shaft = st(.017, .009, np.abs(X)) * (u > .03) * (u < 1.14); c, a = over(c, a, INK(.78 - 12 * X), shaft); put('raven_feather', *small(c.astype(np.float32), a))

# ---------- water
SEA = lambda v: ramp(np.clip(v, 0, 1.2), (0, '#03202e'), (.22, '#063f55'), (.45, '#0b7488'), (.66, '#22aeb4'), (.85, '#7fe6d6'), (1.0, '#dcfff4'), (1.2, '#ffffff'))
soft = lambda x, k=.55: st(1, k, np.abs(x))
@tex
def wave_face():
    n, m = 512, 2048; x, y = xy(n, m); v = (y + 1) / 2; f = fbm(512, 961, 4, 5); g = fbm(512, 962, 9, 4); s1 = look(f, x * .55 + .06 * look(g, x * .3, v * .7), v * .42); s2 = look(g, x * 1.4, v * .36 + .3); up = 1 - v; light = .16 + .60 * up ** 1.35 + .16 * np.exp(-((up - .80) / .13) ** 2); band = .085 * s1 + .055 * s2; q = light + band * (.6 + .8 * up); wh = np.exp(-(np.abs(s1 - .15) / .10) ** 1.4) * .20 * st(.15, .8, up); c = SEA(q + wh)
    put('wave_face', *small(c.astype(np.float32), (.93 - .16 * np.exp(-((up - .78) / .16) ** 2)) * soft(x) * st(0, .012, v) * st(1, .93, v)))
@tex
def wave_streak():
    n, m = 512, 2048; x, y = xy(n, m); v = (y + 1) / 2; f = fbm(512, 963, 7, 5); g = fbm(512, 964, 3, 4); w = .10 * look(g, x * .4, v); s = look(f, x * .9 + w, v * .5 * 2 * .5); a = np.exp(-(np.abs(s) / .085) ** 1.3) * st(-.9, .8, look(g, x * .5 + .4, v)) + .75 * np.exp(-(np.abs(look(f, x * 1.5 + w + .37, v * 1.0)) / .06) ** 1.3) * st(-.2, 1.2, look(g, x * .7, v + .5)); a = np.clip(a, 0, 1); put('wave_streak', *small(np.clip(full(n, '#eafffb', m) * (.86 + .14 * a[..., None]), 0, 1), a * .82 * soft(x, .7)))
@tex
def wave_lip():   # top = crest (attachment 0), bottom = the edge that falls: it tears into fingers and drops
    n, m = 512, 1024; x, y = xy(n, m); v = (y + 1) / 2; r = rng(63); f = fbm(512, 965, 8, 5); g = fbm(512, 966, 4, 4); fing = .66 + .05 * look(g, x * .5, v * .1)
    for i in range(9): cx, h, w = -.92 + i * .23 + r.uniform(-.05, .05), r.uniform(.05, .30), r.uniform(.035, .065); fing = np.maximum(fing, .62 + h * np.exp(-((x - cx - .03 * np.sin(v * 9 + i)) / w) ** 2 * (1 + 1.5 * np.clip((v - .6) / .3, 0, 2))))
    d = fing - v; a = st(-.004, .010, d); thin = st(0, .9, v / fing); q = .74 + .12 * look(g, x * .4, v * .4) - .10 * v; foam = st(.34, .02, d + .07 * look(f, x * .8, v * 1.2) + .03); lace = np.exp(-(np.abs(look(f, x * .7 + .2, v * .8)) / .16) ** 1.5) * st(.05, .5, v) * .7; c = SEA(q + .25 * lace); white = np.clip(foam + .5 * lace, 0, 1)[..., None]; fw = ramp(np.clip(.80 + .10 * look(f, x * 2, v * 3) + .5 * np.exp(-((d - .012) / .012) ** 2) - .22 * st(.02, .13, d) * foam, 0, 1), (0, '#6fb8c4'), (.6, '#c4eef0'), (1, '#ffffff')); c = c * (1 - white) + fw * white; al = a * (.80 + .20 * white[..., 0]) * soft(x, .72)
    for i in range(34): cx, cy, s = r.uniform(-.9, .9), r.uniform(.72, .985), r.uniform(.008, .026); b = st(1.1, .9, np.hypot(x - cx, (y - (cy * 2 - 1)) * 2 * .75) / s); c, al = over(c, al, full(n, '#f2ffff', m), b * (al < .5) * soft(x, .72))
    put('wave_lip', *small(c.astype(np.float32), al * st(0, .02, v)))
@tex
def holes(n, seed, cnt, warp, big=(.11, .085, .065, .048, .034, .024, .016)):   # foam lies between round holes of every size, not on straight lines (lines read as cracks in ice)
    from scipy.spatial import cKDTree
    r = rng(seed); p = r.uniform(-1.1, 1.1, (cnt * 9, 2)); keep = []; rad = []
    for q in p:   # small ones fill the gaps between big ones
        for R in big:
            if all(np.hypot(*(q - k)) > (R + z) * 1.03 for k, z in zip(keep, rad)): keep.append(q); rad.append(R * r.uniform(.9, 1)); break
    x, y = xy(n); f, g = fbm(n, seed + 1, 4, 4), fbm(n, seed + 2, 4, 4); X, Y = x + warp * f, y + warp * g; d, _ = cKDTree(np.array(keep)).query(np.stack([X, Y], -1).reshape(-1, 2), k=5, workers=4); return np.min([d[:, m].reshape(n, n) - np.array(rad)[_[:, m]].reshape(n, n) for m in range(5)], 0)   # < 0 in a hole
@tex
def foam_sheet():   # what a wave leaves behind: a lace of foam, thick at the outer edge, torn open towards the middle
    n = 1024; x, y = xy(n); f, g = fbm(n, 967, 5, 5), fbm(n, 969, 3, 4); r = np.hypot(x, y) + .06 * f + .03 * g; h = holes(n, 31, 420, .022); fine = holes(n, 47, 700, .012, (.05, .035, .024, .016)); lo = .004 + .016 * st(.75, .1, r) + .006 * g; net = st(lo - .004, lo + .003, h); solid = st(.74, .84, r + .03 * g) * st(-.004, .003, fine); a = np.clip(net * (.45 + .55 * st(-.6, .4, g)) + solid, 0, 1) * st(.94, .90, r); sh = np.roll(np.roll(a, 5, 0), 3, 1); c, al = over(full(n, '#0a5560'), sh * .45, full(n, '#dff6f6') + (full(n, '#ffffff') - full(n, '#dff6f6')) * np.clip(a, 0, 1)[..., None], a); put('foam_sheet', c.astype(np.float32), al)
@tex
def water_sheet():   # thin water on a floor: clear in the middle with net of light, darker and thicker at the edge, thin white line where it ends
    n = 1024; x, y = xy(n); f, g = fbm(n, 971, 4, 5), fbm(n, 972, 7, 4); r = np.hypot(x, y) + .05 * f + .018 * g; e = .90 - r; body = st(0, .02, e); h = holes(n, 53, 420, .05, (.12, .10, .08, .06, .045)); light = .7 * np.exp(-(np.abs(h - .004) / .006) ** 1.1) * st(-.5, .6, g); deep = np.array(C('#0b5f72')); clear = np.array(C('#38b4be')); v = np.clip(.45 + .4 * f, 0, 1)[..., None]; c = deep * (1 - v) + clear * v; c = c + light[..., None] * .55 * np.array([.8, 1, 1]); rim = np.exp(-(np.abs(e - .014) / .010) ** 1.6); c = c * (1 - rim[..., None]) + rim[..., None] * .97; a = body * (.52 + .20 * np.exp(-e.clip(0) / .10) + .30 * light) ; a = np.clip(np.maximum(a, rim * .85), 0, 1); put('water_sheet', c.clip(0, 1).astype(np.float32), a)
@tex
def shade_rag():   # strip of a torn cloak: folds, holes, three torn points at the lower end, violet light on the edges
    n = 1024; x, y = xy(n); v = (y + 1) / 2; f, g = fbm(n, 975, 4, 5), fbm(n, 976, 9, 4); ends = .62 + .30 * np.abs(np.sin(x * 4.4 + .9)) ** .7 + .06 * np.sin(x * 23) + .05 * f; w = .80 + .10 * np.sin(v * 7 + 1) * v + .05 * f - .12 * v ** 3; e = np.minimum(np.minimum(w - np.abs(x + .05 * np.sin(v * 5)), (ends - v) * .8), v + .2); hole = 9.
    for cx, cy, a_, b_ in ((-.30, .20, .07, .20), (.35, .42, .06, .16), (.02, -.15, .045, .13)): hole = np.minimum(hole, (np.hypot((x - cx - .05 * f) / a_, (y - cy) / b_) - 1) * a_)
    e = np.minimum(e, hole); a = st(0, .014, e); fold = .5 + .5 * np.sin(x * 11 + 1.6 * np.sin(v * 3 + x * 2) + f); val = .16 + .42 * fold ** 3 * (.5 + .5 * v) + .85 * np.exp(-(np.abs(e - .010) / .010) ** 1.4) * (.35 + .65 * v) + .05 * g; put('shade_rag', GLOOM(val).astype(np.float32), a * st(0, .03, v + .001))
@tex
def foam_burst():   # white water thrown up, seen from the side: a fan of jets, thick at the foot; the tips tear into threads and drops, mist stays behind
    n = 768; x, y = xy(n); r = rng(74); J = 17; M = 46; lin = np.linspace(-1, 1, J); ja = np.radians(lin * 50 + r.uniform(-5, 5, J)); jh = r.uniform(.45, 1.0, J) * (1 - .40 * np.abs(lin) ** 1.6); jh[J // 2 - 2] = 1.05; x0j = lin * .20; thick = r.uniform(.6, 1.35, J); dv = r.normal(0, 1, (J, M, 2)); ds = r.uniform(.5, 1.5, (J, M)); f = [fbm(n, 971 + i, 22, 4) for i in range(2)]; fr = []
    for i in range(16):
        k = (i + .8) / 16; H = np.zeros((n, n)); Dp = np.zeros((n, n))
        for j in range(J):
            for q in range(M):
                u = (q + 1) / M; sp = jh[j] * (.10 + .90 * u); px = x0j[j] + np.sin(ja[j]) * sp * 1.45 * k ** .85 + dv[j, q, 0] * .030 * k; py = .93 - np.cos(ja[j]) * sp * 3.5 * k + 2.35 * k * k * (.7 + .3 * sp) + dv[j, q, 1] * .04 * k; s = (.044 - .028 * u) * ds[j, q] * thick[j] * (.75 + .55 * k)
                if py > 1.02 or py < -1.02: continue
                a0, a1, b0, b1 = [int(np.clip((v + 1) / 2 * n, 0, n)) for v in (px - 3.5 * s, px + 3.5 * s, py - 4.5 * s, py + 4.5 * s)]
                if a1 <= a0 or b1 <= b0: continue
                X, Y = x[b0:b1, a0:a1] - px, y[b0:b1, a0:a1] - py; vx, vy = np.sin(ja[j]) * 1.45, -np.cos(ja[j]) * 3.5 + 4.7 * k; L = np.hypot(vx, vy) + 1e-6; al, ac = (X * vx + Y * vy) / L, (-X * vy + Y * vx) / L; H[b0:b1, a0:a1] += np.exp(-((ac / s) ** 2 + (al / (s * 2.1)) ** 2) * 1.3)
                if q % 2: e = np.hypot(X - dv[j, q, 1] * .05 * k, Y - dv[j, q, 0] * .05 * k) / (.0045 + .0055 * ds[j, q]); Dp[b0:b1, a0:a1] = np.maximum(Dp[b0:b1, a0:a1], st(1.2, .7, e) * (1 - .4 * k))
        H = H * (1 + .30 * f[0] + .22 * np.roll(f[1], i * 14, 0)); a = st(.42 + .55 * k, .72 + .70 * k, H); hb = gaussian_filter(np.minimum(H, 2.2), 3); lt = np.clip(.60 + 1.5 * (hb - np.roll(hb, 5, 0)) + 1.1 * (hb - np.roll(hb, 5, 1)) + .10 * f[1] + .10 * np.minimum(H, 2), 0, 1); mist = .34 * np.clip(gaussian_filter(np.minimum(H, 1), 26), 0, 1) * (1 - .8 * st(.4, 1, k)) * (1 + .3 * f[0])
        c, al = over(full(n, '#d8f4f8'), mist.clip(0), ramp(lt, (0, '#3f94ac'), (.35, '#8fd0dc'), (.65, '#def8fa'), (1, '#ffffff')), a * (1 - .7 * st(.6, 1, k))); c, al = over(c, al, full(n, '#f8ffff'), Dp); fr.append(small(c.astype(np.float32), al * st(.995, .90, np.abs(x)) * st(.995, .92, -y) * st(0, .05, .97 - .62 * np.abs(x) ** 1.6 * .45 - y + .13 * f[1] + .09 * np.sin(x * 9 + i * .7) * np.abs(x)), 3))   # the foot is ragged and round: a straight edge on the floor looks like a cake
    put('foam_burst', book([f_[0] for f_ in fr], 4), book([f_[1] for f_ in fr], 4))

# ---------- shadow
GLOOM = lambda v: ramp(np.clip(v, 0, 1), (0, '#04030a'), (.40, '#0c0818'), (.62, '#22123f'), (.82, '#5a2f9a'), (1, '#c79cff'))
@tex
def shade_smoke():   # tongues of black smoke that rise, bend and tear off; the edge glows violet
    n = 512; x, y = xy(n); V = [fbm(n, 981 + i, 4 + 4 * i, 4, z=2.4, depth=16) for i in range(2)]; r = rng(89); T = [(-.24, .95, .16, 0.), (.10, 1.30, .20, 1.7), (.34, .80, .13, 3.1), (-.05, 1.05, .15, 4.4)]; fr = []
    for i in range(16):
        k = i / 15; X0, Y0 = x + .10 * V[0][i] * (.4 + k), y + .07 * V[1][i]; b = np.full((n, n), -1.)
        for cx, h, w, ph in T:
            foot = .80 - 1.05 * k ** 1.2; u = (foot - Y0) / (h * (.55 + .55 * k)); ax = cx * (1 - .3 * k) + (.05 + .24 * np.clip(u, 0, 1.4)) * np.sin(3.2 * u + ph + 2.2 * k) ; wd = w * (1.0 + .5 * k) * np.clip(u * 3 + .5, 0, 1) * np.clip(1 - u, 0, 1) ** .75 + 1e-4; b = np.maximum(b, np.where((u > -.16) & (u < 1), 1 - np.abs(X0 - ax) / wd, -1))
        b = b + .26 * V[1][i] * (.3 + k) - 1.15 * st(.42, 1.02, k); a = st(.0, .20, b); v = .28 + .60 * np.exp(-((b - .07) / .09) ** 2) + .07 * V[0][i] + .20 * np.exp(-(np.abs(V[1][i]) / .10) ** 1.5) * st(.2, .7, b); fr.append(small(GLOOM(v).astype(np.float32), a * .92 * st(.99, .86, np.maximum(np.abs(x), np.abs(y)))))
    put('shade_smoke', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def shade_pool():
    n = 2048; x, y = xy(n); r, t = np.hypot(x, y), np.arctan2(y, x); f = fbm(n, 985, 5, 5); g = fbm(512, 986, 6, 4); rr = rng(87); R = .52 + .05 * np.sin(3 * t + 1) + .035 * np.sin(7 * t)
    for i in range(26): a0, L, w = rr.uniform(-np.pi, np.pi), rr.uniform(.10, .42), rr.uniform(.035, .085); tw = a0 + .25 * np.sin(r * 9 + i) * (r - .5); d = np.abs((t - tw + np.pi) % TAU - np.pi); R = np.maximum(R, .50 + L * np.exp(-(d / w) ** 2 * (1 + 3 * np.clip((r - .5) / .4, 0, 1))))
    e = R - r + .018 * f; a = st(0, .018, e); sw = look(g, t / TAU * 2 + r * .9, r * .8); v = .16 + .75 * np.exp(-(np.abs(e - .010) / .012) ** 1.4) + .30 * np.exp(-(np.abs(sw) / .10) ** 1.5) * st(.10, .5, r) + .10 * np.exp(-e.clip(0) / .08); c, al = over(full(n, '#0a0616'), .5 * np.exp(-np.clip(-e, 0, 9) / .05), GLOOM(v), a); put('shade_pool', *small(c.astype(np.float32), al * st(1, .95, r)))
@tex
def shade_arms():   # five block arms of different length: they shoot up, open the hand, close it, sink
    n = 768; x, y = xy(n); fr = []; r = rng(91); Ar = [(-.62, .62, -14, .0), (-.30, 1.05, -5, .06), (.04, .82, 4, .12), (.36, 1.18, 9, .03), (.68, .66, 18, .09)]; f = fbm(n, 987, 9, 4)
    def seg(p0, p1, w0, w1): d = p1 - p0; L = np.hypot(*d) + 1e-6; u = ((x - p0[0]) * d[0] + (y - p0[1]) * d[1]) / L / L; v = (-(x - p0[0]) * d[1] + (y - p0[1]) * d[0]) / L; w = w0 + (w1 - w0) * np.clip(u, 0, 1); return np.maximum(np.abs(v) - w, np.maximum(-u - .5 * w0 / L, u - 1 - .5 * w1 / L) * L)
    for i in range(16):
        k = i / 15; D = np.full((n, n), 9.)
        for cx, h, tilt, dl in Ar:
            u = np.clip((k - dl) / .30, 0, 1); rise = (1 - (1 - u) ** 3) * (1 - st(.72, 1, k)); g = st(.42, .56, k); h2 = h * rise; sway = .10 * np.sin(k * 9 + cx * 5); T = np.radians(tilt * (1 - .4 * g)) + sway; base = np.array([cx, 1.05]); el = base + .55 * h2 * np.array([np.sin(T * .4), -np.cos(T * .4)]) * 1.0; wr = el + .45 * h2 * np.array([np.sin(T * 2.2 + .3 * g * np.sign(-cx + .01)), -np.cos(T * 2.2)]); dr = (wr - el) / (np.hypot(*(wr - el)) + 1e-6); nr = np.array([-dr[1], dr[0]]); s = .5 + .5 * h
            if rise < .03: continue
            D = np.minimum(D, seg(base, el, .070 * s, .058 * s)); D = np.minimum(D, seg(el, wr, .056 * s, .046 * s)); pal = wr + dr * .10 * s; D = np.minimum(D, seg(wr, pal, .062 * s, .075 * s))
            for m in (-1, -.34, .34, 1): kn = pal + nr * .062 * s * m + dr * .075 * s * (1 - .25 * g) + nr * .045 * m * s * (1 - g); tp = kn + dr * (.105 * s * (1 - 1.3 * g)) + nr * (.03 * m * (1 - g) - .055 * m * g) * s; D = np.minimum(D, seg(pal + nr * .055 * s * m, kn, .020 * s, .018 * s)); D = np.minimum(D, seg(kn, tp, .018 * s, .003))
        D = D + .010 * f * (1 + 2 * st(.7, 1, k)); a = st(.006, -.006, D); v = .26 + .62 * np.exp(-(np.abs(D + .012) / .012) ** 1.5) + .05 * f; gl = .35 * np.exp(-np.clip(D, 0, 9) / .05); c, al = over(full(n, '#2a1450'), gl, GLOOM(v), a); fr.append(small(c.astype(np.float32), al * st(.995, .93, np.abs(x)) * st(1.0, .90, y), 3))
    put('shade_arms', book([f_[0] for f_ in fr], 4), book([f_[1] for f_ in fr], 4))
if __name__ == '__main__': A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
