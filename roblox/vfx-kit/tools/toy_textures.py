#!/usr/bin/env python3
"""toy_textures.py <out folder> [name ...]: pictures for Toy.luau. toy_note_a, toy_note_b, toy_twist, toy_shine, toy_pine, toy_flakes, toy_confetti, toy_star_floor"""
import sys, os, numpy as np
from wonder_textures import A, st, fbm, rng, xy, put, small, look, ramp, over, C, TAU, book
from scipy.ndimage import gaussian_filter as gf
F = {}
def tex(f): F[f.__name__] = f; return f
def ell(x, y, cx, cy, a, b, r): c, s = np.cos(r), np.sin(r); u, v = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c; return (np.hypot(u / a, v / b) - 1) * min(a, b)
def box(x, y, cx, cy, w, h, sh=0.): return np.maximum(np.abs(x - cx) - w, np.abs(y - cy - sh * (x - cx)) - h)
def note(name, d):   # white with light from above left, a dark warm edge, so it can be read on every ground
    a = st(.012, -.012, d - .055); f = st(.012, -.012, d); h = gf(f, 14); gy, gx = np.gradient(h); l = np.clip(.86 - (gx + gy) * 9, .55, 1); c = np.ones((*d.shape, 3), np.float32) * l[..., None]; c = c * f[..., None] + np.array(C('#3a2030')) * (1 - f[..., None]); put(name, *small(c.astype(np.float32), a.astype(np.float32), 4))
@tex
def toy_note_a():
    x, y = xy(1024); u = np.clip((y + .78) / .9, 0, 1); fx = .20 + .42 * np.sin(u * 2.2) * u ** .5; flag = np.maximum(np.abs(x - fx + .02) - (.13 * (1 - u) + .015), np.abs(y + .33) - .45); d = np.minimum(np.minimum(ell(x, y, -.10, .60, .34, .235, -.42), box(x, y, .175, -.10, .045, .70)), flag); note('toy_note_a', d)
@tex
def toy_note_b():
    x, y = xy(1024); d = np.minimum.reduce([ell(x, y, -.50, .64, .29, .20, -.42), ell(x, y, .40, .50, .29, .20, -.42), box(x, y, -.265, .02, .042, .66), box(x, y, .635, -.12, .042, .66), box(x, y, .185, -.63, .49, .095, -.16), box(x, y, .185, -.36, .47, .055, -.16)]); note('toy_note_b', d)
@tex
def toy_twist():   # two broad ribbons that wind round each other, thin white threads between them
    x, y = xy(256, 1024); v = (y + 1) / 2; a = np.zeros_like(x); 
    for ph, w, k in ((0, .16, 1.), (np.pi, .16, .8), (1.5, .035, .9), (4.4, .03, .8), (2.4, .02, .7)):
        p = TAU * 2 * v + ph; m = .58 * np.sin(p); face = .45 + .55 * np.cos(p); ww = w * (.35 + .65 * np.abs(np.cos(p))); a = np.maximum(a, np.exp(-((x - m) / ww) ** 2 * 1.4) * k * (.35 + .65 * np.clip(face, 0, 1)))
    a = a * (.8 + .2 * look(fbm(256, 71, 8, 4), x * .5 + .5, v * 2)); a = np.clip(a * st(1, .8, np.abs(x)), 0, 1); put('toy_twist', np.ones((*x.shape, 3), np.float32), a.astype(np.float32))
@tex
def toy_shine():
    x, y = xy(1024); r = np.hypot(x, y); nz = np.sqrt(np.clip(1 - r ** 2, 0, 1)); lon, lat = np.arctan2(x, nz), np.arcsin(np.clip(-y, -1, 1)); a = np.zeros_like(x)
    for lo, la, w, h, k in ((-.72, .66, .26, .27, .80), (.84, -.52, .13, .15, .34)):
        for i in (-1, 1):
            for j in (-1, 1): a = np.maximum(a, k * st(.02, -.02, np.maximum(np.abs(lon - lo - i * w * .53) - w * .47, np.abs(lat - la - j * h * .53) - h * .47)))
    rim = np.exp(-((r - .975) / .016) ** 2) * (.55 + .45 * np.clip(-(x + y) * .8, 0, 1)) + .30 * np.exp(-((r - .90) / .07) ** 2) * np.clip(-(x + y) * .7 + .2, 0, 1) + .16 * st(.55, 1, r) * (r < .985); bow = .55 * np.exp(-((r - .86) / .014) ** 2) * st(.55, 1.0, (x + y) / 1.4); a = np.clip(np.maximum(a, rim + bow), 0, 1) * (r < 1.0); c = np.ones((*x.shape, 3), np.float32) * np.array(C('#eef8ff')); put('toy_shine', *small(c.astype(np.float32), a.astype(np.float32), 2))
@tex
def toy_pine():
    x, y = xy(1024); r = rng(4); c, a = np.zeros((1024, 1024, 3), np.float32), np.zeros((1024, 1024), np.float32); c, a = over(c, a, np.ones_like(c) * C('#6a4430'), st(.01, -.01, box(x, y, 0, .86, .07, .14)))
    for i, (top, bot, w) in enumerate(((.02, .78, .66), (-.32, .42, .54), (-.66, .06, .42), (-.95, -.32, .29))):
        u = np.clip((y - top) / (bot - top), 0, 1); edge = w * u ** .9 * (1 + .10 * np.sin(np.arctan2(x, y - top + 1e-3) * 34 + i)); low = bot + .05 * np.sin(x * 26 + i * 2) - .10 * (np.abs(x) / w) ** 2; m = st(.012, -.012, np.maximum(np.abs(x) - edge, y - low)) * (y > top); lt = .62 - .42 * x / w + .10 * np.sin(x * 60 + y * 30); g = ramp(np.clip(lt, 0, 1), (0, '#123c36'), (.5, '#2f7a62'), (1, '#6fc49a')); g = g * (1 - .45 * st(.35, 0, u) * (i < 3))[..., None]; sn = st(.02, -.02, y - low + .17 + .06 * np.sin(x * 19 + i * 3) - .02) * st(-.02, .06, y - top) * 0 + st(.0, .05, low - y) * st(.17, .12, low - y - .03 * np.sin(x * 23 + i)); g = g * (1 - sn[..., None]) + np.array(C('#f2f8ff')) * (.86 + .14 * lt[..., None]) * sn[..., None]; c, a = over(c, a, g.astype(np.float32), m)
    put('toy_pine', *small(c.astype(np.float32), a.astype(np.float32), 4))
@tex
def toy_flakes():
    fr = []; r = rng(9); x, y = xy(256)
    for i in range(16):
        q = r.uniform(0, TAU); R = np.hypot(x, y); t = np.arctan2(y, x) + q; k = (t % (TAU / 6)) - TAU / 12; u, v = R * np.cos(k), np.abs(R * np.sin(k)); a = st(.05, .02, v) * (u < .86)
        for p, l in ((.34, .22 + .1 * r.random()), (.58, .16 + .14 * r.random())): w = u - p - v * .62; a = np.maximum(a, st(.05, .02, np.abs(w)) * (v < l))
        a = np.maximum(a, st(.20, .14, R)); a = np.clip(a + .35 * gf(a, 7) + .18 * np.exp(-(R / .5) ** 2), 0, 1) * st(1, .9, R); fr.append((np.ones((256, 256, 3), np.float32) * C('#ffffff'), a.astype(np.float32)))
    put('toy_flakes', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def toy_confetti():   # one bit of paper turns once in 16 pictures: broad, thin, back side a little darker
    fr = []; x, y = xy(256)
    for i in range(16): p = i / 16 * TAU; w = .10 + .52 * abs(np.cos(p)); s = .30 * np.sin(p); a = st(.03, -.03, np.maximum(np.abs(x - .10 * np.sin(y * 3 + p)) - w * .62, np.abs(y - s * x) - .66)); l = (.92 if np.cos(p) > 0 else .68) + .12 * np.sin(y * 3 + p); fr.append((np.ones((256, 256, 3), np.float32) * np.clip(l, 0, 1)[..., None], a.astype(np.float32)))
    put('toy_confetti', book([f[0] for f in fr], 4), book([f[1] for f in fr], 4))
@tex
def toy_star_floor():
    x, y = xy(1024); r = np.hypot(x, y); t = np.arctan2(x, -y); k = np.abs(((t / TAU * 5 + .5) % 1) - .5) * 2; R = .80 * (1 - .56 * k ** .8); d = r - R; a = .95 * np.exp(-(d / .012) ** 2) + .30 * np.exp(-(d / .05) ** 2) + .16 * st(.0, -.4, d); a += .8 * np.exp(-((r - .90) / .008) ** 2) + .16 * np.exp(-((r - .90) / .04) ** 2); q = ((t / TAU * 30) % 1 - .5) * TAU / 30 * .96; a += .9 * st(.016, .008, np.hypot(r - .96, q)); a = np.clip(a, 0, 1) * (.9 + .1 * look(fbm(256, 3, 5, 4), x, y)); put('toy_star_floor', *small(np.ones((1024, 1024, 3), np.float32), a.astype(np.float32), 2))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True)
    for k in sys.argv[2:] or F: F[k]()
