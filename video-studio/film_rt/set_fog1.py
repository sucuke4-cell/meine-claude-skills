"""fog1 set: a small lane that climbs a hill (lane along y, houses left and right), Nora's house with garden, bare tree, tree house, and the children's room (far away at x = 60). Metres, z up."""
import set_phone1 as P1
from set_phone1 import *
R = random.Random(11)
def hz(x, y): u = max(0., y - 12.); return .16 * u * u / (u + 9.)            # flat at the garden, then the hill
def lane(x, y): return hz(x, y) + .016 * math.sin(x * 1.3 + 1) * math.cos(y * .9) - .010 + .03 * (1 - (x / 3.) ** 2)
TREE = (9.3, 10.2); LAMPS = [(3.35, -6.5), (-3.35, .6), (3.35, 15.6), (-3.35, 23.), (3.35, 31.)]; ROOM = (60., 0., 0.)
def mats2():
    mats(); material('blue', 'painted_plaster_wall', 3., tint=(.50, .66, .80)); material('mint', 'painted_plaster_wall', 3., tint=(.62, .82, .68)); material('dirt', 'leafy_grass', 1.6, tint=(.80, .62, .46), sat=.45, gain=.8)
    material('bark', 'dark_wooden_planks', 1.1, tint=(1.0, .95, .92), gain=1.2); material('planky', 'weathered_planks', 1.1, tint=(1.7, 1.28, .88), sat=1.1); material('plankr', 'weathered_planks', 1.1, tint=(1.8, .68, .50)); material('plankb', 'weathered_planks', 1.1, tint=(.70, 1.15, 1.40))
    material('wallp', 'painted_plaster_wall', 2.5, tint=(.74, .95, .96), gain=1.25); material('floorw', 'wood_floor_worn', 1.8, tint=(1.15, .95, .8)); material('bedw', color=(.88, .84, .76), rough=.5); material('sheet', 'cotton_jersey', .6, tint=(1.5, 1.45, 1.38), sat=.3, gain=1.3); material('blr', 'knitted_fleece', .5, tint=(1.5, .30, .24), gain=1.2); material('blb', 'knitted_fleece', .5, tint=(.42, .72, 1.35), gain=1.2); material('rug', color=(.80, .62, .34), rough=.95); material('rugr', color=(.62, .20, .16), rough=.95); material('rugc', color=(.90, .84, .72), rough=.95)
    [material(f'blade{i}', color=c, rough=.6) for i, c in ((1, (.085, .20, .045)), (2, (.13, .25, .055)), (3, (.22, .27, .08)))]; material('lampsh', color=(1, .9, .7), emit=(1., .70, .36), emit_k=5); material('fence', color=(.86, .84, .78), rough=.55); material('tin', color=(.70, .72, .74), rough=.3, metal=1.)
    for i, t in enumerate(('TEDDY',)): material('t_teddy', emit_tex=pic_text('t_teddy', t, (512, 170), (250, 238, 200), (92, 58, 32), 118, (150, 100, 55)), emit_k=.35)
def fence(B, g, a, b, z=hz):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; rz = math.atan2(d[1], d[0]); n = int(L / .17)
    for i in range(n + 1):
        p = a + d * L * i / n; h = .82 + .02 * math.sin(i * 2.7); zz = z(*p); M = T(p[0], p[1], zz, rz=rz)
        V = [(-.045, -.012, .05), (.045, -.012, .05), (.045, -.012, h), (0, -.012, h + .07), (-.045, -.012, h), (-.045, .012, .05), (.045, .012, .05), (.045, .012, h), (0, .012, h + .07), (-.045, .012, h)]; B.add(g, 'fence', V, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], M=M)
        if i % 10 == 0: B.add(g, 'fence', *rbox(.09, .09, 1.02, .015), M=T(*(p + np.array([-d[1], d[0]]) * .05), zz + .5, rz=rz))
    for h in (.28, .66):
        P_ = [(*(a + d * L * k / 8 + np.array([-d[1], d[0]]) * .03), z(*(a + d * L * k / 8)) + h) for k in range(9)]; [B.add(g, 'fence', *rbox(L / 8 + .01, .03, .07, .008), M=T(*((np.array(p) + q) / 2), rz=rz, ry=-math.atan2(q[2] - p[2], L / 8))) for p, q in zip(P_, P_[1:])]
def gate(B, g, x, y, rz, open_=0.):   # garden gate with an arch and a letter box
    z = hz(x, y); M = T(x, y, z, rz=rz)
    for s in (-1, 1): B.add(g, 'fence', *rbox(.13, .13, 1.5, .02), M=M @ T(s * .62, 0, .75)); B.add(g, 'fence', *rbox(.19, .19, .06, .02), M=M @ T(s * .62, 0, 1.52))
    Q = M @ T(-.55, 0, 0, rz=open_); [B.add(g, 'fence', *rbox(.085, .025, .95 + .16 * math.sin(math.pi * i / 6), .01), M=Q @ T(.10 + i * .15, 0, .56 + .08 * math.sin(math.pi * i / 6))) for i in range(7)]; [B.add(g, 'fence', *rbox(1.04, .03, .07, .01), M=Q @ T(.55, .025, h)) for h in (.30, .85)]
    L = M @ T(.98, .0, 0); B.add(g, 'dwood', *rbox(.08, .08, 1.1, .01), M=L @ T(0, 0, .55)); B.add(g, 'trimr', *rbox(.24, .40, .20, .03), M=L @ T(0, 0, 1.18)); B.add(g, 'trimr', *tube([(0, -.20, 1.28), (0, .20, 1.28)], .118, 16), M=L); B.add(g, 'trimk', *rbox(.17, .01, .025, .003), M=L @ T(0, -.203, 1.25))
def bigtree(B):
    q = random.Random(4); X = T(TREE[0], TREE[1], 0)
    def limb(P_, r0, r1): n = len(P_); B.add('vc:tree', 'bark', *tube(P_, np.linspace(r0, r1, n), 10), M=X, smooth=True)
    def curve(a, b, c, n=9): a, b, c = map(np.array, (a, b, c)); return [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c) for t in np.linspace(0, 1, n)]
    def twig(p, d, L, r, lv):
        d = Vector(d).normalized(); P_ = [Vector(p)]
        for k in range(5): d = (d + Vector((q.uniform(-.22, .22), q.uniform(-.22, .22), q.uniform(-.02, .20)))).normalized(); P_.append(P_[-1] + d * L / 5)
        limb([tuple(v) for v in P_], r, r * .5)
        if lv: [twig(P_[-1 - k % 3], (d.x + math.cos(a) * .9, d.y + math.sin(a) * .9, d.z + .25), L * .64, r * .5, lv - 1) for k in range(3) for a in [k * 2.1 + q.random() * 1.5]]
    limb(curve((0, 0, -.2), (.10, .05, 1.2), (0, 0, 2.35), 10), .46, .34); [limb(curve((math.cos(a) * .30, math.sin(a) * .30, .35), (math.cos(a) * .55, math.sin(a) * .55, .10), (math.cos(a) * 1.0, math.sin(a) * 1.0, -.12), 7), .17, .06) for a in np.linspace(0, 5.4, 6)]
    for a, r, h in ((-.12, 1.85, 5.0), (.95, 1.85, 5.4), (2.15, 1.85, 5.1), (3.3, 1.85, 5.3)):   # four arms like an open hand: the house sits between them
        e = (math.cos(a) * r, math.sin(a) * r, h); limb(curve((math.cos(a) * .08, math.sin(a) * .08, 2.2), (math.cos(a) * r * 1.15, math.sin(a) * r * 1.15, 2.5), e, 12), .24, .12); [twig(e, (math.cos(a + k) * .8, math.sin(a + k) * .8, .9), 1.5, .11, 2) for k in (-.7, .2, .9)]; twig(curve((0, 0, 2.2), (math.cos(a) * r * 1.15, math.sin(a) * r * 1.15, 2.5), e, 12)[8], (math.cos(a) * 1., math.sin(a) * 1., .2), 1.1, .07, 1)
TH = 2.62   # floor height of the tree house
def treehouse(B, g='vc:thouse'):
    """origin = trunk foot; front (door, porch, window to Nora) looks to -y"""
    q = random.Random(8); W, D, H = 1.9, 1.6, 1.45; c = lambda: q.choice(['planky', 'planky', 'wood', 'plankr', 'plankb', 'wood'])
    for i in range(14): B.add(g, 'wood', *rbox(.165, 2.55, .05, .01), M=T(-1.12 + i * .172, -.32, TH - .025 + q.uniform(-.006, .006), rz=q.uniform(-.012, .012)))
    [B.add(g, 'dwood', *rbox(2.4, .12, .14, .015), M=T(0, y, TH - .13)) for y in (-1.35, -.1, .75)]; [B.add(g, 'dwood', *tube([(s * .16, y0, 1.35), (s * .95, y1, TH - .14)], .055, 8)) for s in (-1, 1) for y0, y1 in ((-.25, -1.15), (.25, .65))]
    def boards(M, w, h, holes=(), top=None):   # vertical boards, crooked on purpose
        n = round(w / .16)
        for i in range(n):
            x = -w / 2 + w * (i + .5) / n; hh = top(x) if top else h; segs = [(0., hh + q.uniform(-.02, .03))]
            for hx, h0, hw, hh2 in holes:
                if abs(x - hx) < hw / 2: segs = [s for a, b in segs for s in ((a, h0), (h0 + hh2, b)) if s[1] - s[0] > .03]
            m = c(); [B.add(g, m, *rbox(w / n - .008, .035, b - a, .008), M=M @ T(x, q.uniform(-.006, .006), (a + b) / 2, ry=q.uniform(-.008, .008))) for a, b in segs]
    y0, y1 = -.62, D - .62; rise = .62; gable = lambda x: H + rise * (1 - abs(x) / (W / 2)); Z = TH
    boards(T(0, y0, Z), W, H, [(-.45, 0., .62, 1.18), (.42, .50, .62, .55)], gable); boards(T(0, y1, Z), W, H, (), gable); [boards(T(s * W / 2, (y0 + y1) / 2, Z, rz=math.pi / 2), D, H, [(0, .5, .5, .5)]) for s in (-1, 1)]
    for hx, h0, hw, hh in ((.42, .50, .62, .55),): [B.add(g, 'fence', *rbox(.05, .06, hh + .1, .01), M=T(hx + s * (hw / 2 + .01), y0 - .03, Z + h0 + hh / 2)) for s in (-1, 1)]; [B.add(g, 'fence', *rbox(hw + .14, .09, .05, .01), M=T(hx, y0 - .035, Z + h0 + k * hh)) for k in (0, 1)]
    for s in (-1, 1):   # roof of old boards
        sl = math.atan2(rise, W / 2); L = math.hypot(rise, W / 2) + .28; Q = T(0, .18, Z + H + rise + .03) @ Matrix.Rotation(s * sl, 4, 'Y')
        for i in range(6): B.add(g, ['plankr', 'planky', 'plankr', 'wood', 'plankr', 'plankb'][i], *rbox(L / 6 + .045, D + .5, .03, .008), M=Q @ T(s * L * (i + .5) / 6, q.uniform(-.03, .03), .022 * (1 - i / 6) , ry=s * .07))
    B.add(g, 'plankr', *rbox(.16, D + .56, .05, .015), M=T(0, .18, Z + H + rise + .075))
    for x in (-1.16, -.76, .1, .62, 1.16): B.add(g, 'dwood', *tube([(x, -1.52, Z), (x + q.uniform(-.02, .02), -1.52, Z + .62)], .026, 7))   # porch rail, gap for the ladder
    for a, b in ((-1.16, -.76), (.1, 1.16)): B.add(g, 'rope', *tube([(a + (b - a) * t, -1.52, Z + .58 - .06 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)], .016, 7), smooth=True)
    B.add(g, 't_teddy', *quad(.62, .20), M=T(.42, y0 - .055, Z + 1.36, ry=.05)); B.add(g, 'dwood', *rbox(.68, .03, .25, .01), M=T(.42, y0 - .035, Z + 1.36, ry=.05))
    B.add(g, 'iron', *tube([(-.02, y0 - .02, Z + 1.32), (-.02, y0 - .22, Z + 1.36)], .010, 6)); K = T(-.02, y0 - .21, Z + 1.06)   # lantern
    B.add(g, 'lampglass', *lathe([(.0, .02), (.035, .03), (.045, .09), (.035, .15), (.0, .16)], 12), M=K, smooth=True); B.add(g, 'iron', *lathe([(.0, 0), (.06, 0), (.06, .02), (.0, .025)], 12), M=K); B.add(g, 'iron', *lathe([(.065, .165), (.03, .22), (.0, .23)], 12), M=K); [B.add(g, 'iron', *tube([(.052 * math.cos(a), .052 * math.sin(a), .02), (.052 * math.cos(a), .052 * math.sin(a), .17)], .004, 5), M=K) for a in (0, 1.57, 3.14, 4.71)]
    P_ = [(-1.0 + 2.0 * t, y0 - .14, Z + H + .32 - .20 * math.sin(math.pi * t) + .0) for t in np.linspace(0, 1, 15)]; B.add(g, 'rope', *tube(P_, .006, 5))   # little flags
    for i in range(1, 14): x, y, z = P_[i]; B.add(g, ['red', 'cream2', 'trimb', 'orange', 'trimg'][i % 5], [(x - .055, y, z), (x + .055, y, z), (x + .01, y - .02, z - .13)], [(0, 1, 2)])
    [B.add(g, m_, *rbox(w_, .008, h_, .002), M=T(x_, y1 - .03, Z + z_, ry=r_)) for x_, z_, w_, h_, r_, m_ in ((-.62, .95, .20, .26, .06, 'cream2'), (-.34, 1.02, .24, .18, -.05, 'orange'), (.30, .92, .22, .28, -.07, 'cream2'), (.58, .98, .20, .20, .05, 'trimb'))]; B.add(g, 'planky', *rbox(.9, .20, .03, .006), M=T(.42, y1 - .12, Z + .62)); [B.add(g, m_, *rbox(.045, .13, h_, .004), M=T(.12 + .05 * i_, y1 - .11, Z + .635 + h_ / 2)) for i_, (h_, m_) in enumerate(((.16, 'trimr'), (.19, 'trimg'), (.14, 'trimo'), (.18, 'trimb')))]; B.add(g, 'blb', *rbox(.8, 1.2, .14, .05), M=T(-.45, .28, Z + .07))
def ladder(B):   # stands on its own group: in the morning it leads to nothing
    a, b = (-.33, -2.35, 0.), (-.33, -1.56, TH + .55)
    for s in (-1, 1): B.add('vc:ladder', 'planky', *tube([(a[0] + s * .21, a[1], a[2]), (b[0] + s * .19, b[1], b[2])], .034, 8))
    for i in range(10): t = (i + .7) / 10.3; B.add('vc:ladder', 'wood', *tube([(a[0] - .25, a[1] + (b[1] - a[1]) * t, b[2] * t), (a[0] + .25, a[1] + (b[1] - a[1]) * t, b[2] * t)], .026, 7))
def room(B, g='lm:room'):
    """window wall at y = 2, beds left and right of the window, camera looks to +y"""
    X = T(*ROOM); W, H, y1, y0 = 3.9, 2.55, 2., -2.2; hole = (0, 1.52, 1.05, 1.15)
    wall(B, g, 'wallp', X @ T(0, y1, 0), W, H, [hole], depth=.22); rv = lambda G_: (G_[0], [f[::-1] for f in G_[1]]); [B.add(g, 'wallp', *(grid(y0, y1, 0, H, 6, 4)[:2] if s < 0 else rv(grid(y0, y1, 0, H, 6, 4))), M=X @ T(s * W / 2, 0, 0) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))) for s in (-1, 1)]; B.add(g, 'wallp', *rv(grid(-W / 2, W / 2, 0, H, 4, 4)), M=X @ T(0, y0, 0) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    B.add(g, 'floorw', *grid(-W / 2, W / 2, y0, y1, 6, 6), M=X); B.add(g, 'cream2', *rv(grid(-W / 2, W / 2, y0, y1, 4, 4)), M=X @ T(0, 0, H))
    for w, M in ((W, X @ T(0, y1, 0)), (y1 - y0, X @ T(-W / 2, (y0 + y1) / 2, 0, rz=math.pi / 2)), (y1 - y0, X @ T(W / 2, (y0 + y1) / 2, 0, rz=-math.pi / 2))):   # panelling
        n = round(w / .22); [B.add(g, 'bedw', *rbox(w / n - .012, .025, .80, .008), M=M @ T(-w / 2 + w * (i + .5) / n, -.012, .44)) for i in range(n)]; B.add(g, 'bedw', *rbox(w, .05, .05, .012), M=M @ T(0, -.025, .87)); B.add(g, 'bedw', *rbox(w, .04, .11, .012), M=M @ T(0, -.02, .055)); B.add(g, 'bedw', *rbox(w, .05, .07, .015), M=M @ T(0, -.025, H - .035))
    for s in (-1, 1): B.add(g, 'bedw', *rbox(.10, .06, 1.38, .015), M=X @ T(s * .575, y1 - .03, 1.52)); B.add(g, 'bedw', *rbox(.05, .05, 1.15, .01), M=X @ T(s * .50, y1 + .12, 1.52))
    B.add(g, 'bedw', *rbox(1.30, .08, .11, .015), M=X @ T(0, y1 - .035, 2.15)); B.add(g, 'bedw', *rbox(1.36, .34, .045, .012), M=X @ T(0, y1 + .0, .93)); [B.add(g, 'bedw', *rbox(1.05, .045, .045, .01), M=X @ T(0, y1 + .12, 1.52 + z)) for z in (-.55, 0, .55)]; B.add(g, 'bedw', *rbox(.035, .04, .58, .01), M=X @ T(0, y1 + .12, 1.80))
    for s in (-1, 1):   # curtains
        V = []; n = 40
        for i in range(n + 1): t = i / n; x = s * (.50 + .42 * t); y = y1 - .13 + .035 * math.sin(t * 28); V += [(x, y, .78), (x * (1 - .05 * (1 - t)), y, 1.5), (x, y, 2.28)]
        B.add(g, 'sheet', V, [f for i in range(n) for f in ((3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1), (3 * i + 1, 3 * i + 4, 3 * i + 5, 3 * i + 2))], M=X, smooth=True)
    B.add(g, 'brass', *tube([(-1.05, y1 - .13, 2.30), (1.05, y1 - .13, 2.30)], .013, 8), M=X)
    for s, bl in ((-1, 'blr'), (1, 'blb')):   # beds, head at the window wall
        M = X @ T(s * 1.36, .90, 0); [B.add(g, 'bedw', *rbox(1.02, .07, h, .02), M=M @ T(0, y, h / 2)) for y, h in ((1.0, 1.08), (-1.0, .68))]; [B.add(g, 'bedw', *rbox(.06, 1.95, .20, .015), M=M @ T(k * .48, 0, .30)) for k in (-1, 1)]; [B.add(g, 'bedw', *rbox(.05, .02, .72, .008), M=M @ T(-.36 + i * .18, .955, .66)) for i in range(5)]
        B.add(g, 'sheet', *rbox(.92, 1.92, .20, .06), M=M @ T(0, 0, .44))
        def bz(u, v, s=s): e = max(0, abs(u) - .82) / .18; f = .012 * math.sin(u * 7 + v * 5 + s) + .008 * math.sin(v * 17 + u * 4) if s < 0 else .004 * math.sin(v * 8); return .575 + f * 1.4 - .24 * e * e
        n, m = 20, 26; V = [(u * .53, -.97 + (v + 1) / 2 * 1.35 + (.05 * math.sin(u * 5) if s < 0 and v > .9 else 0), bz(u, v)) for v in np.linspace(-1, 1, m + 1) for u in np.linspace(-1, 1, n + 1)]; F = grid(0, 1, 0, 1, n, m)[1]; B.add(g, bl, V, F, M=M, smooth=True)
        B.add(g, 'sheet', *rbox(.98, .20, .045, .02), M=M @ T(0, .42, .585))
        V, F = grid(-1, 1, -1, 1, 16, 12); pv = lambda u, v, k: (u * .33 * (1 - .10 * v * v), v * .20 * (1 - .10 * u * u), k * .075 * (max(0, (1 - u ** 4)) * max(0, (1 - v ** 4))) ** .5); [B.add(g, 'sheet', [pv(u, v, k) for u, v, _ in V], F if k > 0 else [f[::-1] for f in F], M=M @ T(0, .72, .63, rx=.16), smooth=True) for k in (1, -1)]
    N = X @ T(0, 1.70, 0); B.add(g, 'planky', *rbox(.62, .40, .04, .01), M=N @ T(0, 0, .60)); [B.add(g, 'bedw', *rbox(.05, .05, .58, .01), M=N @ T(a * .27, b * .16, .29)) for a in (-1, 1) for b in (-1, 1)]; B.add(g, 'bedw', *rbox(.54, .34, .16, .01), M=N @ T(0, 0, .50)); B.add(g, 'brass', *lathe([(0, 0), (.018, .008), (.015, .03), (0, .034)], 10), M=N @ T(0, -.175, .50) @ Matrix.Rotation(math.pi / 2, 4, 'X'), smooth=True)
    B.add(g, 'trimr', *lathe([(.0, 0), (.06, 0), (.065, .02), (.045, .10), (.02, .15), (.02, .20), (0, .20)], 18), M=N @ T(-.19, .03, .62), smooth=True); B.add(g, 'lampsh', *lathe([(.115, .17), (.07, .33)], 24), M=N @ T(-.19, .03, .62), smooth=True)
    B.add(g, 'rug', *lathe([(0, .0), (.80, 0), (.82, .012), (.80, .024), (0, .026)], 40), M=X @ T(0, -.35, .002)); [B.add(g, 'rugr' if i % 2 else 'rugc', *lathe([(0, .024), (.74 - .19 * i, .024), (.735 - .19 * i, .026 + .002 * i), (0, .026 + .002 * i)], 40), M=X @ T(0, -.35, .003)) for i in range(4)]
    for s, z in ((-1, 1.62), (1, 1.62)):   # wall shelves with books and toys
        S_ = X @ T(s * (W / 2 - .13), .35, z); B.add(g, 'planky', *rbox(.24, 1.1, .03, .008), M=S_); [B.add(g, 'iron', *tube([(s * .10, y, -.16), (-s * .06, y, -.02)], .009, 6), M=S_) for y in (-.4, .4)]; y = -.5; q = random.Random(5 + s)
        while y < .15: w = .025 + q.random() * .025; h = .17 + q.random() * .10; B.add(g, q.choice(['trimr', 'trimg', 'trimb', 'trimo', 'cream2']), *rbox(.16, w, h, .004), M=S_ @ T(0, y, .015 + h / 2)); y += w + .003
        B.add(g, ['orange', 'red'][s > 0], *lathe([(0, 0), (.05, .01), (.075, .06), (.05, .12), (0, .135)], 18), M=S_ @ T(0, .27, .015), smooth=True); [B.add(g, ['trimb', 'cream2', 'orange'][k], *rbox(.075, .075, .075, .01), M=S_ @ T(0, .40 + .085 * (k % 2), .052 + .076 * (k // 2), rx=.1 * k)) for k in range(3)]
def build():
    mats2(); [material(f'win{i}', emit_tex=pic_window(i), emit_k=3.2) for i in (3, 4, 5)]; B = Buf(); P1.FLOWERS.clear(); P1.LIGHTS.clear()
    B.add('lm:street', 'cobble', *grid(-3, 3, -20, 62, 12, 164, lane)); [B.add('lm:street', 'pave', *grid(s * 3.0 if s > 0 else -4.5, 4.5 if s > 0 else -3.0, -20, 62, 3, 164, lambda x, y: hz(x, y) + .11)) for s in (-1, 1)]
    for s in (-1, 1):
        for i in range(82): y = -19.5 + i; B.add('lm:street', 'pave', *rbox(.17, .985, .22, .025), M=T(s * 3.02, y, hz(0, y) + .02, rx=math.atan(hz(0, y + .5) - hz(0, y - .5))))
    B.add('lm:ground', 'grass', *grid(4.5, 34, -22, 64, 30, 86, lambda x, y: hz(x, y) + .05 + (.05 * math.sin(x * .9) * math.cos(y * .7) if x > 5 else 0))); B.add('lm:ground', 'grass', *grid(-34, -4.5, -22, 64, 24, 70, lambda x, y: hz(x, y) + .04))
    L_ = lambda y: T(-4.55, y, hz(0, y) + .02, rz=math.pi / 2); R_ = lambda y: T(4.55, y, hz(0, y) + .02, rz=-math.pi / 2)
    def H(g, M, *a, **k): house(B, g, M, *a, **k); w = a[0]; B.add(g, 'stone', *rbox(w - .02, 6.9, 1.6, .02), M=M @ T(0, 3.5, -.82))
    H('lm:nora', T(7.45, 3.0, .05, rz=math.pi), 5.7, 2, 'white', 'trimg', 'tile', None, lit=(1, 4), shutters='trimg', seed=4, dep=6.2, door_side=1)
    for k in (0, 1): window(B, 'lm:nora', T(4.60, -.1, .05, rz=-math.pi / 2) @ T(0, -.17, 0), (0, 0)[k], (1.62, 4.25)[k], .86, 1.42, 'trimg', k == 0, 'trimg' if k else None)
    H('lm:a', L_(-8.8), 5.2, 3, 'brick', 'trimb', 'slate', 't_books', lit=(0, 2), door_side=-1, seed=1); H('lm:a', L_(-3.3), 5.2, 2, 'ochre', 'trimr', 'tile', None, lit=(1, 4), shutters='trimr', seed=3)
    H('lm:b', L_(2.1), 5.0, 3, 'teal', 'trimw', 'slate', 't_bake', lit=(1, 4), awn=('trimr', 'cream2'), seed=2); H('lm:b', L_(7.4), 5.0, 2, 'rose', 'trimg', 'slate', None, lit=(0, 5), shutters='trimg', seed=8)
    H('lm:taken', L_(13.1), 5.2, 2, 'mint', 'trimr', 'tile', None, lit=(0, 1, 2, 4), shutters='trimr', seed=6, door_side=-1)
    P1.WINS[0] = (3, 4, 5, 3, 0)
    H('lm:c', L_(18.9), 5.2, 3, 'cream', 'trimb', 'slate', None, lit=(1, 3, 6), shutters='trimb', seed=5); H('lm:c', L_(24.6), 5.0, 2, 'brickd', 'trimw', 'tile', None, lit=(0, 3), seed=7); H('lm:c', L_(30.2), 5.2, 3, 'blue', 'trimr', 'slate', None, lit=(2, 4), shutters='trimr', seed=9)
    H('lm:d', R_(19.0), 5.2, 3, 'brickd', 'trimg', 'slate', None, lit=(0, 5, 7), shutters='trimg', seed=10); H('lm:d', R_(24.6), 5.0, 2, 'ochre', 'trimb', 'tile', None, lit=(1, 2), shutters='trimb', seed=12); H('lm:d', R_(30.2), 5.2, 3, 'white', 'trimr', 'slate', None, lit=(0, 4), seed=13)
    H('lm:e', L_(36.), 5.2, 2, 'rose', 'trimw', 'tile', None, lit=(1, 3), seed=14); H('lm:e', R_(36.), 5.2, 2, 'mint', 'trimw', 'slate', None, lit=(0, 2), seed=15); H('lm:e', R_(-7.6), 5.2, 3, 'cream', 'trimr', 'tile', None, lit=(1, 5), shutters='trimr', seed=16); H('lm:e', T(-1.0, 45, hz(0, 45) - .1), 6.0, 3, 'white', 'trimb', 'slate', None, lit=(1, 2, 5), shutters='trimb', seed=17)
    for x, z, l in ((6.6, 4.5, 1), (9.6, 4.5, 0), (8.1, 7.2, 1)): window(B, 'lm:d', T(x, 16.22, hz(0, 19) - .1), 0, z, .86, 1.42, 'trimg', l, 'trimg')
    P1.WINS[0] = (0, 1, 2)
    # empty lot (seen only when the house is gone), garden fence, gates
    B.add('vc:lot', 'dirt', *grid(-10.6, -4.9, 10.6, 15.7, 22, 20, lambda x, y: hz(x, y) + .075 + .03 * math.sin(x * 3.1) * math.sin(y * 2.7))); [B.add('vc:lot', 'stone', *rbox(.5 + .2 * math.sin(i), .30, .22, .04), M=T(*p, hz(*p) + .13, rz=rz + .1 * math.sin(i * 3))) for i, (p, rz) in enumerate([((-5.2, 10.7 + k * .62), 1.57) for k in range(8) if k != 2] + [((-5.4 - k * .66, 10.6), 0) for k in range(8)] + [((-5.4 - k * .66, 15.7), 0) for k in range(8)])]
    gate(B, 'vc:lotgate', -4.62, 12.0, math.pi / 2); [fence(B, 'vc:lotgate', *p) for p in (((-4.62, 10.5), (-4.62, 11.3)), ((-4.62, 13.3), (-4.62, 15.7)))]
    gate(B, 'vc:garden', 4.62, 6.6, -math.pi / 2, .5); fence(B, 'vc:garden', (4.62, 5.95), (4.62, 3.1)); fence(B, 'vc:garden', (4.62, 16.0), (4.62, 7.75)); fence(B, 'vc:garden', (15., 16.), (4.62, 16.))
    P_ = [(5.0 + i * .62 + .1 * math.sin(i * 3), 6.4 + .55 * i + .1 * math.cos(i * 2)) for i in range(6)]; [B.add('lm:ground', 'pave', *lathe([(.0, .0), (.27, 0), (.28, .05), (.25, .07), (0, .072)], 9), M=T(*p, hz(*p) + .05, rz=i)) for i, p in enumerate(P_)]
    q = random.Random(21)   # real blades of grass around the tree; light is baked into them
    for mat_, n_ in (('blade1', 15000), ('blade2', 12000), ('blade3', 7000)):
        V, F = [], []
        while len(F) < n_ * 2:
            x, y = q.uniform(4.7, 14.6), q.uniform(3.15, 15.8)
            if min(math.hypot(x - a, y - b) for a, b in P_) < .30 or math.hypot(x - TREE[0], y - TREE[1]) < .42: continue
            for _ in range(5):
                bx, by = x + q.gauss(0, .035), y + q.gauss(0, .035); h = q.uniform(.045, .125); a = q.uniform(0, 6.283); w = q.uniform(.0035, .006); dx, dy = math.cos(a), math.sin(a); lx, ly = q.gauss(0, .35) * h, q.gauss(0, .35) * h; z = hz(bx, by) + .05 + (.05 * math.sin(bx * .9) * math.cos(by * .7) if bx > 5 else 0) - .004; k = len(V)
                V += [(bx - dx * w, by - dy * w, z), (bx + dx * w, by + dy * w, z), (bx + dx * w * .7 + lx * .35, by + dy * w * .7 + ly * .35, z + h * .55), (bx - dx * w * .7 + lx * .35, by - dy * w * .7 + ly * .35, z + h * .55), (bx + lx, by + ly, z + h)]; F += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
        B.add('vc:grass', mat_, V, F)
    bigtree(B); treehouse(B); ladder(B); room(B)
    O = B.build(); B.g.clear(); G = {k: [o] for k, o in O.items()}
    def add(name, objs, M, g, **k): G.setdefault(g, []).extend(model(name, objs, M, g, **k))
    for x, y in LAMPS: add('street_lamp_01', ['street_lamp_01'], T(x, y, hz(x, y) + .11, rz=0 if x > 0 else math.pi), 'vc:lamps', decimate=.6)
    q = random.Random(2)
    for i, (x, y, s) in enumerate(((13.6, 4.4, 1.3), (14.2, 8., 1.4), (13.8, 12.5, 1.5), (12., 15.2, 1.2), (6.2, 15.1, 1.), (5.4, 3.9, .7), (17, 15, 1.9), (18, 6, 2.), (-12, 12, 1.6), (-12.4, 15., 1.5))): add('shrub_02', [['shrub_02_a_LOD1', 'shrub_02_b_LOD1'][i % 2]], T(x, y, hz(x, y), rz=i * 2.1, s=s), 'vc:green')
    for i, (x, y, s) in enumerate(((5.6, 11.8, .8), (6.9, 14.6, 1.1), (8.6, 15.2, 1.2), (10.4, 14.9, 1.1), (12.6, 10.6, 1.2), (12.9, 6.2, 1.1), (11.2, 3.9, .8))): add('shrub_03' if 0 else 'shrub_02', [['shrub_02_c_LOD1', 'shrub_02_a_LOD1'][i % 2]], T(x, y, hz(x, y), rz=i * 1.3, s=s), 'vc:green')
    for i in range(40): x, y = q.uniform(5., 14.), q.uniform(3.6, 15.7); (abs(x - 9) > 1.6 or abs(y - 8.5) > 2.6) and min(math.hypot(x - a, y - b) for a, b in P_) > .5 and add('fern_02', [['fern_02_a', 'fern_02_d'][i % 2]], T(x, y, hz(x, y) + .05, rz=i * 1.7, s=q.uniform(.35, .75)), 'vc:green')
    for i in range(16): x, y = q.uniform(-10.4, -5.4), q.uniform(10.9, 15.5); add('weed_plant_02', ['weed_plant_02_a_LOD1'], T(x, y, hz(x, y) + .08, rz=i * 2., s=q.uniform(1., 1.9)), 'vc:lot')
    add('wooden_bucket_01', ['wooden_bucket_01', 'wooden_bucket_01_handle'], T(8.0, 7.9, .05), 'vc:props'); add('wooden_crate_01', ['wooden_crate_01'], T(10.6, 9.0, .05, rz=.5), 'vc:props'); add('painted_wooden_bench', ['painted_wooden_bench'], T(-4.1, 4.9, .11, rz=math.pi / 2), 'vc:props'); add('wooden_barrels_01', ['wooden_barrels_01_barrel01'], T(-4.1, -1., .11), 'vc:props', decimate=.5); add('planter_box_01', ['planter_box_01'], T(4.1, 1.7, .11, rz=math.pi / 2), 'vc:props'); add('planter_box_02', ['planter_box_02'], T(-4.15, 8.7, .11, rz=math.pi / 2), 'vc:props'); add('water_manhole_cover', ['water_manhole_cover', 'water_manhole_cover_frame'], T(.6, 1.5, .01), 'vc:props')
    for i, (M, w) in enumerate(P1.FLOWERS): [add('weed_plant_02', ['weed_plant_02_a_LOD1'], M @ T(-w / 2 + .12 + k * .16, 0, 0, rz=k * 2., s=1.2), 'vc:taken_fl' if 10.3 < M.to_translation().y < 15.9 and M.to_translation().x < 0 else 'vc:green') for k in range(int(w / .16))]
    out = {}
    for g, L in G.items():
        L = [o for o in L if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
        for o in L:
            bpy.context.view_layer.objects.active = o; o.select_set(True)
            for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1: bpy.ops.object.join()
        L[0].name = g; out[g] = L[0]
    for sl in out['vc:lamps'].material_slots:
        if 'glass' in sl.name or 'bulb' in sl.name: sl.material = MATS['lampglass']['m']
    out['vc:lamps'].visible_shadow = False
    for g in ('vc:thouse', 'vc:ladder'): out[g].location = (*TREE, 0)
    return out
VARIANTS = ['', '_day']
SPP = {'lm:room': 220}; BIG = {'lm:street': 1.5, 'lm:ground': 1., 'lm:nora': .75, 'lm:taken': .6, 'lm:a': .75, 'lm:b': .75, 'lm:c': .75, 'lm:d': .75, 'lm:e': .75, 'lm:room': 1.}
def add_lights(v):
    from film_tools import world, light, aim
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    X = ROOM
    if v == '':
        world((.09, .15, .32), .55); s = light('SUN', (-14, 30, 26), (0, 5, 0), .75, (.52, .70, 1.), name='moon'); s.data.angle = .10; aim(s, (0, 5, 0))
        for i, (x, y) in enumerate(LAMPS): light('POINT', (x, y, 3.42 + hz(x, y)), None, 230, (1., .60, .26), .10, f'lamp{i}')
        light('POINT', (TREE[0] - .02, TREE[1] - .83, TH + 1.15), None, 62, (1., .64, .30), .05, 'lantern'); light('POINT', (TREE[0], TREE[1] + .1, TH + 1.0), None, 48, (1., .66, .34), .10, 'thin')
        light('POINT', (X[0] - .19, 1.73, .98), None, 26, (1., .66, .34), .06, 'bedlamp'); light('AREA', (X[0], 2.6, 1.9), (X[0], 0, .6), 16, (.45, .62, 1.), 1.1, 'winlight')
    else:
        world((.62, .74, .95), 1.0); s = light('SUN', (20, -16, 17), (0, 5, 0), 3.6, (1., .80, .58), name='sun'); s.data.angle = .06; aim(s, (0, 5, 0)); light('AREA', (X[0], 2.7, 2.0), (X[0], 0, .5), 170, (1., .90, .78), 1.2, 'winlight')
    for p, w in P1.LIGHTS: light('AREA', p, (p[0], p[1], 0), 34, (1., .70, .38), .5, 'shop')
