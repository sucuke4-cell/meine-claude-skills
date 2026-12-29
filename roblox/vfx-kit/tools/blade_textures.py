#!/usr/bin/env python3
"""blade_textures.py <out folder> [name ...]: pictures for Cuts.luau (water, ink, prism). The way of a beam runs from top (attachment 0) to bottom, the outer side is at the right. Painted in colour (use Color = white) unless it says grey.
  river_band, river_torn 512 x 1024, close along the way: water that follows a blade: thin threads at the grip, body, dark hollow, crest of foam with hooks at the tip | the same water a moment later: ropes and drops
  river_line      threads of light on the water (close along the way)
  brush_a, brush_b 512 x 2048: one stroke with a big wet brush, from the first touch to the dry bristles | brush_half   the same stroke cut in two (right side = torn open), brush_drip   ink that hangs and runs down
  ink_bloom 4 x 4: ink that spreads and thins out | seal_red   stamp of the painter (own sign)
  crystal_a, crystal_b 512 x 1536, grey: tall crystal, tip at the top | crystal_crack   light in its cracks | crystal_shard 4 different splinters (4 x 4 book, still) grey
  prism_net       net of coloured light on the floor | ray_soft   a ray, wide at the end"""
import sys, os, numpy as np
import wonder_textures as Wd
from wonder_textures import A, st, fbm, rng, xy, put, small, look, ramp, over, C, TAU, book
from marvel_textures import holes, full, soft
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw
F = {}
def tex(f): F[f.__name__] = f; return f
RIV = lambda v: ramp(np.clip(v, 0, 1), (0, '#0a2a5c'), (.22, '#0f4a8c'), (.45, '#1d82bd'), (.66, '#4fc0dc'), (.84, '#b4ecf2'), (1, '#ffffff'))

def hooks(x, v, r, n=9, amp=.30):  # outer edge of the water: claws of foam that lean the way the water runs
    e = np.full_like(x, .44)
    for i in range(n):
        c, h, w = (i + r.uniform(.15, .85)) / n, r.uniform(.35, 1.0) * amp, r.uniform(.022, .046); lean = .16 * np.clip(x - .40, 0, 1) ** 1.5 / .3
        d = (v - c - lean + .5) % 1 - .5; e = np.maximum(e, .42 + h * np.exp(-np.abs(d / w) ** 1.6 * np.where(d > 0, 2.6, .8)))
    return e
def river(torn):
    n, m = 1024, 2048; x, y = xy(n, m); v = (y + 1) / 2; f, g, h_ = fbm(512, 1101, 6, 5), fbm(512, 1102, 3, 4), fbm(512, 1103, 4, 3); r = rng(111)
    bend = .05 * np.sin(TAU * v) + .03 * np.sin(TAU * 2 * v + 1); run = look(g, (x + bend) * 1.5 + .04 * look(f, x * .3, v), v); thr = look(h_, (x + bend) * 3.1 + .05 * run, v); low = look(g, x * .35 + .3, v)   # water runs in long threads: many across, few along
    e = hooks(x, v, r) + .035 * look(f, x * .2, v * 2) - x; u = np.clip((x + 1) / 1.45, 0, 1)
    q = .60 - .42 * st(.35, .92, u) + .20 * run + .17 * thr; q = q - .16 * np.exp(-((e - .19) / .07) ** 2); streak = np.exp(-(np.abs(thr) / .10) ** 1.3) * st(-.2, .4, low); q = q + .30 * streak * (1 - .5 * u); c = RIV(q)
    hole = look((lambda k: k)(np.clip(holes_(), -1, 1)), x * .5, v * 1.0); foam = st(.20, .015, e + .07 * look(f, x * .8 + .4, v * 2) - .02) ; lace = st(.30, .10, e + .10 * low) * st(-.002, .005, hole); wh = np.clip(np.maximum(foam * st(-.012, .002, hole + .02 * st(.10, .0, e)), .8 * lace), 0, 1)
    fw = ramp(np.clip(.82 + .16 * look(f, x * 2, v * 3) - .35 * st(.04, .20, e) + .10 * thr, 0, 1), (0, '#5fb4d0'), (.55, '#c8edf4'), (1, '#ffffff')); c = c * (1 - wh[..., None]) + fw * wh[..., None]
    a = st(-.004, .012, e) * st(-.98, -.55, x + .28 * thr + .18 * run); a = a * (.95 + .05 * np.maximum(wh, u))
    if torn: k = look(g, x * .9 + .1, v * 2) * .7 + thr * .8 + .35 * run; a = a * st(.02, .10, k - .20 * (1 - u) + .06); c = np.clip(c * 1.02 + .16 * st(.22, .10, k)[..., None], 0, 1)
    for i in range(70 if torn else 34):
        cx, cy, s = r.uniform(.45 if not torn else -.6, .94), r.uniform(0, 1), r.uniform(.006, .017) * (1.3 if torn else 1); d = np.hypot(x - cx, ((v - cy + .5) % 1 - .5) * 4 * .72) / s; b = st(1.1, .85, d) * (a < .5); c, a = over(c, a, ramp(np.clip(1 - .45 * d, 0, 1), (0, '#7ccfe4'), (1, '#ffffff')), b)
    return small(c.astype(np.float32), np.clip(a, 0, 1) * st(1, .985, np.abs(x)))
_H = {}
def holes_():
    if 0 not in _H: _H[0] = holes(1024, 131, 520, .02)
    return _H[0]
@tex
def river_band(): put('river_band', *river(False))
@tex
def river_torn(): put('river_torn', *river(True))
@tex
def river_line():
    n, m = 512, 2048; x, y = xy(n, m); v = (y + 1) / 2; f, g = fbm(512, 1107, 8, 4), fbm(512, 1108, 3, 4); s = look(f, x * .8 + .06 * look(g, x * .3, v), v); a = np.exp(-(np.abs(s) / .035) ** 1.2) * st(-.2, .7, look(g, x * .4, v + .3)); put('river_line', *small(full(n, '#ffffff', m), np.clip(a, 0, 1) * st(1, .6, np.abs(x))))

# ---------- ink
def stroke(seed, half=0, wide=.74):   # bristles: every one runs dry at another place; the first touch is a wet blot, both sides are ragged
    n, m = 1024, 4096; x, y = xy(n, m); v = (y + 1) / 2; r = rng(seed); f, g = fbm(512, seed + 1, 5, 5), fbm(512, seed + 2, 3, 4); B = 150; press = wide * (st(-.03, .07, v) * .86 + .14 * np.exp(-((v - .07) / .05) ** 2)) * (1 - .30 * v ** 2.4); wob = .035 * np.sin(v * 5 + seed) + .02 * look(g, .2, v * .7); X = (x - wob) / np.maximum(press, 1e-3)
    bi = (X + 1) / 2 * B + .35 * look(f, x * .1, v * 1.5); ix = np.clip(np.floor(bi).astype(int), 0, B - 1); clump = gaussian_filter(r.uniform(0, 1, B), 2.2); clump = (clump - clump.min()) / np.ptp(clump); dry = .22 + .70 * clump + r.uniform(-.12, .12, B); start = .015 + .030 * r.uniform(0, 1, B) ** 2; stop = .90 + .09 * r.uniform(0, 1, B) - .10 * np.abs(np.linspace(-1, 1, B)) ** 2
    fr = bi - np.floor(bi); gap = st(.50, .16, np.abs(fr - .5) * st(.0, .6, v - .15)) ; load = dry[ix] - v + .16 * look(f, x * .5, v * 7) + .10 * look(g, ix / B * 2, v * 5); solid = st(-.10, .10, load); hair = np.clip(solid * .95 + (1 - solid) * gap * st(.62, .30, np.clip(v - dry[ix], 0, 1)), 0, 1) * st(0, .012, v - start[ix]) * st(0, .02, stop[ix] - v)
    edge = 1 - np.abs(X) + .05 * look(f, x * .3, v * 9); a = hair * st(0, .035, edge); wet = np.exp(-((edge - .03) / .035) ** 2) * st(.6, .1, v)
    for i in range(80): s = r.choice([-1, 1]); cy = r.uniform(.02, 1) ** .8; off = abs(r.normal(0, .10)); cx = s * wide * (1 - .30 * cy ** 2.4) * 1.0 + s * off; q = r.uniform(.004, .016) * (1.5 - off * 3); L = r.uniform(1, 3.4); d = np.hypot((x - cx) / max(q, .003), (v - cy) * 8 / 2 / max(q * L, .003)); a = np.maximum(a, st(1.1, .8, d))
    if half: tear = .02 + .06 * look(f, .3, v * 5) + .035 * look(g, .7, v * 11) + .10 * st(.86, 1, v) + .10 * st(.10, 0, v); a = a * st(0, .012, x - tear); rim = np.exp(-((x - tear - .010) / .012) ** 2)
    c = ramp(np.clip(.10 + .10 * look(f, x * .8, v * 6) * (1 - solid) - .10 * wet + .16 * (1 - solid), 0, 1), (0, '#07060b'), (.3, '#1c1922'), (1, '#4a4654'))
    if half: c = c * (1 - rim[..., None]) + C('#d81f36') * rim[..., None]
    return small(c.astype(np.float32), np.clip(a, 0, 1) * st(1, .97, np.abs(x)))
F['brush_a'] = lambda: put('brush_a', *stroke(1131)); F['brush_b'] = lambda: put('brush_b', *stroke(1147, 0, .66)); F['brush_half'] = lambda: put('brush_half', *stroke(1131, 1))
@tex
def brush_drip():   # hangs from the top edge: long runs of different length, a bead at each end
    n, m = 1024, 2048; x, y = xy(n, m); v = (y + 1) / 2; r = rng(1161); f = fbm(512, 1162, 5, 4); D = v - (.05 + .02 * look(f, x * .5, .2)); a = st(.012, 0, D)
    for i in range(22): cx, L, w = r.uniform(-.93, .93), r.uniform(.08, 1) ** 1.4 * .86 + .05, r.uniform(.006, .017); xx = x - cx - .006 * np.sin(v * 13 + i); neck = w * (1 + 5 * np.exp(-v / .035)) * (1 - .35 * v / L); a = np.maximum(a, st(.0035, -.0035, np.abs(xx) - neck) * (v < L)); a = np.maximum(a, st(1.08, .85, np.hypot(xx / (w * 1.55), (v - L) * 4 / (w * 2.4))))
    put('brush_drip', *small(full(n, '#0b0a10', m), a))
@tex
def ink_bloom():   # a drop of ink that opens: dark middle, fingers, a darker line at the rim, thin veil at the end
    n = 512; x, y = xy(n); t = np.arctan2(y, x); r = np.hypot(x, y); V = [fbm(n, 1171 + i, 3 + 4 * i, 5, z=1.6, depth=16) for i in range(3)]; fr = []
    for i in range(16):
        k = i / 15; R = .10 + .74 * (1 - (1 - k) ** 2.4); d = R * (1 + .34 * V[0][i] + .20 * V[1][i]) - r; a = st(0, .03 + .10 * k, d); den = 1 - .80 * k ** .8; rim = np.exp(-((d - .02 - .02 * k) / (.02 + .025 * k)) ** 2); vein = np.exp(-(np.abs(V[2][i]) / .12) ** 1.4); al = a * np.clip(den * (.55 + .45 * st(.0, .35, d)) + .45 * rim * (1 - .6 * k) + .28 * vein * (1 - k), 0, 1) * (1 - st(.70, 1, k)); fr.append(small(ramp(np.clip(.12 + .6 * k - .3 * rim, 0, 1), (0, '#07060b'), (1, '#4c4a5c')).astype(np.float32), al * st(.98, .84, np.maximum(np.abs(x), np.abs(y)))))
    put('ink_bloom', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def seal_red():   # own sign: a blade that cuts a moon, cut out of a square stamp with worn edges
    n = 1024; im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); d.rounded_rectangle([110, 110, 914, 914], 90, fill=255); d.rounded_rectangle([165, 165, 859, 859], 55, outline=0, width=22); d.ellipse([300, 270, 720, 690], fill=0); d.ellipse([395, 235, 770, 610], fill=255); d.polygon([(250, 790), (262, 735), (770, 250), (742, 312), (300, 768)], fill=0); d.polygon([(330, 640), (300, 672), (392, 760), (424, 730)], fill=0)
    for i in range(3): d.line([(560 + 70 * i, 770), (560 + 70 * i, 700 + 14 * i)], fill=0, width=26)
    a = gaussian_filter(np.asarray(im, np.float32) / 255, 2.2); f, g = fbm(n, 1181, 8, 5), fbm(n, 1182, 40, 3); a = st(.42, .58, a + .10 * f + .10 * g) * np.clip(1.05 - .55 * st(.25, .8, f + .5 * g), 0, 1); put('seal_red', *small(ramp(np.clip(.5 + .4 * f, 0, 1), (0, '#a80f22'), (1, '#e0303c')).astype(np.float32), a))

# ---------- crystals
def poly(P, n, m, k=2): im = Image.new('L', (n * k, m * k), 0); ImageDraw.Draw(im).polygon([((x + 1) / 2 * n * k, y * m * k) for x, y in P], fill=255); return np.asarray(im.resize((n, m), Image.BOX), np.float32) / 255
def crystal(name, seed, tip, E, T):   # E = x of the edges at the foot, T = height where each edge meets the point (0 = top)
    n, m = 1024, 3072; x, y = xy(n, m); v = (y + 1) / 2; f, g = fbm(512, seed, 5, 5), fbm(512, seed + 1, 3, 4); c = np.zeros((m, n, 3), np.float32); al = np.zeros((m, n)); shade = [.62, .92, .46, .56]; r = rng(seed); sk = lambda e, s: e * (1 - .16 * (1 - s))
    for i in range(len(E) - 1):
        a, b = E[i], E[i + 1]; P = [(sk(a, 1), 1.0), (sk(a, T[i]), T[i]), (sk(b, T[i + 1]), T[i + 1]), (sk(b, 1), 1.0)]; body = poly(P, n, m); top = poly([(sk(a, T[i]), T[i]), tip, (sk(b, T[i + 1]), T[i + 1])], n, m); u = np.clip((x - a) / (b - a), 0, 1)
        w1 = look(f, x * .5 + i * .3, v * .7 + x * .15); w2 = look(g, x * .9 + v * .4 + i, v * .5); val = shade[i] + .16 * w1 + .20 * (.5 - v) + .12 * (u - .5) * (-1 if i % 2 else 1); val = val + .45 * np.exp(-((w2) / .05) ** 2) * .5 + .20 * np.exp(-((v - .92) / .12) ** 2); vt = shade[(i + 1) % 4] * .8 + .30 + .12 * w1
        for M, q in ((body, val), (top, vt)): col = np.clip(q, .24, 1.1)[..., None] * np.ones(3); c = c * (1 - M[..., None]) + col * M[..., None]; al = np.maximum(al, M)
    lines = Image.new('L', (n, m), 0); d = ImageDraw.Draw(lines); p = lambda q: ((q[0] + 1) / 2 * n, q[1] * m)
    for i in range(len(E)): w = 13 if 0 < i < len(E) - 1 else 9; d.line([p((sk(E[i], 1), 1)), p((sk(E[i], T[i]), T[i])), p(tip)], fill=255, width=w)
    for i in range(len(E) - 1): d.line([p((sk(E[i], T[i]), T[i])), p((sk(E[i + 1], T[i + 1]), T[i + 1]))], fill=200, width=8)
    ln = gaussian_filter(np.asarray(lines, np.float32) / 255, 1.6) * al; gl = gaussian_filter(ln, 14) * al; c = c + (ln * .75 + gl * .9)[..., None]
    for i in range(26): cx, cy, s = r.uniform(-.6, .6), r.uniform(.25, .97), r.uniform(.004, .014); c = c + (np.exp(-(np.hypot(x - cx, (v - cy) * 2 * m / n) / s) ** 2) * .6)[..., None]
    hue = .5 + .5 * np.stack([np.sin(v * 5 + x * 3 + k) for k in (0, 2.1, 4.2)], -1); c = c * (.90 + .16 * hue); put(name, *small(np.clip(c, 0, 1).astype(np.float32), al * (.90 + .10 * np.clip(c.mean(-1), 0, 1)) * st(1, .965, v)))
    if name == 'crystal_a':   # cracks run up from the foot and meet in one place
        r = rng(seed + 9); L = Image.new('L', (n, m), 0); d = ImageDraw.Draw(L)
        def run(px, py, an, ln, w, dep):
            for _ in range(int(ln)):
                an += r.normal(0, .35); q = (px + np.sin(an) * .075, py - np.cos(an) * .030); d.line([p((px, py)), p(q)], fill=255, width=max(2, int(w))); px, py = q; w *= .95
                if dep < 3 and r.uniform() < .30: run(px, py, an + r.choice([-1, 1]) * r.uniform(.5, 1.1), ln * .5, w * .7, dep + 1)
        for i in range(5): run(-.4 + .2 * i, .98, r.uniform(-.5, .5), 26, 13, 0)
        l = gaussian_filter(np.asarray(L, np.float32) / 255, 1.5) * al; a = np.clip(l + 1.6 * gaussian_filter(l, 16) * al, 0, 1); put('crystal_crack', *small(full(n, '#ffffff', m), a))
F['crystal_a'] = lambda: crystal('crystal_a', 1201, (.10, .012), (-.80, -.30, .42, .82), (.25, .20, .16, .27)); F['crystal_b'] = lambda: crystal('crystal_b', 1211, (-.16, .012), (-.78, -.02, .52, .80), (.17, .24, .14, .20))
@tex
def crystal_shard():
    n = 512; r = rng(1221); fr = []
    for i in range(16):
        x, y = xy(n); k = r.integers(4, 6); an = np.sort(r.uniform(0, TAU, k) * .35 + np.arange(k) * TAU / k); R = r.uniform(.45, .9, k); P = np.stack([np.cos(an) * R * r.uniform(.35, .7), np.sin(an) * R], -1); mid = P.mean(0) + r.uniform(-.1, .1, 2); c = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n)); im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); q = lambda z: ((z[0] + 1) / 2 * n, (z[1] + 1) / 2 * n)
        for j in range(k): M = poly([(*a_[:1], (a_[1] + 1) / 2) for a_ in (P[j], P[(j + 1) % k], mid)], n, n); c = c * (1 - M[..., None]) + M[..., None] * r.uniform(.35, 1.0); al = np.maximum(al, M); d.line([q(P[j]), q(P[(j + 1) % k])], fill=255, width=9); d.line([q(P[j]), q(mid)], fill=230, width=6)
        l = gaussian_filter(np.asarray(im, np.float32) / 255, 1.2) * al; fr.append(small(np.clip(c + l[..., None] * .8, 0, 1), al))
    put('crystal_shard', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def prism_net():   # light that went through glass: folded nets, red outside, violet inside, each colour a little further
    n = 1024; x, y = xy(n); f, g = fbm(n, 1231, 4, 4), fbm(n, 1232, 4, 4); r = np.hypot(x, y); c = np.zeros((n, n, 3))
    for i, h in enumerate(('#ff3040', '#ff9a20', '#fff040', '#40ff70', '#30d0ff', '#4060ff', '#b040ff')):
        s = 1 - .022 * (i - 3); X, Y = x * s + .10 * f, y * s + .10 * g; l = np.zeros((n, n))
        for k in range(5): a = k * TAU / 5 + .4; l = l + np.sin(9 * (X * np.cos(a) + Y * np.sin(a)) + 1.7 * k)
        c = c + (np.exp(-(np.abs(l - .4) / .34) ** 1.2))[..., None] * C(h) * .62
    c = np.clip(c, 0, 1.2); a = np.clip(c.max(-1), 0, 1) * st(.98, .30, r + .12 * f); put('prism_net', np.clip(c / np.maximum(c.max(-1, keepdims=True), 1e-3), 0, 1).astype(np.float32), a)
@tex
def ray_soft(): n, m = 256, 1024; x, y = xy(n, m); v = (y + 1) / 2; f = fbm(512, 1241, 6, 3); w = .30 + .62 * v; a = np.clip(1 - np.abs(x) / w, 0, 1) ** .9 * (1 - v) ** 1.1 * st(0, .02, v) * (.80 + .35 * look(f, x * .5, v * .2)); put('ray_soft', full(n, '#ffffff', m), np.clip(a, 0, 1))
if __name__ == '__main__': A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
