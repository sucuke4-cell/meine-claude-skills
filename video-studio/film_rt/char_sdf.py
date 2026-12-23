"""film_rt/char_sdf.py - own Roblox-style characters with soft edges: body, clothes, hands and hair from signed distance fields (numpy) -> smooth meshes with skin weights for three.js.
python char_sdf.py ada|finn   ->  rt/<name>.bin + .json     z up, looks to -y"""
import numpy as np, json, sys, os, math
from skimage.measure import marching_cubes
OUT = os.environ.get('FILM3D_WORK', '/home/user/p1work') + '/rt'
A = np.array; cl = np.clip
def smin(a, b, k): h = cl(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ss(a, b, x): t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
L = lambda p: np.sqrt((p ** 2).sum(-1))
def ell(p, c, r): q = (p - A(c)) / A(r); k = L(q); return (k - 1) * min(r)
def supr(p, c, r, n=3.):   # rounded block
    q = np.abs((p - A(c)) / A(r)); f = (q ** n).sum(-1) ** (1 / n); return (f - 1) * min(r)
def rbox(p, c, h, r, R=None):
    q = p - A(c); q = q @ R if R is not None else q; q = np.abs(q) - (A(h) - r); return L(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def cap(p, a, b, ra, rb=None):
    a, b = A(a, float), A(b, float); rb = ra if rb is None else rb; d = b - a; t = cl(((p - a) @ d) / (d @ d), 0, 1); return L(p - a - t[..., None] * d) - (ra + (rb - ra) * t)
def limb(p, a, b, ha, hb, r=.5, side=(0, 1, 0), n=4.):   # segment with a rounded-square section
    a, b = A(a, float), A(b, float); d = b - a; Ln = np.linalg.norm(d); w = d / Ln; u = np.cross(w, side); u /= np.linalg.norm(u); v = np.cross(w, u); q = p - a; t = (q @ w) / Ln; h = ha + (hb - ha) * cl(t, 0, 1)
    f = (np.abs(q @ u) ** n + np.abs(q @ v) ** n) ** (1 / n) - h; return smax(f, (np.abs(t - .5) - .5) * Ln - ha * .55, ha * .9)
def noise(p, s, seed=0): p = p * s + seed * 7.13; return (np.sin(p[..., 0] * 1.7 + 1.3 * np.sin(p[..., 1] * 1.1 + 2)) + np.sin(p[..., 1] * 1.9 + 1.1 * np.sin(p[..., 2] * 1.3)) + np.sin(p[..., 2] * 1.6 + 1.2 * np.sin(p[..., 0] * 1.4 + 4))) / 3
def mirror(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q

# classic Roblox block figure: leg 1x1x2, torso 2x1x2, arm 1x1x2 units, round cylinder head on top; no nose, ears or fingers. U = one unit in metres.
SPEC = dict(ada=dict(U=.236, hr=.70, hh=.66, scarf=True, seed=3), finn=dict(U=.182, hr=.78, hh=.72, scarf=False, seed=8), gil=dict(U=.285, hr=.70, hh=.66, scarf=False, seed=5),
    nora=dict(U=.226, hr=.72, hh=.67, scarf=False, seed=4, bob=True, long=True, pj=True), nora_home=dict(U=.226, hr=.72, hh=.67, scarf=False, seed=4, bob=True, long=True, pj=True, slip=True), teddy=dict(U=.168, hr=.82, hh=.76, scarf=False, seed=9, curl=True, pj=True, slip=True),
    mom=dict(U=.272, hr=.70, hh=.66, scarf=False, seed=12, bob=True, long=True, pj=True, slip=True), post=dict(U=.285, hr=.70, hh=.66, scarf=False, seed=15, pj=True),
    juno=dict(U=.236, hr=.72, hh=.67, scarf=True, seed=21), brakk=dict(U=.315, hr=.66, hh=.62, scarf=False, seed=33))   # fighters of episodes/practice1 (skill wordless-action-film)

def build(name):
    s = SPEC[name]; U = s['U']; ada = s.get('bob', name == 'ada'); pj, curl = s.get('pj'), s.get('curl'); R_, Hh = s['hr'] * U, s['hh'] * U; nz = 4.02 * U; Hc, Hr = A([0, -.02 * U, nz + .12 * U + Hh]), A([R_, R_, Hh]); hz = 1.52 * U; lx, ax_ = .51 * U, 1.56 * U
    sh, el, wr, hip, kn, an = (A(v) * U for v in ((1.52, 0, 3.66), (1.56, .02, 3.02), (1.56, 0, 2.42), (.51, 0, 1.92), (.51, 0, 1.06), (.51, .02, .34))); hd, hv, hu = A([0, 0, -1.]), A([0, -1., 0]), A([1., 0, 0]); hk = 1.; ex, ez, er = .4 * R_, Hc[2] - .03 * U, .188 * U * s['hr'] / .70
    ex = .40 * R_; W = lambda a, b, c: wr + (hv * a + hu * b + hd * c)
    def box(p, x, y, z, r):   # x/y/z = (from, to) in units, soft edges
        c, h = A([(a + b) / 2 for a, b in (x, y, z)]) * U, A([(b - a) / 2 for a, b in (x, y, z)]) * U; return rbox(p, c, h, r * U)
    def head0(p):
        q = p - Hc; r = .27 * U; a = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) - (R_ - r); b = np.abs(q[:, 2]) - (Hh - r); return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
    surf_y = lambda f, x, z: next((y for y in np.arange(-.40, 0, .0005) if f(A([[x, y, z]]))[0] < 0), -.1)
    eyc = A([ex, surf_y(head0, ex, ez) + er * .30, ez]); mz_ = Hc[2] - .34 * U * s['hh'] / .66
    def head(p):
        d = head0(p); return smin(d, cap(p, (0, 0, nz - .2 * U), (0, 0, nz + .3 * U), .30 * U), .02)
    def hand(p): return box(mirror(p), (1.10, 2.02), (-.46, .46), (1.98, 2.52), .13)
    def wob(p, k=1.): return k * (.0030 * noise(p, 22, 1) + .0016 * noise(p, 47, 4))
    def coat0(p, off=0.):
        z = p[:, 2] / U; fl = ss(2.5, 1.5, z) * (.35 if pj else 1); q = p.copy(); q[:, 0] /= 1 + .055 * fl; q[:, 1] /= 1 + .16 * fl; d = box(q, (-1.03, 1.03), (-.56, .56), (1.0, 4.04), .17); th = p[:, 0] * 46 / (U / .236); return d - fl * (np.cos(th + 1.2 * np.sin(p[:, 0] * 21)) * .0055 + np.cos(p[:, 1] * 60) * .003) + off
    def coat(p):
        d = coat0(p) - wob(p); w = np.exp(-((p[:, 2] / U - 2.55) / .28) ** 2); d -= .0034 * w * np.sin(p[:, 2] * 105 + np.abs(p[:, 0]) * 34 + 3 * noise(p, 12)); q = mirror(p); d -= .0042 * np.exp(-(L(q - A([.95, -.3, 3.3]) * U) / (.42 * U)) ** 2) * np.sin((q @ A([.7, .1, .7])) * 125)   # pull folds at waist and armpit
        d = smax(d, -smax(coat0(p, .013), p[:, 2] - hz - .55 * U, .004), .004); d = smax(d, hz - p[:, 2], .006); fr = p[:, 1] < 0
        return d - .0045 * ss(.150 * U, .125 * U, np.abs(p[:, 0] - .05 * U)) * fr + .0022 * np.exp(-((p[:, 2] - hz - .10 * U) / .0022) ** 2)
    def sleeve(p):
        q = mirror(p); z = q[:, 2] / U; d = box(q, (1.045, 2.09), (-.52, .52), (2.28, 4.02), .19) - wob(p); k = np.exp(-((z - 3.02) / .20) ** 2); d -= .0052 * k * np.sin(q[:, 2] * 150 + 5 * noise(p, 13) + q[:, 1] * 22) + .0030 * np.exp(-((z - 2.50) / .10) ** 2) * np.sin(q[:, 2] * 210 + q[:, 0] * 30)
        d -= .0045 * ss(2.48, 2.46, z); d = smax(d, -box(q, (1.12, 2.01), (-.445, .445), (1.6, 2.45), .10), .004); return smax(d, 2.29 * U - q[:, 2], .006)
    def pockets(p): q = mirror(p); y = surf_y(coat0, .52 * U, 2.05 * U) / U; return np.minimum(box(q, (.26, .80), (y - .035, y + .06), (1.80, 2.22), .05), box(q, (.23, .83), (y - .065, y + .05), (2.17, 2.34), .035))
    def hood(p):   # thick collar around the head and the hood hanging on the back (Ada hooks it with the umbrella)
        q = p - A([0, .02 * U, nz + .085 * U]); r = np.sqrt((q[:, 0] / 1.12) ** 2 + q[:, 1] ** 2); ring = np.sqrt((r - .60 * U) ** 2 + (q[:, 2] / 1.05) ** 2) - .135 * U - .03 * U * ss(-.3 * U, .4 * U, q[:, 1]); bag = box(p, (-.60, .60), (.44, .98), (3.18, 4.16), .22); bag = smax(bag, -box(p, (-.44, .44), (.60, .84), (3.75, 4.6), .10), .02)
        return smin(ring, bag, .10 * U) - .0036 * np.sin(p[:, 0] * 80 + p[:, 2] * 50) * ss(0, .08, p[:, 1]) - wob(p)
    def collar(p):   # two soft collar tips around the neck
        q = p - A([0, .0, nz + .035 * U]); r_ = np.sqrt((q[:, 0] / 1.04) ** 2 + q[:, 1] ** 2); a = np.arctan2(np.abs(q[:, 0]), -q[:, 1]); w = .16 + .13 * np.exp(-((a - .45) / .30) ** 2); t = q[:, 2] / U; R0 = (.52 - t * .55) * U; d = np.maximum(np.abs(r_ - R0) - .030 * U, np.abs(t + w / 2 - .06) * U - w / 2 * U); return smax(d, (.10 - a) * .5 * U, .01) - .008 * U
    def pocket1(p): y = surf_y(coat0, .52 * U, 3.05 * U) / U; return np.minimum(box(p, (.30, .78), (y - .025, y + .05), (2.82, 3.25), .04), box(p, (.28, .80), (y - .040, y + .04), (3.19, 3.30), .025))
    def slip(p):   # soft slippers
        q = mirror(p); d = box(q, (.03, 1.0), (-.72, .52), (.03, .42), .19); return np.minimum(smax(d, -box(q, (.12, .90), (-.36, .40), (.30, .9), .08), .02), box(q, (.0, 1.03), (-.75, .54), (.0, .10), .045))
    def scarf(p):
        q = p - A([0, -.01 * U, nz + .11 * U]); a = np.arctan2(q[:, 0], -q[:, 1]); r = np.sqrt((q[:, 0] / 1.05) ** 2 + q[:, 1] ** 2); d = 9 + 0 * r
        for z0, R0, ph in ((-.045, .665, 0), (.055, .625, 2.)): d = smin(d, np.sqrt((r - R0 * U) ** 2 + ((q[:, 2] - z0 * U - .010 * np.sin(a + ph)) / 1.2) ** 2) - .112 * U - .0024 * np.sin(a * 11 + ph + q[:, 2] * 60), .006)
        y0 = -.66 * U; t = (nz - p[:, 2]) / U; e = p.copy(); e[:, 0] -= (.36 + .05 * np.sin(t * 3)) * U; e[:, 1] -= y0 + .02 * U * np.sin(t * 5); e = rbox(e, (0, 0, nz - .42 * U), A([.155, .042, .50]) * U, .04 * U); e -= .0014 * np.sin(p[:, 0] * 330); return smin(d, smin(e, ell(p, A([.34, -.70, 4.06]) * U, A([.17, .12, .15]) * U), .015), .012)
    def pants(p): q = mirror(p); z = p[:, 2] / U; return smin(box(q, (.03, .99), (-.47, .47), (.40, 2.0), .11), box(p, (-.99, .99), (-.47, .47), (1.8, 2.3), .11), .01) - wob(p, 1.2) - .0040 * np.exp(-((z - 1.08) / .17) ** 2) * np.sin(p[:, 2] * 140 + p[:, 0] * 25)
    def boots(p):
        q = mirror(p); d = smin(box(q, (.0, 1.02), (-.50, .52), (.03, .84), .13), box(q, (.0, 1.02), (-.74, .52), (.03, .40), .17), .07 * U); d = smax(d, -box(q, (.07, .95), (-.44, .46), (.72, 1.2), .08), .004); so = box(q, (-.015, 1.035), (-.775, .545), (.0, .115), .05); rim = np.maximum(box(q, (-.02, 1.04), (-.53, .55), (.70, .845), .06), -box(q, (.07, .95), (-.44, .46), (.60, 1.2), .08)); return smin(np.minimum(d, so), rim, .003)
    K = U / .236; b_ = lambda x, y, z: [tuple(v * U for v in x), tuple(v * U for v in y), tuple(v * U for v in z)]
    parts = [('skin', head, [(-R_ - .02, R_ + .02), (-R_ - .03, R_ + .02), (nz - .25 * U, Hc[2] + Hh + .02)], .0056 * K), ('skin', hand, b_((-2.2, 2.2), (-.6, .6), (1.85, 2.65)), .0066 * K), ('coat', coat, b_((-1.3, 1.3), (-.8, .8), (1.4, 4.2)), .0066 * K), ('coat', sleeve, b_((-2.25, 2.25), (-.7, .7), (2.15, 4.2)), .0066 * K), ('coat', pockets, b_((-1, 1), (-.85, -.4), (1.7, 2.45)), .0050 * K), ('coat', hood, b_((-1.05, 1.05), (-1.0, 1.15), (3.05, 4.45)), .0064 * K), ('pants', pants, b_((-1.15, 1.15), (-.65, .65), (.3, 2.45)), .0085 * K), ('boots', boots, b_((-1.2, 1.2), (-.95, .7), (-.1, 1.05)), .0062 * K)]
    if pj: parts = [q for q in parts if q[1] not in (hood, pockets)]; parts += [('coat', collar, b_((-.95, .95), (-.95, .95), (3.6, 4.35)), .0050 * K), ('coat', pocket1, b_((.2, .9), (-.85, -.4), (2.7, 3.4)), .0042 * K)]
    if s.get('slip'): parts = [q for q in parts if q[1] is not boots]; parts.append(('boots', slip, b_((-1.2, 1.2), (-.95, .7), (-.1, .65)), .0056 * K))
    if s['scarf']: parts.append(('scarf', scarf, b_((-1.0, 1.0), (-1.0, .95), (2.95, 4.5)), .0052))
    fs = [f for _, f, _, _ in parts]
    # ---------------- bones
    J = ['hips', 'spine', 'chest', 'neck', 'head', 'shL', 'elL', 'wrL', 'fiL', 'ftL', 'thL', 'shR', 'elR', 'wrR', 'fiR', 'ftR', 'thR', 'hipL', 'knL', 'anL', 'hipR', 'knR', 'anR']; mx = A([-1, 1, 1.]); sp = lambda k: A([0, 0, hip[2] + (nz - hip[2]) * k])
    pos = dict(hips=sp(0), spine=sp(.30), chest=sp(.58), neck=sp(1), head=A([0, 0, nz + .10 * U])); par = dict(hips=None, spine='hips', chest='spine', neck='chest', head='neck')
    f0, f1, t0 = W(0, 0, .066), W(0, 0, .088), W(.026, .002, .022)
    for sd, m in (('R', mx), ('L', A([1, 1, 1.]))):   # character looks to -y: its left hand is at +x
        for n_, v, pa in (('sh', sh, 'chest'), ('el', el, 'sh'), ('wr', wr, 'el'), ('fi', f0, 'wr'), ('ft', f1, 'fi'), ('th', t0, 'wr'), ('hip', hip, 'hips'), ('kn', kn, 'hip'), ('an', an, 'kn')): pos[n_ + sd] = v * m; par[n_ + sd] = pa if pa in ('chest', 'hips') else pa + sd
    ix = {j: i for i, j in enumerate(J)}
    def weights(v, mat, f):
        n = len(v); w = np.zeros((n, len(J))); S_ = np.where(v[:, 0] >= 0, 1, -1); q = mirror(v)
        def side(b, val): w[S_ > 0, ix[b + 'L']] += val[S_ > 0]; w[S_ < 0, ix[b + 'R']] += val[S_ < 0]
        if f is head: k = ss(nz - .0, nz + .02, v[:, 2]); w[:, ix['head']] = k; w[:, ix['neck']] = 1 - k; return w
        if f is hood or f is collar: w[:, ix['chest']] = 1; return w
        if f is scarf: k = ss(nz - .03, nz + .04, v[:, 2]) * .35; w[:, ix['neck']] = k; w[:, ix['chest']] = 1 - k; return w
        if f is hand: side('wr', np.ones(n)); return w
        if f is sleeve: e1 = ss(el[2] + .16 * U, el[2] - .16 * U, v[:, 2]); side('sh', 1 - e1); side('el', e1); return w
        def leg(val): kz = ss(kn[2] + .20 * U, kn[2] - .20 * U, v[:, 2]); az = 0 * kz; side('hip', val * (1 - kz)); side('kn', val * kz * (1 - az)); side('an', val * kz * az)
        if f is boots or f is slip: az = ss(an[2] + .30 * U, an[2] - .02 * U, v[:, 2]); side('an', az); side('kn', 1 - az); return w
        if f is pants: up = ss(hip[2] - .10 * U, hip[2] + .16 * U, v[:, 2]); leg(1 - up); w[:, ix['hips']] += up; return w
        b = np.ones(n); z = v[:, 2]; k1, k2 = ss(pos['spine'][2] - .06, pos['spine'][2] + .05, z), ss(pos['chest'][2] - .06, pos['chest'][2] + .05, z)
        sk = ss(hip[2] + .02, hz, z) * .50; lo = b * (1 - k1); w[:, ix['chest']] += b * k2; w[:, ix['spine']] += b * (k1 - k2 * k1 if False else np.maximum(k1 - k2, 0)); lf = np.maximum(b * (1 - np.maximum(k1, k2)), 0)
        for sgn, sd in ((1, 'L'), (-1, 'R')): w[:, ix['hip' + sd]] += lf * sk * (.5 + .5 * np.clip(v[:, 0] * sgn / .06, -1, 1))
        w[:, ix['hips']] += lf * (1 - sk); return w
    M = {}
    for mat, f, bb, h in parts:
        ax = [np.arange(a, b + h, h) for a, b in bb]; g = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); d = f(g).reshape([len(a) for a in ax]); v, t, _, _ = marching_cubes(d, 0., spacing=(h,) * 3); v = v + A([a[0] for a in ax])
        def grad(v, e=.0012): return np.stack([f(v + A(o) * e) - f(v - A(o) * e) for o in np.eye(3)], 1)
        for _ in range(2): n = grad(v); ln = np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; v = v - n / ln * np.clip(f(v)[:, None] / np.maximum(ln / .0024, .4), -h * .5, h * .5)
        n = grad(v); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; k = np.einsum('ij,ij->i', np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), n[t[:, 0]]); t[k < 0] = t[k < 0][:, ::-1]
        ao = np.ones(len(v))
        for q_, wt in ((.012, .35), (.035, .40), (.080, .40)):
            dmin = np.min([ff(v + n * q_) for ff in fs], 0); ao *= 1 - wt * cl(1 - dmin / q_, 0, 1)
        w = weights(v, mat, f); o4 = np.argsort(-w, 1)[:, :4]; w4 = np.take_along_axis(w, o4, 1); w4 /= w4.sum(1, keepdims=True) + 1e-9
        m = M.setdefault(mat, dict(v=[], n=[], t=[], ao=[], j=[], w=[], c=0)); m['v'].append(v); m['n'].append(n); m['t'].append(t + m['c']); m['ao'].append(ao); m['j'].append(o4); m['w'].append(w4); m['c'] += len(v); print(mat, f.__name__, len(v), len(t), flush=True)
    # ---------------- hair: guide field + clumps
    rng = np.random.default_rng(s['seed']); N0 = 15000 if ada else 11000; u = rng.normal(size=(N0 * 4, 3)); u /= L(u)[:, None]; r = Hc + u * Hr * 1.3
    for _ in range(22): r = r - u * head0(r)[:, None] * .8
    x, y, z = (r - Hc).T; sc = R_ / .176; hl = (.066 if ada else .060) * sc; r = r[(z > -.10 * sc) | (y > .02 * sc)]; x, y, z = (r - Hc).T                                                        # hairline height above the head centre at the front
    front = hl + .006 * np.cos(x * 30); keep = np.where(y < -.02, z > front - .55 * np.clip(y + .02, -.2, 0) * 0 + np.where(np.abs(x) > .125, -.055, 0), z > np.where(y > .055, -.115, np.interp(y, [-.02, .02, .055], [-.02, .045, -.02]))); r = r[keep][:N0]; n0 = len(r); un = (r - Hc) / Hr; un /= L(un)[:, None]
    nc = 620 if ada else 420; cen = r[rng.choice(n0, nc, replace=False)]; ci = np.argmin(((r[:, None] - cen[None]) ** 2).sum(-1), 1) if n0 * nc < 2e7 else np.concatenate([np.argmin(((a[:, None] - cen[None]) ** 2).sum(-1), 1) for a in np.array_split(r, 16)])
    crng = rng.normal(size=(nc, 3)); part = A([.045 if ada else -.05, .045, Hr[2]])                         # parting / whorl
    def grow(r0, key, jit, seg, ln):
        P = [r0]; p = r0.copy(); d0 = r0 - Hc - part; 
        for i in range(seg):
            k = i / seg; q = p - Hc; nrm = q / Hr ** 2; nrm /= L(nrm)[:, None]; g = np.zeros_like(p)
            if ada:
                g[:, 2] = -1.; out = q.copy(); out[:, 2] = 0; out /= L(out)[:, None] + 1e-9; g += out * (.42 if k < .35 else -.16); fr = ss(-.05, -.12, q[:, 1]) * ss(.165, .09, np.abs(q[:, 0])); g[:, 0] += fr * np.where(q[:, 0] > .045, 1, -1) * (.45 + .5 * k); g[:, 1] += -fr * .30
                g += crng[key] * .13 + jit * .06; g[:, 0] += .10 * np.sin(k * 8 + key * 1.7); g[:, 1] += .08 * np.cos(k * 7 + key * 2.3)
            else:
                tw = np.stack([-(q[:, 1] - .045), q[:, 0] + .05, 0 * p[:, 0]], 1); tw /= L(tw)[:, None] + 1e-9; rad = q - part; rad[:, 2] = 0; rad /= L(rad)[:, None] + 1e-9
                g = rad * 1.0 + tw * .55 + nrm * (.95 - 1.15 * k); g[:, 2] -= .25 + .75 * k; fr = ss(-.04, -.12, q[:, 1]); g[:, 0] += fr * .55; g[:, 2] += fr * .25; g += crng[key] * .46 + jit * .08
                if curl: ph_ = k * 9.5 + key * 2.4; e1 = np.cross(nrm, A([0, 0, 1.])); e1 /= L(e1)[:, None] + 1e-9; e2 = np.cross(nrm, e1); g += 1.15 * (np.cos(ph_)[:, None] * e1 + np.sin(ph_)[:, None] * e2) + nrm * .35
            tn = g / (L(g)[:, None] + 1e-9); p = p + tn * (ln / seg)[:, None]; dd = head0(p) - (.007 + (.013 if ada else .013) * np.sin(math.pi * min(1, k + .15))); push = np.minimum(dd, 0); nn = (p - Hc) / Hr ** 2; nn /= L(nn)[:, None]; p = p - nn * push[:, None]
            if ada: k2 = ss(ez + .062, ez + .030, p[:, 2]) * (p[:, 1] < -.045); lim = R_ * 1.0; sx = np.where(p[:, 0] >= 0, 1, -1); p[:, 0] = np.where(np.abs(p[:, 0]) < lim, p[:, 0] + (sx * lim - p[:, 0]) * k2 * (np.abs(p[:, 0]) > .085), p[:, 0])
            P.append(p.copy())
        return np.stack(P, 1)
    seg = 13 if ada else 10; q0 = r - Hc
    if ada: zend = np.where((q0[:, 1] < -.03) & (np.abs(q0[:, 0]) < .115), ez + .066 - .016 * np.abs(q0[:, 0] - .02) / .1, nz + .078); zend = np.where((q0[:, 1] > .02) & (np.abs(q0[:, 0]) < .62 * U), nz - .95 * U + .03 * np.cos(q0[:, 0] * 40), zend) if s.get('long') else zend; ln = np.maximum(r[:, 2] - zend, .05) * 1.10 + .012 + .03 * (q0[:, 1] > -.03)
    else: ln = np.where(q0[:, 1] < -.06, .058, np.where(q0[:, 2] < .02, .045, .090)) * (1.25 if curl else 1.)
    clump_l = rng.uniform(.90, 1.06, nc) if ada else rng.uniform(.75, 1.25, nc); G = grow(cen, np.arange(nc), np.zeros((nc, 3)), seg, np.array([ln[ci == i].mean() if (ci == i).any() else .08 for i in range(nc)]) * clump_l); H = grow(r, ci, rng.normal(size=(n0, 3)), seg, ln * clump_l[ci] * rng.uniform(.9, 1.03, n0)); k = np.linspace(0, 1, seg + 1)[None, :, None]; H = H * (1 - .72 * k ** .8) + (G[ci] + (r - cen[ci])[:, None] * (.55 * (1 - .75 * k))) * (.72 * k ** .8)
    for _ in range(3): H[:, 1:-1] = .5 * H[:, 1:-1] + .25 * (H[:, :-2] + H[:, 2:])   # no kinks
    for i in range(1, seg + 1): dd = np.minimum(head0(H[:, i]) - .005, 0); nn = (H[:, i] - Hc) / Hr ** 2; nn /= L(nn)[:, None]; H[:, i] -= nn * dd[:, None]
    rad = (.00135 if ada else .00150) * rng.uniform(.8, 1.25, n0); S3 = 3; T_ = np.gradient(H, axis=1); T_ /= L(T_)[..., None] + 1e-9; up = np.repeat(un[:, None], seg + 1, 1); B1 = np.cross(T_, up); B1 /= L(B1)[..., None] + 1e-9; B2 = np.cross(B1, T_); taper = np.interp(np.linspace(0, 1, seg + 1), [0, .12, .7, 1], [.8, 1, .9, .12])
    V, Nn = [], []
    for j in range(S3): a = 2 * math.pi * j / S3 + math.pi / 2; nv = B1 * math.cos(a) + B2 * math.sin(a); V.append(H + nv * (rad[:, None] * taper)[..., None]); nm = nv * .55 + up * .65; Nn.append(nm / L(nm)[..., None])
    V = np.stack(V, 2).reshape(-1, 3); Nn = np.stack(Nn, 2).reshape(-1, 3); base = np.arange(n0)[:, None, None] * (seg + 1) * S3; i_ = np.arange(seg)[None, :, None] * S3; j_ = np.arange(S3)[None, None]; a, b = base + i_ + j_, base + i_ + (j_ + 1) % S3; tri = np.stack([a, b, b + S3, a, b + S3, a + S3], -1).reshape(-1, 3)
    kk = np.repeat(np.tile(np.linspace(0, 1, seg + 1), n0), S3); depth = cl((head0(H.reshape(-1, 3)) - .002) / .026, 0, 1); depth = np.repeat(depth, S3); rv = np.repeat(rng.uniform(0, 1, n0), (seg + 1) * S3); cv = np.repeat(rng.uniform(0, 1, nc)[ci], (seg + 1) * S3)
    hair = dict(v=V, n=Nn, t=tri, c=np.stack([kk, .28 + .72 * depth, rv * .5 + cv * .5], 1)); print('hair', n0, 'strands', len(tri), 'tris')
    # ---------------- face height field for mouth + brows, buttons, export
    gw = R_ * .93; gx, gz = np.linspace(-gw, gw, 61), np.linspace(Hc[2] - Hr[2] * .85, Hc[2] + Hr[2] * .85, 71); X, Z = np.meshgrid(gx, gz); Y = np.full(X.size, -.26); pp = np.stack([X.ravel(), Y, Z.ravel()], 1)
    for _ in range(60): pp[:, 1] += np.clip(head0(pp) if False else np.minimum(head0(pp), .03), -.01, .03) * .8
    blob = bytearray(); put = lambda a, t='<f4': (lambda o, b: (blob.extend(b), blob.extend(b'\0' * (-len(blob) % 4)), [o, int(a.size)])[2])(len(blob), a.astype(t).tobytes()); meta = dict(bones=[[j, pos[j].tolist(), par[j]] for j in J], parts={}, U=U, hr=R_, hh=Hh, eye=[*eyc.tolist(), float(er)], head=[Hc.tolist(), Hr.tolist()], mz=float(mz_), face=dict(x=[-float(gw), float(gw), 61], z=[float(gz[0]), float(gz[-1]), 71], y=put(pp[:, 1])), hand=dict(p=W(.012, -.026, .072).tolist(), hv=hv.tolist(), hu=hu.tolist(), hd=hd.tolist()))
    for mat, m in M.items(): v, n, t, ao, j, w = (np.concatenate(m[k]) for k in ('v', 'n', 't', 'ao', 'j', 'w')); meta['parts'][mat] = dict(v=put(v), n=put(n), t=put(t, '<u4'), ao=put(ao), j=put(j, '<f4'), w=put(w), nv=len(v))
    meta['hair'] = dict(strands=int(n0), v=put(hair['v']), n=put(hair['n']), t=put(hair['t'], '<u4'), c=put(hair['c'])); bz = np.linspace(3.35 * U, 1.95 * U, 4); meta['buttons'] = [[.05 * U, float(surf_y(coat, .05 * U, z)), float(z)] for z in bz]
    open(f'{OUT}/{name}.bin', 'wb').write(blob); json.dump(meta, open(f'{OUT}/{name}.json', 'w')); print(name, len(blob) >> 20, 'MB')
if __name__ == '__main__': [build(n) for n in sys.argv[1:]]
