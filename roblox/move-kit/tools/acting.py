"""Bakes the body language of the kit into src/MoveKit/Recorded.luau (30 pictures a second, two letters per number).
  python3 tools/acting.py <folder with the recordings .bvh> [sheet.png]      (needs numpy, scipy; recordings: skills/real-motion/tools/laden.sh <folder> 124_01 120_03 02_06 144_05 139_09 140_08)
Two sources, one form: REAL = pieces of real recordings (CMU motion capture database, mocap.cs.cmu.edu, NSF EIA-0196217), KEYS = poses set by hand,
which get what recordings have by themselves: hips first and hand last, overshoot, feet that stay or take a real step.
Space: +X right, +Y up, -Z front, 0 = floor between the feet, 1 = length of a leg (hip joint to ankle)."""
import json, os, re, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Q, Slerp
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, '..', '..', 'skills', 'real-motion', 'tools'))
FPS = 30; V = lambda *a: np.array(a, float); rad = np.radians
turn = lambda ax, a: Q.from_rotvec(np.asarray(a, float)[..., None] * V(*[float(c == ax) for c in 'XYZ'])).as_matrix()  # one axis, radians
HALF, LEG, L1, L2 = .5 / 1.75, 1.75, .82 / 1.75, .93 / 1.75  # half width of the hips, one leg in studs, thigh, shank of a block figure
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1))
MIR = np.diag([-1., 1, 1])


def frame(y, x):  # rotation whose Y axis is y and whose X axis is as near as possible to x
    y = unit(y); x = unit(x - (x * y).sum(-1, keepdims=True) * y); return np.stack([x, y, np.cross(x, y)], -1)


def limb(up, low, hint, knee):  # hinge: elbow bends to the front, knee to the back
    up, low = unit(up), unit(low); ax = np.cross(up, low) * (-1 if knee else 1); s = np.linalg.norm(ax, axis=-1, keepdims=True); w = sm((s - .15) / .35)
    x = unit(unit(ax) * w + hint * (1 - w)); up_ = frame(-up, x); bend = np.degrees(np.arccos(np.clip((up * low).sum(-1), -1, 1)))
    return up_, bend


# name: file, [(time in the game, time in the recording)], aim = which end points at the enemy at `go`, stride = how much of the steps is kept
REAL = {
    'throw': dict(gaze=.55, f='124_01', w=[(0, 3.10), (.2, 3.47), (.36, 3.72), (.47, 3.86), (.72, 4.2), (.95, 4.5)], go=.36, aim='RightHand', deg=8, stride=.5, hands=('hand', 'open'), mood=[(0, 'focus'), (.26, 'shout'), (.6, 'focus')]),
    'push': dict(gaze=.75, bow=.42, keep=1, f='120_03', w=[(0, 4.86), (.2, 5.45), (.36, 6.22), (.44, 6.42), (.75, 6.9), (1., 7.15)], go=.34, aim='LeftHand', deg=0, stride=.7, both='L', palms=1, hands=('open', 'open'), mood=[(0, 'focus'), (.24, 'effort'), (.7, 'focus')]),
    'point': dict(gaze=.75, bow=.5, keep=1, f='120_03', w=[(0, 2.2), (.12, 2.66), (.24, 3.2), (.32, 3.36), (.7, 3.8), (1., 4.2)], go=.24, aim='LeftHand', deg=0, stride=.6, mirror=1, palms=.55, hands=('open', 'fist'), mood=[(0, 'focus'), (.16, 'shout'), (.4, 'focus')]),
    'raise': dict(bow=.55, f='02_06', w=[(0, .86), (.18, 1.28), (.34, 1.72), (.46, 2.08), (.6, 2.3), (1.15, 2.6), (1.5, 2.8)], go=.42, aim='Chest', deg=0, stride=.8, both='R', even=.8, lag=.04, open=.12, hands=('open', 'open'), mood=[(0, 'shut'), (.3, 'shout'), (1.0, 'focus')]),
    'slam': dict(gaze=.5, bow=.78, f='02_06', w=[(0, 4.42), (.28, 5.25), (.38, 5.62), (.5, 6.4), (.58, 6.62), (.95, 6.75), (1.35, 7.12)], go=.5, aim='Chest', deg=0, stride=.8, both='R', even=.85, lag=.03, open=.3, close=.55, hands=('fist', 'fist'), mood=[(0, 'focus'), (.3, 'effort'), (.45, 'shout'), (.85, 'tired')]),
    'kick': dict(gaze=.7, lift=1.55, f='144_05', w=[(0, .7), (.2, .98), (.36, 1.22), (.46, 1.34), (.95, 1.95)], go=.36, aim='RightFoot', deg=0, stride=.8, hands=('fist', 'fist'), mood=[(0, 'focus'), (.24, 'effort'), (.5, 'focus')]),
    'duck': dict(bow=.8, f='139_09', w=[(0, 1.5), (.16, 1.92), (.3, 2.2), (.8, 2.85), (1.5, 4.05)], go=.2, aim='Chest', deg=0, stride=.8, shield=1, hands=('open', 'open'), mood=[(0, 'shock'), (.25, 'shut'), (1., 'shock')]),
    'getup': dict(gaze=.1, f='140_08', w=[(0, 1.75), (.5, 2.9), (1.0, 4.3), (1.4, 5.1), (1.75, 5.7)], go=.5, aim='Chest', deg=0, stride=1, lie=1, hands=('open', 'open'), mood=[(0, 'pain'), (.9, 'effort'), (1.4, 'tired')]),
}
# t, lean, turn, nod, height (studs), arms and legs = front, out, bend (degrees). go = the blow. free = the feet are in the air
KEYS = {
    'hold': dict(go=.5, stop=3.2, palms=1, hands=('open', 'open'), mood=[(0, 'focus'), (.36, 'effort'), (2.8, 'tired')], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.3, 2, -30, 2, -.42, (-24, 26, 104), (28, 20, 92), (-24, 9, 24), (24, 8, 34)), (.5, 19, 4, -5, -.62, (88, 2, 6), (84, 0, 12), (-40, 8, 12), (42, 7, 56)),
        (1.3, 14, 0, -4, -.52, (84, 5, 22), (80, 3, 28), (-37, 8, 14), (40, 7, 50)), (2.1, 20, 3, -6, -.7, (88, 3, 14), (85, 1, 18), (-41, 8, 14), (44, 7, 60)), (2.8, 16, 0, -4, -.6, (85, 4, 20), (81, 2, 26), (-39, 8, 14), (42, 7, 54)), (3.2, 4, 0, 0, -.1, (20, 8, 30), (16, 8, 30), (-4, 3, 6), (6, 3, 8))]),
    'stomp': dict(go=.42, stop=1.0, hands=('fist', 'fist'), mood=[(0, 'focus'), (.28, 'shout'), (.7, 'focus')], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.14, 7, 5, -4, -.22, (22, 16, 40), (14, 14, 36), (10, 3, 34), (8, 4, 26)), (.32, -12, -6, 8, .04, (-26, 52, 56), (-10, 58, 46), (96, 9, 104), (-7, 4, 4)), (.42, 20, 5, -12, -.5, (30, 46, 30), (24, 50, 34), (30, 10, 46), (20, 9, 50)),
        (.52, 24, 6, -13, -.62, (38, 40, 36), (30, 44, 40), (32, 10, 54), (22, 9, 56)), (.72, 14, 3, -6, -.42, (22, 34, 34), (18, 38, 34), (26, 10, 42), (17, 9, 44)), (1., 2, 0, 0, -.04, (4, 8, 14), (4, 8, 14), (3, 3, 5), (2, 3, 4))]),
    'sweep': dict(go=.3, stop=.9, hands=('fist', 'open'), mood=[(0, 'focus'), (.2, 'effort'), (.55, 'focus')], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.2, 8, 62, 2, -.4, (72, -46, 66), (-18, 34, 48), (22, 9, 40), (-14, 12, 20)), (.3, 14, 0, -2, -.5, (86, 14, 16), (-6, 36, 50), (4, 11, 26), (12, 11, 36)), (.4, 15, -52, -2, -.52, (80, 72, 6), (-32, 40, 40), (-22, 13, 20), (30, 10, 42)),
        (.56, 10, -64, 0, -.44, (58, 92, 22), (-36, 36, 44), (-24, 13, 20), (28, 10, 38)), (.9, 1, -8, 0, -.04, (6, 14, 18), (0, 8, 12), (-3, 4, 4), (4, 3, 5))]),
    'pull': dict(go=.45, stop=1.5, hands=('fist', 'fist'), mood=[(0, 'focus'), (.3, 'effort'), (1.2, 'tired')], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.24, 24, -6, -6, -.34, (98, 4, 4), (92, 4, 8), (-24, 6, 12), (32, 6, 44)), (.34, 14, 0, -2, -.5, (88, 6, 22), (84, 6, 26), (-8, 8, 34), (30, 7, 44)), (.5, -26, -16, 12, -.72, (30, 22, 112), (44, 16, 100), (34, 9, 78), (34, 9, 34)),
        (.8, -21, -10, 9, -.62, (38, 18, 98), (50, 14, 86), (30, 9, 70), (32, 9, 32)), (1.12, -28, -18, 12, -.76, (26, 22, 116), (40, 16, 104), (36, 9, 82), (35, 9, 34)), (1.5, -4, -2, 2, -.1, (6, 6, 26), (6, 6, 26), (6, 4, 14), (6, 4, 8))]),
    'roar': dict(go=.45, stop=1.9, hands=('fist', 'fist'), mood=[(0, 'shut'), (.36, 'shout'), (1.55, 'tired')], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.28, 34, 0, -24, -.62, (52, -24, 112), (48, -22, 116), (30, 9, 66), (30, 9, 66)), (.45, -19, 0, 26, -.24, (2, 62, 40), (4, 64, 36), (4, 17, 26), (-2, 17, 18)), (.6, -25, 3, 32, -.34, (-6, 78, 48), (-4, 80, 44), (8, 18, 34), (0, 18, 26)),
        (1.0, -21, -4, 28, -.3, (0, 74, 40), (-4, 72, 44), (7, 18, 31), (0, 18, 24)), (1.45, -25, 3, 32, -.36, (-6, 80, 46), (-2, 78, 42), (8, 18, 35), (0, 18, 27)), (1.9, 6, 0, 0, -.1, (6, 10, 20), (6, 10, 20), (4, 5, 10), (2, 5, 8))]),
    'float': dict(go=.6, stop=3.4, free=1, hands=('open', 'open'), mood=[(0, 'focus'), (.6, 'effort'), (1.4, 'calm'), (2.8, 'focus')], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.28, 26, 0, -16, -.8, (-24, 18, 30), (-22, 18, 34), (42, 6, 84), (42, 6, 84)), (.46, -8, 0, 16, 1.2, (24, 26, 14), (20, 28, 16), (-6, 4, 4), (-12, 4, 10)), (.85, -12, 4, 14, 4.5, (16, 62, 24), (22, 58, 30), (-10, 5, 16), (24, 5, 58)),
        (1.6, -8, -6, 9, 4.9, (24, 56, 34), (16, 66, 22), (-4, 6, 24), (18, 6, 50)), (2.4, -11, 6, 12, 5.0, (14, 66, 22), (26, 58, 32), (-10, 5, 18), (26, 5, 60)), (2.95, 4, 0, -10, 3.4, (30, 74, 20), (30, 74, 20), (8, 5, 26), (18, 5, 44)), (3.2, 22, 0, -10, -.7, (28, 38, 30), (28, 38, 30), (38, 7, 74), (38, 7, 74)), (3.4, 8, 0, -2, -.2, (8, 12, 16), (8, 12, 16), (12, 4, 24), (12, 4, 24))]),
    'draw': dict(go=.5, stop=1.3, hands=('fist', 'fist'), mood=[(0, 'focus'), (.48, 'effort'), (.8, 'focus')], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.28, 25, 50, -6, -.62, (40, -46, 66), (24, 6, 66), (38, 9, 72), (-20, 10, 24)), (.44, 29, 58, -7, -.72, (34, -52, 72), (22, 4, 70), (42, 9, 80), (-22, 10, 28)), (.52, 14, -8, -2, -.6, (84, 20, 10), (-14, 26, 50), (14, 11, 38), (10, 11, 38)),
        (.6, 12, -54, 0, -.56, (90, 80, 2), (-36, 36, 40), (-24, 13, 22), (32, 10, 46)), (.95, 9, -60, 0, -.5, (76, 88, 10), (-32, 34, 42), (-23, 13, 21), (30, 10, 42)), (1.3, 1, -6, 0, -.05, (8, 12, 16), (0, 8, 12), (-3, 4, 4), (4, 3, 6))]),
    'ride': dict(go=.3, stop=3., hands=('open', 'open'), mood=[(0, 'focus'), (.4, 'smile'), (2.6, 'focus')], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.3, 17, -56, -2, -.9, (30, 68, 22), (16, 74, 20), (34, 22, 66), (26, 24, 60)), (.8, 11, -62, 0, -.72, (22, 82, 14), (30, 60, 30), (30, 21, 56), (22, 23, 50)), (1.35, 19, -54, -2, -1., (40, 62, 26), (10, 84, 14), (37, 22, 73), (28, 24, 66)),
        (1.9, 12, -62, 0, -.76, (24, 80, 16), (28, 64, 28), (31, 21, 59), (23, 23, 52)), (2.5, 18, -56, -2, -.96, (38, 66, 24), (14, 80, 16), (36, 22, 70), (28, 24, 64)), (3., 2, -6, 0, -.05, (4, 12, 14), (4, 12, 14), (4, 5, 8), (3, 5, 7))]),
}


def real(folder, name, o):
    import bvh
    c = bvh.load(f'{folder}/{o["f"]}.bvh', 120); f = c.fps; T = np.arange(0, o['w'][-1][0] + 1e-6, 1 / FPS); warp = PchipInterpolator(*zip(*o['w'])); at = np.clip(warp(T), 0, (len(c.P) - 2) / f)
    from scipy.ndimage import gaussian_filter1d
    P = gaussian_filter1d(c.P, 1.2, axis=0); i = (at * f).astype(int); k = (at * f - i)[:, None, None]; P = P[i] * (1 - k) + P[i + 1] * k; R = c.R[np.round(at * f).astype(int)]; j = c.j; P0, R0 = c.rest
    D = {n: R[:, j(m)] @ R0[j(m)].T for n, m in dict(hip='Hips', waist='Spine1', neck='Head', La='LeftArm', Ra='RightArm', Ll='LeftUpLeg', Rl='RightUpLeg', Lf='LeftFoot', Rf='RightFoot').items()}
    g = int(round(o['go'] * FPS)); mirror = o.get('mirror')
    if o['aim'] == 'Chest': d = D['waist'][g] @ V(0, 0, 1)
    else: d = P[g, j(o['aim'])] - P[g, j('Hips')]
    if o.get('lie'): d = D['hip'][-1] @ V(0, 0, 1)
    yaw = np.arctan2(d[0], d[2]) + rad(o['deg']); G = turn('Y', np.pi - yaw)  # front of the recording (+Z) to the front of Roblox (-Z)
    leg = np.linalg.norm(P0[j('LeftLeg')] - P0[j('LeftUpLeg')]) + np.linalg.norm(P0[j('LeftFoot')] - P0[j('LeftLeg')]); X = P @ G.T / leg
    B = turn('Y', np.pi); D = {n: G @ m @ B.T for n, m in D.items()}  # rotations away from standing with the face to -Z
    floor = np.percentile(np.minimum(c.p('LeftToeBase')[:, 1], c.p('RightToeBase')[:, 1]), 5) / leg; ankle = (P0[j('LeftFoot')][1] - P0[j('LeftToeBase')][1]) / leg
    J = lambda n: X[:, j(n)]
    hint = V(1, 0, 0); q = {}
    hipc = (J('LeftUpLeg') + J('RightUpLeg')) / 2; half = np.linalg.norm(P0[j('LeftUpLeg')] - P0[j('RightUpLeg')]) / 2 / leg
    q['hip'], q['waist'], q['neck'] = D['hip'], D['waist'], D['neck']
    for s, S, m in (('r', 'Right', 1), ('l', 'Left', -1)):
        a, e, h = J(S + 'Arm'), J(S + 'ForeArm'), J(S + 'Hand')
        # which way the elbow looks when the arm is straight: from the recording, seen from the T pose (palms down: the elbow bends to the front)
        rest = V(0, -1, 0) if m > 0 else V(0, 1, 0); q[s + 'a'], q[s + 'e'] = limb(e - a, h - e, D[S[0] + 'a'] @ (rest * -1), False)
        fa = J(S + 'Foot'); f_ = D[S[0] + 'f']; front = f_ @ V(0, 0, -1); q[s + 'yaw'] = np.arctan2(-front[:, 0], -front[:, 2]); q[s + 'pitch'] = np.arcsin(np.clip(front[:, 1], -1, 1))
        q[s + 'f'] = fa - V(0, floor + ankle, 0)
    base = (q['rf'][0] + q['lf'][0]) / 2 if not o.get('lie') else (q['rf'][-1] + q['lf'][-1]) / 2; base = V(base[0], 0, base[2]); st = V(o['stride'], 1, o['stride'])
    q['pos'] = (hipc - V(0, floor + ankle, 0) - base) * st - V(0, 1, 0)
    for s, m in (('r', 1), ('l', -1)):
        q[s + 'f'] = (q[s + 'f'] - base) * st - V(m * half * (1 if o['stride'] == 1 else o['stride']), 0, 0); q[s + 'yaw'] = np.unwrap(q[s + 'yaw'])
    if o.get('lift'):  # a higher kick than the man in the recording
        k = sm((q['rf'][:, 1] - .12) / .3)[:, None]; q['rf'] = q['rf'] * (1 + k * V(.0, o['lift'] - 1, .22)); q['rpitch'] = q['rpitch'] + .35 * k[:, 0]
    if mirror:
        for n in ('hip', 'waist', 'neck', 'ra', 'la'): q[n] = MIR @ q[n] @ MIR
        q['pos'] = q['pos'] * V(-1, 1, 1)
        for n in ('a', 'e', 'f', 'yaw', 'pitch'): q['r' + n], q['l' + n] = q['l' + n], q['r' + n]
        for s in 'rl': q[s + 'f'] = q[s + 'f'] * V(-1, 1, 1); q[s + 'yaw'] = -q[s + 'yaw']
    if o.get('even'):  # both arms do the same: the body stands straight behind them
        for n in ('hip', 'waist', 'neck'):
            old = q[n]; new = np.stack([Slerp([0, 1], Q.from_matrix([a, MIR @ a @ MIR]))(o['even'] / 2).as_matrix() for a in old])
            if n == 'waist': C = new @ old.transpose(0, 2, 1); q['ra'], q['la'] = C @ q['ra'], C @ q['la']
            q[n] = new
    if o.get('bow'):  # block bodies have short legs and long arms: they bow less. keep = the arms still show the same way in space
        W = q['waist']; u = W[:, :, 1]; ax = np.cross(u, V(0, 1, 0)); an = np.arccos(np.clip(u[:, 1], -1, 1)); C = Q.from_rotvec(unit(ax) * ((1 - o['bow']) * an)[:, None]).as_matrix(); q['waist'] = C @ W; q['neck'] = Q.from_rotvec(unit(ax) * ((1 - o['bow']) * an * .5)[:, None]).as_matrix() @ q['neck']
        if not o.get('keep'): q['ra'], q['la'] = C @ q['ra'], C @ q['la']
    for s in 'rl': q[s + 'yaw'] = q[s + 'yaw'] - 2 * np.pi * np.round(np.median(q[s + 'yaw']) / 2 / np.pi)
    if o.get('both'):
        a, b = ('r', 'l') if o['both'] == 'R' else ('l', 'r'); W = q['waist']; loc = np.einsum('nji,njk->nik', W, q[a + 'a']); lo = MIR @ loc @ MIR; be = q[a + 'e']; n = int(round(o.get('lag', 0) * FPS)); ix = np.maximum(0, np.arange(len(T)) - n)
        q[b + 'a'] = W @ lo[ix]; q[b + 'e'] = be[ix] * (1.04 if n else 1)
    for s, m in (('r', 1), ('l', -1)):
        if o.get('open'): q[s + 'a'] = q['waist'] @ turn('Z', m * o['open'] * sm(T / o['go'] * 1.6)) @ turn('Y', m * o.get('close', 0) * sm(T / o['go'] * 1.6)) @ np.einsum('nji,njk->nik', q['waist'], q[s + 'a'])
        if o.get('shield'):  # hands before the face
            w = sm(T / .22) * (1 - sm((T - 1.) / .4)); goal = frame(np.tile(V(.32 * m, .35, .8), (len(T), 1)), np.tile(V(1, 0, -.25 * m), (len(T), 1)))
            loc = np.einsum('nji,njk->nik', q['waist'], q[s + 'a']); q[s + 'a'] = q['waist'] @ np.stack([Slerp([0, 1], Q.from_matrix([a, b]))(x).as_matrix() for a, b, x in zip(loc, goal, w)]); q[s + 'e'] = q[s + 'e'] * (1 - w) + 118 * w
    return T, q


def spring(x, freq=7.5, damp=.62, sub=8):  # a body has weight: it shoots a little past the goal and settles
    y, v, o = x[0].copy(), 0 * x[0], [x[0].copy()]; w = 2 * np.pi * freq; h = 1 / FPS / sub
    for i in range(1, len(x)):
        for n in range(sub): g = x[i - 1] + (x[i] - x[i - 1]) * (n + 1) / sub; v = v + (w * w * (g - y) - 2 * damp * w * v) * h; y = y + v * h
        o.append(y.copy())
    return np.array(o)


def keys(name, o):
    T = np.arange(0, o['stop'] + 1e-6, 1 / FPS); K = o['k']; t = [k[0] for k in K]; A = np.array([[*k[1:5], *k[5], *k[6], *k[7], *k[8]] for k in K], float); LAG = 2 * .62 / (2 * np.pi * 7.5)
    def ch(cols, lead): return spring(PchipInterpolator(t, A[:, cols])(np.clip(T + lead + LAG, 0, t[-1])))
    body, chest, arm, el, head, y = ch([0, 1], .05), ch([0, 1], .03), ch([4, 5, 7, 8], .015), ch([6, 9], 0), ch([2], .02), ch([3], .03)[:, 0]
    E = lambda x, yy, z=0: Q.from_euler('YXZ', np.stack([rad(yy), rad(x), rad(z) + 0 * rad(x)], -1)).as_matrix(); q = {}
    q['hip'] = E(-body[:, 0] * .35, body[:, 1] * .45); q['waist'] = E(-chest[:, 0], chest[:, 1]); q['neck'] = E(head[:, 0] - chest[:, 0] * .4, chest[:, 1] * .15)
    Z = lambda f, out: Q.from_euler('XZ', np.stack([rad(f), rad(out)], -1)).as_matrix()
    q['ra'], q['la'] = q['waist'] @ Z(arm[:, 0], arm[:, 1]), q['waist'] @ Z(arm[:, 2], -arm[:, 3]); q['re'], q['le'] = np.maximum(0, el[:, 0]), np.maximum(0, el[:, 1])
    # feet: where the legs of each key end; between the keys the foot stays or takes a step
    for s, m, c in (('r', 1, 10), ('l', -1, 13)):
        spot = []
        for k in A:
            H = E(np.array([-k[0] * .35]), np.array([k[1] * .45]))[0]; hipj = V(0, 1 + k[3] / LEG, 0) + H @ V(m * HALF, 0, 0); th = Q.from_euler('XZ', [rad(k[c]), rad(k[c + 1] * m)]).as_matrix(); kn = hipj + th @ V(0, -L1, 0); an = kn + th @ turn('X', -rad(k[c + 2])) @ V(0, -L2, 0); spot.append(an - V(m * HALF, 0, 0))
        spot = np.array(spot); lo_, hi_ = o.get('aloft', (2, len(K) - 3)); air = [o.get('free') and lo_ <= i <= hi_ or (spot[i][1] > .25) for i in range(len(K))]; spot[:, 1] = [p[1] if a else 0 for p, a in zip(spot, air)]
        F = np.zeros((len(T), 3)); pitch = np.zeros(len(T)); yaw = np.zeros(len(T))
        ya = [rad(k[1] * .3 - 9 * m * min(1, abs(k[3]))) for k in A]
        for n, x in enumerate(T + .03):
            i = min(max(0, np.searchsorted(t, x) - 1), len(t) - 2); u = np.clip((x - t[i]) / (t[i + 1] - t[i]), 0, 1); a, b = spot[i], spot[i + 1]; d = np.hypot(b[0] - a[0], b[2] - a[2]); up = air[i] or air[i + 1]
            w = u ** 2.2 if (air[i] and not air[i + 1]) else sm(u) if up else sm(u / .8); F[n] = a + (b - a) * w; yaw[n] = ya[i] + (ya[i + 1] - ya[i]) * w
            if not up and d > .06: F[n, 1] += min(.16, d * .35) * np.sin(np.pi * min(1, u / .8)); pitch[n] = -rad(26) * np.sin(np.pi * min(1, u / .8)) * (1 - u) * min(1, d / .4)
            if up: pitch[n] = -rad(34) * sm((F[n, 1] - .1) / .5) if o.get('free') else rad(14) * sm(F[n, 1] / .4)
        q[s + 'f'], q[s + 'pitch'], q[s + 'yaw'] = F, pitch, yaw
    q['pos'] = np.stack([0 * y, y / LEG, 0 * y], -1)
    # the hips follow the feet: the weight stays between them
    mid = (q['rf'] + q['lf']) / 2; q['pos'][:, 0] += .7 * mid[:, 0]; q['pos'][:, 2] += .7 * mid[:, 2] - .0
    return T, q


def finish(name, o, T, q):
    n = len(T); out = {}
    W = q['waist']; H = q['hip']; tr = lambda a, b: np.einsum('nji,njk->nik', a, b)
    # hands: they come after the forearm, and look forward with the palm where the pose wants it
    for s, m in (('r', 1), ('l', -1)):
        low = q[s + 'a'] @ turn('X', rad(q[s + 'e'])); dirs = -low[:, :, 1]; vel = np.gradient(dirs, axis=0) * FPS; lag = -np.einsum('nji,nj->ni', low, vel) * .055; lag = np.clip(lag, -.7, .7)
        r = Q.from_rotvec(np.stack([-lag[:, 2], 0 * lag[:, 0], lag[:, 0]], -1)).as_matrix()
        if o.get('palms'):
            g = np.array([[0, 0, m], [m, 0, 0], [0, 1, 0]], float); w = o['palms'] * .86 * sm((T - o['go'] + .12) / .14) * (1 - sm((T - T[-1] + .35) / .3)); sl = Slerp([0, 1], Q.from_matrix([np.eye(3), g])); r = np.stack([sl(x).as_matrix() for x in w]) @ r
        out[s + 'w'] = r
    # hips low enough that no leg is torn off
    for _ in range(3):
        for s, m in (('r', 1), ('l', -1)):
            j = q['pos'] + V(0, 1, 0) + (H @ V(m * HALF, 0, 0)); f = q[s + 'f'] + V(m * HALF, 0, 0); d = np.linalg.norm(j - f, axis=1); q['pos'][:, 1] -= np.maximum(0, d - .995) * 1.05
    loc = dict(hip=H, waist=tr(H, W), neck=tr(W, q['neck']), ra=tr(W, q['ra']), la=tr(W, q['la']), **out)
    g = o.get('gaze', .35); eye = np.stack([Slerp([0, 1], Q.from_matrix([a, np.eye(3)]))(g).as_matrix() for a in q['neck']]); v = Q.from_matrix(tr(W, eye)).as_rotvec(); m = np.linalg.norm(v, axis=1, keepdims=True)
    loc['neck'] = Q.from_rotvec(v * (.85 * np.tanh(m / .85) / np.maximum(m, 1e-6))).as_matrix()  # the eyes stay with the enemy, and no neck turns further than a neck can
    row = [q['pos']] + [Q.from_matrix(loc[k]).as_rotvec() for k in ('hip', 'waist', 'neck', 'ra', 'la', 'rw', 'lw')] + [np.stack([rad(q['re']), rad(q['le'])], -1)] + [np.concatenate([q[s + 'f'], q[s + 'yaw'][:, None], q[s + 'pitch'][:, None]], 1) for s in 'rl']
    return np.concatenate(row, 1)


ABC = ''.join(chr(c) for c in range(35, 127) if c not in (92, 96))  # 90 letters without quotes and backslash
def pack(M):
    v = np.clip(np.round(M * 700), -4040, 4040).astype(int) + 4045; return ''.join(ABC[x // 90] + ABC[x % 90] for x in v.ravel())


def ik(M):  # joints in space for the check and the sheet
    p = {}; H = Q.from_rotvec(M[:, 3:6]).as_matrix(); W = H @ Q.from_rotvec(M[:, 6:9]).as_matrix(); p['hip'] = M[:, :3] + V(0, 1, 0); p['neck'] = p['hip'] + W @ V(0, .95, 0); p['head'] = p['neck'] + W @ Q.from_rotvec(M[:, 9:12]).as_matrix() @ V(0, .45, 0)
    for s, m, a, w, e, f in (('r', 1, 12, 18, 24, 26), ('l', -1, 15, 21, 25, 31)):
        A = W @ Q.from_rotvec(M[:, a:a + 3]).as_matrix(); sh = p['hip'] + W @ V(.57 * m, .82, 0); el = sh + A @ V(0, -.42, 0); lo = A @ turn('X', M[:, e]); wr = el + lo @ V(0, -.42, 0); p[s + 'arm'] = [p['neck'], sh, el, wr, wr + lo @ Q.from_rotvec(M[:, w:w + 3]).as_matrix() @ V(0, -.2, 0)]
        j = p['hip'] + H @ V(HALF * m, 0, 0); ft = M[:, f:f + 3] + V(HALF * m, 0, 0); d = ft - j; L = np.clip(np.linalg.norm(d, axis=1), .1, .9999); c = np.clip((L1 ** 2 + L * L - L2 ** 2) / (2 * L1 * L), -1, 1); fr = turn('Y', M[:, f + 3]) @ V(0, 0, -1); u = unit(d); fr = unit(fr - (fr * u).sum(1)[:, None] * u); kn = j + u * (L1 * c)[:, None] + fr * (L1 * np.sqrt(1 - c * c))[:, None]
        toe = Q.from_euler('YX', np.stack([M[:, f + 3], M[:, f + 4]], -1)).as_matrix() @ V(0, 0, -.3); p[s + 'leg'] = [p['hip'], j, kn, ft, ft + toe]
    return p


def main(folder, sheet=None):
    data = {}
    for n, o in REAL.items():
        for turn_ in range(4 if n not in ('kick', 'duck', 'getup') else 1):  # turned until the hands really show at the enemy
            T, q = real(folder, n, o); M = finish(n, o, T, q); p = ik(M); g = int(round((o['go'] + (.03 if n == 'throw' else .12)) * FPS))
            d = (p['rarm'][4][g] - p['rarm'][1][g]) if not o.get('both') else (p['rarm'][4][g] + p['larm'][4][g]) / 2 - p['neck'][g]; o['deg'] -= (-1 if o.get('mirror') else 1) * np.degrees(np.arctan2(d[0], -d[2])) * (n not in ('kick', 'duck', 'getup'))
        data[n] = (o, o['w'][-1][0], M)
    for n, o in KEYS.items(): T, q = keys(n, o); data[n] = (o, o['stop'], finish(n, o, T, q))
    L = ['-- Made by tools/acting.py, do not edit. Body language, 30 pictures a second. Real recordings: ' + ', '.join(REAL) + '.', '-- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.', 'local R: { [string]: any } = {']
    for n, (o, stop, M) in sorted(data.items()):
        mood = ', '.join(f'{{ {t:g}, "{m}" }}' for t, m in o['mood']); L.append(f'\t{n} = {{ go = {o["go"]:g}, stop = {stop:g}, count = {len(M)}, free = {"true" if o.get("free") else "false"}, hands = {{ "{o["hands"][0]}", "{o["hands"][1]}" }}, mood = {{ {mood} }}, data = "{pack(M)}" }},')
    L += ['}', 'return R', '']; open(os.path.join(ROOT, 'src', 'MoveKit', 'Recorded.luau'), 'w').write('\n'.join(L)); print(len(data), 'poses', sum(map(len, L)) // 1000, 'KB')
    for n, (o, stop, M) in sorted(data.items()):  # measured: how far a standing foot slides, biggest step between two pictures
        sl = []
        for f in (26, 31):
            d = np.linalg.norm(np.diff(M[:, [f, f + 2]], axis=0), axis=1); down = (M[1:, f + 1] < .03) & (M[:-1, f + 1] < .03); sl.append(d[down].sum())
        print(f'{n:7s} hands down to {min(ik(M)[a][k][:, 1].min() for a in ("rarm", "larm") for k in (3, 4)):.2f}, slide of standing feet {sl[0]:.2f} {sl[1]:.2f} legs, hips {M[:, 1].min():.2f}..{M[:, 1].max():.2f}, forward {-M[:, 2].min():.2f}, biggest number {abs(M[:, 3:]).max():.2f}')
    if sheet:
        from PIL import Image, ImageDraw
        K = 14; im = Image.new('RGB', (K * 134, len(data) * 176), 'white'); d = ImageDraw.Draw(im)
        for r, (n, (o, stop, M)) in enumerate(data.items()):
            p = ik(M); y0 = r * 176 + 160; hi = 50 if n != 'float' else 30
            for k, i in enumerate(np.linspace(0, len(M) - 1, K).round().astype(int)):
                def s(v): v = v[i]; return (k * 134 + 60 - v[2] * hi + v[0] * hi * .5, y0 - v[1] * hi + v[0] * hi * .18 + v[2] * 0)
                d.line([(k * 134 + 5, y0), (k * 134 + 125, y0)], fill='#ddd')
                for key, col in (('larm', 'blue'), ('lleg', 'blue'), ('rleg', 'red'), ('rarm', 'red')): d.line([s(v) for v in p[key]], fill=col, width=4)
                d.line([s(p['hip']), s(p['neck']), s(p['head'])], fill='black', width=6); d.text((k * 134 + 4, r * 176 + 2), f'{i / FPS:.2f}' + (' GO' if abs(i / FPS - o['go']) < stop / K / 2 else ''), fill='black')
            d.text((4, r * 176 + 14), n, fill='green')
        im.save(sheet)


if __name__ == '__main__': main(*sys.argv[1:])
