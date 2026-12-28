"""Own pictures for MoveKit, calculated (white with alpha; the code gives the colour).   python tools/pictures.py  -> pictures/*.png
band_*  run without a seam from TOP to BOTTOM: a Roblox beam lays the top edge of its picture at Attachment0 and the bottom edge at Attachment1 (measured in Studio),
        and a band is made of many beams where every beam shows the whole picture. They are drawn lying down here and turned when saved."""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pictures"); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(5)
def noise(h, w, cells, octs=4, wrap=("wrap", "wrap")):  # soft noise 0..1, seamless
    out, amp = np.zeros((h, w)), 1.0
    for o in range(octs):
        n = rng.random((h, w)); s = max(h, w) / cells / 2 ** o / 2.2
        n = gaussian_filter(n, (s if not isinstance(s, tuple) else s[0], s * stretch), mode="wrap"); n = (n - n.min()) / np.ptp(n); out += n * amp; amp *= .5
    return (out - out.min()) / np.ptp(out)
stretch = 1.0
def save(name, a, v=None):
    a = np.clip(a, 0, 1); v = np.ones_like(a) if v is None else np.clip(v, 0, 1)
    if name.startswith("band_"): a, v = a.T, v.T
    Image.fromarray(np.dstack([(v * 255).astype(np.uint8)] * 3 + [(a * 255).astype(np.uint8)])).save(os.path.join(OUT, name + ".png"), optimize=True)
def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
H, W = 128, 512; y = np.abs(np.linspace(-1, 1, H))[:, None] * np.ones((1, W))
save("band_soft", np.exp(-(y * 2.1) ** 2) * smooth(1 - y, 0, .35))
save("band_core", smooth(1 - y, 0.05, .75) ** 1.5)
stretch = 5.0; n = noise(H, W, 20); stretch = 2.0; m = noise(H, W, 30)
edge = y + (n - .5) * 1.1  # torn into licks that run along
save("band_fire", smooth(1 - edge, .22, .5) * smooth(1 - y, 0, .1), .55 + .6 * smooth(n * .6 + m * .4, .35, .7) * (1 - .4 * y))
stretch = 7.0; n = noise(H, W, 26); f = np.abs(n - .5) * 2
save("band_water", smooth(1 - y, 0, .14) * (.35 + .65 * smooth(1 - f, .72, .95)), .7 + .3 * smooth(1 - f, .7, .95))
# the bolt and the blade of vfx-kit lie on their side: turned, so that they run along the line
KIT = os.path.join(os.path.dirname(OUT), "../vfx-kit/textures")
for new, old in (("band_bolt", "lightning_strip"), ("band_blade", "sim_blade")):
    Image.open(os.path.join(KIT, old + ".png")).convert("RGBA").transpose(Image.Transpose.TRANSPOSE).save(os.path.join(OUT, new + ".png"), optimize=True)
# round, torn at the rim: a puddle, and foam like lace
stretch = 1.0; N = 512; g = np.linspace(-1, 1, N); X, Y = np.meshgrid(g, g); r, a = np.hypot(X, Y), np.arctan2(Y, X)
rim = .8 + .09 * np.sin(3 * a + 1) + .05 * np.sin(5 * a + 2.2) + .035 * np.sin(9 * a) + .03 * np.sin(14 * a + .7)
save("puddle", smooth(rim - r, 0, .025), .78 + .22 * smooth(r / rim, .82, .97))
p = rng.random((95, 2)) * 2.2 - 1.1; d = np.sort(np.stack([np.hypot(X - q[0] + .06 * np.sin(Y * 9 + q[1]), Y - q[1] + .06 * np.sin(X * 8)) for q in p]), 0); lace = smooth(.055 - (d[1] - d[0]), 0, .045)
patch = noise(N, N, 5)
save("foam_lace", lace * smooth(rim - r, 0, .3) * smooth(patch, .1, .5))
# spiral arms for whirlpools and gates: lies flat, turns
b = 0
for k in range(5):
    t = (a / (2 * np.pi) + k / 5 + 1.15 * np.log(np.maximum(r, .02)) / 2 ) % 1
    b = np.maximum(b, np.exp(-((np.minimum(t, 1 - t)) / (.035 + .05 * patch)) ** 2))
save("whirl", b * smooth(1 - r, 0, .16) * smooth(r, .05, .3) * (.55 + .45 * patch))
print("ok", len(os.listdir(OUT)))
