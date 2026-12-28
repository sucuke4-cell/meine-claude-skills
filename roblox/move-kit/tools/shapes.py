"""Our own 3D shapes for MoveKit, calculated from formulas (signed distance fields), nothing modelled by others.
    python3 tools/shapes.py [name ...]      -> src/Shapes/<name>.luau (for EditableMesh, works in Studio without an upload), out/shapes.json (film), out/shapes.glb (upload)
Every shape: sizes in studs, front = -Z, up = +Y, vertex shade 0..1 = dirt and shadow in the corners (the part's Color gives the colour)."""
import sys, os, json, struct, base64
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
from scipy.spatial import ConvexHull
import fast_simplification as fs
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = np.array; ln = lambda *a: np.sqrt(sum(x * x for x in a)); clip = np.clip
def su(a, b, k=.2): h = clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)     # soft union
def ss(a, b, k=.1): return -su(-a, b, k)                                                                      # a without b
def ell(P, c, r): q = [(P[i] - c[i]) / r[i] for i in range(3)]; k = ln(*q); return (k - 1) * min(r)
def cap(P, a, b, ra, rb=None):
    rb = ra if rb is None else rb; a, b = A(a, float), A(b, float); d = b - a; t = clip(sum((P[i] - a[i]) * d[i] for i in range(3)) / max(d @ d, 1e-9), 0, 1)
    return ln(*[P[i] - a[i] - d[i] * t for i in range(3)]) - (ra + (rb - ra) * t)
def path(P, pts, r, k=.1):
    d = None
    for i in range(len(pts) - 1): c = cap(P, pts[i], pts[i + 1], r[i], r[i + 1]); d = c if d is None else su(d, c, k)
    return d
def box(P, c, h, r=.05):
    q = [abs(P[i] - c[i]) - h[i] + r for i in range(3)]; return ln(*[np.maximum(x, 0) for x in q]) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
def noise(P, f, seed=0):
    r = np.random.default_rng(seed); s = 0
    for o in range(4):
        for _ in range(4): k = r.normal(size=3) * f * 1.9 ** o; s = s + np.sin(P[0] * k[0] + P[1] * k[1] + P[2] * k[2] + r.uniform(0, 6.3)) * .5 ** o
    return s / 4.5
def rot(P, axis, deg): c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); x, y, z = P; return {'x': (x, c * y + s * z, -s * y + c * z), 'y': (c * x - s * z, y, s * x + c * z), 'z': (c * x + s * y, -s * x + c * y, z)}[axis]
def mv(P, x, y, z): return (P[0] - x, P[1] - y, P[2] - z)
def field(fn, lo, hi, n=84, tris=900, shade=.5):
    lo, hi = A(lo, float), A(hi, float); h = (hi - lo).max() / n; dim = np.ceil((hi - lo) / h).astype(int) + 1
    P = np.meshgrid(*[lo[i] + np.arange(dim[i]) * h for i in range(3)], indexing='ij'); D = fn(P); shadefn = None
    if isinstance(D, tuple): D, shadefn = D; shadefn = shadefn + 0. * P[0]
    D = D + 0 * P[0]; b = np.ones(D.shape, bool); b[1:-1, 1:-1, 1:-1] = False; D[b] = np.maximum(D[b], h * .5)
    v, f, _, _ = marching_cubes(D, 0); f = f[:, ::-1]
    v, f = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=clip(1 - tris / len(f), 0, .98)); f = np.asarray(f, int)
    G = np.gradient(D); s = lambda F, q: map_coordinates(F, q.T, order=1, mode='nearest'); N = np.stack([s(g, v) for g in G], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    w = lo + v * h; ao = np.mean([clip(s(D, v + N * d / h) / d, 0, 1) for d in (h * 3, h * 7, h * 13)], 0); c = 1 - shade + shade * ao
    if shadefn is not None: c = c * s(shadefn, v)
    return orient(w, f, N, clip(c, 0, 1))
def orient(w, f, N, c):
    n = np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]]); bad = (n * N[f].mean(1)).sum(1) < 0; f[bad] = f[bad][:, ::-1]; return w, f, N, c
def flat(w, f, shade):                                   # hard edges: every face its own corners
    w = w[f].reshape(-1, 3); F = np.arange(len(w)).reshape(-1, 3); n = np.cross(w[1::3] - w[::3], w[2::3] - w[::3]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return w, F, np.repeat(n, 3, 0), clip(shade(w, np.repeat(n, 3, 0)), 0, 1)
def hull(pts, shade): pts = A(pts, float); h = ConvexHull(pts); f = h.simplices.copy(); c = pts.mean(0); n = np.cross(pts[f[:, 1]] - pts[f[:, 0]], pts[f[:, 2]] - pts[f[:, 0]]); bad = (n * (pts[f].mean(1) - c)).sum(1) < 0; f[bad] = f[bad][:, ::-1]; return flat(pts, f, shade)
def sheet(X, Y, Z, C, two=True):                          # grid of points as a thin skin, seen from both sides
    a, b = X.shape; w = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)
    n = np.zeros_like(w); fn = np.cross(w[q[:, 1]] - w[q[:, 0]], w[q[:, 2]] - w[q[:, 0]])
    for k in range(3): np.add.at(n, q[:, k], fn)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; c = C.reshape(-1)
    return (np.r_[w, w], np.r_[q, q[:, ::-1] + len(w)], np.r_[n, -n], np.r_[c, c * .8]) if two else (w, q, n, c)
def join(*m):
    W, F, N, C, k = [], [], [], [], 0
    for w, f, n, c in m: W.append(w); F.append(f + k); N.append(n); C.append(c); k += len(w)
    return np.concatenate(W), np.concatenate(F), np.concatenate(N), np.concatenate(C)
S = {}
def shape(f): S[f.__name__] = f; return f
# ---- stone and crystal
def _rock(seed, sq):
    def f(P):
        r = np.random.default_rng(seed); d = -9
        for _ in range(17): n = r.normal(size=3); n /= np.linalg.norm(n); d = np.maximum(d, P[0] * n[0] / sq[0] + P[1] * n[1] / sq[1] + P[2] * n[2] / sq[2] - r.uniform(.62, .95))
        return d * min(sq) + noise(P, 5, seed) * .035, .78 + .3 * clip(noise(P, 3, seed + 5), -1, 1)
    return field(f, [-1.25] * 3, [1.25] * 3, 60, 420, .4)
S['rock1'] = lambda: _rock(1, (1, .8, .9)); S['rock2'] = lambda: _rock(4, (1.1, .62, .8)); S['rock3'] = lambda: _rock(9, (.75, 1, .7))
@shape
def slab():                                               # a piece of floor: flat top, broken edge that runs to a point below
    r = np.random.default_rng(3); a = np.sort(r.uniform(0, 6.28, 11)); R = r.uniform(.8, 1.1, 11); top = [(np.cos(x) * k, 0, np.sin(x) * k * .8) for x, k in zip(a, R)]
    low = [(np.cos(x) * k * .82, -.28 + r.uniform(-.1, .1), np.sin(x) * k * .62) for x, k in zip(a, R)] + [(.1, -.62, .05), (-.3, -.5, .1)]
    return hull(top + low, lambda w, n: np.where(n[:, 1] > .9, 1, .62 + .25 * clip(w[:, 1] + .6, 0, 1)))
def _crystal(seed, n, lean):                              # base at y = 0, tip at y = 1, bright edge at the top
    r = np.random.default_rng(seed); a = np.arange(n) / n * 6.283 + r.uniform(-.25, .25, n); R = r.uniform(.8, 1.1, n) * .2; p = [(np.cos(x) * k * .8, 0, np.sin(x) * k * .8) for x, k in zip(a, R)]
    p += [(np.cos(x) * k * 1.05 + lean * .6, r.uniform(.58, .78), np.sin(x) * k * 1.05) for x, k in zip(a, R)] + [(lean, 1, .02), (lean + .05, .97, -.03)]
    return hull(p, lambda w, m: .42 + .45 * w[:, 1] + .18 * np.sin(m[:, 0] * 7 + m[:, 2] * 5))
S['crystal1'] = lambda: _crystal(2, 6, .03); S['crystal2'] = lambda: _crystal(7, 5, -.08); S['crystal3'] = lambda: _crystal(12, 7, .1)
@shape
def iceblock():                                           # a whole person fits into it: broad crystal with broken corners, base 0, 1 tall
    r = np.random.default_rng(5); a = np.arange(8) / 8 * 6.283 + r.uniform(-.2, .2, 8); p = [(np.cos(x) * k * .36, 0, np.sin(x) * k * .33) for x, k in zip(a, r.uniform(.95, 1.12, 8))] + [(np.cos(x + .3) * k * .4, h, np.sin(x + .3) * k * .37) for x, k, h in zip(a, r.uniform(.85, 1.1, 8), r.uniform(.3, .62, 8))]
    p += [(np.cos(x) * k * .27, h, np.sin(x) * k * .25) for x, k, h in zip(a[::2], r.uniform(.8, 1.1, 4), r.uniform(.78, .93, 4))] + [(.07, 1, -.03), (-.09, .95, .05)]; return hull(p, lambda w, m: .5 + .3 * w[:, 1] + .22 * np.sin(m[:, 0] * 5 + m[:, 2] * 7 + 1))
@shape
def splinter(): return hull([(0, .5, 0), (.05, -.5, .02), (.13, .1, .02), (-.12, -.05, 0), (.02, 0, .07), (0, .1, -.05)], lambda w, n: .7 + .3 * n[:, 1])
@shape
def pillar():                                             # rough basalt column
    r = np.random.default_rng(5); a = np.arange(6) / 6 * 6.283 + r.uniform(-.2, .2, 6); R = r.uniform(.42, .54, 6)
    return hull([(np.cos(x) * k, 0, np.sin(x) * k) for x, k in zip(a, R)] + [(np.cos(x) * k * .93, .97 + .06 * np.cos(x + 1), np.sin(x) * k * .93) for x, k in zip(a, R)], lambda w, n: np.where(n[:, 1] > .7, 1.0, .5 + .35 * w[:, 1] + .1 * np.sin(n[:, 0] * 9)))
# ---- hand, 1 = length of the palm. Wrist at 0, fingers to -Z, back of the hand +Y
@shape
def palm():
    def f(P):
        d = box(P, (0, 0, -.5), (.42, .13, .44), .13); d = su(d, ell(P, (.27, -.07, -.32), (.24, .17, .36)), .12); d = su(d, cap(P, (0, 0, .1), (0, 0, -.2), .21, .28), .15); d = su(d, ell(P, (-.26, -.06, -.4), (.15, .13, .36)), .1)
        for i, x in enumerate((-.32, -.11, .11, .32)): d = su(d, cap(P, (x * .7, .1, -.2), (x, .1, -.9), .03, .085), .05)
        return ss(d, ell(P, (0, -.27, -.55), (.2, .13, .3)), .1) + noise(P, 6, 2) * .008, 1 - .25 * clip(np.sin(P[0] * 40) * (P[1] > .1), 0, 1)
    return field(f, (-.65, -.35, -1.12), (.65, .35, .32), 90, 1300)
@shape
def finger():                                             # one link, joint at 0, 1 long to -Z
    return field(lambda P: (su(su(cap(P, (0, 0, 0), (0, 0, -1), .26, .235), ell(P, (0, .05, -.03), (.29, .28, .24)), .1), ell(P, (0, -.08, -.55), (.22, .2, .36)), .1) + .012 * np.sin(P[2] * 60) * (abs(P[2]) < .16) * (P[1] > 0), 1 - .22 * (abs(P[2]) < .12)), (-.4, -.4, -1.35), (.4, .4, .4), 60, 420)
@shape
def forearm():                                            # wrist at 0, runs to +Z, 1 long, 1 = thickness at the elbow; muscles, tendons and a cracked cuff
    def f(P):
        x, y, z = P; d = path(P, [(0, 0, -.06), (0, .01, .16), (.02, .02, .5), (0, .02, .8), (0, 0, 1.0)], [.27, .29, .43, .5, .44], .12); d = su(d, cap(P, (.16, .12, .3), (.2, .1, .78), .16, .28), .1); d = su(d, cap(P, (-.17, -.02, .3), (-.2, 0, .8), .16, .27), .1)
        for q in (-.13, 0, .13): d = su(d, cap(P, (q * .8, .27, .02), (q * 1.4, .4, .42), .022, .03), .035)
        m = su(d, np.maximum(d - .07, abs(z - .13) - .06), .02); return m + noise(P, 4, 3) * .012, .82 + .2 * clip(noise(P, 5, 8), -1, 1) - .25 * (abs(abs(z - .13) - .075) < .015)
    return field(f, (-.75, -.7, -.35), (.75, .75, 1.5), 96, 1100)
@shape
def fingertip():
    def f(P):
        d = su(cap(P, (0, 0, 0), (0, -.03, -.62), .235, .17), ell(P, (0, .04, -.02), (.26, .25, .22)), .1); nail = box(mv(P, 0, .14, -.62), (0, 0, 0), (.13, .035, .24), .035)
        return np.minimum(ss(d, nail - .015, .02), nail), 1 + .5 * (nail < .012)
    return field(f, (-.4, -.35, -1), (.4, .4, .35), 64, 480)
@shape
def claw(): return field(lambda P: (path(P, [(0, 0, 0), (0, .06, -.35), (0, .02, -.7), (0, -.16, -1)], [.2, .16, .09, .01], .1), .55 + .5 * clip(-P[2], 0, 1)), (-.3, -.35, -1.1), (.3, .35, .3), 60, 260)
@shape
def sucker():                                             # one link of a tentacle: ring with two suckers below, 1 long to -Z
    def f(P):
        d = cap(P, (0, 0, .08), (0, 0, -1.08), .5, .47) + .03 * np.sin(P[2] * 12.6)
        for x in (-.2, .2): e = mv(P, x, -.45, -.5); r = ln(e[0], e[2] * .8); d = su(d, ln(r - .15, e[1]) - .055, .04)
        return d + noise(P, 4, 8) * .015, 1 + .35 * (P[1] < -.42)
    return field(f, (-.7, -.75, -1.75), (.7, .7, .75), 72, 620)
# ---- serpent / dragon (own design: a storm eel with rain gills)
@shape
def eelhead():
    def f(P):
        x, y, z = P; Q = (abs(x), y, z); d = ell(P, (0, .12, .05), (.42, .34, .6)); d = su(d, path(P, [(0, .08, -.3), (0, .02, -.85), (0, -.02, -1.25)], [.32, .24, .17], .12), .15); d = su(d, cap(Q, (.1, .27, -.95), (.27, .4, -.2), .07, .12), .1)
        d = ss(d, ell(Q, (.27, .23, -.42), (.12, .09, .14)), .04); d = ss(d, ell(Q, (.09, .1, -1.38), (.05, .05, .09)), .03)
        for a, b, c, r in [((.22, .35, .1), (.42, .72, .55), (.38, .9, 1.15), .11), ((.34, .12, .2), (.7, .22, .62), (.92, .2, 1.05), .08), ((.3, -.05, .2), (.58, -.12, .6), (.74, -.2, .95), .065)]: d = su(d, path(Q, [a, b, c], [r, r * .65, .012], .05), .04)
        for i in range(5): d = su(d, cap(Q, (.17 - .008 * i, -.08, -1.2 + i * .19), (.16 - .008 * i, -.27 + .02 * i, -1.22 + i * .19), .035, .006), .015)
        d = np.maximum(d, -(y + .1 + 9 * (z > .1) + 9 * (abs(x) > .3) + .0 * z)) if False else d
        return d + .012 * np.sin(z * 30) * np.sin(x * 25) * (y > .1), 1 + .3 * clip(ln(x, z - .9) - .4, 0, 1) * (z > .4) - .45 * (ell(Q, (.27, .23, -.42), (.15, .12, .17)) < .02)
    return field(f, (-1.05, -.5, -1.55), (1.05, 1, 1.3), 120, 2400)
@shape
def eeljaw():
    def f(P):
        Q = (abs(P[0]), P[1], P[2]); d = path(P, [(0, 0, .1), (0, -.06, -.5), (0, -.05, -1.15)], [.25, .2, .13], .1); d = ss(d, ell(P, (0, .13, -.55), (.13, .12, .62)), .05); d = np.maximum(d, P[1] - .07)
        for i in range(5): d = su(d, cap(Q, (.16 - .012 * i, .02, -.35 - i * .18), (.15 - .012 * i, .2 + .015 * i, -.38 - i * .18), .035, .006), .012)
        return su(d, cap(P, (0, -.18, -1.1), (0, -.42, -1.3), .06, .01), .04)
    return field(f, (-.45, -.6, -1.5), (.45, .4, .45), 90, 900)
@shape
def eellink():                                            # body ring: belly plates below, a fin spine above, 1 long
    def f(P):
        x, y, z = P; d = ln(x, y * 1.06, np.maximum(abs(z + .5) - .5, 0)) - .5; d = np.maximum(d, 0 * d + d) - .05 * clip(np.cos((z + .5) * 3.14), 0, 1)
        d = d + .022 * np.sin(np.arctan2(y, x) * 14 + (np.floor(z * 6) % 2) * 3.1) * np.sin(z * 18.8) * (y > -.25); d = d + .03 * np.sin(z * 25) * (y < -.28)
        return su(d, path(P, [(0, .42, -.7), (0, .78, -.3), (0, .98, .15)], [.13, .08, .012], .08), .08), 1 + .45 * clip(-y - .25, 0, .4) / .4
    return field(f, (-.72, -.7, -1.35), (.72, 1.05, .45), 76, 760)
@shape
def finfan():                                             # torn fin / wing skin: root along -Z..+Z at x = 0, tip at x = 1
    u, v = np.meshgrid(np.linspace(0, 1, 26), np.linspace(-1, 1, 25), indexing='ij'); rib = abs(np.sin((v * 2.5) * np.pi)); reach = 1 - .28 * rib ** .7 - .35 * v ** 2
    return sheet(u * reach, .16 * np.sin(u * 2.6) + .05 * (rib - .5) * u, v * (.35 + .65 * u) * .8 + .25 * u * u, clip(.45 + .55 * u - .3 * rib * (1 - u) + .35 * (rib < .16), 0, 1))
# ---- shark
@shape
def shark():
    def f(P):
        x, y, z = P; Q = (abs(x), y, z); d = ell(P, (0, 0, -.1), (.34, .4, 1.15)); d = su(d, path(P, [(0, .02, .5), (0, .03, 1.2), (0, .05, 1.75)], [.29, .15, .07], .1), .12); d = su(d, path(P, [(0, .05, -.9), (0, .1, -1.35)], [.24, .07], .1), .15)
        fin = lambda q, pts, th: np.maximum(path(q, pts, [.3, .2, .03], .1), abs(q[0]) - th)
        d = su(d, np.maximum(path(P, [(0, .3, -.1), (0, .62, .12), (0, .92, .42)], [.3, .17, .02], .1), abs(x) - .05), .06); d = su(d, np.maximum(path(P, [(0, .05, 1.65), (0, .45, 1.95), (0, .8, 2.3)], [.14, .11, .01], .08), abs(x) - .04), .04); d = su(d, np.maximum(path(P, [(0, .05, 1.65), (0, -.25, 1.9), (0, -.42, 2.1)], [.12, .08, .01], .08), abs(x) - .04), .04)
        d = su(d, np.maximum(path(Q, [(.2, -.12, -.3), (.62, -.3, -.02), (.98, -.42, .35)], [.24, .13, .01], .1), abs(y + .12 + .35 * (abs(x) - .2)) - .05), .05); d = ss(d, ell(P, (0, -.3, -1.0), (.2, .13, .3)), .04)
        for i in range(5): t = i / 4; d = su(d, cap(Q, (.17 - .1 * t, -.18, -.85 - .28 * t), (.16 - .1 * t, -.3, -.86 - .28 * t), .035, .005), .01)
        for i in range(4): d = d + .02 * np.exp(-((z + .45 - i * .08) / .015) ** 2) * (abs(y) < .16) * (abs(x) > .2)
        return ss(d, ell(Q, (.24, .12, -.98), (.05, .05, .06)), .02), np.where(y < -.1 + .04 * np.sin(z * 9), 1.0, .5) * np.where(ell(Q, (.24, .12, -.98), (.07, .07, .08)) < .02, .1, 1)
    return field(f, (-1.05, -.55, -1.5), (1.05, 1, 2.4), 130, 2000, .35)
# ---- things that fall, swing, fly
@shape
def anchor():                                             # ring on top at y = 0, hangs down
    def f(P):
        x, y, z = P; Q = (abs(x), y, z); d = path(P, [(0, -.35, 0), (0, -2.5, 0)], [.13, .17], .05); e = ln(ln(x, y + .12) - .22, z) - .055; d = su(d, box(P, (0, -.62, 0), (.55, .08, .09), .06), .05); d = su(d, path(Q, [(0, -2.55, 0), (.55, -2.42, 0), (.98, -1.95, 0), (1.08, -1.6, 0)], [.2, .17, .13, .07], .1), .08)
        return np.minimum(e, su(d, box(rot(mv(Q, .98, -1.75, 0), 'z', -28), (0, 0, 0), (.24, .2, .06), .04), .05)) + noise(P, 7, 3) * .012, .8 + .3 * noise(P, 4, 9)
    return field(f, (-1.4, -2.9, -.35), (1.4, .25, .35), 110, 1300)
@shape
def bathtub():
    def f(P):
        x, y, z = P; o = ell(P, (0, .45, 0), (.72, .7, 1.25)); i = ell(P, (0, .52, 0), (.6, .6, 1.12)); d = np.maximum(ss(o, i, .03), y - .5); rim = ln(ln(x / .72, z / 1.25) * .95 - .93, (y - .5)) - .07; d = su(d, rim, .04)
        for a in (-1, 1):
            for b in (-1, 1): d = su(d, path(P, [(a * .42, -.05, b * .75), (a * .56, -.3, b * .9), (a * .5, -.42, b * 1.0)], [.12, .07, .09], .05), .05)
        return d, .92 + .2 * (y > .45) - .2 * (y < -.1)
    return field(f, (-1, -.6, -1.4), (1, .75, 1.4), 90, 1300)
@shape
def anvil():
    def f(P):
        d = box(P, (0, .62, 0), (.34, .2, .7), .05); d = su(d, path(P, [(0, .68, -.65), (0, .72, -1.0), (0, .76, -1.4)], [.2, .14, .02], .1), .08); d = su(d, box(P, (0, .28, 0), (.2, .25, .34), .05), .16); return su(d, box(P, (0, -.02, 0), (.42, .12, .58), .05), .1) + noise(P, 6, 4) * .01, .85 + .25 * noise(P, 5, 7)
    return field(f, (-.6, -.25, -1.5), (.6, .95, .85), 90, 800)
@shape
def cauldron():
    def f(P):
        x, y, z = P; r = ln(x, z); d = np.maximum(ss(ell(P, (0, 0, 0), (1, .92, 1)), ell(P, (0, .1, 0), (.84, .8, .84)), .02), y - .55); d = su(d, ln(r - .86, y - .55) - .09, .04)
        for a in (0, 2.09, 4.19): d = su(d, path(P, [(np.cos(a) * .5, -.7, np.sin(a) * .5), (np.cos(a) * .72, -1.12, np.sin(a) * .72)], [.13, .08], .05), .06)
        for s in (-1, 1): d = su(d, ln(ln(z, y - .4) - .2, x - s * 1.0) - .06, .03)
        return d + .02 * np.exp(-((y + .1) / .05) ** 2), .8 + .25 * noise(P, 4, 1)
    return field(f, (-1.2, -1.3, -1.1), (1.2, .85, 1.1), 90, 1400)
@shape
def chainlink(): return field(lambda P: (ln(ln(P[0], np.maximum(abs(P[1]) - .28, 0)) - .24, P[2]) - .085, .75 + .4 * (abs(P[1]) > .4)), (-.45, -.75, -.2), (.45, .75, .2), 56, 260)
@shape
def staff():                                              # storm lantern on a crooked stick: grip at 0, foot at y = -3.1, lantern head up to y = 3.4
    def f(P):
        x, y, z = P; w = .07 * np.sin(y * 1.7); d = path(P, [(.05, -3.1, 0), (-.05, -1.6, .04), (.04, 0, 0), (-.03, 1.4, .03), (.05, 2.2, 0)], [.06, .1, .12, .11, .13], .1)
        d = su(d, path(P, [(.05, 2.2, 0), (.5, 2.55, 0), (.62, 3.05, 0), (.3, 3.4, 0), (-.05, 3.3, 0)], [.13, .11, .09, .07, .03], .08), .06)      # the crook
        lamp = np.minimum(np.minimum(box(P, (.05, 2.98, 0), (.2, .035, .2), .03), box(P, (.05, 2.42, 0), (.22, .05, .22), .03)), ln(ln(x - .05, y - 3.13) - .1, z) - .03)
        for a in (-1, 1):
            for b in (-1, 1): lamp = np.minimum(lamp, box(P, (.05 + a * .16, 2.7, b * .16), (.025, .28, .025), .01))
        wrap = np.minimum.reduce([ln(ln(x - .04, z) - .13, y - k * .11) - .035 for k in range(-3, 4)])
        return np.minimum(su(d, wrap, .02), lamp) + noise(P, 5, 8) * .012, .75 + .25 * noise(P, 6, 2) + .2 * (lamp < .02)
    return field(f, (-.5, -3.3, -.45), (.9, 3.7, .45), 130, 1300)
@shape
def horn(): return field(lambda P: (path(P, [(0, 0, 0), (.22, .16, 0), (.36, .46, 0), (.3, .82, 0), (.16, 1.02, 0)], [.17, .15, .11, .06, .01], .1) - .012 * np.sin(P[1] * 34), .45 + .55 * clip(P[1], 0, 1)), (-.3, -.3, -.3), (.7, 1.15, .3), 70, 320)
@shape
def sword():                                              # grip at 0, point to -Z, 4 long
    def f(P):
        x, y, z = P; w = .2 * clip((z + 4) / .7, 0, 1) ** .6 + .02 * np.sin(z * 2); b = np.maximum(np.maximum(abs(x) / np.maximum(w, 1e-3) + abs(y) / .05 - 1, 0 * x - 9) * .05, np.maximum(-z - 4, z + .55)); g = path((abs(x), y, z), [(0, 0, -.5), (.38, 0, -.56), (.6, 0, -.78)], [.09, .07, .03], .05); h = cap(P, (0, 0, -.45), (0, 0, .4), .07) + .012 * np.sin(z * 50); return su(np.minimum(b, g), np.minimum(h, ell(P, (0, 0, .5), (.12, .1, .12))), .02), np.where(z < -.6, 1, .55)
    return field(f, (-.75, -.2, -4.1), (.75, .2, .7), 150, 700, .25)
@shape
def arrow():
    def f(P):
        x, y, z = P; d = cap(P, (0, 0, 0), (0, 0, -2.6), .035); h = np.maximum(abs(x) + abs(y) * 2.2 - .2 * clip((z + 3.2) / .55, 0, 1), np.maximum(-z - 3.2, z + 2.55)) * .6; v = np.maximum(np.minimum(abs(x), abs(y)) - .015, np.maximum(ln(x, y) - .2 * clip(1.2 - abs(z + .28) * 2.4, 0, 1), abs(z + .28) - .3)); return np.minimum(np.minimum(d, h), v), np.where(z < -2.5, .7, np.where(z > -.6, 1, .5))
    return field(f, (-.3, -.3, -3.3), (.3, .3, .15), 130, 420, .2)
def _disc(n, r, t): a = np.arange(n) / n * 6.283; return hull([(np.cos(x) * r * k, y, np.sin(x) * r * k) for x in a for y, k in ((t, .92), (-t, .92), (t * .6, 1), (-t * .6, 1))], lambda w, m: np.where(abs(m[:, 1]) > .9, .85 + .15 * (ln(w[:, 0], w[:, 2]) > r * .7), 1))
S['coin'] = lambda: _disc(16, .5, .06)
@shape
def petal(): u, v = np.meshgrid(np.linspace(0, 1, 7), np.linspace(-1, 1, 5), indexing='ij'); return sheet(v * .3 * np.sin(u * 2.7 + .25), .22 * u * u + .1 * v * v, .5 - u, .7 + .3 * u)
@shape
def leaf(): u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 5), indexing='ij'); return sheet(v * .3 * np.sin(u * 3.0 + .1) * (1 - .15 * np.sin(u * 40)), .1 * np.sin(u * 3) + .12 * abs(v), .5 - u, .65 + .35 * abs(v) + .1 * (v == 0))
@shape
def paper(): return sheet(*[A(k, float) for k in ([[-.5, 0, .5], [-.5, 0, .5], [-.5, 0, .5]], [[.1, 0, .06], [0, .05, 0], [-.05, 0, .1]], [[-.35] * 3, [0] * 3, [.35] * 3])], A([[1, .9, 1], [.95, .85, .95], [1, .9, 1]], float))
@shape
def note():
    return field(lambda P: su(su(ell(rot(mv(P, -.18, -.4, 0), 'z', 22), (0, 0, 0), (.2, .14, .08)), cap(P, (0, -.38, 0), (0, .5, 0), .035), .02), path(P, [(0, .5, 0), (.12, .28, 0), (.28, .12, 0), (.24, -.08, 0)], [.05, .06, .045, .015], .04), .02), (-.5, -.65, -.15), (.4, .65, .15), 64, 260, .2)
@shape
def bird():                                               # rain crow: body only
    def f(P):
        x, y, z = P; d = su(ell(P, (0, 0, .05), (.15, .15, .42)), ell(P, (0, .1, -.38), (.12, .12, .15)), .1); d = su(d, cap(P, (0, .09, -.46), (0, .05, -.72), .05, .008), .03); return su(d, box(rot(mv(P, 0, .02, .55), 'x', -8), (0, 0, 0), (.13, .02, .25), .02), .05), .7 + .3 * noise(P, 9, 2)
    return field(f, (-.3, -.3, -.8), (.3, .35, .9), 70, 380)
@shape
def birdwing():                                           # root at x = 0, tip at x = 1, five feathers
    u, v = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 9), indexing='ij'); return sheet(u * (1 - .1 * v), .1 * np.sin(u * 3.14) - .05 * v, -.2 + .12 * u * u + v * (.55 - .25 * u) * (.86 + .14 * abs(np.sin(u * 15.7))), .55 + .45 * (1 - v))
@shape
def fold():                                               # paper boat / paper bird half: sharp folds
    p = A([(0, .1, -.9), (0, .32, 0), (0, .05, .75), (.95, .3, .12), (.3, .02, -.1), (.25, .02, .45), (0, -.12, 0)], float); f = A([[0, 4, 1], [1, 4, 3], [1, 3, 5], [1, 5, 2], [0, 6, 4], [4, 6, 5], [4, 5, 3], [5, 6, 2]]); q = p * [-1, 1, 1]
    w = np.r_[p, q]; F = np.r_[f, f[:, ::-1] + len(p)]; F = np.r_[F, F[:, ::-1]]; return flat(w, F, lambda w, n: .72 + .28 * abs(n @ A([.3, .85, -.4])))
@shape
def flower():
    m = []
    for k, (n, r, y, up) in enumerate(((6, 1, 0, .28), (5, .68, .06, .5))):
        for i in range(n):
            u, v = np.meshgrid(np.linspace(0, 1, 6), np.linspace(-1, 1, 4), indexing='ij'); X = v * .3 * np.sin(u * 2.6 + .3) * r; Z = u * r; a = i / n * 6.283 + k * .5; m.append(sheet(X * np.cos(a) + Z * np.sin(a), y + up * u ** 1.5 * r + .05 * v * v, -X * np.sin(a) + Z * np.cos(a), .62 + .38 * u))
    return join(*m)
@shape
def brolly():                                             # open umbrella, tip at y = 0, handle to y = -2.6 (our hero prop)
    n, m = 48, 10; a, s = np.meshgrid(np.arange(n + 1) / n * 6.283, np.linspace(0, 1, m), indexing='ij'); ch = np.cos(np.pi / 8) / np.cos((a % (np.pi / 4)) - np.pi / 8); R = s * 1.55 * (ch * .92 + .08); top = sheet(np.cos(a) * R, -.16 - .85 * s ** 2.1 + .1 * s ** 3 * abs(np.sin(a * 4)), np.sin(a) * R, np.where((a // (np.pi / 4)) % 2 < 1, 1, .72) * (1 - .12 * s))
    return join(top, field(lambda P: np.minimum(cap(P, (0, 0, 0), (0, -2.4, 0), .04), path(P, [(0, -2.35, 0), (0, -2.62, .06), (0, -2.66, .22), (0, -2.52, .3)], [.065] * 4, .02)), (-.2, -2.85, -.2), (.2, .1, .5), 110, 300, .1))
@shape
def moon():                                               # the moon, 1 wide: seas, craters with rims and rays, more triangles where the rims are
    r = np.random.default_rng(12); U = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True); n = 130; c = U(r.normal(size=(n, 3))); R = np.r_[.34, .27, .22, .2, .17, .15, .14, .12, np.sort(.05 + .13 * r.uniform(size=n - 8) ** 2.6)[::-1]]
    c[:8] = U(A([(.25, .3, -.9), (-.55, -.25, -.8), (.6, -.45, -.65), (-.35, .65, -.65), (.9, .25, -.2), (-.9, .15, -.35), (.1, -.85, -.5), (.3, .4, .85)]))
    near = lambda q: np.arccos(clip(q @ c.T, -1, 1)) / R
    q = U(r.normal(size=(170000, 3))); d = near(q); w = .5 + 1.6 * np.exp(-((d - 1) / .16) ** 2).max(1) + .7 * (d < 1).any(1); q = q[r.uniform(size=len(q)) < w / w.max() * .5]
    for _ in range(3):                                    # spread them evenly: points that sit too close are taken out
        from scipy.spatial import cKDTree
        k = cKDTree(q); gone = np.zeros(len(q), bool); g = .0165 + .0245 * (1 - clip(np.exp(-((near(q) - 1) / .2) ** 2).max(1) + .45 * (near(q) < 1).any(1), 0, 1))
        for i, m in enumerate(k.query_ball_point(q, g)):
            if not gone[i]: gone[[x for x in m if x != i]] = True
        q = q[~gone]
    f = ConvexHull(q).simplices.copy(); P = q.T; d = near(q); sea = clip((noise(P * 1., 1.1, 31) + .1) * 2.2, 0, 1); h = .012 * noise(P * 1., 5, 7) * (1 - .6 * sea) - .012 * sea; tone = .96 - .42 * sea + .07 * noise(P * 1., 7, 5)
    for i in np.argsort(-R):
        x = d[:, i]; k = R[i] ** .8 * .3; bowl = np.where(x < 1, k * (-.72 + .95 * x ** 2.6), k * .23 * np.exp(-(x - 1) * 4.2)); mid = k * .34 * np.exp(-(x / .16) ** 2) * (R[i] > .13); inside = clip((1.06 - x) * 9, 0, 1); h = h * (1 - inside * .75) + bowl + mid
        tone = tone * (1 - inside * .34) + .2 * np.exp(-((x - 1.02) / .1) ** 2)
        if i in (0, 3, 5, 9, 12):
            t = np.cross(c[i], [.3, 1, .2]); t /= np.linalg.norm(t); b = np.cross(c[i], t); a = np.arctan2(q @ b, q @ t); tone = tone + .22 * np.maximum(0, np.sin(a * 7 + i) * .6 + np.sin(a * 13 + 2 * i) * .5) * np.exp(-(x - 1) * .75) * (x > 1)
    w = q * (.5 + h * .5)[:, None]; N = np.zeros_like(w); fn = np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]]); bad = (fn * w[f].mean(1)).sum(1) < 0; f[bad] = f[bad][:, ::-1]; fn[bad] *= -1
    for k in range(3): np.add.at(N, f[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True); tone = tone * (1 + 1.7 * ((N - q) @ U(A([.5, .75, .3])))) # slopes lit from one side, so the craters read in any light
    return w, f, N, clip(tone, .22, 1)
# ---- water
@shape
def wave():                                               # one house-high breaker, 1 wide (x), 1 tall, its hollow to -Z, bright = foam
    s, x = np.meshgrid(np.linspace(0, 1, 26), np.linspace(-.5, .5, 33), indexing='ij'); wob = .035 * np.sin(x * 11 + 1) + .02 * np.sin(x * 27)
    k = [(0, .9, 0), (.2, .62, .22), (.4, .42, .6), (.55, .28, .9), (.66, .08, 1.0), (.76, -.18, .97), (.86, -.33, .8), (.93, -.3, .66), (1, -.2, .6)]; q = A(k); Z = np.interp(s, q[:, 0], q[:, 1]) + wob * s; Y = np.interp(s, q[:, 0], q[:, 2]) + .5 * wob * s
    from scipy.ndimage import gaussian_filter1d as g; Z, Y = g(Z, 1.2, axis=0, mode='nearest'), g(Y, 1.2, axis=0, mode='nearest'); a = sheet(x, Y, Z, clip(.35 + .25 * np.sin(s * 40 + x * 9) * (s < .6) * .3 + 1.1 * (s > .62) * (.55 + .45 * np.sin(x * 60) ** 2), 0, 1))
    t, x2 = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-.5, .5, 33), indexing='ij'); q = A([(0, -.05, 0), (.25, .1, .08), (.55, .22, .38), (.8, .16, .72), (1, -.12, .88)]); w2 = .03 * np.sin(x2 * 11 + 1); inner = sheet(x2, np.interp(t, q[:, 0], q[:, 2]) + w2 * t, np.interp(t, q[:, 0], q[:, 1]) + w2 * t, clip(.3 + .35 * t + .16 * np.sin(x2 * 44 + t * 5), 0, 1)); return join(a, inner)
@shape
def sickle():                                             # flying blade: a sharp crescent in the X/Z plane, 1 wide from tip to tip, its bow to -Z, thin at both edges
    u, v = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 9), indexing='ij'); a = u * 1.38; w = .115 * np.cos(u * np.pi / 2) ** .9 + .001; r = .51 + v * w * np.where(v > 0, 1.1, .8); x, z = np.sin(a) * r, .45 - np.cos(a) * r; h = .035 * (1 - v * v) * np.cos(u * np.pi / 2) ** .7
    c = clip(.5 + .5 * (v > .1), 0, 1); w1, f1, n1, c1 = sheet(x, h, z, c, False); w2, f2, n2, c2 = sheet(x, -h, z, c, False); up = n1[:, 1].mean() > 0
    return join((w1, f1 if up else f1[:, ::-1], n1 if up else -n1, c1), (w2, f2[:, ::-1] if up else f2, -n2 if up else n2, c2))
@shape
def swell():                                              # the whole great wave in one piece: 1 wide, 1 tall in the middle, falls off to both ends, curls over to -Z
    from scipy.ndimage import gaussian_filter1d as g
    X = np.linspace(-.5, .5, 57); e = 1 - .62 * (2 * abs(X)) ** 2.2 - .1 * (2 * abs(X)) ** 8 + .035 * np.sin(X * 17 + 1) + .02 * np.sin(X * 41); curl = clip(1.15 - 1.5 * abs(X) ** 1.3 * 1.6, .35, 1) + .06 * np.sin(X * 23)
    q = A([(0, 1.0, 0), (.16, .72, .16), (.34, .5, .47), (.5, .34, .79), (.62, .13, .97), (.71, -.1, .99), (.79, -.29, .88), (.85, -.37, .74), (.9, -.31, .67), (1, -.16, .74)]); s, x = np.meshgrid(np.linspace(0, 1, 27), X, indexing='ij')
    Z = np.interp(s, q[:, 0], q[:, 1]); Y = np.interp(s, q[:, 0], q[:, 2]); Z, Y = g(Z, 1.1, axis=0, mode='nearest'), g(Y, 1.1, axis=0, mode='nearest'); seam = clip((.9 - s) * 8, 0, 1); rib = seam * (.012 * np.sin(x * 62 + 3 * s) + .02 * np.sin(x * 29 - 4 * s)); over = clip((s - .5) * 3, 0, 1); rag = over * (.035 * np.sin(x * 71) + .03 * np.sin(x * 37 + 1)) * clip((s - .7) * 5, 0, 1) * seam
    Z = Z * np.where(Z < .2, 1 - over * (1 - curl), 1) + rib + rag; top = Y * e + rib * .5 - rag; a = sheet(x, top, Z, clip(.3 + .5 * clip(Y, 0, 1) ** 1.3 + .1 * np.sin(x * 62 + 3 * s) + .07 * np.sin(s * 34 + x * 12) + .4 * clip(np.sin(x * 58 + 2.4 * np.sin(x * 17 + s * 5)) - .72, 0, 1) * 3 * clip(1.2 - abs(s - .55) * 2, 0, 1) + .3 * clip((s - .6) * 5, 0, 1), .22, 1), False)
    t, x2 = np.meshgrid(np.linspace(0, 1, 15), X, indexing='ij'); q = A([(0, -.12, 0), (.2, .1, .05), (.5, .26, .34), (.78, .2, .68), (1, -.16, .74)]); r2 = .014 * np.sin(x2 * 62 + t * 6) * clip((.88 - t) * 5, 0, 1); Z2 = g(np.interp(t, q[:, 0], q[:, 1]), .8, axis=0, mode='nearest'); Z2 = Z2 * (1 + (curl - 1) * clip((t - .62) / .38, 0, 1)) + r2
    Y2 = g(np.interp(t, q[:, 0], q[:, 2]), .8, axis=0, mode='nearest') * e; Y2, Z2 = Y2 - .035 * np.sin(np.pi * t) ** .5, Z2 - .03 * np.sin(np.pi * t) ** .5; low = top[-6:].min(0) - .016; Y2[-2], Y2[-1], Z2[-1] = np.minimum(Y2[-2], low), low, Z[-7:].min(0) - .006      # the inner skin laps over the last rows of the outer one: no gap, no dark line
    b = sheet(x2, Y2, Z2, clip(.24 + .5 * t ** 1.2 + .1 * np.sin(x2 * 62 + t * 6) + 1.1 * clip(np.sin(x2 * 74 + 2 * np.sin(x2 * 23 + t * 4)) - .7, 0, 1) * (.35 + t), .16, 1), False); w, f, n, c = a; a = (w, f[:, ::-1], -n, c); return join(a, b)
@shape
def lid():                                                # half of an eyelid: a shell round a ball of radius 1 (pole up, edge at y = 0, front = -Z) with a thick rolled rim and folds
    a, s = np.meshgrid(np.linspace(0, 2 * np.pi, 65), np.linspace(0, 1, 23), indexing='ij'); th = np.interp(s, [0, .72, 1], [0, 1.56, 1.6]); fold = .02 * np.sin(th * 15 + 1.1 * np.sin(a * 2)) * clip(th - .35, 0, 1) + .012 * np.sin(a * 21) * np.sin(th)
    r = np.interp(s, [0, .5, .66, .74, .8, .87, .94, 1], [1.07, 1.075, 1.1, 1.18, 1.21, 1.17, 1.07, 1.01]) + fold * (s < .75); drop = np.interp(s, [0, .72, .8, .87, .94, 1], [0, 0, -.055, -.09, -.07, -.01])
    w, f, n, c = sheet(np.sin(a) * np.sin(th) * r, np.cos(th) * r + drop, -np.cos(a) * np.sin(th) * r, clip(.62 + 9 * fold + .3 * np.interp(s, [.6, .8, .95], [0, 1, -1.2]), .15, 1), False)
    return (w, f, n, c) if (n * w).sum() > 0 else (w, f[:, ::-1], -n, c)
@shape
def whirlwall():                                          # ring of water round a whirlpool, 1 = radius of the crest; arms of foam run down into the middle
    a, s = np.meshgrid(np.linspace(0, 2 * np.pi, 113), np.linspace(0, 1, 19), indexing='ij'); q = A([(0, 1.42, 0), (.14, 1.24, .09), (.27, 1.08, .25), (.37, .98, .3), (.47, .88, .25), (.62, .66, .12), (.8, .42, .05), (1, .16, .02)])
    r = np.interp(s, q[:, 0], q[:, 1]); y = np.interp(s, q[:, 0], q[:, 2]); tw = 5 * a + 7 * np.log(r); top = np.exp(-((s - .36) / .17) ** 2); y = y * (1 + .38 * np.sin(tw)) + .035 * top * np.sin(11 * a + 3) + .02 * np.sin(3 * tw) * (s < .9); r = r + top * (.05 * np.sin(tw + 1) + .02 * np.sin(13 * a)) + .05 * np.sin(4 * a) * (s < .2)
    w, f, n, c = sheet(np.cos(a) * r, np.maximum(y, .012), np.sin(a) * r, clip(.42 + .4 * clip(np.sin(tw) - .1, 0, 1) + .35 * top * (.5 + .5 * np.sin(9 * a + 2)) + .12 * np.sin(3 * tw), .15, 1), False)
    return (w, f, n, c) if n[:, 1].mean() > 0 else (w, f[:, ::-1], -n, c)
@shape
def splashcrown():                                        # sheet of water thrown up all round, rim ends in ropes; 1 = radius at the rim
    a, s = np.meshgrid(np.linspace(0, 6.283, 97), np.linspace(0, 1, 11), indexing='ij'); f = .5 + .5 * np.sin(a * 13 + 1.5 * np.sin(a * 3)); L = 1 + .55 * f ** 3 * s ** 2; r = .42 + .5 * s ** 1.5 * L + .06 * np.sin(a * 5) * s
    return sheet(np.cos(a) * r, .85 * s * L * (1 - .16 * s) + .05 * np.sin(a * 4) * s, np.sin(a) * r, clip(.38 + .3 * s + .45 * (s > .8) + .25 * f * s, 0, 1))
@shape
def blob(): return field(lambda P: ell(P, (0, 0, 0), (1, 1, 1)) + .09 * noise(P, 1.6, 6), [-1.3] * 3, [1.3] * 3, 50, 700, .25)
def _froth(line, wide, k, squash, seed, ring=9):         # foam that sits on a crest: a lumpy roll along `line`, wide(u) = its thickness, never the same twice
    from scipy.ndimage import gaussian_filter1d as g
    u = np.linspace(0, 1, k); at = np.stack([np.interp(u, np.linspace(0, 1, len(line)), line[:, i]) for i in range(3)], 1); d = np.gradient(at, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); up = A([0, 1, 0.]); s = np.cross(up, d); s /= np.linalg.norm(s, axis=1, keepdims=True); v = np.cross(d, s)
    R = np.random.default_rng(seed); th = np.linspace(0, 2 * np.pi, ring + 1); lump = g(g(R.random((k, ring)), 1.1, axis=0), .8, axis=1, mode='wrap'); lump = (lump - lump.min()) / np.ptp(lump); lump = np.c_[lump, lump[:, :1]]; r = wide(u)[:, None] * (.45 + 1.15 * lump)
    P = at[:, None] + (np.cos(th)[None, :, None] * s[:, None] * r[..., None] + np.sin(th)[None, :, None] * v[:, None] * r[..., None]) * A(squash); w, f, n, c = sheet(P[..., 0], P[..., 1], P[..., 2], clip(.62 + .5 * lump, 0, 1), False)
    out = (n * (w - np.repeat(at, ring + 1, 0))).sum(1).mean() > 0; return (w, f, n, c) if out else (w, f[:, ::-1], -n, c)
@shape
def froth(): w = swell()[0].reshape(-1, 3)[:27 * 57].reshape(27, 57, 3); return _froth(w[19], lambda u: .043 * np.sin(np.pi * clip(u, .02, .98)) ** .6 * (.75 + .5 * np.sin(u * 23) ** 2), 120, (.7, 1, 1.5), 4)      # lies on the lip of `swell`: same place, same size
@shape
def whirlfroth():                                         # lies on the crest of `whirlwall`: five arcs that thin out to both ends
    w = whirlwall()[0].reshape(113, 19, 3); a = np.linspace(0, 2 * np.pi, 113); rows = w[:, 7]; top = np.sin(5 * a + 7 * np.log(.96)); return _froth(rows, lambda u: .05 * clip(np.interp(u, np.linspace(0, 1, 113), top) + .45, 0, 2) ** .8, 200, (1, .8, 1), 9, 8)
@shape
def stream():                                             # falling liquid, 1 tall (y 0..1), about 1 wide: ropes that wind round each other, so that it runs down when it turns
    h, a = np.meshgrid(np.linspace(0, 1, 33), np.linspace(0, 2 * np.pi, 25), indexing='ij'); tw = 3 * a + h * 9; r = .36 + .07 * np.sin(tw) + .045 * np.sin(5 * a - h * 14 + 1) + .03 * np.sin(2 * a + h * 23); w, f, n, c = sheet(np.cos(a) * r, h, np.sin(a) * r, clip(.62 + .3 * np.sin(tw) + .14 * np.sin(5 * a - h * 14 + 1), .2, 1), False)
    return (w, f, n, c) if (n * w * A([1, 0, 1])).sum() > 0 else (w, f[:, ::-1], -n, c)
@shape
def tongue():                                             # rope of water / slime / fire root: base 0, tip y = 1, leans to -Z
    return field(lambda P: (path(P, [(0, 0, 0), (0, .35, .05), (0, .7, -.05), (0, 1, -.28)], [.2, .13, .085, .02], .08) + .015 * np.sin(P[1] * 22 + P[0] * 9), .6 + .4 * P[1]), (-.35, -.2, -.5), (.35, 1.1, .35), 66, 380)
# ---- helpers: a guard of paving stones, skull mask, giant eye
def _block(seed, s): return field(lambda P: (box(P, (0, 0, 0), s, .12) + noise(P, 2.5, seed) * .05 - .02 * abs(noise(P, 7, seed + 1)), .75 + .3 * noise(P, 4, seed)), [-x - .2 for x in s], [x + .2 for x in s], 56, 420, .45)
S['stoneblock'] = lambda: _block(3, (.5, .5, .5))
@shape
def mask():
    def f(P):
        x, y, z = P; Q = (abs(x), y, z); d = box(P, (0, 0, 0), (.5, .52, .46), .16); d = su(d, box(P, (0, .3, -.42), (.46, .09, .12), .05), .06); d = ss(d, box(rot(mv(Q, .21, .1, -.5), 'z', 14), (0, 0, 0), (.14, .055, .2), .03), .02); d = ss(d, box(P, (0, -.27, -.5), (.24, .035, .1), .02), .02); d = su(d, box(P, (0, .02, -.5), (.055, .16, .07), .03), .04); return su(d, path(Q, [(.42, .4, 0), (.66, .62, .05), (.72, .95, .1)], [.13, .1, .02], .05), .05) + noise(P, 6, 5) * .015, 1 - .75 * (box(rot(mv(Q, .21, .1, -.5), 'z', 14), (0, 0, 0), (.15, .065, .2), .03) < .015)
    return field(f, (-.9, -.7, -.75), (.9, 1.05, .65), 90, 1100)
@shape
def skull():
    def f(P):
        Q = (abs(P[0]), P[1], P[2]); d = su(ell(P, (0, .15, .08), (.44, .46, .52)), box(P, (0, -.28, -.2), (.24, .16, .2), .1), .16); d = su(d, cap(Q, (.3, -.02, -.3), (.36, -.06, .05), .07), .06); d = ss(d, ell(Q, (.18, .04, -.42), (.13, .12, .16)), .04); d = ss(d, ell(P, (0, -.13, -.44), (.05, .08, .1)), .03)
        for i in range(4): d = ss(d, cap(Q, (.03 + i * .065, -.28, -.45), (.03 + i * .065, -.45, -.42), .012), .015)
        return d + noise(P, 6, 5) * .008, 1 - .8 * (ell(Q, (.18, .04, -.4), (.14, .13, .17)) < .01)
    return field(f, (-.6, -.6, -.65), (.6, .75, .75), 90, 1100)
@shape
def eye():                                                # looks to -Z; the slit and iris are dark in the shade channel
    def f(P):
        x, y, z = P; r = ln(x, y); s = np.where((r < .42) & (z < 0), .62 + .3 * np.sin(np.arctan2(y, x) * 23) * clip(r * 3, 0, 1), 1.); s = np.where((abs(x) < .1 * np.sqrt(clip(1 - (y / .36) ** 2, 0, 1))) & (z < 0), .02, s); s = np.where((abs(r - .43) < .03) & (z < 0), .15, s); return su(ell(P, (0, 0, 0), (1, 1, 1)), ell(P, (0, 0, -.62), (.5, .5, .5)), .08), s
    return field(f, [-1.2] * 3, [1.2] * 3, 90, 3400, .1)
# ---- people: every piece fits the joints of an R15 body (origin = middle of that body part, front = -Z)
def _fold(P, k=.02, f=9., a=0.): return k * np.sin(P[1] * f + 2.2 * np.sin(P[0] * 3.1 + a) + 1.7 * np.sin(P[2] * 2.7 + a)) + k * .5 * np.sin(P[1] * f * 2.1 + P[0] * 5 + a * 3)
@shape
def d_head():
    def f(P):
        x = abs(P[0]); d = box(P, (0, .1, .02), (.56, .5, .54), .3); d = su(d, box(P, (0, -.3, -.06), (.44, .3, .46), .24), .16)               # skull, jaw
        d = su(d, ell((x, P[1], P[2]), (.33, -.2, -.42), (.2, .17, .16)), .14); d = su(d, ell(P, (0, -.5, -.42), (.17, .12, .14)), .1)              # cheeks, chin
        d = ss(d, ell((x, P[1], P[2]), (.27, .06, -.66), (.17, .15, .12)), .08); d = su(d, cap(P, (0, .04, -.55), (0, -.12, -.63), .035, .065), .05)   # eye sockets, nose
        d = su(d, cap((x, P[1], P[2]), (.12, .2, -.55), (.4, .19, -.5), .045, .03), .06)                                                              # brow bone
        ear = ss(ell((x, P[1], P[2]), (.6, -.04, .06), (.08, .19, .14)), ell((x, P[1], P[2]), (.68, -.03, .03), (.05, .11, .08)), .04); d = su(d, ear, .03); d = su(d, cap(P, (0, -.5, .06), (0, -.72, .06), .28), .08)
        return d, 1 - .12 * np.exp(-((x - .27) ** 2 + (P[1] - .06) ** 2) / .02)
    return field(f, (-.75, -.8, -.75), (.75, .7, .7), 96, 1300, .35)
@shape
def d_hair_a():                                           # short and wild, swept to one side
    def f(P):
        d = ss(box(P, (0, .2, .06), (.63, .52, .6), .32), box(P, (0, -.18, -.3), (.8, .46, .56), .1), .06); r = np.random.default_rng(4)
        for i in range(26):
            a, h = r.uniform(-2.7, 2.7), r.uniform(.15, .62); b = A([np.sin(a) * .5, h, np.cos(a) * .48 + .04]); o = A([np.sin(a) * .5 + .28, .16 + .25 * r.random(), np.cos(a) * .42]); d = su(d, cap(P, b, b + o * r.uniform(.45, .8), .15, .02), .05)
        for i in range(7): x = -.48 + i * .15; d = su(d, cap(P, (x, .5, -.42), (x + .17, .2 + .06 * (i % 2), -.63), .12, .025), .04)               # fringe
        for s in (-1, 1): d = su(d, cap(P, (s * .58, .2, -.16), (s * .6, -.16, -.2), .1, .03), .04)
        return d + .012 * np.sin(P[0] * 34 + P[1] * 16 + 3 * np.sin(P[2] * 5)), .72 + .3 * np.sin(P[0] * 34 + P[1] * 16 + 3 * np.sin(P[2] * 5)) ** 2
    return field(f, (-1.1, -.45, -1.05), (1.25, 1.35, 1.15), 120, 1500, .5)
@shape
def d_hair_b():                                           # long, tied into a tail
    def f(P):
        d = ss(box(P, (0, .2, .08), (.64, .5, .6), .32), box(P, (0, -.16, -.32), (.8, .44, .54), .12), .05); d = su(d, ell(P, (0, .34, .78), (.16, .17, .14)), .04)
        d = su(d, path(P, [(0, .34, .8), (.03, .42, 1.12), (.02, .05, 1.36), (-.05, -.5, 1.3), (.04, -.95, 1.12)], [.13, .24, .27, .2, .02], .08), .03)
        for s in (-1, 1): d = su(d, path(P, [(s * .1, .62, -.44), (s * .42, .42, -.6), (s * .6, .02, -.42), (s * .6, -.42, -.3)], [.1, .13, .09, .015], .06), .05)
        q = np.sin(P[0] * 30 + 6 * np.sin(P[1] * 2.4) + P[2] * 9); return d + .012 * q, .72 + .3 * q * q
    return field(f, (-.85, -1.1, -.85), (.85, .95, 1.75), 120, 1500, .5)
@shape
def d_hair_c():                                           # flat cap with a brim, hair below
    def f(P):
        d = su(ell(P, (0, .46, .06), (.86, .34, .84)), box(P, (0, .36, .04), (.63, .16, .61), .12), .08); d = np.maximum(d, -(P[1] - .24)); d = su(d, ell(rot(mv(P, 0, .3, -.66), 'x', -12), (0, 0, 0), (.48, .05, .34)), .05); d = np.minimum(d, ell(P, (0, .8, .06), (.09, .05, .09)))
        seam = abs(np.sin(np.arctan2(P[0], P[2] - .06) * 3)); return d + .014 * (seam < .12), .82 + .18 * (seam > .12) + .1 * noise(P, 9, 2)
    return field(f, (-1, .1, -1.2), (1, .95, 1.05), 110, 1000, .5)
@shape
def d_hair_d():                                           # hair under the cap
    def f(P):
        q = np.sin(P[0] * 32 + 3 * np.sin(P[1] * 3) + P[2] * 14); d = ss(box(P, (0, .06, .1), (.63, .44, .57), .28), box(P, (0, -.2, -.66), (.5, .7, .5), .1), .05); d = np.maximum(d, P[1] - .4); return d + .014 * q + .03 * np.sin(P[0] * 9) * (P[1] < -.1), .7 + .3 * q * q
    return field(f, (-.85, -.6, -.7), (.85, .5, .85), 90, 900, .5)
@shape
def d_chest():                                            # jacket, open collar, seam and pockets; the shoulders are part of the sleeves
    def f(P):
        x = abs(P[0]); d = box(P, (0, 0, 0), (.9, .8, .5), .3); d = su(d, ell((x, P[1], P[2]), (.42, .26, -.4), (.42, .36, .16)), .16); d = su(d, box(P, (0, -.68, 0), (.9, .2, .53), .16), .06); d = su(d, ell((x, P[1], P[2]), (.86, .5, 0), (.36, .3, .4)), .2)
        d = d - _fold(P, .012, 8); d = np.where(P[2] < 0, ss(d, box(P, (0, -.02, -.6), (.022, .85, .12), .01), .03), d); d = ss(d, box((x, P[1], P[2]), (.46, -.33, -.6), (.24, .012, .16), .005), .02); d = su(d, box((x, P[1], P[2]), (.46, -.27, -.52), (.25, .06, .04), .03), .015); return d, 1 - .1 * (x < .04)
    return field(f, (-1.15, -1.05, -.8), (1.15, 1, .8), 110, 1300, .45)
@shape
def d_collar():
    def f(P):
        r = ln(P[0] / 1.25, P[2] + .02); y = P[1] - .8 - .16 * clip(P[2] * 2, -1, 1); d = np.maximum(abs(r - .43 - .12 * (y + .1)) - .055, abs(y) - .2); d = ss(d, cap(P, (0, .9, -.9), (0, .62, -.4), .06, .15), .06); x = abs(P[0]); return su(d, np.maximum(ell((x, P[1], P[2]), (.27, .55, -.57), (.17, .3, .06)), .12 - x), .03) - .02
    return field(f, (-1, .1, -.95), (1, 1.35, .8), 90, 700, .5)
@shape
def d_hips():
    def f(P): x = abs(P[0]); d = su(box(P, (0, .02, 0), (.92, .3, .5), .2), ell((x, P[1], P[2]), (.48, -.2, .02), (.46, .26, .5)), .1); return d - _fold(P, .012, 11)
    return field(f, (-1.1, -.6, -.75), (1.1, .5, .75), 76, 600, .4)
@shape
def d_belt():
    def f(P): d = np.maximum(box(P, (0, .2, 0), (.985, .11, .565), .19), abs(P[1] - .2) - .1) - .012; x = abs(P[0]); d = np.minimum(d, box((x, P[1], P[2]), (.7, .1, -.5), (.16, .24, .15), .05)); return np.minimum(d, box((x, P[1], P[2]), (.7, .24, -.56), (.18, .09, .15), .03))
    return field(f, (-1.15, -.3, -.8), (1.15, .5, .75), 100, 800, .5)
@shape
def d_buckle(): return field(lambda P: ss(box(P, (0, .2, -.6), (.17, .14, .05), .03), box(P, (0, .2, -.6), (.1, .075, .2), .02), .01), (-.3, -.05, -.75), (.3, .45, -.45), 50, 220)
@shape
def d_uarm():                                             # sleeve with a round shoulder
    def f(P): d = su(cap(P, (0, .3, 0), (0, -.44, 0), .37, .3), ell(P, (-.04, .32, 0), (.44, .38, .43)), .12); return d - _fold(P, .018, 12, 1.) - .02 * (abs(P[1] - .02) < .025)
    return field(f, (-.7, -.95, -.7), (.7, .95, .7), 76, 700, .45)
@shape
def d_larm():
    def f(P): d = cap(P, (0, .34, .02), (0, -.44, 0), .3, .28); return d - _fold(P, .024, 13, 2.) * clip((P[1] + .3) * 3, 0, 1)
    return field(f, (-.6, -.85, -.6), (.6, .85, .6), 70, 560, .45)
@shape
def d_cuff():
    def f(P): r = ln(P[0], P[2]); d = np.maximum(abs(r - .31) - .06, abs(P[1] + .4) - .12) - .02; return d - .008 * np.sin(np.arctan2(P[0], P[2]) * 24)
    return field(f, (-.6, -.65, -.6), (.6, -.15, .6), 76, 460, .4)
def _hand(P, bend, spread):                                # right hand, arm above, palm to -X (towards the body), thumb to the front
    d = su(box(P, (0, .02, 0), (.17, .24, .29), .14), cap(P, (0, .2, 0), (0, .1, 0), .24), .08); base = -.2
    for i, z in enumerate((-.21, -.07, .07, .2)):
        a = A([.02, base, z]); l = (.2, .23, .22, .17)[i]; p = [a]
        for k in range(3): t = np.radians(bend[k]) if k == 0 else t + np.radians(bend[k]); q = p[-1] + A([-np.sin(t), -np.cos(t), (z * spread) * (k == 0)]) * l * (1, .8, .62)[k]; p.append(q)
        d = su(d, path(P, p, [.085, .08, .074, .062], .02), .035)
    t = [A([-.06, .06, -.27]), A([-.13, -.1, -.4]), A([-.2 - .1 * (bend[1] > 40), -.24, -.36 + .16 * (bend[1] > 40)])]; return su(d, path(P, t, [.1, .09, .07], .04), .05)
@shape
def d_hand(): return field(lambda P: _hand(P, (12, 16, 14), .5), (-.6, -.95, -.65), (.4, .4, .5), 96, 900, .55)
@shape
def d_open(): return field(lambda P: _hand(P, (-6, 4, 4), 1.3), (-.5, -1.05, -.7), (.4, .4, .6), 96, 900, .55)
@shape
def d_fist(): return field(lambda P: _hand(P, (78, 88, 62), .1), (-.6, -.6, -.65), (.4, .4, .5), 90, 800, .55)
def _left(f): w, t, n, c = f(); return w * A([-1, 1, 1]), t[:, ::-1], n * A([-1, 1, 1]), c
@shape
def d_uarm_l(): return _left(d_uarm)
@shape
def d_hand_l(): return _left(d_hand)
@shape
def d_open_l(): return _left(d_open)
@shape
def d_fist_l(): return _left(d_fist)
@shape
def d_uleg():
    def f(P): d = su(cap(P, (0, .3, 0), (0, -.42, 0), .45, .38), ell(P, (0, .2, .06), (.46, .5, .46)), .1); return d - _fold(P, .018, 9, 3.) - .012 * (abs(abs(P[0]) - .4) < .02)
    return field(f, (-.65, -.95, -.65), (.65, .95, .65), 72, 620, .45)
@shape
def d_lleg():
    def f(P): d = su(cap(P, (0, .34, 0), (0, -.3, .02), .39, .34), ell(P, (0, .3, -.2), (.28, .24, .22)), .1); return d - _fold(P, .024, 13, 4.) * clip(P[1] * 3 + .6, 0, 1)
    return field(f, (-.6, -.8, -.6), (.6, .85, .6), 72, 560, .45)
@shape
def d_boot():                                             # shaft with a turned-down edge and laces, sits on the lower leg
    def f(P):
        r = ln(P[0], P[2]); d = cap(P, (0, .02, .02), (0, -.6, .02), .4, .37); d = np.maximum(d, P[1] - .04); d = su(d, np.maximum(abs(r - .41) - .06, abs(P[1] - .0) - .11) - .02, .03)
        for i in range(4): y = -.16 - .13 * i; d = su(d, cap(P, (-.13, y, -.36), (.13, y + .05, -.36), .028), .015)
        return d
    return field(f, (-.6, -.75, -.6), (.6, .25, .6), 84, 700, .5)
@shape
def d_foot():
    def f(P): d = su(box(P, (0, .02, .1), (.37, .19, .37), .15), ell(P, (0, -.02, -.4), (.39, .2, .36)), .16); d = np.maximum(d, -P[1] - .09); return su(d, cap(P, (0, .3, .1), (0, .1, .1), .33), .08) - .01 * (abs(P[2] + .32 + .1 * abs(P[0])) < .02)
    return field(f, (-.6, -.3, -.95), (.6, .5, .65), 80, 600, .4)
@shape
def d_sole():
    return field(lambda P: np.maximum(su(box(P, (0, -.12, .1), (.4, .2, .42), .18), ell(P, (0, -.12, -.4), (.43, .3, .4)), .1), abs(P[1] + .13) - .055), (-.6, -.3, -.95), (.6, .05, .65), 90, 420, .3)
@shape
def d_scarf():                                            # the wound part; the ends are d_scarfend
    def f(P):
        t = np.arctan2(P[0], P[2]); r = ln(P[0] / 1.18, P[2]); d = None
        for k, (y, R, w) in enumerate(((.02, .52, .15), (.2, .47, .13), (-.12, .5, .12))): e = ln(r - R - .03 * np.sin(t * 5 + k), (P[1] - y - .06 * np.sin(t + k * 2)) * .8) - w - .012 * np.sin(t * 30 + k); d = e if d is None else su(d, e, .03)
        return su(d, ell(P, (.24, -.08, -.6), (.17, .17, .14)), .05)
    return field(f, (-1, -.5, -.95), (1, .55, .9), 96, 900, .55)
@shape
def d_scarfend():                                         # one link, hangs from 0 to -1 (Y), wool ribs
    def f(P): d = box(P, (0, -.5, 0), (.21, .56, .055), .05); return d - .014 * np.sin(P[0] * 60), .8 + .2 * np.cos(P[0] * 60)
    return field(f, (-.35, -1.15, -.15), (.35, .15, .15), 90, 260, .3)
@shape
def d_brow():                                             # an eyebrow, 1 wide: thick at the nose (-X), thin outside, a soft arch, combed hairs
    def f(P): x = clip(P[0], -.5, .5); w = .13 * (1 - .62 * (x + .5) ** 1.6); y = .1 - .5 * (x + .02) ** 2; h = .02 * np.sin((P[0] * 1.6 + P[1]) * 46); return (ln(P[0] - x * .9, (P[1] - y) * 1., P[2] * .8) - w - h) * .8, .85 + 6 * h
    return field(f, (-.7, -.3, -.3), (.7, .4, .3), 110, 260, .2)
@shape
def d_smile():                                            # a laughing mouth, 1 wide: straight above, round below, the corners pulled up
    def f(P): y = P[1] - .55 * P[0] ** 2; return np.maximum(np.maximum(ln(P[0] * .92, y * 1.15) - .46, y - .05), abs(P[2]) - .1) - .03
    return field(f, (-.62, -.6, -.2), (.62, .4, .2), 110, 260, .1)
@shape
def d_grin():                                             # its upper teeth
    def f(P): y = P[1] - .55 * P[0] ** 2; return np.maximum(np.maximum(abs(P[0]) - .37, abs(y + .035) - .06), abs(P[2]) - .1) - .02
    return field(f, (-.5, -.2, -.2), (.5, .3, .2), 90, 200, .1)
@shape
def d_brolly():                                           # closed umbrella on the back
    def f(P):
        t = np.arctan2(P[0], P[2]); r = ln(P[0], P[2]); y = P[1]; R = np.interp(y.ravel(), [-1.5, -1.3, .2, .75, .95], [.02, .06, .19, .13, .03]).reshape(y.shape) if hasattr(y, 'ravel') else .1; d = np.maximum((r - R * (1 + .16 * np.sin(t * 8 + y * 3))) * .8, np.maximum(y - .95, -1.5 - y)); d = su(d, cap(P, (0, .9, 0), (0, 1.35, 0), .045), .02); return su(d, path(P, [(0, 1.3, 0), (0, 1.55, 0), (.12, 1.68, 0), (.26, 1.6, 0), (.27, 1.46, 0)], [.055] * 5, .03), .02), .7 + .3 * np.sin(t * 8 + y * 3)
    return field(f, (-.4, -1.7, -.35), (.45, 1.85, .35), 120, 800, .4)
import shapes_hero; shapes_hero.add(globals())  # the classic block hero
import shapes_tide; shapes_tide.add(globals())  # waves, pillar, cut and galaxy of the Star Tide, rain that can stand still
def build(n):
    w, f, N, c = S[n](); a = np.linalg.norm(np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]]), axis=1); f = f[a > 1e-9]; k = np.linalg.norm(N, axis=1); N = np.where(k[:, None] > .5, N / (k[:, None] + 1e-9), A([0, 1., 0]))      # no faces without an area, no arrows without a length: Roblox refuses both
    return n, w.astype(np.float32), f.astype(np.int32), N.astype(np.float32), c.astype(np.float32)
def luau(n, w, f, N, c):
    lo, hi = w.min(0), w.max(0); q = np.round((w - lo) / (hi - lo + 1e-9) * 65535).astype('<u2'); nn = np.round(clip(N, -1, 1) * 127).astype('i1'); cc = np.round(c * 255).astype('u1'); assert len(w) < 65535
    data = b''.join(q[i].tobytes() + nn[i].tobytes() + cc[i:i + 1].tobytes() for i in range(len(w))) + f.astype('<u2').tobytes(); r = lambda v: ', '.join(f'{x:.4f}' for x in v)
    open(f'{ROOT}/src/Shapes/{n}.luau', 'w').write(f'-- made by tools/shapes.py, do not edit\nreturn {{ v = {len(w)}, f = {len(f)}, lo = {{ {r(lo)} }}, hi = {{ {r(hi)} }}, d = "{base64.b64encode(data).decode()}" }}\n')
def glb(ms, out):
    b, views, acc, meshes, nodes = b'', [], [], [], []
    for i, (n, w, f, N, c) in enumerate(ms):
        ids = []
        for a, ct, ty, tg in ((w, 5126, 'VEC3', 34962), (N, 5126, 'VEC3', 34962), (np.repeat(c[:, None], 3, 1).astype('f4'), 5126, 'VEC3', 34962), (f.reshape(-1).astype('<u4'), 5125, 'SCALAR', 34963)):
            views.append(dict(buffer=0, byteOffset=len(b), byteLength=a.nbytes, target=tg)); e = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty)
            if len(ids) == 0: e.update(min=[float(x) for x in w.min(0)], max=[float(x) for x in w.max(0)])
            acc.append(e); ids.append(len(acc) - 1); b += a.tobytes()
        meshes.append(dict(name=n, primitives=[dict(attributes=dict(POSITION=ids[0], NORMAL=ids[1], COLOR_0=ids[2]), indices=ids[3])])); nodes.append(dict(name=n, mesh=i, translation=[(i % 7) * 4.5, 0, (i // 7) * 6.]))
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(b))])).encode(); j += b' ' * (-len(j) % 4)
    open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)
if __name__ == '__main__':
    want = sys.argv[1:] or list(S)
    with ProcessPoolExecutor() as ex: ms = list(ex.map(build, want))
    for m in ms: luau(*m)
    p = f'{ROOT}/out/shapes.json'; J = json.load(open(p)) if os.path.exists(p) and sys.argv[1:] else {}
    for n, w, f, N, c in ms: J[n] = dict(p=[round(float(x), 4) for x in w.reshape(-1)], n=[round(float(x), 2) for x in N.reshape(-1)], c=[round(float(x), 2) for x in c], i=f.reshape(-1).tolist()); print(f'{n:12} {len(f):5} triangles  {np.round(w.max(0) - w.min(0), 2)}')
    json.dump(J, open(p, 'w'), separators=(',', ':')); z = {}
    for n in J: q = A(J[n]['p']).reshape(-1, 3); z[n] = [round(float(x), 4) for x in [*(q.max(0) - q.min(0)), *((q.max(0) + q.min(0)) / 2)]]
    json.dump(z, open(f'{ROOT}/out/sizes.json', 'w'))
    if not sys.argv[1:]: glb(ms, f'{ROOT}/out/shapes.glb')
