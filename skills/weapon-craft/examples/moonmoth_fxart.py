"""Pictures for the effects, drawn with the same pen as the sword: python moonmoth_fxart.py OUT   -> wave(.png, _lit.png) = the trace of the blade is a wing, dial.png = ring of moon phases (only light)"""
import math, os, sys, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from moonmoth_art import Art, moon, c, PX, spl
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)

# ---- the wave: Y = along the cut 0..3, Z = 0 inside .. .75 outside (white hot edge)
LEN = 3.5                                                   # length : height like the real cut, so the eyes stay round
a = Art(0, LEN, 0, .75); U, V = a.Y / LEN, a.Z / .75; g = lambda x, p, q: np.clip((x - p) / (q - p), 0, 1)[..., None]
a.im[:] = c("12133C"); a.over("1F6F7C", g(V, .10, .45)); a.over("7FE3C2", g(V, .38, .74)); a.over("CFF7DE", g(V, .66, .80)); a.im *= .82 + .36 * a.noise(60, 5, 3)
a.over("2B2A63", g(V, .815, .835)); a.over("F6E7B0", g(V, .785, .792) * (1 - g(V, .806, .813)))
for i in range(83): p = (LEN * (i + .5) / 83, .75 * .885); d = a.disc(*p, .011 if i % 2 else .017); a.over("E8FFF4", d); a.glow("8CFFDC", d)
L = []
for i in range(31):
    y = LEN * (i + .5) / 31; k = (y - LEN / 2) * .08; P = [(y - k * (1 - t), .05 + .53 * t) for t in np.linspace(0, 1, 9)]; L.append((P, .004, .012))
    for s in (-1, 1): L.append(([P[5], (P[5][0] + s * .045 + k * .1, .58)], .006, .004))
a.over("1C4A56", .4 * a.lines(L, .008)); a.over("FFF3C4", .9 * a.lines(L)); a.glow("5FE0B8", .55 * a.lines(L))
for y, r in ((LEN * .2, .10), (LEN / 2, .15), (LEN * .8, .10)):
    e = Art(-.25, .25, -.25, .25); al_ = e.disc(0, 0, r * 1.18); sh = .6 * e.disc(0, 0, r * 1.4, .02)      # painted round, then pulled wide: the inner half of a ring is shorter than the outer one
    for k, col in ((1.18, "F6E7B0"), (1.05, "7A2348"), (.86, "F2B84B"), (.70, "12143A")): e.over(col, e.disc(0, 0, r * k))
    moon(e, 0, 0, r * .56, 1.0 if y == LEN / 2 else (.5 if y < LEN / 2 else -.5)); e.glow("FFC861", .6 * (e.disc(0, 0, r * .92) - e.disc(0, 0, r * .82)))
    big = lambda m: np.dstack([np.asarray(Image.fromarray((np.clip(m[..., q], 0, 1) * 255).astype("u1")).resize((int(e.w * 1.42), e.h), Image.LANCZOS)) / 255 for q in range(m.shape[2])]); I, L_, A_, S_ = map(big, (e.im, e.lit, al_, sh)); i0, j0 = a.h // 2 - e.h // 2 - 8, int(y * PX - I.shape[1] / 2); w_ = (slice(max(0, i0), max(0, i0) + e.h), slice(j0, j0 + I.shape[1])); o0 = max(0, -i0); n_ = a.im[w_].shape[0]; I, L_, A_, S_ = (q[o0:o0 + n_] for q in (I, L_, A_, S_)); w_ = (slice(w_[0].start, w_[0].start + I.shape[0]), w_[1])
    a.im[w_] = (a.im[w_] * (1 - S_) + c("0B1B33") * S_) * (1 - A_) + I * A_; a.lit[w_] = a.lit[w_] * (1 - A_) + L_ * A_
edge = g(V, .925, .955); a.over("F4FFFA", edge); a.glow("D8FFF0", edge); a.glow("3FBF9F", .30 * g(V, .55, .80) * (1 - g(V, .80, .82)))
al = (g(V, .0, .50) ** 1.2 * (1 - g(V, .985, 1.0)))[..., 0]; Image.fromarray((np.dstack([np.clip(a.im, 0, 1), al]) * 255).astype("u1")).save(OUT + "/wave.png"); Image.fromarray((np.clip(a.lit * al[..., None], 0, 1) * 255).astype("u1")).save(OUT + "/wave_lit.png")

# ---- the dial: eight moon phases between two fine rings, small marks like the comb of an antenna
b = Art(-1, 1, -1, 1); R = np.hypot(b.Y, b.Z); ang = np.arctan2(b.Z, b.Y); ring = lambda r, w: np.clip(1.5 - np.abs(R - r) * PX / w, 0, 1)[..., None]
for r, w, k in ((.965, 2.2, .9), (.945, 1.0, .5), (.70, 1.6, .7), (.685, .8, .4), (.30, 1.0, .35)): b.glow("8CFFDC", k * ring(r, w))
N = 96; L = []
for i in range(N):
    t = 2 * math.pi * i / N; r0, r1 = (.70, .745 if i % 3 else .775); L.append(([(r0 * math.cos(t), r0 * math.sin(t)), (r1 * math.cos(t + .035), r1 * math.sin(t + .035))], .006, .002))
for i in range(8):
    t = 2 * math.pi * (i + .5) / 8; f = lambda r, d: (r * math.cos(t + d), r * math.sin(t + d)); L += [(spl([f(.955, 0), f(.925, .035), f(.87, .030), f(.80, 0)], 6), .009, .003), (spl([f(.955, 0), f(.925, -.035), f(.87, -.030), f(.80, 0)], 6), .009, .003)]
    for s in (1, -1):                                       # a pair of small wings between the two inner rings
        L += [(spl([f(.32, 0), f(.44, s * .16), f(.60, s * .27), f(.665, s * .24), f(.62, s * .12), f(.50, s * .02)], 6), .009, .004)] + [([f(.40, s * .06), f(r, s * d)], .006, .003) for r, d in ((.61, .22), (.63, .16), (.59, .11))]
b.glow("BFFFE8", .85 * b.lines(L))
for i, full in enumerate((.02, .25, .5, .75, 1.0, -.75, -.5, -.25)):
    t = math.pi / 2 + 2 * math.pi * (i - 4) / 8; y, z, r = .845 * math.cos(t), .845 * math.sin(t), .088 if i == 4 else .070; b.lit *= 1 - b.disc(y, z, r * 1.35); moon(b, y, z, r, full if i else .03); b.glow("F2CE79", .9 * (b.disc(y, z, r * 1.22) - b.disc(y, z, r * 1.10)))
Image.fromarray((np.clip(b.lit, 0, 1) * 255).astype("u1")).save(OUT + "/dial.png"); print("OK")
