#!/usr/bin/env python3
"""Finds single pictures in a film that jump away from the picture before AND after (a part flickers, a limb flips for one frame). flash_check.py only counts bright flashes.
  python3 frame_spikes.py <film.mp4 or folder with pictures> [sheet.jpg] [--loop]
Prints the eight worst pictures with the place in the frame; real hits and cuts show up too, so look at them. The sheet shows each one with its neighbours. --loop: does the end fit the beginning?"""
import glob, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
a = [x for x in sys.argv[1:] if x != '--loop']; tmp = tempfile.TemporaryDirectory(); d = a[0]
if os.path.isfile(d): subprocess.run(['ffmpeg', '-v', 'error', '-i', d, '-vf', "scale='if(gt(iw,ih),640,-2)':'if(gt(iw,ih),-2,640)'", tmp.name + '/%06d.png'], check=True); d = tmp.name
F = sorted(f for f in glob.glob(d + '/*') if f.lower().endswith(('.png', '.jpg', '.jpeg')))
if len(F) < 3: sys.exit('fewer than three pictures')
W, H = Image.open(F[0]).size; k = 16 * 18 / max(W, H); gx, gy = max(1, round(W * k / 16)), max(1, round(H * k / 16))
def small(f): return np.asarray(Image.open(f).convert('L').resize((gx * 16, gy * 16)), float).reshape(gy, 16, gx, 16).mean((1, 3))
B = np.array([small(f) for f in F]); P, M, N = B[:-2], B[1:-1], B[2:]
# away from both neighbours in the same direction, while the neighbours agree
D = np.where((M - P) * (M - N) > 0, np.minimum(abs(M - P), abs(M - N)) - abs(N - P), 0).clip(0); s = D.max((1, 2)); top = np.argsort(-s)[:8]
for i in top: y, x = np.unravel_index(D[i].argmax(), D[i].shape); print(f'picture {i + 2:5}  jump {s[i]:5.1f} of 255  at {100 * (x + .5) / gx:.0f} % from the left, {100 * (y + .5) / gy:.0f} % from the top')
print('usual jump (99 % of pictures):', round(float(np.percentile(s, 99)), 1))
if '--loop' in sys.argv: step = abs(B[1:] - B[:-1]).max((1, 2)); print('loop: last to first', round(float(abs(B[0] - B[-1]).max()), 1), '| usual step', round(float(np.median(step)), 1), '| largest step', round(float(step.max()), 1))
if len(a) > 1:
    w, h = (300, round(300 * H / W)) if W > H else (round(300 * W / H), 300); im = Image.new('RGB', (3 * w, len(top) * h))
    for r, i in enumerate(top):
        for c in range(3): im.paste(Image.open(F[i + c]).convert('RGB').resize((w, h)), (c * w, r * h))
    im.save(a[1])
