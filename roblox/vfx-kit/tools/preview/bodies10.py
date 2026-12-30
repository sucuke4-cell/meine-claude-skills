"""Moves of the figures for Delete.luau, made like bodies6.py (same tools, same credit: CMU motion capture database, mocap.cs.cmu.edu, NSF EIA-0196217; the hero is set by hand).
  python3 tools/preview/bodies10.py <folder with .bvh> <out folder> [sheet.png]
delete = one finger marks him like a file, a window opens, YES; the bar runs, he runs too and is set back by the lag again and again; 99 % hangs, two taps on the window, gone; undo: he is back and counts his parts, the last block falls on his head (BONK 5.34)."""
import sys
import bodies as B
from bodies import *
from bodies2 import blend, slide, above, REST
from bodies4 import tremble
from bodies5 import hands
from bodies6 import runner
from scipy.spatial.transform import Rotation as Ro
CLICK, ASK, YES, HANG, GONE, UNDO, BACK, THERE = .62, .95, 1.42, 2.95, 3.42, 4.10, 4.66, 9.6
LAG = [(1.86, 1.75), (2.26, 1.45), (2.62, 1.3)]   # at these moments he is suddenly so many studs further back (the same table stands in Delete.luau)
def delete(F):
    T = np.arange(-PRE, 6.4, 1 / FPS); L = ((8, 9, 14), (-10, 9, 12)); up = lambda t, l, tr, nod, h, legs=L: (t, l, tr, nod, h, (60, 20, 40), (60, 20, 40), *legs); hip_ = ((4, 8, 6), (-4, 14, 22))
    a = pose([up(-PRE, 1, 6, -2, -.03), up(.10, -3, -16, 2, -.05), up(.38, 5, 20, 2, -.12, ((22, 9, 28), (-22, 10, 16))), up(CLICK, 7, 24, 0, -.14, ((24, 9, 30), (-24, 10, 16))), up(.78, 2, 10, 4, -.08), up(ASK + .06, -3, -14, 10, -.05), up(1.24, -4, -18, 10, -.05), up(YES, 9, 24, 8, -.16, ((26, 9, 34), (-26, 10, 18))), up(1.60, 3, 10, 8, -.06), up(1.95, -4, 4, 6, -.03, hip_), up(2.45, -5, -6, 10, -.05, hip_), up(2.90, -4, 4, 8, -.03, hip_), up(3.02, 5, 8, 6, -.06, L), up(3.18, 8, 14, 6, -.08, L), up(3.27, 5, 8, 5, -.07, L), up(GONE - .02, 12, 26, 2, -.16, ((26, 9, 34), (-26, 10, 18))), up(3.60, 6, 12, -2, -.08), up(3.90, -2, -4, 0, -.04), up(UNDO - .06, 2, 26, 4, -.08), up(UNDO + .12, -2, -26, 6, -.06), up(4.45, -5, -8, 8, -.03, hip_), up(5.0, -4, 4, -2, -.04, hip_), up(5.6, -6, -4, 4, -.02, hip_), up(6.4, -5, 2, 2, -.03, hip_)]); q = look(place(at2(a, T), yaw=RX), RX, .5)
    rest = (.35, -.35, .95); fold = (.98, 1.18, -.42)
    r = [(-PRE, *rest), (.10, .2, .3, 1.2), (.30, 1.5, 1.9, .9), (.42, 2.2, 1.75, .5), (.54, 1.95, 2.0, .55), (CLICK, 2.35, 1.7, .45), (.74, 2.0, 1.95, .6), (.86, 1.4, 1.2, .1), (ASK + .04, 1.6, 2.5, 1.2), (1.10, 1.4, 2.4, 1.3), (1.28, .8, 2.0, 1.2), (YES, 2.35, 1.95, .35), (1.52, 2.1, 1.95, .5), (1.72, 1.2, 1.4, .3), (1.95, *fold), (2.92, *fold), (3.04, 1.6, 2.1, .3), (3.12, 2.15, 2.2, .3), (3.18, 2.3, 2.1, .3), (3.25, 1.9, 2.3, .4), (GONE - .03, 2.42, 2.0, .25), (3.52, 2.2, 1.8, .5), (3.75, 1.2, .8, .9), (3.94, 1.6, 1.9, 1.7), (UNDO - .04, 1.9, 2.1, 1.5), (UNDO + .08, 1.6, 2.1, -.7), (4.26, 1.1, 1.6, -.9), (4.6, *fold), (6.4, *fold)]
    lf = (.86, .92, .50); l = [(-PRE, .2, -.35, -.95), (.42, -.4, .1, -1.2), (CLICK, -.5, .2, -1.2), (ASK, .3, .1, -1.0), (YES, -.3, .2, -1.2), (1.72, .8, .7, -.4), (1.95, *lf), (2.92, *lf), (3.04, .8, .8, -.2), (GONE, -.1, .3, -1.2), (3.94, .1, -.1, -1.0), (4.26, .6, .6, -.6), (4.6, *lf), (6.4, *lf)]
    P = above(hands(q, T, r=r, l=l), .42)
    # he: on guard, the frame snaps shut round him, he turns round for it; runs, lag; caught in the last step; back again, checks chest, head, both hands
    g = pose([(-PRE, 6, 14, -4, -.12, (62, 16, 88), (74, 14, 92), (20, 10, 32), (-22, 10, 20)), (.40, 7, 10, -4, -.16, (66, 16, 84), (70, 14, 96), (22, 10, 36), (-22, 10, 24)), (CLICK, 4, 8, 0, -.14, (62, 18, 84), (70, 16, 92), (20, 10, 34), (-22, 10, 22)), (.76, -12, -10, 12, -.24, (50, 60, 60), (40, 60, 60), (24, 12, 40), (-26, 12, 30)), (1.00, -4, -46, 6, -.10, (30, 40, 50), (24, 44, 40), (12, 10, 20), (-14, 10, 18)), (1.24, -4, 44, 18, -.10, (24, 44, 40), (34, 44, 56), (12, 10, 20), (-14, 10, 18)), (YES, 6, 6, 6, -.20, (40, 30, 70), (30, 30, 80), (28, 10, 44), (-28, 10, 28)), (6.4, 6, 6, 6, -.2, (40, 30, 70), (30, 30, 80), (28, 10, 44), (-28, 10, 28))]); s = look(place(at2(g, T), yaw=LX), LX, .2)
    v = B.mix(s, place(runner(F, curve(T, (YES, .1), (1.6, .4), (HANG, 4.35), (9, 4.36))), yaw=LX), ease(T, YES, YES + .16)); b = blocks(v)
    x = curve(T, (-PRE, .15), (YES, 0), (1.55, -.1), (HANG, -6.0), (9, -6.0))
    for t, back in LAG: x = x + back * (T >= t)
    dead = T >= HANG; b = {k: (np.where(dead[:, None], p[int((PRE + HANG) * FPS)], p), np.where(dead[:, None, None], m[int((PRE + HANG) * FPS)], m)) for k, (p, m) in b.items()}
    jit = .10 * np.sign(np.sin(np.floor((T - HANG) * 24) * 2.4)) * ease(T, HANG, HANG + .1) * (1 - ease(T, GONE - .06, GONE)); b = slide(b, np.stack([x + jit * (T < GONE), 0 * T, 0 * T], -1))
    e = pose([(-PRE, -6, 0, 10, -.1, (60, 60, 50), (60, 60, 50), (30, 12, 40), (-6, 12, 40)), (UNDO, -6, 0, 10, -.1, (60, 60, 50), (60, 60, 50), (30, 12, 40), (-6, 12, 40)), (BACK, -8, 4, 14, -.10, (76, 66, 40), (70, 70, 40), (24, 14, 36), (-14, 14, 30)), (4.78, 22, -6, -14, -.85, (40, 50, 40), (36, 54, 40), (54, 18, 84), (-10, 18, 74)), (4.98, 6, 0, -14, -.18, (30, 20, 90), (30, 20, 90), (14, 12, 26), (-14, 12, 22)), (5.33, 2, 0, -8, -.06, (30, 20, 90), (30, 20, 90), (8, 10, 14), (-8, 10, 12)), (5.40, 12, 4, -30, -.42, (30, 20, 90), (30, 20, 90), (30, 14, 56), (-14, 14, 48)), (5.70, 8, -4, -16, -.20, (30, 20, 90), (30, 20, 90), (18, 12, 34), (-12, 12, 28)), (6.4, 6, 6, -6, -.10, (30, 20, 90), (30, 20, 90), (10, 10, 20), (-10, 10, 16))]); m = look(place(at2(e, T), yaw=LX), LX, .25)
    chest = lambda t, k: (t, .72, 1.55 + .2 * k, .30); R_ = [(-PRE, .4, 1.4, 1.6), (BACK, .3, 2.1, 1.7), (4.78, .6, .9, 1.4), chest(4.98, 0), (5.06, 1.05, 1.5, .4), chest(5.14, 1), (5.22, 1.0, 1.4, .5), (5.34, .9, 1.5, .6), (5.50, .50, 3.05, .55), (5.62, .55, 2.95, .5), (5.74, .5, 3.05, .55), (6.4, .5, 3.0, .55)]; f = lambda K: [(t, x_, y, -z) for t, x_, y, z in K]
    n_ = look(m, LX, .1); d = hands(n_, T, r=R_, l=f([(t + (.05 if t > 4.9 else 0), *o) for t, *o in R_])); fall = curve(T, (UNDO, 1.7), (4.5, 1.7), (BACK, 1.15), (4.76, 0), (9, 0)); fall = np.where(T < 4.52, 1.7, np.maximum(0, 1.7 - 17 * np.clip(T - 4.50, 0, None) ** 2 * 1.6)); d = slide(d, np.stack([0 * T, fall, 0 * T], -1))
    b = blend(b, d, (T >= UNDO - .2) * 1.); b = above(slide(b, V(THERE, 0, 0)), .42)
    print('hip of the man', {t: np.round(b['hip'][0][int((PRE + t) * FPS)], 1).tolist() for t in (0., 1.8, 1.88, 2.2, 2.3, 2.6, 2.64, 2.96, 4.3, 5.)})
    return T, dict(hero=P, foe=b), dict(hero=q), dict(name='delete', q=a[0], go=YES + PRE, stop=1.6, t0=a[1], cut=(-PRE, 3.0), hands=('point', 'open'))
SCENES = dict(delete=delete)
def wind(t, x): return V(-1, .3, .2) + V(8, 3, 0) * np.exp(-((t - 3.5) / .12) ** 2) + V(-9, 3, 0) * np.exp(-((t - 4.2) / .15) ** 2)
if __name__ == '__main__': B.main(*sys.argv[1:], scenes=SCENES, winds={'delete': wind}, head=('DeleteMoves', 'bodies10.py', 'Delete.luau', 'the hands of the later parts follow from Delete.TIMES.'))
