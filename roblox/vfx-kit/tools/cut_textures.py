#!/usr/bin/env python3
"""cut_textures.py <out folder> [name ...]: small pictures that Cuts.luau, Bolts.luau and others use; white and grey, tint in the code. Cuts and lightning have their own: blade_textures.py, bolt_textures.py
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
@tex
def ink_splat():   # one thrown blot with rays and crumbs, for the floor
    g = rng(521); a = st(.02, -.02, R - .30 - .05 * fbm(N, 522, 6, 3)); an = np.arctan2(Y, X)
    for _ in range(26):
        t, l, w = g.uniform(0, TAU), g.uniform(.36, .88), g.uniform(.012, .05); u = X * np.cos(t) + Y * np.sin(t); q = np.abs(-X * np.sin(t) + Y * np.cos(t)); a = np.maximum(a, st(1.1, .8, q / np.maximum(w * (1.15 - np.clip(u / l, 0, 1)) , 1e-3)) * (u > 0) * (u < l * .8)); a = np.maximum(a, st(w * 1.5, w * 1.2, np.hypot(X - l * np.cos(t), Y - l * np.sin(t))))
    for _ in range(40): t, l, w = g.uniform(0, TAU), g.uniform(.4, .93), g.uniform(.005, .018); a = np.maximum(a, st(w, w * .7, np.hypot(X - l * np.cos(t), Y - l * np.sin(t))))
    save('ink_splat', a)
@tex
def pixel(): x, y = xy(64); save('pixel', st(.86, .78, np.maximum(np.abs(x), np.abs(y))))
@tex
def drop_long():   # square: Roblox squeezes every particle picture into a square; the head is below (Rotation -90 = it leads)
    x, y = xy(256); h = np.clip((y + .96) / 1.92, 0, 1); w = 1.05 * h ** 1.5 * np.sqrt(np.clip(1 - h, 0, 1)) * .62; save('drop_long', st(1.0, .8, np.abs(x) / np.maximum(w, 1e-3)))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
