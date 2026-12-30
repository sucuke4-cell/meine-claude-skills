#!/usr/bin/env python3
"""Finds strikes and throws in recordings of people: python3 schlag.py a.bvh [b.bvh ...]   (the opposite of ruhig.py)
Per hand and foot the four fastest moments: second, speed in body heights per second, height against the hips, and STRETCHED when the limb is over 90 % of its length within .15 s after it (a punch or kick, not a swing)."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bvh
for f in sys.argv[1:]:
    c = bvh.load(f, 120); hip = c.p('Hips'); H = max(1e-6, np.median(c.p('Head')[:, 1]) - np.percentile(np.r_[c.p('LeftFoot')[:, 1], c.p('RightFoot')[:, 1]], 2)); print(f'{os.path.basename(f)}  {len(hip) / c.fps:.1f} s')
    for n, base in (('RightHand', 'RightArm'), ('LeftHand', 'LeftArm'), ('RightFoot', 'RightUpLeg'), ('LeftFoot', 'LeftUpLeg')):
        try: x, b = c.p(n), c.p(base)
        except (KeyError, ValueError): print('  no', n); continue
        v = np.linalg.norm(np.gradient(x - hip, axis=0), axis=1) * c.fps / H; r = np.linalg.norm(x - b, axis=1); w = v.copy(); o = []
        for _ in range(4):
            k = int(w.argmax())
            if w[k] < 0: break
            o.append(f"{k / c.fps:.2f}s {v[k]:.1f} h{(x[k, 1] - hip[k, 1]) / H:+.2f}" + (' STRETCHED' if r[k:k + 18].max() > .9 * np.percentile(r, 99.5) else '')); w[max(0, k - 60):k + 60] = -1
        print('  ', n, ' | '.join(o))
