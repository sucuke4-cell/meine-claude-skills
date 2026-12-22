"""film finish: bloom, vignette, soft grain, lift, optional peephole mask"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
def finish(src, dst, bloom=.35, vig=.38, grain=.012, sat=1.04, lift=(0, 0, 0), gain=(1, 1, 1), gamma=1., seed=1, peep=None):
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255; h, w = a.shape[:2]
    a = np.clip(a, 0, 1) ** gamma; l = a ** 2.2; b = np.clip(l - .68, 0, None); k = h / 1280
    bl = sum(np.stack([G(b[..., c], s * k) for c in range(3)], -1) * g for s, g in ((6, .5), (22, .35), (70, .3))); l = 1 - (1 - np.clip(l, 0, 1)) * (1 - np.clip(bl * bloom * 2.2, 0, 1)); a = l ** (1 / 2.2)
    y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x - w / 2) / (w * .72), (y - h / 2) / (h * .62)); a *= (1 - vig * np.clip(r, 0, 1.4) ** 2.6)[..., None]
    g = a.mean(-1, keepdims=True); a = g + (a - g) * sat; a = np.asarray(lift) * (1 - a) + a * np.asarray(gain); n = np.random.default_rng(seed).normal(0, grain, (h, w)); a += G(n, .6)[..., None] * 1.6
    if peep: a = peep(a, x, y)
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(dst, quality=95)

def peephole(a, x, y):
    """round glass, dark barrel, brass rim, light falloff + colour fringe at the edge"""
    h, w = a.shape[:2]; cx, cy = w / 2, h * .47; R = w * .47; r = np.hypot(x - cx, y - cy) / R; an = np.arctan2(y - cy, x - cx)
    k = 1.012; sh = lambda c, q: np.asarray(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).transform((w, h), Image.AFFINE, (1 / q, 0, cx - cx / q, 0, 1 / q, cy - cy / q), Image.BILINEAR)).astype(np.float32) / 255
    b = a.copy(); b[..., 0] = sh(a[..., 0], k); b[..., 2] = sh(a[..., 2], 1 / k); m = np.clip((1.0 - r) / .02, 0, 1); f = (1 - .62 * np.clip(r, 0, 1) ** 4)[..., None]; b = b * f * m[..., None]
    ring = np.exp(-((r - 1.035) / .022) ** 2) * (.30 + .34 * np.cos(an + 2.2) ** 2) + .10 * np.exp(-((r - 1.10) / .05) ** 2) * (.5 + .5 * np.cos(an + 2.2)); return b + ring[..., None] * np.array([.62, .43, .20])
