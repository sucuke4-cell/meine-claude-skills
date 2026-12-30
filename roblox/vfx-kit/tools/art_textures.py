#!/usr/bin/env python3
"""art_textures.py <out folder> [name ...]: pictures for six more KINDS of effects (first versions; the effects live in Veils.luau and Forces.luau now). White and grey, tint in the code. Sheets 4 x 4, 1024 px.
  smoke_curl_a/_b      drawn smoke: every ball has its own light side; at the end each ball is eaten from the inside and only curls are left
  gale_body            whirl of wind seen from the side, strokes in front bright, behind dim; 16 pictures = one closed loop
  gale_ring            strokes that run around, for the floor | leaf
  cloth_body, cloth_trim, cloth_tail, cloth_tail_trim, cloth_scrap    one piece of cloth (upright, closes), its gold pattern, the forked end, a torn piece
  sand_wave_a/_b, sand_patch    400 000 grains: they stream through a tongue that rears up and bends, let go at the tip first and really fall; dense = solid, thin = single grains
  lens_ring, accretion, pull_lines    light bent around a hole, disc from above, strokes that bend inward
  seal_dawn, shaft, feather    seal for the floor, shaft of light with clear edges, feather"""
import sys, os, numpy as np
import aura_textures as A
from aura_textures import st, save, fbm, rng, down, book, edge, xy
from cut_textures import look, cell, sheet, N
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFilter
TAU = 2 * np.pi; F = {}; X, Y = xy(N); R = np.hypot(X, Y); ANG = np.arctan2(Y, X)
def tex(f): F[f.__name__] = f; return f
out3 = lambda k, p=3.: 1 - (1 - np.clip(k, 0, 1)) ** p

# ---------- smoke: balls with a light side, eaten from the inside
def smoke(seed):
    g = rng(seed); n = 54; ang = np.arange(n) * 2.4 + g.uniform(-.4, .4, n); far = np.linspace(.04, .72, n) ** .9 * g.uniform(.88, 1.08, n); size = np.where(np.arange(n) % 4 == 0, .300, .185) * (1.10 - .60 * far) * g.uniform(.8, 1.2, n); size[far > .60] *= g.uniform(.35, .75, (far > .60).sum()); z = g.uniform(-.22, .22, n) - .16 * far; late = far * .16 + g.uniform(0, .05, n); eat = g.uniform(.30, .52, n) + .16 * (1 - far); wob = fbm(512, seed + 1, 7, 3); L = np.array([-.52, -.66, .54]); fr = []
    for i in range(16):
        k = i / 15; H = np.full((N, N), -9.); val = np.zeros((N, N)); al = np.zeros((N, N)); wx, wy = look(wob, X * .45 + .1 * k, Y * .45) * .011, look(wob, X * .45 + .5, Y * .45 - .1 * k) * .011
        for j in np.argsort(z):
            t = k - late[j]
            if t <= 0 and j > 6: continue
            o = out3(max(t, 0) / .55 + .16, 3.4); d = far[j] * o; r = size[j] * (.42 + .58 * out3(max(t, 0) / .45 + .1)); cx, cy = d * np.cos(ang[j]) * 1.12, d * np.sin(ang[j]) * .84 - .13 * k * (.4 + far[j]) + .05
            dx, dy = X + wx - cx, Y + wy - cy; q = np.hypot(dx, dy) / r; a = st(1.02, .955, q)
            e = np.clip((k - eat[j]) / (1.02 - eat[j]), 0, 1) ** .85                         # the hole starts on the shadow side and grows: a curl is left on the light side, thinner and thinner
            if e > 0: hx, hy = np.cos(ang[j] + 2.2 * (j % 2 * 2 - 1)) * .5 + .30, np.sin(ang[j]) * .3 + .52; m = 1.18 * (1 - e) ; a = a * st(.0, .06, np.hypot(dx / r - hx * m, dy / r - hy * m) - 1.16 * e ** .62)
            if a.max() <= 0: continue
            hz = np.sqrt(np.clip(1 - q ** 2, 0, 1)); nd = .50 * ((dx * L[0] + dy * L[1]) / r + hz * L[2]) + .62 * (cx * L[0] + (cy + .05) * L[1]) / .62 + .30 + .04 * look(wob, X, Y); core = .46 + .22 * st(.02, .20, nd) + .20 * st(.42, .60, nd) + .12 * st(.86, 1.0, nd)
            rimd = st(.80, 1., q) * st(.15, -.5, nd) * .06; v = core + rimd; v = v + (.82 - v) * .85 * st(.08, .6, e); val = val * (1 - a) + v * a; al = np.maximum(al, a)
            sh = st(1.38, .98, np.hypot(dx - r * .16, dy - r * .20) / r) * (1 - a) * .12; val = val * (1 - sh)                 # soft shadow on the balls behind
        fr.append(cell(val, al * st(1.0, .86, k + .001)))
    return fr
F['smoke_curl_a'] = lambda: sheet('smoke_curl_a', smoke(701)); F['smoke_curl_b'] = lambda: sheet('smoke_curl_b', smoke(733))

# ---------- wind: strokes around an axis
def stroke(im, P, W, fill):       # pointed brush stroke through the points P with half widths W
    P = np.array(P); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-6; q = np.stack([-t[:, 1], t[:, 0]], 1) * np.array(W)[:, None]; im.polygon([tuple(p) for p in np.r_[P + q, (P - q)[::-1]]], fill=fill)
@tex
def gale_body():
    g = rng(741); n = 1024; S = []; fr = []; m = 40
    for j in range(m): h = (j + g.uniform(0, 1)) / m; big = j % 5 == 0; S.append((h, g.uniform(0, TAU), g.uniform(2.2, 3.4) if big else g.uniform(.9, 2.9), g.choice([1, 1, 2]), g.uniform(1.7, 2.5) if big else g.uniform(.3, .95), g.uniform(.74, 1.12)))
    rad = lambda h: .11 + .62 * h ** 1.55
    for i in range(16):
        back, front, fill = (Image.new('L', (n, n)) for _ in range(3)); B, FR, FI = ImageDraw.Draw(back), ImageDraw.Draw(front), ImageDraw.Draw(fill); sway = lambda h: .055 * np.sin(TAU * (h * 1.1 - i / 16))
        hh = np.linspace(0, 1, 60); FI.polygon([tuple(p) for p in np.r_[np.c_[(1 + sway(hh) + rad(hh) * .93) * n / 2, (1.90 - 1.74 * hh) * n / 2], np.c_[(1 + sway(hh) - rad(hh) * .93) * n / 2, (1.90 - 1.74 * hh) * n / 2][::-1]]], fill=255)
        for h, p0, ln, sp, w, rr in S:
            ph = p0 + sp * TAU * i / 16 + np.linspace(0, ln, 60); u = np.linspace(0, 1, 60); hs = np.clip(h + (.05 + .09 * ((p0 * 7) % 1)) * u, 0, 1.02); r = rad(hs) * rr; x = sway(hs) + r * np.cos(ph); y = .93 - 1.76 * hs - r * np.sin(ph) * -.24; wd = (.006 + .020 * h) * w * np.sin(np.pi * u ** .72) ** .8 * n / 2; fr_ = np.sin(ph) > 0
            pts = np.c_[(1 + x) * n / 2, (1 + y) * n / 2]
            for flag, D in ((False, B), (True, FR)):
                idx = np.where(fr_ == flag)[0]
                for run in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
                    if len(run) > 3: stroke(D, pts[run], wd[run] * ((.25 + .75 * st(.0, .5, np.abs(np.sin(ph[run])))) if flag else .62) * st(0, 5, np.minimum(np.arange(len(run)), np.arange(len(run))[::-1])) + .7, 255)
        f = lambda im, b: np.asarray(im.filter(ImageFilter.GaussianBlur(b)), np.float32) / 255
        a1, a0, vol = f(front, 1.3), f(back, 1.6), f(fill, 16); yy = np.linspace(-1, 1, n)[:, None]; xx = np.linspace(-1, 1, n)[None]; r = rad(np.clip((.95 - yy) / 1.76, 0, 1)); side = np.clip(np.abs(xx) / r, 0, 1) ** 2.4
        glow = f(front, 12) * .30; al = np.maximum(np.maximum(a1, a0 * .42), np.maximum(vol * (.20 + .30 * side), glow * vol)); val = np.where(a1 > .02, .80 + .2 * a1, .60 + .12 * a0); al = al * st(-1.0, -.80, yy) * st(1.0, .95, yy)
        fr.append(np.dstack([down(val * al) / np.maximum(down(al), 1e-3), down(al)])); fr[-1] = np.dstack([down(fr[-1][..., 0]), down(fr[-1][..., 1])]) if fr[-1].shape[0] > 256 else fr[-1]
    sheet('gale_body', fr)
@tex
def gale_ring():
    g = rng(751); n = 2048; im = Image.new('L', (n, n)); D = ImageDraw.Draw(im)
    for j in range(40): r = g.uniform(.42, .93); p0, ln = g.uniform(0, TAU), g.uniform(.5, 2.1) * (1.25 - .5 * r); u = np.linspace(0, 1, 70); ph = p0 + ln * u; rr = r + .05 * (u - .5) * g.uniform(-1, 1); stroke(D, np.c_[(1 + rr * np.cos(ph)) * n / 2, (1 + rr * np.sin(ph)) * n / 2], g.uniform(3, 15) * np.sin(np.pi * u ** .7) ** .8 + .5, int(g.uniform(120, 255)))
    a = down(np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255); x, y = xy(1024); r = np.hypot(x, y); save('gale_ring', np.clip(a + .10 * st(.36, .7, r) * st(.98, .74, r), 0, 1), np.clip(.7 + .3 * a, 0, 1))
@tex
def leaf():
    x, y = xy(256); w = .43 * np.clip(np.cos(np.clip(y / .92, -1, 1) * np.pi / 2), 0, 1) ** 1.15 * (1 - .28 * y); c = x - .10 * np.sin(y * 2.2); a = st(1.03, .95, np.abs(c) / np.maximum(w, 1e-3)) * (np.abs(y) < .92); stem = st(.035, .02, np.abs(c)) * (y > .5) * (y < .98); a = np.maximum(a, stem)
    vein = np.maximum(st(.030, .012, np.abs(c)), st(.10, .03, np.abs(((y + .9 * np.abs(c)) * 5.2) % 1 - .5)) * .6); save('leaf', a, np.clip(.62 + .26 * (c > 0) - .30 * vein, 0, 1))

# ---------- cloth: upright pictures (Roblox lays the TOP edge of a beam picture at Attachment0). v = along the cloth, top to bottom, closes; u = across. Light and folds come from the code, per piece
def clothuv(h=512, w=512): v, u = np.mgrid[0:h, 0:w]; return (u + .5) / w * 2 - 1, (v + .5) / h
def weave(u, v): return .5 * np.sin(u * np.pi * 36) * np.sin(v * TAU * 18)
def inner(u): return 1 - .16 * st(.62, 1., np.abs(u)) + .05 * np.cos(u * 9.)        # hem a little darker, soft threads along it
def trim(u, v):
    a = np.abs(u); o = np.maximum(st(.060, .042, np.abs(a - .925)), st(.024, .012, np.abs(a - .775))); d = np.abs((a - .56) / .155) + np.abs((v - .5) / .33); return np.maximum(o, np.maximum(st(.07, .035, np.abs(d - .92)) , st(.46, .38, d)))
@tex
def cloth_body(): u, v = clothuv(); save('cloth_body', st(1., .985, np.abs(u)), np.clip(.90 * inner(u) + .07 * weave(u, v), 0, 1))
@tex
def cloth_trim(): u, v = clothuv(); save('cloth_trim', trim(u, v), np.clip(.92 + .08 * weave(u, v), 0, 1))
def fork(u): return .34 + .62 * np.abs(u) ** .85 + .012 * np.sin(u * 23)       # the end is cut like a swallow tail
@tex
def cloth_tail(): u, v = clothuv(); save('cloth_tail', st(1., .985, np.abs(u)) * st(.006, -.006, v - fork(u)), np.clip(.90 * inner(u) + .07 * weave(u, v), 0, 1))
@tex
def cloth_tail_trim(): u, v = clothuv(); e = fork(u); b = st(.045, .030, np.abs(e - .055 - v) / 1.25); save('cloth_tail_trim', np.maximum(trim(u, v) * (np.abs(u) > .74), b) * st(.006, -.006, v - e), np.clip(.92 + .08 * weave(u, v), 0, 1))
@tex
def cloth_scrap():    # torn strip: two straight woven edges, two torn ends with loose threads, one fold. A ragged round blot in red would look like blood
    x, y = xy(512); g = rng(759); f = fbm(512, 757, 16, 3); b = .06 * np.sin(x * 3.2 + .6); q = y - b; e0, e1 = -.62 + .05 * f + .07 * np.sin(y * 21), .60 + .05 * f - .08 * np.sin(y * 17 + 1); a = st(.275, .262, np.abs(q)) * st(-.012, .012, x - e0) * st(.012, -.012, x - e1); th = np.zeros_like(x)
    for _ in range(26): c = g.uniform(-.25, .25); sg = g.choice([-1, 1]); l = g.uniform(.70, .93); th = np.maximum(th, st(.010, .004, np.abs(q - c - .05 * np.sin(x * 9 + c * 40) * st(.5, .9, np.abs(x)))) * (x * sg > .5) * (x * sg < l))
    v = .84 + .12 * np.sin(x * 5.5 + q * 3) + .06 * np.sin(x * 120) * np.sin(q * 120) - .22 * st(.03, .0, np.abs(np.abs(q) - .215)) ; save('cloth_scrap', np.maximum(a, th), np.clip(v, 0, 1))

# ---------- sand: grains that first stream through a rising, bending tongue and then let go, one after the other from the tip, and fall
def lit_sand(d, g, wear, soft=2.4):
    sm = gaussian_filter(d, soft); thin = gaussian_filter(d, .7); big = gaussian_filter(np.log1p(gaussian_filter(d, 6)), 5); a = np.maximum(st(.8, 2.8, sm), st(.55, 1.2, thin) * .95); lit = np.clip((np.gradient(big, axis=1) * .75 + np.gradient(big, axis=0) * .85) * 13, -1, 1); fine = np.log1p(gaussian_filter(d, 1.3)) - np.log1p(gaussian_filter(d, 6))
    val = .57 + .20 * st(-.05, .30, lit) + .14 * st(.40, .85, lit) - .20 * st(-.05, -.5, lit) + np.clip(.10 * fine, -.045, .045) + .08 * (g.random(d.shape).astype(np.float32) - .5); return cell(np.clip(val, .18, 1), a * wear * st(.905, .875, Y))
def hist(x, y): return np.histogram2d(y, x, bins=N, range=[[-1, 1], [-1, 1]])[0].astype(np.float32)
def wave(seed, tongues):      # tongues: (foot x, height, lean, bend, foot width, start, share of the grains)
    g = rng(seed); n = 420000; fl = [fbm(256, seed + 3 + i, 9, 4) for i in range(2)]; w = np.array([t[6] for t in tongues]); tg = g.choice(len(tongues), n, p=w / w.sum()); C = np.array(tongues)[tg].T; s0 = g.random(n) ** 1.15; v = 2 * g.beta(2.1, 2.1, n) - 1; x = np.zeros(n); y = np.full(n, 2.); vx, vy = np.zeros(n), np.zeros(n); free = np.zeros(n, bool); fr = []; dt = 1 / 15; sub = 4; keep = g.random(n)
    def home(k):
        t = np.clip((k - C[5]) / .42, 0, 1); up = 1 - (1 - t) ** 2.3; s = s0; bend = C[3] * (.35 + .9 * np.clip((k - C[5]) / .62, 0, 1)); M = 14; px, py = C[0] + 0 * s, np.full(n, .90)
        for m in range(M): q = s * (m + .5) / M; an = C[2] + bend * q ** 1.7; px = px + np.sin(an) * s / M * C[1] * up; py = py - np.cos(an) * s / M * C[1] * up
        an = C[2] + bend * s ** 1.7; wd = C[4] * (1 - s) ** .62 * (.55 + .45 * up) + .012; ruf = 1 + .12 * look(fl[0], s * 1.2 - k * 1.3, tg * .31 + .1 * v); return px + np.cos(an) * v * wd * ruf, py + np.sin(an) * v * wd * ruf, up
    lane = look(fl[1], v * .55 + tg * .3, s0 * .16 - 0) ; strong = keep < np.clip(.80 + .20 * lane, .35, 1); go = np.clip(.42 + .30 * (1 - s0) ** .8 + .10 * look(fl[0], v * .8, s0 * 1.4) * .6 + g.exponential(.06, n) + C[5] * .6, .3, 2)      # the tip lets go first
    go = np.where(np.abs(v) > .82, np.minimum(go, .22 + C[5] + .5 * g.random(n)), go)                                       # the skin loses grains all the time
    for i in range(16):
        for q in range(sub):
            k = (i + (q + 1) / sub) / 15; hx, hy, up = home(k); new = (~free) & (k > go); nvx, nvy = (hx - x) * 15 * sub * .055, (hy - y) * 15 * sub * .055; vx[new], vy[new] = np.clip(nvx[new], -.5, .9), np.clip(nvy[new], -.9, .3); free |= new
            h = dt / sub * 1.0; vy = np.where(free, vy + h * (6.4 - .8 * vy), vy); vx = np.where(free, vx + h * (-.5 * vx + .5 * look(fl[0], x * .4 + .5, y * .4 + k)), vx); x = np.where(free, x + h * vx * 1.25, hx); y = np.where(free, y + h * vy * 1.25, hy)
        on = strong & (y < .885) & (k > C[5]) & (keep < 1.15 - .9 * st(.62, 1.0, k)); fr.append(lit_sand(hist(x[on], y[on]), g, 1 - st(.90, 1.02, k)))
    return fr
F['sand_wave_a'] = lambda: sheet('sand_wave_a', wave(761, [(-.52, 1.62, .10, 1.75, .40, .0, 1.), (-.70, .95, -.22, 1.2, .26, .06, .34), (-.10, .72, .34, 1.5, .24, .10, .28)])); F['sand_wave_b'] = lambda: sheet('sand_wave_b', wave(779, [(-.44, 1.30, .02, 2.05, .44, .0, 1.), (-.02, 1.05, .22, 1.7, .26, .07, .45), (-.74, .70, -.30, 1.4, .22, .04, .24)]))

@tex
def sand_patch():     # sand that stays on the floor, from above: ragged outline, small ripples
    x, y = xy(1024); r = np.hypot(x, y); f = fbm(1024, 791, 6, 5); g = rng(792); a = st(.0, .16, .74 - r + .15 * f); grain = g.random((1024, 1024)).astype(np.float32); a = np.where(a < .97, (a > grain * .97), 1.).astype(np.float32); rip = np.sin((y * 1.0 + .10 * f + .25 * x) * 62); save('sand_patch', gaussian_filter(a, .7) * st(1., .97, np.maximum(np.abs(x), np.abs(y))), np.clip(.74 + .11 * rip * st(.8, .3, r) + .05 * f + .10 * (grain - .5), 0, 1))

# ---------- gravity
@tex
def lens_ring():      # light bent around the hole: thin hard ring, wide soft arch above, brighter on the side that comes towards us
    x, y = xy(1024); r = np.hypot(x, y); an = np.arctan2(y, x); f = fbm(1024, 801, 3, 4); side = .62 + .38 * np.cos(an - np.pi); up = np.clip(-np.sin(an), 0, 1) ** .6; w = .035 + .17 * up; r0 = .50; q = (r - r0) / w; arch = st(-.12, .10, q) * np.clip(1 - q, 0, 1) ** 1.5; lines = .60 + .40 * np.sin((r * 90 + 5 * look(f, an / TAU, r)) + an * 2) * st(.0, .5, up); a = np.maximum(st(.018, .006, np.abs(r - .485)), arch * lines) * side; save('lens_ring', np.clip(a, 0, 1), np.clip(.55 + .6 * a, 0, 1))
@tex
def accretion():      # from above: hundreds of thin threads that run inward in a spiral, dark gaps between them
    x, y = xy(1024); r = np.hypot(x, y); an = np.arctan2(y, x); f = fbm(1024, 811, 4, 5); s = (an + 2.3 * np.log(np.maximum(r, .02))) / TAU; th = look(f, s * 2.0, r * .22) * .5 + look(f, s * 5.0 + .3, r * .5) * .5; arms = .5 + .5 * np.cos(TAU * s * 3 + .9 * look(f, s, r * .3)); d = st(.27, .34, r) * st(.98, .55, r); a = d * np.clip(.10 + .62 * arms + .42 * th, 0, 1) ; hot = st(.62, .30, r); save('accretion', np.clip(a * 1.25, 0, 1), np.clip(.42 + .58 * hot + .22 * th, 0, 1))
@tex
def pull_lines():     # thin strokes born outside that bend and fall into the middle, faster and faster
    g = rng(821); n = 1024; S = [(g.uniform(0, TAU), g.uniform(-.25, .72), g.uniform(.72, .95), g.uniform(.5, 1.3)) for _ in range(110)]; fr = []
    for i in range(16):
        im = Image.new('L', (n, n)); D = ImageDraw.Draw(im); k = i / 15
        for p, b, r0, w in S:
            t = (k - b) / .42
            if t <= 0 or t >= 1.25: continue
            u = np.linspace(0, 1, 40); q = np.clip(t - .34 * (1 - u), 0, 1.02); r = r0 * (1 - q ** 2.1); ph = p + 1.5 * q ** 2.4; stroke(D, np.c_[(1 + r * np.cos(ph)) * n / 2, (1 + r * np.sin(ph)) * n / 2], w * 3.6 * u ** 1.1 * st(1.01, .85, u) * min(1, t * 4) + .6, 255)
        a = down(np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255); fr.append(cell(np.ones_like(a), a * st(.10, .16, R)))
    sheet('pull_lines', fr)

# ---------- light
@tex
def seal_dawn():      # own sign: rising sun, twelve petals, ring of small marks
    x, y = xy(2048); r = np.hypot(x, y); an = np.arctan2(y, x); ln = lambda q, w: st(w, w * .45, np.abs(q)); a = np.maximum(ln(r - .94, .010), ln(r - .895, .005)); s = (an * 12 / TAU) % 1 - .5; pet = .47 + .20 * np.cos(s * np.pi) ** .55; a = np.maximum(a, ln(r - pet, .008)); pin = .47 + .20 * np.clip(np.cos(np.clip(s * 1.45, -.5, .5) * np.pi), 0, 1) ** .55 - .035; a = np.maximum(a, st(.0, -.008, r - pin) * st(.505, .515, r)); a = np.maximum(a, np.maximum(ln(r - .40, .007), ln(r - .375, .004)))
    m = (an * 36 / TAU) % 1 - .5; md = np.hypot(m * r * TAU / 36, r - .80); a = np.maximum(a, np.where((an * 36 / TAU).astype(int) % 3 == 0, st(.022, .015, np.abs(m * r * TAU / 36) + np.abs(r - .80) * .55), ln(md - .010, .005))); ray = (an * 24 / TAU) % 1 - .5; L = np.where(np.floor(an * 24 / TAU).astype(int) % 2 == 0, .34, .27); a = np.maximum(a, st(1.05, .85, np.abs(ray) * 2 / np.maximum(.62 * (1 - (r - .17) / (L - .17)), 1e-3)) * (r > .175) * (r < L)); a = np.maximum(a, ln(r - .145, .006)); a = np.maximum(a, st(.075, .068, r))
    save('seal_dawn', down(np.clip(a, 0, 1)), np.ones((1024, 1024)))
@tex
def shaft():          # one shaft: clear edges, a few lighter threads in it, fades up and down. Drawn for normal blending: it stays a colour and does not burn out
    x, y = xy(512); y = (y + 1) / 2; w = .50 + .34 * y; q = x / w; g = rng(831); a = st(1., .90, np.abs(q)) * (.40 + .16 * np.abs(q) ** 3); v = np.full_like(a, .82)
    for i in range(15): c, wd, s = -.9 + 1.8 * (i + g.uniform(.1, .9)) / 15, g.uniform(.010, .070), g.uniform(.10, .30); th = st(wd, wd * .55, np.abs(q - c)); a = np.maximum(a, a + th * s * (np.abs(q) < .97)); v = np.maximum(v, .82 + .5 * s * th)
    save('shaft', np.clip(a, 0, 1) * st(0, .30, y) * st(1., .93, y), np.clip(v, 0, 1))
@tex
def feather():
    x, y = xy(512); c = x - .20 * (y ** 2 - .35); h = np.clip((y + .90) / 1.45, 0, 1); w = .27 * np.clip(np.sin(np.pi * h ** .62), 0, 1) ** .75 * (h > 0) * (h < 1); q = c / np.maximum(w, 1e-3); barb = (y * 17 + np.abs(c) * 21) % 1; cut = 0
    for sg, y0, dp in ((1, -.42, .55), (1, .02, .72), (1, .30, .5), (-1, -.20, .62), (-1, .16, .45), (-1, .38, .7)): t = y + np.abs(c) * 1.15 - y0; cut = np.maximum(cut, st(.05, .02, np.abs(t) / np.maximum((np.abs(q) - dp) * 1.4, 1e-3)) * (np.abs(q) > dp) * (np.sign(c) == sg))
    gap = cut; a = st(1.03, .93, np.abs(q)) * (1 - gap) * (w > .004); shaftl = st(.016, .008, np.abs(c)) * (y > -.80) * (y < .93); a = np.maximum(a, shaftl)
    save('feather', np.clip(a, 0, 1), np.clip(.86 - .20 * st(.0, .25, c) + .10 * np.sin(barb * TAU) * .6 - .18 * shaftl, 0, 1))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
