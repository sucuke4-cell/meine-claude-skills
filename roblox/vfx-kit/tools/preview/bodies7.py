"""Moves of the figures for Speed.luau (speed lightning), made like bodies6.py (same tools, same credit: CMU motion capture database, mocap.cs.cmu.edu, NSF EIA-0196217).
  python3 tools/preview/bodies7.py <folder with .bvh> <out folder> [sheet.png] [scene ...]     recordings: 09_01 140_01
speed = she goes down on the line, the world slows, she runs up to him and once round him, five blows from five sides, a long slide on the brakes. He only feels it when the lightning arrives.
Her body is built looking along -Z at one place; then the whole of it is turned to where she runs and carried along the way (PATH). So the way can be any curve."""
import sys
import bodies as B
from bodies import *
from bodies2 import blend, slide, way, above, REST
from bodies4 import fell, tremble, GUARD
from bodies6 import runner

SLOW, GO, BLOWS, EXIT, STOP, LATE, BOOM, LAND = (.32, .62), .72, (2.24, 2.42, 2.60, 2.78, 2.98), 3.06, 3.72, 4.22, 4.60, 5.66
THERE = 15.; R0, R1 = 4.3, 2.75          # way round him while running / while hitting
ANG = (170., 14., -36., -90., -146.)      # from where the five blows come (0 = behind him, 90 = on the side of the camera): always further round the same way
STRIDE = 8.2                              # studs of one round of the legs
def yaw_of(d): return np.unwrap(np.arctan2(-d[:, 0], -d[:, 1]))
def path(T):  # where she is on the floor and where she looks. The run is as even as a real one (speeds up for two steps), the blows are short and hard
    # 1. straight on with a small bend, then once round him; way as a function of the distance, so that the speed is free
    n = 2400; u = np.linspace(0, 1, n); a = np.radians(180 - 370 * u); ring = np.stack([THERE + R0 * np.cos(a), R0 * np.sin(a)], 1); x = np.linspace(0, THERE - R0, 1200); q = x / x[-1]; line = np.stack([x, 1.5 * np.sin(np.pi * q) ** 2 * (q < .999)], 1)
    from scipy.ndimage import gaussian_filter1d as g1
    W = np.concatenate([line, ring[1:]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]); e = np.linspace(0, s[-1], 3000); W = np.stack([np.interp(e, s, W[:, i]) for i in (0, 1)], 1); W = np.stack([g1(np.pad(W[:, i], 200, mode='reflect', reflect_type='odd'), 70)[200:-200] for i in (0, 1)], 1); L = s[-1]
    far = L * curve(T, (GO, 0), (GO + .10, .018), (GO + .26, .12), (GO + .60, .37), (GO + 1.05, .705), (BLOWS[0] - .05, 1), (9, 1)); p = np.stack([np.interp(far, e, W[:, i]) for i in (0, 1)], 1); f2 = np.minimum(far + .6, L); f1 = np.maximum(f2 - 1.2, 0); d = np.stack([np.interp(f2, e, W[:, i]) - np.interp(f1, e, W[:, i]) for i in (0, 1)], 1); y = yaw_of(d)
    # 2. five blows: she stands still for three pictures at every place (in to him, out again), between them a quarter round
    k = [(BLOWS[0] - .05, -190.)]; r = [(BLOWS[0] - .05, R0)]; turns = (-190., -346., -396., -450., -506.)
    for t, a in zip(BLOWS, turns): k += [(t - .015, a), (t + .045, a - 2)]; r += ([(t - .055, R0 - .4)] if t != BLOWS[0] else []) + [(t, R1), (t + .05, R1 + .1)]
    k += [(EXIT + .08, -560.), (9, -560.)]; r += [(EXIT + .08, 3.6), (9, 3.6)]; a = np.radians(curve(T, *k)); rr = curve(T, *r); c = np.stack([THERE + rr * np.cos(a), rr * np.sin(a)], 1); yc = yaw_of(np.stack([-np.cos(a), -np.sin(a)], 1)); on = T > BLOWS[0] - .05; yc += 2 * np.pi * np.round((y[on][0] - yc[on][0]) / (2 * np.pi)); w = ease(T, BLOWS[0] - .10, BLOWS[0] - .02)
    p = p * (1 - w)[:, None] + c * w[:, None]; y = y * (1 - w) + yc * w
    # 3. out of it past him and on the brakes: long, fast at first
    i = int((PRE + EXIT + .02) * FPS); b = curve(T, (EXIT + .02, 0), (EXIT + .12, .40), (EXIT + .26, .74), (EXIT + .42, .92), (STOP, 1), (9, 1)); end = np.array([THERE + 8.4, 2.5]); m = p[i]; mid = np.array([THERE + .6, 4.3]); q = m * ((1 - b) ** 2)[:, None] + 2 * mid * (b * (1 - b))[:, None] + end * (b ** 2)[:, None]; w = (T >= T[i]).astype(float)
    y2 = np.radians(RX) + 2 * np.pi * np.round((y[i] - np.radians(RX)) / (2 * np.pi)); y = np.where(T >= T[i], y[i] + (y2 - y[i]) * ease(T, EXIT + .02, EXIT + .20), y); return p * (1 - w)[:, None] + q * w[:, None], y, far
def carry(P, p, yaw, lean=0., side=0., up=0.):  # the finished body: leans (degrees, to the front / to the right), is turned, is set down on its place
    n = len(p); o = lambda v: np.broadcast_to(np.asarray(v, float), (n,)); L = Q.from_euler('XZ', np.stack([rad(-o(lean)), rad(-o(side))], -1)).as_matrix(); Y = turn('Y', yaw); d = np.stack([p[:, 0], o(up), p[:, 1]], -1); return {k: (np.einsum('nij,nj->ni', Y, np.einsum('nij,nj->ni', L, a)) + d, Y @ L @ r) for k, (a, r) in P.items()}
def speed(F):
    T = np.arange(-PRE, 6.9, 1 / FPS); n = len(T); one = np.ones(n); p, yaw, far = path(T); ph = far / STRIDE; S = lambda t, *k: (t, *k)
    # on the line: a look at him, down, weight on the front foot, fingers on the wet stones; the last breath before it goes she sinks a little deeper
    st = ((70, 14, 10), (-40, 24, 60), (74, 10, 104), (-34, 10, 40)); a = pose([S(-PRE, 0, 6, 0, -.04, *REST), S(-.12, 6, 4, 0, -.12, (20, 10, 20), (-6, 14, 30), (16, 5, 24), (-14, 6, 14)), S(.22, 48, 10, 26, -.52, (64, 14, 14), (-30, 22, 50), (62, 9, 88), (-32, 9, 36)), S(.40, 58, 10, 36, -.62, *st), S(GO - .10, 61, 10, 40, -.70, *st), S(GO, 44, 6, 26, -.40, (84, 12, 70), (-56, 16, 60), (84, 8, 88), (-46, 8, 10)), S(GO + .2, 30, 0, 8, 0, (60, 12, 80), (-50, 12, 80), (80, 6, 80), (-50, 6, 10)), S(3, 30, 0, 8, 0, (60, 12, 80), (-50, 12, 80), (80, 6, 80), (-50, 6, 10))])
    q = at2(a, T)
    # the sprint: a real run for trunk, head and rhythm, and the four big moments of a sprinter on top (knee high, reaches out, stands, pushes off)
    r = runner(F, ph); test = runner(F, np.linspace(0, 1, 61)); i = int(np.argmin(test['rf'][:, 2] - test['pos'][:, 2])); shift_ = i / 60.
    K = [(0., 22, 16, -14, .10, (-62, 12, 86), (74, 10, 98), (88, 5, 78), (-52, 5, 14)), (.14, 20, 8, -12, -.02, (-30, 12, 80), (40, 10, 92), (42, 5, 26), (-30, 5, 92)), (.28, 22, -4, -12, -.08, (10, 12, 84), (0, 12, 84), (2, 5, 26), (34, 5, 116)), (.40, 24, -12, -14, .02, (50, 11, 92), (-44, 12, 84), (-34, 5, 8), (76, 5, 104))]; sw = lambda k: (k[1], -k[2], k[3], k[4], k[6], k[5], k[8], k[7]); C = [(x[0], *x[1:]) for x in K] + [(x[0] + .5, *sw(x)) for x in K]; C = [(x[0] + c - 1, *x[1:]) for c in range(4) for x in C]
    g = pose(C, free=True, aloft=(-9, 99)); w = (ph - shift_ + 1) % 1. + 1; run = mix(r, at(g[0], (w + 1.)), .68 * one); q = mix(q, run, ease(T, GO + .02, GO + .24))
    # five blows, five sides, five different ones: kick, straight, hook, knee from above, uppercut
    k = (((-22, 40, 6, -.02, (30, 40, 80), (-20, 40, 70), (104, 6, 8), (-6, 6, 16)), ((-30, 60, 0, .1, (50, 40, 90), (-30, 40, 80), (90, 8, 90), (-14, 6, 24)))), ((26, -46, 0, -.30, (96, 4, 6), (-30, 22, 100), (38, 8, 52), (-36, 10, 22)), (6, 40, 0, -.2, (-40, 24, 110), (60, 20, 90), (30, 8, 50), (-30, 10, 30))), ((22, 56, 0, -.2, (-30, 22, 100), (92, 6, 8), (-36, 10, 22), (38, 8, 52)), (4, -40, 0, -.2, (50, 20, 90), (-40, 40, 80), (-30, 10, 30), (30, 8, 50))), ((20, 40, 0, .3, (60, 20, 100), (60, 20, 100), (104, 6, 122), (-30, 8, 50)), (-14, 20, 0, .2, (100, 30, 60), (100, 30, 60), (50, 8, 80), (-30, 8, 40))), ((-12, 40, -20, .1, (168, 8, 26), (-24, 26, 80), (34, 10, 80), (-20, 8, 40)), (40, -46, 0, -.6, (-10, 14, 90), (40, 26, 90), (50, 10, 80), (-34, 10, 50))))
    X = [];
    for t, (hit, pre) in zip(BLOWS, k): X += [S(t - .065, *pre), S(t - .005, *hit), S(t + .05, *hit)]
    X += [S(EXIT + .05, 20, -10, 0, -.3, (-30, 40, 40), (40, 40, 60), (50, 16, 60), (-50, 14, 20))]; h = at2(pose(X, free=True, aloft=(0, 99)), T); q = mix(q, h, ease(T, BLOWS[0] - .16, BLOWS[0] - .06))
    # the brakes: side-on, deep, one hand on the stones, looks back over the shoulder. Then she stands up, turns her back to him, a small nod
    z = pose([S(EXIT, 30, 20, 0, -.3, (-20, 40, 30), (40, 30, 50), (60, 20, 60), (-50, 16, 20)), S(EXIT + .16, 30, 62, 10, -.66, (6, 60, 20), (40, 24, 40), (60, 26, 84), (-56, 22, 14)), S(STOP - .1, 38, 66, 12, -.74, (4, 46, 20), (40, 20, 40), (56, 26, 90), (-54, 22, 20)), S(STOP + .1, 34, 58, 8, -.66, (6, 40, 24), (36, 18, 44), (50, 24, 80), (-46, 18, 24)), S(LATE - .12, 6, 14, 4, -.14, (10, 14, 26), (8, 12, 26), (18, 9, 26), (-18, 8, 18)), S(LATE + .1, 2, 8, 4, -.06, (6, 10, 22), (4, 10, 24), (12, 8, 14), (-12, 7, 12)), S(BOOM + .06, 8, 10, 14, -.12, (10, 16, 26), (8, 16, 28), (16, 8, 22), (-14, 7, 18)), S(BOOM + .5, 0, 2, -4, -.03, (4, 10, 20), (4, 10, 24), (9, 7, 10), (-9, 6, 8)), S(7, 0, 0, -2, -.03, (4, 9, 16), (4, 10, 20), (8, 6, 10), (-8, 6, 8))])
    q = mix(q, at2(z, T), ease(T, EXIT - .01, EXIT + .10))
    hipy = blocks(q)['hip'][0]; goal = lambda G: hipy + np.stack([way(T, *G)[:, 2], way(T, *G)[:, 1], -way(T, *G)[:, 0]], -1); W1 = ease(T, .08, .34) * (1 - ease(T, GO - .05, GO + .03)); W2 = ease(T, EXIT + .08, EXIT + .22) * (1 - ease(T, STOP + .05, LATE - .2))
    G1 = [(-1, 1.2, .2, .9), (.05, 1.4, -.5, .8), (.36, 1.75, -1.02, .75), (GO, 1.75, -1.0, .75), (9, 1.75, -1., .75)]; G2 = [(-1, .4, -1.1, -1.0), (EXIT + .1, .5, -.7, -1.0), (EXIT + .24, .9, -1.12, -.9), (STOP, .85, -1.1, -.9), (9, .8, -.9, -.9)]; Gr = [(-1, -.6, .9, 1.6), (EXIT + .12, -.9, 1.5, 1.9), (STOP, -.9, 1.4, 1.7), (9, -.5, .8, 1.5)]
    P = blocks(q, dict(r=(np.where((T < 2)[:, None], goal(G1), goal(Gr)), W1 + .8 * W2), l=(goal(G2), W2)))
    sprint = ease(T, GO, GO + .2) * (1 - ease(T, BLOWS[0] - .16, BLOWS[0] - .06)); curve_ = ease(T, GO + .62, GO + .85) * sprint; hop = curve(T, (BLOWS[2] + .05, 0), (BLOWS[3] - .02, 1.25), (BLOWS[3] + .05, 1.2), (BLOWS[4] - .06, .1), (BLOWS[4], .85), (BLOWS[4] + .05, .8), (EXIT + .06, 0), (9, 0)); kick_ = curve(T, (BLOWS[0] - .12, 0), (BLOWS[0], .5), (BLOWS[0] + .05, .5), (BLOWS[1] - .05, 0), (9, 0))
    hero = carry(P, p, yaw, lean=12 * sprint, side=16 * curve_, up=.22 * sprint + hop + kick_); g_ = (1 - sprint) * (1 - ease(T, 2.05, 2.15) * (1 - ease(T, EXIT + .02, EXIT + .1))); hero = blend(hero, above(hero, .42), np.clip(g_, 0, 1))
    # the man: charges. Then his time nearly stands: tau = his own clock
    rate = 1 - .955 * ease(T, *SLOW); rate = np.where(T > LATE - .02, 1., rate); tau = np.cumsum(rate) / FPS - PRE; v = runner(F, .15 + 1.9 * (tau + PRE)); x = THERE + curve(tau, (-PRE, 6.6), (SLOW[0], 1.5), (SLOW[1], .15), (.9, -.45), (9, -.45)); arms = at2(pose([(-1, 6, 0, 0, 0, (96, 26, 70), (50, 30, 90), (4, 4, 8), (-4, 4, 8)), (.3, 14, -20, -4, 0, (112, 24, 50), (50, 20, 96), (4, 4, 8), (-4, 4, 8)), (9, 14, -20, -4, 0, (112, 24, 50), (50, 20, 96), (4, 4, 8), (-4, 4, 8))]), T)
    for g in ('ra', 'la', 'waist'): v[g] = v[g] @ Q.from_rotvec(Q.from_matrix(v[g].transpose(0, 2, 1) @ arms[g]).as_rotvec() * .75).as_matrix()
    v['re'], v['le'] = .3 * v['re'] + .7 * arms['re'], .3 * v['le'] + .7 * arms['le']
    # every blow only dents him a little while time stands (his body already gives way, he does not know it yet); all of it bursts out at the end
    D = [((-20, -8, 0), (0, 22, -8)), ((16, 20, 0), (10, -16, 6)), ((8, -34, 10), (0, 30, 10)), ((30, 0, -8), (-34, 0, 0)), ((-34, 14, 0), (36, 0, 0))]; e1 = np.zeros((n, 3)); e2 = np.zeros((n, 3))
    for t, (a1, a2) in zip(BLOWS, D): w = ease(T, t - .01, t + .06) * (1 - .45 * ease(T, t + .10, t + .5)); w = w * (1 - ease(T, LATE - .05, LATE)); e1 += .45 * np.outer(w, a1); e2 += .55 * np.outer(w, a2)
    HITS = [LATE + .02 + .075 * j for j in range(5)]
    for t, (a1, a2) in zip(HITS, D): w = ease(T, t - .012, t + .022) * (1 - ease(T, t + .05, t + .16)); e1 += 1.0 * np.outer(w, a1); e2 += 1.1 * np.outer(w, a2)
    v['waist'] = v['waist'] @ E(e1[:, 0], e1[:, 1], e1[:, 2]); v['neck'] = v['neck'] @ E(e2[:, 0], e2[:, 1], e2[:, 2]); jolt = curve(T, (LATE, 0), (BOOM - .04, 1), (BOOM + .2, 0), (9, 0)); v = tremble(v, T, .7 * jolt, 2.)
    fl = at2(FALL(BOOM, LAND), T); v = mix(v, fl, ease(T, BOOM - .03, BOOM + .05)); b = blocks(v); b = carry(b, np.stack([x, 0 * x - .1], -1), np.full(n, np.radians(LX))); drift = curve(T, (LATE, 0), (LATE + .08, .3), (LATE + .16, -.2), (LATE + .24, .1), (BOOM, 0), (9, 0)); b = slide(b, np.stack([drift, .12 * abs(drift), 0 * x], -1)); b = above(b, .40); you = fell(b, T, BOOM, LAND, -4.4, 4.6, -1.7, 540, to=1, low=.72, slip=1.2); g = above(you, .42); you = blend(you, g, ease(T, BOOM + .1, BOOM + .2))
    print('speed: way', round(float(far[-1]), 1), 'studs, top speed', round(float(np.gradient(far).max() * FPS), 1), 'studs/s, rounds of the legs a second', round(float(np.gradient(ph).max() * FPS), 1), '| slide ends at', np.round(p[-1], 1), '| hands at the blows', [np.round(hero[k][0][int((PRE + t + .02) * FPS)], 1).tolist() for t, k in zip(BLOWS, ('rft', 'rh', 'lh', 'rsk', 'rh'))], '| him', np.round(you['chest'][0][int((PRE + 2.5) * FPS)], 1).tolist())
    q0 = place(at2(a, T), yaw=RX); return T, dict(hero=hero, foe=you), dict(hero=q0), dict(name='speed', q=place(a[0], yaw=RX), go=GO + PRE, stop=1.5, t0=a[1], cut=(-PRE, 1.0), hands=('open', 'open'))


SCENES = dict(speed=speed)
def wind(t, x):   # the scarf feels the way she runs: air comes from the front by itself (the points hang behind), only the big bang blows
    return V(-1, .3, .4) + V(20, 6, 6) * np.exp(-max(0, t - BOOM) * 3) * (t > BOOM)
if __name__ == '__main__': B.main(*sys.argv[1:], scenes=SCENES, winds={'speed': wind}, head=('SpeedMoves', 'bodies7.py', 'Speed.luau', 'only the start on the line: the run, the blows and the slide move over the floor, that is the job of the game.'))
