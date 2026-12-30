"""Still poses for idea pictures (directors/ideas.js): nothing moves yet, every figure stands in one strong moment and drifts with `go` (studs a second) so that clothes and hair know the direction.
  python3 tools/preview/bodies_ideas.py <out folder> [shot ...]"""
import sys, json, os
import bodies as B
from bodies import *
from bodies2 import slide, above, way
from bodies5 import hands
T = np.arange(-PRE, .5, 1 / FPS); n = len(T)
def fig(k, at_=(0, 0), yaw=RX, look_=None, lk=.6, free=True, r=None, l=None, go=(0, 0, 0), y=None, tip=None, el=None):
    """k = lean, turn, nod, height, right arm, left arm, right leg, left leg = (front, out, bend). r, l = goals of the hands (ahead, up, to the right) seen from the hips"""
    q = place(at2(pose([(-PRE, *k), (0, *k), (.5, *k)], free=free, aloft=(0, 9) if free else None), T), yaw=yaw)
    q = look(q, yaw if look_ is None else look_, lk); P = blocks(q)
    if r or l:
        a = np.radians(yaw); f, s = V(-np.sin(a), 0, -np.cos(a)), V(np.cos(a), 0, -np.sin(a)); h = P['hip'][0]; one = np.ones(n); goal = lambda g: (h + f * g[0] + V(0, g[1], 0) + s * g[2], one)
        P = blocks(q, {k_: goal(g) for k_, g in (('r', r), ('l', l)) if g})
    if tip is not None:   # the whole body as one piece: degrees round z (in the picture), round x, round y, then up
        R = Q.from_euler('YXZ', np.radians([tip[2], tip[1], tip[0]])).as_matrix(); c = P['hip'][0].copy(); P = {k_: (c + (p - c) @ R.T, R @ m) for k_, (p, m) in P.items()}
    P = above(P, .42) if y is None else slide(P, V(0, y, 0)); return slide(P, V(at_[0], 0, at_[1]) + np.outer(T, V(*go)))
# ---- speed: start on the line, full sprint, five blows from five sides, the stop
RUN = lambda m=1: (24, 14 * m, -16, .35, *(((-66, 12, 84), (72, 10, 96), (92, 6, 84), (-54, 5, 10)) if m > 0 else ((72, 10, 96), (-66, 12, 84), (-54, 5, 10), (92, 6, 84))))
FOE = (14, -20, -4, -.18, (86, 20, 50), (50, 20, 96), (-24, 12, 20), (30, 10, 34))
def speed_a(): return dict(hero=fig((58, 10, 34, -.62, (70, 14, 10), (-40, 24, 60), (74, 10, 104), (-34, 10, 40)), free=False, r=(1.75, -1.0, .8), l=(-1.2, 1.3, -1.3), go=(2, 0, 0)), foe=fig(FOE, (7.4, -.4), LX))
def speed_b(): return dict(hero=fig(RUN(), go=(60, 0, 0), y=.36, tip=(-13, 0, 0)), e1=fig(RUN(-1), (-4.6, .25), go=(60, 0, 0), y=.36, tip=(-13, 0, 0)), e2=fig(RUN(), (-9.8, -.2), go=(60, 0, 0), y=.36, tip=(-13, 0, 0)), e3=fig(RUN(-1), (-16, .2), go=(60, 0, 0), y=.36, tip=(-13, 0, 0)), foe=fig(FOE, (15, -2.4), LX))
def speed_c():
    r = 3.3; o = dict(foe=fig((-10, 14, -12, -.1, (40, 60, 40), (30, 66, 50), (10, 12, 20), (-14, 12, 22)), (0, 0), LX)); a = lambda d: np.radians(d)
    K = {'hero': (12, ((26, -46, 0, -.30, (96, 4, 6), (-30, 22, 100), (38, 8, 52), (-36, 10, 22)), None)), 'e1': (168, ((-22, 40, 6, -.02, (30, 40, 80), (-20, 40, 70), (104, 6, 8), (-6, 6, 16)), None)), 'e2': (214, ((-12, 40, -20, .5, (168, 8, 26), (-24, 26, 80), (34, 10, 80), (-20, 8, 40)), None)), 'e3': (268, ((20, 40, 0, .5, (60, 20, 100), (60, 20, 100), (104, 6, 122), (-30, 8, 50)), None)), 'e4': (322, ((22, 56, 0, -.2, (-30, 22, 100), (92, 6, 8), (-36, 10, 22), (38, 8, 52)), None))}
    for k, (d, (p, _)) in K.items():   # everybody looks at the middle
        x, z = r * np.cos(a(d)), r * np.sin(a(d)); o[k] = fig(p, (x, z), np.degrees(np.arctan2(x, z)), y={'e2': 1.2, 'e3': 1.5, 'e4': .5}.get(k), go=(-8 * np.sin(a(d)), 0, 8 * np.cos(a(d))))
    return o
def speed_d(): return dict(hero=fig((40, 34, 14, -.62, (10, 40, 20), (40, 20, 40), (52, 26, 86), (-52, 20, 18)), (13.2, 1.2), RX, look_=RX - 38, free=False, r=(-1.5, 1.5, 1.7), l=(1.4, -1.05, -1.0), go=(16, 0, 0)), foe=fig((-34, 20, -26, 0, (110, 60, 30), (120, 66, 24), (60, 16, 40), (24, 18, 70)), (0, -.6), LX, y=3.4, tip=(-36, 0, 0), go=(-9, 9, 0)))
# ---- threads: ten fingers, one puppet
def thread_a(): return dict(hero=fig((-6, 0, 8, -.06, *((90, 20, 40),) * 2, (12, 10, 20), (-14, 10, 18)), (0, 0), RX, free=False, r=(1.55, 2.3, 1.0), l=(1.4, 1.75, -1.1), look_=RX - 34, lk=.8), foe=fig((-6, 24, 18, .2, (100, 70, 84), (30, 84, 70), (76, 24, 92), (-6, 8, 14)), (9.4, 0), LX, look_=LX + 50, lk=.9, y=1.7, tip=(7, 0, 0)))
LIMP = (10, 8, -46, 0, (8, 14, 20), (4, 18, 10), (4, 5, 14), (-6, 5, 10))
def thread_b(): return dict(hero=fig(LIMP, (0, 0), -160, y=0), foe=fig(LIMP, (0, 0), 150, y=0))
def paper_a(): return dict(hero=fig((8, 0, -6, -.20, *((90, 10, 40),) * 2, (30, 12, 44), (-26, 12, 26)), (0, 0), RX, free=False, r=(1.45, 2.05, .24), l=(1.45, 2.05, -.24)), foe=fig((-26, 16, -22, -.2, (80, 40, 60), (110, 46, 50), (30, 12, 30), (-26, 14, 50)), (13.4, 1.5), LX, free=False))
def data_a(): return dict(hero=fig((4, 18, 0, -.05, (92, 6, 8), (6, 18, 30), (12, 8, 14), (-16, 8, 14)), (0, 0), RX, free=False, r=(1.9, 1.9, .35)), foe=fig((-16, -16, -8, .3, (70, 60, 40), (20, 60, 60), (30, 14, 50), (-20, 14, 40)), (8.6, 0), LX, y=1.0, tip=(6, 0, 0)))
SHOTS = dict(speed_a=speed_a, speed_b=speed_b, speed_c=speed_c, speed_d=speed_d, thread_a=thread_a, thread_b=thread_b, paper_a=paper_a, data_a=data_a)
if __name__ == '__main__':
    for name in sys.argv[2:] or SHOTS:
        who = SHOTS[name](); r = lambda a: np.round(a, 4).tolist(); i = 27
        json.dump({'t0': -PRE, 'fps': FPS, 'n': n, 'who': {k: {b: r(np.concatenate([p, Q.from_matrix(R).as_quat()], 1)) for b, (p, R) in P.items()} for k, P in who.items()}, 'scarf': [r(x) for x in scarf(who['hero'], lambda t, x: V(-9 if name.startswith('speed') else -2, .8, .6))]}, open(f'{sys.argv[1]}/{name}.body.json', 'w'), separators=(',', ':')); print(name, {k: [np.round(P[b][0][i], 1).tolist() for b in ('hip', 'rh', 'lh')] for k, P in who.items() if k in ('hero', 'foe')})
