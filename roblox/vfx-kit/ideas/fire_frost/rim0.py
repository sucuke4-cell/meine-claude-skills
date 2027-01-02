"""No line at the picture edge: the last pixels fade to nothing (Roblox repeats pictures): python3 rim0.py in.png out.png [foot share]"""
import sys, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert('RGBA')).astype(float); h, w = a.shape[:2]; f = float(sys.argv[3]) if len(sys.argv) > 3 else 0; y, x = np.arange(h)[:, None], np.arange(w)[None]
m = np.clip((np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) - 2) / 5, 0, 1)
if f: m = m * np.clip((h - 3 - y) / (f * h), 0, 1)
a[..., 3] *= m; a[a[..., 3] < 3] = 0; Image.fromarray(a.astype(np.uint8)).save(sys.argv[2])
