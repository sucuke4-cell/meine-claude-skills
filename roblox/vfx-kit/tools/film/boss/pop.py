"""Does something appear or vanish from one frame to the next? python3 pop.py <folder with finished frames> [fps 30] [cut,cut,.. in seconds] [sheet.jpg]
Prints every jump in colour that is much bigger than the frames around it. Without the list of cuts the camera cuts are in it too. The sheet shows 4 frames around each one."""
import sys, glob, numpy as np
from PIL import Image, ImageDraw
from concurrent.futures import ProcessPoolExecutor as P
F = sorted(glob.glob(sys.argv[1] + '/*.jpg')); fps = float(sys.argv[2]) if len(sys.argv) > 2 else 30; cuts = [float(x) for x in sys.argv[3].split(',') if x] if len(sys.argv) > 3 else []
def small(f): return np.asarray(Image.open(f).convert('RGB').resize((160, 90), Image.BOX), np.float32)
if __name__ == '__main__':
    with P(4) as p: A = np.stack(list(p.map(small, F, chunksize=40)))
    d = np.abs(A[1:] - A[:-1]).max(3).mean((1, 2)); out = []  # biggest colour channel: grey values miss water on pale stone
    for i in range(len(d)):
        q = np.median(np.r_[d[max(0, i - 4):i], d[i + 1:i + 5]]); t = (i + 1) / fps
        if d[i] > 12 and d[i] > 2 * q and all(abs(t - c) > 1.5 / fps for c in cuts): out.append((i + 1, d[i], q)); print(f'{t:.2f} s  jump {d[i]:.0f}, around it {q:.0f}')
    print(len(out), 'jumps', len(F), 'frames')
    if len(sys.argv) > 4 and out:
        w, h = 480, 270; S = Image.new('RGB', (4 * w, len(out) * h))
        for k, (i, *_) in enumerate(out):
            for c in range(4): j = min(max(i - 2 + c, 0), len(F) - 1); a = Image.open(F[j]).convert('RGB').resize((w, h)); ImageDraw.Draw(a).text((6, h - 14), f'{j / fps:.2f}', fill='yellow'); S.paste(a, (c * w, k * h))
        S.save(sys.argv[4], quality=85)
