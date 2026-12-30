"""Moves of the figures for Puppet.luau (threads), made like bodies6.py (same tools, same credit: CMU motion capture database, mocap.cs.cmu.edu, NSF EIA-0196217; the dance is set by hand).
  python3 tools/preview/bodies8.py <folder with .bvh> <out folder> [sheet.png]
threads = she throws ten threads, he hangs on them and has to dance to her fingers: every beat a new picture, quick there, a little too far, back. Then the snip, and he falls like a puppet."""
import sys
import bodies as B
from bodies import *
from bodies2 import blend, slide, way, above, REST
from bodies4 import tremble
from bodies5 import hands, spin
from bodies6 import runner
THROW, CATCH, LIFT, BEATS, NEEDLES, PINS, TIGHT, SNIP, HEAP = .52, .70, 1.04, (1.50, 1.78, 2.06, 2.34, 2.62, 2.90), 3.12, (3.38, 3.46, 3.54, 3.62, 3.70), 3.90, 4.22, 4.62
THERE = 9.4
def threads(F):
    T = np.arange(-PRE, 6.2, 1 / FPS); n = len(T); st_ = ((10, 9, 18), (-12, 9, 16)); up = lambda t, l, tr, nod, h, legs=st_: (t, l, tr, nod, h, (60, 20, 40), (60, 20, 40), *legs)
    # she: polite, arms crossed low, then both hands thrown forward; conducts with small rises on the toes; pulls; crosses the wrists; two fingers cut; a bow
    a = pose([up(-PRE, 0, 6, -2, -.03), up(.10, -4, 16, 4, -.10), up(.34, -9, 24, 6, -.20, ((14, 10, 30), (-20, 10, 26))), up(THROW, 16, -6, -4, -.26, ((38, 10, 44), (-30, 10, 18))), up(CATCH, 14, -4, -2, -.28, ((38, 10, 46), (-30, 10, 18))), up(LIFT, -12, 4, 12, -.10, ((26, 10, 20), (-20, 10, 26)))]
      + [up(t + .02, -6 + 5 * (i % 2), 15 * (-1) ** i, 8, -.03 - .10 * (i % 2)) for i, t in enumerate(BEATS)] + [up(NEEDLES, -8, 0, 14, -.05), up(PINS[-1], -4, -10, 8, -.12), up(TIGHT, -14, 18, 6, -.26, ((24, 10, 34), (-26, 10, 34))), up(SNIP - .06, -8, 22, 2, -.16), up(SNIP + .04, 0, 10, -4, -.08), up(4.7, 0, 0, 0, -.04), up(5.05, 0, 0, 2, -.03), up(5.5, 44, 0, 18, -.12, ((26, 8, 10), (-18, 8, 34))), up(5.85, 42, 0, 16, -.12, ((26, 8, 10), (-18, 8, 34))), up(6.4, 10, 0, 4, -.05)])
    q = look(place(at2(a, T), yaw=RX), RX, .55); q = B.mix(q, q, 0 * T)
    r = [(-PRE, .7, -.1, .5), (.1, .5, .1, -.2), (.34, -.4, .9, .9), (THROW, 1.9, 2.0, .95), (CATCH, 1.95, 1.95, 1.0), (.82, 1.5, 1.7, .9), (LIFT, 1.2, 3.1, 1.0)]; l = [(-PRE, .7, -.1, -.5), (.1, .6, 0, .2), (.34, -.4, .8, -.9), (THROW, 1.8, 1.45, -1.05), (CATCH, 1.9, 1.4, -1.1), (.82, 1.4, 1.2, -1.0), (LIFT, 1.2, 2.7, -1.1)]
    D = [((1.5, 3.2, 1.5), (1.7, 1.2, -1.0)), ((1.7, 1.3, 1.0), (1.4, 3.1, -1.5)), ((1.5, 2.6, 2.0), (1.5, 2.6, -2.0)), ((1.9, 1.6, .3), (1.9, 1.9, -.3)), ((1.3, 2.5, .4), (1.6, 1.3, -1.2)), ((1.3, 2.7, .3), (1.7, 1.2, -1.3))]
    for t, (x, y) in zip(BEATS, D): r += [(t, *x), (t + .13, x[0], x[1] - .15, x[2])]; l += [(t, *y), (t + .13, y[0], y[1] - .15, y[2])]
    r += [(NEEDLES, .9, 2.6, 1.9), (PINS[0], 1.2, 2.4, 2.2), (PINS[2], 1.9, 2.0, .9), (PINS[-1], 1.4, 1.9, 1.5), (TIGHT, .55, 1.75, -.45), (SNIP - .12, .55, 1.7, -.4), (SNIP - .05, 1.5, 2.5, .8), (SNIP + .05, 1.8, 2.4, .7), (4.6, 1.5, 2.1, .9), (5.05, .5, 1.0, 1.6), (5.5, 1.0, .35, -.2), (5.85, 1.0, .35, -.2), (6.4, .6, 0, .7)]
    l += [(NEEDLES, .9, 2.6, -1.9), (PINS[0], 1.9, 2.0, -.9), (PINS[2], 1.2, 2.4, -2.2), (PINS[-1], 1.4, 1.9, -1.5), (TIGHT, .75, 1.75, .45), (SNIP - .12, .7, 1.7, .4), (SNIP, .5, 1.0, -.9), (4.6, .2, .4, -1.3), (5.05, -.1, .9, -2.0), (5.5, -.9, 1.3, -1.8), (5.85, -.9, 1.3, -1.8), (6.4, .2, -.3, -1.2)]
    P = above(hands(q, T, r=r, l=l), .42)
    # he: runs, the threads stop him in the middle of a step, he is lifted; every beat a picture of a puppet
    v = place(runner(F, curve(T, (-PRE, .1), (CATCH, 2.05), (CATCH + .1, 2.2), (9, 2.2))), yaw=LX); Z = (8, 6, 14)
    K = [(CATCH - .1, 10, 0, 0, 0, (60, 30, 60), (-30, 30, 60), (50, 6, 50), (-30, 6, 60)), (CATCH + .08, -26, 10, 24, 0, (120, 60, 20), (110, 60, 26), (62, 10, 20), (30, 10, 60)), (LIFT, -8, -10, -20, 0, (150, 40, 40), (140, 46, 50), (14, 8, 30), (-10, 8, 40)), (LIFT + .22, 4, 6, -34, 0, (90, 70, 70), (84, 74, 80), (6, 8, 20), (4, 8, 24))]
    # 1 one knee up + arm up, 2 the other side, 3 jumping jack, 4 can-can kick, 5 and 6 he boxes himself, left and right
    M = [(-6, 22, 18, 0, (166, 24, 30), (10, 60, 90), (92, 14, 100), (-4, 6, 6)), (-6, -22, 18, 0, (10, 60, 90), (166, 24, 30), (-4, 6, 6), (92, 14, 100)), (-4, 0, 12, 0, (100, 96, 6), (100, 96, 6), (6, 44, 6), (6, 44, 6)), (-16, 14, 20, 0, (40, 80, 40), (120, 50, 20), (112, 8, 4), (-16, 8, 20)), (-4, -30, -16, 0, (104, -26, 124), (-20, 50, 50), (20, 20, 50), (-10, 14, 30)), (-4, 34, 26, 0, (-20, 50, 50), (106, -28, 126), (-10, 14, 30), (20, 20, 50))]
    lim = (24, 0, -40, 0, (30, 50, 60), (30, 50, 60), (10, 10, 40), (0, 10, 50))
    over = lambda a, b, k: tuple(x + (y - x) * k if np.isscalar(x) else tuple(p + (s - p) * k for p, s in zip(x, y)) for x, y in zip(a, b)); last = K[-1][1:]
    for t, m in zip(BEATS, M): K += [(t - .10, *over(last, lim, .22)), (t, *over(last, m, 1.12)), (t + .06, *over(last, m, .95)), (t + .12, *m)]; last = m
    X_ = lambda s, l=0: (l, 4 * s, 10 - 20 * s, 0, (96 + 6 * s, 88, 6), (96 - 6 * s, 88, 6), (4, 34, 8), (4, 34, 8)); K += [(NEEDLES, *over(last, lim, .8))]
    for i, t in enumerate(PINS): K += [(t - .02, *X_((-1) ** i)), (t + .03, *X_(-(-1) ** i, -14))]
    K += [(TIGHT, -20, 0, 34, 0, (120, 86, 4), (120, 86, 4), (-14, 36, 4), (-14, 36, 4)), (SNIP, -22, 0, 36, 0, (124, 86, 4), (124, 86, 4), (-16, 36, 4), (-16, 36, 4)), (SNIP + .14, 6, 0, -20, 0, (130, 40, 30), (130, 40, 30), (30, 10, 50), (20, 10, 60))]
    d = place(at2(pose(K, free=True, aloft=(0, 99)), T), yaw=LX); v = B.mix(v, d, ease(T, CATCH - .02, CATCH + .07)); v = tremble(v, T, .5 * ease(T, TIGHT - .1, TIGHT) * (1 - ease(T, SNIP - .02, SNIP)), 2.)
    kn = lambda t, l, nod, ra, h=-1.24, tr=0: (t, l, tr, nod, h, ra, ra, (30, 12, 118), (24, 12, 120)); g = place(at2(pose([kn(SNIP, 8, -20, (60, 20, 30), -1.0), kn(4.44, 14, -34, (60, 20, 30)), kn(HEAP, 60, -46, (40, 24, 20)), kn(4.72, 54, -30, (52, 24, 20)), kn(4.86, 78, -52, (74, 30, 14), -1.42, 8), kn(5.0, 76, -48, (76, 30, 12), -1.42, 8), kn(6.4, 78, -50, (76, 30, 12), -1.42, 8)]), T), yaw=LX)
    v = B.mix(v, g, ease(T, SNIP + .12, 4.44)); b = blocks(v)
    x = THERE + curve(T, (-PRE, 9.5), (CATCH, 1.1), (CATCH + .10, .55), (LIFT, .35), (LIFT + .2, -.15), (1.5, 0), (9, 0)); hang = curve(T, (CATCH, 0), (CATCH + .10, .35), (LIFT - .04, 1.0), (LIFT + .10, 2.0), (LIFT + .26, 1.55), (1.5, 1.7), (NEEDLES, 1.6), (TIGHT, 2.25), (SNIP, 2.35), (SNIP + .06, 2.25), (4.44, 0), (9, 0)); bob = sum(.34 * np.exp(-np.maximum(0, T - t) * 9) * np.sin(np.maximum(0, T - t) * 22) * (T > t) for t in BEATS)
    b = slide(b, np.stack([x, hang + bob, 0 * x], -1)); sw = sum((-1) ** i * 11 * np.exp(-np.maximum(0, T - t) * 4) * np.sin(np.maximum(0, T - t) * 11) * (T > t) for i, t in enumerate(BEATS)) + 9 * np.sin((T - LIFT) * 7) * np.exp(-np.maximum(0, T - LIFT) * 4) * (T > LIFT); sw = sw * (1 - ease(T, NEEDLES, PINS[0])); top = b['head'][0] + V(0, 3, 0); b = lay(b, E(sw, 0, .5 * sw), top, np.zeros((n, 3)))
    b = spin(b, T, curve(T, (CATCH, 0), (LIFT, 20), (1.4, 62), (NEEDLES, 58), (PINS[0], 78), (SNIP, 74), (HEAP, 52), (9, 52)))   # on the threads he is turned to the audience
    b = above(b, .42)
    print('threads: hip of the man', {t: np.round(b['hip'][0][int((PRE + t) * FPS)], 1).tolist() for t in (.7, 1.1, 1.5, 2.6, 3.9, 4.45, 5.0)}, 'her hands', {t: [np.round(P[h][0][int((PRE + t) * FPS)], 1).tolist() for h in ('rh', 'lh')] for t in (THROW, 1.5, TIGHT, SNIP)})
    limp = lambda s, y: slide(blocks(place(at2(pose([(-1 + .8 * i, 10 + 2 * np.sin(i + s), 8 + 5 * np.sin(i * 1.7 + s), -46, 0, (8 + 4 * np.sin(i * 2 + s), 14, 20), (4, 18, 10), (4, 5, 14), (-6, 5, 10)) for i in range(11)], free=True, aloft=(0, 99)), T), yaw=y)), V(0, 0, 0))
    return T, dict(hero=P, foe=b, p1=limp(0, -160), p2=limp(2, 150)), dict(hero=q), dict(name='threads', q=a[0], go=THROW + PRE, stop=1.9, t0=a[1], cut=(-PRE, 1.6), hands=('open', 'open'))
SCENES = dict(threads=threads)
def wind(t, x): return V(-1, .2, .2) + V(-10, 3, 0) * np.exp(-((t - THROW) / .1) ** 2)
if __name__ == '__main__': B.main(*sys.argv[1:], scenes=SCENES, winds={'threads': wind}, head=('PuppetMoves', 'bodies8.py', 'Puppet.luau', 'the hands of the later parts follow from Puppet.TIMES.'))
