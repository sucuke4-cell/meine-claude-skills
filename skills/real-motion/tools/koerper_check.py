"""Is every single frame of a movement possible for a real body? Measures against real people (natur.json) and joint limits.
python3 koerper_check.py bones.json joints.json [--weapon BoneName] [--poses] [--cuts 11.4,16.6] [--rise] [-v]     --poses = single pictures, no movement between them; --cuts = the figure is set to a new place at these times (film cuts); --rise = he may come out of / sink into the floor (whole foot deeper than 1 stud is not counted)
bones.json: list of {t, J: {bone: 4x4 world matrix, column order, turn away from the T-pose}, gap, two}; joints.json: rest place of each joint. +X = left of the figure, +Z = front.
Faults: ELBOW (not where a real elbow would be), ELBOW HIGH, SHOULDER OUT, STRETCHED, TWIST, NECK, KNEE BACK, BALANCE, FOOT SLIDES, FOOT IN FLOOR, NOT HOLDING, WRIST, WEAPON IN BODY, WEAPON IN FLOOR, POP (a jump between two frames)."""
import sys, os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); A = sys.argv; F = json.load(open(A[1])); J = {k: np.array(v, float) for k, v in json.load(open(A[2])).items() if k != '_yaw'}; W = A[A.index('--weapon') + 1] if '--weapon' in A else None
T = np.array([f['t'] for f in F]); ST = '--poses' in A; dt = np.median(np.diff(T)) if len(T) > 1 else 1; M = {k: np.array([f['J'][k] for f in F]).reshape(-1, 4, 4).transpose(0, 2, 1) for k in F[0]['J']}; P = {k: m[:, :3, 3] for k, m in M.items()}; R = {k: m[:, :3, :3] for k, m in M.items()}
OK = np.ones(len(T), bool)
if '--cuts' in A:
    for c in A[A.index('--cuts') + 1].split(','): OK &= abs(T - float(c)) > 2.6 * dt
from waffe import elbow, NAT as N; out = {}; info = {}
DRY = np.ones(len(T), bool)
if '--rise' in A: d = np.minimum(P['FootL'][:, 1] - J['FootL'][1], P['FootR'][:, 1] - J['FootR'][1]) < -1; DRY = ~np.convolve(d, np.ones(7), 'same').astype(bool)
nrm = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9); ang = lambda a, b: np.degrees(np.arccos(np.clip((nrm(a) * nrm(b)).sum(-1), -1, 1)))
def yaw(r): f = r[:, :, 2]; return np.degrees(np.arctan2(f[:, 0], f[:, 2]))
def dyaw(a, b): return (yaw(a) - yaw(b) + 180) % 360 - 180
def loc(r, v): return np.einsum('nji,nj->ni', r, v)
def bad(name, v, lim, unit=''):
    k = OK & DRY if name.startswith('FOOT') else OK; info[name] = (np.nanmin(v[k]), np.nanmax(v[k]), unit, lim); w = (v > lim) & k
    if w.any(): out[name] = [(T[i], v[i]) for i in np.where(w)[0]]
for s, m in (('L', 1), ('R', -1)):
    a, e, h = P['Arm' + s], P['Elb' + s], P['Hand' + s]; L = np.linalg.norm(J['Elb' + s] - J['Arm' + s]) + np.linalg.norm(J['Hand' + s] - J['Elb' + s]); q = loc(R['Chest'], h - a) / L * [m, 1, 1]; E = loc(R['Chest'], e - a) / L * [m, 1, 1]; d2 = ((q[:, None] - N[None, :, :3]) ** 2).sum(2); near = np.sqrt(d2.min(1)); w = np.exp(-d2 / .02) + 1e-9; e0 = elbow(q)[0]; sp = (w * N[None, :, 9]).sum(1) / w.sum(1); u = nrm(q); perp = lambda v: v - (v * u).sum(1)[:, None] * u
    off = ang(perp(E), perp(e0)); off[np.linalg.norm(perp(E), axis=1) < .08] = 0; bad(f'ELBOW {s} (away from real people)', off - 1.6 * sp, 25, 'deg'); bad(f'HAND PLACE {s} (nobody reaches there)', near, .22, 'arm lengths')
    up = (e - a) @ np.array([0, 1, 0]) / L; bad(f'ELBOW HIGH {s} (above the shoulder, hand below)', np.where((h - a)[:, 1] < -.15 * L, up, -1), .12, 'arm lengths')
    c = loc(R['Chest'], a - P['Chest']) - (J['Arm' + s] - J['Chest']); bad(f'SHOULDER OUT {s}', np.linalg.norm(c, axis=1) / L, .16, 'arm lengths'); flex = 180 - ang(a - e, h - e); bad(f'STRETCHED {s}', np.linalg.norm(h - a, axis=1) / L, .985, 'arm lengths'); bad(f'ELBOW FOLDED {s}', flex, 150, 'deg')
    if 'LegL' not in P: continue  # snakes and floating figures
    hp, k, f = P['Leg' + s], P['Knee' + s], P['Foot' + s]; bend = 180 - ang(hp - k, f - k); mid = (hp + f) / 2; fw = (k - mid); fr = R['Hips'][:, :, 2] + R['Foot' + s][:, :, 2]; bad(f'KNEE BACK {s}', np.where(bend > 12, -(nrm(fw) * nrm(fr)).sum(1), -1), 0, ''); bad(f'KNEE FOLDED {s}', bend, 140, 'deg')
    if 'gap' in F[0]: bad(f'NOT HOLDING {s}', np.array([f['gap'].get(s, 0) if s == 'R' or f.get('two', 1) >= .999 else 0 for f in F]), .3, 'studs')
    b = F[0].get('bend'); 
    if b: bad(f'WRIST {s}', np.array([f['bend'].get(s, 0) if s == 'R' or f.get('two', 1) >= .999 else 0 for f in F]), 62, 'deg')
if 'LegL' in P: bad('TWIST hips to chest', abs(dyaw(R['Chest'], R['Hips'])), 62, 'deg')  # a snake body has its own check (kurve.js pruef: roll, bend, gap)
bad('TWIST chest to head', abs(dyaw(R['Head'], R['Chest'])), 82, 'deg'); lean = ang(R['Chest'][:, :, 1], np.array([[0, 1, 0]])); bad('LEAN chest', lean, 65, 'deg')
# balance: mass centre (head+trunk, arms, legs, weapon) over the feet; a real body may leave it for a moment while it steps or swings
W0 = [('Hips', .16), ('Spine', .14), ('Chest', .22), ('Head', .08)] + [(k + s, v) for s in 'LR' for k, v in (('Arm', .027), ('Elb', .017), ('Leg', .1), ('Knee', .045), ('Foot', .015))]; W0 = [(k, w) for k, w in W0 if k in P]; com = sum(P[k] * w for k, w in W0) / sum(w for _, w in W0); toe = J['ToeL'][2] - J['FootL'][2] if 'ToeL' in J else 1.8
LEGS = 'LegL' in P; feet = {s: P['Foot' + s] for s in 'LR'} if LEGS else {}; low = {s: feet[s][:, 1] - J['Foot' + s][1] for s in feet}; bal = np.zeros(len(T)); H0 = J['Head'][1]
for i in range(len(T)) if LEGS else []:
    pts = [];
    for s in 'LR':
        r = R['Foot' + s][i]; ball = feet[s][i] + r @ np.array([0, -J['Foot' + s][1], toe])
        if ball[1] < .45: pts += [ball + r[:, 2] * .8, feet[s][i] - r[:, 2] * .8 if low[s][i] < .5 else ball - r[:, 2] * .3]  # heel up: the ball still carries
    if not pts: bal[i] = 0; continue
    p = np.array(pts)[:, [0, 2]]; c = com[i][[0, 2]]; best = 9e9
    for a in p:
        for b in p: d = b - a; t = np.clip((c - a) @ d / (d @ d + 1e-9), 0, 1); best = min(best, np.linalg.norm(a + t * d - c))
    if len(p) == 4:
        ce = p.mean(0); o = p[np.argsort(np.arctan2(*(p - ce).T))]; cr = [np.cross(np.append(o[(k + 1) % 4] - o[k], 0), np.append(c - o[k], 0))[2] for k in range(4)]; best = 0 if min(cr) > 0 or max(cr) < 0 else best
    bal[i] = best / H0
k = 1 if ST else max(1, int(.5 / dt)); slow = np.convolve(bal, np.ones(k) / k, 'same'); bad('BALANCE (falls over)', slow, .13, 'body heights')
for s in '' if ST or not LEGS else 'LR':
    f = feet[s]; v = np.linalg.norm(np.gradient(f, dt, axis=0)[:, [0, 2]], axis=1); toeP = f + np.einsum('nij,j->ni', R['Foot' + s], np.array([0, -J['Foot' + s][1], toe])); vt = np.linalg.norm(np.gradient(toeP, dt, axis=0)[:, [0, 2]], axis=1); on = (toeP[:, 1] < .12); sl = np.where(on, np.minimum(v, vt), 0) / H0; nb = np.maximum(np.r_[0, sl[:-1]], np.r_[sl[1:], 0]); bad(f'FOOT SLIDES {s}', np.minimum(sl, nb), .06, 'body heights/s'); bad(f'FOOT IN FLOOR {s}', -toeP[:, 1], .35, 'studs')
if W:
    g, d = P[W], R[W][:, :, 1]; lo, hi = -7.6, 16.; hs = np.linspace(lo, hi, 60); X = g[:, None] + d[:, None] * hs[None, :, None]; bad('WEAPON IN FLOOR', -X[..., 1].min(1), .6, 'studs')
    def seg(a, b, r): ab = b - a; t = np.clip(((X - a[:, None]) * ab[:, None]).sum(2) / (ab * ab).sum(1)[:, None], 0, 1); return r - np.linalg.norm(X - (a[:, None] + t[..., None] * ab[:, None]), axis=2).min(1)
    bad('WEAPON IN BODY trunk', seg(P['Hips'], P['Neck'], 1.5), .0, 'studs'); bad('WEAPON IN BODY head', seg(P['Head'], P['Head'] + R['Head'][:, :, 1] * 1.6, 1.3), 0, 'studs')
    for s in 'LR': bad(f'WEAPON IN BODY leg {s}', np.maximum(seg(P['Leg' + s], P['Knee' + s], .9), seg(P['Knee' + s], P['Foot' + s], .8)), .05, 'studs')
# a jump: one joint turns or moves far more in one frame than in the frames next to it
for n in P:
    if n == W or ST: continue
    p = P[n]; a = np.linalg.norm(p[2:] - 2 * p[1:-1] + p[:-2], axis=1); base = np.array([np.median(a[max(0, i - 4):i + 5]) for i in range(len(a))]); j = np.zeros(len(T)); j[1:-1] = np.where(a > .25, a / (base + .12), 0); bad(f'POP {n}', j, 5, 'x')
print(len(T), 'frames, %.1f s' % (T[-1] - T[0]))
for n, (lo, hi, unit, lim) in info.items():
    if '-v' in A or n in out: print(('✗ ' if n in out else '  ') + f'{n}: worst {hi:.2f} {unit} (limit {lim})' + (' at ' + ', '.join(f'{t:.2f}s' for t, _ in sorted(sorted(out[n], key=lambda x: -x[1])[:5])) + f' ({len(out[n])} frames)' if n in out else ''))
print('✓ every frame is possible for a real body' if not out else f'{len(out)} kinds of faults'); sys.exit(bool(out))
