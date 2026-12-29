#!/usr/bin/env python3
"""nova_textures.py <out folder> [name ...]: pictures for explosions in OUR OWN effect style (VfxKit/BlastOwn.luau): clear glowing shapes, white core, one strong colour, dark twin behind. Not photo-like.
The FORMS come from our own fire simulation (blast3d.py: ../textures/blast_*), so they move like fire; the LOOK is redrawn: small detail is ironed out, then three clear tones with short soft steps.
White and grey only, so one set works for fire, water, storm, ice, void: the colour comes from the code. 4 x 4 sheets, 1024 px. Same helpers as aura_textures.py / combat_textures.py.
  nova_inkN   = the whole cloud, tint: the dark colour, normal blending           |  three sheets of the same pictures: same place, Size, Rotation,
  nova_bodyN  = where it burns, tint: the colour                                  |  Lifetime, emitted in the same step, ZOffset ink < body < core
  nova_coreN  = only the hot heart, tint: nearly white, LightEmission 1           |
  nova_cloudN = pale rolling cloud for smoke and dust, tint in the code"""
import sys, os, numpy as np
import aura_textures as A
from aura_textures import st, save
from combat_textures import F as CF
from PIL import Image
from aura_textures import fbm, rng
from scipy.ndimage import gaussian_filter, gaussian_filter1d, zoom, median_filter, map_coordinates
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures'); F = {}
def cells(nm):                                         # 16 pictures of 256 px as numbers 0..1 (r g b a)
    im = Image.open(f'{T}/{nm}.png').convert('RGBA'); n = im.width // 4; a = np.asarray(im, np.float32) / 255; return [a[i // 4 * n:(i // 4 + 1) * n, i % 4 * n:(i % 4 + 1) * n] for i in range(16)]
def big(x, sig, med=0): x = zoom(x, 512 / x.shape[0], order=1); x = median_filter(x, med) if med else x; return gaussian_filter(x, sig)      # iron out: work at 512, later halved for clean edges
TAU = 2 * np.pi; Y, X = (np.mgrid[0:512, 0:512].astype(np.float32) + .5) / 256 - 1; RAD, ANG = np.hypot(X, Y), np.arctan2(Y, X)
def tongues(s, n):                                     # uneven pointed tongues round the circle
    R = rng(s); a = (np.arange(n) + R.uniform(-.3, .3, n)) / n * TAU; h = R.uniform(.25, 1, n); w = TAU / n * R.uniform(.45, .75, n); t = np.arange(2048) / 2048 * TAU
    v = gaussian_filter1d(np.max([hh * np.clip(1 - np.abs((t - c + np.pi) % TAU - np.pi) / ww, 0, 1) ** 1.5 for c, hh, ww in zip(a, h, w)], 0), 4, mode='wrap'); return lambda q: np.interp(q % TAU, t, v, period=TAU)
def lick(s, k, n=17, amp=.26, turn=.9):                # pulls the outside into bent tongues that point away from the middle; the middle stays
    f = 1 - amp * tongues(s, n)(ANG + turn * (RAD - .4) - .35 * k) * st(.22, .62, RAD); f = f * 1.17; return lambda x: map_coordinates(x, [(Y * f + 1) * 256 - .5, (X * f + 1) * 256 - .5], order=1, mode='constant')
def torn(s, k, a=.50, b=1.16):                         # goes in patches, never see-through
    m = fbm(512, s, 5, 4, .5); m = (m - m.min()) / (m.max() - m.min()); return st(-.035, .035, m - 1.1 * st(a, b, k) ** 1.1 + .04)
half = lambda x: x.reshape(256, 2, 256, 2).mean((1, 3))
def sheet(nm, fr): B = np.zeros((1024, 1024, 2), np.float32); [B.__setitem__((slice(i // 4 * 256, i // 4 * 256 + 256), slice(i % 4 * 256, i % 4 * 256 + 256)), f) for i, f in enumerate(fr)]; save(nm, B[..., 1], B[..., 0])
def pack(val, a): return np.dstack([half(val * a) / np.maximum(half(a), 1e-3), half(a)])
def tones(v, a1, a2, lo, mid, w=.05): return lo + (mid - lo) * st(a1 - w, a1 + w, v) + (1 - mid) * st(a2 - w, a2 + w, v)
def shade(rgb, a, sig):                                # soft light of the cloud: brightness against its surroundings, so every picture uses all three tones
    g = rgb.mean(2); w = gaussian_filter(a, sig) + 1e-3; L = gaussian_filter(big(g * a, 0, 5), sig) / gaussian_filter(big(a, 0), sig).clip(.02); m = big(a, 1) > .5 * min(1, a.max())
    if m.sum() < 50: return np.zeros_like(L)
    lo, hi = np.percentile(L[m], [8, 92]); return np.clip((L - lo) / (hi - lo + 1e-3), 0, 1)
def fire(i0):
    H, B = cells(f'blast_heat{i0}'), cells(f'blast_body{i0}'); ink, bod, cor = [], [], []
    for i in range(16):
        k = i / 15; L = lick(400 + i0, k); h = big(H[i][..., 3], 4.4, 11); a = L(big(B[i][..., 3], 3.0, 7)); f = L(big(H[i][..., 3], 2.2, 7) * .4 + h * .6)
        A0 = st(.36, .60, a / max(.12, min(1, np.percentile(a, 99.5)))) * torn(410 + i0, k); ink.append(pack(tones(L(shade(B[i][..., :3], B[i][..., 3], 4.5)), .34, .74, .54, .76, .17), A0))
        on = st(.05, .11, f) * A0; bod.append(pack(tones(f, .22, .44, .56, .80, .07), on)); cor.append(pack(np.ones_like(f), st(.50, .68, f) * A0))
    sheet(f'nova_ink{i0}', ink); sheet(f'nova_body{i0}', bod); sheet(f'nova_core{i0}', cor)
def cloud(i0): sheet(f'nova_cloud{i0}', [pack(tones(shade(c[..., :3], c[..., 3], 4.), .32, .72, .60, .82, .19), st(.32, .62, big(c[..., 3], 3., 7) / max(.12, min(1, np.percentile(c[..., 3], 99)))) * torn(420 + i0, i / 15, .45, 1.16)) for i, c in enumerate(cells(f'blast_smoke{i0}'))])
for q in (1, 2, 3): F[f'nova_fire{q}'] = lambda q=q: fire(q)
for q in (1, 2): F[f'nova_cloud{q}'] = lambda q=q: cloud(q)
for q in ('flip_starburst_4x4', 'flip_ringburst_4x4', 'ring_wind', 'ring_spikes', 'burst_shards'): F[q] = CF[q]      # already ours (combat_textures.py)
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True); [F[k]() for k in (sys.argv[2:] or F)]
