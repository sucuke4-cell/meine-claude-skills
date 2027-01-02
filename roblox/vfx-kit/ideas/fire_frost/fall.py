"""The gas of the flame sheets as pale cold air that pours down: python3 fall.py tex"""
import sys, numpy as np
from PIL import Image
T = sys.argv[1]
for k in (1, 2):
    a = np.array(Image.open(f'{T}/new_flip_lash{k}_4x4.png')).astype(float); o = np.zeros_like(a); s = np.arange(256) / 255; b = np.clip((.97 - s) / .45, 0, 1); b = (b * b * (3 - 2 * b))[:, None]
    for i in range(16): y, x = i // 4 * 256, i % 4 * 256; c = a[y:y + 256, x:x + 256][::-1]; l = c[..., :3].max(2) / 255; o[y:y + 256, x:x + 256] = np.dstack([np.clip(.55 + .45 * l, 0, 1) * 255] * 3 + [c[..., 3] * np.clip(l * 1.1, 0, 1) ** 1.3 * b])
    Image.fromarray(o.astype(np.uint8)).save(f'{T}/new_flip_fall{k}_4x4.png')
