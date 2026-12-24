#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Turn one side-view picture into a textured 3D model that matches it 1:1 from the side.
  python3 art_to_3d.py config.json --grid            picture with a coordinate grid + the holes found
  python3 art_to_3d.py config.json --preview         part borders + depth map (no 3D, a few seconds)
  python3 art_to_3d.py config.json [--samples 14]    full build: .blend, .glb, renders, comparison sheet, match score
Config format: see SKILL.md. All coordinates are pixels of the source picture, x right, y down."""
import cv2, numpy as np, math, os, sys, json, random, time
from scipy.spatial import Delaunay, cKDTree
from scipy.ndimage import map_coordinates
T0 = time.time(); CFG = json.load(open(sys.argv[1])); BASE = os.path.dirname(os.path.abspath(sys.argv[1])); arg = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
NAME = CFG['name']; OUT = os.path.join(BASE, CFG.get('out', NAME + '_out')); os.makedirs(OUT, exist_ok=True); o_ = lambda f: os.path.join(OUT, f)
raw = cv2.imread(os.path.join(BASE, CFG['image']), cv2.IMREAD_UNCHANGED); assert raw is not None, 'picture not found'
PAD = 250; H0, W_ = raw.shape[:2]                       # strip under the picture holds the painted strands
alpha = raw[..., 3] if raw.ndim == 3 and raw.shape[2] == 4 and raw[..., 3].min() < 40 else None; IM = raw[..., :3].copy()
edge = np.concatenate([IM[:6].reshape(-1, 3), IM[-6:].reshape(-1, 3), IM[:, :6].reshape(-1, 3), IM[:, -6:].reshape(-1, 3)]); BG = np.median(edge, 0)
if alpha is not None: IM[alpha < 40] = BG
IM = np.vstack([IM, np.full((PAD, W_, 3), BG, np.uint8)]); H_ = H0 + PAD
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s); el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); dt = lambda m: cv2.distanceTransform(np.pad(m.astype(np.uint8), 1), cv2.DIST_L2, 5)[1:-1, 1:-1]
def smp(a, x, y, o=1): r = map_coordinates(a, [np.atleast_1d(np.asarray(y, float)), np.atleast_1d(np.asarray(x, float))], order=o, mode='nearest'); return r if np.ndim(x) else float(r[0])
rnd = lambda t: np.sqrt(np.clip(1 - (1 - np.clip(t, 0, 1)) ** 2, 0, 1)); xx, yy = np.meshgrid(np.arange(W_), np.arange(H_)); curve = lambda v: np.interp(xx, [q[0] for q in v], [q[1] for q in v]).astype(np.float32) if isinstance(v, list) else np.full((H_, W_), v, np.float32)
curvey = lambda v: np.interp(yy, [q[0] for q in v], [q[1] for q in v]).astype(np.float32) if isinstance(v, list) else np.full((H_, W_), v, np.float32)
def poly(p): m = np.zeros((H_, W_), np.uint8); cv2.fillPoly(m, [np.array(p, np.int32)], 1); return m
# ============================================================ cut-out
if alpha is not None: bg0 = (np.vstack([alpha, np.zeros((PAD, W_), np.uint8)]) < 128).astype(np.uint8)
else: d = np.abs(IM.astype(int) - BG).max(2); s_ = IM.max(2).astype(int) - IM.min(2); bg0 = ((d < CFG.get('bg_tolerance', 22)) & (np.abs(s_ - (BG.max() - BG.min())) < 9)).astype(np.uint8)
n, l, st, _ = cv2.connectedComponentsWithStats(bg0, connectivity=4); bg = np.zeros_like(bg0); outer = 1 + int(np.argmax(st[1:, 4])); bg[l == outer] = 1; fill = [tuple(p) for p in CFG.get('not_holes', [])]; holes = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if i == outer or a < CFG.get('hole_min', 150): continue
    if any(x <= p[0] < x + w and y <= p[1] < y + h for p in fill): continue
    if 'holes' in CFG and not any(x <= p[0] < x + w and y <= p[1] < y + h for p in CFG['holes']): continue   # only the listed gaps are real
    bg[l == i] = 1; holes.append((int(x), int(y), int(w), int(h), int(a)))
for c in CFG.get('cut', []): bg[poly(c) > 0] = 1       # painted shadows, glow that fades into the background
for c in CFG.get('keep', []): bg[poly(c) > 0] = 0
S = (1 - bg).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(S); S = (l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8); S = (G(S, 1.) > .56).astype(np.uint8)
if CFG.get('smooth'):                                   # noisy or glowing outline (generated / JPEG art): trim the glow, then round off the nibbles
    k = CFG['smooth']; S = (G(S, k) > .5).astype(np.uint8); sd = dt(S) - dt(1 - S); S = (G(sd, k * .8) > CFG.get('trim', 1.5)).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(S); S = (l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
ds = dt(S)
if '--grid' in sys.argv:
    v = IM[:H0].copy(); v[bg[:H0] > 0] = v[bg[:H0] > 0] // 2 + np.array([90, 0, 90], np.uint8)
    for q in range(0, W_, 50): cv2.line(v, (q, 0), (q, H0), (0, 0, 255) if q % 100 == 0 else (150, 150, 255), 1); q % 100 == 0 and cv2.putText(v, str(q), (q + 2, 12), 0, .42, (0, 0, 0), 1)
    for q in range(0, H0, 50): cv2.line(v, (0, q), (W_, q), (0, 0, 255) if q % 100 == 0 else (150, 150, 255), 1); q % 100 == 0 and cv2.putText(v, str(q), (2, q - 2), 0, .42, (0, 0, 0), 1)
    cv2.imwrite(o_('grid.png'), v); print('size', W_, H0, '\nholes (x, y, w, h, area):', holes, '\nwrote', o_('grid.png')); sys.exit()
# ============================================================ parts
P = CFG['parts']; names = [p['name'] for p in P]; LB = np.zeros((H_, W_), np.int32); hsv = cv2.cvtColor(IM, cv2.COLOR_BGR2HSV); assert len(set(names)) == len(names), 'part names must be unique'
for i, p in enumerate(P):
    m = np.ones((H_, W_), np.uint8) if not p.get('poly') else np.maximum.reduce([poly(q) for q in (p['poly'] if isinstance(p['poly'][0][0], list) else [p['poly']])])
    if 'hue' in p: a, b, c = p['hue']; g = ((((hsv[..., 0] > a) & (hsv[..., 0] < b)) if a < b else ((hsv[..., 0] > a) | (hsv[..., 0] < b))) & (hsv[..., 1] > c)).astype(np.uint8); g = cv2.morphologyEx(cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); m = cv2.dilate(m, np.ones((21, 21), np.uint8)) * g
    LB[m > 0] = i + 1
assert (LB[S > 0] > 0).all(), 'first part must have "poly": null so it covers everything'
mk = np.zeros((H_, W_), np.int32)
for i, p in enumerate(P): r = p.get('snap', 7); mk[cv2.erode((LB == i + 1).astype(np.uint8), np.ones((r, r), np.uint8)) > 0] = i + 1
def nearest(bad): _, lab = cv2.distanceTransformWithLabels(bad.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(~bad); t = np.zeros((lab.max() + 1, 2), int); t[lab[ys, xs]] = np.c_[ys, xs]; q = t[lab]; return q[..., 0], q[..., 1]
cv2.watershed(cv2.GaussianBlur(IM, (0, 0), 1.1), mk); LB = mk[nearest(mk < 1)]
isl = np.zeros((H_, W_), bool)                          # specks (highlights, stray hues) take the part around them
for i in range(len(P)):
    n, l, st, _ = cv2.connectedComponentsWithStats(((LB == i + 1) & (S > 0)).astype(np.uint8))
    for j in range(1, n): isl |= (l == j) if st[j, 4] < min(CFG.get('speck', 1500), .3 * st[1:, 4].max()) else False
LB = LB[nearest(isl)]
thin = np.zeros((H_, W_), bool)                         # slivers of a neighbour's label along the outline would become tall fins
for i in range(len(P)): m = ((LB == i + 1) & (S > 0)).astype(np.uint8); thin |= (m > 0) & (cv2.morphologyEx(m, cv2.MORPH_OPEN, el(5)) == 0) & (ds < 11)
if CFG.get('clean_edges'): LB = LB[nearest(thin | (S == 0))]; sc_ = np.stack([G((LB == i + 1), 3) for i in range(len(P))]); LB = sc_.argmax(0).astype(np.int32) + 1   # smooth seams
L = lambda *a: np.isin(LB, [names.index(q) + 1 for q in a]) & (S > 0)
core = cv2.erode(S, np.ones((3, 3), np.uint8), iterations=2) > 0; COL = IM[nearest(~core)]; COL = np.where(core[..., None], IM, cv2.GaussianBlur(COL, (0, 0), 1.2))
if CFG.get('rim_light'):                                # generated art often has a white glow line on the outline: it would smear over the back
    k = CFG['rim_light']; ny, nx = nearest(~(ds > k)); IN = cv2.GaussianBlur(IM, (0, 0), 1.)[ny, nx]; far = np.hypot(ny - yy, nx - xx) > k + 5; lift = COL.astype(int).max(2) - IN.astype(int).max(2); w_ = np.clip((lift - 6) / 18, 0, 1) * (~far) * np.clip((k + 1 - ds) / 2, 0, 1); w_ = G(w_, .8)[..., None]; COL = (COL * (1 - w_) + IN * w_).astype(np.uint8)
   # colours bleed outward: no background rim
for b in CFG.get('balls', []): r_ = b['r'] if isinstance(b['r'], list) else [b['r']] * 3; m = (np.hypot((xx - b['at'][0]) / r_[0], (yy - b['at'][1]) / r_[1]) < .97) & (S == 0) & (yy < H0); COL[m] = IM[m]   # a ball cut from the outline keeps its own picture
# ============================================================ depth
h = np.zeros((H_, W_), np.float32); DOME = np.zeros((H_, W_), np.float32)
for p in P:
    if p.get('with') == 'all': p['with'] = [q for q in names if q != p['name'] and q not in p.get('except', [])]
    m = L(p['name']); k = p['kind']; cv_ = curvey if p.get('along', p.get('axis')) == 'y' else curve; T = cv_(p['depth'])
    if not m.any(): print('WARNING: part', p['name'], 'is empty'); continue
    if k == 'plate':
        rim = p.get('rim', p['depth'] * .85 if not isinstance(p['depth'], list) else 0); rim = cv_(rim) if isinstance(rim, list) else rim; base = 0
        if 'on' in p: a, b, c, d, e = p['on']; base = e * np.sqrt(np.clip(1 - ((xx - a) / c) ** 2 - ((yy - b) / d) ** 2, 0, 1))   # lies on a ball/egg [cx, cy, rx, ry, rz]: depth is then the height above it
        h[m] = (base + rim + (T - rim) * rnd(dt(L(p['name'], *p.get('with', []))) / p.get('bevel', 7)))[m]
    elif k == 'soft':
        solid = L(p['name'], *p.get('with', [])).astype(np.uint8)
        if 'fill_below' in p: a, b = p['fill_below']; solid[:H0, a:b] = np.maximum(solid, np.maximum.accumulate(S, 0))[:H0, a:b]
        op = p.get('tip', 20); env = cv2.morphologyEx(np.pad(solid, 80), cv2.MORPH_OPEN, el(op))[80:-80, 80:-80]; de = dt(env); c = G(T * rnd(de / p.get('bevel', 80)), 5) * (de > 0); h[m] = np.maximum(c, np.minimum(ds, 15) * .95 + 1.5)[m]; DOME[m] = c[m]
    elif k == 'round':   # turned parts lying along x (barrels, tubes): thickness from each column's own height; "axis": "y" for upright ones
        b = m.astype(np.uint8); b = b.T if p.get('axis') == 'y' else b; hh = np.zeros(b.shape, np.float32); cap = float(np.max(T))
        if 'center' in p:   # axis known: true circle even where something covers part of it ("depth" is then the radius)
            c_, d_ = curve(p['center']), (xx if p.get('axis') == 'y' else yy); h[m] = np.maximum(np.sqrt(np.maximum(T ** 2 - (d_ - c_) ** 2, 0)), np.minimum(ds * .95 + 1.5, p.get('floor', 14)))[m]; continue
        for x in range(b.shape[1]):
            c = np.flatnonzero(np.diff(np.r_[0, b[:, x], 0]))
            for a, z in zip(c[::2], c[1::2]): r = (z - a) / 2; t = (np.arange(a, z) + .5 - (a + z) / 2) / r; q = 2 if r <= cap * 1.1 else 5; hh[a:z, x] = np.maximum(1.5, min(r, cap) * (1 - np.abs(t) ** q) ** (1 / q))
        hh = hh.T if p.get('axis') == 'y' else hh; h[m] = hh[m]
    else: sys.exit('unknown kind ' + k)
# painted shading -> relief: dark creases sink, everything between them bulges
gray = cv2.cvtColor(IM, cv2.COLOR_BGR2GRAY); gl = cv2.GaussianBlur(np.log1p(gray.astype(np.float32)) * 46, (0, 0), 1.).clip(0, 255).astype(np.uint8)
def relief(r, thr, w): cr = (cv2.morphologyEx(gl, cv2.MORPH_BLACKHAT, el(r)) > thr) | (S == 0); return G(rnd(cv2.distanceTransform((~cr).astype(np.uint8), cv2.DIST_L2, 5) / w), 1.1)
R1, R2 = relief(9, 11, 9), relief(5, 7, 5); fade = np.clip((ds - 1) / 6, 0, 1)
for p in P: a, c = p.get('relief', [0, 1]); m = L(p['name']); h[m] += ((a * (R1 - .7) + c * (R2 - .7)) * fade)[m]
gloss = np.zeros((H_, W_), bool)
for b in CFG.get('bumps', []):   # eyes, ears, noses: {"at":[x,y],"r":[rx,ry],"kind":"dome|bowl|smooth","height":9}
    rx, ry = b['r'] if isinstance(b['r'], list) else (b['r'], b['r']); q = np.hypot((xx - b['at'][0]) / rx, (yy - b['at'][1]) / ry); m = (q < 1.05) & (S > 0); H9 = b.get('height', 9); sm = G(h, 9) / np.maximum(G(S, 9), .05)
    if b['kind'] == 'dome': h[m] = (sm + H9 * np.sqrt(np.clip(1 - q ** 2, 0, 1)))[m]
    elif b['kind'] == 'bowl': h[m] = (sm + H9 * np.exp(-((q - .88) / .17) ** 2) - 3 * (q < .7))[m]
    else: w = np.exp(-q ** 6); h = h * (1 - w) + w * G(h, 3)
    if b.get('gloss'): gloss |= m
h = np.maximum(h, 1.5) * S; h = np.where(S > 0, G(h, .9) / np.maximum(G(S, .9), .05), 0).astype(np.float32)
v = cv2.applyColorMap((h / h.max() * 255).astype(np.uint8), cv2.COLORMAP_TURBO) * S[..., None]; e = (cv2.dilate(LB.astype(np.uint8), np.ones((2, 2), np.uint8)) != LB) & (S > 0); lb = IM.copy(); lb[e] = (255, 0, 255); cv2.imwrite(o_('preview.png'), np.vstack([lb[:H0], v[:H0]])); print('parts:', {q: int(L(q).sum()) for q in names}, '\nwrote', o_('preview.png'), flush=True)
if '--preview' in sys.argv: sys.exit()
# ============================================================ textures
import bpy; from mathutils import Vector as V
SC = 2; tx = cv2.resize(COL, None, fx=SC, fy=SC, interpolation=cv2.INTER_LANCZOS4); tx = np.clip(tx + .45 * (tx.astype(np.float32) - G(tx, 1.6)), 0, 255).astype(np.uint8)
hexc = lambda c: np.array([int(c[i:i + 2], 16) for i in (5, 3, 1)], float)
def paint_strands(rows, w, hh, jag, seed=5):   # 8 painted strands, left = root, right = tip; shaded round across their width
    y, x = np.mgrid[0:hh, 0:w]; x = x / w; y = y / hh; k = (y * 8).astype(int).clip(0, 7); v = (y * 8) % 1; g = np.random.default_rng(seed); j = np.zeros(hh)
    for f, a in ((40, 1), (88, .55), (170, .3)): q = g.uniform(-1, 1, f + 1); j += np.interp(np.linspace(0, f, hh), range(f + 1), q) * a
    c = np.zeros((hh, w, 3)); fib = G(g.normal(size=(hh, w)), 1); fib = cv2.blur(fib, (81, 1)); fib /= fib.std()
    for i in range(8): r = rows[i % len(rows)]; m = k == i; u = np.clip(x + jag * j[:, None] + g.normal(0, .02), 0, 1); cs = np.array([hexc(q[1]) for q in r]); c[m] = np.stack([np.interp(u, [q[0] for q in r], cs[:, z]) for z in range(3)], -1)[m]
    c *= (1 + .02 * fib)[..., None]; e = np.clip(np.abs(v - .5) / .4, 0, 1)[..., None] ** 2.2 * .8; c = c * (1 - e) + c * np.array([.32, .5, .72]) * e; hl = np.exp(-((v - .42) / .075) ** 2) * np.sin(np.clip(x * 1.15, 0, 1) * np.pi).clip(0, 1) * .55; return np.clip(c + (255 - c) * hl[..., None], 0, 255).astype(np.uint8)
ST = CFG.get('strands', []); PW = (W_ - 20) // max(1, len(ST)); PH = PAD - 16
for i, s in enumerate(ST): s['px'], s['py'] = 10 + i * PW, H0 + 8; tx[s['py'] * SC:(s['py'] + PH) * SC, s['px'] * SC:(s['px'] + PW - 10) * SC] = paint_strands(s['colors'], (PW - 10) * SC, PH * SC, s.get('jag', .045), 5 + i)
cv2.imwrite(o_('art.png'), tx); lum = cv2.resize(gl.astype(np.float32), None, fx=SC, fy=SC, interpolation=cv2.INTER_CUBIC); hp = G(lum - G(lum, 5), 1.); hp[H0 * SC - 6:] = 0; n = np.dstack([-cv2.Sobel(hp, cv2.CV_32F, 1, 0) / 80, cv2.Sobel(hp, cv2.CV_32F, 0, 1) / 80, np.ones_like(hp)]); n /= np.linalg.norm(n, axis=2, keepdims=True); cv2.imwrite(o_('normal.png'), ((n[..., ::-1] * .5 + .5) * 255).astype(np.uint8))
ro, me = np.full((H_, W_), .55, np.float32), np.zeros((H_, W_), np.float32)
for p in P: m = L(p['name']); ro[m] = p.get('rough', .55); me[m] = p.get('metal', 0)
ro[gloss] = .3; cv2.imwrite(o_('orm.png'), np.dstack([me * 255, G(ro, 1.5) * 255, np.full((H_, W_), 255.)]).astype(np.uint8))
# ============================================================ relief mesh: exact outline, dense where depth changes
def loop(c, step=2.6):
    p = c[:, 0, :].astype(float)
    for _ in range(CFG.get('loop_smooth', 3)): p = .25 * np.roll(p, 1, 0) + .5 * p + .25 * np.roll(p, -1, 0)
    q = np.r_[p, p[:1]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; m = max(8, int(s[-1] / step)); t = np.arange(m) * s[-1] / m; return np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]
cs, _ = cv2.findContours(S, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); loops = [loop(c) for c in cs if cv2.contourArea(c) > 60]; B = np.concatenate(loops); nb = len(B); DN = CFG.get('density', 1.)
cv_ = G(np.abs(cv2.Laplacian(h, cv2.CV_32F)) + np.hypot(cv2.Sobel(h, cv2.CV_32F, 1, 0), cv2.Sobel(h, cv2.CV_32F, 0, 1)) / 14, 3); r = np.clip(5.2 - 2.4 * cv_, 2.7, 5.2); grid = []
for lv, a, b in ((2.7, 0, 3.2), (3.7, 3.2, 4.4), (5, 4.4, 9)): lv /= DN; gy, gx = np.mgrid[0:H_:lv * .866, 0:W_:lv]; gx = gx + (np.arange(gx.shape[0])[:, None] % 2) * lv / 2; q = np.c_[gx.ravel(), gy.ravel()]; q = q[q[:, 0] < W_ - 1]; rr = smp(r, q[:, 0], q[:, 1]); grid.append(q[(rr >= a) & (rr < b)])
I = np.concatenate(grid); I = I[smp(ds, I[:, 0], I[:, 1]) > 1.9]; I = I[cKDTree(B).query(I)[0] > 1.7]; pts = np.r_[B, I]; tri = Delaunay(pts).simplices; cen = pts[tri].mean(1); inn = smp(G(S, .7), cen[:, 0], cen[:, 1]) > .5; ab = (tri < nb).all(1); ok = inn.copy()
if ab.any():
    from matplotlib.path import Path
    ins = np.zeros(ab.sum(), int)
    for q in loops: ins += Path(q).contains_points(cen[ab])
    ok[ab] = ins % 2 == 1
tri = tri[ok]; hv = smp(h, pts[:, 0], pts[:, 1]); VS, FS, UV = [], [], []
def addv(x, z, y, u): VS.append((x, y, -z)); UV.append(((u[0] + .5) / W_, 1 - (u[1] + .5) / H_)); return len(VS) - 1
X2 = lambda u, v: u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]; inw = np.zeros((nb, 2)); smax = np.zeros(nb); Sf, Lf = S.astype(float), LB.astype(float); o = 0
for q in loops: m = len(q); t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; nn = np.c_[-t[:, 1], t[:, 0]]; s1, s2 = (smp(Sf, *(q + k * 2.5 * nn).T) for k in (1, -1)); nn[s2 > s1] *= -1; inw[o:o + m] = nn; o += m
l0 = smp(Lf, *(B + inw * 1.5).T, 0)
for d in np.arange(1.5, 60, 1.5): x, z = (B + inw * d).T; go = (smp(Sf, x, z, 0) > 0) & (smp(Lf, x, z, 0) == l0) & (smax >= d - 1.6); smax[go] = d
smax = np.minimum(smax, CFG.get('fold', 60)); IN0 = CFG.get('fold_inset', 1)
rim = smp(h, *(B + inw * 2).T); o = 0
for q in loops: m = len(q); w = rim[o:o + m]; rim[o:o + m] = .25 * np.roll(w, 1) + .5 * w + .25 * np.roll(w, -1); o += m
hv[:nb] = np.maximum(1., rim - 1.2); fr = [addv(q[0], q[1], -y, q) for q, y in zip(pts, hv)]; bk = [addv(q[0], q[1], y, q) for q, y in zip(pts, hv)]; cw = X2(pts[tri[:, 1]] - pts[tri[:, 0]], pts[tri[:, 2]] - pts[tri[:, 0]]) > 0
for t, w in zip(tri, cw): i, j, k = t if not w else t[::-1]; FS += [(fr[i], fr[j], fr[k]), (bk[k], bk[j], bk[i])]
def fold(s, m): m = max(m, 3); s = s % (2 * m); return s if s < m else 2 * m - s
o = 0; NL = 8                                          # side walls: the art folds round the edge instead of smearing
for q in loops:
    m = len(q); rows = [[addv(*q[i], -hv[o + i] + 2 * hv[o + i] * j / NL, q[i] + inw[o + i] * (min(IN0, max(1, smax[o + i] - 2)) + fold(hv[o + i] - abs(hv[o + i] - 2 * hv[o + i] * j / NL), smax[o + i] - 1))) for j in range(NL + 1)] for i in range(m)]; outw = np.mean(X2(np.roll(q, -1, 0) - q, inw[o:o + m])) > 0
    for i in range(m):
        i2 = (i + 1) % m
        for j in range(NL): f = (rows[i][j], rows[i2][j], rows[i2][j + 1], rows[i][j + 1]); f = f if outw else f[::-1]; FS += [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
    o += m
for b in CFG.get('bores', []):                          # open the end wall so the bore is really hollow
    x1, z1 = b['at']; s = b.get('facing', 1); A = np.array(VS)[np.array(FS)].mean(1); cut = (np.hypot(A[:, 1], A[:, 2] + z1) < b['r'] * 1.08) & ((x1 - A[:, 0]) * s < b.get('depth', 34)) & ((x1 - A[:, 0]) * s > -b.get('over', 8)); FS = [q for q, c in zip(FS, cut) if not c]
nrel = len(FS); QS = []                                # QS: list of face lists, one per strand
# ============================================================ free strands (quills, feathers, fur clumps, scales)
PRO = [(0, .45), (.15, .85), (.38, 1), (.58, .9), (.76, .6), (.9, .27), (1, 0)]; prof = lambda u, p: np.interp(u, [q[0] for q in p], [q[1] for q in p]); rng = random.Random(4)
def strand(path, W, flat, n0, uvf, clip, pr):
    N = len(path) - 1; ring = []
    for i, q in enumerate(path):
        u = i / N; w = min(W * prof(u, pr), max(1.2, smp(ds, q[0], q[2]) + clip)); t = path[min(i + 1, N)] - path[max(i - 1, 0)]; t /= np.linalg.norm(t) + 1e-9; e1 = np.cross(t, n0 if abs(t @ n0) < .8 else np.array([0, 0, 1.])); e1 /= np.linalg.norm(e1) + 1e-9; e2 = np.cross(e1, t)
        if i == N: ring.append([addv(q[0], q[2], q[1], uvf(u, .5, q))]); continue
        rg = []
        for j in range(9): a = 2 * math.pi * j / 9; c = q + e1 * math.cos(a) * w + e2 * math.sin(a) * w * flat; rg.append(addv(c[0], c[2], c[1], uvf(u, .5 - .5 * math.cos(a), c)))
        ring.append(rg)
    F = []
    for i in range(N):
        for j in range(9): j2 = (j + 1) % 9; F += [(ring[i][j], ring[i][j2], ring[i + 1][j2]), (ring[i][j], ring[i + 1][j2], ring[i + 1][j])] if i < N - 1 else [(ring[i][j], ring[i][j2], ring[i + 1][0])]
    A = np.array([VS[q] for f in F for q in f]).reshape(-1, 3, 3); A = A - A.mean((0, 1)); QS.append(F if np.einsum('ij,ij->i', A[:, 0], np.cross(A[:, 1], A[:, 2])).sum() > 0 else [f[::-1] for f in F])
def resample(path, N): path = np.array(path); t = np.linspace(0, len(path) - 1, N + 1); path = np.stack([np.interp(t, range(len(path)), path[:, q]) for q in range(3)], 1); path[1:-1] = .25 * path[:-2] + .5 * path[1:-1] + .25 * path[2:]; return path
if ST:
    gx, gy = cv2.Sobel(G(gray, 1.5), cv2.CV_32F, 1, 0), cv2.Sobel(G(gray, 1.5), cv2.CV_32F, 0, 1); J = [G(a, 9) for a in (gx * gx, gx * gy, gy * gy)]; th = .5 * np.arctan2(2 * J[1], J[0] - J[2]) + np.pi / 2; dx0, dy0 = np.cos(th), np.sin(th)   # direction of the painted strokes
    DS = G(DOME, 2); GX, GZ = cv2.Sobel(DS, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(DS, cv2.CV_32F, 0, 1) / 8; gyn = 1 / np.sqrt(1 + GX ** 2 + GZ ** 2); hs = G(h, 6)
for s in ST:
    D0 = np.array(s.get('direction', [-1, 0]), float); sg = np.where(dx0 * D0[0] + dy0 * D0[1] >= 0, 1, -1); wf = (S * (ds > 5)).astype(np.float32); FX, FZ = G(dx0 * sg * wf, 14), G(dy0 * sg * wf, 14); allowed = L(*s['parts']); area = allowed & (poly(s['area']) > 0) if s.get('area') else allowed; lo, hi = s.get('length', [120, 165]); wd = s.get('width', 11); fl = s.get('flat', .8); gap = s.get('spacing', [46, 14.5]); pr = s.get('profile', PRO); c0 = len(QS)
    def flow(x, z): x, z = min(max(x, 2), W_ - 2), min(max(z, 2), H_ - 2); a, b = smp(FX, x, z), smp(FZ, x, z); r = math.hypot(a, b); return (a / r, b / r) if r > 1e-3 else tuple(D0 / np.linalg.norm(D0))
    ij = lambda p: (int(np.clip(p[2], 0, H_ - 1)), int(np.clip(p[0], 0, W_ - 1))); bad = lambda p: ds[ij(p)] < 1.5 or (S[ij(p)] and not allowed[ij(p)])
    # (a) strands on the sides, coloured by the picture at that exact spot, so the side view stays identical
    cand = np.argwhere(area & (ds > 16)); used = []
    for z0, x0 in cand[np.random.default_rng(3).permutation(len(cand))] if s.get('sides', True) else []:
        if any((x0 - u) ** 2 / (gap[0] * .74) ** 2 + (z0 - v) ** 2 / (gap[1] * .9) ** 2 < 1 for u, v in used) or (DOME[z0, x0] > 0 and gyn[z0, x0] < .45): continue
        p = np.array([x0, 0, z0], float); path = [p]; Lq = rng.uniform(lo, hi) * .95
        while len(path) < Lq / 6:
            f = flow(p[0], p[2]); p = p + np.array([f[0], 0, f[1]]) * 6
            if ds[ij(p)] < 4 or not allowed[ij(p)]: break
            path.append(p)
        if len(path) < max(6, lo / 6 * .55): continue
        used.append((x0, z0)); path = resample(path, 12); 
        for sd in (-1, 1): q = path.copy(); u = np.linspace(0, 1, 13); q[:, 1] = sd * (smp(hs, q[:, 0], q[:, 2]) * .97 - 4 + s.get('lift', 24) * u ** 1.4); strand(q, wd * 1.12, fl, np.array([0, sd * 1., 0]), lambda u, v, c: (c[0], c[2]), -1, pr)
    # (b) strands over the back, top and ends, where a side picture has nothing to show: own painted colours
    dm = (DOME > .5).astype(np.uint8); de = dt(dm); y2, x2 = np.nonzero((dm > 0) & ((xx + yy) % 3 == 0) & (de > 2) & allowed); a, b = GX[y2, x2], GZ[y2, x2]; k = np.sqrt(1 + a * a + b * b); SU, NR = [], []
    for sd in (-1, 1): SU.append(np.c_[x2, sd * DS[y2, x2], y2]); NR.append(np.c_[-a / k, sd / k, -b / k])
    ge = G(de, 4); ax, az = cv2.Sobel(ge, cv2.CV_32F, 1, 0), cv2.Sobel(ge, cv2.CV_32F, 0, 1); free_edge = cv2.dilate(S * (~allowed).astype(np.uint8), np.ones((9, 9), np.uint8)) == 0; ez, ex = np.nonzero((de > 1.5) & (de <= 3) & allowed & free_edge); k = np.hypot(ax[ez, ex], az[ez, ex]) + 1e-6
    for q in np.linspace(-1, 1, 13): SU.append(np.c_[ex, q * DS[ez, ex], ez]); nn = np.c_[-ax[ez, ex] / k, np.full(len(ex), q * .8), -az[ez, ex] / k]; NR.append(nn / np.linalg.norm(nn, axis=1, keepdims=True))
    SU, NR = np.concatenate(SU).astype(float), np.concatenate(NR); KT = cKDTree(SU); ids = np.flatnonzero((np.abs(NR[:, 1]) < s.get('wrap', .46)) & area[SU[:, 2].astype(int), SU[:, 0].astype(int)]); np.random.default_rng(8).shuffle(ids); GP, GD = [], []
    for ii in ids if s.get('back', True) else []:
        P0, n0 = SU[ii], NR[ii]; f = flow(P0[0], P0[2]); F3 = np.array([f[0], 0, f[1]])
        if GP:
            D = np.array(GP) - P0; nr = np.linalg.norm(D, axis=1) < max(gap) * 1.3
            if nr.any(): al = (D[nr] * np.array(GD)[nr]).sum(1); pe2 = np.maximum((D[nr] ** 2).sum(1) - al ** 2, 0)
            if nr.any() and ((al / gap[0]) ** 2 + pe2 / gap[1] ** 2 < 1).any(): continue
        GP.append(P0); GD.append(F3); Lq = rng.uniform(lo, hi); st_ = 5.; out = n0 @ F3 > .55; d = F3; p = P0 - F3 * (lo * .33) if out else P0 - F3 * 14 - n0 * 7; Lq = lo * .33 + rng.uniform(.23, .38) * lo if out else Lq; path = [p.copy()]
        while len(path) * st_ < Lq:
            u = len(path) * st_ / Lq; f = flow(p[0], p[2]) if ds[ij(p)] > 4 else (d[0], d[2]); F3 = np.array([f[0], 0, f[1]]); _, k = KT.query(p); nn = NR[k]
            if out or nn @ F3 > .55: out = True; d = d * .7 + (F3 + np.array([0, .10 * np.sign(P0[1]), .06])) * .3; d /= np.linalg.norm(d); p2 = p + d * st_
            else: d = F3 - nn * (F3 @ nn); d /= np.linalg.norm(d) + 1e-6; p2 = p + d * st_; _, k = KT.query(p2); c = p2 + NR[k] * ((SU[k] + NR[k] * (-5 + s.get('lift', 24) * .62 * u ** 1.2) - p2) @ NR[k]); p2 = p2 * .4 + c * .6
            if bad(p2): break
            p = p2; path.append(p.copy())
        if len(path) < (max(5, lo * .066) if out else max(6, lo * .09)): continue
        row = rng.randrange(8); strand(resample(path, 14), wd * rng.uniform(.86, 1.1), fl, n0, lambda u, v, c: (s['px'] + 2 + u * (PW - 16), s['py'] + PH * (row + .1 + .8 * v) / 8), .5, pr)
    print('strands', s['parts'], len(QS) - c0, flush=True)
for b in CFG.get('balls', []):                         # true balls/eggs with the art projected on (round tips, fat bodies): {"at":[x,y],"r":[rx,ry,rz]}; "clamp_row" stops the texture there
    bx, bz = b['at']; ra, rb, rc = b['r'] if isinstance(b['r'], list) else [b['r']] * 3; nu, nv = 64, 40; rg = []
    for i in range(nv + 1):
        ph = math.pi * i / nv; row = []
        for j in range(nu): th_ = 2 * math.pi * j / nu; a_, c_, d_ = math.cos(ph), math.sin(ph) * math.cos(th_), math.sin(ph) * math.sin(th_); q = (bx + a_ * ra, bz + c_ * rb); uy = bz + c_ * rb * b.get('inset', .92); cr = b.get('clamp_row'); uy = 2 * cr - uy if cr and uy > cr else uy; row.append(addv(q[0], q[1], d_ * rc, (bx + a_ * ra * b.get('inset', .92), uy)))
        rg.append(row)
    F = [t for i in range(nv) for j in range(nu) for t in ((rg[i][j], rg[i + 1][j], rg[i + 1][(j + 1) % nu]), (rg[i][j], rg[i + 1][(j + 1) % nu], rg[i][(j + 1) % nu]))]; A = np.array(VS)[np.array(F)]; ct = np.array([bx, 0, -bz]); vv = np.einsum('ij,ij->i', A[:, 0] - ct, np.cross(A[:, 1] - ct, A[:, 2] - ct)).sum(); FS += F if vv > 0 else [t[::-1] for t in F]
for t in CFG.get('tops', []):                           # big flat upward faces (discs, pads) would show streaks: give them a clean patch of the art instead
    r0, r1 = t['rows']; x0, y0, x1, y1 = t['patch']; sc_ = t.get('scale', 3); A = np.array(VS)[np.array(FS)]; nn = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; rw = -A[..., 2].mean(1); hit = (nn[:, 2] > .55) & (rw > r0) & (rw < r1); new = {}
    def tv(i): v = VS[i]; return new.setdefault(i, None) or new.__setitem__(i, addv(v[0], -v[2], v[1], (x0 + fold(v[0] / sc_, x1 - x0), y0 + fold(v[1] / sc_ + 1e4, y1 - y0)))) or new[i]
    FS = [tuple(tv(i) for i in q) if c else q for q, c in zip(FS, hit)]
# ============================================================ to Blender
ys, xs = np.nonzero(S); k = CFG.get('length', 4.3) / (xs.max() - xs.min()); C = np.array([(xs.min() + xs.max()) / 2, 0, -(ys.min() + ys.max()) / 2]); VS = np.array(VS); FR = np.array(FS); FA = np.concatenate([FR] + [np.array(q) for q in QS]); TN = np.array([-1, -1, 1]) if CFG.get('facing') == 'left' else np.ones(3); W3 = (VS - C) * k * TN; UV = np.array(UV)
vol = lambda F: np.einsum('ij,ij->i', W3[F[:, 0]], np.cross(W3[F[:, 1]], W3[F[:, 2]])).sum(); assert vol(FR) > 0, 'mesh is inside-out'
nd = np.zeros_like(W3); fn = np.cross(W3[FA[:, 1]] - W3[FA[:, 0]], W3[FA[:, 2]] - W3[FA[:, 0]]); [np.add.at(nd, FA[:, j], fn) for j in range(3)]; nd /= np.maximum(np.linalg.norm(nd, axis=1, keepdims=True), 1e-12)
bpy.ops.wm.read_factory_settings(use_empty=True); mt = bpy.data.materials.new(NAME + '_Art'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']
def tex(fn, cs): im = bpy.data.images.load(o_(fn)); im.colorspace_settings.name = cs; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; im.pack(); return t
nt.links.new(tex('art.png', 'sRGB').outputs[0], bs.inputs['Base Color']); t = tex('orm.png', 'Non-Color'); q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], q.inputs[0]); nt.links.new(q.outputs['Green'], bs.inputs['Roughness']); nt.links.new(q.outputs['Blue'], bs.inputs['Metallic']); t = tex('normal.png', 'Non-Color'); q = nt.nodes.new('ShaderNodeNormalMap'); q.uv_map = 'UVMap'; nt.links.new(t.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], bs.inputs['Normal']); bs.inputs['Specular IOR Level'].default_value = .35
def mk_obj(name, F, vs=None, us=None):
    own = vs is not None; vs = vs if own else W3; us = us if own else UV; u = np.unique(F); mp = np.zeros(len(vs), int); mp[u] = np.arange(len(u)); me = bpy.data.meshes.new(name); me.from_pydata(vs[u].tolist(), [], mp[F].tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(us)[F.ravel()].ravel()); me.materials.append(mt); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if not own: me.normals_split_custom_set_from_vertices(nd[u].tolist())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
LIM = 18800; od = np.argsort(VS[FR].mean(1)[:, 0]); objs = [mk_obj(f'{NAME}_{i + 1}', FR[q]) for i, q in enumerate(np.array_split(od, math.ceil(len(FR) / LIM)))]; cur, cnt, gi = [], 0, 1
for q in QS + [None]:
    if cur and (q is None or cnt + len(q) > LIM): objs.append(mk_obj(f'{NAME}_Strands_{gi}', np.array(cur))); cur, cnt, gi = [], 0, gi + 1
    if q: cur += q; cnt += len(q)
for bi, b in enumerate(CFG.get('bores', [])):   # open barrel ends: {"at":[x,y],"r":15,"depth":34,"facing":1}
    x1, z1 = b['at']; r0 = b['r']; s = b.get('facing', 1); vs, us, F = [], [], []; dk = b.get('dark', b['at'])
    for x, rr in ((x1 + .8 * s, r0 * 1.2), (x1 + .8 * s, r0), (x1 - b.get('depth', 34) * s, r0 * .95), (x1 - b.get('depth', 34) * s, .01)):
        for j in range(40): t = 2 * math.pi * j / 40; vs.append((x, rr * math.sin(t), -z1 + rr * math.cos(t))); c_ = dk if rr <= r0 and x != x1 + .8 * s else (x1 - 4 * s, z1); us.append(((c_[0] + .5) / W_, 1 - (c_[1] + .5) / H_))
    for i in range(3):
        for j in range(40): a, c = i * 40 + j, i * 40 + (j + 1) % 40; F += [(a, c, c + 40), (a, c + 40, a + 40)] if s > 0 else [(c + 40, c, a), (a + 40, c + 40, a)]
    objs.append(mk_obj(f'{NAME}_Bore_{bi + 1}', np.array(F), (np.array(vs) - C) * k * TN, us))
tr = [len(q.data.polygons) for q in objs]; print('triangles', sum(tr), 'in', len(tr), 'meshes, biggest', max(tr), flush=True); bpy.context.preferences.filepaths.save_version = 0
for q in bpy.data.objects: q.select_set(True)
bpy.ops.export_scene.gltf(filepath=o_(NAME + '.glb'), export_format='GLB', use_selection=True, export_yup=True); bpy.ops.wm.save_as_mainfile(filepath=o_(NAME + '.blend'), compress=True)
# ============================================================ renders + score
sc = bpy.context.scene; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; g = w.node_tree.nodes['Background']; g.inputs[0].default_value = (1, .97, .93, 1); g.inputs[1].default_value = .84; F_ = CFG.get('length', 4.3) / 4.3
for loc, e, sz in (((-1.5, -5, 4), 150, 4), ((4, -4, 2), 60, 4), ((1, 5, 4), 190, 4)): d = bpy.data.lights.new('l', 'AREA'); d.energy = e * F_ ** 2; d.size = sz * F_; q = bpy.data.objects.new('l', d); sc.collection.objects.link(q); q.location = V(loc) * F_; q.rotation_euler = (-V(loc)).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.samples = arg('--samples', 12); sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True; cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.type = 'ORTHO'; cam.clip_end = 1000; shots = {}
rad = max(np.ptp(W3[:, 0]), np.ptp(W3[:, 2]) / .62) * 1.05
for v, dr in (('side', (0, -1, 0)), ('front34', (.62, -1, .42)), ('back34', (-.75, -1, .5)), ('behind', (-1.5, -.42, .55))):
    dr = V((0, -float(TN[1]), 0)) if v == 'side' else V(dr).normalized(); c = V(((np.array([W_ / 2, 0, -H_ / 2]) - C) * k * TN).tolist()) if v == 'side' else V((0, 0, 0)); cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = W_ * k if v == 'side' else rad; co.location = c + dr * 30 * F_; co.rotation_euler = (-dr).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = (W_, H_) if v == 'side' else (1400, 868); sc.render.filepath = o_(v + '.png'); bpy.ops.render.render(write_still=True); a = cv2.imread(o_(v + '.png'), -1).astype(float); al = a[..., 3:] / 255; shots[v] = (a[..., :3] * al + 216 * (1 - al)).astype(np.uint8), a[..., 3] > 127
m, al = S > 0, shots['side'][1]; print('OUTLINE OVERLAP %.4f' % ((al & m).sum() / (al | m).sum()), ' mean colour difference %.1f / 255' % np.abs(shots['side'][0].astype(float) - IM)[m].mean()); W1 = 1000; hh = int(W1 * H0 / W_); f = lambda i, s: cv2.resize(i, s, interpolation=cv2.INTER_AREA)
sheet = np.full((hh + 1240, 2 * W1, 3), 216, np.uint8); sheet[:hh, :W1] = f(IM[:H0], (W1, hh)); sheet[:hh, W1:] = f(shots['side'][0][:H0], (W1, hh)); sheet[hh:hh + 620, :W1] = f(shots['front34'][0], (W1, 620)); sheet[hh:hh + 620, W1:] = f(shots['back34'][0], (W1, 620)); sheet[hh + 620:, 500:1500] = f(shots['behind'][0], (W1, 620)); cv2.imwrite(o_('sheet.png'), sheet); print('wrote', o_('sheet.png'), round(time.time() - T0), 's')
