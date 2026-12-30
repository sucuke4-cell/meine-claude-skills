#!/usr/bin/env python3
"""veil_textures.py <out folder> [name ...]: pictures for Veils.luau (smoke, wind, cloth). Painted in colour: use them with Color = white (or a tint).
  veil_puff_a/_b   4 x 4: a ball of smoke with real depth: it swells, rolls, is eaten from the thin places and ends as threads
  veil_limb_a/_b, veil_trunk, veil_head  256 x 384: a piece of smoke with round ends, its wind side hangs in threads. A man of smoke is put together out of them (one beam per limb)
  veil_curl        4 x 4: a push goes through smoke, both sides roll up (two-dimensional air simulation) | veil_floor: fog on the floor from above | veil_eyes | veil_thread
  gust_wall        512 x 1024, closes along its length: hair-thin strokes of air, for the walls of the whirl | gust_line 128 x 1024: one stroke of air, split at the end, gust_dash = the same in a square for particles, gust_band = without ends
  gust_skirt       dust ring at the foot of a whirl, from above
  silk_face, silk_back   512 x 512, close along the length: red silk with a woven golden edge, golden lining | silk_end: the end with a fringe
Smoke is computed: a cloud out of 3D noise, light walks through it from the upper left (numba). About 40 s for all."""
import sys, os, numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from PIL import Image, ImageDraw
from wonder_textures import A, st, fbm, rng, xy, put, small, look as pick, ramp, over, C, TAU, book
F = {}
def tex(f): F[f.__name__] = f; return f

# ---------- smoke with depth
@njit(parallel=True, fastmath=True)
def light(d, sig, L, wrap):   # x, y (down), z (away from the camera): brightness and cover. wrap = the picture closes in y
    X, Y, Z = d.shape; sh = np.zeros_like(d)
    for i in prange(X):
        for j in range(Y):
            for k in range(Z):
                if d[i, j, k] < .004: continue
                s = 0.; x, y, z = float(i), float(j), float(k)
                for q in range(30):
                    x += L[0] * 2; y += L[1] * 2; z += L[2] * 2; b = int(y) % Y if wrap else int(y)
                    if x < 0 or z < 0 or b < 0 or x > X - 1 or b > Y - 1 or z > Z - 1: break
                    s += d[int(x), b, int(z)] * 2
                sh[i, j, k] = np.exp(-sig * .85 * s) * .66 + .22 * np.exp(-sig * .16 * s) + .12 * (1 - j / Y)
    im = np.zeros((X, Y), np.float32); al = np.zeros((X, Y), np.float32)
    for i in prange(X):
        for j in range(Y):
            T = 1.; c = 0.
            for k in range(Z):
                a = 1 - np.exp(-sig * d[i, j, k])
                if a > 1e-4: c += T * a * sh[i, j, k]; T *= 1 - a
                if T < .003: break
            im[i, j] = c; al[i, j] = 1 - T
    return im, al
SUN = np.array([-.60, -.74, -.30], np.float32)
_v = {}
def vol(seed, n=64):   # noise volume that closes on all sides
    if seed not in _v: r = np.random.default_rng(seed); _v[seed] = [(lambda q: (q / q.std()).astype(np.float32))(gf(r.standard_normal((n, n, n)), s, mode='wrap')) for s in (3.4, 1.7, .85)]
    return _v[seed]
def noise3(seed, x, y, z, f=1., g=(1., .55, .32)): return sum(k * map_coordinates(q, [(x * f * m) % 64, (y * f * m) % 64, (z * f * m) % 64], order=1, mode='grid-wrap') for q, k, m in zip(vol(seed), g, (1., 1.3, 1.7)))
SMOKE = lambda v: ramp(v, (0, '#3d3860'), (.22, '#6a6492'), (.48, '#a9a2c4'), (.74, '#e2d9e6'), (1, '#fffaf2'))
def shade(im, al): v = np.clip(im / np.maximum(al, .02), 0, 1); return SMOKE(np.clip(v * 1.22 - .04, 0, 1))
def puff(seed):
    n = 128; g = (np.mgrid[0:n, 0:n, 0:n].astype(np.float32) + .5) / n * 2 - 1; x, y, z = g; r = np.random.default_rng(seed); B = [(r.uniform(-.34, .34), r.uniform(-.26, .30), r.uniform(-.3, .3), r.uniform(.26, .44)) for _ in range(9)]; fr = []
    for i in range(16):
        k = i / 15; grow = 1 - (1 - min(1, k / .30)) ** 2.2; s = .46 + .62 * grow + .12 * k; X, Y, Z = x / s, (y + .10 * k) / s, z / s; an = .9 * k * np.exp(-1.2 * (X * X + Y * Y)); X, Y = X * np.cos(an) - Y * np.sin(an), X * np.sin(an) + Y * np.cos(an)   # rolls inward
        d = np.full_like(x, 9.)
        for a, b, c, q in B: m = np.sqrt((X - a) ** 2 + (Y - b) ** 2 + (Z - c) ** 2) - q; h = np.clip(.5 + .5 * (d - m) / .16, 0, 1); d = d * (1 - h) + m * h - .16 * h * (1 - h)
        w = noise3(seed + 1, X * 9 + 3, Y * 9, Z * 9 + 11 * k); bil = np.abs(noise3(seed + 2, X * 10 + .6 * w, Y * 10 - 6 * k, Z * 10, .95, (1., .34, .20))); d = d - .20 * np.minimum(bil, 1.6) + .07 - .02 * w
        eat = max(0, (k - .42) / .58); hole = noise3(seed + 3, X * 11 + 2.2 * w, Y * 11 + 2.2 * w - 8 * k, Z * 11, 1.1); body = np.clip(-d * 13, 0, 1) * np.clip(1.1 - eat * 2.6 + hole * (.25 + .75 * eat) * (eat > 0) * 1.2, 0, 1) * (1 - .45 * eat); edge_ = st(1, .86, np.maximum(np.maximum(np.abs(x), np.abs(y)), np.abs(z)))
        im, al = light((body * edge_).astype(np.float32), .30 * (1 - .35 * eat), SUN, False); up = lambda q: np.clip(np.asarray(Image.fromarray(q.T).resize((256, 256), Image.BICUBIC)), 0, 1); im, al = up(im), up(al); al = al * (1 - st(.90, 1.04, k)); fr.append((shade(im, al), al))
    return fr
for nm, sd in (('a', 41), ('b', 57)): F['veil_puff_' + nm] = lambda sd=sd, nm=nm: (lambda fr: put('veil_puff_' + nm, book([f[0] for f in fr], 4), book([f[1] for f in fr], 4)))(puff(sd))
def limb(nm, seed, shape='limb'):
    X_, Y_, Z_ = 112, 168, 96; x, y, z = np.mgrid[0:X_, 0:Y_, 0:Z_].astype(np.float32); x = (x + .5) / X_ * 2 - 1; y = ((y + .5) / Y_ * 2 - 1) * 1.5; z = (z + .5) / Z_ * 2 - 1; q = np.maximum(0, np.abs(y) - .66); rad = .62; sx = 1.
    if shape == 'trunk': rad = .62; sx = np.interp(y, (-1.2, -.7, .2, 1.2), (.80, .74, .92, 1.0)); q = np.maximum(0, np.abs(y) - .72)   # broad at the shoulders, narrow at the hips
    if shape == 'head': rad = .74; q = y * .92 + .10; sx = 1.
    x0 = x; x = x * sx; w = noise3(seed, x * 8, y * 8, z * 8); bil = np.abs(noise3(seed + 1, x * 8 + .6 * w, y * 8, z * 8, 1.05, (1., .34, .20))); d = np.sqrt(x * x + q * q + z * z) - rad - .17 * np.minimum(bil, 1.6) + .04 - .02 * w
    wind = st(.15, .95, x); hole = noise3(seed + 2, x * 5 + 1.5 * w, y * 14 + 1.5 * w, z * 7, 1.2); body = np.clip(-(d - .22 * wind) * 12, 0, 1) * np.clip(1.2 - wind * 1.5 + hole * wind * 1.1, 0, 1) * st(1, .84, np.abs(x0)) * st(1.5, 1.30, np.abs(y)); im, al = light(body.astype(np.float32), .32, SUN, False)
    up = lambda q: np.clip(np.asarray(Image.fromarray(q.T).resize((256, 384), Image.BICUBIC)), 0, 1); im, al = up(im), up(al); put('veil_limb_' + nm if shape == 'limb' else 'veil_' + nm, shade(im, al), al)
for nm, sd in (('a', 71), ('b', 83)): F['veil_limb_' + nm] = lambda nm=nm, sd=sd: limb(nm, sd)
F['veil_trunk'] = lambda: limb('trunk', 95, 'trunk'); F['veil_head'] = lambda: limb('head', 107, 'head')
@tex
def veil_curl():   # push from the left through a bank of smoke: air with FFT, the smoke is carried along
    n = 384; r = rng(3001); y, x = (np.mgrid[0:n, 0:n].astype(np.float32) + .5) / n * 2 - 1; f = fbm(n, 3002, 5, 5); dens = np.clip(1.4 * np.exp(-(np.abs(y) / .34) ** 4) * np.exp(-((x + .30) / .46) ** 4) * (.72 + .55 * f), 0, 1.5) * st(-.25, .35, f + .9 - 1.5 * np.hypot((x + .3) / .62, y / .42)); grain = fbm(n, 3003, 9, 5); u, v = 0 * x, 0 * x; kx = np.fft.fftfreq(n)[None] * n; ky = np.fft.fftfreq(n)[:, None] * n; k2 = kx ** 2 + ky ** 2; k2[0, 0] = 1; damp = np.exp(-k2 * 2.2e-5)
    gy, gx = np.mgrid[0:n, 0:n].astype(np.float32); fr = []; hold = dens.copy()
    for i in range(16):
        for _ in range(6):
            s = i * 6 + _
            if s < 16: px = -.95 + .05 * s; g = np.exp(-((x - px) / .15) ** 2 - ((y - .015) / .11) ** 2); u += 1.7 * g; v += .3 * g * f; dens = dens * (1 - .55 * np.exp(-((x - px) / .10) ** 2 - ((y - .015) / .10) ** 2))
            U, W = np.fft.fft2(u) * damp, np.fft.fft2(v) * damp; dv = (kx * U + ky * W) / k2; u, v = np.real(np.fft.ifft2(U - kx * dv)), np.real(np.fft.ifft2(W - ky * dv)); q = [gy - v * 1.35, gx - u * 1.35]; u, v, dens = (map_coordinates(m, q, order=1, mode='grid-wrap') for m in (u, v, dens))
        t = i / 15; e = np.clip((dens - .50 * max(0, t - .35)) * 1.25, 0, 1); h = 1.5 * gf(e, 6) + gf(e * (1 + .30 * grain * (1 - .6 * t)), 2.0); lx, ly = np.gradient(h, axis=1), np.gradient(h, axis=0); lt = np.clip(.50 + 8.5 * (.6 * lx + .75 * ly) + .10 * (e - .5), 0, 1); al = st(.03, .55, e) * st(1, .90, np.abs(x)) * st(1, .90, np.abs(y)) * (1 - st(.86, 1.02, t)); rs = lambda q: np.clip(np.asarray(Image.fromarray(q.astype(np.float32)).resize((256, 256), Image.LANCZOS)), 0, 1); fr.append((SMOKE(rs(lt)), rs(al)))
    put('veil_curl', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4)); put('veil_curl_l', book([f[0][:, ::-1] for f in fr], 4), book([f[1][:, ::-1] for f in fr], 4))
@tex
def veil_thread():   # a few hairs of smoke that lie in each other and open towards the top
    n, m = 512, 2048; x, y = xy(n, m); v = 1 - (y + 1) / 2; r = rng(3015); a = 0 * x; lt = 0 * x
    for j in range(9): c = (.05 + .42 * v ** 1.3) * np.sin(v * (7 + .5 * j) + .25 * j) + .10 * v * np.sin(v * 17 + j); w = .018 + .05 * v * r.uniform(.5, 1.4); q = np.exp(-np.abs((x - c) / w) ** 2) * r.uniform(.4, .95); a = np.maximum(a, q); lt = np.maximum(lt, q * (.8 - .3 * (x - c) / w * .5))
    put('veil_thread', *small(SMOKE(np.clip(.45 + .5 * lt, 0, 1)), a * st(0, .04, v) * st(1, .55, v)))
@tex
def veil_floor():
    n = 1024; x, y = xy(n); r = np.hypot(x, y); t = np.arctan2(y, x); f1, f2 = fbm(512, 3011, 4, 6), fbm(512, 3012, 7, 5); u, v = x * .5 + .10 * np.sin(3 * r + t), y * .5; w = pick(f2, u + .3, v); f = pick(f1, u + .05 * w, v + .05 * w); a = st(-.9, 1.1, f + .8 * (1 - r)) * st(1.0, .35, r + .10 * f) ** 1.3 * .92; lt = np.clip(.60 + .22 * (pick(f1, u + .05 * w - .008, v + .05 * w - .010) - f) * 4 + .08 * f, 0, 1); put('veil_floor', *small(SMOKE(lt), a))
@tex
def veil_eyes():   # two slits of ember in dark hollows
    x, y = xy(512, 256); q = lambda e, w, h: np.minimum(*(np.hypot((x - a * .44) / w, (y - .10 * a * (x - a * .44) * 6) / h) for a in (-1, 1))); core, hollow = st(1.0, .6, q(0, .26, .20)), st(1.25, .35, q(0, .42, .62)); c = ramp(np.clip(1.5 - q(0, .26, .20), 0, 1), (0, '#e0501c'), (.5, '#ffa04a'), (1, '#fff3cf')); put('veil_eyes', *small((C('#2c2348') * (1 - core[..., None]) + c * core[..., None]).astype(np.float32), np.maximum(core, .82 * hollow)))

# ---------- air
@tex
def gust_wall():
    n, m = 1024, 2048; r = rng(3021); a = np.zeros((m, n), np.float32); lit = np.zeros((m, n), np.float32); X = (np.arange(n) + .5) / n
    f = fbm(1024, 3022, 9, 4)
    for j in range(104):   # every stroke: thin, long, runs a little uphill, pointed at both ends, hairs beside it
        big = j < 26; c = r.uniform(.05, .95); v0 = r.uniform(0, 1); L = r.uniform(.42, .92) if big else r.uniform(.16, .55); w = r.uniform(.012, .030) if big else r.uniform(.0018, .006); sl = r.uniform(.03, .09); st_ = r.uniform(.7, 1) if big else r.uniform(.35, .9); rows = np.arange(int(v0 * m), int((v0 + L) * m)); u = (rows - v0 * m) / (L * m); cu = c - sl * u + .012 * np.sin(u * 5 + j); wd = w * np.clip(np.sin(np.pi * np.clip(u, 0, 1) ** .62), 0, 1) ** .8 + 1e-5
        for row, cc, ww, uu in zip(rows % m, cu, wd, u):
            z = (X - cc) / ww; hair = 1 if not big else .62 + .38 * np.clip(1.2 * f[(row // 2) % 1024 * 0 + int(cc * 900) % 1024, (np.arange(n) // 1) % 1024] + .6, 0, 1); q = np.exp(-np.abs(z) ** 2.4) * st_ * (.35 + .65 * max(uu, 0) ** .5) * hair; a[row] = 1 - (1 - a[row]) * (1 - q); lit[row] = np.maximum(lit[row], q * (.7 + .3 * uu))
    haze = np.clip(.24 + .13 * np.repeat(np.repeat(f, 2, 0), 1, 1), 0, .5); a = np.clip(a + haze * (1 - a), 0, 1) * (st(0, .10, X) * st(1, .90, X))[None]; put('gust_wall', *small(ramp(np.clip(lit + .25, 0, 1), (0, '#7fa9b8'), (.45, '#c4e2e4'), (1, '#ffffff')).astype(np.float32), a))
@tex
def gust_line():
    n, m = 256, 2048; x, y = xy(n, m); v = (y + 1) / 2; r = rng(3031); a = 0 * x
    for j in range(19):
        c = r.normal(0, .26) if j else 0.; e = r.uniform(.5, 1) if j else 1.; s = r.uniform(0, .12) if j else 0.; w = (.20 if j == 0 else r.uniform(.020, .07)); u = np.clip((v - s) / (e - s), 0, 1); wd = w * np.clip(np.sin(np.pi * u ** .55), 0, 1) ** .9 * (1 - .55 * u) + 1e-4; mid = c * u ** .7 * (1 + .5 * v) + .05 * np.sin(v * 6 + j); a = np.maximum(a, np.exp(-np.abs((x - mid) / wd) ** 2.2) * (1 if j == 0 else r.uniform(.4, .95)) * (v > s) * (v < e))
    c, q = small(ramp(a, (0, '#b4d8dc'), (.5, '#e8f6f4'), (1, '#ffffff')), a * st(0, .02, v) * st(1, .98, v)); put('gust_line', c, q)
    w = np.zeros((512, 512, 3), np.float32) + 1; b = np.zeros((512, 512), np.float32); w[:, 224:288] = np.clip(np.asarray(c).reshape(512, 2, 64, 2, 3).mean((1, 3)), 0, 1); b[:, 224:288] = np.asarray(q).reshape(512, 2, 64, 2).mean((1, 3)); put('gust_dash', w, b)   # the same in a square (particles are always square)
@tex
def gust_band():   # the same air without ends (closes along its length): for strokes that are built out of many short beams
    n, m = 256, 1024; x, y = xy(n, m); v = (y + 1) / 2; r = rng(3037); a = .16 * np.exp(-(x / .5) ** 2)
    for j in range(17): c = r.normal(0, .30) if j else 0.; w = .13 if j == 0 else r.uniform(.016, .05); mid = c + .05 * np.sin(TAU * v * r.integers(1, 3) + j); g = .75 + .25 * np.sin(TAU * (v * r.integers(1, 3) + r.uniform())); a = np.maximum(a, np.exp(-np.abs((x - mid) / w) ** 2.2) * (1 if j == 0 else r.uniform(.35, .9) * g))
    put('gust_band', *small(ramp(a, (0, '#a8ccd8'), (.5, '#e4f4f6'), (1, '#ffffff')), a * st(1, .85, np.abs(x))))
@tex
def gust_skirt():
    n = 1024; x, y = xy(n); r = np.hypot(x, y); t = np.arctan2(y, x) / TAU; f, g = fbm(1024, 3041, 6, 5), fbm(1024, 3042, 14, 4); sp = t + .55 * r; q = pick(f, sp, r * .55) + .5 * pick(g, sp * 2, r * .5); rr = .62 + .05 * pick(f, t, .3); a = np.exp(-((r - rr) / .21) ** 2) * st(-.7, 1.3, q + .25) * st(1, .88, r) * st(.18, .42, r); lt = np.clip(.55 + .20 * q - .25 * (r - rr), 0, 1); put('gust_skirt', *small(ramp(lt, (0, '#8a7350'), (.5, '#cdb588'), (1, '#fff3d6')), a * .95))

# ---------- silk
def weave(n): y, x = np.mgrid[0:n, 0:n]; return ((x + y) % 4 < 2) * 1.
def motif(x, v):   # a woven chain of lozenges along both edges
    o = 0 * x; e = np.abs(x)
    for k, w in ((8, .046), (16, .016)): q = np.abs((v * k) % 1 - .5) * 2 / k * 4; d = np.abs(e - .775) + q * .24 * (k / 8); o = np.maximum(o, st(.007, .003, np.abs(d - w)) if k == 8 else st(w + .003, w - .003, d))
    return o
def flower(x, v):   # tone in tone in the middle: round flowers out of petals, like damask
    o = 0 * x
    for cx, cy, R0 in ((-.26, .25, .30), (.26, .75, .30), (.34, .18, .14), (-.34, .68, .14)):
        dy = ((v - cy + .5) % 1 - .5) * 2; r_, t = np.hypot(x - cx, dy), np.arctan2(dy, x - cx)
        for q, (k, f) in enumerate(((1., 8), (.62, 6), (.30, 5))): rr = R0 * k * (.80 + .20 * np.abs(np.cos(t * f / 2 + q))); o = np.maximum(o * 1., st(.012, .004, np.abs(r_ - rr))); o = np.maximum(o, .45 * st(rr, rr - .02, r_) * (.5 + .5 * np.cos(t * f)) * (r_ > R0 * k * .55))
    return o
def silk(name, base, gold, back):
    n = 1024; x, y = xy(n); v = (y + 1) / 2; f = fbm(1024, 3051, 5, 4); fold = .10 * np.sin(x * 9 + .7 * np.sin(TAU * v)) + .06 * np.sin(x * 23 + TAU * v) + .05 * pick(f, x * .5, v); lt = np.clip(.56 + fold + .02 * weave(n), 0, 1); fl = flower(x, v); lt = np.clip(lt + fl * (-.13 if not back else -.10), 0, 1); c = ramp(lt, *base); e = np.abs(x); g = np.maximum(st(.012, .006, np.abs(e - .955)) , np.maximum(st(.030, .024, np.abs(e - .905)), st(.010, .005, np.abs(e - .845)))); g = np.maximum(g, motif(x, v) * (0 if back else 1)); tw = .74 + .26 * np.sin((x * 1.2 + y) * 260); gc = ramp(np.clip(lt * .85 + .30 * (tw - .5), 0, 1), *gold); c = c * (1 - g[..., None]) + gc * g[..., None]; return c.astype(np.float32), st(1.0, .985, e) + 0 * x
RED = ((0, '#4a0416'), (.35, '#99102a'), (.62, '#d8203a'), (.85, '#f5505c'), (1, '#ffa09a')); GOLD = ((0, '#7a4a16'), (.45, '#cf9634'), (.75, '#f5cf72'), (1, '#fff5cf')); LIN = ((0, '#9a6a34'), (.4, '#dba85a'), (.7, '#f7d998'), (1, '#fff8e2'))
F['silk_face'] = lambda: put('silk_face', *small(*silk('f', RED, GOLD, 0))); F['silk_back'] = lambda: put('silk_back', *small(*silk('b', LIN, RED, 1)))
def end(name, base, gold, back):
    c, a = silk(name, base, gold, back); n = 1024; x, y = xy(n); v = (y + 1) / 2; r = rng(3061); cut = .62; band = np.maximum(st(.010, .006, np.abs(v - cut + .015)), st(.034, .028, np.abs(v - cut + .085))); lt = np.clip(.62 + .1 * np.sin(x * 9), 0, 1); c = c * (1 - band[..., None]) + ramp(lt, *gold) * band[..., None]; a = a * (v < cut); X = np.arange(n) / n
    k = np.floor((x + 1) / 2 * 34); h = np.sin(k * 12.9898 + (7 if back else 0)) * 43758.5453; h = h - np.floor(h); u = np.clip((v - cut) / (.30 + .07 * h), 0, 1); z = ((x + 1) / 2 * 34 - k - .5) * 2 + .7 * (h - .5) * u; w = .62 * (1 - .35 * u) * (1 + .5 * np.exp(-((u - .13) / .05) ** 2)); t = st(1, .8, np.abs(z) / w) * (v >= cut) * (u < 1) * (np.abs(x) < .985); tl = np.clip(.72 - .35 * z + .12 * np.sin(z * 9 + u * 30) - .25 * np.exp(-((u - .19) / .03) ** 2), 0, 1); c = np.where((v >= cut)[..., None], ramp(tl, *GOLD), c); return small(c.astype(np.float32), np.maximum(a, t).astype(np.float32))
F['silk_end'] = lambda: put('silk_end', *end('e', RED, GOLD, 0)); F['silk_end_back'] = lambda: put('silk_end_back', *end('e', LIN, RED, 1))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
