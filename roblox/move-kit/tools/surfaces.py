"""Our own seamless surfaces, calculated from formulas: colour (light grey, the part's Color tints it), relief (normal map), roughness, metalness.
    python3 tools/surfaces.py [name ...]   -> surfaces/<name>_c.jpg _n.jpg _r.jpg (_m.jpg)  +  surfaces/list.json (material below, studs per tile)
In Roblox each one becomes a MaterialVariant "MK_<name>" (tools/build_place.py); in the film the same files are laid on from three sides, as Roblox does it."""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from concurrent.futures import ProcessPoolExecutor
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'surfaces'); N = 512; clip = np.clip
Y, X = np.mgrid[0:N, 0:N] / N
blur = lambda a, s: gaussian_filter(a, s, mode='wrap')
unit = lambda a: (a - a.min()) / (np.ptp(a) + 1e-9)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clip((x - a) / (b - a), 0, 1))
def value(fx, fy, seed):                                  # smooth noise that closes at the edges
    r = np.random.default_rng(seed).random((fy, fx)); x, y = X * fx, Y * fy; i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); g = lambda a, b: r[(j + b) % fy, (i + a) % fx]
    return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v
def fbm(fx, fy=None, o=5, seed=0, k=.5): fy = fy or fx; s = sum(value(fx * 2 ** i, fy * 2 ** i, seed + i * 7) * k ** i for i in range(o) if max(fx, fy) * 2 ** i < N); return s / sum(k ** i for i in range(o) if max(fx, fy) * 2 ** i < N)
def cells(n, m=None, seed=0, jit=.85, wx=0, wy=0):        # nearest and second nearest stone, and which one it is
    m = m or n; r = np.random.default_rng(seed); px, py, idn = r.random((m, n)), r.random((m, n)), r.random((m, n)); x, y = (X + wx) * n, (Y + wy) * m; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a = np.full((N, N), 9.); b = a.copy(); w = a.copy()
    for dj in (-2, -1, 0, 1, 2):
        for di in (-2, -1, 0, 1, 2):
            p, q = (i + di) % n, (j + dj) % m; dx, dy = i + di + .5 + (px[q, p] - .5) * jit - x, j + dj + .5 + (py[q, p] - .5) * jit - y; d = np.hypot(dx, dy); near = d < a; b = np.where(near, a, np.minimum(b, d)); w = np.where(near, idn[q, p], w); a = np.where(near, d, a)
    return a, b, w
def ridge(f, seed, o=4, fy=None): return sum((1 - abs(value(f * 2 ** i, (fy or f) * 2 ** i, seed + i) * 2 - 1)) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o))
def cracks(n, seed, w=.05, warp=.06): a, b, _ = cells(n, seed=seed, wx=(fbm(5, seed=seed + 3) - .5) * warp, wy=(fbm(5, seed=seed + 4) - .5) * warp); return 1 - step(0, w, b - a)
S = {}
def surface(base, studs, deep=1.):
    def f(fn): S[fn.__name__] = (fn, base, studs, deep); return fn
    return f
# every function: height 0..1, brightness (or r, g, b), roughness, metalness (or None)
@surface('Slate', 7, 5)
def stone():
    h = .5 * unit(ridge(4, 1)) + .3 * fbm(9, seed=5) + .2 * fbm(40, o=3, seed=9); c = cracks(3, 2, .035, .18); chip = step(.62, .8, fbm(12, seed=20)); h = h - .3 * c - .12 * chip; moss = step(.55, .75, fbm(5, seed=31)) * .1
    v = .62 + .42 * unit(h) - .3 * c + .07 * (fbm(90, o=2, seed=3) - .5); return h, (v - moss, v - moss * .4, v - moss * 1.3), .78 + .15 * fbm(20, seed=8), None
@surface('Ground', 6, 5)
def earth():
    a, b, i = cells(20, seed=4, wx=(fbm(24, seed=8) - .5) * .05, wy=(fbm(24, seed=9) - .5) * .05); peb = step(.1, .3, b - a) * (i > .72); h = .55 * fbm(6, seed=2, o=6, k=.6) + .28 * peb * (1 - a) + .15 * fbm(60, o=2, seed=6); return h, .55 + .5 * unit(h) + .5 * peb * (i - .8), .95 - .1 * peb, None
@surface('Basalt', 7, 6)
def lava():
    c = cracks(4, 7, .11, .14); d = cracks(9, 8, .07, .1); h = fbm(8, seed=3, o=6, k=.58) - .7 * c - .2 * d; return h, .58 + .4 * unit(fbm(14, seed=5, o=5)) - .25 * c, .82 - .1 * c, None
@surface('Ice', 8, 2.4)
def ice():
    c = np.maximum(cracks(3, 12, .02, .22), .6 * cracks(6, 14, .016, .2)); f = fbm(5, seed=3); a, b, i = cells(26, seed=9); bub = step(.2, .08, a) * (i > .72); h = .5 * f + .25 * ridge(3, 6) - .25 * c + .1 * bub; v = .82 + .14 * f + .3 * c + .15 * bub
    return h, (v - .05, v, v + .02), .1 + .35 * c + .2 * step(.5, .8, fbm(9, seed=22)), None
@surface('Metal', 6, 1.6)
def iron():
    a, b, i = cells(9, seed=5); dent = 1 - step(0, .7, a); sc = step(.72, .95, value(4, 256, 3) * .6 + value(3, 128, 4) * .4 + .25 * fbm(8, seed=2)); rust = step(.54, .72, fbm(6, seed=17, o=6, k=.6)); h = .5 * dent + .2 * fbm(30, seed=1) - .15 * sc - .12 * rust
    v = .82 + .12 * dent + .16 * sc - .1 * rust; return h, (v, v - .2 * rust, v - .34 * rust), .36 + .4 * rust - .12 * sc + .1 * fbm(20, seed=6), .92 - .7 * rust
@surface('Metal', 6, 1.2)
def gold():
    a, b, i = cells(11, seed=15); dent = 1 - step(0, .75, a); sc = step(.78, .95, value(256, 5, 3) * .7 + .3 * fbm(8, seed=2)); h = .6 * dent + .1 * fbm(40, seed=1) - .1 * sc; dirt = step(.55, .8, fbm(7, seed=4)) * (1 - dent); return h, .84 + .18 * dent - .25 * dirt + .1 * sc, .2 + .1 * sc + .3 * dirt, np.full((N, N), .96)
@surface('Wood', 5, 3.2)
def wood():
    w = fbm(3, seed=2, o=3) * .12; g = value(48, 4, 5) * .4 + value(110, 6, 6) * .35 + .25 * value(220, 9, 8); ring = .5 + .5 * np.sin((X + w) * 2 * np.pi * 9 + 5 * w); a, b, i = cells(3, 2, seed=6, wx=w); knot = step(.24, .04, np.hypot(0, a)) * (i > .5); h = .5 * g + .3 * ring - .3 * knot; v = .58 + .32 * g + .2 * ring - .35 * knot
    return h, (v, v * .96, v * .9), .72 - .1 * ring, None
@surface('WoodPlanks', 8, 5)
def planks():
    n = 5; x = X * n; k = np.floor(x).astype(int); e = np.minimum(x % 1, 1 - x % 1); off = np.array([.1, .62, .33, .85, .48])[k]; yy = (Y + off) % 1; e2 = np.minimum(yy, 1 - yy) * 4; gap = 1 - step(.0, .035, np.minimum(e, e2)); g = value(60, 4, 5) * .45 + value(150, 6, 6) * .35 + .2 * value(240, 10, 8); tone = np.array([0, .13, .05, .17, .08])[k]
    nail = step(.07, .04, np.hypot((abs(x % 1 - .5) - .28), (e2 - .16))); h = .35 * g + .4 * step(0, .12, np.minimum(e, e2)) - .5 * gap - .1 * nail; v = .6 + .3 * g + tone - .5 * gap - .35 * nail; return h, (v, v * .97, v * .93), .74 + .1 * g, None
@surface('SmoothPlastic', 4, 5)
def scales():                                              # overlapping scales, each with a keel and its own tone; edges point to +V
    n, m = 9, 12; h = np.full((N, N), -1.); t = np.zeros((N, N)); r = np.random.default_rng(3).random((m, n))
    for row in range(-2, 3):
        jy = np.floor(Y * m).astype(int) + row; sx = X * n + .5 * (jy % 2); jx = np.floor(sx).astype(int); u = (sx - jx - .5) * 2; vv = (Y * m - jy); inside = 1 - (abs(u) ** 2.2 + clip(vv - .55, 0, 9) ** 2 * 1.1); z = clip(inside, 0, 1) ** .45 * (.55 + .25 * vv) + .14 * np.exp(-(u / .13) ** 2) * step(-.1, .6, vv); z = np.where((inside > 0) & (vv > -.2), z, -1); tone = r[jy % m, jx % n]; top = z > h; h = np.where(top, z, h); t = np.where(top, tone, t)
    h = clip(h, 0, 2); v = .52 + .38 * unit(h) + .16 * (t - .5) + .06 * fbm(50, o=2, seed=1); return h, v, .42 - .14 * unit(h) + .12 * t, None
@surface('SmoothPlastic', 5, 1.6)
def hide():                                                # shark: fine teeth of the skin, scars, mottled
    a, b, i = cells(64, seed=2, jit=.5); sc = step(.86, .97, ridge(3, 11, o=2)) * step(.45, .7, fbm(4, seed=9)); m = fbm(5, seed=5, o=5); h = .25 * (1 - a) + .5 * m - .35 * sc; return h, .76 + .22 * unit(m) + .2 * sc - .06 * a, .4 + .2 * a, None
@surface('SmoothPlastic', 5, 4)
def bone():
    p = cells(30, seed=6)[0]; c = cracks(3, 16, .03, .2); h = .5 * fbm(7, seed=4) + .25 * value(6, 80, 5) - .3 * c - .2 * step(.2, .08, p); return h, (.78 + .2 * unit(h), .76 + .2 * unit(h), .7 + .22 * unit(h)), .6 + .2 * fbm(12, seed=7), None
@surface('Fabric', 1.7, 1.5)
def cloth():
    n = 64; u, v = np.sin(X * np.pi * 2 * n / 2), np.sin(Y * np.pi * 2 * n / 2); over = ((np.floor(X * n) + np.floor(Y * n)) % 2) > 0; h = np.where(over, abs(u) * .9, abs(v) * .9) * .5 + .3 * fbm(8, seed=3); return h, .74 + .2 * np.where(over, abs(u), abs(v)) + .14 * (fbm(6, seed=5) - .5), np.full((N, N), .92), None
@surface('Fabric', 1.5, .5)
def jersey():                                              # fine sweatshirt cloth: tiny ribs, soft worn spots; for clothes seen from near
    rib = abs(np.sin(X * np.pi * 96)) ** .7; loop = abs(np.sin(Y * np.pi * 96 + (np.floor(X * 96) % 2) * np.pi / 2)) ** .8; w = fbm(9, seed=72); return .10 * rib * loop + .30 * fbm(6, seed=71), .84 + .08 * rib * loop + .08 * (w - .5), .84 + .08 * w, None
@surface('Leather', 1.9, 1.6)
def leather():
    a, b, i = cells(34, seed=8, wx=(fbm(6, seed=1) - .5) * .04); c = 1 - step(0, .22, b - a); w = cracks(4, 9, .05, .2); h = .5 * (1 - c) + .3 * fbm(6, seed=2) - .3 * w; return h, .8 + .14 * unit(h) - .16 * c + .1 * w, .52 + .22 * c, None
@surface('Rubber', 5, 2.6)
def flesh():
    a, b, i = cells(20, seed=3, wx=(fbm(5, seed=1) - .5) * .08); v = step(.8, .96, ridge(3, 4, o=3)); h = .4 * (1 - a) + .4 * fbm(6, seed=6) + .3 * v; return h, .78 + .2 * unit(h) - .1 * v, .38 + .15 * a, None
@surface('Cobblestone', 9, 8)
def cobble():                                              # worn town cobbles in shifted rows, sand between them
    n, m = 7, 9; r = np.random.default_rng(5); wx, wy = (fbm(6, seed=1) - .5) * .05, (fbm(6, seed=2) - .5) * .04; y = (Y + wy) * m; j = np.floor(y).astype(int); x = (X + wx) * n + .5 * (j % 2) + .3 * (r.random(m)[j % m] - .5); i = np.floor(x).astype(int); u, v = (x - i) * 2 - 1, (y - j) * 2 - 1; q = (abs(u) ** 3.2 + abs(v) ** 3.2) ** (1 / 3.2); dome = step(0, .3, 1 - q / .95) * (.82 + .18 * clip(1 - q, 0, 1)); t = r.random((m, n))[j % m, i % n]; hue = r.random((m, n))[j % m, i % n]
    h = .75 * dome + .12 * fbm(24, seed=4, o=4) * dome + .1 * t * dome + .1 * fbm(60, o=2, seed=8) * (1 - dome); b = .34 + .34 * dome + .24 * (t - .5) + .1 * (fbm(40, o=3, seed=6) - .5); return h, (b * (1 + .06 * hue), b, b * (1.08 - .1 * hue)), clip(.42 + .38 * (1 - dome) + .15 * fbm(10, seed=11), 0, 1), None
@surface('Brick', 8, 6)
def brick():
    n, m = 5, 12; r = np.random.default_rng(7); y = (Y + (fbm(8, seed=2) - .5) * .008) * m; j = np.floor(y).astype(int); x = X * n + .5 * (j % 2); i = np.floor(x).astype(int); ex, ey = np.minimum(x - i, 1 - x + i) * (m / n), np.minimum(y - j, 1 - y + j); e = np.minimum(ex * .42, ey); face = step(.05, .13, e + .05 * (fbm(30, seed=3) - .5)); t = r.random((m, n))[j % m, i % n]; h = .6 * face + .25 * fbm(26, seed=5) * face + .1 * fbm(70, o=2, seed=9) + .06 * t; v = .4 + .3 * face + .3 * (t - .5) * face + .16 * (fbm(20, seed=6) - .5)
    return h, (v + .02 * (1 - face), v - .06 * face, v - .1 * face), .9 - .1 * face, None
@surface('CeramicTiles', 7, 7)
def rooftile():
    n, m = 6, 8; r = np.random.default_rng(9); y = Y * m; j = np.floor(y).astype(int); x = X * n + .5 * (j % 2); i = np.floor(x).astype(int); u, v = (x - i) * 2 - 1, y - j; bow = np.sqrt(clip(1 - (u * .92) ** 2, 0, 1)); h = .5 * bow + .5 * v - .35 * step(.9, 1, abs(u)); t = r.random((m, n))[j % m, i % n]; b = .5 + .22 * bow + .3 * (t - .5) - .35 * step(.12, 0, v) + .14 * (fbm(24, seed=3) - .5); return h, b, .55 + .25 * fbm(14, seed=4), None
@surface('Plaster', 9, 2.4)
def plaster():
    c = cracks(2, 21, .012, .3) * step(.4, .6, fbm(3, seed=8)); st = step(.35, .75, value(24, 2, 4) * .6 + .4 * fbm(5, seed=5)); h = .4 * fbm(10, seed=1, o=6, k=.62) - .4 * c; v = .86 + .14 * unit(fbm(10, seed=1, o=6, k=.62)) - .35 * c - .1 * st; return h, (v, v - .01, v - .03), .9 - .06 * st, None
@surface('Grass', 5, 4)
def leaf():
    vein = 1 - step(0, .06, abs((X * 2 % 1) - .5)); side = step(.75, 1, abs(np.sin((Y * 7 + abs((X * 2 % 1) - .5) * 5) * np.pi))); h = .4 * vein + .25 * side + .3 * fbm(8, seed=2); return h, .72 + .22 * unit(h) + .1 * vein, .55 + .1 * side, None
def make(n):
    fn, base, studs, deep = S[n]; h, c, r, m = fn(); h = blur(h, .7); gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * deep * 6, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * deep * 6; k = 1 / np.sqrt(gx * gx + gy * gy + 1); nm = np.stack([-gx * k, gy * k, k], -1) * .5 + .5        # OpenGL: green = up
    c = np.stack([c] * 3, -1) if not isinstance(c, tuple) else np.stack(c, -1); cav = clip((h - blur(h, 9)) / (h.std() + 1e-6) * .05, -.16, .1)[..., None]; sv = lambda a, s, q: Image.fromarray((clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{OUT}/{n}_{s}.jpg', quality=q, subsampling=0)
    sv(c + cav, 'c', 88); sv(nm, 'n', 90); sv(r, 'r', 85)
    if m is not None: sv(m, 'm', 85)
    return n
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); want = sys.argv[1:] or list(S)
    with ProcessPoolExecutor() as ex: print(*ex.map(make, want))
    json.dump({n: dict(base=s[1], studs=s[2], metal=os.path.exists(f'{OUT}/{n}_m.jpg')) for n, s in S.items()}, open(f'{OUT}/list.json', 'w'), indent=0)
