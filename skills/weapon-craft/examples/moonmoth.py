"""Own example: MOONMOTH, a greatsword that is a luna moth. python moonmoth.py OUT [--quick | --small]     (bpy, numpy, Pillow)
The moth IS the sword: fur collar = guard, wings protect the hand, feathered antennae run along the blade, the moon phases on the blade are its light.
Drawn by moonmoth_art.py, laid over the shape with paint(art=, lit=). Upper wings are built once and twinned."""
import math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(D, "..", "kit"), D]
from weapon_kit import *
import moonmoth_art as A
OUT = sys.argv[1]; QUICK = "--quick" in sys.argv; ART = OUT + "/art"; reset(); A.draw(ART)
s3 = lambda P, n=5: spline(P, n)

gold = paint("gold", "D8A544", "5B3413", "FFEBB0", .26, .9, vary=.22, grain=6); cream = paint("cream", "FFF8E6", "D2B98C", "FFFFFF", .85, vary=.10, grain=8); mint = paint("mint", "8EDDBD", "2B6A6E", "E4FFF1", .6, vary=.2, grain=7)
night = paint("night", "23265C", "0B0C24", "7C8CD8", .35, .3, vary=.3); wrap = paint("wrap", "2C2D66", "0D0E2A", "6E78C4", .75, vary=.3, grain=10); eye = paint("eye", "2FD6BE", "0A3A6B", None, .12, glow=.8, vary=.5, grain=9); glint = paint("glint", "D8FFEF", "D8FFEF", None, .2, glow=3., vary=0); orbm = paint("orb", "7CF0CC", "167C80", None, .2, glow=1.4, vary=1., grain=9)
forem = paint("forem", "4C4FA8", "1B1C4A", None, .55, vary=0, art=(ART + "/fore.png", 1.0, 2.6, 0, 2.1), lit=ART + "/fore_lit.png"); hindm = paint("hindm", "4C4FA8", "1B1C4A", None, .55, vary=0, art=(ART + "/hind.png", -1.3, 1.4, 0, 1.6), lit=ART + "/hind_lit.png")
tailm = paint("tailm", "7FDDBE", "2B6A6E", None, .55, vary=0, art=(ART + "/tail.png", -1.3, 1.4, 0, 1.6), lit=ART + "/tail_lit.png")
steel = paint("steel", "C9E4EE", "28305F", None, .22, .35, vary=0, art=(ART + "/blade.png", 1.7, 5.7, -.42, .42), lit=ART + "/blade_lit.png")

# ---------------------------------------------------------------- wings: thin, thicker at the front edge, sagging between the veins
def web(n): return lambda u, v: .010 + .020 * (1 - v) + .012 * abs(math.sin(math.pi * n * u)) * math.sin(math.pi * min(1, v * 1.05)) + .012 * max(0, 1 - u * 9)
def far(root, edge): D_ = [math.hypot(y - root[0], z - root[1]) for y, z in edge]; m = max(D_); return lambda u, v: v * D_[round(u * (len(edge) - 1))] / m          # real distance from the root, 0..1: short edges stay low in the fur
fF, fH = far(A.FORE_ROOT, A.FORE), far(A.HIND_ROOT, A.HIND); liftF = lambda u, v: .085 + .38 * fF(u, v) ** 1.6 - .04 * u; liftH = lambda u, v: .055 + .15 * fH(u, v) ** 1.5
fore = fan("fore", A.FORE_ROOT, A.FORE, forem, liftF, web(7), 9); hind = fan("hind", A.HIND_ROOT, A.HIND, hindm, liftH, web(6), 8)
def on(root, edge, lift, u, v, out=.02): p = edge[round(u * (len(edge) - 1))]; w = v ** .85 if v < 1 else v; return (lift(u, min(v, 1)) + out, root[0] + (p[0] - root[0]) * v, root[1] + (p[1] - root[1]) * v)
def rim(name, root, edge, lift, a, b, r, mat, n=26): P = [on(root, edge, lift, a + (b - a) * i / n, 1.004, 0) for i in range(n + 1)]; return sweep(name, P, [r * (1 - .75 * abs(2 * i / n - 1) ** 3) for i in range(n + 1)], mat, 6)
TIP = max(range(len(A.FORE)), key=lambda i: A.FORE[i][0]) / (len(A.FORE) - 1)
frim = [rim("costa", A.FORE_ROOT, A.FORE, liftF, 0, TIP, .036, gold, 22), rim("fhem", A.FORE_ROOT, A.FORE, liftF, TIP, 1, .017, night, 26)]; hrim = rim("hhem", A.HIND_ROOT, A.HIND, liftH, 0, 1, .019, night, 34)
def veins(name, root, edge, lift, us, r, ends): return [sweep(f"{name}{i}", [on(root, edge, lift, u, v * ends[i], .026 - .010 * v) for v in (.05, .27, .52, .77, 1.)], [r, r * .8, r * .6, r * .42, .003], gold, 5) for i, u in enumerate(us)]
fv = veins("fv", A.FORE_ROOT, A.FORE, liftF, (.33, .62, .82), .019, (.82, .52, .80)); hv = veins("hv", A.HIND_ROOT, A.HIND, liftH, (.10, .40, .60, .82), .017, (.80, .45, .50, .80))
def spot(name, root, edge, lift, place):                    # a real raised ring round the drawn eye
    y, z, r = place; G = [on(root, edge, lift, u / (len(edge) - 1), v / 60, .028) for u in range(len(edge)) for v in range(8, 61)]; G2 = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2) for a, b in zip(G, G[53:])]; near = lambda p, q: min(G + G2, key=lambda k: math.hypot(k[1] - p, k[2] - q))[0]
    ring = [(near(y + r * 1.13 * math.cos(a), z + r * 1.13 * math.sin(a)), y + r * 1.13 * math.cos(a), z + r * 1.13 * math.sin(a)) for a in (2 * math.pi * i / 24 for i in range(25))]; return sweep(name, ring, .018, gold, 4)
fs = spot("fs", A.FORE_ROOT, A.FORE, liftF, A.SPOTS["fore"]); hs = spot("hs", A.HIND_ROOT, A.HIND, liftH, A.SPOTS["hind"])
n = len(A.TAIL); far0 = max(math.dist(p, A.HIND_ROOT) for p in A.HIND); rimx = min(math.dist(p, A.HIND_ROOT) for p in A.HIND if p[0] < .32 and .95 < p[1] < 1.3) / far0      # the tail starts inside the sheet of the wing and leaves it at the hem
tx = [.055 + .15 * min(rimx, math.dist(p, A.HIND_ROOT) / far0) ** 1.5 + .11 * math.sin(i / (n - 1) * 5.2) * (i / (n - 1)) for i, p in enumerate(A.TAIL)]; tail = ribbon("tail", [(x, y, z) for x, (y, z) in zip(tx, A.TAIL)], A.TAILW, tailm, .022)
bead = [turned("bead", [(-.045, .0), (-.03, .032), (0, .045), (.03, .032), (.045, .0)], 0, gold, 6)]
for v in bead[0].data.vertices: v.co = (max(0, v.co.x) + tx[-1], v.co.y + A.TAIL[-1][0] - .02, v.co.z + A.TAIL[-1][1] + .02)

# ---------------------------------------------------------------- body
thorax = loft("thorax", [(1.02, 0, .15, .16, .16), (1.12, 0, .20, .22, .22), (1.28, 0, .235, .265, .265), (1.46, 0, .24, .27, .27), (1.62, 0, .21, .24, .24), (1.76, 0, .16, .18, .18)], cream, 12)
def shade(p): t = max(0, min(1, (1.30 - p.y) / .32)); return (*lin("8EDDBD")[:3], t * .85)
ruff = fur("ruff", thorax, [(1.04 + .062 * i, 15 + (i % 2) + (2 if 2 < i < 10 else 0), 0) for i in range(12)], .30, .034, cream, .36, shade)
seg = [(0.56, .10)]
for i in range(6): y = .58 + i * .082; r = .112 + .014 * i; seg += [(y, r * .90), (y + .018, r), (y + .058, r * 1.02), (y + .076, r * .92)]
abdomen = turned("abdomen", seg + [(1.10, .15)], 0, mint, 10); tint(abdomen, lambda p: (*lin("F3EBD3")[:3], .85 if ((p.y - .58) / .082) % 2 < 1 else 0))
head = loft("head", [(1.70, 0, .10, .11, .11), (1.78, 0, .135, .135, .135), (1.87, 0, .125, .125, .125), (1.95, 0, .075, .08, .08), (1.99, 0, .02, .02, .02)], night, 12)
def ball(name, r, mat, at, half=False, sides=12):
    o = turned(name, [(-r, 0)] + [(-r * math.cos(math.pi * i / 8), r * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [(r, 0)], 0, mat, sides); bm = bmesh.new(); bm.from_mesh(o.data)
    if not half:
        g = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
        for v in g:
            if isinstance(v, bmesh.types.BMVert): v.co.x = -v.co.x
        bmesh.ops.reverse_faces(bm, faces=[f for f in g if isinstance(f, bmesh.types.BMFace)]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for v in bm.verts: v.co += Vector(at)
    bm.to_mesh(o.data); bm.free(); return o
eyes = [ball("eye", .080, eye, (.092, 1.835, s * .088)) for s in (1, -1)]; tint(eyes, lambda p: (*lin("071A44")[:3], max(0, min(1, (math.hypot(p.y - 1.835, abs(p.z) - .088) / .080 - .30) * 1.7)))); glints = [sweep("glint", [(.166 - .003 * abs(k - 2) ** 2, 1.812 + .015 * k, s * (.074 + .006 * abs(k - 2))) for k in range(5)], [.002, .008, .010, .008, .002], glint, 5) for s in (1, -1)]
ANT = s3([(.085, 1.90, .07), (.105, 2.02, .25), (.115, 2.24, .43), (.115, 2.54, .515), (.105, 2.86, .50), (.09, 3.16, .43)], 5)
def antenna(s):
    m = len(ANT); P = [(p.x, p.y, s * p.z) for p in ANT]; o = [sweep("ant", P, [.034 - .027 * i / (m - 1) for i in range(m)], gold, 6)]
    for i in range(3, m - 1):
        t = i / (m - 1); L = .165 * math.sin(math.pi * min(1, .16 + .84 * t) ** .9) + .03; p = Vector(P[i]); d = (Vector(P[i + 1]) - Vector(P[i - 1])).normalized(); q = Vector((0, -d.z, d.y))
        for k in ((1, 1.0), (-1, .55)): e = p + d * L * .75 + q * k[0] * s * L * k[1]; mid = p + d * L * .22 + q * k[0] * s * L * k[1] * .50; o.append(sweep("barb", [p, mid, e], [.015, .011, .002], gold, 4, .8))
    return o
ants = antenna(1) + antenna(-1)

# ---------------------------------------------------------------- blade
W = lambda y: float(__import__("numpy").interp(y, [p[0] for p in A.BLADE], [p[1] for p in A.BLADE])); ys = [1.84 + (5.62 - 1.84) * (i / 40) ** .96 for i in range(41)]
blad = blade("blade", [(y, max(W(y), .0015)) for y in ys], [(0, .058), (.235, .058), (.275, .100), (.32, .108), (.66, .088), (.71, .072), (1, .003)], steel)
rings = [sweep(f"ring{i}", [(.066, y + r * 1.24 * math.cos(a), r * 1.24 * math.sin(a)) for a in (2 * math.pi * k / 20 for k in range(21))], .0165, gold, 5) for i, (y, r, _) in enumerate(A.MOONS)]
domes = []
for i, (y, r, _) in enumerate(A.MOONS):                     # domed moon glass, carries the drawing
    bm = bmesh.new(); top = bm.verts.new((.058 + .030, y, 0)); R = [[bm.verts.new((.056 + .030 * (1 - k * k), y + r * k * 1.14 * math.cos(a), r * k * 1.14 * math.sin(a))) for a in (2 * math.pi * j / 20 for j in range(20))] for k in (.55, 1)]
    for j in range(20): bm.faces.new((top, R[0][j], R[0][(j + 1) % 20])); bm.faces.new((R[0][j], R[1][j], R[1][(j + 1) % 20], R[0][(j + 1) % 20]))
    domes.append(__import__("weapon_kit")._new(f"dome{i}", bm, steel))
ricasso = plate("ricasso", s3([(1.90, .15), (1.90, .15), (2.00, .27), (2.20, .20), (2.33, .0), (2.33, .0), (2.20, -.20), (2.00, -.27), (1.90, -.15), (1.90, -.15)], 4), 0, .118, gold, .025); inlay = plate("inlay", s3([(1.96, .10), (1.96, .10), (2.04, .165), (2.17, .11), (2.25, .0), (2.25, .0), (2.17, -.11), (2.04, -.165), (1.96, -.10), (1.96, -.10)], 4), .10, .130, night, .012)
sigil = [sweep("sigil", [(.134, 2.085 + .070 * math.cos(a), .070 * math.sin(a)) for a in (-2.2 + 4.4 * k / 14 for k in range(15))], [.003 + .013 * math.sin(math.pi * k / 14) for k in range(15)], glint, 5), ball("sigdot", .020, glint, (.126, 2.062, 0))]

# ---------------------------------------------------------------- grip and pommel
grip = loft("grip", [(-.86, 0, .098, .115, .115), (-.60, 0, .105, .125, .125), (-.20, 0, .095, .112, .112), (.20, 0, .10, .12, .12), (.56, 0, .098, .112, .112)], wrap, 12)
def gr(y): return float(__import__("numpy").interp(y, (-.86, -.60, -.20, .20, .56), (.115, .125, .112, .12, .112)))
cord = []
for s in (1, -1):                                           # two cords cross over each other, a diamond pattern as on real grips
    for i in range(9): y0 = -.80 + i * .148; cord.append(sweep("cord", [(math.sin(a) * (gr(y0) * .84 + .010), y0 + .148 * a / math.pi, s * math.cos(a) * (gr(y0) + .008)) for a in (math.pi * k / 6 for k in range(7))], .0135, gold if i in (0, 8) else mint, 4))
coll = [turned("coll1", [(.50, .10), (.51, .150), (.545, .160), (.58, .150), (.59, .10)], 0, gold, 12), turned("coll2", [(-.95, .08), (-.94, .150), (-.90, .165), (-.85, .150), (-.83, .10)], 0, gold, 12)]
cy, ro, ri, off = -1.235, .345, .262, -.125                  # crescent moon, open to the back
a0 = math.acos((ro * ro - ri * ri + off * off) / (2 * ro * off)); q = [(cy + ro * math.cos(a), ro * math.sin(a)) for a in (-a0 + 2 * a0 * k / 26 for k in range(27))]; b0 = math.atan2(q[-1][1], q[-1][0] - cy - off); q2 = [(cy + off + ri * math.cos(a), ri * math.sin(a)) for a in (b0 - 2 * b0 * k / 22 for k in range(23))][1:-1]
moonp = plate("crescent", q + q2, 0, .085, gold, .022); neck = turned("neck", [(-1.0, .09), (-.97, .115), (-.93, .10)], 0, gold, 10); orb = ball("orb", .128, orbm, (0, cy - .115, 0), True, 18); tint(orb, lambda p: (*lin("0E3F63")[:3], max(0, min(1, (math.hypot(p.y - cy + .115, p.z) / .128 - .45) * 1.6))))
holder = sweep("holder", [(.0, cy - .115 + .150 * math.cos(a), .150 * math.sin(a)) for a in (2 * math.pi * k / 24 for k in range(25))], .017, gold, 5, half=True); pin = [sweep("pin", [(.0, cy + .02, 0), (.0, cy + .12, 0)], .022, gold, 6, half=True)]
drop = [plate("drop", s3([(cy + .29, .0), (cy + .29, 0), (cy + .20, .055), (cy + .115, 0), (cy + .115, 0), (cy + .20, -.055), (cy + .29, 0), (cy + .29, 0)], 3)[:-1], .07, .108, night, .012)]

region([tail, *bead], "tail")
part("Blade", [blad, rings]); [part(f"Moon{i + 1}", [d], (0, A.MOONS[i][0], 0)) for i, d in enumerate(domes)]; part("Guard", [thorax, ruff, abdomen, head, eyes, glints, ricasso, inlay, sigil]); part("Antennae", ants, (0, 1.90, 0))
part("WingUp", [fore, frim, fv, fs], (0, *A.FORE_ROOT)); part("TailUp", [hind, hrim, hv, hs, tail, bead], (0, *A.HIND_ROOT)); part("Grip", [grip, cord, coll, neck, moonp, holder, pin, drop]); part("Orb", [orb], (0, cy - .115, 0))
point("Grip", 0, 0); point("HandLeft", -.55, 0); point("Tip", 5.62, 0); point("BladeStart", 2.3, 0); point("Core", A.MOONS[3][0], 0); point("Orb", cy - .115, 0); point("WingTipUp", *A.FORE[round(TIP * (len(A.FORE) - 1))], .43); point("WingTipLow", A.FORE[round(TIP * (len(A.FORE) - 1))][0], -1.99, .43)
done = join_parts()
if not QUICK: bake(done, OUT, "Moonmoth", 1024 if "--small" in sys.argv else 2048, {"Antennae": .7, "Orb": .6}, 10, {"cream": .36, "gold": .5, "mint": .45, "wrap": .5, "night": .55, "eye": .7})
twin(done, "WingUp", "WingLow"); twin(done, "TailUp", "TailLow"); finish(done)
T = [(tx[i], *A.TAIL[i]) for i in range(0, len(A.TAIL), 6)]; T[-1] = (tx[-1], *A.TAIL[-1])
rig(done, {"Fore": dict(part="WingUp", twin="WingLow", path=[(.075, 1.42, .14), (.13, 1.62, .74), (.26, 1.86, 1.32), (.44, 2.14, 1.95)]), "Hind": dict(part="TailUp", twin="TailLow", path=[(.055, 1.12, .13), (.08, .86, .70), (.17, .52, 1.30)]),
           "Tail": dict(part="TailUp", twin="TailLow", region="tail", parent=("Hind", 2), path=T), "Ant": dict(part="Antennae", both=True, path=[tuple(ANT[0]), tuple(ANT[len(ANT) // 3]), tuple(ANT[2 * len(ANT) // 3]), tuple(ANT[-1])])})
export(OUT, "Moonmoth")
