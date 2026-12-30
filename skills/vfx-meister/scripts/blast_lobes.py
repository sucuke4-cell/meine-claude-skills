#!/usr/bin/env python3
"""Counts the bumps on the edge of an explosion or cloud and how big they are: python3 blast_lobes.py <film, picture> [frame,frame,.. | every:5] [--mask warm|bright|dark|auto] [--area x0,y0,x1,y1 (shares)] [--sheet out.jpg] | --test
For rebuilding a blast: a strong one has few big bumps next to small ones, a weak one many equal ones. Says per frame: width and height, bumps, their size against the width (middle, biggest, smallest) and how uneven they are (0 = all the same).
Rays and rings count as bumps too: cut them out with --mask or --area.
--sheet draws the edge and every dent it cut at: look at it, a wrong mask is seen at once. auto = splits bright from dark by itself (Otsu). Test: drawn blasts of 5 to 14 bumps in uneven sizes with blur and noise."""
import os, sys
import cv2, numpy as np
SM, WIN, DEEP, MIN = .004, .022, -.3, .009   # how smooth, how wide a dent, how deep, how far a bump must stick out (shares of the width; found by trying, see --test)
def opt(k, d=None): return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
def mask(im, kind):
    s = im.astype(int); g = im.max(2)
    if kind == 'auto': return cv2.threshold(g, 0, 1, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    return dict(warm=(s[..., 2] - s[..., 0] > 25) & (s[..., 2] > 120), bright=g > 200, dark=g < 75)[kind].astype(np.uint8)
def lobes(im, kind='auto', area=(0, 0, 1, 1)):
    h, w = im.shape[:2]; x0, y0, x1, y1 = [int(a * b) for a, b in zip(area, (w, h, w, h))]; m = np.zeros((h, w), np.uint8); m[y0:y1, x0:x1] = mask(cv2.GaussianBlur(im, (5, 5), 0)[y0:y1, x0:x1], kind)
    q = max(3, int(min(h, w) * .008)) | 1; e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q)); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, e), cv2.MORPH_OPEN, e); C = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    if not C: return None
    c = max(C, key=cv2.contourArea); bx = cv2.boundingRect(c); B = max(bx[2], bx[3])
    if B < 24: return None
    p = c[:, 0].astype(float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[p, p[:1]], axis=0).T))]; n = max(200, int(s[-1])); t = np.linspace(0, s[-1], n, endpoint=False); p = np.c_[np.interp(t, s, np.r_[p[:, 0], p[0, 0]]), np.interp(t, s, np.r_[p[:, 1], p[0, 1]])]
    f = np.fft.fftfreq(n) * n; g = np.exp(-.5 * (f * 2 * np.pi * B * SM / n) ** 2); z = np.fft.ifft(np.fft.fft(p[:, 0] + 1j * p[:, 1]) * g); p = np.c_[z.real, z.imag]   # smooth edge, no steps of single pixels
    k = max(3, int(B * WIN)); a, b = p - np.roll(p, k, 0), np.roll(p, -k, 0) - p; turn = np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1)); turn = -turn if cv2.contourArea(p.astype(np.float32), True) < 0 else turn
    near = np.array([turn[np.arange(j - k, j + k + 1) % n].min() for j in range(n)]); D = [j for j in np.nonzero((turn < DEEP) & (turn <= near))[0]]; D = [j for i, j in enumerate(D) if not i or j - D[i - 1] > k]
    if len(D) > 2 and D[0] + n - D[-1] <= k: D.pop()
    while len(D) > 2:   # a bump that hardly sticks out is no bump: take away the weaker of its two dents
        ch = [(p[D[i]], p[D[(i + 1) % len(D)]], D[i], D[(i + 1) % len(D)]) for i in range(len(D))]; H = []
        for u, v, i, j in ch:
            r = p[np.arange(i, j if j > i else j + n) % n]; d = v - u; L = np.hypot(*d) + 1e-6; H.append(np.abs((r[:, 0] - u[0]) * d[1] - (r[:, 1] - u[1]) * d[0]).max() / L)
        i = int(np.argmin(H))
        if H[i] > MIN * B: break
        D.pop(i if turn[D[i]] > turn[D[(i + 1) % len(D)]] else (i + 1) % len(D))
    inside = lambda q: x0 + 3 < q[0] < x1 - 4 and y0 + 3 < q[1] < y1 - 4
    S = [float(np.hypot(*(p[D[(i + 1) % len(D)]] - p[D[i]])) / B) for i in range(len(D)) if inside(p[D[i]]) and inside(p[D[(i + 1) % len(D)]])] if len(D) > 1 else []
    return dict(w=bx[2] / h, h=bx[3] / h, sizes=S, edge=p, dents=p[D] if D else np.zeros((0, 2)), cut=bool(p[:, 0].min() < 3 or p[:, 1].min() < 3 or p[:, 0].max() > w - 4 or p[:, 1].max() > h - 4))
def line(r): S = r['sizes']; return f"{r['w']:.0%} x {r['h']:.0%} of the picture height, {len(S)} bumps" + (f", size of the width: middle {np.median(S):.0%}, biggest {max(S):.0%}, smallest {min(S):.0%}, uneven {np.std(S) / np.mean(S):.2f}" if S else '') + ('  (runs out of the picture: not all bumps counted)' if r['cut'] else '')
def test(seed=9):
    r = np.random.default_rng(seed); ok = near = 0; N = 60
    for i in range(N):
        k = 5 + i % 10; an = np.cumsum(r.uniform(.72, 1.28, k)); an = an / an[-1] * 2 * np.pi; gap = np.diff(np.r_[an, an[0] + 2 * np.pi]); im = np.zeros((720, 1280, 3), np.float32); cv2.circle(im, (640, 360), 165, (20, 120, 250), -1)
        for q, a in enumerate(an): rad = 175 * max(np.sin(min(gap[q], gap[q - 1]) / 2), .1) * 1.22; cv2.circle(im, (int(640 + 175 * np.cos(a)), int(360 + 175 * np.sin(a))), int(rad), (20, 120, 250), -1)
        im = np.clip(cv2.GaussianBlur(im, (0, 0), r.uniform(.5, 4)) * r.uniform(.6, 1) + r.normal(0, r.uniform(0, 14), im.shape), 0, 255).astype(np.uint8); g = lobes(im); n = len(g['sizes']) if g else -1; ok += n == k; near += abs(n - k) <= 1
        if n != k: print('  drawn', k, 'counted', n)
    print(f'{ok} of {N} exactly right, {near} right or one off'); return near == N
if __name__ == '__main__':
    if '--test' in sys.argv: sys.exit(not all([test(s) for s in (9, 21, 33)]))
    f = sys.argv[1]; W = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'every:5'; ar = tuple(map(float, opt('--area', '0,0,1,1').split(','))); cap = cv2.VideoCapture(f); i = -1; T = []; seen = 0
    one = cv2.imdecode(np.fromfile(f, np.uint8), 1)
    while True:
        i += 1; got, im = (i == 0, one) if one is not None else cap.read()
        if not got: break
        if one is None and not (i % int(W[6:]) == 0 if W.startswith('every:') else str(i) in W.split(',')): continue
        r = lobes(im, opt('--mask', 'auto'), ar)
        if not r: print(f'frame {i}: nothing found'); continue
        seen += 1; print(f'frame {i}:', line(r)); q = im.copy(); cv2.polylines(q, [r['edge'].astype(np.int32)], True, (0, 255, 0), 2); [cv2.circle(q, (int(x), int(y)), 7, (255, 0, 255), -1) for x, y in r['dents']]; cv2.putText(q, f"{i}: {len(r['sizes'])}", (12, 48), 0, 1.5, (255, 255, 255), 3); T.append(cv2.resize(q, (426, int(426 * q.shape[0] / q.shape[1]))))
    if opt('--sheet') and T: T += [T[0] * 0] * (-len(T) % 4 if len(T) > 4 else 0); c = min(4, len(T)); cv2.imwrite(opt('--sheet'), np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)]))
    sys.exit(not seen)
