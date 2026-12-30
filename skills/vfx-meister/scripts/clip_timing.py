#!/usr/bin/env python3
"""How is a drawn effect timed? Learns from a clip the user sends (only numbers, no picture is kept).
  python3 clip_timing.py <clip.mp4> [from_s to_s]
Per picture: NEW drawing or HOLD (camera shift taken out first), share of white / fire / dark, camera shake in % of the height. At the end: drawings per second, length of holds, when white and fire peak.
After a cut or a white flash the shift is a guess (shown as ?)."""
import sys, cv2, numpy as np
c = cv2.VideoCapture(sys.argv[1]); fps = c.get(5) or 24; t0, t1 = (float(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1e9)
W, H = 426, 240; win = cv2.createHanningWindow((W, H), cv2.CV_32F); p = None; hold = 1; T = []; n = -1; rows = []
while True:
    ok, f = c.read(); n += 1
    if not ok or n / fps > t1: break
    if n / fps < t0: continue
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA); h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); Y = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); hue = h[..., 0] * 2.; s = h[..., 1] / 255.; v = h[..., 2] / 255.
    white = Y > 225; fire = ((hue < 68) | (hue > 350)) & (s > .4) & (v > .6) & ~white; g = cv2.GaussianBlur(Y, (3, 3), 0).astype(np.float32); new = True; dx = dy = 0; q = 1; ch = 100
    if p is not None:
        (ax, ay), q = cv2.phaseCorrelate(p, g, win); best = 1e9
        for x, y in ((0, 0), (ax, ay)):
            if abs(x) > 40 or abs(y) > 40: continue
            r = (np.abs(cv2.warpAffine(p, np.float32([[1, 0, x], [0, 1, y]]), (W, H), borderMode=1) - g)[25:-25, 25:-25] > 14).mean() * 100
            if r < best - .3: best, dx, dy = r, x, y
        ch = best; new = ch >= .5
    if new and p is not None: T.append(hold); hold = 0
    hold += p is not None; rows.append((white.mean(), fire.mean())); p = g
    print(f"{n / fps:6.2f}s {'NEW ' if new else 'HOLD'} change {ch:5.1f}%  white {white.mean():4.0%} fire {fire.mean():4.0%} dark {(Y < 20).mean():4.0%}  shake {dx / H * 100:+5.1f} {dy / H * 100:+5.1f}{'' if q > .1 else ' ?'}")
if rows:
    a = np.array(rows); d = len(rows) / fps; print(f"\n{len(rows)} pictures in {d:.2f} s, {len(T) + 1} drawings = {(len(T) + 1) / d:.1f} a second; holds (in pictures) {sorted(set(T))}; white peak {a[:, 0].max():.0%} at {t0 + a[:, 0].argmax() / fps:.2f}s, fire peak {a[:, 1].max():.0%} at {t0 + a[:, 1].argmax() / fps:.2f}s")
