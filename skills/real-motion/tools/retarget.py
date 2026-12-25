"""Put real recordings on a boss made with bau/kit.py + mensch.js. Model space: +Z front, +X = its left, 1 unit = 1 stud.
B = Body(joints.json);  T = B.track('clip.bvh', turn_degrees)  ->  T(t) gives a Pose (all rotations are world turns away from the T-pose, so any skeleton can use them).
mix(a, b, w, wl, wr): body, left foot and right foot can cross over at different moments = real steps between two clips."""
import json, copy, numpy as np, bvh
from scipy.spatial.transform import Rotation as Q, Slerp
V = lambda *a: np.array(a, float)
sm = lambda u: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(np.clip(u, 0, 1))
BODY = {'Hips': 'Hips', 'Spine': 'Spine', 'Chest': 'Spine1', 'Neck': 'Neck1', 'Head': 'Head'}


class Pose:
    pass


def slerp(a, b, w):
    if w <= 0: return a
    if w >= 1: return b
    return Slerp([0, 1], Q.concatenate([a, b]))(w)


class Body:
    def __init__(s, path, toe=1.5):
        s.J = {k: np.array(v, float) for k, v in json.load(open(path)).items() if k != '_yaw'}; J = s.J; s.toe = toe
        s.leg = np.linalg.norm(J['KneeL'] - J['LegL']) + np.linalg.norm(J['FootL'] - J['KneeL']); s.arm = np.linalg.norm(J['ElbL'] - J['ArmL']) + np.linalg.norm(J['HandL'] - J['ElbL'])

    def track(s, path, turn=0, wide=1.0):
        c = bvh.load(path, 120); J = s.J; P0 = c.rest[0]; j = c.j; g = Q.from_euler('y', turn, degrees=True).as_matrix(); leg = np.linalg.norm(P0[j('LeftLeg')] - P0[j('LeftUpLeg')]) + np.linalg.norm(P0[j('LeftFoot')] - P0[j('LeftLeg')]); k = s.leg / leg
        D = lambda n: np.einsum('ij,njk->nik', g, np.einsum('nij,kj->nik', c.R[:, j(n)], c.rest[1][j(n)])); W = lambda n: c.p(n) @ g.T * k; n = len(c.P)
        floor = min(np.percentile(W(a + 'ToeBase')[:, 1], 5) for a in ('Left', 'Right')); up = (W('LeftUpLeg') + W('RightUpLeg')) / 2; ankle0 = (P0[j('LeftFoot')][1] - P0[j('LeftToeBase')][1]) * k
        hip = up + V(0, J['FootL'][1] - ankle0 - floor, 0); rot = {b: Q.from_matrix(D(m)) for b, m in BODY.items()}; feet = {}; hands = {}
        for a, S in (('L', 'Left'), ('R', 'Right')):
            m = 1 if a == 'L' else -1; Df = D(S + 'Foot') @ (Q.align_vectors([[0, 0, 1]], [[0, 0, 1]])[0]).as_matrix(); f = Df @ V(0, 0, 1); yaw = np.arctan2(f[:, 0], f[:, 2]); l = Df @ V(1, 0, 0); ax = np.arctan2(-l[:, 2], l[:, 0]); st = np.clip((np.abs(f[:, 1]) - .6) / .25, 0, 1); st = st * st * (3 - 2 * st); dy = (yaw - ax + np.pi) % (2 * np.pi) - np.pi; yaw = np.unwrap(ax + (1 - st) * dy * (np.abs(dy) < np.pi / 2)); pitch = np.unwrap(np.arctan2(-f[:, 1], f[:, 0] * np.sin(yaw) + f[:, 2] * np.cos(yaw)))  # a foot that points straight up or down has no yaw of its own: take it from the foot's side axis (also when the sole looks up), else it flips by 180 deg
            ball = W(S + 'ToeBase'); lat = rot['Hips'].as_matrix() @ V(1, 0, 0); lat[:, 1] = 0; lat /= np.linalg.norm(lat, axis=1)[:, None]
            ball = ball + lat * m * (J['LegL'][0] - np.linalg.norm(P0[j('LeftUpLeg')] - P0[j('RightUpLeg')]) / 2 * k) * wide; y = np.maximum(0, ball[:, 1] - floor); heel = W(S + 'Foot')[:, 1] - floor - ankle0; lift = np.maximum(0, np.minimum(y, np.maximum(heel, 0) + .0))
            tl = np.where(pitch < 0, (s.toe + .9) * np.cos(pitch) - .9, s.toe); feet[a] = dict(p=np.stack([ball[:, 0] - np.sin(yaw) * tl, lift, ball[:, 2] - np.cos(yaw) * tl], 1), yaw=yaw, pitch=pitch)
            ch = D('Spine1'); A = c.p(S + 'Arm') @ g.T; L = np.linalg.norm(P0[j(S + 'ForeArm')] - P0[j(S + 'Arm')]) + np.linalg.norm(P0[j(S + 'Hand')] - P0[j(S + 'ForeArm')]); hands[a] = np.einsum('nji,nj->ni', ch, c.p(S + 'Hand') @ g.T - A) / L
        fps = c.fps

        def at(t):
            x = np.clip(t * fps, 0, n - 1.001); i = int(x); f = x - i; o = Pose(); le = lambda a: a[i] * (1 - f) + a[i + 1] * f
            o.hip = le(hip); o.rot = {b: slerp(r[i], r[i + 1], f) for b, r in rot.items()}; o.feet = {a: {q: le(v) for q, v in d.items()} for a, d in feet.items()}; o.hands = {a: le(h) for a, h in hands.items()}; return o
        at.dur = n / fps; at.k = k; return at


def move(p, d):
    p = copy.copy(p); d = V(d[0], 0, d[2]); p.hip = p.hip + d; p.feet = {a: {**f, 'p': f['p'] + d} for a, f in p.feet.items()}; return p


def near(a, b): return b + (a - b + np.pi) % (2 * np.pi) - np.pi


def mix(a, b, w, wl=None, wr=None, lift=.9):
    o = Pose(); o.hip = a.hip * (1 - w) + b.hip * w; o.rot = {k: slerp(a.rot[k], b.rot[k], w) for k in a.rot}; o.hands = {k: a.hands[k] * (1 - w) + b.hands[k] * w for k in a.hands}; o.feet = {}
    for k, q in (('L', w if wl is None else wl), ('R', w if wr is None else wr)):
        f, g = a.feet[k], b.feet[k]; p = f['p'] * (1 - q) + g['p'] * q; d = np.hypot(*(g['p'] - f['p'])[[0, 2]]); h = 4 * q * (1 - q); p = p + V(0, h * lift * min(1, d / 1.5), 0)
        o.feet[k] = dict(p=p, yaw=f['yaw'] * (1 - q) + near(g['yaw'], f['yaw']) * q, pitch=f['pitch'] * (1 - q) + g['pitch'] * q + .35 * h * (1 - q) * min(1, d / 1.5))
    return o


def plant(poses, fps, speed=2.2, high=.35, least=4):
    """Feet that carry weight stand still: find the contacts, pin them, spread the correction over the free steps. Returns the contact list."""
    n = len(poses); out = []
    for a in 'LR':
        p = np.array([q.feet[a]['p'] for q in poses]); yaw = np.unwrap([q.feet[a]['yaw'] for q in poses]); pitch = np.array([q.feet[a]['pitch'] for q in poses]); v = np.linalg.norm(np.gradient(p, axis=0), axis=1) * fps; on = (v < speed) & (p[:, 1] < high)
        for i in range(1, n - 1):
            if on[i - 1] and on[i + 1]: on[i] = True
        R, i = [], 0
        while i < n:
            if on[i]:
                e = i
                while e + 1 < n and on[e + 1]: e += 1
                if e - i + 1 >= least: R.append((i, e))
                i = e + 1
            else: i += 1
        dx = np.zeros((n, 4)); key = []
        for s, e in R:
            m = np.median(p[s:e + 1], 0); m[1] = 0; dx[s:e + 1, :3] = m - p[s:e + 1]; dx[s:e + 1, 3] = np.median(yaw[s:e + 1]) - yaw[s:e + 1]; key.append((s, e)); pitch[s:e + 1] = np.where(pitch[s:e + 1] < .12, np.clip(pitch[s:e + 1], 0, .02), pitch[s:e + 1])
        for (s0, e0), (s1, e1) in zip(key, key[1:]):
            g = s1 - e0
            for i in range(e0 + 1, s1): w = sm((i - e0) / g); dx[i] = dx[e0] * (1 - w) + dx[s1] * w; way = np.linalg.norm((p[s1] + dx[s1, :3] - p[e0] - dx[e0, :3])[[0, 2]]); p[i, 1] = max(p[i, 1], min(1, way / 2) * .95 * np.sqrt(4 * (i - e0) / g * (1 - (i - e0) / g)))
        if key: dx[:key[0][0]] = dx[key[0][0]]; dx[key[-1][1] + 1:] = dx[key[-1][1]]
        for i, q in enumerate(poses): q.feet[a] = dict(p=p[i] + dx[i, :3], yaw=yaw[i] + dx[i, 3], pitch=pitch[i])
        out += [(a, s / fps, e / fps) for s, e in R]
    return sorted(out, key=lambda r: r[1])


def balance(poses, B, fps, limit=.05, s=6):
    """Our figures have wider hips than people: bring the weight back over the feet that carry it."""
    J = B.J; low = lambda f: f['p'][1] < .3; ex = np.zeros((len(poses), 3)); H = J['Head'][1]
    for i, q in enumerate(poses):
        up = q.rot['Spine'].as_matrix() @ np.array([0, 1, 0]); c = q.hip + up * 2.2; pts = []
        for f in q.feet.values():
            if low(f): d = np.array([np.sin(f['yaw']), 0, np.cos(f['yaw'])]); pts += [f['p'] - d * .6, f['p'] + d * (B.toe + .4)]
        if not pts: continue
        best = None
        for a in pts:
            for b in pts: d = (b - a) * [1, 0, 1]; t = np.clip(((c - a) * d).sum() / (d @ d + 1e-9), 0, 1); v = (a + t * d - c) * [1, 0, 1]; best = v if best is None or v @ v < best @ best else best
        if len(pts) == 4:
            P = np.array(pts)[:, [0, 2]]; P = P[np.argsort(np.arctan2(*(P - P.mean(0)).T))]; k = np.roll(P, -1, 0) - P; r = c[[0, 2]] - P; cr = k[:, 0] * r[:, 1] - k[:, 1] * r[:, 0]
            if cr.min() > 0 or cr.max() < 0: continue
        n = np.linalg.norm(best); ex[i] = best * max(0, n - limit * H) / max(n, 1e-6)
    ex = gauss(ex, s) * 1.15
    for q, e in zip(poses, ex): q.hip = q.hip + e
    return np.abs(ex).max()


def pendulum(P, fps, L=1.5, damp=1.6, g=60., sub=8):
    """Something that hangs on the moving point P (lantern, tassel, braid, cloth): returns the real direction it hangs in, frame by frame. g is large because one stud of a giant is small."""
    P = np.asarray(P, float); n = len(P); b = P[0] + V(0, -L, 0); v = np.zeros(3); out = []; dt = 1 / fps / sub
    for i in range(n):
        a, c = P[max(0, i - 1)], P[i]
        for k in range(sub):
            h = a + (c - a) * (k + 1) / sub; v += V(0, -g, 0) * dt; v *= np.exp(-damp * dt); q = b + v * dt; r = q - h; q = h + r / (np.linalg.norm(r) + 1e-9) * L; v = (q - b) / dt; b = q
        out.append((b - P[i]) / L)
    return np.array(out)


def curve(keys, t):
    """Smooth curve through (time, value...) that never overshoots between keys."""
    from scipy.interpolate import PchipInterpolator as I
    K = np.array(keys, float); return I(K[:, 0], K[:, 1:], extrapolate=False)(np.clip(t, K[0, 0], K[-1, 0]))


def gauss(x, s):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(np.asarray(x, float), s, axis=0, mode='nearest')
