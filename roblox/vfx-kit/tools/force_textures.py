#!/usr/bin/env python3
"""force_textures.py <out folder> [name ...]: pictures for Forces.luau (sand, gravity, holy light). Painted in colour: use them with Color = white (or a tint).
  dune_flow     512 x 512, closes on all sides: a skin of running sand (rills, grains, ripples) for the walls of the pit, the pillar and the ridge
  dune_veil     512 x 1024, closes along its length: the same sand torn into strands, for falling curtains and the outside of the pillar
  dune_pit      the floor of the pit from above: arms of sand run into a dark middle | dune_still: ripples on calm sand, soft edge
  dune_puff_a/_b  4 x 4: a ball of sand and dust with real depth (same way as the smoke, heavier, it falls apart into grains)
  hole_core     1024: a black hole as light really runs round it (every ray is bent by its weight: the far side of the disc stands above and below the shadow, the side that comes towards you is brighter)
  hole_swirl    4 x 4, closes: the same rays, only the hot clumps in the disc, for over it
  press_floor   1024: floor pressed in by a great weight: rings that broke down in steps, cracks between them
  dawn_plume, dawn_covert   256 x 1024 / 256 x 512: feathers of light with real barbs (long wing feather, short cover feather)
  dawn_lance    256 x 1024: a spear of light, point at the bottom | dawn_gate: clouds that open round a light, from below | dawn_rose: light of a rose window on the floor"""
import sys, os, numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter as gf
from PIL import Image
import veil_textures as VT
from wonder_textures import A, st, fbm, rng, xy, put, small, look as pick, ramp, over, C, TAU, book
F = {}
def tex(f): F[f.__name__] = f; return f
SAND = lambda v: ramp(v, (0, '#5e3520'), (.25, '#9a6236'), (.5, '#cf9552'), (.75, '#efc484'), (1, '#fff0cc'))

# ---------- sand
def flow(n, m, seed):   # height of running sand: long soft rills, short ripples across, single grains. Closes on both sides
    f1, f2, f3 = fbm(1024, seed, 6, 5), fbm(1024, seed + 1, 12, 4), fbm(1024, seed + 2, 3, 3); u = (np.arange(n) + .5) / n; v = (np.arange(m) + .5) / m; u, v = np.meshgrid(u, v); w = .035 * pick(f3, u, v)
    rill = pick(f1, u + w, v) + .40 * pick(f2, u + w, v); rip = np.sin(TAU * (v * 9 + .9 * pick(f3, u, v) + .35 * np.sin(TAU * u))); g = np.random.default_rng(seed).standard_normal((m, n)); return u, v, rill, rip, gf(g, .6, mode='wrap')
@tex
def dune_flow():
    n = 1024; u, v, rill, rip, g = flow(n, n, 4011); h = gf(.95 * rill, (8, 6), mode='wrap') + .035 * rip * st(-.6, .6, rill); lx = np.roll(h, 1, 1) - np.roll(h, -1, 1); ly = np.roll(h, 1, 0) - np.roll(h, -1, 0); lt = np.clip(.60 + .16 * np.tanh(5 * lx) + .10 * np.tanh(5 * ly) + .05 * rill + .10 * g, 0, 1); sp = np.random.default_rng(4015).random((n, n)); lt = np.clip(lt + .28 * (sp > .985) - .22 * (sp < .02), 0, 1); put('dune_flow', *small(SAND(lt).astype(np.float32), 0 * lt + 1))
@tex
def dune_veil():
    n, m = 1024, 2048; r = rng(4021); X = (np.arange(n) + .5) / n; a = np.zeros((m, n), np.float32); lit = 0 * a; f = fbm(1024, 4022, 10, 4)
    for j in range(150):
        big = j < 42; c = r.uniform(.05, .95); v0, L = r.uniform(0, 1), r.uniform(.45, .95) if big else r.uniform(.15, .5); w = r.uniform(.016, .050) if big else r.uniform(.002, .006); s = r.uniform(.6, 1); rows = np.arange(int(v0 * m), int((v0 + L) * m)); u = (rows - v0 * m) / (L * m); cu = c + .012 * np.sin(u * 6 + j) + .006 * np.sin(u * 19 + 2 * j); wd = w * np.clip(np.sin(np.pi * np.clip(u, 0, 1) ** .7), 0, 1) ** .7 * (1 + .30 * np.sin(u * 31 + j)) + 1e-5
        for row, cc, ww in zip(rows % m, cu, wd): z = (X - cc) / ww; q = np.exp(-np.abs(z) ** 3.0) * s; lit[row] = np.where(q > a[row], np.clip(.62 - .30 * z, 0, 1), lit[row]); a[row] = np.maximum(a[row], q)
    F2 = np.repeat(f, 2, 0); g = np.random.default_rng(4023).random((m, n)); a = np.clip(a * 1.25 + .12 * F2 * (a > .05), 0, 1); a = a * (1 - .75 * (g > .80) * (a < .75)); a = np.maximum(a, .85 * (g > .985) * st(.05, .30, .3 + F2 * .5)); put('dune_veil', *small(SAND(np.clip(lit + .14 * F2 + .25 * (g > .97), 0, 1)).astype(np.float32), (a * (st(0, .07, X) * st(1, .93, X))[None]).astype(np.float32)))
@tex
def dune_pit():
    n = 2048; x, y = xy(n); r = np.hypot(x, y) + 1e-4; t = np.arctan2(y, x) / TAU; f, g = fbm(1024, 4031, 6, 6), fbm(1024, 4032, 3, 3); s = t + .34 * np.log(r + .03); arm = np.sin(TAU * (s * 7 + .55 * pick(g, s, r))) * .5 + pick(f, s * 3, r * .5) * .8; e = .004; s2 = s + e * 2; arm2 = np.sin(TAU * (s2 * 7 + .55 * pick(g, s2, r + e))) * .5 + pick(f, s2 * 3, (r + e) * .5) * .8; lt = np.clip(.60 + 1.0 * np.tanh(1.6 * (arm2 - arm)) * .42 + .07 * arm + .05 * pick(f, x * 3, y * 3), 0, 1); lt = lt * (.22 + .78 * st(.0, .55, r))
    im, al = small(SAND(np.clip(lt, 0, 1)).astype(np.float32), st(1., .80, r + .06 * pick(f, t, .3))); put('dune_pit', im, al)
@tex
def dune_still():
    n = 2048; x, y = xy(n); r = np.hypot(x, y); f, g = fbm(1024, 4041, 3, 4), fbm(1024, 4042, 9, 5); w = pick(f, x * .4, y * .4); ph = 30 * (y + .035 * w + .03 * np.sin(4 * x + 1.5 * w)) ; k = (ph % 1); lt = np.where(k < .72, .50 + .42 * k / .72, .92 - .62 * (k - .72) / .28); lt = np.clip(.62 + .34 * (gf(lt, 3) - .66) + .05 * pick(g, x, y) + .09 * np.random.default_rng(4043).standard_normal((n, n)), 0, 1); put('dune_still', *small(SAND(lt).astype(np.float32), st(.92, .35, r + .08 * w) * st(1., .94, np.maximum(np.abs(x), np.abs(y)))))
def puffs(nm, seed):
    keep = VT.SMOKE; VT.SMOKE = SAND
    try: fr = VT.puff(seed)
    finally: VT.SMOKE = keep
    out = []; g = np.random.default_rng(seed).random((256, 256))
    for i, (c, a) in enumerate(fr): k = i / 15; a = np.clip(a * 1.15, 0, 1); hole = st(.25, .8, k); a = a * np.where(g < hole * (1.1 - a), .15, 1.); c = gf(c, (1.6, 1.6, 0)) * .50 + C('#e0ad6c') * .50; soft = gf(a, 7); a = a * st(.12, .86, soft) * np.where(g < 1.15 * (.95 - soft), .30, 1.); out.append((np.clip(c * (.90 + .20 * g[..., None]), 0, 1).astype(np.float32), a.astype(np.float32)))
    put('dune_puff_' + nm, book([f[0] for f in out], 4), book([f[1] for f in out], 4))
F['dune_puff_a'] = lambda: puffs('a', 141); F['dune_puff_b'] = lambda: puffs('b', 157)

# ---------- the hole: rays run backwards from the eye, radius of the shadow edge = 1 (horizon)
@njit(parallel=True, fastmath=True)
def rays(n, span, inc, tilt):   # for every point of the picture up to three passes through the disc: radius, angle, and whether the ray falls in
    R = np.zeros((n, n, 3), np.float32); P = np.zeros((n, n, 3), np.float32); D = np.zeros((n, n, 3), np.float32); hole = np.zeros((n, n), np.float32); dist = 34.; ci, si, ct, s_t = np.cos(inc), np.sin(inc), np.cos(tilt), np.sin(tilt)
    for j in prange(n):
        for i in range(n):
            a = ((i + .5) / n * 2 - 1) * span; b = -((j + .5) / n * 2 - 1) * span; X = a * ct + b * s_t; Y = -a * s_t + b * ct
            px, py, pz = X, dist * si + Y * ci, dist * ci - Y * si; vx, vy, vz = 0., -si, -ci   # parallel rays: the eye is far away
            hx, hy, hz = py * vz - pz * vy, pz * vx - px * vz, px * vy - py * vx; h2 = hx * hx + hy * hy + hz * hz; k = 0
            for q in range(2600):
                r2 = px * px + py * py + pz * pz; r = np.sqrt(r2)
                if r < 1.0: hole[j, i] = 1; break
                if q > 60 and r > dist + 6: break
                dt = min(.30, .028 * r); f = -1.5 * h2 / (r2 * r2 * r); ox, oy, oz = px, py, pz
                vx += f * px * dt; vy += f * py * dt; vz += f * pz * dt; px += vx * dt; py += vy * dt; pz += vz * dt
                if oy * py < 0 and k < 3:
                    u = oy / (oy - py); cx, cz = ox + (px - ox) * u, oz + (pz - oz) * u; rr = np.sqrt(cx * cx + cz * cz)
                    if 2.2 < rr < 9: R[j, i, k] = rr; P[j, i, k] = np.arctan2(cz, cx); m = np.sqrt(vx * vx + vy * vy + vz * vz); D[j, i, k] = (-cz * vx + cx * vz) / (rr * m); k += 1
    return R, P, D, hole
_r = {}
def seen(n):
    if n not in _r: _r[n] = rays(n, 8.6, .20, -.16)
    return _r[n]
HOT = lambda v: ramp(v, (0, '#2a0a12'), (.18, '#7a1f18'), (.40, '#e0602a'), (.62, '#ffb055'), (.82, '#ffe6b4'), (1, '#f6fbff'))
def disc(n, clump):   # brightness of the disc along every ray (first pass lies in front)
    R, P, D, hole = seen(n); c = np.zeros((n, n, 3), np.float32); T = np.ones((n, n), np.float32); al = np.zeros((n, n), np.float32)
    for k in range(3):
        r = R[..., k]; on = r > 0; q = np.clip((r - 2.6) / 5.2, 0, 1); body = st(2.55, 2.95, r) * (1 - st(5.2, 8.2, r)) ** 1.2; v = .52 / np.sqrt(np.maximum(r, 2.2) / 2.6); beam = np.clip(1 / (1 + v * D[..., k]) ** 2.6, .25, 3.2)   # the side that comes towards the eye is brighter and whiter
        br = (1.05 - .72 * q ** .6) * beam * clump(r, P[..., k]); a = np.where(on, np.clip(body * (.35 + .75 * clump(r, P[..., k])), 0, 1), 0); c += (T * a)[..., None] * HOT(np.clip(br * .62, 0, 1)); al += T * a; T *= 1 - a * .85
    return c, al, hole
@tex
def hole_core():
    n = 2048; f = fbm(1024, 4051, 4, 5); g = fbm(1024, 4052, 2, 4); rings = lambda r, p: np.clip(.62 + .34 * np.sin(r * 11 + 2 * pick(g, p / TAU * 1, r * .05)) + .30 * pick(f, p / TAU, r * .30) + .16 * np.sin(r * 37), .12, 1.5); c, al, hole = disc(n, rings); x, y = xy(n); shadow = gf(hole.astype(np.float32), 1.2)
    a = np.maximum(al, shadow); glow = gf(al, 26) * .55 * (1 - shadow); col = np.where(al[..., None] > 1e-3, c / np.maximum(al, 1e-3)[..., None], 0) ; full = np.clip(a + glow * (1 - a), 0, 1); m = (c + (glow * (1 - a))[..., None] * C('#ff7a34')) / np.maximum(full, 1e-3)[..., None]; e = st(1., .86, np.hypot(x, y)); put('hole_core', *small(np.clip(m, 0, 1).astype(np.float32), (full * e).astype(np.float32)))
@tex
def hole_swirl():
    n = 512; f = fbm(1024, 4061, 5, 5); x, y = xy(n); fr = []
    for i in range(16):
        s = i / 16
        def clump(r, p, s=s): w = 2.0 * (np.maximum(r, 2.2) / 2.6) ** -1.5; one = lambda k: np.clip(pick(f, (p - w * k * 1.5) / TAU * 1. + 0 * r, r * .22 + .37 * np.floor(s + 0) + (.5 if k is not s else 0)), -3, 3); a_, b_ = one(s), one(s - 1) if s > 0 else one(s - 1); return np.clip(1.1 * (a_ * (1 - s) + b_ * s) / np.sqrt((1 - s) ** 2 + s ** 2) - .25, 0, 1.6)
        c, al, hole = disc(n, clump); rs = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((256, 256), Image.LANCZOS)); lum = np.clip(c.max(2) * 1.3, 0, 1); col = np.clip(np.where(lum[..., None] > 1e-3, c / np.maximum(c.max(2), 1e-3)[..., None], 0), 0, 1); fr.append((np.stack([np.clip(rs(col[..., k]), 0, 1) for k in range(3)], -1), np.clip(rs(lum * st(1., .86, np.hypot(x, y))), 0, 1)))
    put('hole_swirl', book([q[0] for q in fr], 4), book([q[1] for q in fr], 4))
@tex
def press_floor():
    n = 2048; x, y = xy(n); r0 = np.hypot(x, y); t = np.arctan2(y, x); f, g = fbm(1024, 4071, 5, 5), fbm(1024, 4072, 14, 4); r = r0 + .035 * pick(f, x * .5, y * .5) + .010 * pick(g, x * .5, y * .5); rr = rng(4073); crack = 0 * x; dark = 0 * x; step = 0 * x
    for q, R0 in enumerate((.20, .36, .54, .74)):   # steps: bright edge outside, shade inside, broken here and there
        gap = st(-.9, -.2, pick(f, np.cos(t) * .3 + q * .21, np.sin(t) * .3) + .35); wv = R0 + .030 * np.sin(t * (5 + q) + q * 2) + .018 * np.sin(t * 13 + q); d = r - wv; crack = np.maximum(crack, st(.013, .004, np.abs(d)) * gap); dark = np.maximum(dark, np.exp(-np.clip(-d, 0, 1) / .055) * (d < 0) * gap * .75); step = np.maximum(step, st(.030, .014, np.abs(d - .020)) * (d > 0) * gap)
    for q in range(19):   # cracks from step to step, never through the whole picture
        a0 = q / 19 * TAU + rr.uniform(-.1, .1); lo, hi = rr.choice([.0, .18, .34]), rr.choice([.52, .72, .92]); w = a0 + .10 * np.sin(r0 * 14 + q) + .05 * np.sin(r0 * 37 + 2 * q); d = np.abs((t - w + np.pi) % TAU - np.pi) * r0; k = np.clip((r0 - lo) / (hi - lo), 0, 1); crack = np.maximum(crack, st(1., .4, d / (.012 * (1 - k) ** .7 + .0015)) * (r0 > lo) * (r0 < hi))
    a = np.clip(np.maximum(crack, np.maximum(dark * .8, step * .30)) + .30 * st(.8, 0, r0), 0, 1) * st(1., .88, r0); c = np.where((step > np.maximum(crack, dark * .7))[..., None], C('#8f98b8'), C('#0d0d1c')); put('press_floor', *small(c.astype(np.float32), a.astype(np.float32)))

# ---------- light
DAWN = lambda v: ramp(v, (0, '#d08a3c'), (.35, '#f5bf63'), (.65, '#ffe6ac'), (1, '#fffdf4'))
def feather(nm, n, m, blunt, seed):   # tip at the bottom. barbs are single lines that leave the shaft, stick together in groups and split at a few places
    x, y = xy(n, m); v = (y + 1) / 2; r = rng(seed); bend = .10 * np.sin(v * 2.4) - .06; s = x - bend; L, Rr = .40, .66; prof = np.clip(np.sin(np.pi * np.clip(v, 0, 1) ** (.62 if not blunt else .50)), 0, 1) ** (.52 if not blunt else .46); side = np.where(s > 0, Rr, L) * prof; k = np.abs(s) / np.maximum(side, 1e-3); lay_ = v - np.abs(s) * (.34 if not blunt else .46) * n / m * 2.2; h = lambda q: (np.sin(np.floor(q) * 12.9898 + (s > 0) * 4.1) * 43758.5453) % 1; grp = h(lay_ * 26); edge = 1 - .16 * grp - .05 * h(lay_ * 150); a = st(edge, edge - .07, k) * st(.0, .03, v) * st(1., .975, v)
    for q in range(6): c0 = r.uniform(.25, .9); sd = 1 if r.random() > .4 else -1; a = a * (1 - st(.007, .002, np.abs(lay_ - c0 + .02 * k)) * st(.35, .6, k) * (s * sd > 0))   # little gaps
    barb = .5 + .5 * np.sin(lay_ * TAU * 150); shaft = st(.050 * (1.15 - v), .020 * (1.15 - v), np.abs(s)); down = st(.20, .02, v) ; lt = np.clip(np.where(s > 0, .74 - .34 * k, .92 - .16 * k) + .10 * (barb - .5) - .10 * grp * k - .16 * st(.35, 0, v), 0, 1); rim = st(edge - .22, edge - .04, k); c = ramp(lt, (0, '#8f7f8c'), (.35, '#cdb9ae'), (.62, '#f2e2cc'), (.85, '#fff8ea'), (1, '#ffffff')); gold = (.42 * rim + .38 * st(.70, 1., v))[..., None]; c = c * (1 - gold) + C('#eab258') * gold; c = c * (1 - shaft[..., None]) + C('#ffffff') * shaft[..., None]; a = np.maximum(a * (1 - .5 * down * (barb > .5)), shaft * st(0, .01, v) * (v < .97)); put(nm, *small(c.astype(np.float32), a.astype(np.float32)))
F['dawn_plume'] = lambda: feather('dawn_plume', 512, 2048, 0, 4081); F['dawn_covert'] = lambda: feather('dawn_covert', 512, 1024, 1, 4085)
@tex
def dawn_lance():
    n, m = 512, 2048; x, y = xy(n, m); v = (y + 1) / 2; X = np.abs(x); blade = np.interp(v, (.50, .55, .62, .985), (.10, .40, .30, .0)); shaft = np.interp(v, (.03, .06, .50), (.0, .060, .085)); a1 = st(1., .82, X / np.maximum(blade, 1e-3)) * (v > .50) * (v < .985); a2 = st(1., .7, X / np.maximum(shaft, 1e-3)) * (v > .03) * (v <= .52); q = np.hypot(x / .62, (v - .505) / .050); wing = st(.16, .08, np.abs(q - .82)) * (v < .525) ; w2 = st(1., .8, np.hypot(x / .16, (v - .505) / .020)); w3 = st(1., .7, np.hypot((X - .0) / .10, (v - .055) / .016)); core = np.maximum.reduce([a1, a2, wing, w2, w3]); ridge = st(.05, .01, X) * a1; half = np.where(x > 0, .80, 1.) ; lt = np.clip(np.where(a1 > .5, .55 + .35 * half - .25 * X / np.maximum(blade, 1e-3) + .5 * ridge, .80 - 3 * X * (v < .5)), 0, 1); lt = np.where(wing > .4, .62, lt); halo = np.exp(-(X / (.16 + .22 * (v > .5))) ** 2) * st(0, .1, v) * st(1., .9, v) * .42; al = np.maximum(core, halo); c = DAWN(lt) * core[..., None] + C('#ffc25e') * (1 - core[..., None]); put('dawn_lance', *small(c.astype(np.float32), al.astype(np.float32)))
@tex
def dawn_gate():   # a cover of clouds that tears open: ragged hole, single tufts drift away outside, never a closed ring
    n = 2048; x, y = xy(n); r = np.hypot(x, y); t = np.arctan2(y, x); f, g, b = fbm(1024, 4091, 3, 6), fbm(1024, 4092, 7, 5), fbm(1024, 4093, 2, 3); big = pick(b, x * .5 + .2, y * .5); wx, wy = x + .06 * pick(g, x * .5, y * .5), y + .06 * pick(g, x * .5 + .4, y * .5); h = lambda dx, dy: 1 - np.abs(pick(f, (wx + dx) * .5, (wy + dy) * .5)) + .35 * (1 - np.abs(pick(g, (wx + dx) * .5, (wy + dy) * .5)))
    q = h(0, 0); hole = .20 + .10 * big + .05 * np.sin(3 * t + 1) ; cover = st(hole, hole + .16, r + .10 * (q - .9)); lump = st(-.10 + .80 * r ** 2.2 - .22 * big, .42 + .80 * r ** 2.2 - .22 * big, q); dens = cover * lump * st(1., .72, r + .08 * big); ux, uy = x / np.maximum(r, .02), y / np.maximum(r, .02); rel = q - h(.012 * ux, .012 * uy); lit = np.exp(-np.maximum(0, r - hole) / .26); lt = np.clip(.26 + .62 * lit + 1.5 * rel + .16 * (q - .8), 0, 1); c = ramp(lt, (0, '#7f86b8'), (.3, '#c3aecb'), (.55, '#ffd2a4'), (.8, '#fff0d4'), (1, '#fffdf6')); sun = np.exp(-(r / .30) ** 2) * (1 - dens) * .55; a = dens * .95 + sun; k = (dens / np.maximum(dens + sun, 1e-3))[..., None]; put('dawn_gate', *small(np.clip(c * k + C('#ffe9b8') * (1 - k), 0, 1).astype(np.float32), np.clip(a, 0, 1).astype(np.float32)))
@tex
def dawn_rose():   # the light of a round church window on stone: panes out of warm colours, dark lead between them, soft at the edge
    n = 2048; x, y = xy(n); r = np.hypot(x, y); t = np.arctan2(y, x); a = 0 * x; c = np.zeros((n, n, 3), np.float32); f = fbm(1024, 4095, 8, 5); seg_ = lambda k, o=0.: np.abs(((t / TAU * k + o) % 1) - .5) * 2
    def pane(m, col): nonlocal c, a; m = np.clip(m, 0, 1); c[...] = c * (1 - m[..., None]) + C(col) * m[..., None]; a[...] = np.maximum(a, m)
    pane(st(.115, .100, r), '#fff2c4')
    for k in range(8): z = np.hypot(x - .215 * np.cos(k * TAU / 8), y - .215 * np.sin(k * TAU / 8)); pane(st(.078, .066, z), ('#ffcf6a', '#ff9f7a')[k % 2])
    for k in range(16):   # long petals with a round head
        w = (k + .5) * TAU / 16; u = x * np.cos(w) + y * np.sin(w); v = -x * np.sin(w) + y * np.cos(w); half = np.interp(u, (.31, .36, .60, .66), (.0, .040, .092, .092)); m = st(half, half - .012, np.abs(v)) * (u > .31) * (u < .625); m = np.maximum(m, st(.092, .080, np.hypot(u - .622, v))); pane(m * (np.abs(u - .47) > .008), ('#ffd98a', '#8fc7ff', '#ffb27e', '#cfe6ff')[k % 4]); pane(st(.040, .030, np.hypot(u - .622, v)), '#fff3cf')
    for k in range(16): w = k * TAU / 16; pane(st(.058, .047, np.hypot(x - .775 * np.cos(w), y - .775 * np.sin(w))), ('#9fd0ff', '#ffc874')[k % 2])
    pane(st(.022, .014, np.abs(r - .885)) * (seg_(32) < .86), '#ffdf9a'); a = gf(a, 2.4) * (.80 + .12 * pick(f, x, y)) * st(1., .82, r); halo = .22 * np.exp(-(r / .8) ** 4) * st(1., .8, r); c = gf(c, (2.4, 2.4, 0)); full = np.maximum(a, halo); c = c + (C('#ffd48c') - c) * np.clip(1 - a / np.maximum(full, 1e-3), 0, 1)[..., None]; put('dawn_rose', *small(np.clip(c, 0, 1).astype(np.float32), full.astype(np.float32)))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
