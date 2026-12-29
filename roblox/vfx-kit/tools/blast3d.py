#!/usr/bin/env python3
"""Real explosions: fuel burns in a small box of air (3D), heat pushes and rises, soot stays. Filmed into 4 x 4 sheets for ParticleEmitters, own code and pictures.
  python3 tools/blast3d.py <folder> <name> [seed] [--n 128]      names: ball (fire with its soot) puff (pale smoke, tinted in the code)
  -> <name><seed>_body.png  = fire AND soot, LightEmission 0     <name><seed>_heat.png = only what glows, LightEmission 1, laid exactly on the body (same Size, Rotation, Lifetime, frame)
16 pictures are enough: anime fire changes 12 times a second (measured), 16 pictures = 1.3 s. The first pictures lie close together in time, the last ones far apart: starts big, then creeps."""
import sys, os, numpy as np, numba as nb, scipy.fft as sf
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image
f = np.float32
@nb.njit(parallel=True, fastmath=True, cache=True)
def pull(a, u, v, w, dt):                                                    # carry a field along with the air (trilinear)
    n = a.shape[0]; o = np.empty_like(a); m = n - 1.001
    for i in nb.prange(n):
        for j in range(n):
            for k in range(n):
                x = min(max(i - dt * u[i, j, k], 0.), m); y = min(max(j - dt * v[i, j, k], 0.), m); z = min(max(k - dt * w[i, j, k], 0.), m); a0, b0, c0 = int(x), int(y), int(z); p, q, r = x - a0, y - b0, z - c0
                o[i, j, k] = (((a[a0, b0, c0] * (1 - r) + a[a0, b0, c0 + 1] * r) * (1 - q) + (a[a0, b0 + 1, c0] * (1 - r) + a[a0, b0 + 1, c0 + 1] * r) * q) * (1 - p)
                              + ((a[a0 + 1, b0, c0] * (1 - r) + a[a0 + 1, b0, c0 + 1] * r) * (1 - q) + (a[a0 + 1, b0 + 1, c0] * (1 - r) + a[a0 + 1, b0 + 1, c0 + 1] * r) * q) * p)
    return o
@nb.njit(parallel=True, fastmath=True, cache=True)
def tidy(b, a, c):                                                           # there and back again: keeps the edges sharp, never outside the old values nearby
    n = a.shape[0]; o = np.empty_like(a)
    for i in nb.prange(n):
        for j in range(n):
            for k in range(n):
                hi = lo = b[i, j, k]
                for x, y, z in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                    q = b[min(max(i + x, 0), n - 1), min(max(j + y, 0), n - 1), min(max(k + z, 0), n - 1)]; hi = max(hi, q); lo = min(lo, q)
                o[i, j, k] = min(hi, max(lo, b[i, j, k] + .5 * (a[i, j, k] - c[i, j, k])))
    return o
@nb.njit(parallel=True, fastmath=True, cache=True)
def swirl(u, v, w, e, dt):                                                   # vorticity confinement: gives small whirls their strength back
    n = u.shape[0]; X = np.zeros((3, n, n, n), np.float32); m = np.zeros((n, n, n), np.float32)
    for i in nb.prange(1, n - 1):
        for j in range(1, n - 1):
            for k in range(1, n - 1):
                a = (w[i, j + 1, k] - w[i, j - 1, k] - v[i, j, k + 1] + v[i, j, k - 1]) * .5; b = (u[i, j, k + 1] - u[i, j, k - 1] - w[i + 1, j, k] + w[i - 1, j, k]) * .5; c = (v[i + 1, j, k] - v[i - 1, j, k] - u[i, j + 1, k] + u[i, j - 1, k]) * .5
                X[0, i, j, k] = a; X[1, i, j, k] = b; X[2, i, j, k] = c; m[i, j, k] = np.sqrt(a * a + b * b + c * c)
    for i in nb.prange(2, n - 2):
        for j in range(2, n - 2):
            for k in range(2, n - 2):
                a = m[i + 1, j, k] - m[i - 1, j, k]; b = m[i, j + 1, k] - m[i, j - 1, k]; c = m[i, j, k + 1] - m[i, j, k - 1]; l = np.sqrt(a * a + b * b + c * c) + 1e-5; a /= l; b /= l; c /= l; g = e * dt
                u[i, j, k] += g * (b * X[2, i, j, k] - c * X[1, i, j, k]); v[i, j, k] += g * (c * X[0, i, j, k] - a * X[2, i, j, k]); w[i, j, k] += g * (a * X[1, i, j, k] - b * X[0, i, j, k])
class Box:                                                                   # x right, y up, z to the camera
    def __init__(s, n, seed):
        s.n = n; s.r = np.random.default_rng(seed); z = lambda: np.zeros((n, n, n), f); s.u, s.v, s.w, s.T, s.S, s.F = z(), z(), z(), z(), z(), z()
        k = sf.fftfreq(n).astype(f) * 2 * np.pi; s.k = k[:, None, None], k[None, :, None], (sf.rfftfreq(n).astype(f) * 2 * np.pi)[None, None]; q = s.k[0] ** 2 + s.k[1] ** 2 + s.k[2] ** 2; q[0, 0, 0] = 1; s.q = q
        a = np.arange(n, dtype=f); s.x, s.y, s.z = a[:, None, None], a[None, :, None], a[None, None]; e = np.minimum(a, n - 1 - a) / (n * .07); e = np.clip(e, 0, 1); s.edge = e[:, None, None] * e[None, :, None] * e[None, None]
    def noise(s, size): r = sf.irfftn(sf.rfftn(s.r.standard_normal((s.n,) * 3).astype(f), workers=3) * np.exp(-s.q * size ** 2 / 2), s=(s.n,) * 3, workers=3); return (r / r.std()).astype(f)
    def step(s, dt=1., rise=.05, whirl=.35, burn=.12, heat=1.4, soot=1., cool=.985, loss=.004, push=4., thin=.999, drag=.995, chill=.05, floor=None, weight=0.):
        b = burn * dt * s.F * np.clip(.3 + s.T, 0, 1.2); s.F -= b; g = push * b; s.T += heat * b; s.S = (s.S + soot * b) * np.exp(-g * dt)              # F = share of fuel still there. Burning makes heat and soot and room: the volume grows e^push times, the soot gets thinner by that, heat does not
        s.v += dt * (rise * s.T - weight * s.S); swirl(s.u, s.v, s.w, whirl, dt); s.project(g)
        if floor is not None: s.v[:, :floor + 1] = np.maximum(0, s.v[:, :floor + 1])
        u, v, w = s.u, s.v, s.w; s.u, s.v, s.w = (pull(a, u, v, w, dt) * (drag * (.4 + .6 * s.edge)) for a in (u, v, w))
        for n in 'TSF': a = getattr(s, n); c = pull(a, u, v, w, dt); setattr(s, n, (tidy(c, a, pull(c, -u, -v, -w, dt)) * (.9 + .1 * s.edge)).astype(f))
        k = np.clip(gaussian_filter(s.S, 2.2) / .55, 0, 1); s.T = np.maximum(0, s.T * (cool - chill * (1 - k)) - loss); s.S *= thin                      # thin places meet cold air: the outside turns to soot first, fire stays in the folds
    def project(s, src=None):
        U, V, W = (sf.rfftn(a, workers=3) for a in (s.u, s.v, s.w)); d = 1j * (s.k[0] * U + s.k[1] * V + s.k[2] * W)
        if src is not None: d -= sf.rfftn(src, workers=3)
        p = -d / s.q; p[0, 0, 0] = 0; m = np.exp(-s.q * .035); s.u, s.v, s.w = (sf.irfftn((a - 1j * k * p) * m, s=(s.n,) * 3, workers=3).astype(f) for a, k in ((U, s.k[0]), (V, s.k[1]), (W, s.k[2])))
FIRE = [(0, 0x1a0503), (.10, 0x6e150b), (.24, 0xc43608), (.42, 0xf0780c), (.60, 0xfbc80e), (.82, 0xffe64a), (1.02, 0xfff7b8), (1.15, 0xfffbe0)]                                             # measured in anime: yellow body in a red-orange shell, cream only in the middle
def ramp(t, R=FIRE): return np.stack([np.interp(t, [a for a, _ in R], [(c >> s & 255) / 255 for _, c in R]) for s in (16, 8, 0)], -1).astype(f)
@nb.njit(parallel=True, fastmath=True, cache=True)
def shade(S, k, lx, ly, lz):                                                 # how much light from above left gets through the soot to every point
    n = S.shape[0]; o = np.empty_like(S)
    for i in nb.prange(n):
        for j in range(n):
            for q in range(n):
                t = 0.; x, y, z, h = float(i), float(j), float(q), 1.6
                for _ in range(22):
                    x += lx * h; y += ly * h; z += lz * h; h *= 1.06
                    if x < 0 or y < 0 or z < 0 or x > n - 1 or y > n - 1 or z > n - 1: break
                    t += S[int(x), int(y), int(z)] * h
                o[i, j, q] = np.exp(-t * k)
    return o
SOOT = ((.040, .030, .032), (.185, .140, .126), (.47, .385, .335)); PALE = ((.30, .30, .33), (.66, .66, .68), (1., 1., 1.))                              # shadow, middle, light. Pale = to be tinted in code (smoke, dust, sand)
def film(s, thick=.26, tint=SOOT, gain=1.):                                  # camera looks along -z; returns colour + cover of everything, and the glow alone
    S0, T0 = gaussian_filter(s.S, .55), gaussian_filter(s.T, .55); L0 = shade(S0, thick * .42, -.45, .75, .48); n = s.n * 2
    C = np.zeros((n, n, 3), f); H = np.zeros_like(C); tr = np.ones((n, n), f); up = lambda a, q: zoom(a[:, :, q], 2, order=1)
    for q in range(s.n - 1, -1, -1):
        S, T, l = up(S0, q), np.clip(up(T0, q) * gain, 0, 1.2), up(L0, q); al = 1 - np.exp(-(S * thick + np.clip(T - .05, 0, 1) * thick * .8))
        if al.max() < 1e-3: continue
        h = np.clip((T - .04) * .95, 0, 1); c = np.stack([np.interp(l, (0, .42, 1), [t[i] for t in tint]) for i in range(3)], -1); m = np.clip(h * 3.4, 0, 1)[..., None]; e = ramp(h); w = (tr * al)[..., None]
        C += w * (c * (1 - m) + e * m); H += w * e * m * np.clip(h * 1.7 - .12, 0, 1)[..., None]; tr *= 1 - al
    A = 1 - tr; t = lambda z: np.flip(np.swapaxes(z, 0, 1), 0); return t(np.dstack([np.where(A[..., None] > 1e-3, C / np.maximum(A, 1e-3)[..., None], 0), np.clip(A * 1.04 - .02, 0, 1)])), t(H)
def lumps(s, k, spread, size, at=(.5, .5, .5), warm=.7):                     # several unequal balls: never a round start
    n = s.n; c = [n * q for q in at]; w = s.noise(n * .03)
    for i in range(k): d = s.r.normal(size=3) * n * spread * (i > 0); q = size * n * (1 if i == 0 else s.r.uniform(.35, .8) ** 1.3 * 1.15); r = np.sqrt((s.x - c[0] - d[0]) ** 2 + (s.y - c[1] - d[1]) ** 2 + (s.z - c[2] - d[2]) ** 2) + w * n * .010; s.F = np.maximum(s.F, np.clip((q - r) / 2.5 + .5, 0, 1)).astype(f)
    s.T = np.maximum(s.T, s.F * warm).astype(f); s.u, s.v, s.w = ((s.noise(n * .05) * .5 * (s.n / 112)).astype(f) for _ in range(3))
TIMES = [13, 15, 18, 21, 25, 29, 34, 40, 47, 55, 64, 74, 85, 97, 110, 124]        # steps at which a picture is taken
def stir(s, i, k, end):                                                      # small random kicks inside the cloud while it grows: every kick becomes a bulge
    if i < end and i % 2 == 0: m = np.clip(s.S * .8 + s.T + s.F, 0, 1) * k * (1 - i / end) * (s.n / 112); a, b = s.n * .026, s.n * .013; s.u, s.v, s.w = ((q + (s.noise(a) + .55 * s.noise(b)) * m).astype(f) for q in (s.u, s.v, s.w))
def ball(n, seed):                                                           # fire that turns to soot
    s = Box(n, seed); lumps(s, 34, .062, .052, (.5, .455, .5))
    for i in range(TIMES[-1] + 1):
        if i == 13: d = s.r.normal(size=3) * n * .035; r = np.sqrt((s.x - n / 2 - d[0]) ** 2 + (s.y - n * .5 - d[1]) ** 2 + (s.z - n * .56 - d[2]) ** 2) + s.noise(n * .03) * n * .008; g = np.clip((n * .045 - r) / 2.5 + .5, 0, 1); s.F = np.maximum(s.F, g).astype(f); s.T = np.maximum(s.T, g).astype(f)       # second burst out of the middle
        stir(s, i, .52, 44); s.step(rise=.030, whirl=.34, burn=.17, heat=1.05, soot=5.5, cool=.986, loss=.004, push=2.9, drag=.962, chill=.055)
        if i in TIMES: yield s, TIMES.index(i)
def puff(n, seed):                                                           # the same without heat: rolling smoke, pale, tinted in code
    s = Box(n, seed); lumps(s, 34, .064, .052, (.5, .47, .5), 0)
    for i in range(TIMES[-1] + 1):
        stir(s, i, .40, 60); s.step(rise=0., whirl=.36, burn=.16, heat=0., soot=5., push=3., drag=.968); s.v += (.010 * np.clip(s.S, 0, 1)).astype(f)
        if i in TIMES: yield s, TIMES.index(i)
def save(name, seed, out, n=112, cell=256):
    B, H = [], []
    for s, i in dict(ball=ball, puff=puff)[name](n, seed):
        b, h = film(s, tint=PALE if name == 'puff' else SOOT); k = np.interp(i, (0, 10, 15), (1, 1, .45)); b[..., 3] *= k; B.append(b); H.append(h * k); print(name, seed, i, 'heat %.2f soot %.2f edge %.3f' % (s.T.max(), s.S.max(), max(b[[0, -1], :, 3].max(), b[:, [0, -1], 3].max())), flush=True)
    m = max(np.abs(np.argwhere(b[..., 3] > .02) - n + .5).max() for b in B) + 5; m = int(min(n, m)); B = [b[n - m:n + m, n - m:n + m] for b in B]; H = [h[n - m:n + m, n - m:n + m] for h in H]; print('used', round(m / n, 2))         # cut the empty rim away: every pixel is paid for
    def sheet(L):
        o = Image.new('RGBA', (cell * 4,) * 2)
        for i, a in enumerate(L):                                            # colour is blown up with its cover, else dark seams appear
            a = np.clip(a, 0, 1); q = [np.asarray(Image.fromarray((a[..., k] * a[..., 3] if k < 3 else a[..., 3]).astype(f)).resize((cell, cell), Image.LANCZOS)) for k in range(4)]; al = np.clip(q[3], 0, 1); c = np.stack(q[:3], -1) / np.maximum(al, .004)[..., None]
            o.paste(Image.fromarray((np.clip(np.dstack([c, al]), 0, 1) * 255).astype(np.uint8), 'RGBA'), (i % 4 * cell, i // 4 * cell))
        return o
    sheet(B).save(f'{out}/{name}{seed}_body.png'); sheet([np.dstack([ramp(.25 + .95 * h.max(-1) ** 1.1), np.clip(h.max(-1), 0, 1) ** 1.25]) for h in H]).save(f'{out}/{name}{seed}_heat.png')
if __name__ == '__main__':
    a = sys.argv[1:]; n = int(a.pop(a.index('--n') + 1)) if '--n' in a else 112; a = [q for q in a if q != '--n']; nb.set_num_threads(int(os.environ.get("T", 3))); os.makedirs(a[0], exist_ok=True); save(a[1], int(a[2]) if len(a) > 2 else 1, a[0], n)
