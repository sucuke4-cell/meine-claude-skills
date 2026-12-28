"""Shapes of the Star Tide: waves of night sky. Every wave is a dark body plus a glowing edge (the same shape a little thicker, turned inside out, so that only
its outline is seen) with small stars on it. The lick comes in 8 moments of its life: shown one after the other it moves like a drawn flame, but in 3D."""
import numpy as np
def add(G):
    S, field, path, su, cap, ln, clip, join, A, hull = (G[k] for k in ('S', 'field', 'path', 'su', 'cap', 'ln', 'clip', 'join', 'A', 'hull'))
    unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
    sm = lambda x: (lambda u: u * u * (3 - 2 * u))(clip(x, 0, 1))
    def stars(P, size, shade=1., long=1.):                # little diamonds, 8 faces each
        o = A([(1, 0, 0), (-1, 0, 0), (0, long, 0), (0, -long, 0), (0, 0, 1), (0, 0, -1)], float); f = A([(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)])
        n = len(P); w = (P[:, None] + o[None] * np.broadcast_to(size, n)[:, None, None]).reshape(-1, 3); F = (f[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3); return w, F, np.tile(unit(o), (n, 1)), np.repeat(np.broadcast_to(shade, n), 6).astype(float)
    def rim(m, d, lo=.35, by=1, seed=0, specks=0, size=.012):  # the glowing edge, and stars that sit on the skin
        w, f, N, c = m; r = np.random.default_rng(seed); u = (w[:, by] - w[:, by].min()) / np.ptp(w[:, by]); wob = .62 + .55 * (.5 + .5 * np.sin(w[:, 0] * 9 + w[:, 1] * 7 + seed)) * (.4 + .6 * u)
        a = (w + N * (d * wob)[:, None], f[:, ::-1], -N, clip(lo + (1 - lo) * u ** .8, 0, 1))
        if not specks: return a
        ar = np.linalg.norm(np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]]), axis=1); t = r.choice(len(f), specks, p=ar / ar.sum()); b = r.dirichlet((1, 1, 1), specks); p = (w[f[t]] * b[:, :, None]).sum(1) + unit((N[f[t]] * b[:, :, None]).sum(1)) * size * .25
        return join(a, stars(p, size * (.45 + 1.5 * r.uniform(size=specks) ** 5), 1.))
    # ---- one lick of the tide: base at 0, about 1 tall, curls over to +X, hollow to +Z (that side goes round the body)
    def lick(v, k, vein=False):
        u = (k + .5) / 8; r = np.random.default_rng(40 + v); grow = .3 + .72 * sm(u / .55); curl = [.35, .1][v] + [2.7, 2.1][v] * u ** 1.25; fade = sm((u - .52) / .5); wide = [.2, .17][v] * (.62 + .5 * sm(u / .3)) * (1 - .62 * fade)
        def spine(s0, a0, L, c, n=11, sway=.42):
            p = [A(s0, float)]; a = a0
            for i in range(n):
                s = (i + .5) / n; a_ = a + c * s ** 2.1 + sway * np.sin(6.283 * (s * .8 - u * .9) + v * 2) * (1 - .5 * s); p.append(p[-1] + A([np.sin(a_), np.cos(a_), 0]) * L / n)
            return p
        main = spine((0, 0, 0), -.12, 1.12 * grow, curl); n = len(main); s = np.linspace(0, 1, n)
        R = wide * (1 - s) ** .72 * (1 - .93 * fade * (1 - s) ** 1.3) * (.78 + .34 * np.sin(np.pi * clip(s * 1.5, 0, 1))) + .008
        parts = [(main, R)]
        for j, (at, side, long) in enumerate([[(.34, 1, .42), (.52, -1, .3), (.66, 1, .3)], [(.28, -1, .4), (.48, 1, .4), (.72, -1, .24)]][v]):  # fingers that tear off the main wave
            g = sm((u - .1 - .07 * j) / .4)
            if g > .05: i = int(at * (n - 1)); d = main[i + 1] - main[i]; a0 = np.arctan2(d[0], d[1]) + side * .62; q = spine(main[i], a0, long * g, curl * .55 + side * .25, 7, .25); z = np.linspace(0, 1, len(q)); parts.append((q, wide * .55 * (1 - .35 * at) * (1 - z) ** .8 * (1 - .75 * fade * (1 - z)) + .006))
        balls = []
        if u > .45:                                       # drops that let go at the tips
            for q, _ in parts:
                for m in range(2): d = unit(q[-1] - q[-3]); balls.append((q[-1] + d * (.05 + .2 * (u - .45) * (1 + m)) + r.normal(size=3) * A([.03, .03, 0]) + A([0, .1 * (u - .45), 0]), .024 * (1 - m * .3) * (1.25 - u)))
        def f(P):
            x, y, z = P; z = (z - .55 * x * x * .6 + .06 * np.sin(y * 5 + v)) * 2.35; Q = (x, y, z); d = None
            for q, rr in parts: e = path(Q, q, rr, .035); d = e if d is None else su(d, e, .05)
            for c_, rr in balls: d = np.minimum(d, ln(x - c_[0], y - c_[1], z * .55 - c_[2]) - rr)
            t = np.stack([ln(x - p[0], y - p[1]) for p in main]).argmin(0) / (n - 1)
            if not vein: return d / 1.6, clip(.3 + .7 * t ** 1.2, .12, 1)
            M = np.stack(main); i = clip((t * (n - 1)).astype(int), 0, n - 2); D = M[i + 1] - M[i]; q = (x - M[i, 0]) * D[..., 1] - (y - M[i, 1]) * D[..., 0]; q = q / (np.hypot(D[..., 0], D[..., 1]) + 1e-9); w = np.interp(t, s, R); line = 9.
            for c_, a0, a1, th in ((-.52, .02, .62, .011), (.02, .16, .9, .015), (.5, .06, .7, .01)): line = np.minimum(line, abs(q - c_ * w - .015 * np.sin(y * 13 + c_ * 9)) - th * np.sin(np.pi * clip((t - a0) / (a1 - a0), 0, 1)) ** .7 + .004)   # three lines that run with the water
            return np.maximum(d / 1.6 - .006, line)
        return field(f, (-.75, -.12, -.34), (1.0, 1.3, .5), 150 if vein else 132, 520 if vein else 1050, 0 if vein else .18)
    for v in (0, 1):
        for k in range(8):
            n = f'tide_{"ab"[v]}{k + 1}'; S[n] = lambda v=v, k=k: lick(v, k); S[n + '_rim'] = lambda v=v, k=k: rim(lick(v, k), .021, .3, 1, v * 10 + k, 22, .012); S[n + '_vein'] = lambda v=v, k=k: lick(v, k, True)
    # ---- the pillar: four ropes of night twisted round each other, 1 wide, 4 tall, frayed at the top
    def pillar(vein=False):
        ropes = []
        for j in range(4):
            s = np.linspace(0, 1, 46); a = j * 1.571 + s * 8.4 + .3 * np.sin(s * 9 + j); rr = (.3 - .1 * s + .05 * np.sin(s * 14 + j * 2)) * (1 + .9 * (1 - s) ** 7); top = 3.3 + .7 * [1, .55, .85, .35][j]
            ropes.append((np.stack([np.cos(a) * rr, s * top, np.sin(a) * rr], 1), (.19 - .03 * j * .5) * (1 - s ** 5) * (.85 + .25 * np.sin(s * 11 + j)) + .012))
        def f(P):
            d = None
            for q, r in ropes: e = path(P, q, r, .03); d = e if d is None else su(d, e, .05)
            t = np.arctan2(P[2], P[0])
            if vein: return np.maximum(d - .012, abs(np.sin(t * 4 - P[1] * 9.8 + .6 * np.sin(P[1] * 5))) * .07 - .017 * clip(1.15 - P[1] / 4, 0, 1))
            return d, clip(.2 + .16 * P[1] + .3 * (.5 + .5 * np.sin(t * 5 - P[1] * 6.5)) ** 3, .12, 1)
        return field(f, (-.85, -.1, -.85), (.85, 4.2, .85), 190, 3200 if vein else 4200, 0 if vein else .25)
    S['tide_pillar'] = pillar; S['tide_pillar_rim'] = lambda: rim(pillar(), .04, .4, 1, 3, 130, .024); S['tide_pillar_vein'] = lambda: pillar(True)
    # ---- the cut: a crescent of night, 2 wide (x), its edge to -Z, torn flames behind it
    def slash(vein=False):
        r = np.random.default_rng(8); arcs = []; a = np.linspace(-1.42, 1.42, 25); m = 1 - (abs(a) / 1.42) ** 2.2
        arcs.append((np.stack([np.sin(a), .02 * np.sin(a * 3), -np.cos(a)], 1), .115 * m + .008))
        for j in range(11):
            b = -1.05 + 2.1 * j / 10 + r.uniform(-.06, .06); L = (.3 + .34 * r.uniform()) * (1 - .4 * abs(b)); s = np.linspace(0, 1, 8); rad = .97 - L * s; ang = b - .42 * s ** 1.5 * (1 + .3 * r.uniform()); arcs.append((np.stack([np.sin(ang) * rad, .05 * np.sin(s * 3 + j) * s, -np.cos(ang) * rad], 1), .072 * (1 - s) ** .8 * (1 - .4 * abs(b)) + .005))
        def f(P):
            x, y, z = P; Q = (x, y * 1.9, z); d = None
            for q, rr in arcs: q = q * A([1, 1.9, 1]); e = path(Q, q, rr, .02); d = e if d is None else su(d, e, .045)
            R = ln(x, z)
            if vein: b = np.arctan2(x, -z); g = clip(1 - (b / 1.25) ** 2, 0, 1); return np.maximum(d / 1.4 - .008, np.minimum(abs(R - 1.0) - .03 * g, abs(R - .915 - .012 * np.sin(b * 7)) - .013 * g) + .003)
            return d / 1.4, clip(.18 + .95 * clip((R - .55) / .45, 0, 1) ** 2.2, .12, 1)
        return field(f, (-1.15, -.2, -1.2), (1.15, .2, .45), 210, 1500 if vein else 3000, 0 if vein else .15)
    def slash_rim():
        w, f, N, c = rim(slash(), .028, .3, 0, 5, 70, .011); R = ln(w[:, 0], w[:, 2]); return w, f, N, clip(.35 + .65 * clip((R - .5) / .45, 0, 1) ** 1.5, 0, 1)
    S['tide_slash'] = slash; S['tide_slash_rim'] = slash_rim; S['tide_slash_vein'] = lambda: slash(True)
    # ---- a galaxy one can fly round: lumpy arms on a logarithmic spiral, 2 wide, flat in the X/Z plane; its stars are one mesh
    ARMS = [(0, 1.), (np.pi, 1.), (1.75, .62), (1.75 + np.pi, .62)]
    way = lambda s, a0: (a0 + 4.6 * np.log(1 + 3.1 * s) / np.log(4.1), .1 + .87 * s)
    def galaxy():
        r = np.random.default_rng(4); blobs = []
        for a0, k in ARMS:
            for s in np.linspace(.03, 1 if k == 1 else .72, 40 if k == 1 else 28): a, R = way(s, a0); q = .088 * (1 - .74 * s) * k * r.uniform(.8, 1.2); blobs.append((np.cos(a) * R + r.normal() * .012, r.normal() * .012, np.sin(a) * R + r.normal() * .012, q))
        def f(P):
            x, y, z = P; d = (ln(x / .17, y / .1, z / .17) - 1) * .1
            for a, b, c, q in blobs: d = su(d, ln(x - a, (y - b) * 1.9, z - c) - q, .035)
            R = ln(x, z); return d / 1.5 + .006 * np.sin(x * 31) * np.sin(z * 29), clip(1.1 - .95 * R ** .6, .16, 1)
        return field(f, (-1.1, -.14, -1.1), (1.1, .14, 1.1), 200, 4200, .3)
    def gstars(seed, n, big):
        r = np.random.default_rng(seed); s = r.uniform(size=n) ** .8; k = r.choice(4, n, p=[.34, .34, .16, .16]); a, R = way(s * A([1, 1, .72, .72])[k], A([x[0] for x in ARMS])[k]); a = a + r.normal(size=n) * .13 * (1 + s); R = R + r.normal(size=n) * .035
        i = r.uniform(size=n) < .16; R = np.where(i, abs(r.normal(size=n)) * .13, R); p = np.stack([np.cos(a) * R, r.normal(size=n) * .028 * (1.5 - R), np.sin(a) * R], 1); return stars(p, big * (.35 + 1.4 * r.uniform(size=n) ** 6), clip(1.05 - .45 * R, 0, 1))
    S['galaxy'] = galaxy; S['galaxy_rim'] = lambda: rim(galaxy(), .016, .75, 0, 2); S['galaxy_stars'] = lambda: gstars(1, 1150, .012); S['galaxy_suns'] = lambda: gstars(2, 240, .02)
    # ---- stars round somebody: a loose shell, 1 wide and 1 tall, base at y = 0
    def shell(seed, n, big):
        r = np.random.default_rng(seed); a = r.uniform(0, 6.283, n); y = r.uniform(size=n) ** 1.15; R = (.26 + .24 * r.uniform(size=n) ** .5) * (1 - .35 * y); return stars(np.stack([np.cos(a) * R, y, np.sin(a) * R], 1), big * (.4 + 1.6 * r.uniform(size=n) ** 4), r.uniform(.6, 1, n), 1.5)
    S['star_shell1'] = lambda: shell(3, 90, .0062); S['star_shell2'] = lambda: shell(5, 46, .0105)
    # ---- rain one can stop: the same drops once as lines, once as drops; a block 24 wide and 24 tall that is shown several times
    r_ = np.random.default_rng(9); DROPS = r_.uniform(size=(150, 3)) * 24 - A([12, 0, 12])
    def streaks():
        m = [];
        for p, l in zip(DROPS, r_.uniform(1.3, 2.6, len(DROPS))): m.append(hull([p + A(q) for q in ((.028, 0, 0), (-.014, 0, .024), (-.014, 0, -.024), (0, -.12, 0), (0, l, 0))], lambda w, n: .75 + 0 * w[:, 0]))
        return join(*m)
    def drops():
        t = np.linspace(0, 1, 5); m = []
        for p, k in zip(DROPS, .07 + .07 * np.random.default_rng(3).uniform(size=len(DROPS))):
            a, b = np.meshgrid(np.arange(7) / 7 * 6.283, t, indexing='ij'); R = np.sin(np.pi * b ** .75) * (1 - .35 * b); w = np.stack([np.cos(a) * R, b * 2.3 - 1.1, np.sin(a) * R], -1).reshape(-1, 3); i = np.arange(35).reshape(7, 5); j = np.roll(i, -1, 0); f = np.concatenate([np.stack([i[:, :-1], i[:, 1:], j[:, 1:]], -1).reshape(-1, 3), np.stack([i[:, :-1], j[:, 1:], j[:, :-1]], -1).reshape(-1, 3)]); m.append((w * k + p, f, unit(w * A([1, .4, 1])), .55 + .45 * clip(w[:, 1] * .5 + .5, 0, 1)))
        return join(*m)
    S['rain_streaks'] = streaks; S['rain_drops'] = drops
    # ---- a small ringed planet, 1 wide without its ring
    def planet():
        def f(P): x, y, z = P; return ln(x, y, z) - .5 + .006 * np.sin(y * 34 + 2 * np.sin(x * 4)), clip(.62 + .3 * np.sin(y * 17 + 1.5 * np.sin(x * 3 + z * 2)) + .1 * np.sin(y * 41), .25, 1)
        return field(f, (-.56, -.56, -.56), (.56, .56, .56), 60, 1300, .1)
    def ring():
        a, b = np.meshgrid(np.arange(49) / 48 * 6.283, [.68, .8, .83, 1.05], indexing='ij'); return G['sheet'](np.cos(a) * b, .02 * np.cos(b * 9), np.sin(a) * b, np.where(b < .81, .7, 1.))
    S['planet'] = planet; S['planet_ring'] = ring
    # ---- glowing edge for every piece of a dressed figure: the same piece a little thicker, turned inside out
    for n in [k for k in S if k.startswith('d_') and k not in ('d_brow', 'd_smile', 'd_grin', 'd_buckle', 'd_brolly', 'd_belt', 'd_sole')] + ['d_brolly', 'brolly']:
        def edge(n=n):
            w, f, N, c = S[n](); q = np.round(w * 400).astype(np.int64); _, i = np.unique(q, axis=0, return_inverse=True); i = i.reshape(-1); M = np.zeros((i.max() + 1, 3)); np.add.at(M, i, N); return w + unit(M)[i] * .045, f[:, ::-1], -N, np.ones(len(w))
        S[n + '_rim'] = edge
