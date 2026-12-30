"""Finds what looks wrong in the moves of two figures before anything is filmed (1 s per file).
  python3 bodies_check.py scene.body.json [floor height] [camera x,y,z]
INSIDE = the two trunks are in each other. FLOOR = a joint lies under the ground. FACE = how long the hero shows the camera his face (hint, no fault). QUICK = a hand or foot moves over 60 studs a second against his own hip (hint: fine for a shock or a blow, a fault anywhere else)."""
import json, sys
import numpy as np
from scipy.spatial.transform import Rotation as R
d = json.load(open(sys.argv[1])); floor = float(sys.argv[2]) if len(sys.argv) > 2 else 0.; cam = np.array([float(v) for v in (sys.argv[3] if len(sys.argv) > 3 else '5,4,14').split(',')])
T = d['t0'] + np.arange(d['n']) / d['fps']; W = {k: {b: np.array(v) for b, v in p.items()} for k, p in d['who'].items()}; bad = 0
def spans(mask):
    out, a = [], None
    for i, m in enumerate(np.append(mask, False)):
        if m and a is None: a = i
        if not m and a is not None: out.append((T[a], T[i - 1])); a = None
    return out
def say(kind, what, mask):
    global bad
    for a, b in spans(mask):
        bad += 1; print(f'{kind} {what} from {a:.2f} to {b:.2f} s')
if len(W) > 1:
    (na, A), (nb, B) = list(W.items())[:2]; u = np.linspace(0, 1, 7)[None, :, None]
    line = lambda P: P['hip'][:, None, :3] * (1 - u) + P['head'][:, None, :3] * u
    gap = np.linalg.norm(line(A)[:, :, None] - line(B)[:, None], axis=-1).min((1, 2)); print(f'closest trunks {gap.min():.2f} studs at {T[gap.argmin()]:.2f} s'); say('INSIDE', f'{na} and {nb}', gap < .95)
for n, P in W.items():
    low = np.min([v[:, 1] for v in P.values()], 0); say('FLOOR', n, low < floor + .12)
    for b in ('rh', 'lh', 'rft', 'lft'):
        v = np.r_[0, np.linalg.norm(np.diff(P[b][:, :3] - P['hip'][:, :3], axis=0), axis=1)] * d['fps']
        if v.max() > 60: print(f'QUICK {n} {b}: {v.max():.0f} studs/s at ' + ', '.join(f'{t:.2f}' for t in sorted({round(a, 1) for a, _ in spans(v > 60)})) + ' s')
    f = R.from_quat(P['head'][:, 3:7]).apply([0, 0, -1]); c = cam - P['head'][:, :3]; c /= np.linalg.norm(c, axis=1)[:, None]; print(f'FACE {n}: {100 * np.mean((f * c).sum(1) > .15):.0f} % of the time towards the camera')
print('OK' if not bad else f'{bad} places to look at'); sys.exit(bad > 0)
