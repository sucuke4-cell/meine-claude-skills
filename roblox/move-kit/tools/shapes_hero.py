"""Shapes of the block hero: a classic Roblox figure (block body, no fingers, no nose, flat face), only finer: soft edges, cloth that folds at the joints,
hair made of single locks. Elbow and knee are round (a cylinder across the limb), so a bent arm has no gap. Our own design. Sizes in studs, front = -Z."""
import numpy as np
def add(G):
    S, field, path, su, ss, cap, ln, clip, join, A, box, ell, noise, mv, rot = (G[k] for k in ('S', 'field', 'path', 'su', 'ss', 'cap', 'ln', 'clip', 'join', 'A', 'box', 'ell', 'noise', 'mv', 'rot'))
    unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9); g = lambda x, m, s: np.exp(-((x - m) / s) ** 2); st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(clip((x - a) / (b - a), 0, 1))
    def limb(P, hx, hz, top, bot, rt, rb, r=.11, cx=0.):    # block arm / leg: side view with round ends (rt / rb = radius of the corners there), top / bot = where it ends
        def end(y0, y1, k):                                 # half profile with corner radius k at y1
            qz, qy = abs(P[2]) - (hz - k), (P[1] - y1) * np.sign(y1 - y0) + k; return ln(np.maximum(qz, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qz, qy), 0) - k
        d2 = np.maximum(end(bot, top, rt), end(top, bot, rb)); q = [d2 + r, abs(P[0] - cx) - hx + r]; return ln(*[np.maximum(x, 0) for x in q]) + np.minimum(np.maximum(*q), 0) - r
    def crease(P, f, amp, seed, slope=.5, warp=1.):         # cloth: broad soft swells with sharp valleys between them
        a = P[1] * f + slope * f * .35 * (P[0] * np.sin(seed) + P[2] * np.cos(seed * 1.7)) + warp * (1.5 * np.sin(P[0] * 2.7 + seed) + 1.3 * np.sin(P[2] * 3.1 + seed * 2.1) + .8 * np.sin(P[1] * 2.3 + P[0] * 2 + seed * 3)); v = (1 - abs(np.sin(a))) ** 2.2; return amp * (v - .35 * abs(np.sin(a)))
    def headd(P, o=0., n=3.1):                              # the classic round block head, front a little flat
        r = (abs(P[0]) ** n + abs(P[2]) ** n) ** (1 / n); k = .2; a, b = r - (.62 + o - k), abs(P[1]) - (.6 + o - k); return ln(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - k
    # ---- body
    S['h_head'] = lambda: field(lambda P: (su(headd(P), cap(P, (0, -.55, .02), (0, -.78, .02), .3), .05), 1 - .1 * g(P[1], .5, .2)), (-.75, -1.1, -.75), (.75, .7, .75), 80, 1400, .3)
    def chestbox(P, o=0.): return box(P, (0, 0, 0), (.985 + o, .8 + o, .52 + o), .15 + o)
    vee = lambda P: abs(P[0]) - .035 - .46 * clip((P[1] + .12) / .92, 0, 1) ** 1.15                                                                 # the open front of the jacket: < 0 inside
    def h_chest():
        def f(P):
            x = abs(P[0]); d = chestbox(P); w = st(.2, .75, x); d = d + crease(P, 9, .02, 1.3, 1.6) * (.35 + .65 * st(.2, -.5, P[1])) * (.45 + .55 * w) + .012 * noise(P, 2.2, 5); d = d - .02 * g(x, .9, .14) * np.maximum(np.sin((P[1] + x) * 15), 0)
            fr = P[2] < 0; d = np.where(fr, np.maximum(d, -np.minimum(vee(P), 9) * .8 * (P[1] > -.13) - 9 * (P[1] <= -.13)), d); d = np.where(fr, d + .03 * np.exp(-(P[0] / .014) ** 2) * (P[1] <= -.1), d)
            s = rot(mv((x, P[1], P[2]), .56, -.4, -.52), 'z', 24); d = ss(d, box(s, (0, 0, 0), (.022, .23, .06), .01), .02); seam = np.minimum(abs(P[1] - .42), 9) * (P[2] > 0) + 9 * (P[2] <= 0); d = d + .012 * np.exp(-(seam / .014) ** 2)             # pockets, yoke on the back
            return d, 1 - .25 * np.exp(-(s[0] / .05) ** 2) * (abs(s[1]) < .26) * fr + .06 * noise(P, 3, 2)
        return field(f, (-1.12, -.95, -.68), (1.12, .95, .68), 150, 3200, .45)
    S['h_chest'] = h_chest
    S['h_shirt'] = lambda: field(lambda P: (chestbox(P, -.055) + crease(P, 12, .01, 4.), 1.), (-1, -.9, -.6), (1, .9, .6), 80, 700, .3)
    def h_trim():                                           # piping: along the open front and round the pockets
        def f(P):
            e = ln(vee(P) * .85, P[2] + .522 - .012) - .028; e = np.maximum(e, -.13 - P[1]); e = np.maximum(e, P[1] - .73); z = np.maximum(ln(P[0], P[2] + .512) - .02, abs(P[1] + .47) - .34); x = abs(P[0]); s = rot(mv((x, P[1], P[2]), .515, -.4, -.515), 'z', 24); return np.minimum(np.minimum(e, z), box(s, (0, 0, 0), (.024, .235, .028), .015)), 1.
        return field(f, (-.75, -.9, -.62), (.75, .85, -.42), 170, 1300, .2)
    S['h_trim'] = h_trim
    def h_mark():                                           # on the back: a drop with a star in it (his sign)
        def f(P):
            x, y = P[0], P[1] - .0; r = .30; drop = np.where(y < 0, ln(x, y) - r, np.maximum(abs(x) + .52 * y - r * 1.12, ln(x, y) - .62) * .88); ringd = abs(drop) - .028; q = (abs(x) ** .55 + abs(y + .01) ** .55) ** (1 / .55) - .2; return np.maximum(np.minimum(ringd, q * .5), abs(P[2] - .535) - .016), 1.
        return field(f, (-.45, -.42, .47), (.45, .72, .6), 130, 1200, .1)
    S['h_mark'] = h_mark
    def h_scarf():                                          # two turns round the neck, a square ring that is thick and soft
        def f(P):
            d = None; a = np.arctan2(P[0], -P[2])
            for y0, r0, t, ph in ((.70, .66, .15, 0.), (.85, .61, .125, 2.1)):
                r = (abs(P[0]) ** 2.6 + abs(P[2]) ** 2.6) ** (1 / 2.6); y = P[1] - y0 - .03 * np.sin(a + ph) + .07 * np.cos(a); b = ln(r - r0, y / 1.12) - t - .02 * np.sin(a * 7 + ph + y * 11 + 1.2 * np.sin(a * 3)) - .008 * np.sin(a * 17 + y * 20); d = b if d is None else su(d, b, .03)
            k = ell(P, (-.52, .62, .66), (.24, .19, .15)); return su(d, k, .05), 1.
        return field(f, (-1.05, .35, -1.05), (1.05, 1.2, 1.05), 130, 2600, .6)
    S['h_scarf'] = h_scarf
    def ribbon(end):                                        # one link of the flying scarf, 0 .. -1: cloth with a hem on both sides and two long folds
        def f(P):
            x = P[0]; bend = .035 * np.sin(x * 11) + .02 * np.sin(x * 23 + 1); half = .21; d = np.maximum(abs(P[2] - bend) - (.03 + .01 * np.exp(-((abs(x) - .185) / .025) ** 2)) * (1 - .5 * np.clip((P[1] + .2) / .14, 0, 1)), abs(x) - half + .012 * np.clip((P[1] + .2) / .14, 0, 1)); y0 = -1. + (.10 * abs(np.sin(x * 30)) ** .5 if end else 0); return np.maximum(d, np.maximum(P[1] - .03, y0 - P[1])), 1. - .25 * (abs(P[1] + .84) < .05) * end
        return field(f, (-.3, -1.1, -.15), (.3, .1, .15), 96, 900, .06)
    S['h_ribbon'], S['h_ribbonend'] = (lambda: ribbon(0)), (lambda: ribbon(1))
    S['h_hem'] = lambda: field(lambda P: (box(P, (0, .12, 0), (.985, .2, .52), .13) + crease(P, 13, .014, 2.2) + .02 * np.exp(-(P[0] / .014) ** 2) * (P[2] < 0), 1.), (-1.1, -.2, -.65), (1.1, .42, .65), 120, 1100, .4)
    S['h_band'] = lambda: field(lambda P: (box(P, (0, -.1, 0), (1.0, .085, .535), .075) - .008 * np.sin(P[0] * 62) * np.cos(P[2] * 60), .85 + .15 * np.sin(P[0] * 62)), (-1.1, -.28, -.65), (1.1, .06, .65), 130, 1200, .35)
    S['h_hips'] = lambda: field(lambda P: (box(P, (0, -.08, 0), (.95, .22, .47), .14), 1.), (-1.05, -.4, -.6), (1.05, .25, .6), 60, 400, .4)
    # ---- arms: elbow at y = -.33 of the upper arm = +.26 of the lower arm
    def h_uarm():
        def f(P):
            d = limb(P, .452, .47, .6, -.33 - .44, .27, .44, .12); k = .25 + .75 * g(P[1], -.38, .3) + .35 * g(P[1], .42, .2); d = d + crease(P, 11, .022, 1.1, 1.1) * k + .008 * noise(P, 2.5, 3); return d + .012 * np.exp(-((P[1] - .34 + .1 * abs(P[2])) / .014) ** 2), 1 + .05 * noise(P, 3, 4)
        return field(f, (-.6, -.9, -.6), (.6, .75, .6), 120, 1900, .4)
    def h_larm():
        def f(P): k = .3 + .7 * g(P[1], .2, .22) + .8 * g(P[1], -.3, .16); return limb(P, .445, .455, .26 + .44, -.43, .44, .1, .12) + crease(P, 13, .02, 2.6, 1.0) * k - .015 * g(P[1], -.34, .1), 1 + .05 * noise(P, 3, 7)
        return field(f, (-.6, -.6, -.6), (.6, .82, .6), 120, 1800, .4)
    S['h_uarm'], S['h_larm'] = h_uarm, h_larm
    S['h_cuff'] = lambda: field(lambda P: (ss(box(P, (0, -.40, 0), (.468, .085, .478), .1), box(P, (0, -.62, 0), (.39, .2, .40), .1), .02) - .006 * np.sin((P[0] + P[2]) * 58), .85 + .15 * np.sin((P[0] + P[2]) * 58)), (-.6, -.6, -.6), (.6, -.2, .6), 90, 900, .4)
    S['h_hand'] = lambda: field(lambda P: (box(P, (0, .08, 0), (.405, .33, .415), .15), 1.), (-.55, -.4, -.55), (.55, .5, .55), 60, 700, .25)
    # ---- legs: knee at y = -.4 of the upper leg = +.38 of the lower leg
    S['h_uleg'] = lambda: field(lambda P: (limb(P, .462, .47, .62, -.4 - .45, .4, .45, .1) + crease(P, 9, .02, 3.2, 1.2) * (.3 + .7 * g(P[1], -.45, .32)), 1 - .12 * np.exp(-((abs(P[2]) - .0) / .012) ** 2) * (abs(P[0]) > .3)), (-.6, -1, -.6), (.6, .75, .6), 110, 1500, .4)
    S['h_lleg'] = lambda: field(lambda P: (limb(P, .455, .462, .38 + .45, -.3, .45, .1, .1) + crease(P, 12, .022, .7, 1.) * (.4 + .6 * g(P[1], .0, .25)), 1.), (-.6, -.45, -.6), (.6, .95, .6), 110, 1400, .4)
    def h_boot():
        def f(P):
            d = box(P, (0, -.32, 0), (.478, .3, .485), .12); d = su(d, box(P, (0, -.06, 0), (.5, .065, .507), .06), .02); d = ss(d, box(P, (0, .2, 0), (.40, .22, .41), .1), .02)
            for y in (-.24, -.42): d = np.minimum(d, box(P, (0, y, 0), (.495, .045, .502), .03))
            return d + crease(P, 10, .008, 5.), 1.
        return field(f, (-.6, -.75, -.62), (.6, .1, .62), 110, 1700, .45)
    S['h_boot'] = h_boot
    S['h_foot'] = lambda: field(lambda P: (np.maximum(su(box(P, (0, .02, .02), (.47, .2, .47), .13), box(P, (0, -.02, -.22), (.47, .15, .42), .145), .08), -P[1] - .14), 1.), (-.6, -.25, -.75), (.6, .32, .6), 90, 1000, .4)
    S['h_sole'] = lambda: field(lambda P: (np.maximum(box(P, (0, -.125, -.075), (.5, .075, .595), .06), 0 * P[0] - 9) + .008 * (np.sin(P[2] * 40) > .6), 1.), (-.6, -.25, -.75), (.6, .02, .6), 90, 700, .3)
    # ---- face: flat things on the front of the head, each 1 wide
    S['h_lash'] = lambda: field(lambda P: ((lambda x: np.maximum(abs(P[1] - (.17 - .62 * x * x + .09 * x)) - (.075 + .05 * (x + .5)) * clip((.56 - abs(x)) * 6, 0, 1), np.maximum(abs(P[2]) - .1, abs(x) - .56)))(P[0]), 1.), (-.7, -.4, -.2), (.7, .5, .2), 110, 420, .1)
    S['h_brow'] = lambda: field(lambda P: (np.maximum(abs(P[1] - .1 + .5 * P[0] ** 2) - .13 * clip(1 - (P[0] + .5) * .92, .02, 1) ** .8, np.maximum(abs(P[2]) - .1, abs(P[0]) - .5)), 1.), (-.6, -.35, -.2), (.6, .35, .2), 100, 380, .1)
    # ---- hair: single locks, each a bent blade with a ridge
    def lock(p0, p1, p2, w, t, seed, n=9, m=12):
        p0, p1, p2 = A(p0, float), A(p1, float), A(p2, float); u = np.linspace(0, 1, n)[:, None]; C = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u * u * p2; T = unit(np.gradient(C, axis=0)); o = unit(C * A([1, .8, 1]) + 1e-6); B = unit(np.cross(T, o)); O = unit(np.cross(B, T))
        uu = u[:, 0]; W = w * (.55 + .75 * np.sin(np.pi * clip(uu * .85 + .12, 0, 1))) * (1 - uu ** 2.6) + .004; Tk = t * (.7 + .5 * np.sin(np.pi * uu)) * (1 - uu ** 2.2) + .003; an = np.arange(m) / m * 6.283
        x, y = np.cos(an), np.sin(an); y = np.where(y > 0, np.maximum(y, 0) ** .8 + .25 * (abs(x) < .1), -(-np.minimum(y, 0)) * .55); w_ = C[:, None] + B[:, None] * (x * W[:, None])[..., None] + O[:, None] * (y * Tk[:, None])[..., None]
        N = unit(B[:, None] * (np.cos(an) * .8)[None, :, None] + O[:, None] * np.sin(an)[None, :, None] + T[:, None] * .12); i = np.arange(n * m).reshape(n, m); j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[:-1], j[1:], i[1:]], -1).reshape(-1, 3)
        band = .30 * np.exp(-((uu - .40) / .13) ** 2); c = (.46 + .30 * uu + band)[:, None] * (.74 + .26 * (np.sin(an) > -.1)) * (.86 + .16 * np.cos(an * 4 + seed)); w_, N, c = w_.reshape(-1, 3), N.reshape(-1, 3), c.reshape(-1)
        nn = np.cross(w_[F[:, 1]] - w_[F[:, 0]], w_[F[:, 2]] - w_[F[:, 0]]); bad = (nn * N[F].mean(1)).sum(1) < 0; F[bad] = F[bad][:, ::-1]; return w_, F, N, clip(c, 0, 1)
    def shell(az, y, o=0.):                                 # a point on the head: az 0 = front, + = his left (+X is his right hand side in the picture from the front ... only the look counts)
        n = 3.1; d = A([np.sin(az), -np.cos(az)]); r = (.62 + o) / (abs(d[0]) ** n + abs(d[1]) ** n) ** (1 / n); k = 1 if y < .42 else np.sqrt(max(0, 1 - ((y - .42) / .2) ** 2)) * .35 + .65; return A([d[0] * r * k, y, d[1] * r * k])
    def locks():
        r = np.random.default_rng(12); L = []; J = lambda k: r.uniform(-k, k)
        def fall(a, y0, y1, out, flare, w, t, turn=.12):    # runs down over the head, the tip stands off
            o, q = A([np.sin(a), 0, -np.cos(a)]), a + turn; e = A([np.sin(q), 0, -np.cos(q)]); L.append((shell(a, y0, .0), shell((a + q) / 2, (y0 + y1) / 2 + .10, .02) + o * out, shell(q, y1, .02) + e * flare, w, t))
        for i in range(15): a = np.pi + (i - 7) * .19 + J(.04); fall(a, .10 + J(.05), -.52 - .13 * (i % 2) - .05 * r.random(), .10, .08 + .10 * (i % 2), .15, .07, J(.15))   # nape
        for i in range(17): a = np.pi + (i - 8) * .245 + J(.05); fall(a, .36 + J(.03), -.22 - .14 * (i % 2) + J(.05), .19, .24 + .13 * (i % 2), .185, .095, .10 + J(.1))          # sides and back
        for i in range(15): a = np.pi + (i - 7) * .29 + J(.07); fall(a, .55, .10 - .12 * (i % 2) + J(.05), .25, .34 + .16 * (i % 2), .20, .11, .14 + J(.1))                        # above it, wilder
        for i in range(12):                                 # crown: up, over and down again
            a = i * 6.283 / 12 + .2 + J(.1); o = A([np.sin(a), 0, -np.cos(a)]); k = 1. if np.cos(a) < .5 else .7; L.append((A([.03, .60, .06]) + o * .10, A([.03, .98 + J(.05), .06]) + o * .34, A([.05, .62 + .1 * (i % 2) + J(.05), .06]) + o * (.72 + .13 * (i % 2)) * k, .19, .11))
        for a, h, o_, w in ((2.6, .42, .40, .13), (3.5, .50, .34, .14), (4.4, .38, .42, .12), (1.7, .34, .36, .11), (5.6, .30, .20, .10)):                                                 # cowlicks that stand up
            o = A([np.sin(a), 0, -np.cos(a)]); L.append((A([.02, .64, .08]) + o * .12, A([.02, .84 + h * .45, .08]) + o * .16, A([.04, .66 + h, .08]) + o * o_, w, .08))
        return L
    def fringe():                                           # falls over the forehead, parted a little right of the middle, eyes stay free
        L = []
        for x0, x1, y1, w in ((-.50, -.66, -.16, .13), (-.40, -.52, .10, .135), (-.27, -.36, .20, .13), (-.13, -.20, .13, .12), (.02, -.05, .24, .11), (.14, .27, .22, .12), (.28, .43, .13, .13), (.42, .58, .06, .13), (.52, .67, -.20, .13)):
            L.append(((x0 * .72, .62, -.34), (x0 * 1.0 + .03, .60, -.80), (x1, y1, -.665 + .16 * max(0, abs(x1) - .42) * 3), w, .06))
        for x0, x1, y1, w in ((-.33, -.10, .40, .12), (.10, .30, .38, .12), (-.12, .12, .42, .11)): L.append(((x0 * .6, .66, -.2), (x0, .82, -.62), (x1, y1, -.74), w, .07))
        for s in (-1, 1): L.append(((s * .56, .42, -.22), (s * .74, .2, -.36), (s * .66, -.36, -.36), .11, .055)); L.append(((s * .58, .36, -.02), (s * .78, .1, -.12), (s * .70, -.42, -.12), .13, .06))
        return L
    def h_hair():
        cap_ = field(lambda P: (np.maximum(np.maximum(headd(P, .03), -(P[1] + .02 - .52 * (P[2] < -.3) * 0) + 0), -(box(P, (0, .02, -.72), (.64, .42, .34), .1))), .5), (-.8, -.2, -.8), (.8, .8, .8), 60, 600, .3)
        return join(cap_, *[lock(*q, i) for i, q in enumerate(locks() + [q for j, q in enumerate(fringe()) if j != 5])])
    S['h_hair'] = h_hair
    S['h_streak'] = lambda: join(*[lock(*q, 3) for q in (fringe()[5], ((.10, .665, -.1), (.17, .90, -.50), (.36, .60, -.80), .075, .06))])                                   # one bright lock: it lights up with his power
