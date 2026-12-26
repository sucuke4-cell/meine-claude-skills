"""The drawings for the Moonmoth sword, made by numbers: python moonmoth_art.py OUT   -> fore, hind, blade (.png = colour, _lit.png = what glows)"""
import math, os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
PX = 520


def spl(P, n=10):
    P = [np.array(p, float) for p in P]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        if np.hypot(*(c - b)) < 1e-6: continue
        for k in range(n): t = k / n; out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(P[-1])]


# outlines (y along the blade, z up); the model reads the same ones, so drawing and shape always fit
FORE_ROOT, HIND_ROOT = (1.42, .14), (1.12, .13)
FORE = spl([(1.66, .22), (1.87, .62), (2.07, 1.08), (2.27, 1.53), (2.47, 1.99), (2.47, 1.99), (2.12, 1.98), (1.80, 1.86), (1.53, 1.62), (1.34, 1.30), (1.23, .96), (1.17, .60), (1.20, .26)], 4)
HIND = spl([(1.26, .32), (1.22, .78), (1.10, 1.16), (.84, 1.40), (.54, 1.42), (.30, 1.27), (.17, 1.04), (.26, .84), (.44, .66), (.64, .44), (.84, .20)], 4)
TAIL = spl([(.31, 1.10), (.08, 1.15), (-.22, 1.06), (-.56, 1.02), (-.90, 1.16), (-1.16, 1.42)], 6)
TAILW = [float(np.interp(i / (len(TAIL) - 1), (0, .06, .18, .5, .8, .93, 1), (.02, .115, .125, .065, .105, .085, .0))) for i in range(len(TAIL))]
BLADE = spl([(1.84, .12), (2.0, .27), (2.35, .30), (2.9, .255), (3.5, .27), (4.1, .325), (4.55, .345), (4.95, .29), (5.3, .16), (5.62, .0)], 6)
MOONS = [(2.42, .060, .16), (2.80, .072, .36), (3.22, .086, .66), (3.70, .105, 1.0), (4.18, .086, -.66), (4.58, .070, -.36), (4.90, .054, -.16)]          # y, radius, how full (minus = waning)
SPOTS = {"fore": (1.58, 1.14, .155), "hind": (.80, .92, .175)}
h = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
c = lambda s: np.array(h(s)) / 255


class Art:
    def __init__(s, y0, y1, z0, z1):
        s.y0, s.y1, s.z0, s.z1 = y0, y1, z0, z1; s.w, s.h = int((y1 - y0) * PX), int((z1 - z0) * PX); s.Y, s.Z = np.meshgrid(y0 + (np.arange(s.w) + .5) / PX, z1 - (np.arange(s.h) + .5) / PX); s.im = np.zeros((s.h, s.w, 3)); s.lit = np.zeros((s.h, s.w, 3)); s.r = np.random.RandomState(4)
    def mask(s, fn, blur=0.):
        """fn(draw, P, k): P turns (y, z) into pixels, k = pixels per stud. Drawn at double size, so every line is smooth"""
        m = Image.new("L", (s.w * 2, s.h * 2)); fn(ImageDraw.Draw(m), lambda p: ((p[0] - s.y0) * PX * 2, (s.z1 - p[1]) * PX * 2), PX * 2); m = m.resize((s.w, s.h), Image.LANCZOS)
        return np.asarray(m.filter(ImageFilter.GaussianBlur(blur * PX)) if blur else m)[..., None] / 255
    def over(s, col, m): s.im = s.im * (1 - m) + (c(col) if isinstance(col, str) else col) * m
    def glow(s, col, m): s.lit = np.maximum(s.lit, (c(col) if isinstance(col, str) else col) * m)
    def poly(s, P, blur=0.): return s.mask(lambda d, q, k: d.polygon([q(p) for p in P], fill=255), blur)
    def lines(s, L, blur=0.):
        def f(d, q, k):
            for P, w0, w1 in L:
                n = len(P) - 1
                for i in range(n): w = (w0 + (w1 - w0) * i / n) * k; a, b = q(P[i]), q(P[i + 1]); d.line((a, b), fill=255, width=max(1, int(w))); d.ellipse((b[0] - w / 2, b[1] - w / 2, b[0] + w / 2, b[1] + w / 2), fill=255)
        return s.mask(f, blur)
    def disc(s, y, z, r, blur=0.): return s.mask(lambda d, q, k: d.ellipse((q((y, z))[0] - r * k, q((y, z))[1] - r * k, q((y, z))[0] + r * k, q((y, z))[1] + r * k), fill=255), blur)
    def noise(s, sy, sz, seed):
        r = np.random.RandomState(seed); a = Image.fromarray((r.rand(max(2, int((s.z1 - s.z0) * sz)), max(2, int((s.y1 - s.y0) * sy))) * 255).astype("u1")); return np.asarray(a.resize((s.w, s.h), Image.BICUBIC))[..., None] / 255
    def save(s, f): Image.fromarray((np.clip(s.im, 0, 1) * 255).astype("u1")).save(f + ".png"); Image.fromarray((np.clip(s.lit, 0, 1) * 255).astype("u1")).save(f + "_lit.png")


def moon(a, y, z, r, full, lit=1.):
    d = a.disc(y, z, r); a.lit *= 1 - a.disc(y, z, r * 1.2); a.over("0D1030", d); s = np.sign(full); k = 1 - 2 * abs(full); u, v = (a.Y - y) / r, (a.Z - z) / r; limb = np.sqrt(np.clip(1 - v * v, 0, 1)); m = d * (1 / (1 + np.exp(-(s * u - k * limb) * 26)))[..., None]
    crater = 1 - .30 * (a.noise(26, 26, 5) > .62) - .15 * (a.noise(60, 60, 6) > .7); a.over(c("E9FFF2") * crater, m); a.glow(c("A9FFDC") * crater * lit, m)


def wing(a, root, edge, spot, main, inner, outer, veins, seed):
    dy, dz = a.Y - root[0], a.Z - root[1]; E = np.array(edge); ang = np.arctan2(dz, dy); ea = np.arctan2(E[:, 1] - root[1], E[:, 0] - root[0]); er = np.hypot(E[:, 1] - root[1], E[:, 0] - root[0]); o = np.argsort(ea); R = np.interp(ang, ea[o], er[o]); v = (np.hypot(dy, dz) / R)[..., None]        # 0 at the root, 1 at the hem
    g = lambda x, a0, b0: np.clip((x - a0) / (b0 - a0), 0, 1); a.im = c(inner) * (1 - g(v, .05, .55)) + c(main) * g(v, .05, .55); a.im = a.im * (1 - g(v, .62, 1.0)) + c(outer) * g(v, .62, 1.0)
    dust = np.asarray(Image.fromarray((np.random.RandomState(seed).rand(1400, 60) * 255).astype("u1")).resize((400, 1400), Image.BICUBIC)) / 255; A = ((ang - ang.min()) / (np.ptp(ang)) * 1399).astype(int); B = np.clip(v[..., 0] * 330, 0, 399).astype(int); a.im *= (.86 + .26 * dust[A, B])[..., None]                       # fine scales, combed outwards
    bands = np.sin(v * 21 + .5 * np.sin(ang * 9)[..., None]); a.over("1E5A6B", .20 * g(bands, .55, 1) * g(v, .35, .6) * (1 - g(v, .80, .86)))
    a.over("2B2A63", .85 * g(v, .895, .925)); a.over("F6E7B0", g(v, .865, .872) * (1 - g(v, .887, .894)))
    for i, u in enumerate(np.linspace(.03, .97, 34)):                                       # pearls in the dark hem
        p = edge[int(u * (len(edge) - 1))]; q = (root[0] + (p[0] - root[0]) * .958, root[1] + (p[1] - root[1]) * .958); d = a.disc(*q, .013 if i % 2 else .019); a.over("E8FFF4", d); a.glow("7DF5CF", .8 * d)
    L = []
    for u in veins:
        p = edge[int(u * (len(edge) - 1))]; m = [(root[0] + (p[0] - root[0]) * t + .05 * math.sin(t * 3.14) * (u - .5), root[1] + (p[1] - root[1]) * t + .04 * math.sin(t * 3.14)) for t in np.linspace(.04, .90, 16)]; L.append((m, .022, .008))
        for t0, sgn in ((8, 1), (11, -1)): b = m[t0]; e = (b[0] + (p[0] - root[0]) * .16 + sgn * .07 * (p[1] - root[1]), b[1] + (p[1] - root[1]) * .16 - sgn * .07 * (p[0] - root[0])); L.append(([b, e], .010, .004))
    sh = a.lines(L, .012); a.over("1C4A56", .45 * sh); a.over("FFF3C4", .92 * a.lines(L)); a.glow("4FBF9C", .30 * a.lines(L))
    y, z, r = spot; a.over("0B1B33", .55 * a.disc(y, z, r * 1.35, .03))                      # the eye spot: rings, dark pupil, moon inside
    a.lit *= 1 - a.disc(y, z, r * 1.2)
    for k, col in ((1.18, "F6E7B0"), (1.05, "7A2348"), (.86, "F2B84B"), (.70, "12143A")): a.over(col, a.disc(y, z, r * k))
    moon(a, y, z, r * .56, .55 if y > 1 else -.55); ring = a.disc(y, z, r * .90) - a.disc(y, z, r * .84); a.glow("FFC861", .5 * ring); a.over("0D1030", a.disc(y, z, r * .70) - a.disc(y, z, r * .60))


def draw(out):
    os.makedirs(out, exist_ok=True)
    f = Art(1.0, 2.6, 0, 2.1); wing(f, FORE_ROOT, FORE, SPOTS["fore"], "8FE3BE", "F4F7DC", "5E7FD0", (.10, .22, .36, .46, .57, .68, .80, .91), 1); f.save(out + "/fore")
    a = Art(-1.3, 1.4, 0, 1.6); wing(a, HIND_ROOT, HIND, SPOTS["hind"], "7FDDBE", "F4F7DC", "6A74C9", (.12, .25, .38, .50, .64, .78, .90), 2); a.save(out + "/hind"); a = Art(-1.3, 1.4, 0, 1.6); a.im[:] = c("7FDDBE")
    t = np.linspace(0, 1, len(TAIL)); band = [(y, z + w * 1.6) for (y, z), w in zip(TAIL, TAILW)] + [(y, z - w * 1.6) for (y, z), w in zip(TAIL, TAILW)][::-1]; m = 1.
    k = np.clip((.2 - a.Y) / 1.36, 0, 1)[..., None]; a.over((c("7FDDBE") * (1 - k) + c("4C4FA8") * k) * (.86 + .28 * a.noise(7, 60, 9)), m); a.over("FFF3C4", .9 * a.lines([(TAIL[4:], .020, .006)])); a.glow("7DF5CF", .55 * a.lines([(TAIL[4:], .014, .004)]))
    for i in range(12, len(TAIL) - 2, 2): d = a.disc(*TAIL[i], .024); a.over("E8FFF4", d); a.glow("9BFFE0", d)
    a.save(out + "/tail")
    b = Art(1.7, 5.7, -.42, .42); B = np.array(BLADE); W = np.interp(b.Y[0], B[:, 0], B[:, 1]); F = (np.abs(b.Z) / np.maximum(W, 1e-3))[..., None]; k = np.clip((b.Y - 1.8) / 3.8, 0, 1)[..., None]
    b.im = (c("12133C") * (1 - k) + c("2A3F8F") * k) * (.80 + .45 * b.noise(4, 9, 1)); neb = np.clip(b.noise(5, 12, 2) - .45, 0, 1) * np.clip(b.noise(14, 30, 3) + .2, 0, 1); b.over("4FC9B4", .75 * neb)                              # night sky inside the steel
    r = np.random.RandomState(8)
    for i in range(420): y, z, q = 1.9 + 3.6 * r.rand(), (r.rand() - .5) * .62, r.rand() ** 5; i0, j0 = int((b.z1 - z) * PX) - 9, int((y - b.y0) * PX) - 9; w_ = (slice(max(i0, 0), i0 + 19), slice(j0, j0 + 19)); d = (np.exp(-(np.hypot(b.Y[w_] - y, b.Z[w_] - z) * PX / (1.1 + 2.6 * q)) ** 2) * (.55 + .45 * q))[..., None]; b.im[w_] = b.im[w_] * (1 - d) + c("F4FFF8") * d; b.lit[w_] = np.maximum(b.lit[w_], c("A9FFDC") * d * .8)
    V = []                                                                                  # wing veins run from the middle into the edge
    for i in range(13):
        y = 2.12 + i * .245; w = float(np.interp(y + .22, B[:, 0], B[:, 1]))
        for s in (-1, 1): P = [(y + .30 * t, s * w * (.29 + .37 * t ** 1.4)) for t in np.linspace(0, 1, 9)]; V += [(P, .012, .006), ([P[4], (P[4][0] + .12, P[4][1] + s * .015)], .007, .003)]
    b.over("F6E3A4", .95 * b.lines(V)); b.glow("3FA98C", .55 * b.lines(V))
    wave = .69 + .035 * np.sin(b.Y * 19)[..., None] + .018 * np.sin(b.Y * 47 + 1)[..., None]; st = np.clip((F - wave) / .02, 0, 1); b.over(c("B9D9E6") * (.90 + .10 * b.noise(26, 5, 7) + .05 * b.noise(150, 3, 7)), st); b.over("F7FFFC", np.clip((F - .90) / .05, 0, 1)); hl = np.exp(-((F - wave) / .018) ** 2); b.over("E9FFF4", .9 * hl); b.glow("7DF5CF", .85 * hl * (b.Y > 2.0)[..., None])      # wavy temper line that glows
    q = np.exp(-((F - .275) / .018) ** 2); b.over("E9C46A", q); b.over("0A0B28", np.clip((.25 - F) / .02, 0, 1) * .75)
    P = [(m[0], 0) for m in MOONS]; ln = b.lines([(P, .010, .010)]); b.over("F6E3A4", ln); b.glow("4FBF9C", .5 * ln)
    for y, rad, full in MOONS: b.over("F2CE79", b.disc(y, 0, rad * 1.28)); moon(b, y, 0, rad, full)
    b.save(out + "/blade")


def board(out, file):
    """all drawings on one sheet, as the first step of the making-of"""
    k = 330; W, H = int(7.4 * k), int(4.3 * k); S = np.ones((H, W, 3)) * c("EFE6D2") * (1 - .05 * np.random.RandomState(1).rand(H, W, 1))
    def put(name, frame, poly, flip):
        im = Image.open(f"{out}/{name}.png"); y0, y1, z0, z1 = frame; im = im.resize((int((y1 - y0) * k), int((z1 - z0) * k)), Image.LANCZOS); m = Image.new("L", (im.width * 2, im.height * 2)); d = ImageDraw.Draw(m)
        for P in poly: d.polygon([((p[0] - y0) * k * 2, (z1 - p[1]) * k * 2) for p in P], fill=255)
        m = m.resize(im.size, Image.LANCZOS)
        if flip: im, m = im.transpose(1), m.transpose(1); z0, z1 = -z1, -z0
        x, y = int((y0 + 1.5) * k), int((2.15 - z1) * k); a = np.asarray(m)[..., None] / 255; h_, w_ = a.shape[:2]; h_, w_ = min(h_, H - y), min(w_, W - x); S[y:y + h_, x:x + w_] = S[y:y + h_, x:x + w_] * (1 - a[:h_, :w_]) + np.asarray(im)[:h_, :w_] / 255 * a[:h_, :w_]
    tail = [(y, z + w) for (y, z), w in zip(TAIL, TAILW)] + [(y, z - w) for (y, z), w in zip(TAIL, TAILW)][::-1]
    for f in (0, 1): put("tail", (-1.3, 1.4, 0, 1.6), [tail], f); put("hind", (-1.3, 1.4, 0, 1.6), [[HIND_ROOT] + HIND], f); put("fore", (1.0, 2.6, 0, 2.1), [[FORE_ROOT] + FORE], f)
    put("blade", (1.7, 5.7, -.42, .42), [BLADE + [(y, -z) for y, z in BLADE][::-1]], 0); Image.fromarray((np.clip(S, 0, 1) * 255).astype("u1")).save(file, quality=92)


if __name__ == "__main__": draw(sys.argv[1]); board(sys.argv[1], sys.argv[1] + "/zeichnung.jpg")
