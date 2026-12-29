#!/usr/bin/env python3
"""wonder_textures.py <out folder> [name ...]: pictures for Wonders.luau (plants, molten metal, sound, time). Painted in colour: use them with Color = white.
  vine_bark        256 x 1024, closes upwards: round stem with fibres that wind around it, moss and thorns (for bent beams)
  leaf_unfold, bloom   4 x 4: a leaf rolls out and dries, a bud opens petal by petal and lets them go | petal
  metal_crown, metal_cool   4 x 4: a crown of liquid metal, worked out in space (rays against a shape), rises in one second; then the same crown gets a skin and turns to steel | metal_still
  magma_crack      256 x 1024, closes upwards | molten_pool 4 x 4, from above
  press_arc        front of a pressure wave from the side: thin bright line, thin dark line, colours split a little
  chladni_1/2/3    sand on a sounding plate: grains lie where the plate stands still. Real formula cos(n x)cos(m y) +- cos(m x)cos(n y)
  tone_ring        ring whose line is a sound wave
  clock_dial, clock_hand, gear, time_shell, frozen_hit"""
import sys, os, numpy as np
from multiprocessing import Pool
import aura_textures as A
from aura_textures import st, fbm, rng, down, book, xy
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
TAU = 2 * np.pi; F = {}; C = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
def tex(f): F[f.__name__] = f; return f
def put(name, rgb, a):  # colours bleed out under the clear parts, so no dark rim appears when the picture gets small
    a = np.clip(a, 0, 1); w = a[..., None] + 1e-4; b = rgb
    for s in (2, 6, 18): b = np.where(a[..., None] > .02, rgb, gaussian_filter(rgb * w, (s, s, 0)) / np.maximum(gaussian_filter(w, (s, s, 0)), 1e-6)) if s == 18 else b
    Image.fromarray((np.dstack([np.clip(b, 0, 1), a]) * 255 + .5).astype(np.uint8)).save(f'{A.OUT}/{name}.png'); print(name)
def small(rgb, a, k=2): q = down(a, k); return down(rgb * a[..., None], k) / np.maximum(q, 1e-3)[..., None], q
def look(n, u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return map_coordinates(n, [v * n.shape[0] % n.shape[0], u * n.shape[1] % n.shape[1]], order=1, mode='grid-wrap')
def ramp(x, *k): p = [a for a, _ in k]; c = np.array([C(h) for _, h in k]); return np.stack([np.interp(x, p, c[:, i]) for i in range(3)], -1)
HEAT = lambda T: ramp(T, (0, '#1a0606'), (.18, '#4a0a06'), (.34, '#a01c08'), (.50, '#e2480e'), (.66, '#ff8a1c'), (.82, '#ffc850'), (1, '#fff6d0'))   # the colours a smith knows: dark red, cherry, orange, yellow, white
over = lambda c, a, c2, a2: (c * (1 - a2[..., None]) + c2 * a2[..., None], a + a2 * (1 - a))

# ---------- plants
@tex
def vine_bark():
    n, m = 512, 2048; x, y = xy(n, m); v = (y + 1) / 2; W = .50 + .035 * np.sin(TAU * 3 * v + 1) + .02 * np.sin(TAU * 7 * v); q = x / W; nx = np.clip(q, -1, 1); nz = np.sqrt(1 - nx ** 2); th = np.arcsin(nx); f1, f2 = fbm(512, 911, 6, 5), fbm(512, 912, 3, 3)
    tw = th / TAU * 1.5 + v * 2; fib = look(f1, tw * 2.2, v * 1.0 - th * .1); groove = st(.35, -.6, fib); knot = st(.9, 1.9, look(f2, tw, v * 2)); lt = np.clip(-.55 * nx + .80 * nz + .10, 0, 1) - .12 * groove + .035 * fib
    c = ramp(lt, (0, '#101a14'), (.28, '#24402a'), (.55, '#3f6a38'), (.8, '#6f9a4c'), (1, '#b8cf7c')); br = ramp(lt, (0, '#1a120e'), (.4, '#4a3422'), (.8, '#8a6a42'), (1, '#c9a770')); k = st(-.2, .9, look(f2, tw + .4, v)) * .75; c = c * (1 - k[..., None]) + br * k[..., None]; c = c * (1 - .35 * knot[..., None]); c = c + (np.exp(-((nx + .52) / .13) ** 2) * .10 * (1 - groove))[..., None] * C('#eaffc0'); a = st(1.0, .975, np.abs(q))
    r = rng(77)
    for i in range(4):   # thorns: broad root, bent tip, light edge above
        s = 1 if i % 2 else -1; cy = -1 + (i + .5) / 2 + r.uniform(-.06, .06); L = r.uniform(.30, .44); dy = (y - cy + 1) % 2 - 1; u = (x * s - W * .86) / L; mid = -.055 * np.clip(u, 0, 1) ** 1.6; w = .034 * np.clip(1 - u, 0, 1) ** .9; d = np.abs(dy - mid) - w; ta = st(.004, -.004, d) * (u > -.4) * (u < 1); tl = np.clip(.55 - (dy - mid) / .05 * .4, 0, 1); c, a = over(c, a, ramp(tl, (0, '#3a2a20'), (.5, '#9a7a52'), (1, '#f4e2b8')), ta)
    for i in range(5):   # small moss leaves on the stem
        cx, cy = r.uniform(-.34, .34), r.uniform(-1, 1); an = r.uniform(0, TAU); dx, dy = x - cx, ((y - cy + 1) % 2 - 1) * 4; p, q2 = dx * np.cos(an) + dy * np.sin(an), -dx * np.sin(an) + dy * np.cos(an); z = p / .13; w = .045 * np.sin(np.pi * np.clip(z * .5 + .5, 0, 1)); la = st(.004, -.004, np.abs(q2) - w) * (np.abs(z) < 1); c, a = over(c, a, ramp(np.clip(.6 - q2 / .05, 0, 1), (0, '#2f5a2c'), (1, '#a8d468')), la * a)
    rgb, al = small(c.astype(np.float32), a); put('vine_bark', rgb, al)
def leaf(X, Y, k):   # k 0..1: rolled, open, dry. The stem is below, the tip above
    o = st(0, .42, k); dry = st(.80, 1.02, k); L = .30 + 1.32 * o * (1 - .22 * dry); u = (.86 - Y) / L; bend = .20 * (1 - o) * np.sin(u * 3.2) + .10 * u ** 2 + .22 * dry * u ** 2; q = X - bend; W = (.07 + .47 * o * (1 - .55 * dry)) * np.sin(np.pi * np.clip(u, 0, 1) ** .62) ** .8 * (1 + .05 * np.sin(u * 46)) + 1e-4; z = q / W; a = st(1, .96, np.abs(z)) * (u > .0) * (u < 1)
    vein = np.abs(((u * 9 - np.abs(z) * 2.0) % 1) - .5) * 2; lt = .56 - .20 * np.sign(z) * np.clip(np.abs(z) * 2.2, 0, 1) + .12 * vein - .10 * np.abs(z) + .22 * (1 - u) * (z < 0); c = ramp(lt, (0, '#163820'), (.35, '#2f6a34'), (.65, '#5fa046'), (.9, '#a8d468'), (1, '#e0f5a0')); cd = ramp(lt, (0, '#2c1a10'), (.5, '#7a5428'), (1, '#c89a50')); c = c * (1 - dry[..., None] if np.ndim(dry) else 1 - dry) + cd * dry; rib = st(.020, .010, np.abs(q)) * (u > -.12) * (u < .97); return over(c, a, C('#d8eaa0') * np.ones(3) * (1 - .4 * dry) + 0 * c, rib)
@tex
def leaf_unfold():
    x, y = xy(512); fr = [small(*leaf(x, y, i / 15)) for i in range(16)]; put('leaf_unfold', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
def petalc(x, y, px, py, an, L, W, fold, tint):  # one petal from its root; fold 0..1 = seen from the side
    c0, s0 = np.cos(an), np.sin(an); u = ((x - px) * c0 + (y - py) * s0) / L; v = (-(x - px) * s0 + (y - py) * c0) / L; w = W * np.clip(np.sin(np.pi * np.clip(u, 0, 1) ** .72), 0, 1) ** .62 * (1 - .55 * fold) * (1 - .22 * np.exp(-((u - 1) / .07) ** 2) * 0) + 1e-4; tip = .06 * np.exp(-(v / .05) ** 2); z = v / w; a = st(1, .955, np.abs(z)) * (u > 0) * (u < 1 - tip)
    li = -.6 * np.sin(an) * .3 + .52 + .26 * np.clip(u, 0, 1) + .14 * z * np.sign(np.cos(an)) - .05 * np.abs(np.sin(z * 7)) * st(.95, .3, u) - .10 * np.exp(-(z / .10) ** 2) + .16 * st(.86, .98, np.abs(z)); c = ramp(li + tint, (0, '#3c0a3a'), (.3, '#7c1a62'), (.55, '#c8388c'), (.78, '#f07cb4'), (1, '#ffd8ea')); return c, a
@tex
def bloom():
    x, y = xy(512); fr = []; r = rng(5); J = r.uniform(-.08, .08, 40)
    for i in range(16):
        k = min(1, (i / 15) * 1.0); k = k * 1.45 if k < .46 else .667 + (k - .46) * (.333 / .54); o = st(.05, .60, k); go = st(.78, 1.05, k); c, a = np.zeros((512, 512, 3), np.float32), np.zeros((512, 512), np.float32); cy = .26 - .24 * o
        for j in range(5): an = -np.pi / 2 + (j - 2) * (.35 + .55 * o) + np.pi * o * (j % 2) * .0; pc, pa = petalc(x, y, 0, cy + .06, np.pi / 2 * 0 + an + (np.pi if j % 2 and o > .5 else 0), .42 + .30 * o, .26, .3, 0); g = pc[..., 1:2] * .9 + .08; pc = np.concatenate([g * .55, g * 1.0 + .14, g * .35], -1); c, a = over(c, a, pc, pa * (1 - go * .4))
        z = 0
        for cnt, ln, wd, st0, ti in ((7, .84, .42, 0., -.10), (6, .64, .40, .12, 0), (5, .42, .38, .24, .10)):
            q = st(.05 + st0, .62 + st0 * .6, k)
            for j in range(cnt):
                z += 1; full = j / cnt * TAU + ln * 3 + J[z]; clo = -np.pi / 2 + (j - (cnt - 1) / 2) * .20; d = (full - clo + np.pi) % TAU - np.pi; an = clo + d * q; dr = np.clip((k - .80 - .16 * ((z * 7) % 5) / 5) / .2, 0, 1); px, py = .16 * dr * np.cos(full), cy + .85 * dr ** 1.6 + .02 * np.sin(z); L = ln * (.50 + .50 * q) * (1 - .25 * dr); sh = petalc(x, y, px + .012, py + .02, an, L * 1.03, wd * 1.06, 1 - q, 0)[1]; c = c * (1 - .30 * gaussian_filter(sh, 5)[..., None]); pc, pa = petalc(x, y, px, py, an, L, wd, (1 - q) * .75, ti - .10 * (1 - q)); c, a = over(c, a, pc, pa * (1 - st(.7, 1, dr)))
        s = st(.42, .66, k) * (1 - st(.86, 1, k)); hr = np.hypot(x, y - cy); c, a = over(c, a, C('#6a1448') * np.ones_like(c), st(.12, .08, hr) * s)
        for j in range(17): an, rr = j * 2.4, .035 + .13 * np.sqrt(j / 17); d = np.hypot(x - rr * np.cos(an) * s, y - cy - rr * np.sin(an) * s); c, a = over(c, a, ramp(np.clip(1 - d / .030, 0, 1), (0, '#c8791a'), (.5, '#ffc83c'), (1, '#fff6b8')), st(.027, .020, d) * s)
        fr.append(small(c, a))
    put('bloom', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def petal(): x, y = xy(512); c, a = petalc(x, y, -.02, .82, -np.pi / 2 + .06, 1.62, .40, 0, .02); put('petal', *small(c.astype(np.float32), a))

# ---------- molten metal
JET = 13; _j = rng(31); PH = (np.arange(JET) + _j.uniform(-.28, .28, JET)) / JET * TAU; HJ = _j.uniform(.62, 1.0, JET); LE = _j.uniform(.75, 1.25, JET); NZ = [fbm(256, 921 + i, 4, 4) for i in range(3)]; DR = [(_j.uniform(0, TAU), _j.uniform(.5, 1.05), _j.uniform(.75, 1.35), _j.uniform(.018, .040), _j.uniform(0, .18)) for _ in range(18)]
def crown(P, k):   # distance to the metal. Two units wide, floor at 0. The wall opens like a cup, its rim is pulled into jets with a bead at the tip
    X, Y, Z = P; g = 1 - (1 - min(1, k / .80)) ** 2.6; R0 = .15 + .27 * g; r = np.sqrt(X * X + Z * Z); ph = np.arctan2(Z, X); H = np.zeros_like(r) + .20 * g; lean = 0 * r + 1.
    for j in range(JET): d = (ph - PH[j] + np.pi) % TAU - np.pi; w = np.exp(-(d / .155) ** 2); H = np.maximum(H, (.22 + (1.12 * HJ[j] - .22) * w) * g) if j else np.maximum(H, (.22 + (1.12 * HJ[j] - .22) * w) * g); lean = lean + (LE[j] - 1) * w
    yy = np.clip(Y, 0, 2); rw = R0 + lean * (.10 * yy + .30 * yy ** 2.0) * (.6 + .5 * g); n = look(NZ[0], ph / TAU * 2, Y * .9 - k * .3); th = (.030 + .030 * np.exp(-yy * 5)) * np.sqrt(np.clip((H - Y) / np.maximum(H, .02), 0, 1)) + .006 * n; d1 = (np.abs(r - rw) - th) * .80; d1 = np.where(Y > H, np.sqrt(np.maximum(Y - H, 0) ** 2 + np.maximum(np.abs(r - rw), 0) ** 2) * .8, d1)
    d2 = np.sqrt(np.maximum(r - R0 * 1.10, 0) ** 2 * .6 + Y ** 2) - .055 - .012 * n; h = np.clip(.5 + .5 * (d2 - d1) / .09, 0, 1); d = d2 * (1 - h) + d1 * h - .09 * h * (1 - h)
    for j in range(JET): hj = 1.12 * HJ[j] * g * .985; rj = R0 + LE[j] * (.10 * hj + .30 * hj ** 2) * (.6 + .5 * g); s = np.sqrt((X - rj * np.cos(PH[j])) ** 2 + (Y - hj) ** 2 + (Z - rj * np.sin(PH[j])) ** 2) - (.030 + .022 * HJ[j]) * (.6 + .4 * g); h = np.clip(.5 + .5 * (d - s) / .07, 0, 1); d = d * (1 - h) + s * h - .07 * h * (1 - h)
    for a, v, u, sz, t0 in DR:
        t = k - t0
        if 0 < t < .74: rr, yy2 = .15 + v * t * 1.05, u * t * 2.3 - 2.2 * t * t; s = np.sqrt((X - rr * np.cos(a)) ** 2 + ((Y - yy2) * .85) ** 2 + (Z - rr * np.sin(a)) ** 2) - sz * (1 - .5 * t); d = np.minimum(d, s) if yy2 > 0 else d
    return d
def metal(a):
    k, cool, n = a; x, y = xy(n); el = .17; ce, se = np.cos(el), np.sin(el); U, Vv = x * 1.02, (.86 - y) * .82 - .06; o = np.stack([U, Vv * ce + se * 2.2, -Vv * se + 2.2 * ce]).reshape(3, -1).astype(np.float32); d0 = np.array([0, -se, -ce], np.float32)[:, None]; t = np.full(o.shape[1], .75, np.float32); live = np.arange(o.shape[1]); hit = np.zeros(o.shape[1], bool)
    for s in range(64 if n < 900 else 150):
        if not len(live): break
        d = crown(o[:, live] + d0 * t[live], k); t[live] += np.maximum(d, .0015) * (.92 if n < 900 else .5); ok = d < .003; hit[live[ok]] = True; live = live[~ok & (t[live] < 3.8)]
    i = np.where(hit)[0]; P = o[:, i] + d0 * t[i]; e = .006; b = crown(P, k); G = np.stack([crown(P + np.array(v, np.float32)[:, None] * e, k) - b for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]); G /= np.linalg.norm(G, axis=0) + 1e-6; Rf = d0 - 2 * (G * d0).sum(0) * G; f = 1 - np.clip(-(G * d0).sum(0), 0, 1); ry = Rf[1]; r = np.hypot(P[0], P[2]); ph = np.arctan2(P[2], P[0]); inside = (G[0] * P[0] + G[2] * P[2] < 0)
    env = .20 + .60 * st(.05, .75, ry) + .55 * np.exp(-((ry - .16) / .07) ** 2) + .16 * st(-.2, -.9, ry) + .35 * np.exp(-((Rf[0] + .62) / .16) ** 2); env = env * (1 - .45 * inside * st(.6, .0, P[1])) + .30 * f ** 3; n1, n2, n3 = look(NZ[1], ph / TAU * 3, P[1] * 1.5), look(NZ[2], ph / TAU * 6 + .3, P[1] * 3.1), look(NZ[0], ph / TAU * 4 + .1, P[1] * 2.2)
    steel = ramp(np.clip(env, 0, 1.1), (0, '#0c1018'), (.22, '#2a3240'), (.5, '#6c788c'), (.8, '#b4c0d2'), (1.1, '#ffffff')); temper = ramp(np.clip(.5 + .28 * n1 - .3 * P[1], 0, 1), (0, '#4a68b8'), (.4, '#7a4a9a'), (.7, '#c08a3c'), (1, '#8a8ea0')); m = (.34 * st(-.2, 1.1, n1))[:, None]; steel = steel * (1 - m) + steel * temper * 1.9 * m; steel = steel * (.92 + .08 * n2[:, None])
    thick = np.exp(-P[1] * 2.0) + .35 * inside; T = 1.02 - .30 * P[1] * (1 - .3 * k) + .10 * n1 - .22 * f + .10 * env - 1.35 * cool ** .8 + .42 * cool * thick; crack = np.exp(-(np.abs(n3) / (.17 - .10 * cool)) ** 1.5); T = T + crack * .52 * cool * (1 - cool) * 2.2 * st(1, .4, cool) - st(0, .3, cool) * .10 * (n2 > .2); T = np.clip(T, 0, 1); hot = HEAT(T); w = st(.10, .36, T)[:, None]; col = steel * (1 - w) + (hot * (.82 + .30 * env[:, None])) * w + (steel - .5).clip(0) * w * .5
    rgb = np.zeros((n * n, 3), np.float32); al = np.zeros(n * n, np.float32); rgb[i] = col; al[i] = 1; return rgb.reshape(n, n, 3), al.reshape(n, n)
def crowns(name, args):
    with Pool(4) as p: fr = p.map(metal, args, 1)
    fr = [small(*f) for f in fr]; e = xy(256); e = st(.99, .94, np.abs(e[0])) * st(.995, .95, np.abs(e[1])); put(name, book([f[0] for f in fr], 4), book([f[1] * e for f in fr], 4))
F['metal_crown'] = lambda: crowns('metal_crown', [((i + 1) / 16, 0, 512) for i in range(16)]); F['metal_cool'] = lambda: crowns('metal_cool', [(1, (i / 15) ** 1.1, 512) for i in range(16)]); F['metal_still'] = lambda: put('metal_still', *small(*metal((1, 1, 1024))))
def cells(n, s, cnt, per=False):  # distance to the two next points: borders of a skin that breaks
    from scipy.spatial import cKDTree
    p = rng(s).uniform(-1, 1, (cnt, 2)); q = np.concatenate([p + (i * 2, j * 2) for i in (-1, 0, 1) for j in (-1, 0, 1)]); x, y = xy(n); d, _ = cKDTree(q).query(np.stack([x, y], -1).reshape(-1, 2), k=2); d = d.reshape(n, n, 2); return d[..., 1] - d[..., 0]
@tex
def molten_pool():
    n = 512; x, y = xy(n); r, t = np.hypot(x, y), np.arctan2(y, x); w = [fbm(n, 931 + i, 3 + 3 * i, 4) for i in range(3)]; ce = cells(n, 9, 70) + .006 * w[2]; fr = []
    lob = .10 * np.sin(3 * t + 1) + .07 * np.sin(5 * t + 2) + .05 * np.sin(9 * t) + .035 * w[1]
    for i in range(16):
        k = i / 15; R = .22 + .62 * (1 - (1 - k) ** 4); e = R * (1 + lob * (.3 + .7 * k)) - r; a = st(0, .012, e); c = np.clip((k - .12) / .88, 0, 1); T = 1.05 - .95 * c ** .7 + .12 * w[0] - .25 * st(.25, 0, e) + .20 * (1 - r) * (1 - c); cr = np.exp(-(np.maximum(ce, 0) / (.036 - .020 * c)) ** 1.4); T = np.clip(T + cr * 1.5 * c * (1 - c) ** .75, 0, 1); bump = np.clip(.42 + 1.6 * (np.roll(w[1], 5, 0) - w[1]) * .3 + .10 * w[2] - .3 * cr, 0, 1); crust = ramp(bump, (0, '#14141a'), (.5, '#3c4048'), (1, '#a4acb8')); q = st(.12, .40, T)[..., None]; col = crust * (1 - q) + HEAT(T) * q; rim = np.exp(-((e - .012) / .014) ** 2); col = col + rim[..., None] * (.35 * (1 - q)); fr.append(small(col.astype(np.float32), a * st(1, .9, np.maximum(np.abs(x), np.abs(y)))))
    put('molten_pool', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def magma_crack():
    n, m = 512, 2048; x, y = xy(n, m); v = (y + 1) / 2; pn = fbm(512, 941, 5, 5); h = lambda s, f: look(pn, v * 0 + s, v * f) ; path = .13 * h(.1, 2) + .05 * h(.4, 5); wd = .085 + .05 * np.clip(h(.7, 3), -1, 1.5); d = np.abs(x - path) - wd * (.6 + .4 * np.abs(np.sin(v * TAU * 6)))
    r = rng(8)
    for i in range(9):
        c0 = (i + .5) / 9; s = 1 if i % 2 else -1; L = r.uniform(.35, .7); dv = (v - c0 + .5) % 1 - .5; u = (x - path) * s / L; mid = r.choice([-1, 1]) * (.10 * u + .012 * np.sin(u * 13 + i)); d = np.minimum(d, np.where((u > -.1) & (u < 1), np.abs(dv - mid) * 4 - .055 * np.clip(1 - u, 0, 1), 9))
    e = d + .015 * look(pn, x * .5, v * 4); core = np.clip(1 - (e + .10) / .10, 0, 1); T = np.clip(.42 + .75 * np.clip(-e / .09, 0, 1), 0, 1); a = st(.012, -.004, e); halo = np.exp(-np.clip(e, 0, 9) / .07) * .75 * st(1, .7, np.abs(x)); rock = st(.10, .02, e) * (1 - a); c = HEAT(T); c2, a2 = C('#ff5a10') * np.ones_like(c), halo; cr = C('#141016') * np.ones_like(c); cc, aa = over(c2, a2, cr, rock * .72 * st(.0, .5, look(pn, x + .3, v * 6) + .4)); cc, aa = over(cc, aa, c, a); put('magma_crack', *small(cc.astype(np.float32), aa))

# ---------- sound
@tex
def press_arc():   # flies to the right
    n = 1024; x, y = xy(n); cx = -1.02; r = np.hypot(x - cx, y * .98); an = np.abs(np.arctan2(y, x - cx)); R = 1.78; w = np.clip(1 - (an / .58) ** 2, 0, 1); f = st(.60, .30, an); L = lambda o, s: np.exp(-((r - R - o) / s) ** 2); c = np.zeros((n, n, 3)); a = np.zeros((n, n))
    body = np.exp(-np.clip(R - r, 0, None) / (.30 * w + .01)) * (r < R) * .52 * f; streak = .5 + .5 * np.sin(an * 210 + 3 * np.sin(an * 37)); c, a = over(c, a, C('#bfe9ff') * np.ones((n, n, 1)), body * (.55 + .45 * streak * st(R - .4, R - .1, r)))
    c, a = over(c, a, C('#15203a') * np.ones((n, n, 1)), L(-.055, .016) * .75 * f); 
    for o, h, k in ((.022, '#46e0ff', .9), (-.030, '#ff7ad0', .6), (0, '#ffffff', 1), (-.115, '#dff6ff', .7), (-.19, '#dff6ff', .4)): c, a = over(c, a, C(h) * np.ones((n, n, 1)), L(o, (.013 + .012 * w) if o == 0 else .013) * k * f)
    put('press_arc', *small(c.astype(np.float32), a))
def chladni(no, n_, m_, sg, cnt):
    r = rng(60 + no); N = cnt * 14; X, Y = r.uniform(-1, 1, (2, N)); p, q = (X + 1) / 2 * np.pi, (Y + 1) / 2 * np.pi; f = np.cos(n_ * p) * np.cos(m_ * q) + sg * np.cos(m_ * p) * np.cos(n_ * q); g = np.hypot(np.gradient(np.zeros(2))[0] + n_, m_) * .5; keep = r.uniform(0, 1, N) < np.exp(-(np.abs(f) / (.05 + .012 * g * .3)) ** 1.3) * st(1.0, .86, np.hypot(X, Y)) + .003 * (np.hypot(X, Y) < .97); X, Y = X[keep], Y[keep]; n = 1024; im = np.zeros((n, n)); al = np.zeros((n, n)); px, py = ((X + 1) / 2 * n).astype(int), ((Y + 1) / 2 * n).astype(int); v = r.uniform(.62, 1, len(px)); o = np.argsort(v)
    sh = np.zeros((n, n)); np.add.at(sh, (np.clip(py + 2, 0, n - 1), np.clip(px + 2, 0, n - 1)), 1); d = np.zeros((n, n)); np.add.at(d, (py, px), 1); hill = gaussian_filter(d, 3.2); hl = np.clip((np.roll(hill, 2, 0) - hill) * -1.2 + (np.roll(hill, 2, 1) - hill) * -1.2, -.3, .3)
    for dx, dy, k in ((0, 0, 1.), (1, 0, .9), (0, 1, .86), (1, 1, .74)): im[np.clip(py[o] + dy, 0, n - 1), np.clip(px[o] + dx, 0, n - 1)] = v[o] * k; al[np.clip(py + dy, 0, n - 1), np.clip(px + dx, 0, n - 1)] = 1
    c = ramp(np.clip(im + hl, 0, 1), (0, '#5a4a34'), (.5, '#c8a878'), (.85, '#f6e2b4'), (1, '#fffaf0')); s = np.clip(gaussian_filter(sh, 1.6) * 1.1, 0, .55); c, a = over(np.zeros((n, n, 3)) + C('#08070c'), s, c, al); put(f'chladni_{no}', c.astype(np.float32), a)
F['chladni_1'] = lambda: chladni(1, 1, 4, 1, 60000); F['chladni_2'] = lambda: chladni(2, 3, 5, -1, 78000); F['chladni_3'] = lambda: chladni(3, 5, 8, 1, 110000)
@tex
def tone_ring():
    n = 2048; x, y = xy(n); r, t = np.hypot(x, y), np.arctan2(y, x); amp = .062 * (.35 + .65 * np.abs(np.sin(3 * t + .5) * np.sin(5 * t))) ; w1 = .80 + amp * np.sin(96 * t); w2 = .80 - amp * .8 * np.sin(96 * t + .6); g1 = 1 / np.sqrt(1 + (amp * 96 * np.cos(96 * t) / .8) ** 2); l = lambda q, s: np.exp(-(np.abs(q) / s) ** 1.7); a = l((r - w1) * np.maximum(g1, .22), .0052) + .5 * l((r - w2) * np.maximum(g1, .22), .0034) + .32 * l(r - .80, .0028) + .20 * np.exp(-((r - .80) / .07) ** 2) + .5 * l(r - .905, .0026); put('tone_ring', *small(np.ones((n, n, 3), np.float32), a, 4) if False else small(np.ones((n, n, 3), np.float32), np.clip(a, 0, 1)))

# ---------- time
def ink(n, f): im = Image.new('L', (n, n), 0); f(ImageDraw.Draw(im), n / 2); return np.asarray(im, np.float32) / 255
def gearp(d, c, x, y, r, teeth, rot, fill, dp=.12): d.polygon([(c + x * c + r * c * (1 + dp * (s in (1, 2))) * np.cos(rot + (i + (-.30, -.18, .18, .30)[s]) / teeth * TAU), c + y * c + r * c * (1 + dp * (s in (1, 2))) * np.sin(rot + (i + (-.30, -.18, .18, .30)[s]) / teeth * TAU)) for i in range(teeth) for s in range(4)], fill=fill)
@tex
def clock_dial():
    n = 2048
    def f(d, c):
        ring = lambda r, w: d.ellipse([c - r * c, c - r * c, c + r * c, c + r * c], outline=255, width=int(w * c)); P = lambda r, a: (c + r * c * np.sin(a), c - r * c * np.cos(a)); ring(.955, .010); ring(.925, .004); ring(.78, .005); ring(.52, .008); ring(.485, .003); ring(.13, .008)
        for i in range(60): a = i / 60 * TAU; d.line([P(.785, a), P(.84 if i % 5 else .915, a)], fill=255, width=int((.006 if i % 5 else .016) * c))
        for i in range(240): a = i / 240 * TAU; d.line([P(.935, a), P(.95, a)], fill=200, width=3)
        for i, s in enumerate(['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):  # numbers out of strokes, feet towards the middle
            a = i / 12 * TAU; w = {'I': .026, 'V': .062, 'X': .062}; tot = sum(w[q] for q in s); u = -tot / 2
            for q in s:
                m = u + w[q] / 2; u += w[q]; h = .058; T = lambda px, py: P(np.hypot(.645 + py, px), a + np.arctan2(px, .645 + py)); L = lambda x0, y0, x1, y1, k: d.line([T(x0, y0), T(x1, y1)], fill=255, width=int(k * c))
                if q == 'I': L(m, -h, m, h, .013)
                if q == 'V': L(m - .022, h, m, -h, .013); L(m + .022, h, m, -h, .006)
                if q == 'X': L(m - .022, h, m + .022, -h, .013); L(m + .022, h, m - .022, -h, .006)
            e = tot / 2 - .004; [d.line([P(np.hypot(.645 + y0, x_), a + np.arctan2(x_, .645 + y0)) for x_ in np.linspace(-e, e, 7)], fill=255, width=int(.006 * c)) for y0 in (-.060, .060)]
        for i in range(24): a = i / 24 * TAU; d.polygon([P(.50 if i % 2 else .47, a), P(.24, a + .06), P(.16, a), P(.24, a - .06)], outline=255 if i % 2 == 0 else 150)
        for i in range(12): a = i / 12 * TAU; q = P(.735, a + TAU / 24); d.ellipse([q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7], fill=255)
    a = ink(n, f); a = np.clip(a + .55 * gaussian_filter(a, 7) + .5 * gaussian_filter(a, 22), 0, 1); put('clock_dial', *small(np.ones((n, n, 3), np.float32), a))
@tex
def clock_hand():   # turns around the middle of the picture, points up
    def f(d, c):
        P = lambda x, y: (c + x * c, c - y * c); d.polygon([P(-.016, 0), P(-.012, .52), P(-.052, .60), P(0, .93), P(.052, .60), P(.012, .52), P(.016, 0)], fill=255); d.ellipse([*P(-.075, .47), *P(.075, .32)], outline=255, width=int(.02 * c)); d.polygon([P(-.02, 0), P(-.045, -.20), P(0, -.27), P(.045, -.20), P(.02, 0)], fill=255); d.ellipse([*P(-.055, .055), *P(.055, -.055)], fill=255); d.polygon([P(-.018, .63), P(0, .84), P(.018, .63), P(0, .60)], fill=0); d.ellipse([*P(-.02, .02), *P(.02, -.02)], fill=0)
    a = ink(1024, f); a = np.clip(a + .5 * gaussian_filter(a, 9), 0, 1); put('clock_hand', *small(np.ones((1024, 1024, 3), np.float32), a))
@tex
def gear():
    n = 1024; m = ink(n, lambda d, c: (gearp(d, c, 0, 0, .80, 16, 0, 255), d.ellipse([c * .40, c * .40, c * 1.60, c * 1.60], fill=0), [d.line([(c, c), (c + .64 * c * np.cos(i * TAU / 6), c + .64 * c * np.sin(i * TAU / 6))], fill=255, width=int(.10 * c)) for i in range(6)], d.ellipse([c * .80, c * .80, c * 1.20, c * 1.20], fill=255), d.ellipse([c * .92, c * .92, c * 1.08, c * 1.08], fill=0))); h = gaussian_filter(m, 5); lt = np.clip(.55 + 5.5 * (np.roll(h, 4, 0) - h) * -1 + 5.5 * (np.roll(h, 4, 1) - h) * -1, 0, 1); x, y = xy(n); lt = lt + .10 * np.sin(np.hypot(x, y) * 90) * .4; put('gear', *small(ramp(lt, (0, '#4a3418'), (.4, '#a87a30'), (.65, '#dcb05a'), (1, '#fff2c8')).astype(np.float32), m))
@tex
def time_shell():
    n = 1024; x, y = xy(n); r, t = np.hypot(x, y), np.arctan2(y, x); l = lambda R, s: np.exp(-((r - R) / s) ** 2); tick = (np.abs(((t / TAU * 72) % 1) - .5) > .41) * st(.955, .945, r) * st(.885, .895, r) + (np.abs(((t / TAU * 12) % 1) - .5) > .465) * st(.955, .945, r) * st(.82, .83, r); c = np.ones((n, n, 3)) * C('#fff6dc'); a = np.clip(l(.962, .006) + .55 * l(.876, .003) + .75 * tick + .30 * np.exp(-np.clip(.962 - r, 0, 9) / .09) * (r < .962) + .05 * (r < .962), 0, 1); c = c * (1 - .7 * l(.975, .006)[..., None]) + C('#7fd0ff') * (.7 * l(.975, .006))[..., None]; put('time_shell', *small(c.astype(np.float32), a))
@tex
def frozen_hit():   # a blow that stands still: star, rays like cracks in glass, splinters that hang in the air
    n = 1024; x, y = xy(n); r, t = np.hypot(x, y), np.arctan2(y, x); g = rng(12); a = np.zeros((n, n)); v = np.ones((n, n)) * .9; star = lambda k, rot, ln, w: np.max([st(1, .8, np.abs(-x * np.sin(rot + i * np.pi / k) + y * np.cos(rot + i * np.pi / k)) / (w * np.clip(1 - np.abs(x * np.cos(rot + i * np.pi / k) + y * np.sin(rot + i * np.pi / k)) / ln[i % len(ln)], 1e-4, 1) ** 1.4)) for i in range(k)], 0); a = np.maximum(a, star(6, .3, (.93, .55, .74), .070)); a = np.maximum(a, .85 * star(9, .1, (.50, .66, .42), .018))
    for i in range(7): an = i / 7 * TAU + g.uniform(-.2, .2); R = g.uniform(.34, .62); d = np.abs((t - an + np.pi) % TAU - np.pi); a = np.maximum(a, .8 * np.exp(-((r - R) / .006) ** 2) * st(.42, .3, d))
    for i in range(26): an, R, s, q = g.uniform(0, TAU), g.uniform(.38, .90), g.uniform(.02, .06), g.uniform(0, TAU); dx, dy = x - R * np.cos(an), y - R * np.sin(an); p, w = dx * np.cos(q) + dy * np.sin(q), -dx * np.sin(q) + dy * np.cos(q); m = st(.004, -.004, np.maximum(np.abs(p) * .6 + np.abs(w) * 1.6, np.abs(w) * 2 - p * .5) - s); v = np.where(m > .5, .62 + .38 * (w > 0), v); a = np.maximum(a, m)
    h = np.exp(-(r / .10) ** 2); a = np.clip(a + h + .14 * np.exp(-(r / .40) ** 2), 0, 1); put('frozen_hit', *small(ramp(np.clip(v * .8 + h, 0, 1), (0, '#6a4a20'), (.5, '#e8b85a'), (.8, '#ffeab8'), (1, '#ffffff')).astype(np.float32), a * st(1, .93, r)))
if __name__ == '__main__': A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
