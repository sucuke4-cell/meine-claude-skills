"""Moves of the figures for Marvels.luau (mirror, swarm, tide, shade), made like bodies.py (same tools, same credit: CMU motion capture database, mocap.cs.cmu.edu, NSF EIA-0196217).
  python3 tools/preview/bodies2.py <folder with .bvh> <out folder> [sheet.png] [scene ...]     recordings: 09_01 14_02 14_24 05_06 02_04 12_04 79_01"""
import sys
import bodies as B
from bodies import *

LEGS = tuple(a + b for a in 'rl' for b in ('th', 'sk', 'ft'))
X0 = 2.6                                          # the mirror stands here (its plane looks along x)
S_ = np.diag([-1., 1, 1])
def seen(P, x=X0):  # the same figure seen in the mirror: right becomes left, every block stays a proper turn
    sw = lambda k: ('l' if k[0] == 'r' else 'r') + k[1:] if k[0] in 'rl' and k[1:] in ('ua', 'fa', 'h', 'th', 'sk', 'ft') else k
    return {sw(k): (np.stack([2 * x - p[:, 0], p[:, 1], p[:, 2]], -1), S_ @ r @ S_) for k, (p, r) in P.items()}
def slide(P, d): return {k: (p + d, r) for k, (p, r) in P.items()}
def pick(P, T, t):  # the figure at other moments t (a film that runs back and forth)
    x = np.clip((np.asarray(t) - T[0]) * FPS, 0, len(T) - 1.001); i = x.astype(int); k = x - i; o = {}
    for n, (p, r) in P.items(): o[n] = p[i] * (1 - k)[:, None] + p[i + 1] * k[:, None], r[i] @ Q.from_rotvec(Q.from_matrix(r[i].transpose(0, 2, 1) @ r[i + 1]).as_rotvec() * k[:, None]).as_matrix()
    return o
def above(P, y=.42):  # nobody sinks into the floor: the whole body is lifted, softly
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d
    d = np.maximum(0, y - np.min([p[:, 1] for p, r in P.values()], 0)); d = np.maximum(d, gaussian_filter1d(maximum_filter1d(d, 5), 1.5)); return {k: (p + np.outer(d, V(0, 1, 0)), r) for k, (p, r) in P.items()}
def blend(A_, B_, w):
    w = np.asarray(w); return {n: (A_[n][0] * (1 - w)[:, None] + B_[n][0] * w[:, None], A_[n][1] @ Q.from_rotvec(Q.from_matrix(A_[n][1].transpose(0, 2, 1) @ B_[n][1]).as_rotvec() * w[:, None]).as_matrix()) for n in A_}
def calm(P, T, a, b, s=2.2, keys=None, edge=.08):  # takes the jolt out of a short stretch: positions and turns are averaged over a few frames there, nowhere else
    from scipy.ndimage import gaussian_filter1d as g1
    w = ease(T, a - edge, a) * (1 - ease(T, b, b + edge)); o = {}
    for k, v in P.items():
        if keys and k not in keys: o[k] = v; continue
        f = lambda m: (lambda u: Q.from_matrix(u).as_matrix())(g1(m, s, axis=0)); one = lambda m: m * (1 - w)[:, None] + g1(m, s, axis=0) * w[:, None]; turn = lambda m: m @ Q.from_rotvec(Q.from_matrix(m.transpose(0, 2, 1) @ f(m)).as_rotvec() * w[:, None]).as_matrix()
        o[k] = (one(v[0]), turn(v[1])) if isinstance(v, tuple) else one(v) if v.ndim == 2 else turn(v) if v.ndim == 3 else v
    return o
def planted(q, T, foot, t0, a, b, end, up=.16):  # after a landing: the foot stands from t0 to a, makes one real step until b, then stands where the move is at the time end
    at = lambda t: q[foot][int((PRE + t) * FPS)].copy(); p0, p1 = at(t0), at(end); k = ease(T, a, b); new = p0 * (1 - k)[:, None] + p1 * k[:, None]; new[:, 1] += up * np.sin(np.pi * k); q[foot] = np.where(((T >= t0) & (T <= end))[:, None], new, q[foot])
way = lambda T, *k: np.stack([curve(T, *[(a[0], a[j]) for a in k]) for j in (1, 2, 3)], -1)  # hand goals: (time, ahead, up, to the side)
REST = ((4, 9, 16), (2, 9, 18), (6, 4, 8), (-6, 4, 6))


HIT, BACK = 1.0, 1.64
def mirror(F):  # one hand draws the mirror out of the floor. The other man runs up and hits his own picture; it winds up again and hits back
    T = np.arange(-PRE, 4.3, 1 / FPS); n = len(T); a = rec(F, '14_24', [(-PRE, .50), (-.12, .84), (.12, 1.04), (.3, 1.14), (.8, 1.3), (1.4, 1.42)], aim='LeftHand', go=.12, stride=.6, keep=1, bow=.6, palms=1); q = place(mix(at2(a, T), at2(idle(-PRE, 4.6, .4), T), ease(T, 2.1, 2.7)), yaw=RX); q = look(q, RX, .6)
    b = blocks(q); h = b['hip'][0] * V(1, 0, 1); g = h + way(T, (-PRE, .7, 1.7, .9), (-.12, .8, 1.2, .5), (.10, 1.5, 3.2, .3), (.32, 1.75, 5.1, .35), (.7, 1.8, 4.9, .4), (1.36, 1.7, 4.6, .4), (1.54, .9, 4.0, .75), (BACK, 2.15, 3.95, .35), (2.1, 2.05, 3.9, .4), (2.5, 1.5, 3.3, .6), (3.0, .8, 1.8, 1.0)); w = ease(T, -.3, -.05) * (1 - ease(T, 2.5, 3.0))
    pal = np.tile(frame(V(.12, -1, 0)[None], V(0, 0, 1.)[None]), (n, 1, 1)); l1 = h + way(T, (-PRE, .1, 1.7, -1.15), (4.3, .1, 1.7, -1.15)); me = blocks(q, dict(r=(g, w), l=(l1, .92 * ease(T, -PRE - .01, -PRE) * (1 - ease(T, 2.6, 3.1))), rh=(pal, w * (1 - ease(T, 2.2, 2.5)))))
    run = rec(F, '09_01', [(-PRE, .02), (.70, 1.17)], stride=1., go=.1, bow=.9); r = at2(run, T); p = rec(F, '14_02', [(.44, 20.62), (.74, 20.80), (HIT, 21.00), (1.12, 21.03), (1.4, 21.12)], aim='RightHand', go=HIT, stride=.6, bow=.8); pu = at2(p, T); i0 = int((PRE + .62) * FPS); d = r['pos'][i0] * V(1, 0, 1); d[2] -= .25; pu = place(pu, (d[0], d[2]))
    ln = ease(T, .62, .95); pu['rf'] = pu['rf'] + np.outer(ln, V(0, 0, .22)); pu['lf'] = pu['lf'] - np.outer(ln, V(0, 0, .30)); pu['pos'] = pu['pos'] + np.outer(ln, V(0, -.10, -.16))
    v = mix(r, pu, ease(T, .50, .74), ease(T, .56, .72), ease(T, .48, .66)); v = calm(v, T, .42, .80, 4.0, ('lf', 'rf', 'pos')); mixd = v; st0 = v['pos'][int((PRE + HIT) * FPS)]
    sh = at2(pose([(.9, 2, 0, 0, 0, *REST), (1.24, -10, 16, -6, -.12, (44, 30, 66), (40, 34, 60), (-16, 6, 14), (18, 6, 30)), (1.5, -4, 10, -4, -.1, (46, 26, 80), (42, 30, 74), (-16, 6, 14), (18, 6, 30)), (1.7, -4, 10, -4, -.1, (46, 26, 80), (42, 30, 74), (-16, 6, 14), (18, 6, 30)), (2.2, -4, 10, -4, -.1, (46, 26, 80), (42, 30, 74), (-16, 6, 14), (18, 6, 30))]), T); sh = place(sh, (st0[0], st0[2] + .42))
    v = mix(v, sh, ease(T, 1.05, 1.32), ease(T, 1.08, 1.24), ease(T, 1.18, 1.36)); f = at2(FALL(BACK + .02, 2.40), T); f = place(f, (st0[0], st0[2] + .42)); full = mix(v, f, ease(T, BACK, BACK + .1)); full = place(full, yaw=LX); foe = calm(blocks(full), T, .46, .72, 2.4, LEGS); j = int((PRE + HIT) * FPS); fist = foe['rh'][0][j]; mv = V(X0 + .52 - fist[0], 0, -fist[2] + .1); foe = slide(foe, mv); clean = slide(calm(blocks(place(mixd, yaw=LX)), T, .46, .72, 2.4, LEGS), mv); you = fling(foe, T, BACK + .02, 5.6, 1.5, 2.40)
    # the picture in the mirror lives longer than the man: it stays in the blow, winds up once more (its film runs back) and comes through
    tw = np.where(T < HIT, T, curve(T, (HIT, HIT), (1.16, HIT + .02), (1.46, .70), (1.54, .70), (BACK, HIT), (4.3, HIT))); im = pick(clean, T, tw); im = blend(clean, im, (T >= HIT) * 1.); dbl = seen(im); go = ease(T, 1.50, BACK); st = im['hip'][0][j]; k = slide(dbl, np.stack([4.4 * go, .35 * np.sin(np.pi * go), 0 * T], -1))
    return T, dict(hero=me, foe=you, img=im, dbl=k), dict(hero=q), dict(name='mirror', q=a[0], go=.75, stop=2., t0=a[1], cut=(-PRE, 2.05), hands=('open', 'open'))


PASS, DOWN = (1.22, 1.62, 2.02), 2.72
def swarm(F):  # a dancer opens the arms and drops: that is the moment the ravens fly out. Later he falls out of the flock, fist first
    T = np.arange(-PRE, 4.7, 1 / FPS); a = rec(F, '05_06', [(-PRE, .10), (-.05, .42), (.14, .66), (.34, .92), (.50, 1.06), (.8, 1.12)], go=.4, stride=.6, bow=.8); q0 = mix(at2(idle(-PRE, 1.2, 1), T), at2(a, T), ease(T, -.42, -.08)); q0 = place(q0, yaw=RX)
    j = rec(F, '02_04', [(2.30, 1.10), (2.60, 1.42), (DOWN, 1.60), (2.86, 1.72), (3.2, 1.80), (3.55, 2.07), (4.1, 2.47)], stride=.7, go=DOWN); L = at2(j, T); L = mix(L, at2(idle(2.3, 5, 2), T), ease(T, 3.7, 4.2)); air = 1 - ease(T, 2.3, DOWN) ** 1.5; low = ease(T, 2.55, DOWN + .02) * (1 - ease(T, 3.0, 3.5)); L['pos'] = L['pos'] + np.stack([0 * T, -.42 * low, 0 * T], -1); land = ease(T, 2.55, DOWN)
    for s, z, o in (('r', .30, .10), ('l', -.42, .12)): L[s + 'f'] = L[s + 'f'] + np.outer(low, V(o if s == 'r' else -o, 0, z)); L[s + 'f'][:, 1] = np.where(T > DOWN, np.minimum(L[s + 'f'][:, 1], .02), L[s + 'f'][:, 1])
    L['pos'][:, 1] += air * 3.7; L['rf'][:, 1] += air * 3.7; L['lf'][:, 1] += air * 3.7; L['waist'] = L['waist'] @ E(-26 * low); L['neck'] = L['neck'] @ E(14 * low); planted(L, T, 'lf', DOWN + .02, 3.30, 3.56, 4.4); planted(L, T, 'rf', DOWN + .02, 3.62, 3.90, 4.4); X = 6.0 / LEG; L = place(L, (X, 0), RX); b = blocks(L); h = b['hip'][0]; g = h + way(T, (2.3, -.2, 3.4, 1.2), (2.55, -.3, 3.3, 1.1), (DOWN, 1.5, 0, .5), (3.0, 1.5, 0, .5), (3.4, 1.2, .5, .7)); fl = T > 2.62; g[:, 1] = np.where(fl, np.maximum(.42, g[:, 1] * 0 + .42 + 3.6 * (1 - ease(T, 2.62, DOWN))), g[:, 1]); w = ease(T, 2.3, 2.4) * (1 - ease(T, 3.0, 3.4))
    l2 = h + way(T, (2.3, -.6, 3.2, -1.5), (DOWN, -1.0, 2.6, -1.4), (3.1, -.9, 2.4, -1.4), (3.4, -.4, 1.4, -1.2)); dn = np.tile(np.eye(3), (len(T), 1, 1)); two = blocks(L, dict(r=(g, w), l=(l2, w * .9), rh=(dn, low))); one = blocks(q0); me = {k_: (np.where((T > 1.5)[:, None], two[k_][0], one[k_][0]), np.where((T > 1.5)[:, None, None], two[k_][1], one[k_][1])) for k_ in one}
    # arm held out for the raven at the end
    p = PASS; cov = lambda t, tn, s, h: (t, 14 * s, tn, 16 * s, h, (112, 24, 118), (104, 32, 124), (12, 7, 28), (-10, 7, 30)); hitp = lambda t, tn: (t, -16, tn, -18, -.25, (64, 56, 40), (120, 30, 70), (-14, 9, 16), (20, 9, 40))
    v = at2(pose([(-PRE, 2, 0, 0, 0, *REST), (.35, 2, 0, 0, 0, *REST), (.66, -8, 6, 16, -.06, (30, 20, 60), (24, 22, 60), (-10, 6, 12), (12, 6, 20)), (1.02, -10, -14, 22, -.1, (70, 30, 90), (60, 34, 90), (-10, 6, 14), (14, 6, 24)), hitp(p[0] + .08, 38), cov(p[0] + .24, 20, 1, -.3), hitp(p[1] + .08, -44), cov(p[1] + .24, -18, 1.1, -.35), hitp(p[2] + .08, 30), cov(p[2] + .26, 8, 1.4, -.55), (DOWN - .02, 24, 0, -8, -.5, (112, 24, 118), (104, 32, 124), (12, 7, 40), (-10, 7, 40)), (DOWN + .3, 24, 0, -8, -.5, (112, 24, 118), (104, 32, 124), (12, 7, 40), (-10, 7, 40))]), T)
    f = at2(FALL(DOWN + .03, 3.42), T); b2 = slide(blocks(place(mix(v, f, ease(T, DOWN + .02, DOWN + .14)), yaw=LX)), V(9.4, 0, 0)); you = fling(b2, T, DOWN + .03, 5.0, 1.7, 3.42, -20)
    return T, dict(hero=me, foe=you), dict(hero=q0), dict(name='swarm', q=a[0], go=.85, stop=1.2, t0=a[1], cut=(-PRE, .78), hands=('open', 'open'))


CATCH, CRASH = 1.24, 1.42
def tide(F):  # tai chi: the weight goes back while the hands lift the water, then the whole body pushes it over
    T = np.arange(-PRE, 4.7, 1 / FPS); n = len(T); a = rec(F, '12_04', [(-PRE, 63.0), (.0, 64.6), (.45, 66.2), (.75, 67.4), (1.02, 69.0), (1.3, 69.6), (2.2, 70.6), (3.2, 71.6)], aim='RightHand', go=1.02, bow=.8, stride=.8); q = mix(at2(idle(-PRE, 4.9, 1), T), at2(a, T), ease(T, -.45, -.15)); q = mix(q, at2(idle(-PRE, 4.9, 2), T), ease(T, 2.7, 3.4)); q = look(place(q, yaw=RX), RX, .5); q['pos'][:, 1] += curve(T, (-.3, 0), (.0, -.26), (.55, -.02), (.72, 0), (1.02, -.16), (2., -.10), (2.7, 0))
    q['waist'] = E(0, 0, 0 * T) @ q['waist']; h = blocks(q)['hip'][0] * V(1, 0, 1)
    k = lambda s: way(T, (-PRE, .3, 1.9, s * 1.1), (-.22, -.3, 1.2, s * 1.2), (.0, .3, .95, s * .85), (.28, 1.35, 2.6, s * .75), (.55, 1.1, 4.9, s * .8), (.72, .35, 5.3, s * .85), (.84, .35, 4.7, s * .75), (1.02, 2.35, 3.75, s * .5), (1.25, 2.45, 3.55, s * .5), (1.9, 2.3, 3.3, s * .6), (2.5, 1.6, 2.3, s * .8), (3.1, .4, 1.6, s * 1.1)); w = ease(T, -.42, -.15) * (1 - ease(T, 2.6, 3.1)); pal = np.tile(frame(V(.1, -1, 0)[None], V(0, 0, 1.)[None]), (n, 1, 1)); up = np.tile(frame(V(-1, 0, 0)[None], V(0, 0, 1.)[None]), (n, 1, 1)); e = ease(T, .72, .92); hw = np.maximum(w * e * (1 - ease(T, 2.1, 2.5)), w * (1 - ease(T, .5, .66)) * ease(T, -.3, -.1)); hd = np.where((T > .69)[:, None, None], pal, up); lag = 3; kl = k(-1); kl = np.concatenate([kl[:1]] * lag + [kl[:-lag]]); me = blocks(q, dict(r=(h + k(1), w), l=(h + kl, w), rh=(hd, hw), lh=(hd, hw)))
    v = at2(pose([(-PRE, 2, 0, 0, 0, *REST), (.42, 2, 0, 0, 0, *REST), (.74, -8, 6, 18, -.05, (30, 16, 50), (22, 18, 50), (-14, 5, 12), (12, 5, 20)), (1.02, -2, 26, 10, -.35, (98, -8, 74), (106, -12, 66), (16, 9, 42), (-22, 9, 26)), (CATCH, 8, 30, 14, -.5, (102, -10, 82), (108, -14, 74), (18, 9, 50), (-24, 9, 34)), (CATCH + .5, 8, 30, 14, -.5, (102, -10, 82), (108, -14, 74), (18, 9, 50), (-24, 9, 34))]), T)
    f = at2(FALL(CATCH, 2.35), T); q2 = place(mix(v, f, ease(T, CATCH, CATCH + .14)), yaw=LX); b = slide(blocks(q2), V(9, 0, 0)); u = np.clip((T - CATCH) / (2.45 - CATCH), 0, 1); hip = b['hip'][0]  # caught by the lip: turned once over in the roller, washed up on the back
    roll = curve(T, (CATCH, 0), (CATCH + .12, -24), (1.62, -150), (1.95, -300), (2.3, -432), (2.5, -450), (4.7, -448)); mx = curve(T, (CATCH, 0), (1.42, 1.2), (1.8, 4.4), (2.3, 7.0), (2.8, 7.8), (4.7, 7.9)); my = curve(T, (CATCH, 0), (1.34, .7), (1.5, -.3), (1.75, .1), (2.1, -1.0), (2.45, -1.95), (4.7, -1.95)); my = my + (hip[int((PRE + CATCH) * FPS), 1] - hip[:, 1]) * ease(T, CATCH, 2.4); you = lay(b, Q.from_euler('ZX', np.stack([rad(roll), .35 * np.sin(np.pi * u)], -1)).as_matrix(), hip, np.stack([mx, my, .8 * np.sin(np.pi * u)], -1)); lf = above(you); w2 = ease(T, CATCH, CATCH + .2); you = {k_: (you[k_][0] * (1 - w2)[:, None] + lf[k_][0] * w2[:, None], you[k_][1]) for k_ in you}
    return T, dict(hero=me, foe=you), dict(hero=q), dict(name='tide', q=a[0], go=1.45, stop=2.9, t0=a[1], cut=(-PRE, 2.6), hands=('open', 'open'))


GS, GX, GLAG, GRAB, SLAM = 3.3, -2.7, .07, 1.38, 2.56    # the giant: so much bigger, stands so far behind, comes so much later
def shade(F):  # arms up: the shadow stands up. Reach, close the fist, lift, slam: the giant does all of it, with the other man in its fist
    T = np.arange(-PRE, 4.7, 1 / FPS); n = len(T); s = pose([(-PRE, 3, 0, 0, 0, *REST), (-.10, 26, 0, 12, -.42, (30, -6, 60), (30, -6, 60), (22, 6, 46), (14, 7, 44)), (.30, 4, 0, 2, -.12, (80, 44, 40), (80, 44, 40), (12, 8, 22), (-8, 8, 22)), (.62, -12, 0, 12, .02, (150, 34, 20), (150, 34, 20), (10, 9, 14), (-10, 9, 14)), (.86, -12, -8, 6, -.02, (120, 44, 50), (120, 44, 40), (10, 9, 14), (-10, 9, 14)), (1.10, 6, -34, 6, -.16, (30, 40, 80), (70, 20, 40), (18, 8, 22), (-16, 8, 26)), (GRAB, 40, 26, 16, -.74, (92, 0, 6), (-30, 30, 30), (58, 8, 60), (-34, 8, 26)), (1.56, 38, 24, 16, -.72, (92, 0, 6), (-30, 30, 30), (58, 8, 60), (-34, 8, 26)), (1.92, -6, 4, 14, -.05, (130, 6, 20), (10, 30, 30), (26, 7, 26), (-18, 7, 14))])
    c = rec(F, '79_01', [(1.86, .74), (2.10, .90), (2.30, .98), (2.46, 1.12), (SLAM, 1.24), (3.1, 1.36), (3.6, 1.5), (4.1, 1.7)], bow=1.05, even=.3, stride=.7, go=SLAM); q = mix(at2(s, T), at2(c, T), ease(T, 1.8, 2.12)); q['pos'] = q['pos'] + np.outer(curve(T, (2.25, 0), (SLAM, -.36), (3.0, -.34), (3.6, 0)), V(0, 1, 0)); q = mix(q, at2(idle(-PRE, 4.9, 3), T), ease(T, 3.3, 3.95)); q = look(place(q, yaw=RX), RX, .5); h = blocks(q)['hip'][0] * V(1, 0, 1); h = h * 0 + h[int((PRE + 1.0) * FPS)]
    g = h + way(T, (1.0, .2, 2.7, 1.2), (1.14, .2, 2.5, 1.15), (GRAB, 3.15, 1.12, .12), (1.56, 3.1, 1.15, .12), (1.80, 2.5, 3.3, .3), (2.02, 1.35, 5.2, .5), (2.28, 1.0, 5.75, .62), (2.38, 1.55, 5.45, .5), (2.47, 2.75, 3.9, .3), (SLAM, 2.95, .62, .12), (2.72, 2.95, .56, .12), (3.1, 2.9, .6, .12), (3.6, 1.0, 1.8, .9)); w = ease(T, 1.0, 1.2) * (1 - ease(T, 3.1, 3.6)); me = calm(blocks(q, dict(r=(g, w))), T, 2.0, 2.54, 2.4, ('rua', 'rfa', 'rh'))
    big = pick({k: (p * GS + V(GX, 0, 0), r) for k, (p, r) in me.items()}, T, T - GLAG); fist = big['rh'][0] + big['rh'][1] @ (V(0, -.42, -.1) * GS)
    v = at2(pose([(-PRE, 2, 0, 0, 0, *REST), (.35, 2, 0, 0, 0, *REST), (.72, -12, 6, 26, -.06, (36, 20, 66), (26, 22, 60), (-14, 6, 12), (14, 6, 24)), (1.12, -14, -12, 24, -.12, (70, 26, 90), (60, 34, 86), (-18, 6, 14), (16, 6, 30)), (GRAB, -4, 0, 10, -.1, (62, 40, 60), (62, 40, 60), (-12, 6, 14), (14, 6, 28)), (4.7, -4, 0, 10, -.1, (62, 40, 60), (62, 40, 60), (-12, 6, 14), (14, 6, 28))]), T)
    z = lambda t, k: (t, 4 + 7 * np.sin(k * 2.3), 12 * np.sin(k * 1.7), -10 + 14 * np.sin(k), 0, (34 + 22 * np.sin(k * 3), 34, 90), (34 + 22 * np.sin(k * 2.6 + 1), 34, 90), (16 + 30 * np.sin(k * 2.1), 3, 40 + 22 * np.cos(k)), (4 - 30 * np.sin(k * 2.1 + .6), 3, 44 - 22 * np.cos(k)))
    held = at2(pose([(GRAB - .1, -4, 0, 10, 0, (62, 40, 60), (62, 40, 60), (-12, 6, 14), (14, 6, 28))] + [z(GRAB + .1 + .15 * j, j * 1.1) for j in range(8)] + [(2.66, 10, 0, 20, 0, (60, 60, 30), (60, 66, 30), (40, 10, 40), (30, 10, 50)), (2.9, -4, 0, -14, 0, (16, 84, 24), (10, 78, 26), (26, 10, 40), (10, 12, 26)), (3.4, -3, 0, -6, 0, (6, 80, 22), (0, 74, 24), (24, 10, 48), (6, 12, 14)), (4.7, -2, 2, -4, 0, (4, 80, 22), (0, 72, 24), (22, 10, 46), (4, 12, 12))], free=True, aloft=(0, 99)), T)
    k = ease(T, GRAB, GRAB + .10); b = slide(blocks(place(mix(v, held, k), yaw=LX)), V(8.6, 0, 0)); hip = b['hip'][0]; fr = fist - V(0, .9, 0); on = ease(T, GRAB + .03, GRAB + .2); rel = ease(T, 2.86, 3.0); L1_ = fist[int((PRE + SLAM + GLAG) * FPS)]; rest = np.stack([L1_[0] + 0 * T, .72 + .5 * np.maximum(0, np.sin(np.pi * np.clip((T - 2.70) / .22, 0, 1))) * (T < 2.92), L1_[2] + 0 * T], -1); hit = ease(T, SLAM + GLAG - .05, SLAM + GLAG); goal = fr * (1 - hit)[:, None] + rest * hit[:, None]; tip = curve(T, (GRAB, 0), (1.8, -14), (2.2, 10), (2.45, -40), (SLAM + GLAG, -88), (2.8, -80), (3., -90), (4.7, -89)); you = lay(b, E(0, 0, 0 * T) @ Q.from_rotvec(np.outer(rad(tip), V(0, 0, 1))).as_matrix(), hip, (goal - hip) * on[:, None]); you = calm(you, T, 2.44, 2.74, 1.3)
    return T, dict(hero=me, foe=you, big=big), dict(hero=q), dict(name='shade', q=s[0], go=1.8, stop=3., t0=s[1], cut=(-PRE, 1.9), hands=('open', 'fist'))


SCENES = dict(mirror=mirror, swarm=swarm, tide=tide, shade=shade)
WIND = {'mirror': lambda t, x: V(-1.5, 0, .6) + V(-12, 2, 0) * np.exp(-(t - HIT) * 7) * (t > HIT) + V(9, 1, 0) * np.exp(-(t - BACK) * 6) * (t > BACK), 'swarm': lambda t, x: V(-2, 9 * (t < .8) * (t > 0) + 14 * (2.3 < t < DOWN), .5) + V(-14, 4, 0) * np.exp(-(t - DOWN) * 6) * (t > DOWN),
    'tide': lambda t, x: V(-2, 0, .4) + V(-9, 1, 0) * (.1 < t < .8) + V(16, 0, 0) * np.exp(-(t - .9) * 3) * (t > .9), 'shade': lambda t, x: V(-1.5, 11 * (0 < t < .9), .4) + V(-13, 5, 0) * np.exp(-(t - SLAM) * 5) * (t > SLAM)}
if __name__ == '__main__': B.main(*sys.argv[1:], scenes=SCENES, winds=WIND, head=('MarvelMoves', 'bodies2.py', 'Marvels.luau', 'mirror, swarm, tide = recordings of real people, the hands of mirror and tide and all of shade are set by hand.'))
