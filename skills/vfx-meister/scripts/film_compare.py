#!/usr/bin/env python3
"""Reference film against ours in numbers: python3 film_compare.py <reference> <ours> [out.jpg] [pictures=8] [--crop=w:h:x:y of the reference]
Share of dark pixels (< 0.15), of white ones (> 0.85), detail and colour strength at the same share of the running time, plus a picture (top reference, below ours). Biggest difference = repair first."""
import subprocess, sys, numpy as np
from PIL import Image
A = [a for a in sys.argv[1:] if not a.startswith('--')]; crop = next((a[7:] for a in sys.argv if a.startswith('--crop=')), None); N = int(A[3]) if len(A) > 3 else 8
def pics(f, c=None):
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True, check=True).stdout); o = []; h = None
    for i in range(N):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{d * (i + .5) / N:.3f}', '-i', f, '-frames:v', '1', '-vf', (f'crop={c},' if c else '') + 'scale=480:-2', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True, check=True).stdout
        import io; o.append(Image.open(io.BytesIO(r)).convert('RGB'))
    return o
def num(im): a = np.asarray(im, float) / 255; l = a @ [.2126, .7152, .0722]; return [(l < .15).mean() * 100, (l > .85).mean() * 100, (np.abs(np.diff(l, axis=1)).mean() + np.abs(np.diff(l, axis=0)).mean()) * 50, (a.max(2) - a.min(2)).mean() * 100]
r, o = pics(A[0], crop), pics(A[1]); X, Y = np.array([num(i) for i in r]), np.array([num(i) for i in o]); print('           dark %   white %  detail   colour')
for i in range(N): print(f'{(i + .5) / N:4.0%} ref  ' + ' '.join(f'{v:8.1f}' for v in X[i]) + f'\n     ours ' + ' '.join(f'{v:8.1f}' for v in Y[i]))
print('middle ref ' + ' '.join(f'{v:7.1f} ' for v in X.mean(0)) + '\nmiddle ours' + ' '.join(f'{v:7.1f} ' for v in Y.mean(0)))
if len(A) > 2:
    h, k = r[0].height, o[0].height; s = Image.new('RGB', (244 * N, h // 2 + k // 2 + 8), '#333')
    for i in range(N): s.paste(r[i].resize((240, h // 2)), (244 * i, 0)); s.paste(o[i].resize((240, k // 2)), (244 * i, h // 2 + 8))
    s.save(A[2], quality=88); print(A[2])
