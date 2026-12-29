#!/usr/bin/env python3
"""cut_textures.py <out folder> [name ...]: pictures for cuts of different KINDS (VfxKit/Cuts.luau), each kind with its own material. 4 x 4 sheets, 1024 px, white and grey, tint in the code.
The arc opens downward, the blade runs clockwise (left foot, over the top, right foot), 212 degrees. Pairs are the same pictures: same Size, Rotation, Lifetime.
  cut_water_body / cut_water_foam  running water: tones from deep to light with flow lines | broken crest with hooks, bubbles, drops
  cut_ink_body / cut_ink_edge      dry brush: bristles, frayed tail, splashes | the thin line of the blade
  bolt_drawn_body_a/_b, bolt_drawn_core_a/_b, bolt_drawn_heart_a/_b (wide core, for black lightning)   lightning drawn by hand, 2 x 2 (512 px each): four shapes | the last one tears. Foot in the middle of the lower edge
  pixel                            hard little square
  ink_splat                        blot for the floor
  drop_long                        a drop that flies, for sparks of water"""
import sys, os, numpy as np
import aura_textures as A
from aura_textures import st, save, fbm, rng, down, book, edge, xy
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image, ImageDraw, ImageFilter
TAU = 2 * np.pi; F = {}; N = 512; SP = 3.7; T0 = -np.pi / 2 - SP / 2
def tex(f): F[f.__name__] = f; return f
X, Y = xy(N); R = np.hypot(X, Y); S = ((np.arctan2(Y, X) - T0) % TAU) / SP; S = np.where(S > 1 + (TAU / SP - 1) / 2, S - TAU / SP, S)   # S 0..1 along the cut, R height
ease = lambda k, p=2.2: 1 - (1 - np.clip(k, 0, 1)) ** p
def look(n, u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return map_coordinates(n, [v * n.shape[0] % n.shape[0], u * n.shape[1] % n.shape[1]], order=1, mode='grid-wrap')
def sheet(nm, fr): B = book(fr, 4); save(nm, B[..., 1], B[..., 0])
def cell(val, a): a = np.clip(a, 0, 1) * edge(N, .05); return np.dstack([down(val * a) / np.maximum(down(a), 1e-3), down(a)])
def water():
    big, fine, cells = fbm(512, 501, 5, 3), fbm(512, 502, 16, 4), fbm(512, 503, 26, 2); g = rng(504); body, foam = [], []
    D = [(g.uniform(.12, 1.02), g.uniform(.02, .20), g.uniform(.010, .034), g.uniform(-.25, .35)) for _ in range(52)]
    for i in range(16):
        k = i / 15; h = ease((k + .07) / .38) * 1.04; q = ease((k - .36) / .66, 1.35) * 1.02; v = np.clip((S - q) / max(.02, h - q), 0, 1); on = (S > q) * (S < h)
        prof = np.clip(np.where(v > .80, 1 - (v - .80) / .20, v / .80), 0, 1) ** np.where(v > .8, .5, 1.05); W = .50 * prof * (1 - .55 * st(.4, 1, k))
        sh = R - .74                                          # height above the middle line; hooks lean forward: the noise is read further back the higher it lies
        hook = np.clip(look(big, S * 1.7 - 1.1 * np.clip(sh, 0, 1) - .10 * k, .3 + .06 * k) * .5 + .45, 0, 1.4) ** 1.4 * .17 + look(fine, S * .9 - .7 * np.clip(sh, 0, 1) - .14 * k, .6) * .012
        out = .665 + (.05 + hook) * prof ** .6; inn = out - .05 * prof - W * (1 + .22 * look(big, S * .8 - .12 * k, .8))
        a = st(0, .012, out - R) * st(0, .014, R - inn) * on; tear = look(big, S * 1.3 - .05 * k, R * .55 + .1 * k) * .5 + look(fine, S * .8, R * .5) * .25; a = a * st(-.05, .05, tear + 1.25 - 2.4 * st(.50, 1.08, k + .20 * (1 - v)))
        d = np.clip((R - inn) / np.maximum(out - inn, 1e-3), 0, 1); fl = look(fbm(512, 505, 7, 3), S * .55 - .13 * k, d * .9 + .03 * look(big, S, .1))     # flow lines run along the arc
        val = .34 + .24 * st(.22, .30, d + .05 * fl) + .22 * st(.55, .62, d + .06 * fl); val = np.maximum(val, .92 * st(.10, .0, np.abs(fl - .35)) * st(.2, .45, d)); body.append(cell(val, a))
        rim = st(.13, .035, (out - R) + .060 * (look(cells, S * 1.1 - .08 * k, R * .8) * .5 + .5) * 1.0) * (R < out) ; lead = st(.80, .97, v) * st(.1, .5, d) * st(-.2, .4, look(cells, S, R))
        bub = st(.25, .9, look(cells, S * 1.0 - .1 * k, R * .9 + .02 * k)) * st(.55, .95, d) * .9; f = np.maximum(np.maximum(rim, lead), bub) * a
        for s0, up, rr, dr in D:
            b = np.clip((h - s0) / .16 + (k - .1) * .9, 0, 2)
            if h > s0 and k < .93: an = T0 + SP * (s0 + .10 * dr * b); rd = .83 + up * (.4 + .5 * b) - .16 * np.clip(k - .3, 0, 1) ** 2; r2 = rr * (1 - np.clip(k - .25, 0, .7) * 1.2); f = np.maximum(f, st(r2, r2 * .55, np.hypot(X - rd * np.cos(an), Y - rd * np.sin(an))) if r2 > .003 else 0)
        foam.append(cell(np.ones_like(f), f))
    return body, foam
def ink():
    br, lo, sp = fbm(512, 511, 30, 3, .6), fbm(512, 512, 4, 3), fbm(512, 513, 20, 4, .6); g = rng(514); body, line = [], []
    D = [(g.uniform(.35, 1.03), g.normal(.0, .13), abs(g.normal(.008, .012)) + .004, g.uniform(1, 3.4)) for _ in range(70)]
    for i in range(16):
        k = i / 15; h = ease((k + .06) / .28, 2.6) * 1.0; v = np.clip(S / max(.02, h), 0, 1); on = (S > 0) * (S < h + .02 * look(br, .1, R * .55)); c = .72 + .02 * look(lo, S * .7, .5)
        W = (.05 + .20 * np.clip(S, 0, 1) ** .9) * st(1.02, .86, S) ** .5 * (1 + .12 * look(lo, S * .9, .2)) * st(0, .06, S); e = (R - c) / np.maximum(W, 1e-3)
        bristle = look(br, S * .10, R * .62) * .72 + look(br, S * .35 + .3, R * .62 + .2) * .28; dry = 1.9 - 2.6 * st(.05, .95, 1 - S) - .9 * np.abs(e) ** 3 - 3.6 * st(.38, 1.0, k) * (.55 + .45 * (1 - S)) + .35 * look(lo, S * 1.4, R)
        a = st(-.10, .22, bristle + dry) * st(1.04, .97, np.abs(e) + .05 * look(sp, S * 1.2, R)) * on
        for s0, off, rr, el in D:
            if h > s0: an = T0 + SP * (s0 + .05 * ease(k / .5)); rd = min(.74 + off * (1 + .3 * ease(k / .4)), .90 - rr); r2 = rr * (1 - st(.55, .98, k)); dx, dy = X - rd * np.cos(an), Y - rd * np.sin(an); tx, ty = -np.sin(an), np.cos(an); a = np.maximum(a, st(1.1, .8, np.hypot((dx * tx + dy * ty) / el, dx * np.cos(an) + dy * np.sin(an)) / max(r2, 1e-4)) if r2 > .002 else 0)
        body.append(cell(.25 + .75 * st(.2, 1.6, bristle + dry), a))
        lw = .016 * st(0, .3, S) * st(1.03, .8, S) * (1 - st(.30, .85, k)); line.append(cell(np.ones_like(a), st(1.2, .7, np.abs(R - c - W * .86) / np.maximum(lw, 1e-4)) * on * (lw > .001)))
    return body, line
for nm, i, f in (('cut_water_body', 0, water), ('cut_water_foam', 1, water), ('cut_ink_body', 0, ink), ('cut_ink_edge', 1, ink)): F[nm] = (lambda nm=nm, i=i, f=f: sheet(nm, f()[i]))
@tex
def ink_splat():   # one thrown blot with rays and crumbs, for the floor
    g = rng(521); a = st(.02, -.02, R - .30 - .05 * fbm(N, 522, 6, 3)); an = np.arctan2(Y, X)
    for _ in range(26):
        t, l, w = g.uniform(0, TAU), g.uniform(.36, .88), g.uniform(.012, .05); u = X * np.cos(t) + Y * np.sin(t); q = np.abs(-X * np.sin(t) + Y * np.cos(t)); a = np.maximum(a, st(1.1, .8, q / np.maximum(w * (1.15 - np.clip(u / l, 0, 1)) , 1e-3)) * (u > 0) * (u < l * .8)); a = np.maximum(a, st(w * 1.5, w * 1.2, np.hypot(X - l * np.cos(t), Y - l * np.sin(t))))
    for _ in range(40): t, l, w = g.uniform(0, TAU), g.uniform(.4, .93), g.uniform(.005, .018); a = np.maximum(a, st(w, w * .7, np.hypot(X - l * np.cos(t), Y - l * np.sin(t))))
    save('ink_splat', a)
def drawn_bolt(seed, cut=0, heart=.42):   # one shape: a band with uneven joints, long and short runs, forks early, twigs at the tip; cut 0..1 = torn away from the top and the thin parts first
    g = rng(seed); n = 1024; im = Image.new('L', (n, n)); co = Image.new('L', (n, n)); d, c = ImageDraw.Draw(im), ImageDraw.Draw(co)
    def band(p, w, k=1.):
        p = np.array(p, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6; q = np.stack([-t[:, 1], t[:, 0]], 1); w = np.array(w)[:, None]
        for i in range(len(p) - 1):
            if cut and g.random() < cut * (1.15 - .5 * p[i][1] / n) * (1.25 if k < 1 else 1): continue
            a, b = p[i], p[i + 1]; l = np.linalg.norm(b - a) + 1e-6; e = (b - a) / l; r = np.array([-e[1], e[0]]); wm = max(w[i][0], w[i + 1][0]) * (1 - .55 * cut); lean = g.uniform(.30, .62)
            sp = (0 if cut else min(l * .30, wm * 1.5)); a, b = a - e * sp * .55, b + e * sp            # every run is a splinter: pointed at both ends, thickest off the middle, shoots a little over the corner
            for D, m in ((d, 1), (c, heart)):
                if wm * m > 1.1: x = a + (b - a) * lean; D.polygon([tuple(v) for v in (a + (e * wm * .8 if m < 1 else 0), x + r * wm * m, b - (e * wm * .8 if m < 1 else 0), x + (b - a) * .12 - r * wm * m * .8)], fill=255)
                if not cut and wm * m > 1.1: D.polygon([tuple(v) for v in (p[i] + q[i] * w[i] * m * .72, p[i + 1] + q[i + 1] * w[i + 1] * m * .72, p[i + 1] - q[i + 1] * w[i + 1] * m * .72, p[i] - q[i] * w[i] * m * .72)], fill=255)
    def walk(x, y, ang, ln, wid, depth, foot=None):
        P, W, side = [(x, y)], [wid], g.choice([-1, 1]); L = 0
        while L < ln:
            r = g.uniform(38, 74) if len(P) % 2 else g.uniform(70, 150); r *= .55 ** depth; a = ang + side * g.uniform(.34, .85); side = -side; x, y = x + r * np.sin(a), y + r * np.cos(a); L += r * np.cos(a - ang)
            if foot is not None and y > 985: break
            P.append((x, y)); W.append(wid * (1 - .80 * (L / ln) ** 1.3 if foot is None else 1 - .35 * L / ln) * g.uniform(.72, 1.25))
        if foot is not None: P.append((n / 2, 1004)); W.append(wid * .12)
        else: W[-1] = .6
        if foot is not None:                                  # lead the last third to the foot
            for i, (px, py) in enumerate(P): P[i] = (px + (n / 2 - px) * np.clip((py - 420) / 560, 0, 1) ** 1.6, py)
        band(P, W, 1 if depth == 0 else .5); return P, W
    P, W = walk(n / 2 + g.uniform(-110, 110), 26, 0, 1100, 25, 0, 1)
    for j, (at, l) in enumerate(((2, 430), (4, 360), (6, 220), (8, 150), (9, 90))):
        if at < len(P) - 1:
            s = 1 if (j + seed) % 2 else -1; a0 = s * g.uniform(.55, .95); Q, V = walk(*P[at], a0, l, W[at] * (.62 - .06 * j), 1)
            for m in (1, 3): (walk(*Q[m], a0 + s * g.uniform(.3, .7) * (1 if m == 1 else -1.4), l * .34, V[m] * .55, 2) if m < len(Q) - 1 else None)
    o = np.asarray(im.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(7)), np.float32) / 255 * 1.5; o = np.maximum(np.clip(o, 0, 1) ** 1.2 * .9, np.asarray(im, np.float32) / 255); b = np.asarray(im.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255; h = np.asarray(co.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    return o, b, h
def bolts(part, seeds):
    fr = []
    for s, cut in seeds:
        o, b, h = drawn_bolt(s, cut, .74 if part == 'heart' else .42); k = np.clip(np.arange(1024)[:, None] / 40, 0, 1); a, v = (o * k, .52 + .48 * b) if part == 'body' else (h * k, np.ones_like(h)); fr.append(np.dstack([down(v * a) / np.maximum(down(a), 1e-3), down(a)]))
    B = book(fr, 2); save(f'bolt_drawn_{part}_{"b" if seeds[0][1] else "a"}', B[..., 1], B[..., 0])
SEEDS = [(607, 0), (613, 0), (622, 0), (631, 0)], [(631, .12), (631, .38), (631, .62), (631, .82)]
for part in ('body', 'core', 'heart'):
    for l, sd in zip('ab', SEEDS): F[f'bolt_drawn_{part}_{l}'] = (lambda part=part, sd=sd: bolts(part, sd))
@tex
def pixel(): x, y = xy(64); save('pixel', st(.86, .78, np.maximum(np.abs(x), np.abs(y))))
@tex
def drop_long():   # square: Roblox squeezes every particle picture into a square; the head is below (Rotation -90 = it leads)
    x, y = xy(256); h = np.clip((y + .96) / 1.92, 0, 1); w = 1.05 * h ** 1.5 * np.sqrt(np.clip(1 - h, 0, 1)) * .62; save('drop_long', st(1.0, .8, np.abs(x) / np.maximum(w, 1e-3)))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
