"""Moves of the figures in the effect films, from recordings of real people (CMU motion capture database, mocap.cs.cmu.edu, NSF EIA-0196217).
  python3 tools/preview/bodies.py <folder with .bvh> <out folder> [sheet.png] [scene ...]     (recordings: skills/real-motion/tools/laden.sh)
Uses the retarget of roblox/move-kit/tools/acting.py. Writes <scene>.body.json: for 60 pictures a second the place and turn of all 16 blocks of each
figure, the hammer, and scarf points that swing by themselves; and src/VfxKit/ArtMoves.luau: the attacks as pose data for MoveKit's Acting (R15 and R6).
World: studs, x = towards the target, y = up, time 0 = start of the effect, PRE seconds before it."""
import json, os, sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Q, Slerp
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(KIT, '..', 'move-kit', 'tools'))
import acting as A
FPS, PRE, LEG = 60, .45, 1.75; A.FPS = FPS; V, turn, sm, rad, unit, frame = A.V, A.turn, A.sm, np.radians, A.unit, A.frame
GR = ('hip', 'waist', 'neck', 'ra', 'la'); PL = ('pos', 'rf', 'lf'); NU = ('re', 'le', 'ryaw', 'lyaw', 'rpitch', 'lpitch')
E = lambda x=0., y=0., z=0.: Q.from_euler('YXZ', np.stack(np.broadcast_arrays(rad(y), rad(x), rad(z)), -1)).as_matrix()
FOOT = {'r': V(A.HALF, 0, 0), 'l': V(-A.HALF, 0, 0)}


def place(q, xz=(0, 0), yaw=0.):  # puts a pose sequence somewhere on the floor (yaw 0 = looks along -Z); xz in legs
    q = dict(q); G = turn('Y', rad(yaw)); o = V(xz[0], 0, xz[1])
    for n in GR: q[n] = G @ q[n]
    q['pos'] = q['pos'] @ G.T + o
    for s in 'rl': q[s + 'f'] = (q[s + 'f'] + FOOT[s]) @ G.T + o - FOOT[s]; q[s + 'yaw'] = q[s + 'yaw'] + rad(yaw)
    return q


def at(q, t):  # value of a sequence (made with FPS pictures a second) at times t (its own clock), held at both ends
    n = len(q['pos']); x = np.clip(np.asarray(t, float) * FPS, 0, n - 1); i = np.minimum(x.astype(int), n - 2); k = x - i; o = {}
    for g in GR: o[g] = q[g][i] @ Q.from_rotvec(Q.from_matrix(q[g][i].transpose(0, 2, 1) @ q[g][i + 1]).as_rotvec() * k[:, None]).as_matrix()
    for p in PL: o[p] = q[p][i] * (1 - k)[:, None] + q[p][i + 1] * k[:, None]
    for u in NU: o[u] = q[u][i] * (1 - k) + q[u][i + 1] * k
    return o


def mix(a, b, w, wl=None, wr=None):  # from a to b; left and right foot may go at different moments, and they are lifted on the way
    o = {}; w = np.asarray(w, float); f = {'l': w if wl is None else wl, 'r': w if wr is None else wr}
    for g in GR: o[g] = a[g] @ Q.from_rotvec(Q.from_matrix(a[g].transpose(0, 2, 1) @ b[g]).as_rotvec() * w[:, None]).as_matrix()
    o['pos'] = a['pos'] * (1 - w)[:, None] + b['pos'] * w[:, None]
    for u in ('re', 'le'): o[u] = a[u] * (1 - w) + b[u] * w
    for s in 'rl':
        k = f[s]; d = np.linalg.norm((b[s + 'f'] - a[s + 'f'])[:, [0, 2]], axis=1); o[s + 'f'] = a[s + 'f'] * (1 - k)[:, None] + b[s + 'f'] * k[:, None]; o[s + 'f'][:, 1] += np.minimum(.16, d * .35) * np.sin(np.pi * k)
        dy = (b[s + 'yaw'] - a[s + 'yaw'] + np.pi) % (2 * np.pi) - np.pi; o[s + 'yaw'] = a[s + 'yaw'] + dy * k; o[s + 'pitch'] = a[s + 'pitch'] * (1 - k) + b[s + 'pitch'] * k
    return o


def leg(H, j, ft, yaw):  # two bones from the hip joint to the ankle, knee to the front
    d = ft - j; L = np.clip(np.linalg.norm(d, axis=1), .1, .9999); c = np.clip((A.L1 ** 2 + L * L - A.L2 ** 2) / (2 * A.L1 * L), -1, 1); u = unit(d)
    fr = unit(turn('Y', yaw) @ V(0, 0, -1) * .55 + H @ V(0, 0, -1) * .45); fr = unit(fr - (fr * u).sum(1)[:, None] * u); kn = j + u * (A.L1 * c)[:, None] + fr * (A.L1 * np.sqrt(1 - c * c))[:, None]; return kn, fr


SH, UP, LO = V(1.0, 1.72, 0), .92, .86            # studs: shoulder joint seen from the hips (right side), upper arm, forearm to the wrist
def reach(sh, goal, W, m, el=None):               # arm to a goal: turn of the upper arm and bend; the elbow hangs outward and down like a real one
    d = goal - sh; L = np.clip(np.linalg.norm(d, axis=1), .35, UP + LO - .004); u = unit(d); c = np.clip((UP * UP + L * L - LO * LO) / (2 * UP * L), -1, 1)
    h = np.einsum('nij,j->ni', W, V(.55 * m, -.8, .35)) if el is None else el; h = unit(h - (h * u).sum(1)[:, None] * u); e = sh + u * (UP * c)[:, None] + h * (UP * np.sqrt(1 - c * c))[:, None]
    up, low = unit(e - sh), unit(sh + u * L[:, None] - e); ax = unit(np.cross(up, low) + 1e-6 * W[:, :, 0]); return frame(-up, ax), np.degrees(np.arccos(np.clip((up * low).sum(1), -1, 1)))


def blocks(q, rig=None):                          # world frames of all blocks in studs. rig(t, sh, W, m) may give goals for the hands
    H, W = q['hip'], q['waist']; n = len(H); P = {}; hipc = (q['pos'] + V(0, 1, 0)) * LEG + V(0, .25, 0)
    for _ in range(3):  # no leg is torn off
        for s in 'rl':
            j = (hipc - V(0, .25, 0)) / LEG + H @ FOOT[s]; f = q[s + 'f'] + FOOT[s]; d = np.linalg.norm(j - f, axis=1); hipc[:, 1] -= np.maximum(0, d - .992) * 1.05 * LEG
    w0 = hipc + H @ V(0, .4, 0); P['hip'] = hipc, H; P['chest'] = w0, W; neck = w0 + W @ V(0, 1.6, 0); P['head'] = neck, q['neck']
    for s, m in (('r', 1), ('l', -1)):
        sh = w0 + W @ (SH * V(m, 1, 1) - V(0, .4, 0)); a, e = q[s + 'a'], q[s + 'e']
        if rig and rig.get(s) is not None:
            g, k = rig[s]; a2, e2 = reach(sh, g, W, m, rig.get(s + 'el')); k = np.asarray(k); a = a @ Q.from_rotvec(Q.from_matrix(a.transpose(0, 2, 1) @ a2).as_rotvec() * k[:, None]).as_matrix(); e = e * (1 - k) + e2 * k
        el = sh + a @ V(0, -UP, 0); fo = a @ turn('X', rad(e)); wr = el + fo @ V(0, -LO, 0)
        low = -fo[:, :, 1]; vel = np.gradient(low, axis=0) * FPS; lag = np.clip(-np.einsum('nji,nj->ni', fo, vel) * .04, -.6, .6); hand = fo @ Q.from_rotvec(np.stack([-lag[:, 2], 0 * lag[:, 0], lag[:, 0]], -1)).as_matrix()
        if rig and rig.get(s + 'h') is not None: hh, k = rig[s + 'h']; hand = hand @ Q.from_rotvec(Q.from_matrix(hand.transpose(0, 2, 1) @ hh).as_rotvec() * np.asarray(k)[:, None]).as_matrix()
        P[s + 'ua'], P[s + 'fa'], P[s + 'h'] = (sh, a), (el, fo), (wr, hand)
        j = hipc + H @ (FOOT[s] * LEG); ft = (q[s + 'f'] + FOOT[s]) * LEG + V(0, .25, 0); kn, fr = leg(H, (j - V(0, .25, 0)) / LEG, (ft - V(0, .25, 0)) / LEG, q[s + 'yaw']); kn = kn * LEG + V(0, .25, 0); x = np.cross(fr, unit(kn - j)) * -1
        x = unit(np.cross(unit(j - kn), -fr)); P[s + 'th'] = j, frame(unit(j - kn), x); P[s + 'sk'] = kn, frame(unit(kn - ft), x); P[s + 'ft'] = ft, Q.from_euler('YX', np.stack([q[s + 'yaw'], q[s + 'pitch']], -1)).as_matrix()
    return P


def lay(P, tip, piv, move):  # the whole body as one piece: tips round a point (degrees, over its side axis) and flies
    R = tip; return {k: (np.einsum("nij,nj->ni", R, p - piv) + piv + move, R @ r) for k, (p, r) in P.items()}


def scarf(P, wind, n=9, seg=.34, side=.28, drag=2.6):  # chain of points that hangs on the back of the neck: weight, air, never through the back or the floor
    p, r = P['chest']; T = len(p); out = []
    for s in (-1, 1):
        root = p + np.einsum('nij,j->ni', r, V(side * s, 1.55, .56)); back = r[:, :, 2]; x = np.stack([root[0] + back[0] * .25 * k * seg + V(0, -seg * k, 0) for k in range(n)]); v = 0 * x; fr = []
        for i in [0] * 40 + list(range(T)):   # it has been hanging there for a while when the film starts
            for h in range(4):
                dt = 1 / FPS / 4; w = wind(i / FPS - PRE, x) + V(.5 * np.sin(i * .11 + s), .2 * np.sin(i * .17 + s), .8 * np.sin(i * .13 + 2 * s)); v += (V(0, -30, 0) + drag * (w - v)) * dt; y = x + v * dt; y[0] = root[i]
                for _ in range(8):
                    for k in range(1, n): d = y[k] - y[k - 1]; L = np.linalg.norm(d) + 1e-9; c = d * (1 - seg / L); y[k] -= c if k == 1 else c * .5; y[k - 1] += 0 if k == 1 else c * .5
                    loc = (y - p[i]) @ r[i]; inn = (abs(loc[:, 0]) < 1.1) & (loc[:, 1] > -2) & (loc[:, 1] < 1.5) & (loc[:, 2] < .6) & (loc[:, 2] > -2.2); y += np.where(inn, .6 - loc[:, 2], 0)[:, None] * back[i]; y[:, 1] = np.maximum(y[:, 1], .07); y[0] = root[i]
                v = (y - x) / dt; x = y
            fr.append(x.copy())
        out.append(np.array(fr[40:]))
    return out


# ---- the pieces of recordings and the poses set by hand
def rec(folder, f, w, aim='Chest', go=None, **o):  # w = [(time in the film, time in the recording)]
    t0 = w[0][0]; o = dict(f=f, w=[(a - t0, b) for a, b in w], go=PRE if go is None else go - t0, aim=aim, deg=o.pop('deg', 0), stride=o.pop('stride', .8), hands=('open', 'open'), mood=[], **o); T, q = A.real(folder, f, o); return q, t0
Z4 = ((0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2))
def pose(k, free=False, aloft=None):  # keys: time, lean, turn, nod, height in studs, right arm, left arm, right leg, left leg = (front, out, bend)
    t0 = k[0][0]; o = dict(k=[(x[0] - t0, *x[1:]) for x in k], stop=k[-1][0] - t0, free=free); o.update(aloft=aloft) if aloft else None; T, q = A.keys('x', o); return q, t0
def idle(t0, t1, seed=0., stance=6): return pose([(t0 + i * .7, 1.5 + 1.2 * (i % 2), 6 * np.sin(i + seed), 0, -.05 - .04 * (i % 2), (4 + 3 * (i % 2), 9, 16), (2 - 3 * (i % 2), 9, 18), (stance, 4, 8), (-stance, 4, 6)) for i in range(int((t1 - t0) / .7) + 2)])
at2 = lambda s, T: at(s[0], T - s[1])
def look(q, yaw, k): g = turn('Y', rad(np.broadcast_to(yaw, (len(q['pos']),)))); q['neck'] = q['neck'] @ Q.from_rotvec(Q.from_matrix(q['neck'].transpose(0, 2, 1) @ g).as_rotvec() * np.broadcast_to(k, (len(g),))[:, None]).as_matrix(); return q
curve = lambda T, *k: PchipInterpolator([a[0] for a in k], np.array([a[1] for a in k], float))(np.clip(T, k[0][0], k[-1][0]))
ease = lambda T, a, b: sm((T - a) / (b - a))
RX, LX = -90, 90     # attacker looks along +x, target along -x


def fling(P0, T, t0, far, up, land, spin=0., side=0.):  # thrown on the back: fold, tip over, touch the floor, bounce once, slide, lie
    u = np.clip((T - t0) / (land - t0), 0, 1); s = np.clip(T - land, 0, None); hip = P0['hip'][0]; tip = -curve(T, (t0, 0), (t0 + .10, -12), (t0 + .7 * (land - t0), 72), (land, 92), (land + .12, 80), (land + .3, 90), (land + 1, 88))
    y0 = hip[:, 1]; y = (y0 * (1 - u) + .72 * u) + 4 * up * u * (1 - u) + .55 * np.maximum(0, np.sin(np.pi * np.clip(s / .24, 0, 1))) * (s < .24); x = far * u + 1.5 * (1 - np.exp(-s * 5)); on = (T >= t0)
    R = Q.from_euler('YZ', np.stack([rad(spin) * u, rad(tip)], -1)).as_matrix(); move = np.stack([x, y - y0, side * u + 0 * x], -1) * on[:, None]; return lay(P0, R, hip, move)
FALL = lambda t0, land: pose([(t0 - .3, 4, 0, 0, 0, (10, 12, 30), (10, 12, 30), (4, 4, 8), (-4, 4, 8)), (t0, 4, 0, 0, 0, (10, 12, 30), (10, 12, 30), (4, 4, 8), (-4, 4, 8)), (t0 + .10, 42, 8, 24, 0, (84, 14, 20), (76, 18, 26), (64, 6, 24), (52, 8, 30)), (t0 + .30, -16, -8, -26, 0, (40, 84, 30), (92, 60, 24), (34, 14, 50), (8, 10, 34)), (land - .04, -8, 6, 22, 0, (20, 96, 26), (30, 104, 34), (58, 12, 62), (30, 14, 40)),
    (land + .12, 6, 0, 18, 0, (34, 70, 44), (26, 78, 40), (40, 12, 60), (24, 14, 36)), (land + .4, -3, 0, -6, 0, (4, 84, 24), (-2, 76, 20), (30, 10, 58), (6, 12, 14)), (land + 1.6, -2, 3, -4, 0, (2, 80, 22), (0, 72, 24), (26, 10, 52), (4, 12, 12))], free=True, aloft=(0, 99))


def grow(F):  # crouch, both palms on the floor, then pull the plants up with the arms. The target is caught, lifted, falls on one knee
    T = np.arange(-PRE, 4.35, 1 / FPS); a = rec(F, '02_06', [(-PRE, 3.25), (-.12, 3.78), (.0, 3.95), (.34, 4.18), (.62, 4.55), (.95, 5.0), (1.3, 5.2), (2.3, 5.48), (2.9, 5.7), (3.5, 5.78)], go=1.3, bow=.85, both='R', even=.8, lag=.05, open=.16, stride=.7); q = at2(a, T)
    i = at2(idle(-PRE, 4.6), T); q = mix(q, i, ease(T, 2.5, 3.1)); q = look(place(q, yaw=RX), RX, .55); n = len(T); down = ease(T, -.2, -.02) * (1 - ease(T, .26, .5)); hx = blocks(q)['hip'][0]
    goal = lambda z: hx * V(1, 0, 0) + V(2.0, .34, z); rig = dict(r=(goal(.62), down), l=(goal(-.62), down)); flat = np.tile(frame(V(-1., .05, 0)[None], V(0, 0, 1.)[None]), (n, 1, 1)); rig.update(rh=(flat, down), lh=(flat, down)); me = blocks(q, rig)
    s = lambda t, k: (t, 3 + 5 * np.sin(k * 2.3), 13 * np.sin(k * 1.7), -8 + 12 * np.sin(k), 0, (6, -5, 34 + 10 * np.sin(k * 3)), (4, -5, 38 + 9 * np.sin(k * 2.6 + 1)), (8 + 12 * np.sin(k * 2.1), 1, 14 + 12 * np.cos(k)), (-4 - 12 * np.sin(k * 2.1 + .6), 1, 20 - 12 * np.cos(k)))
    held = pose([(-PRE, 2, 0, 0, 0, *Z4), (.12, 3, 0, 0, 0, (4, 9, 16), (2, 9, 18), (6, 4, 8), (-6, 4, 6)), (.36, 20, 12, 22, -.35, (34, 40, 40), (28, 46, 44), (22, 8, 40), (-10, 8, 26)), (.56, -8, -12, 10, -.1, (60, 34, 70), (72, 24, 60), (8, 5, 16), (-8, 5, 20)), (.8, -10, 6, -14, 0, (10, 2, 40), (8, 2, 44), (6, 1, 12), (-6, 1, 18))] + [s(.98 + .19 * j, j * 1.1) for j in range(9)] + [(2.75, 12, 0, 26, 0, (4, 4, 26), (4, 4, 24), (4, 3, 10), (-2, 3, 16)), (2.95, 16, 0, 24, 0, (14, 16, 24), (12, 18, 24), (12, 5, 24), (0, 5, 26))], free=True, aloft=(4, 99))
    stand = at2(held, T); kn = at2(pose([(2.7, 4, 0, 10, 0, (8, 14, 20), (8, 14, 20), (10, 4, 20), (0, 4, 20)), (3.04, 26, 6, 24, -1.12, (52, 10, 30), (10, 24, 40), (72, 5, 92), (-18, 5, 84)), (3.4, 32, 8, 26, -1.2, (58, 8, 34), (8, 22, 44), (74, 5, 96), (-20, 5, 86)), (4.6, 26, 6, 20, -1.12, (54, 8, 36), (8, 22, 44), (73, 5, 94), (-19, 5, 85))]), T)
    v = place(mix(stand, kn, ease(T, 2.72, 3.0)), yaw=LX); lift = 1.35 * curve(T, (.55, 0), (1.05, 1), (1.6, .9), (2.2, 1), (2.62, .97), (2.96, 0)); tilt = 5 * np.sin(T * 3.1) * ease(T, .9, 1.2) * (1 - ease(T, 2.5, 2.8)); you = lay(blocks(v), E(0, 0, tilt), blocks(v)['hip'][0], np.stack([8.8 + 0 * T, lift, 0 * T], -1))
    return T, dict(hero=me, foe=you), dict(hero=q), dict(name='grow', q=a[0], go=.45, stop=2.9, t0=a[1], cut=(-PRE, 2.45), hands=('open', 'open'))


def forge(F):  # both hands on a long hammer: over the head, a short stop, down with the whole body
    T = np.arange(-PRE, 4.2, 1 / FPS); a = rec(F, '79_01', [(-PRE, .34), (-.12, .80), (.10, .94), (.20, .98), (.30, 1.10), (.40, 1.2), (1.0, 1.36), (1.7, 1.5), (2.2, 1.7)], bow=1.12, even=.55, stride=.6); q = at2(a, T); i = at2(idle(-PRE, 4.6, 1), T)
    q = mix(q, i, ease(T, 1.75, 2.35)); q['pos'] = q['pos'] + np.outer(curve(T, (-PRE, -.05), (-.05, .02), (.12, .03), (.31, -.34), (.5, -.38), (1.5, -.32), (2.1, 0)), V(0, 1, 0)); up = curve(T, (-.1, 0), (.08, 1), (.16, 1), (.27, 0))  # heels lift at the top
    q = look(place(q, yaw=RX), RX, .5)
    for s_ in 'rl': q[s_ + 'pitch'] = q[s_ + 'pitch'] - .3 * up
    q['pos'][:, 1] += .1 * up; x0 = blocks(q)['hip'][0][:, 0]
    gx = curve(T, (-PRE, 1.05), (-.12, .75), (.10, .35), (.19, .75), (.30, 1.75), (1.4, 1.7), (1.9, 1.1), (2.4, 1.0)); gy = curve(T, (-PRE, 2.7), (-.12, 4.7), (.10, 5.25), (.19, 5.1), (.30, 1.52), (.36, 1.46), (1.4, 1.5), (1.9, 2.8), (2.4, 2.75)); an = curve(T, (-PRE, 52), (-.12, -28), (.10, -72), (.17, -58), (.24, 40), (.30, 107), (.35, 103), (.42, 106), (1.4, 106), (1.9, 62), (2.4, 55), (4.2, 57))
    d = np.stack([np.sin(rad(an)), np.cos(rad(an)), 0 * an], -1); g = np.stack([gx + x0 * .4, gy, .12 + 0 * gx], -1); tw = .05 + 0 * T; n = len(T); w = 1 - ease(T, 1.7, 2.1) * .0
    out = np.tile(V(-.1, -.6, .9), (n, 1)); ou2 = out * V(1, 1, -1); f = np.stack([d, np.cross(np.tile(V(0, 0, 1.), (n, 1)), d), np.tile(V(0, 0, 1.), (n, 1))], -1)
    me = blocks(q, dict(r=(g + d * .55, w), l=(g - d * .5, w), rel=out, lel=ou2)); L = 3.0; head = g + d * L; ham = g + d * (L / 2 - .55), np.stack([np.cross(d, V(0, 0, 1.)), d, np.tile(V(0, 0, 1.), (n, 1))], -1); hd = head, ham[1]
    k = rec(F, '139_09', [(.36, 1.45), (.56, 1.95), (.78, 2.25), (1.4, 2.75), (2.5, 3.2), (3.1, 3.7), (3.6, 4.35)], bow=.8, shield=1, stride=.8); v = at2(k, T); j = at2(idle(-PRE, 4.8, 2), T); bk = at2(pose([(.2, 2, 0, 0, 0, (4, 9, 16), (2, 9, 18), (6, 4, 8), (-6, 4, 6)), (.46, -14, 10, -12, -.2, (70, 40, 50), (60, 46, 60), (-16, 8, 14), (20, 8, 40)), (.8, 6, 6, 0, -.4, (80, 20, 80), (70, 26, 90), (10, 8, 40), (-12, 8, 34))]), T)
    v = mix(mix(j, bk, ease(T, .24, .42)), v, ease(T, .5, .72)); v = place(mix(v, j, ease(T, 3.2, 3.9)), yaw=LX); b = blocks(v); you = lay(b, E(0, 0, 0 * T), b['hip'][0], np.stack([9.2 + 2.7 * ease(T, .36, .78), .55 * np.sin(np.pi * np.clip((T - .36) / .36, 0, 1)), 0 * T], -1))
    return T, dict(hero=me, foe=you, haft=dict(haft=ham, hhead=hd)), dict(hero=q), dict(name='forge', q=a[0], go=.75, stop=2.6, t0=a[1], cut=(-PRE, 2.15), hands=('fist', 'fist'))


CLAPS = (.22, .82, 1.62)
def sound(F):  # three claps, each with more of the body; the last one with a jump into a wide stand
    T = np.arange(-PRE, 4.0, 1 / FPS); c = CLAPS; op = lambda t, l, h, s=1.: (t, -10 * s, 0, 10 * s, h, (52, 62 * s, 34), (52, 62 * s, 34), (8, 6 + 5 * s, 14), (-6, 6 + 5 * s, 14)); cl = lambda t, s, h: (t, 14 * s, 0, -6, h, (82, -13, 24), (82, -13, 24), (16, 7 + 6 * s, 30 * s), (-14, 7 + 6 * s, 26 * s))
    K = [(-PRE, 2, 0, 0, 0, (4, 9, 16), (2, 9, 18), (6, 4, 8), (-6, 4, 6)), op(c[0] - .16, 0, .02, .8), cl(c[0], .7, -.24), (c[0] + .14, 10, 0, 0, -.2, (66, 14, 42), (66, 14, 42), (14, 11, 22), (-12, 11, 20)), op(c[1] - .17, 0, .04, 1), cl(c[1], .95, -.4), (c[1] + .16, 12, 0, 0, -.34, (64, 18, 48), (64, 18, 48), (16, 12, 30), (-14, 12, 28)),
        (c[2] - .42, 26, 0, 8, -.85, (-20, 40, 40), (-20, 40, 40), (34, 12, 70), (26, 12, 66)), (c[2] - .17, -22, 0, 18, 1.15, (96, 78, 24), (96, 78, 24), (10, 12, 46), (-16, 12, 60)), (c[2], 26, 0, -10, -.9, (80, -13, 16), (80, -13, 16), (30, 22, 66), (-10, 22, 58)), (c[2] + .12, 24, 0, -14, -.86, (84, 0, 14), (84, 0, 14), (30, 22, 64), (-10, 22, 56)), (c[2] + .5, 14, 0, -4, -.66, (66, 34, 22), (66, 34, 22), (24, 21, 52), (-8, 21, 46)), (c[2] + 1.1, 6, 0, 0, -.3, (22, 22, 24), (22, 22, 24), (14, 14, 28), (-6, 14, 24)), (c[2] + 1.6, 2, 0, 0, -.04, (4, 9, 16), (2, 9, 18), (6, 5, 8), (-6, 5, 6)), (4.4, 2, 0, 0, -.04, (4, 9, 16), (2, 9, 18), (6, 5, 8), (-6, 5, 6))]
    a = pose(K, aloft=(8, 8)); q = at2(a, T); air = 1.0 * np.maximum(0, np.sin(np.pi * np.clip((T - c[2] + .33) / .33, 0, 1))); me = blocks(place(q, yaw=RX))
    # the palms meet: both hands go to one point in front of the chest
    ch, W = me['chest']; m = ch + np.einsum('nij,j->ni', W, V(0, 1.25, -1.72)); on = sum(np.maximum(0, 1 - np.abs(T - x) / .10) for x in c); on = np.clip(on * 1.35, 0, 1); side = W[:, :, 0] * .26; me = blocks(place(q, yaw=RX), dict(r=(m + side, on), l=(m - side, on)))
    hit = c[2] + .10; ears = lambda t, s, h: (t, 16 * s, 8 * np.sin(t * 9), 20 * s, h, (118, 30, 132), (118, 30, 132), (14, 7, 30), (-10, 7, 30))
    v = at2(pose([(-PRE, 2, 0, 0, 0, (4, 9, 16), (2, 9, 18), (6, 4, 8), (-6, 4, 6)), (c[0] + .08, 2, 0, 0, 0, (4, 9, 16), (2, 9, 18), (6, 4, 8), (-6, 4, 6)), (c[0] + .24, -12, 14, -8, -.1, (40, 36, 60), (30, 40, 70), (-10, 5, 10), (16, 5, 28)), (c[0] + .5, 4, 4, 4, -.1, (30, 24, 60), (26, 24, 66), (4, 5, 14), (-4, 5, 14)), ears(c[1] + .28, .8, -.3), ears(c[1] + .5, 1.2, -.55), ears(c[1] + .74, 1.35, -.62), ears(hit + .1, 1.35, -.62), ears(hit + .5, 1.3, -.6)]), T)
    sh = 2.4 * ease(T, c[1] + .1, c[1] + .4) * (T < hit); v['waist'] = v['waist'] @ E(sh * np.sin(T * 71), sh * .7 * np.sin(T * 83 + 1)); v['neck'] = v['neck'] @ E(sh * 1.4 * np.sin(T * 78 + 2), sh * 1.4 * np.sin(T * 66)); land = hit + .62
    f = at2(FALL(hit, land), T); b = blocks(place(mix(v, f, ease(T, hit - .02, hit + .1)), yaw=LX)); b = {k_: (p + V(8.6, 0, 0), r) for k_, (p, r) in b.items()}; you = fling(b, T, hit, 5.2, 1.5, land)
    return T, dict(hero=me, foe=you), dict(hero=q), dict(name='sound', q=a[0], go=c[2] + PRE, stop=c[2] + PRE + 1.6, t0=a[1], cut=(-PRE, c[2] + 1.55), hands=('open', 'open'))


STOP, GO, PUNCH = .02, 3.02, (1.70, 1.89, 2.09)
def still(F):  # the hand says stop, everything stands, two calm steps, three blows, a snap of the fingers, everything goes on
    T = np.arange(-PRE, 4.9, 1 / FPS); a = rec(F, '14_24', [(-PRE, .50), (-.12, .84), (.0, 1.04), (.10, 1.14), (.5, 1.3), (.8, 1.42)], aim='LeftHand', go=.10, stride=.6, keep=1, bow=.6, palms=1); w = rec(F, '02_01', [(.45, .30), (1.55, 1.52), (1.8, 1.8)], stride=1.); p = rec(F, '14_02', [(1.38, 20.68), (1.70, 20.99), (1.89, 21.18), (2.09, 21.385), (2.22, 21.50), (2.5, 21.75), (2.8, 22.0)], aim='RightHand', go=1.70, stride=.55, bow=.8)
    q0 = place(at2(a, T), yaw=RX); wl = place(at2(w, T), yaw=RX); adv = (wl['pos'][-1] - wl['pos'][0])[0]; end = float(at2(w, np.array([1.5]))['pos'][0, 2] * -1); z = 1.05 / LEG
    sl = ease(T, .5, 1.5) * z; wl['pos'][:, 2] += sl
    for s_ in 'rl': wl[s_ + 'f'][:, 2] += sl
    pu = place(at2(p, T), (end, z), RX); i = place(at2(idle(-PRE, 5.2, .4, 9), T), (end, z), RX); q = mix(q0, wl, ease(T, .42, .66), ease(T, .40, .62), ease(T, .48, .70)); q = mix(q, pu, ease(T, 1.34, 1.6), ease(T, 1.30, 1.5), ease(T, 1.42, 1.62)); q = mix(q, i, ease(T, 2.2, 2.6), ease(T, 2.24, 2.5), ease(T, 2.36, 2.62))
    q = look(q, RX, .6); b = blocks(q); ch, W = b['chest']; s = ease(T, 2.58, 2.84) * (1 - ease(T, 3.5, 3.95)); fl = curve(T, (2.84, 0), (2.96, .10), (GO, -.22), (3.12, -.12), (3.4, -.1)); goal = ch + np.einsum("nij,nj->ni", W, np.stack([.95 + 0 * T, 1.42 + fl, -1.46 - .1 * fl], -1)); me = blocks(q, dict(r=(goal, s)))
    kk = rec(F, '90_05', [(-PRE, 1.80), (STOP - .02, 2.262), (.10, 2.28)], aim='RightFoot', go=0., stride=1., deg=0); v = at2(kk, np.minimum(T, .04)); R0 = turn('Y', 0 * T); ex_ = ease(T, -.30, STOP)  # the recorded leg is stretched to a clear kick, the other one is tucked in
    for s_, goal in (('r', V(.02, .98, -.90)), ('l', V(0, .56, .26))): v[s_ + 'f'] = v[s_ + 'f'] * (1 - ex_)[:, None] + (v['pos'] + goal) * ex_[:, None]
    v['rpitch'] = v['rpitch'] * (1 - ex_) + 1.25 * ex_; v['lpitch'] = v['lpitch'] * (1 - ex_) - .7 * ex_; land = GO + .74
    f = at2(FALL(GO, land), T); vq = place(mix(v, f, ease(T, GO, GO + .12)), yaw=LX); vq['pos'][:, 0] -= vq['pos'][int((PRE + .1) * FPS), 0]; X = 6.3
    for s_ in 'rl': vq[s_ + 'f'][:, 0] -= place(v, yaw=LX)['pos'][int((PRE + .1) * FPS), 0]
    b = blocks(vq); b = {k_: (p_ + V(X, 0, 1.35), r) for k_, (p_, r) in b.items()}; you = fling(b, T, GO, 7.4, 1.4, land, 24)
    return T, dict(hero=me, foe=you), dict(hero=q), dict(name='halt', q=a[0], go=.55, stop=1.25, t0=a[1], cut=(-PRE, .8), hands=('open', 'open'))


SCENES = dict(grow=grow, forge=forge, sound=sound, still=still)
def check(name, T, who):  # numbers for every figure: sliding of planted feet, parts under the floor, elbow above the shoulder with a low hand, jumps
    for n, P in who.items():
        if 'chest' not in P: continue
        o = []
        for s in 'rl':
            p = P[s + 'ft'][0]; dn = (p[1:, 1] < .30) & (p[:-1, 1] < .30); d = np.linalg.norm(np.diff(p, axis=0)[:, [0, 2]], axis=1) * dn; o.append(f'{s} slides {d.sum():.2f} (max {d.max() * FPS:.1f}/s at {T[d.argmax()]:.2f})')
            hi = (P[s + 'fa'][0][:, 1] > P[s + 'ua'][0][:, 1] + .1) & (P[s + 'h'][0][:, 1] < P[s + 'ua'][0][:, 1] - .2); hi.any() and o.append(f'ELBOW {s} at {T[hi][0]:.2f}..{T[hi][-1]:.2f}')
        low = min((float((p - 0)[:, 1].min()), k) for k, (p, r) in P.items()); j = max((float(np.abs(np.diff(p, n=2, axis=0)).max()), k, float(T[np.abs(np.diff(p, n=2, axis=0)).max(1).argmax()])) for k, (p, r) in P.items()); print(f'{name}/{n}:', '; '.join(o), f'| lowest joint {low[1]} {low[0]:.2f} | biggest jerk {j[1]} {j[0]:.2f} at {j[2]:.2f}')


BONES = [('hip', 'chest'), ('chest', 'head'), ('rua', 'rfa'), ('rfa', 'rh'), ('lua', 'lfa'), ('lfa', 'lh'), ('hip', 'rth'), ('rth', 'rsk'), ('rsk', 'rft'), ('hip', 'lth'), ('lth', 'lsk'), ('lsk', 'lft'), ('chest', 'rua'), ('chest', 'lua')]
WIND = {'grow': lambda t, x: V(-1, .3, 0), 'forge': lambda t, x: V(-9 * np.exp(-max(0, t - .3) * 3) * (t > .3) - 1, 2 * (.3 < t < .8), .5), 'sound': lambda t, x: V(-1.5, 0, .5) + sum(V(-16, 3, 0) * np.exp(-(t - c) * 9) * (t > c) for c in CLAPS), 'still': lambda t, x: V(-2, 0, .5)}
HEAD = ('ArtMoves', 'bodies.py', 'Wonders.luau', 'grow, forge, halt = recordings of real people, sound = set by hand.')
def main(folder, out, sheet=None, *names, scenes=None, winds=None, head=HEAD):
    lua = []; W = []; scenes = scenes or SCENES; winds = winds or WIND
    for name in names or scenes:
        T, who, _, ex = scenes[name](folder); check(name, T, who); r = lambda a: np.round(a, 4).tolist(); js = {'t0': -PRE, 'fps': FPS, 'n': len(T), 'who': {}}
        for n, P in who.items(): js['who'][n] = {k: r(np.concatenate([p, Q.from_matrix(R).as_quat()], 1)) for k, (p, R) in P.items()}
        js['scarf'] = [r(x) for x in scarf(who['hero'], winds[name])]; os.makedirs(out, exist_ok=True); json.dump(js, open(f'{out}/{name}.body.json', 'w'), separators=(',', ':'))
        o = dict(go=ex['go'], hands=ex['hands'], gaze=.5); c = ex['cut']; tt = np.arange(c[0], c[1], 1 / FPS); q = at(ex['q'], tt - ex['t0']); M = A.finish(ex['name'], o, tt - tt[0], q)[::2]; stop = (len(M) - 1) / 30; lua.append((ex['name'], ex['go'], stop, M, ex['hands']))
        if sheet:
            from PIL import Image, ImageDraw
            K = 18; im = Image.new('RGB', (K * 122, 165 * sum('chest' in v for v in who.values())), 'white'); d = ImageDraw.Draw(im)
            for row, (n, P) in enumerate((k, v) for k, v in who.items() if 'chest' in v):
                for k, i in enumerate(np.linspace(int(.25 * FPS), len(T) - 1, K).round().astype(int)):
                    hx = P['hip'][0][i, 0]; s = lambda v: (k * 122 + 61 + (v[0] - hx) * 17 + v[2] * 5, row * 165 + 150 - v[1] * 17 + v[2] * 4); d.line([(k * 122 + 4, row * 165 + 150), (k * 122 + 118, row * 165 + 150)], fill='#ccc'); d.text((k * 122 + 3, row * 165 + 2), f'{T[i]:.2f}', fill='black')
                    for a, b in BONES: d.line([s(P[a][0][i]), s(P[b][0][i])], fill='red' if b[0] == 'r' else 'blue' if b[0] == 'l' else 'black', width=4)
                    for h in ('rh', 'lh', 'rft', 'lft'): e = P[h][0][i] + P[h][1][i] @ (V(0, -.3, 0) if h[1] == 'h' else V(0, -.1, -.6)); d.line([s(P[h][0][i]), s(e)], fill='red' if h[0] == 'r' else 'blue', width=4)
                    e = P['head'][0][i] + P['head'][1][i] @ V(0, 1, 0); d.line([s(P['head'][0][i]), s(e)], fill='black', width=9)
                    if 'sword' in who and n == 'hero': g = who['sword']['blade']; L_ = 3.2 * (who['sword']['out'][0][i, 0] if 'out' in who['sword'] else 1); tp = g[0][i] + g[1][i][:, 1] * L_; d.line([s(g[0][i] - g[1][i][:, 1] * .7), s(tp)], fill='#a60', width=4); d.line([s(tp), s(tp + g[1][i][:, 0] * .5)], fill='#0a0', width=2)
                    if 'haft' in who and n == 'hero': g = who['haft']; d.line([s(g['haft'][0][i] - g['haft'][1][i][:, 1] * 2), s(g['hhead'][0][i])], fill='#a60', width=3); e = g['hhead'][1][i][:, 0] * .8; d.line([s(g['hhead'][0][i] - e), s(g['hhead'][0][i] + e)], fill='#a60', width=9)
            W.append(im)
    if sheet: o = Image.new('RGB', (W[0].width, sum(w.height for w in W))); [o.paste(w, (0, sum(x.height for x in W[:i]))) for i, w in enumerate(W)]; o.save(sheet)
    if len(lua) == len(scenes):
        L = ['--!strict', f'-- Made by tools/preview/{head[1]}, do not edit. The attacks of {head[2]} as body movement (30 pictures a second, form of MoveKit\'s Recorded.luau).', f'-- Use: for name, pose in {head[0]} do Acting.poses[name] = pose end  (MoveKit). {head[3]}', '-- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.', 'return {']
        for n, go, stop, M, h in lua: L.append(f'\t{n} = {{ go = {go:g}, stop = {stop:.3g}, count = {len(M)}, free = false, hands = {{ "{h[0]}", "{h[1]}" }}, mood = {{ {{ 0, "focus" }}, {{ {go:g}, "effort" }}, {{ {go + .5:g}, "focus" }} }}, data = "{A.pack(M)}" }},')
        open(os.path.join(KIT, 'src', 'VfxKit', head[0] + '.luau'), 'w').write('\n'.join(L + ['}', '']))


if __name__ == '__main__': main(*sys.argv[1:])
