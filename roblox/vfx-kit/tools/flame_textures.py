"""Burning fire for auras, computed in 3D with the solver of blast3d.py (never drawn: drawn flames look like a cartoon):
  python3 tools/flame_textures.py <folder>      -> flip_lash_a_4x4, flip_lash_b_4x4, flip_lick_4x4, flip_coldair_a_4x4, flip_coldair_b_4x4 (.png), about 50 s
16 pictures of a flame that keeps burning. It glows, you see through it, rags tear off, colour from heat. cold air = the same gas in white, turned over."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, numba as nb, blast3d as B
from scipy.ndimage import gaussian_filter as gf, zoom
from PIL import Image
f = np.float32
def source(s, kind):   # where gas comes out, 0..1
    n = s.n; x, y, z = (s.x / n - .5), s.y / n, (s.z / n - .5)
    if kind == 'lick': return np.clip((.11 - np.sqrt(x ** 2 + z ** 2)) * 30, 0, 1) * np.clip(1 - np.abs(y - .12) / .06, 0, 1)
    if kind == 'lash': return np.clip((.17 - np.sqrt(x ** 2 + z ** 2 * 1.6)) * 20, 0, 1) * np.clip(1 - np.abs(y - .12) / .06, 0, 1)
    X, Y, Z = x * 10.5, y * 10.5 - .6, z * 10.5; g = 0   # the skin of a block figure, 10.5 studs = the box, feet at .6
    for cx, cy, w, h, d, p in ((0, 3, 2, 2, 1, .5), (0, 4.6, 1.25, 1.25, 1.25, 1), (-1.5, 3, 1, 2, 1, 1), (1.5, 3, 1, 2, 1, 1), (-.5, 1, 1, 2, 1, .75), (.5, 1, 1, 2, 1, .75)):
        q = np.maximum(np.maximum(np.abs(X - cx) - w / 2, np.abs(Y - cy) - h / 2), np.abs(Z) - d / 2); g = np.maximum(g, p * np.clip(1 - np.abs(q - .1) / .30, 0, 1))
    return g
SET = dict(lick=dict(rise=.46, cool=.984, loss=.0075, whirl=.16, amp=.5, warm=80, every=2, blow=1.7), lash=dict(rise=.50, cool=.985, loss=.007, whirl=.20, amp=.9, warm=80, every=2, blow=1.9), body=dict(rise=.30, cool=.970, loss=.011, whirl=.24, amp=.8, warm=70, every=2, blow=0))
# colour of glowing soot by heat: nearly black red, red, orange, straw; white only in the very middle
HEAT = [(0, 0x140100), (.14, 0x520a02), (.30, 0xb22a04), (.48, 0xee5a08), (.68, 0xff8c18), (.9, 0xffbe40), (1.15, 0xffe9a0)]
def picture(s, dens):
    T = np.clip(gf(s.T, .45), 0, 1.3); n = s.n * 2; up = lambda a: zoom(a, 2, order=1); C = np.zeros((n, n, 3), f); tr = np.ones((n, n), f)
    for q in range(s.n - 1, -1, -1):
        if T[:, :, q].max() < .03: continue
        t = up(T[:, :, q]); k = np.clip(t - .035, 0, 1.2) ** 1.35 * dens; a = 1 - np.exp(-k); C += (tr * a)[..., None] * B.ramp(t * 1.05 + .06, HEAT); tr *= 1 - a
    A = 1 - tr; turn = lambda z: np.flip(np.swapaxes(z, 0, 1), 0); return turn(C), turn(A)   # C is already times cover
def run(kind, n, seed):
    p = SET[kind]; s = B.Box(n, seed); g = source(s, kind).astype(f); out = []; t0 = time.time(); k = n / 96; dens = .22 / k
    for i in range(p['warm'] + 16 * p['every']):
        if i % 4 == 0: nz = s.noise(n * .035); ns = [s.noise(n * .05) for _ in range(3)]
        if i % 4 == 0: n2 = s.noise(n * .07)
        s.T = np.maximum(s.T, g * np.clip(.9 + .55 * n2, 0, 1) * np.clip(.72 + .42 * nz, 0, 1.2)).astype(f)
        m = np.clip(s.T * 1.6, 0, 1) * p['amp'] * .22 * k; s.u += (ns[0] * m).astype(f); s.v += (ns[1] * m * .5).astype(f); s.w += (ns[2] * m).astype(f)
        s.v = np.maximum(s.v, (g > .3) * p['blow'] * k).astype(f); s.T *= 1 - .09 * np.clip((s.y / n - .72) / .2, 0, 1)
        s.step(rise=p['rise'] * k, whirl=p['whirl'], burn=0., cool=p['cool'], loss=p['loss'], drag=.994, chill=0.)
        if i >= p['warm'] and (i - p['warm']) % p['every'] == 0: out.append(picture(s, dens))
    if kind != 'body': c = n // 2 + 1; out = [(a[:, c:-c], b[:, c:-c]) for a, b in out]
    print(kind, n, f'{time.time() - t0:.0f} s, heat', round(float(s.T.max()), 2), 'cover', round(max(float(a.max()) for _, a in out), 2), 'edge', round(max(float(max(a[:3].max(), a[:, :3].max(), a[:, -3:].max())) for _, a in out), 3)); return out
def sheet(P, path, cell=256):
    o = np.zeros((cell * 4, cell * 4, 4), f)
    for i, (c, a) in enumerate(P):
        q = [np.asarray(Image.fromarray(z.astype(f)).resize((cell, cell), Image.LANCZOS)) for z in (c[..., 0], c[..., 1], c[..., 2], a)]; al = np.clip(q[3], 0, 1); y = np.linspace(0, 1, cell)[:, None]; x = np.linspace(0, 1, cell)[None]; b = np.clip((.91 - y) / .20, 0, 1); e = np.clip(y / .10, 0, 1) * b * b * (3 - 2 * b) * np.clip(x / .05, 0, 1) * np.clip((1 - x) / .05, 0, 1); o[i // 4 * cell:(i // 4 + 1) * cell, i % 4 * cell:(i % 4 + 1) * cell] = np.dstack([np.stack(q[:3], -1) / np.maximum(al, .01)[..., None], al * e])
    Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(path, optimize=True)
def foot(a): y = np.arange(256) / 255; b = np.clip((.93 - y) / .30, 0, 1) ** .8; a[..., 3] = (a[..., 3] * np.tile(b, 4)[:, None]).astype(np.uint8); return a   # soft foot, else a hard orange edge shows at the legs
def cold(a):
    a = a.astype(float); o = np.zeros_like(a); s = np.arange(256) / 255; b = np.clip((.97 - s) / .45, 0, 1); b = (b * b * (3 - 2 * b))[:, None]
    for i in range(16): y, x = i // 4 * 256, i % 4 * 256; c = a[y:y + 256, x:x + 256][::-1]; l = c[..., :3].max(2) / 255; o[y:y + 256, x:x + 256] = np.dstack([np.clip(.55 + .45 * l, 0, 1) * 255] * 3 + [c[..., 3] * np.clip(l * 1.1, 0, 1) ** 1.3 * b])
    return o.astype(np.uint8)
if __name__ == '__main__':
    nb.set_num_threads(4); D = sys.argv[1]; os.makedirs(D, exist_ok=True); put = lambda a, n: Image.fromarray(a).save(f'{D}/{n}.png', optimize=True)
    for kind, n, seed, name in (('lash', 72, 1, 'flip_lash_a_4x4'), ('lash', 72, 2, 'flip_lash_b_4x4'), ('lick', 64, 1, 'flip_lick_4x4')):
        p = f'{D}/{name}.png'; sheet(run(kind, n, seed), p); a = foot(np.array(Image.open(p))); put(a, name)
        if kind == 'lash': put(cold(a), name.replace('lash', 'coldair'))
