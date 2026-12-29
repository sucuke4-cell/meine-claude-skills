#!/usr/bin/env python3
"""aura_textures.py <out folder> [name ...]: our own pictures for auras, hits and slashes (62, drawn from numbers, seed 1229).
White shape, softness in the alpha, 6 % empty border, last frames of a flipbook dissolve. Flipbooks: name ends in _4x4, _8x8 or _2x2.
Pictures with colour or black inside: glint_prism, star_ink, star_black, lens_black, flip_inkarc_4x4, flip_tear_4x4, rocks_2x2, crack_ground."""
import sys, os, math, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
OUT = sys.argv[1] if len(sys.argv) > 1 else 'aura_tex'; F = {}; SS = 2
def tex(f): F[f.__name__] = f; return f
def xy(n, m=None): m = m or n; y, x = np.mgrid[0:m, 0:n].astype(np.float32); return (x + .5) / n * 2 - 1, (y + .5) / m * 2 - 1
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rng(s): return np.random.default_rng(1229 * 97 + s)
def smooth(v, s): v = gaussian_filter(v, s, mode='wrap'); return (v - v.mean()) / (v.std() + 1e-6)
def fbm(n, s, cells, octv=4, gain=.5, z=0, depth=None):
    """noise around 0 (std about 1); with depth a volume that changes smoothly"""
    r = rng(s); sh = (depth, n, n) if depth else (n, n); out = 0; a = 1
    for o in range(octv):
        k = n / cells / 2 ** o / 2.2
        if k < .6: break
        m = max(8, min(n, int(n / max(1, k / 3)))); q = n / m; small = r.standard_normal((depth, m, m) if depth else (m, m)); small = smooth(small, (max(.6, z / 2 ** (o * .6)), k / q, k / q) if depth else k / q)
        i = (np.arange(n) + .5) / q - .5; Y, X = np.meshgrid(i, i, indexing='ij')
        big = np.stack([map_coordinates(l, [Y, X], order=1, mode='grid-wrap') for l in small]) if depth else map_coordinates(small, [Y, X], order=3, mode='grid-wrap'); out = out + a * big; a *= gain
    return out / np.std(out)
def warp(im, dx, dy): h, w = im.shape; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); return map_coordinates(im, [Y + dy * h / 2, X + dx * w / 2], order=1, mode='constant')
def book(frames, g): n = frames[0].shape[0]; o = np.zeros((g * n, g * n) + frames[0].shape[2:], np.float32); [o.__setitem__((slice(i // g * n, (i // g + 1) * n), slice(i % g * n, (i % g + 1) * n)), f) for i, f in enumerate(frames)]; return o
def edge(n, k=.06): x, y = xy(n); return st(1, 1 - k, np.abs(x)) * st(1, 1 - k, np.abs(y))
def save(name, a, v=None):
    a = np.clip(a, 0, 1); a = np.where(a < .004, 0, a); v = np.ones(a.shape + (3,), np.float32) if v is None else np.clip(v if v.ndim == 3 else np.dstack([v] * 3), 0, 1)
    im = Image.fromarray((np.dstack([v, a]) * 255 + .5).astype(np.uint8), 'RGBA'); im.save(f'{OUT}/{name}.png', optimize=True)
def down(a, k=SS): h, w = a.shape[:2]; return a.reshape(h // k, k, w // k, k, *a.shape[2:]).mean((1, 3))
# ---------- points, stars, rings
@tex
def dot_core(): x, y = xy(256); r = np.hypot(x, y); save('dot_core', st(.19, .13, r) + .75 * np.clip(1 - r / .95, 0, 1) ** 2.6)
@tex
def dot_soft(): x, y = xy(256); r = np.hypot(x, y); save('dot_soft', st(1, 0, r) ** 1.7 * st(.98, .8, r))
@tex
def dot_flash(): x, y = xy(256); r = np.hypot(x, y); save('dot_flash', st(.17, .09, r) + .8 * np.clip(1 - r / .96, 0, 1) ** 1.9)
@tex
def disc_glow(): x, y = xy(256); r = np.hypot(x, y); save('disc_glow', st(.46, .43, r) + .55 * np.clip(1 - (r - .4) / .55, 0, 1) ** 2.4 * (r > .4))
def cross(n, w, l, p=1.6): x, y = xy(n); return np.maximum(np.exp(-(np.abs(x) / (w * (1.02 - np.abs(y) / l).clip(.02))) ** p) * np.clip(1 - np.abs(y) / l, 0, 1) ** 1.1, np.exp(-(np.abs(y) / (w * (1.02 - np.abs(x) / l).clip(.02))) ** p) * np.clip(1 - np.abs(x) / l, 0, 1) ** 1.1)
@tex
def glint4(): x, y = xy(512); r = np.hypot(x, y); save('glint4', cross(512, .035, .94) + np.clip(1 - r / .3, 0, 1) ** 2.2 + .25 * np.clip(1 - r / .6, 0, 1) ** 3)
@tex
def star4(): x, y = xy(512); q = (np.abs(x) + .0004) ** .27 + (np.abs(y) + .0004) ** .27; r = np.hypot(x, y); save('star4', st(1.115, 1.095, q) + .4 * np.clip(1 - r / .55, 0, 1) ** 3)
@tex
def glint_prism():   # cross whose arms split into colours, like a real lens
    n = 512; x, y = xy(n); r = np.hypot(x, y); ch = []
    for k, o in enumerate((-.013, 0, .013)): a = np.exp(-(np.abs(x - o) / (.022 + .02 * np.clip(1 - np.abs(y) / .5, 0, 1) ** 2)) ** 1.6) * np.clip(1 - np.abs(y) / .96, 0, 1) ** .22 + np.exp(-(np.abs(y - o) / (.022 + .02 * np.clip(1 - np.abs(x) / .5, 0, 1) ** 2)) ** 1.6) * np.clip(1 - np.abs(x) / .96, 0, 1) ** .22; a2 = np.exp(-(np.abs(x) / (.004 + .11 * np.clip(1 - np.abs(y) / .56, 0, 1) ** 2)) ** 1.6) * st(.55, .3, np.abs(y)) + np.exp(-(np.abs(y) / (.004 + .11 * np.clip(1 - np.abs(x) / .56, 0, 1) ** 2)) ** 1.6) * st(.55, .3, np.abs(x)); ch.append(1.2 * a + a2 + 1.6 * np.clip(1 - r / .22, 0, 1) ** 1.6 + .36 * np.clip(1 - r / .97, 0, 1) ** 1.05 + .8 * np.clip(1 - (np.abs(x) ** .5 + np.abs(y) ** .5) ** 2 / 1.35, 0, 1) ** 1.6)
    c = np.dstack(ch); a = c.max(-1); save('glint_prism', a, c / np.maximum(a, 1e-4)[..., None])
def rays(n, s, cnt, wid, l0, l1, core):
    x, y = xy(n); r = np.hypot(x, y); t = np.arctan2(y, x); R = rng(s); o = np.zeros_like(x)
    for _ in range(cnt): a = R.uniform(-math.pi, math.pi); d = np.abs((t - a + math.pi) % (2 * math.pi) - math.pi) * r; l = R.uniform(l0, l1); o += np.exp(-(d / (wid * R.uniform(.5, 1.6))) ** 2) * np.clip(1 - r / l, 0, 1) ** 1.2 * R.uniform(.25, 1)
    return o + core * np.clip(1 - r / .4, 0, 1) ** 2.2
@tex
def burst_fine(): save('burst_fine', 1 - np.exp(-1.0 * rays(512, 1, 210, .006, .35, .97, 1.8)))
@tex
def star8():
    x, y = xy(512); r = np.hypot(x, y); t = np.arctan2(y, x); o = 0
    for i in range(8): a = i * math.pi / 4; l = .94 if i % 2 == 0 else .74; d = np.abs((t - a + math.pi) % (2 * math.pi) - math.pi) * r; o = o + np.exp(-(d / (.017 * (1.05 - r / l).clip(.02))) ** 1.6) * np.clip(1 - r / l, 0, 1) ** .7 * (np.cos(t - a) > 0)
    save('star8', o + .8 * (1 - np.exp(-rays(512, 2, 60, .008, .3, .72, 0))) + 1.9 * np.clip(1 - r / .46, 0, 1) ** 1.6 + .10 * np.exp(-((r - .6) / .006) ** 2))
@tex
def sunburst(): x, y = xy(512); r = np.hypot(x, y); t = np.arctan2(y, x); k = 18; w = np.abs(((t * k / (2 * math.pi) + .25) % 1) - .5) * 2; save('sunburst', st(.46, .54, w) * (.17 + .10 * np.clip(1 - r, 0, 1)) * st(.95, .55, r) * st(0, .03, r))
@tex
def rays_fan():
    x, y = xy(512); r = np.hypot(x, y); t = np.arctan2(y, x); R = rng(3); o = 0
    for i in range(80): a = R.uniform(-math.pi, math.pi); w = R.uniform(.008, .045); d = (t - a + math.pi) % (2 * math.pi) - math.pi; o = o + np.exp(-(d / w) ** 2) * R.uniform(.12, .7)
    save('rays_fan', np.clip(o, 0, 1) * np.clip(1 - r / .96, 0, 1) ** .9 * st(0, .22, r))
def ringa(n, R0, w, glow, gw): x, y = xy(n); r = np.hypot(x, y); return st(w, w * .45, np.abs(r - R0)) + glow * np.exp(-((r - R0) / gw) ** 2)
@tex
def ring_soft(): x, y = xy(512); r = np.hypot(x, y); save('ring_soft', (st(.70, .725, r) * np.exp(-(np.clip(r - .75, 0, None) / .11) ** 2) + .26 * (r < .72) * st(.60, .615, r)) * st(.98, .86, r))
@tex
def ring_line(): x, y = xy(512); r = np.hypot(x, y); save('ring_line', ringa(512, .82, .05, .5, .06) * st(.98, .90, r))
@tex
def ring_spiro():   # star shaped rings turned against each other, thin lines
    n = 1024; x, y = xy(n); r = np.hypot(x, y); t = np.arctan2(y, x); o = 0
    for i in range(11): k = i / 10; m = .5 + .5 * np.cos(15 * (t + .22 * k) + 3.2 * k); R0 = .40 + .035 * i + (.10 + .017 * i) * m ** 1.6; g = np.gradient(R0, axis=1) * n / 2; h = np.gradient(R0, axis=0) * n / 2; o = np.maximum(o, st(.0085, .003, np.abs(r - R0) / np.sqrt(1 + g * g + h * h)) * (.65 + .35 * k))
    save('ring_spiro', down(o))
@tex
def corona():
    n = 1024; x, y = xy(n); r = np.hypot(x, y); t = np.arctan2(y, x); R = rng(5); o = np.zeros_like(x)
    for i in range(330): a = R.uniform(-math.pi, math.pi); d = np.abs((t - a + math.pi) % (2 * math.pi) - math.pi); w = R.uniform(.02, .075); l = .56 + .38 * R.random() ** 2.4; i0 = R.uniform(.36, .46); s = np.clip((r - i0) / (l - i0), 0, 1); o += np.clip(1 - d / (w * (1 - s).clip(.001)), 0, 1) * st(i0, i0 + .1, r) * (1 - s) ** .3 * (r < l) * .7
    save('corona', down(1 - np.exp(-2.2 * o)))
# ---------- lines, bands, lenses
@tex
def line_beam(): x, y = xy(512); save('line_beam', st(.10, .075, np.abs(x)) * (.72 + .28 * st(.1, 0, np.abs(x))) * st(.66, .15, np.abs(y)) * .95)
@tex
def pin_pill(): x, y = xy(128, 1024); h = np.exp(-(np.abs(x) / .17) ** 2.4) * st(.96, .80, np.abs(y)); hd = np.exp(-((y + .62) / .16) ** 2) * np.exp(-(x / .36) ** 2); save('pin_pill', h * (.72 + .28 * st(.5, -.8, y)) + hd)
@tex
def spindle(): x, y = xy(256, 512); w = .12 * np.clip(1 - (y / .95) ** 2, 0, 1) ** .8 + 1e-3; save('spindle', np.exp(-(np.abs(x) / w) ** 1.7) * st(.96, .1, np.abs(y)) ** 1.2)
@tex
def spindle_hard(): x, y = xy(256, 512); w = .17 * np.clip(1 - np.abs(y) / .92, 0, 1) ** .8 + 1e-3; save('spindle_hard', st(1.05, .8, np.abs(x) / w) * (np.abs(y) < .92))
@tex
def lens_ray(): x, y = xy(512); w = .055 * np.clip(1 - (y / .96) ** 2, 0, 1) ** .7 + 1e-3; g = .28 * np.clip(1 - (y / .7) ** 2, 0, 1) ** .6 + 1e-3; save('lens_ray', st(1.1, .8, np.abs(x) / w) * (np.abs(y) < .96) + .5 * np.exp(-(x / g) ** 2 * 2) * st(.8, .2, np.abs(y)))
@tex
def wedge(): x, y = xy(256, 512); w = .56 * (1 - (y + .92) / 1.84); save('wedge', st(w, w - .06, np.abs(x)) * (np.abs(y) < .92) * st(.93, .90, np.abs(y)))
def band(s, w, core, nm, cw=.12, d0=.30):   # tiles left to right
    W, H = 1024, 256; r = rng(s); x, y = xy(W, H); o = 0; a = 1
    for k in range(5): q = r.standard_normal((H, W)); q = gaussian_filter(q, (15 / 1.6 ** k, 170 / 1.6 ** k), mode='wrap'); o = o + a * q / q.std(); a *= .62
    o /= o.std(); e = np.clip(1 - (np.abs(y) / (w + .16 * o)).clip(0) ** 1.5, 0, 1) * (d0 + .3 * np.clip(o + .6, 0, 2)); save(nm, (e * .8 + core * np.exp(-(y / (cw + .03 * o)) ** 2)) * st(.97, .7, np.abs(y)))
@tex
def band_wind(): band(11, .75, .9, 'band_wind', .085, .10)
@tex
def band_fire(): band(12, .66, 1.0, 'band_fire', .16, .32)
@tex
def band_spikes():   # tiles; torn like a signal
    W, H = 1024, 512; r = rng(13); x, y = xy(W, H); t = np.arange(W); up = np.zeros(W); dn = np.zeros(W)
    for k, (c, a) in enumerate(((9, .40), (24, .40), (60, .26))):
        for i in range(c): p = r.integers(W); w = W / c * r.uniform(.12, .4); d = np.abs((t - p + W / 2) % W - W / 2); h = np.clip(1 - d / w, 0, 1) ** 1.7 * a * r.uniform(.3, 1.7); up = np.maximum(up, up * .4 + h) if r.random() < .5 else up; dn = np.maximum(dn, dn * .4 + h)
    m = .075 * gaussian_filter(r.standard_normal(W), 45, mode='wrap') * 14; Y = y - m; save('band_spikes', np.where(Y < 0, st(1, .55, -Y / (up + .13)), st(1, .55, Y / (dn + .13))) * st(.98, .9, np.abs(y)))
@tex
def lines_torn(): x, y = xy(512); o = 0; [o := np.maximum(o, st(1.05, .75, np.abs(x - cx) / (w * np.clip(1 - np.abs(y - cy) / l, 0, 1) ** .8 + 1e-3)) * (np.abs(y - cy) < l)) for cx, cy, l, w in ((-.22, .1, .28, .045), (-.02, -.18, .55, .075), (.16, .0, .42, .06), (.26, .2, .22, .04), (.07, .22, .3, .05))]; save('lines_torn', o)
@tex
def shard_flame():   # torn sliver, thick below, long tip above
    n = 512; x, y = xy(n); q = fbm(n, 88, 9, 3); h = (y + .80) / 1.32; o = 0
    for cx, h0, wd, tp in ((0, 0, .17, 1), (.07, .20, .09, .86), (-.09, .42, .10, .92), (.03, .30, .13, 1.03)): k = np.clip((h - h0) / (tp - h0), 0, 1); w = wd * np.sqrt(np.clip(1 - k, 0, 1)) * st(0, .75, k) * 1.5 + 1e-3; o = np.maximum(o, st(1.1, .55, np.abs(x - cx * h + .012 * q) / w) * (k > 0) * (k < 1))
    save('shard_flame', o * st(1.03, .86, h))
@tex
def petal():   # blossom petal with a notch, light from the side, fine veins
    n = 512; x, y = xy(n); x, y = x * 1.18, y * 1.18 + .06; t = np.arctan2(x, y + .75); r = np.hypot(x, y + .75); w = .50 * np.sin(np.clip(r / 1.62, 0, 1) * math.pi) ** .62 * (.55 + .45 * np.clip(r / 1.1, 0, 1)); L = 1.56 - .16 * np.exp(-(t / .09) ** 2) - .25 * t * t; d = np.maximum(np.abs(x + .10 * (y + .75) ** 2 - .10) - w, r - L)
    save('petal', st(.02, -.02, d) * st(.02, .14, r), np.clip(.80 + .16 * st(-.35, .1, d) + .10 * x - .07 * np.exp(-((np.sin(t * 26)) / .22) ** 2) * st(.3, 1.2, r), .55, 1))
@tex
def ice_shard():   # three bright faces, glassy
    n = 512; x, y = xy(n); P = [(0, .92), (.27, .28), (.20, -.52), (-.05, -.90), (-.26, -.30), (-.20, .40)]; c = (-.04, .12); a = np.zeros((n, n)); v = np.zeros((n, n))
    for i in range(6):
        (x1, y1), (x2, y2), (x3, y3) = P[i], P[(i + 1) % 6], c; D = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3); u = ((y2 - y3) * (x - x3) + (x3 - x2) * (-y - y3)) / D; w = ((y3 - y1) * (x - x3) + (x1 - x3) * (-y - y3)) / D; k = np.minimum(np.minimum(u, w), 1 - u - w); m = st(-.012, .006, k); v = np.where(m > a, (.62, .95, .50, .72, .88, 1.)[i] + .25 * st(.05, .0, k), v); a = np.maximum(a, m)
    save('ice_shard', a * (.72 + .28 * v), v)
# ---------- soft masses
@tex
def dust_soft(): n = 512; x, y = xy(n); q = fbm(n, 21, 4); r = np.hypot(x, y) + .07 * q; save('dust_soft', st(.95, .45, r) * (.62 + .17 * fbm(n, 29, 7, 3)).clip(.1, 1))
@tex
def dust_rough(): n = 512; x, y = xy(n); q = fbm(n, 22, 4, 6, .62); f = fbm(n, 23, 10, 5, .7); r = np.hypot(x, y) + .15 * q; save('dust_rough', st(.84, .3, r) * (.52 + .16 * f + .13 * q).clip(0, 1))
@tex
def cloudlet():   # soft toon cloud: flat body, bumpy rim
    n = 1024; x, y = xy(n); R = rng(24); d = np.hypot(x, y) - .46
    for i in range(9): a = i * math.pi * 2 / 9 + R.uniform(-.2, .2); q = np.hypot(x - .44 * math.cos(a), y - .44 * math.sin(a)) - R.uniform(.17, .25); h = np.clip(.5 + .5 * (d - q) / .09, 0, 1); d = d * (1 - h) + q * h - .09 * h * (1 - h)
    s = .86 + .14 * st(-.1, .4, -d + .10 * fbm(n, 25, 4)); save('cloudlet', down(st(.012, -.012, d) * s * .95))
@tex
def wisp_s(): n = 512; x, y = xy(n); c = .24 * np.sin(2.6 * y + .3) + .12 * np.sin(5 * y); w = .055 + .09 * np.clip(1 - y * y, 0, 1); q = fbm(n, 26, 5); d = np.abs(x - c); save('wisp_s', (np.exp(-(d / (w * .45)) ** 2) * .8 + .5 * np.exp(-(d / (w * 1.7)) ** 2) * (1 + .3 * q)) * st(.96, .35, np.abs(y)))
@tex
def caustic(): n = 1024; x, y = xy(n); a, b = fbm(n, 27, 11, 2), fbm(n, 28, 13, 2); r = np.hypot(x, y); o = np.exp(-(np.abs(a) / .34) ** 1.5) + .7 * np.exp(-(np.abs(b) / .26) ** 1.5); save('caustic', down(np.clip(.8 * o + .22, 0, 1) * st(.93, .35, r + .04 * a)))
@tex
def vignette(): x, y = xy(512); q = (np.abs(x) ** 5 + np.abs(y) ** 5) ** .2; save('vignette', st(.62, 1.05, q))
@tex
def drop_shape(): x, y = xy(512); w = .62 * np.sqrt(np.clip(1 - y * y / .88, 0, 1)) * (1 + .22 * y); save('drop_shape', st(w, w - .02, np.abs(x)))
# ---------- slashes
@tex
def crescent_low(): x, y = xy(512); r = np.hypot(x, y); t = np.arctan2(y, x); d = np.abs((t - .95 + math.pi) % (2 * math.pi) - math.pi); w = .015 + .075 * np.clip(1 - (d / 1.45) ** 2, 0, 1); save('crescent_low', np.exp(-((r - .78) / w) ** 2 * 1.6) * st(1.5, .5, d))
@tex
def crescent_side(): x, y = xy(512); r = np.hypot(x, y); t = np.abs(np.arctan2(y, x)); q = np.clip((r - .5) / (.05 + .3 * np.clip(1 - (t / 1.05) ** 2, 0, 1)), 0, None); save('crescent_side', np.where(r > .5, np.exp(-q * 2.4), st(.46, .5, r)) * st(1.05, .3, t) * .9)
@tex
def arc_thin(): x, y = xy(1024); r = np.hypot(x, y - .1); t = np.abs(np.arctan2(x, -(y - .1))); w = .003 + .009 * np.clip(1 - (t / 1.35) ** 2, 0, 1); save('arc_thin', down(np.exp(-((r - .72) / w) ** 2) * st(1.35, .7, t) + .2 * np.exp(-((r - .72) / .05) ** 2) * st(1.2, .3, t)))
# ---------- with black
def halo(a, s, k): return np.clip(gaussian_filter(a, s) * k, 0, 1)
@tex
def star_black(): x, y = xy(512); q = (np.abs(x) + .0004) ** .29 + (np.abs(y) + .0004) ** .29; b = st(1.10, 1.075, q); h = halo(b, 5, 2.4); save('star_black', np.maximum(b, h * .8), 1 - st(.2, .8, b))
@tex
def lens_black(): x, y = xy(512, 256); w = .17 * np.clip(1 - np.abs(x) / .86, 0, 1) ** .8; b = st(0, .05, w - np.abs(y)); h = halo(b, 9, 2.6); save('lens_black', np.maximum(b, h), 1 - st(.3, .9, b))
@tex
def star_ink():
    n = 1024; x, y = xy(n); q = fbm(n, 31, 14, 4, .6); g = fbm(n, 32, 40, 2); e = (np.abs(x) + .001) ** .33 + (np.abs(y) + .001) ** .33 + .022 * q * (1 + 1.4 * np.hypot(x, y)); b = st(1.02, 1.005, e); w = st(1.085, 1.068, e + .010 * g); save('star_ink', down(np.maximum(b, w)), down(1 - b * (1 - .8 * (st(1.1, 1.5, g) * st(.75, .9, e)))))
@tex
def crack_ground():
    from PIL import ImageDraw; n = 1024; R = rng(33); im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); c = n / 2
    def crack(p, q, w, jag=.10, dep=4):   # broken line between two points, thick in the middle, thin at the end
        L = [p, q]
        for _ in range(dep): L = [z for a, b in zip(L, L[1:]) for z in (a, ((a[0] + b[0]) / 2 + (b[1] - a[1]) * R.uniform(-jag, jag) * 1.6, (a[1] + b[1]) / 2 + (a[0] - b[0]) * R.uniform(-jag, jag) * 1.6))] + [q]
        for i, (a, b) in enumerate(zip(L, L[1:])): d.line((*a, *b), fill=255, width=max(1, int(w * (1 - .75 * i / len(L)) * R.uniform(.6, 1.25))))
    pt = lambda a, r: (c + r * c * math.cos(a), c + r * c * math.sin(a)); A = np.sort(np.arange(9) * 6.283 / 9 + R.uniform(-.22, .22, 9)); r0, r1 = R.uniform(.09, .15, 9), R.uniform(.46, .62, 9); rm = R.uniform(.26, .36, 9)
    for i in range(9):
        k = (i + 1) % 9; crack(pt(A[i], r1[i]), pt(A[k], r1[k]), 26, .09); crack(pt(A[i] + .03, r1[i] * 1.05), pt(A[k] - .04, r1[k] * .97), 13, .16); crack(pt(A[i], r0[i]), pt(A[k], r0[k]), 6)
        crack(pt(A[i], r1[i]), pt(A[i] + R.uniform(-.1, .1), r0[i]), 13, .09)
        if i % 3 != 1: crack(pt(A[i], rm[i]), pt(A[k], rm[k]), 6, .12)
        if i % 2 == 0: e = pt(A[i] + R.uniform(-.2, .2), R.uniform(.78, .90)); crack(pt(A[i], r1[i]), e, 8, .13); crack(e, pt(A[i] + R.choice((-1, 1)) * .3, R.uniform(.8, .9)), 3, .12, 3)
    a = np.asarray(im, np.float32) / 255; x, y = xy(n); r = np.hypot(x, y) + .05 * fbm(n, 34, 6); s = halo(a, 9, 2.2) * .5 + .30 * st(.66, .52, r); save('crack_ground', down(np.maximum(a, s) * edge(n)), down(np.where(a > .3, .07, .14)))
@tex
def rocks_2x2():   # broken stones: flat faces, light from above left, thin bright edges
    n = 512; fr = []; x, y = xy(n)
    for k in range(4):
        R = rng(40 + k); N = 8; P = np.c_[R.uniform(-1, 1, N), R.uniform(-1, 1, N)] * [.7, .62]; hull = np.full((n, n), -9.); m = 10; an = np.sort(R.uniform(0, 6.283, m)) + 0
        an = np.arange(m) * 6.283 / m + R.uniform(-.22, .22, m); di = R.uniform(.74, .93, m) * (1 - .20 * np.abs(np.sin(an + k))); hull = np.max([(x * np.cos(a) + y * np.sin(a)) - q for a, q in zip(an, di)], 0)
        D = np.stack([np.hypot(x - p[0], y - p[1]) + R.uniform(0, .1) for p in P]); i = D.argmin(0); s = np.sort(D, 0); nx, ny = R.uniform(-1, 1, N), R.uniform(-1, 1, N); lum = (.52 - .24 * ny - .13 * nx - .16 * P[:, 1])[i] + .03 * fbm(n, 50 + k, 12); lum += .10 * st(.018, .0, s[1] - s[0]) * (s[2] - s[0] > .06) - .18 * st(-.13, 0, hull) * (y > 0) + .16 * st(-.05, -.01, hull) * (y < -.1); fr.append(np.dstack([lum * 1.06, lum, lum * .90, st(.006, -.006, hull)]))
    b = book(fr, 2); save('rocks_2x2', b[..., 3], b[..., :3])
# ---------- flipbooks
def blob(n, s, cells, z, rad, amp, frames=16, octv=4, gain=.5): x, y = xy(n); return x, y, np.hypot(x, y), fbm(n, s, cells, octv, gain, z, frames)
@tex
def flip_flamelet_4x4():   # small torn flame: grows out of a crumb, white heart, thin haze and splinters round it, shrinks
    n = 256 * SS; x, y, r, q = blob(n, 60, 7, 2.6, 0, 0); f = fbm(n, 61, 13, 3, .55, 1.8, 16); R0 = [.17, .24, .34, .47, .55, .60, .61, .58, .54, .47, .40, .33, .26, .20, .15, .09]; al = [.35, .75, 1, 1, 1, 1, 1, 1, 1, 1, 1, .95, .85, .7, .45, .2]; fr = []
    for i in range(16): d = r - R0[i] - (.036 + .026 * (i > 8)) * q[i] - .016 * f[i] - .05 * R0[i] * np.cos(3 * np.arctan2(y, x) + .8 + .1 * i); b = st(.05, -.09, d); hz = st(.14, .0, d) * .34 * st(-.4, .8, f[i]); fr.append(down(np.maximum(b * (.80 + .20 * st(0, -.16, d)), hz) * al[i] * edge(n)))
    save('flip_flamelet_4x4', book(fr, 4))
@tex
def flip_flamelet3_4x4():   # three flamelets at different ages in one piece: a third of the particles for the same fire (phone)
    a = np.asarray(Image.open(f'{OUT}/flip_flamelet_4x4.png'), np.float32)[..., 3] / 255 if os.path.exists(f'{OUT}/flip_flamelet_4x4.png') else (flip_flamelet_4x4(), np.asarray(Image.open(f'{OUT}/flip_flamelet_4x4.png'), np.float32)[..., 3] / 255)[1]
    fr = [a[i // 4 * 256:(i // 4 + 1) * 256, i % 4 * 256:(i % 4 + 1) * 256] for i in range(16)] + [np.zeros((256, 256), np.float32)]; out = []
    for i in range(16):
        o = np.zeros((256, 256), np.float32)
        for k, (cx, cy, s, rot) in enumerate(((-.34, .26, .62, 0), (.33, .12, .66, 1), (-.02, -.33, .60, 2))):
            j = i + (0, 2, -2)[k]; j = 16 if j < 0 or j > 15 else j; g = np.rot90(fr[j], rot); Y, X = np.mgrid[0:256, 0:256].astype(np.float32); u = ((X / 128 - 1 - cx) / s + 1) * 128; v = ((Y / 128 - 1 - cy + .10 * (i / 15)) / s + 1) * 128; o = 1 - (1 - o) * (1 - map_coordinates(g, [v, u], order=1, mode='constant'))
        out.append(o * edge(256, .04))
    save('flip_flamelet3_4x4', book(out, 4))
@tex
def flip_nebpuff_4x4():   # painted cloud: grey rim, bright folded heart, combed out at the end
    n = 256 * SS; x, y, r, q = blob(n, 62, 4, 3.2, 0, 0); t = np.arctan2(y, x); s1 = fbm(n, 78, 5, 3); C = smooth(rng(63).standard_normal((120, 120)), (2.0, 4)); fr = []
    for i in range(16):
        k = i / 15; R0 = .16 + .46 * st(0, .62, k); a = .5 + 1.2 * k; u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); comb = map_coordinates(C, [((v + 1 + .10 * s1 + .06 * u * u) * 26) % 119, ((u + 1 + .05 * q[i]) * 12 + 1) % 119], order=1, mode='grid-wrap') * st(.2, .9, k); d = r - R0 - .060 * q[i] - .09 * k * np.cos(2 * t - a) + .045 * comb
        b = st(.03, -.12, d); rim = st(.17, .09, d) * .30; h = st(.45, 1, k); fr.append(down(np.maximum(b * (.90 - .16 * st(-.2, 1.6, q[i]) - .42 * h * st(-.6, 1.4, comb)), rim) * (1 - .80 * st(.72, 1.02, k)) * (.55 + .45 * st(0, .15, k)) * edge(n)))
    save('flip_nebpuff_4x4', book(fr, 4))
def stars(n, s, cnt, spread, k, tw):
    x, y = xy(n); R = rng(s); o = np.zeros_like(x)
    for i in range(cnt):
        a, d = R.uniform(0, 6.283), spread * math.sqrt(R.uniform(.05, 1)); cx, cy = d * math.cos(a), d * math.sin(a); big = i < cnt * .4; p = R.uniform(0, 6.283); b = (.55 + .45 * math.sin(p + k * 6.283 * tw)) * R.uniform(.55, 1); X, Y = np.abs(x - cx), np.abs(y - cy); q = np.hypot(X, Y); o += b * np.exp(-(q / (.018 if big else .014)) ** 1.6)
        if big: l = R.uniform(.12, .26); o += b * .85 * (np.exp(-(X / .0055) ** 1.5) * np.clip(1 - Y / l, 0, 1) ** 1.5 + np.exp(-(Y / .0055) ** 1.5) * np.clip(1 - X / l, 0, 1) ** 1.5) + b * .22 * np.clip(1 - q / .1, 0, 1) ** 2
    return o
life = lambda k: st(0, .22, k) * st(1, .72, k)
@tex
def flip_starset_4x4(): n = 256 * SS; save('flip_starset_4x4', book([down(stars(n, 64, 15, .72, i / 15, 2) * life(i / 15) * edge(n)) for i in range(16)], 4))
@tex
def flip_stardots_4x4(): n = 256 * SS; x, y = xy(n); r = np.hypot(x, y); save('flip_stardots_4x4', book([down((stars(n, 65, 18, .74, i / 15, 2) * .95 + .52 * np.clip(1 - r / (.52 + .2 * i / 15), 0, 1) ** 1.15) * life(i / 15) * edge(n)) for i in range(16)], 4))
@tex
def flip_glintray_4x4():
    n = 256 * SS; x, y = xy(n); r = np.hypot(x, y); t = np.arctan2(y, x); fr = []; R = rng(66); A = [(R.uniform(-3.1, 3.1), R.uniform(.5, .92), R.uniform(-.35, .35)) for _ in range(5)]
    for i in range(16): k = i / 15; o = st(.05, .03, r) + .85 * np.clip(1 - r / .52, 0, 1) ** 1.3; o = o + sum(np.exp(-(np.abs((t - a - w * k + math.pi) % (2 * math.pi) - math.pi) * r / .010) ** 1.6) * np.clip(1 - r / l, 0, 1) * .4 * (np.cos(t - a - w * k) > 0) for a, l, w in A); fr.append(down(o * life(k) * edge(n)))
    save('flip_glintray_4x4', book(fr, 4))
def bolt(d, R, p, q, w, dep, jag, br): # midpoint path + forks
    P = [np.array(p, float), np.array(q, float)]; L = np.linalg.norm(P[1] - P[0]); s = jag * L
    while len(P) < 2 ** dep + 1: P = [z for a, b in zip(P, P[1:]) for z in (a, (a + b) / 2 + np.array([-(b - a)[1], (b - a)[0]]) / (np.linalg.norm(b - a) + 1e-6) * R.normal() * s)] + [P[-1]]; s *= .52
    for i, (a, b) in enumerate(zip(P, P[1:])): d.line((*a, *b), fill=255, width=max(1, int(w * (1 - .45 * i / len(P)))))
    for _ in range(br):
        i = R.integers(1, len(P) - 1); a = P[i]; v = P[min(i + 1, len(P) - 1)] - P[i - 1]; v = v / (np.linalg.norm(v) + 1e-6); t = R.choice((-1, 1)) * R.uniform(.5, 1.1); e = a + L * R.uniform(.22, .42) * np.array([v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t)]); w > 2 and bolt(d, R, a, e, w * .55, max(2, dep - 1), jag, br // 2)
def bolts(name, s, dep, jag, w, br, glow, fade, len_):
    from PIL import ImageDraw; n = 512; fr = []; R = rng(s)
    for i in range(16):
        im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); a = R.uniform(0, 6.283); l = R.uniform(*len_); c = n / 2; v = np.array([math.cos(a), math.sin(a)]) * l * c; bolt(d, R, c - v, c + v, w, dep, jag, br); q = np.asarray(im, np.float32) / 255; o = np.maximum(gaussian_filter(q, 1.0), 0) + glow * gaussian_filter(q, 9) * 1.8
        if fade: x, y = xy(n); e = (c + v) / c - 1; o += .55 * np.clip(1 - np.hypot(x - e[0] * .8, y - e[1] * .8) / .2, 0, 1) ** 2; o *= life(i / 15) ** .7
        fr.append(down(o * edge(n)))
    save(name, book(fr, 4))
@tex
def flip_forks_4x4(): bolts('flip_forks_4x4', 67, 3, .16, 13, 2, .7, False, (.74, .86))
@tex
def flip_tangle_4x4(): bolts('flip_tangle_4x4', 68, 5, .19, 9, 4, .6, True, (.5, .8))
@tex
def flip_inkarc_4x4():   # black line with a thin light edge, draws itself, for dark blades
    from PIL import ImageDraw; n = 512; fr = []; R = rng(69); N = 420; t = np.linspace(0, 1, N); g = lambda sd, k: smooth(rng(sd).standard_normal(N), k)
    a = 2.5 + 4.1 * t + .20 * g(691, 16) + .05 * g(692, 5); r = 172 + 30 * g(693, 22) + 9 * g(694, 7) + 3 * g(695, 2.5); P = np.c_[250 + r * np.cos(a), 262 + r * np.sin(a)]; W = np.clip(5.5 + 4.2 * g(696, 9) + 2 * g(697, 3), 1.2, 17); cut = g(698, 5)
    for i in range(16):
        k = i / 15; a0, b0 = int((N - 1) * st(.30, 1, k) ** 1.2), int(8 + (N - 9) * st(0, .42, k)); im = Image.new('L', (n, n)); d = ImageDraw.Draw(im)
        for j in range(a0, min(b0, N - 1)):
            w = W[j] * min(1, (j - a0) / 25 + .1, (b0 - j) / 25 + .1) * (1 - .35 * k)
            if cut[j] < 2.2 - 3.2 * st(.35, 1, k) and w > .7: x0, y0 = P[j]; d.line((x0, y0, *P[j + 1]), fill=255, width=max(1, round(w))); d.ellipse((x0 - w / 2, y0 - w / 2, x0 + w / 2, y0 + w / 2), fill=255)
        q = gaussian_filter(np.asarray(im, np.float32) / 255, .8); h = halo(q, 2.6, 1.8); al = np.maximum(q, h * .8) * edge(n); fr.append(np.dstack([down(1 - q), down(al)]))
    b = book(fr, 4); save('flip_inkarc_4x4', b[..., 1], b[..., 0])
@tex
def flip_wisps_4x4():   # tall calm flame, loops
    n = 256 * SS; x, y = xy(n); x = x * 1.12; a, b = (fbm(n, s, 7, 4, .55) for s in (70, 71)); fr = []
    for i in range(16): sh = int(n * i / 16); q = np.roll(a, -sh, 0) * .6 + np.roll(b, -2 * sh, 0) * .5; h = (y + .92) / 1.78; cx = .07 * np.sin(3 * h * math.pi + i / 16 * 6.283) * (1 - h); w = .40 * np.clip(h, 0, 1) ** .9 * np.sqrt(np.clip(1.04 - h, 0, 1)) * 2.1 + .02; d = np.abs(x - cx) / w; fr.append(down(np.clip(1 - d ** 1.3 - .05 * q, 0, 1) ** .9 * (.82 + .16 * q).clip(.1, 1.1) * st(0, .25, h) * st(1.03, .9, h) * edge(n)))
    save('flip_wisps_4x4', book(fr, 4))
@tex
def flip_fireup_4x4():   # short fire tongue, once
    n = 256 * SS; x, y = xy(n); a = fbm(n, 72, 5, 4, .6); fr = []
    for i in range(16): k = i / 15; q = np.roll(a, -int(n * k * .7), 0); h = (.72 - y) / (.75 + .75 * st(0, .3, k)); w = .44 * np.clip(1 - h, 0, 1) ** .6 * st(-.05, .16, h) + .02; d = np.abs(x - .10 * math.sin(4 * k) * h) / w; e = st(.55, 1, k); fr.append(down(np.clip(1.05 - d ** 1.6 - .22 * q - 1.15 * e * (1 - .8 * h + .3 * q), 0, 1) * st(1.02, .8, h) * st(-.05, .1, h) * st(0, .1, k + .06) * (1 - e * .6) * edge(n)))
    save('flip_fireup_4x4', book(fr, 4))
@tex
def flip_comma_4x4():   # toon fire curl: round head, tail opens, breaks into bits
    n = 256 * SS; x, y = xy(n); q = fbm(n, 73, 6, 3); r = np.hypot(x, y); t = np.arctan2(y, x); fr = []
    for i in range(16): k = i / 15; S = .25 + .75 * st(0, .3, k); X, Y = x / S, y / S; r2 = np.hypot(X, Y); T = np.arctan2(Y, X); head = np.hypot(X + .12, Y + .1) - .50; hole = np.hypot(X - .06 - .18 * k, Y - .34 + .15 * k) - (.12 + .50 * st(.02, .6, k)); d = np.maximum(head + .05 * q, -hole - .04 * q) + .55 * st(.55, 1.05, k) * (.55 + .5 * np.sin(5 * T + q)); fr.append(down(st(.012, -.012, d) * (.72 + .22 * st(-.02, -.12, d)) * edge(n) + .25 * st(.09, 0, d) * edge(n) * (1 - k)))
    save('flip_comma_4x4', book(fr, 4))
@tex
def flip_splat_4x4():   # drop hits: blob, holes, drops fly out
    n = 256 * SS; x, y = xy(n); R = rng(74); fr = []; A = [(R.uniform(0, 6.283), R.uniform(.40, .86), R.uniform(.05, .15), R.uniform(.35, 1)) for _ in range(44)]
    for i in range(16):
        k = i / 15; g = .08 + .92 * st(0, .45, k) ** .6; o = np.zeros_like(x)
        for a, l, s, z in A: c = l * g; rr = s * (.55 + .6 * st(0, .2, k)) * np.clip(1 - (k * (1.02 + z * .9)) ** 2, 0, 1); o += np.exp(-(((x - c * math.cos(a)) ** 2 + (y - c * math.sin(a)) ** 2) / (rr * rr + 1e-5)))
        o -= 1.6 * np.exp(-(x * x + y * y) / (.62 * g) ** 2) * st(.04, .3, k); fr.append(down(st(.40, .47, o) * edge(n)))
    save('flip_splat_4x4', book(fr, 4))
@tex
def flip_slit_4x4():   # thin cut of light, opens and falls into splinters
    n = 256 * SS; x, y = xy(n); q = fbm(n, 75, 16, 3, .6); fr = []
    for i in range(16): k = i / 15; l = .12 + .82 * st(0, .4, k); w = .052 * st(0, .2, k + .05) * (1 - .5 * k); d = np.abs(x + .012 * q * k) / (w * np.clip(1 - np.abs(y) / l, 0, 1) ** .8 + 1e-4); fr.append(down(st(1.1, .8, d) * (np.abs(y) < l) * st(1.35 * st(.35, 1, k) - .55, 1.35 * st(.35, 1, k) - .35, q * .42 + .35) * edge(n)))
    save('flip_slit_4x4', book(fr, 4))
@tex
def flip_tear_4x4():   # torn star flash: white, then grey inside, then only threads
    from PIL import ImageDraw; from scipy.ndimage import distance_transform_edt as edt
    n = 256 * SS; x, y = xy(n); q = fbm(n, 76, 7, 4, .6); u, v = fbm(n, 761, 5, 4, .6), fbm(n, 762, 5, 4, .6); fr = []; va = []
    tips = ((.72, .86), (-.25, .40), (-1.35, .34), (-2.35, .80), (3.05, .30), (2.1, .52)); A = sorted(tips)
    for i in range(16):
        k = i / 11; g = .42 + .58 * st(0, .22, k); im = Image.new('L', (n, n)); pts = []
        for m, (a, h) in enumerate(A): b = A[(m + 1) % len(A)][0] + (6.283 if m == len(A) - 1 else 0); c = (a + b) / 2; pts += [(math.cos(a) * h * g, math.sin(a) * h * g), (math.cos(c) * .24 * g, math.sin(c) * .24 * g)]
        ImageDraw.Draw(im).polygon([((a + 1) * n / 2, (b + 1) * n / 2) for a, b in pts], fill=255); w = .012 + .045 * st(0, .35, k); f = warp(np.asarray(im, np.float32) / 255, w * u, w * v) > .5
        d = edt(f) / n * 2; body = np.clip(edt(f) - edt(~f) + .5, 0, 1); rim = .020 + .030 * (q > -.2); hole = st(.05, .36, k) * 2.0 - .8; open_ = st(hole - .15, hole - .02, q + 5 * np.exp(-(d / .03) ** 2) * (k < .55)); keep = st(1.6 * k - 1.15, 1.6 * k - 1.0, .8 * u * .5 + .2 * q)
        grey = st(rim, rim + .015, d) * st(.06, .2, k); va.append(down(1 - .62 * grey)); fr.append(down(body * open_ * keep * (k < 1.05) * edge(n)))
    save('flip_tear_4x4', book(fr, 4), book(va, 4))
@tex
def flip_hairarc_2x2(): n = 512 * SS; x, y = xy(n); r = np.hypot(x - .2, y - .2); t = np.arctan2(y - .2, x - .2); fr = []; [fr.append(down(np.exp(-((r - .95) / (.004 + .016 * c)) ** 2) * st(e, e * .4, np.abs(t + 2.35)) * al * edge(n))) for e, c, al in ((1.0, 1, 1), (.75, .6, .9), (.5, .35, .6), (.3, .2, .25))]; save('flip_hairarc_2x2', book(fr, 2))
def smoke8(name, s, cells, amp, hollow, lo, dens):
    n = 128 * SS; x, y = xy(n); r = np.hypot(x, y); q = fbm(n, s, cells, 5, .62, 9, 64); L = fbm(n, s + 1, cells * 1.6, 4, .6, 9, 64); fr = []; va = []
    for i in range(64): k = i / 63; R0 = .30 + .46 * k ** .45; d = r - R0 - amp * (.5 + k) * q[i]; a = st(.14, -.20, d) * st(1.25 * k - .75 - hollow, 1.25 * k + .45 - hollow, .55 + .30 * L[i]) * (1 - st(.55, 1, k)) * st(-.02, .05, k + .02) * dens; fr.append(down(a * edge(n) * (1 - .45 * k))); va.append(down(np.clip(lo + (1 - lo) * (.55 - .35 * y + .22 * L[i]), 0, 1)))
    save(name, book(fr, 8), book(va, 8))
@tex
def flip_smokeball_8x8(): smoke8('flip_smokeball_8x8', 80, 4, .07, .10, .52, .95)
@tex
def flip_smokewisp_8x8(): smoke8('flip_smokewisp_8x8', 82, 6, .13, -.05, .85, .6)
if __name__ == '__main__':
    from multiprocessing import Pool; os.makedirs(OUT, exist_ok=True); want = sys.argv[2:] or list(F)
    late = [w for w in want if w == 'flip_flamelet3_4x4']; w = [x for x in want if x not in late]
    with Pool(4) as p: p.map(eval, [f"F['{k}']()" for k in w], 1) if False else [r.get() for r in [p.apply_async(F[k]) for k in w]]
    [F[k]() for k in late]; print(len(want), 'pictures in', OUT)
