"""Eli and Mom for voice1. eli() / mom() return a Char (see char_kit)."""
import math, numpy as np
from char_kit import *
from mathutils import Vector

def scale_eye(co, eye, k, r0=.040, r1=.085):
    for s in (1, -1):
        c = eye * np.array([s, 1, 1]); d = np.linalg.norm(co - c, axis=1); w = ss(r1, r0, d)[:, None]; co = co + (co - c) * (k - 1) * w
    return co

def eli_sculpt(B, co, eye, er, head):
    x, y, z = co.T; ax = np.abs(x); sg = np.sign(x)
    co = scale_eye(co, eye, 1.07); er *= 1.07
    nose = np.exp(-(np.linalg.norm((co - np.array([0, -.140, 1.418])) / np.array([.030, .040, .026]), axis=1)) ** 2)[:, None]
    co = co + nose * (np.array([0, -.118, 1.424]) - co) * np.array([.26, .34, .20])
    ch = np.exp(-(((ax - .070) / .026) ** 2 + ((z - 1.408) / .024) ** 2)) * ss(.02, -.05, y) * head
    co = co + np.stack([sg * .0055 * ch, -.0045 * ch, -.001 * ch], 1)
    low = ss(1.40, 1.335, z) * head; co = co + np.stack([0 * x, .004 * low, .010 * low], 1)       # shorter chin = younger
    lipw = infs(B, 47, 48) | (np.exp(-((z - 1.383) / .014) ** 2) * (y < -.10) > .5); k = np.exp(-((z - 1.386) / .020) ** 2) * ss(.07, .045, ax) * (y < -.07) * head
    co = co + np.stack([-x * .10 * k, 0 * x, 0 * x], 1)
    ear = infs(B, 29)[:, None]; piv = np.stack([sg * .100, 0 * x + .0, 0 * x + 1.45], 1); co = co + ear * (piv - co) * .08
    return co, eye, er

def mom_sculpt(B, co, eye, er, head):
    x, y, z = co.T; ax = np.abs(x); sg = np.sign(x)
    co = scale_eye(co, eye, .87); er *= .87
    nose = np.exp(-(np.linalg.norm((co - np.array([0, -.140, 1.418])) / np.array([.032, .042, .034]), axis=1)) ** 2)[:, None]
    co = co + nose * (np.array([0, -.122, 1.424]) - co) * np.array([.36, .22, .10])
    jaw = 1.35 * np.exp(-((z - 1.385) / .038) ** 2) * ss(.045, .085, ax) * ss(.03, -.03, y) * head; co = co + np.stack([-sg * .007 * jaw, 0 * x, 0 * x], 1)
    low = ss(1.425, 1.335, z) * head; co = co + np.stack([0 * x, -.002 * low, -.017 * low], 1)
    cb = np.exp(-(((ax - .074) / .020) ** 2 + ((z - 1.428) / .014) ** 2)) * ss(.0, -.05, y) * head; co = co + np.stack([sg * .003 * cb, -.003 * cb, .002 * cb], 1)
    ear = infs(B, 29)[:, None]; piv = np.stack([sg * .100, 0 * x, 0 * x + 1.45], 1); co = co + ear * (piv - co) * .34
    return co, eye, er

def make_prop(kb, kx, ky, hk, g, zp=1.300):
    """kb = body height factor, kx/ky = body width/depth, hk = head factor, g = overall size"""
    def P(c):
        c = np.asarray(c, float); x, y, z = c.T; t = ss(1.262, 1.332, z)
        sx = kx + (hk - kx) * t; sy = ky + (hk - ky) * t
        zz = np.where(z < zp, zp * kb - (zp - z) * kb, zp * kb + (z - zp) * hk); yy = y * sy
        return np.stack([x * sx, yy, zz], 1) * g
    return P

HL_Y = [-.20, -.128, -.105, -.080, -.055, -.040, -.012, .005, .030, .045, .20]
def hairline(zs):
    def f(p): return p[:, 2] > np.interp(p[:, 1], HL_Y, zs)
    return f

def grow(C, roots, nrm, dirf, lenf, steps=9, off=.004, lift=.6, grav=.25, rng=None):
    """guide curves that leave the scalp and follow dirf, never inside the head"""
    out = []
    for p, n in zip(roots, nrm):
        L = lenf(p); d = dirf(p, n); q = p.copy(); pts = [q.copy()]; jit = rng.normal(0, 1, 3)
        for k in range(steps):
            t = (k + 1) / steps; v = d + n * lift * (1 - t) ** 1.5 + np.array([0, 0, -1]) * grav * t + jit * .16 * t; v /= np.linalg.norm(v); q = q + v * L / steps
            h = C.bvh.find_nearest(Vector(q)); hp = np.array(h[0]); hn = np.array(h[1]); s = (q - hp).dot(hn); mn = off * min(1, t * 2.5)
            if s < mn: q = hp + hn * mn
            pts.append(q.copy())
        out.append(np.array(pts))
    return np.array(out)

def fill(C, guides, roots, clump=.8, seed=3, wild=.0016, lenvar=.25):
    rng = np.random.default_rng(seed); kd = KDTree(len(guides)); [kd.insert(Vector(g[0]), i) for i, g in enumerate(guides)]; kd.balance(); k = guides.shape[1]; t = np.linspace(0, 1, k)[:, None]; out = []
    for r in roots:
        nn = kd.find_n(Vector(r), 3); i = nn[0][1]; g = guides[i]; o = guides[nn[1][1]]; w = .30 * max(0, 1 - (nn[1][2] - nn[0][2]) / .008)
        a = r + (g - g[0]) * (1 - w) + (o - o[0]) * w; c = a + (g - a) * (clump * ss(0, .9, t)) + rng.normal(0, wild, (1, 3)) * t + rng.normal(0, wild * .3, (k, 3)) * t
        s = 1 - lenvar * rng.random() ** 2; idx = np.linspace(0, (k - 1) * s, k); lo = np.floor(idx).astype(int).clip(0, k - 2); f = (idx - lo)[:, None]; out.append(c[lo] * (1 - f) + c[lo + 1] * f)
    return out

def eli(quality=1.):
    P = make_prop(.735, .77, .84, 1.0, 1.10)
    must = lin('#c4861c'); dark = lin('#7a4a10')
    skin = skin_mat('eli_skin', lin('#e8b596'), lin('#c26a62'), lin('#dd7f68'), freckle=.95, sss=.14, hair=lin('#5a3a22'))
    def cov(p, fs):
        x, y, z = abs(p[0]), p[1], p[2]
        return (p[0] > .01 and z < .13) or (fs & {258, 256, 257} and z > .135) or (fs & {259, 260, 263} and np.hypot(p[0], p[1]) > .105) or (fs & {262} and z > .95)
    C = build_char('eli', dict(sculpt=eli_sculpt, flat_chest=True, prop=P, skin=skin, iris=lin('#58713f'), iris_r=.0192, covered=cov, blush=1., lips=.62, lash_len=.0060, lashes=54, liner=.55, scalp=lambda c: ss(1.545, 1.575, c[:, 2] + .35 * np.maximum(0, c[:, 1] + .04)),
                               brow=dict(x=(.017, .077), z=.0350, arch=.0055, drop=.0065, h=.0052, n=420, len=.0088, r=.00034), brow_col=lin('#6b4526')))
    cloth = mat('eli_flannel', must, .85, tex='cotton_jersey', scale=5, sheen=.35, tint=dict(lo=.25, hi=.75, a=.72, b=1.15), nor=.7, wrinkle=.006)
    pipe = mat('eli_piping', lin('#efe0bd'), .8); btn = mat('eli_btn', lin('#5a3413'), .3)
    # trousers first, top over it
    garment(C, 'eli_trousers', lambda p, fs: bool(fs & {258, 256, 257}) and p[2] > .125 and p[2] < 1.0, lambda p: .010 + .013 * ss(.80, .55, p[2]) + .006 * ss(.35, .15, p[2]), cloth, smooth=26, thick=.0025)
    for l in boundary_loops(C.last[1]):
        q = C.last[0][l]
        if len(l) > 8 and q[:, 2].mean() < .3: trim(C, 'eli_cuff', q, .0042, pipe)
    garment(C, 'eli_top', lambda p, fs: bool(fs & {258, 259, 260, 263, 262, 6}) and p[2] > .905 and not (fs & {262} and p[2] < .915) and (6 not in fs or p[2] < 1.272), lambda p: .013 + .012 * ss(1.15, .95, p[2]) + .007 * ss(.13, .22, abs(p[0])), cloth, smooth=30,
            hem=[(.86, .150, .112, -.012), (.82, .157, .118, -.012), (.785, .162, .122, -.012)], thick=.003)
    top = C.last
    for l in boundary_loops(top[1]):
        q = top[0][l]; zc = q[:, 2].mean(); trim(C, 'eli_trim', q, .0042 if zc < 1.2 else .0045, pipe)
    zt = 1.24
    patch(C, 'eli_placket', [(-.011, .795), (.011, .795), (.011, zt), (-.011, zt)], top, cloth, th=.0022, res=.005, lift=.0012)
    for s in (1, -1): patch(C, 'eli_collar', [(s * .004, 1.228), (s * .046, 1.186), (s * .074, 1.232), (s * .066, 1.272), (s * .046, 1.274)], top, cloth, th=.0045, res=.004, lift=.004)
    patch(C, 'eli_pocket', [(.036, 1.075), (.086, 1.075), (.086, 1.135), (.036, 1.135)], top, cloth, th=.0024, res=.005, lift=.001); pass
    buttons(C, [(0, z, .004) for z in (1.205, 1.125, 1.045, .965, .885)], top, btn, r=.0068)
    # one sock (left foot), right foot bare
    sock = mat('eli_sock', lin('#d8d3c6'), .9, tex='knitted_fleece', scale=9, tint=dict(lo=.2, hi=.8, a=.7, b=1.1), nor=1.)
    garment(C, 'eli_sock', lambda p, fs: p[0] > .01 and p[2] < .165 and bool(fs & {257, 288, 316, 317, 318, 319, 320, 321, 322}), lambda p: .0050, sock, smooth=8, thick=.002, folds=.004)
    # hair: tousled, swept to one side
    rng = np.random.default_rng(5); inside = hairline([1.543, 1.543, 1.534, 1.512, 1.482, 1.462, 1.492, 1.494, 1.440, 1.412, 1.405]); crown = np.array([-.018, .048, 1.612])
    gr, gn = scalp_points(C, int(620), inside, 11)
    def dirf(p, n):
        f = p - crown; f[2] *= .4; f /= np.linalg.norm(f) + 1e-6; front = ss(.03, -.07, p[1]); topz = ss(1.53, 1.585, p[2]); sweep = np.array([.95 + 5 * max(0, .03 - p[0]) * 1.5, -.75, -.05]); v = f * (1 - .75 * front * topz) + sweep * front * topz * .95
        w = 2 * math.pi * (math.sin(p[0] * 91) + math.sin(p[1] * 77) + math.sin(p[2] * 83)); v = v + .26 * np.array([math.sin(w), math.cos(w), 0]); v -= n * v.dot(n) * .8; return v / np.linalg.norm(v)
    def lenf(p):
        topz = ss(1.50, 1.585, p[2]); fr = ss(.0, -.08, p[1]); return (.026 + .046 * topz + .016 * fr * topz) * rng.uniform(.8, 1.25)
    G = grow(C, gr, gn, dirf, lenf, steps=9, off=.007, lift=1.05, grav=.42, rng=rng)
    rr, _ = scalp_points(C, int(26000 * quality), inside, 12)
    strands(C, 'eli_hair', fill(C, G, rr, clump=.80, wild=.0022), hair_mat('eli_hairm', lin('#5a4029')), r=.00036)
    return C

MOM_HL = [1.550, 1.550, 1.543, 1.528, 1.500, 1.468, 1.490, 1.492, 1.440, 1.412, 1.405]
def mom(quality=1., coat=True):
    P = make_prop(1.0, 1.0, .98, .86, 1.06)
    skin = skin_mat('mom_skin', lin('#e2ab8a'), lin('#ab4a4a'), lin('#d2755f'), freckle=.20, sss=.12, hair=lin('#24150f'))
    def cov(p, fs):
        x, y, z = abs(p[0]), p[1], p[2]
        return (z < .06) or (fs & {258, 256, 257} and z > .12) or (fs & {259, 260, 263} and np.hypot(p[0], p[1]) > .115) or (fs & {262} and z > .95)
    C = build_char('mom', dict(sculpt=mom_sculpt, prop=P, skin=skin, iris=lin('#5c6b3c'), iris_r=.0155, covered=cov, blush=.7, lips=.85, lash_len=.0088, lashes=64, liner=.85, scalp=lambda c: ss(-.004, .016, c[:, 2] - np.interp(c[:, 1], HL_Y, MOM_HL) - .014 * bump(np.abs(c[:, 0]), .062, .02) * ss(-.05, -.08, c[:, 1])),
                               brow=dict(x=(.018, .076), z=.0300, arch=.0062, drop=.0060, h=.0034, n=330, len=.0075, r=.00026), brow_col=lin('#2a1b14')))
    scr = mat('mom_scrubs', lin('#3f7f86'), .8, tex='cotton_jersey', scale=5, tint=dict(lo=.25, hi=.75, a=.75, b=1.1), nor=.5, wrinkle=.005)
    wool = mat('mom_wool', lin('#2a3246'), .95, tex='poly_wool_herringbone', scale=4.2, sheen=.55, tint=dict(lo=.1, hi=.7, a=.55, b=1.45), nor=.8, wrinkle=.0045)
    knit = mat('mom_knit', lin('#a51d1f'), .95, tex='knitted_fleece', scale=3.2, sheen=.5, tint=dict(lo=.1, hi=.6, a=.35, b=1.35), nor=2.2, wrinkle=.004)
    shoe = mat('mom_shoe', lin('#d9d6d0'), .55); btn = mat('mom_btn', lin('#1a130e'), .25)
    garment(C, 'mom_trousers', lambda p, fs: bool(fs & {258, 256, 257}) and .105 < p[2] < (.74 if coat else 1.0), lambda p: .007 + .012 * ss(.6, .2, p[2]), scr, smooth=20, thick=.0025)
    garment(C, 'mom_scrubtop', lambda p, fs: bool(fs & {258, 259, 260, 263}) and p[2] > (1.12 if coat else .90) and abs(p[0]) < .21 and not (p[1] < .0 and p[2] > 1.205 + abs(p[0]) * 1.2), lambda p: .009, scr, smooth=14, thick=.002)
    garment(C, 'mom_shoes', lambda p, fs: p[2] < .085 and bool(fs & {288, 316, 317, 318, 319, 320, 321, 322}), lambda p: .0125, shoe, smooth=10, thick=.005, folds=0)
    if coat:
        garment(C, 'mom_coat', lambda p, fs: bool(fs & {258, 259, 260, 263, 262}) and p[2] > .87 and not (fs & {258} and p[2] < .90) and not (p[1] < -.01 and p[2] > 1.235 + abs(p[0]) * .7), lambda p: .021 + .006 * ss(.13, .22, abs(p[0])) + .010 * bump(p[2], 1.02, .07), wool, smooth=46, folds=.012,
                hem=[(.84, .178, .134, -.012), (.76, .188, .142, -.012), (.68, .196, .148, -.012), (.60, .203, .154, -.012), (.53, .209, .160, -.012)], thick=.006)
        ct = C.last
        patch(C, 'mom_front', [(-.045, .533), (.013, .533), (.013, 1.10), (.0, 1.17), (-.045, 1.17)], ct, wool, th=.005, res=.009, lift=.003)
        for s in (1, -1):
            patch(C, 'mom_lapel', [(s * .003, 1.075), (s * .072, 1.165), (s * .062, 1.182), (s * .080, 1.200), (s * .066, 1.250), (s * .036, 1.255)], ct, wool, th=.007, res=.005, lift=.007)
            patch(C, 'mom_pocket', [(s * .075, .845), (s * .145, .855), (s * .145, .880), (s * .075, .870)], ct, wool, th=.006, res=.006, lift=.003)
        buttons(C, [(-.022, z, .009) for z in (1.045, .955, .865, .775)], ct, btn, r=.0115)
    # scarf: a thick wrap + one hanging end
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False); 
    for k, (rx, ry, z, r, tl) in enumerate(((.066, .064, 1.290, .020, .012), (.084, .080, 1.262, .023, -.012))):
        pth = np.stack([rx * np.cos(a), .002 + ry * np.sin(a), z + tl * np.sin(a) + .004 * np.sin(3 * a + k)], 1); V, F = tube(pth, r * (1 + .10 * np.sin(5 * a + k * 2)), 14, True, .72); o = new_mesh(f'mom_scarf{k}', C.G(V), F, knit, V); C.skin(o, C.near_w(V, 12))
    zz = np.linspace(1.262, .985, 14); pth = np.stack([.030 + .010 * np.sin((1.245 - zz) * 12), -.080 - .046 * ss(1.245, 1.12, zz) + 0 * zz, zz], 1)
    V = []; F = []
    for i, p in enumerate(pth):
        w = .026 + .008 * i / 13; 
        for (sx, sy) in ((-1, -.3), (-.5, -1), (.5, -1), (1, -.3), (1, .3), (.5, 1), (-.5, 1), (-1, .3)): V.append((p[0] + sx * w, p[1] + sy * .008 + .004 * math.sin(sx * 4 + i * .5), p[2]))
        if i: b0 = (i - 1) * 8; F += [(b0 + k, b0 + (k + 1) % 8, b0 + 8 + (k + 1) % 8, b0 + 8 + k) for k in range(8)]
    F += [tuple(range(8)), tuple(range(13 * 8, 14 * 8))[::-1]]; V = np.array(V)
    if coat:
        c, FF, _, _ = ct; T = [(f[0], f[1], f[2]) for f in FF] + [(f[0], f[2], f[3]) for f in FF if len(f) == 4]; bv = BVHTree.FromPolygons([tuple(p) for p in c], T)
        for i in range(14):
            s = slice(i * 8, i * 8 + 8); h = bv.ray_cast(Vector((pth[i][0], -.6, pth[i][2])), Vector((0, 1, 0)))
            if h[0]: V[s, 1] += (h[0].y - .024) - pth[i][1]
    o = new_mesh('mom_scarf_end', C.G(V), F, knit, V); C.skin(o, C.near_w(V, 12)); b = o.modifiers.new('sub', 'SUBSURF'); b.render_levels = 2
    fr = []; rng = np.random.default_rng(2)
    for q in np.linspace(-1, 1, 26): p = np.array([pth[-1][0] + q * .032, V[13 * 8:, 1].mean(), pth[-1][2]]); fr.append(np.array([p + np.array([rng.normal(0, .002) * t, 0, -.032 * t]) for t in np.linspace(0, 1, 6)]))
    VV = []; FF = []
    for f in fr: v, g = tube(f, .0018, 5); FF += [tuple(i + len(VV) for i in q) for q in g]; VV += list(v)
    VV = np.array(VV); o = new_mesh('mom_fringe', C.G(VV), FF, knit, VV); C.skin(o, C.near_w(VV, 12))
    # hair: swept back into a bun, a few loose strands
    inside = None; bun = np.array([0, .066, 1.640]); base = np.array([0, .056, 1.600])
    hrng = np.random.default_rng(4)
    def inside(p):      # feathered, slightly M-shaped hairline
        h = p[:, 2] - np.interp(p[:, 1], HL_Y, MOM_HL) - .014 * bump(np.abs(p[:, 0]), .062, .02) * ss(-.05, -.08, p[:, 1]); a = np.arctan2(p[:, 0], -p[:, 1]); h = h + .0035 * np.sin(a * 9 + .6) + .0025 * np.sin(a * 21 + 1.9); return h > hrng.random(len(p)) ** 2.2 * .030 - .003
    def guide(p, n, k=11):
        out = []; 
        for t in np.linspace(0, 1, k):
            q = p * (1 - t) + base * t; q = q + np.array([0, 0, .055]) * math.sin(math.pi * t) * ss(-.02, -.12, p[1]) ; h = C.bvh.find_nearest(Vector(q)); hp, hn = np.array(h[0]), np.array(h[1]); out.append(hp + hn * (.001 + (.0085 + .012 * ss(1.50, 1.58, p[2])) * math.sin(math.pi * min(1, t * 1.25 + .02) * .5) ** .8))
        return np.array(out)
    gr, gn = scalp_points(C, 520, inside, 21); G = np.array([guide(p, n) for p, n in zip(gr, gn)]); rr, _ = scalp_points(C, int(30000 * quality), inside, 22); hm = hair_mat('mom_hairm', lin('#2c1a12'), .32)
    G[:, :, 0] += .0022 * np.sin(np.linspace(0, 7, 11) + G[:, :1, 0] * 60) * np.sin(np.linspace(0, math.pi, 11)); S = fill(C, G, rr, clump=.50, wild=.0013, lenvar=.05)
    rng = np.random.default_rng(9)
    for i in range(int(7000 * quality)):      # bun: coiled strands on a squashed ball
        a0 = rng.uniform(0, 6.28); lat = rng.normal(0, .55); R = .040 * rng.uniform(.84, 1.03); tilt = .5 * math.sin(a0 * 2) ; pts = []
        for t in np.linspace(0, 1, 11):
            a_ = a0 + 2.2 * t; l = lat + .5 * (t - .5) + .13 * math.sin(a_ * 3); pts.append(bun + R * np.array([math.cos(a_) * math.cos(l) * 1.08, math.sin(l) * .80, math.sin(a_) * math.cos(l) * 1.02]))
        S.append(np.array(pts))
    for s, y0, z0, L_, cu in ((1, -.070, 1.512, .085, .9), (1, -.060, 1.500, .060, 1.4), (-1, -.066, 1.508, .070, 1.2), (-1, -.056, 1.496, .095, .8)):    # a few fine loose strands at the temples
        for i in range(int(26 * quality) + 8):
            h = C.bvh.find_nearest(Vector((s * .1, y0 + rng.normal(0, .0025), z0 + rng.normal(0, .0025)))); p = np.array(h[0]); pts = []; e = rng.normal(0, 1, 2); ll = L_ * rng.uniform(.6, 1.05)
            for t in np.linspace(0, 1, 13):
                q = p + np.array([s * .004, .016 * math.sin(t * 2.6 * cu) + .003 * e[0] * t, -ll * t]); h2 = C.bvh.find_nearest(Vector(q)); hp, hn = np.array(h2[0]), np.array(h2[1]); pts.append(hp + hn * ((.0015 + .007 * math.sin(math.pi * min(1, t * .8))) + .0012 * e[1] * t))
            S.append(np.array(pts))
    # soft side-parted fringe: sweeps from the parting over the hairline to the ears and back (hides the hard edge)
    part = .022; frng = np.random.default_rng(31)
    for i in range(int(15000 * quality)):
        sd = 1 if frng.random() < .42 else -1; u = frng.random() ** .8; lock = math.floor(u * 9) / 9 * .7 + u * .3; x0 = part + sd * u * (.040 if sd > 0 else .070) * .9 + frng.normal(0, .0015); d = frng.random()
        a_ = np.array([x0, -.074 + .055 * d * d + .02 * abs(x0) / .1, 1.560 + .022 * d - .10 * max(0, abs(x0) - .045)]); c_ = np.array([sd * .100, .012, 1.497 + .012 * lock]); b_ = np.array([(x0 + sd * .098) * .5 + sd * .012, -.104, 1.519 + .020 * lock - .008 * (1 - d) + .004 * math.sin(lock * 23)]); e_ = np.array([sd * .060, .075, 1.575]); P_ = []
        jit = frng.normal(0, 1, 3) * .0011; lf = .0045 + .0085 * d + .0035 * math.sin(lock * 31) ** 2
        for t in np.linspace(0, 1, 15):
            q = (a_ * (1 - t / .72) ** 2 + 2 * b_ * (t / .72) * (1 - t / .72) + c_ * (t / .72) ** 2) if t < .72 else c_ + (e_ - c_) * ((t - .72) / .28); h2 = C.bvh.find_nearest(Vector(q)); hp, hn = np.array(h2[0]), np.array(h2[1]); P_.append(hp + hn * (.001 + lf * math.sin(math.pi * min(1, t * 1.5 + .04) * .5) * (1 - .45 * t)) + jit * t)
        S.append(np.array(P_))
    strands(C, 'mom_hair', S, hm, r=.00034)
    return C
