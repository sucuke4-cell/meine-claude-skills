# Procedural reconstruction of the shrine from the reference image (meters, +Y = back, front faces -Y).
# Dimensions were back-projected from the reference with a solved camera; see camera block at the end.
import bpy, bmesh, math, random
from mathutils import Vector as V

SC = bpy.data.scenes["Shrine"]
ROOT = "Shrine_Model"

# ---------- collections (rebuild-safe) ----------
root = bpy.data.collections.get(ROOT)
if root is None:
    root = bpy.data.collections.new(ROOT); SC.collection.children.link(root)
for ob in list(root.all_objects):
    me = ob.data
    bpy.data.objects.remove(ob, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)

def sub(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name); root.children.link(c)
    return c

# ---------- mesh builder ----------
class MB:
    def __init__(s): s.bm = bmesh.new()
    def v(s, p): return s.bm.verts.new(p)
    def f(s, vs):
        try: return s.bm.faces.new(vs)
        except ValueError: return None
    def hexa(s, c):
        vs = [s.v(p) for p in c]
        for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            s.f([vs[i] for i in idx])
    def box(s, x0, x1, y0, y1, z0, z1):
        s.hexa([V((x0, y0, z0)), V((x1, y0, z0)), V((x1, y1, z0)), V((x0, y1, z0)),
                V((x0, y0, z1)), V((x1, y0, z1)), V((x1, y1, z1)), V((x0, y1, z1))])
    def cbox(s, cx, cy, hx, hy, z0, z1): s.box(cx - hx, cx + hx, cy - hy, cy + hy, z0, z1)
    def frustum(s, cx, cy, hb, ht, z0, z1, hby=None, hty=None):
        hby = hb if hby is None else hby; hty = ht if hty is None else hty
        s.hexa([V((cx - hb, cy - hby, z0)), V((cx + hb, cy - hby, z0)), V((cx + hb, cy + hby, z0)), V((cx - hb, cy + hby, z0)),
                V((cx - ht, cy - hty, z1)), V((cx + ht, cy - hty, z1)), V((cx + ht, cy + hty, z1)), V((cx - ht, cy + hty, z1))])
    def lbox(s, O, eu, en, ez, u0, u1, v0, v1, w0, w1):
        P = lambda u, v, w: O + eu * u + en * v + ez * w
        s.hexa([P(u0, v0, w0), P(u1, v0, w0), P(u1, v1, w0), P(u0, v1, w0),
                P(u0, v0, w1), P(u1, v0, w1), P(u1, v1, w1), P(u0, v1, w1)])
    def beam(s, a, b, w, h, up=V((0, 0, 1))):
        a, b = V(a), V(b); d = (b - a).normalized()
        sd = d.cross(up).normalized(); uv = sd.cross(d).normalized()
        ring = lambda p: [p - sd * w / 2 - uv * h / 2, p + sd * w / 2 - uv * h / 2, p + sd * w / 2 + uv * h / 2, p - sd * w / 2 + uv * h / 2]
        s.hexa(ring(a) + ring(b))
    def cyl(s, cx, cy, z0, z1, r, seg=16, r1=None):
        r1 = r if r1 is None else r1
        b = [s.v((cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z0)) for i in range(seg)]
        t = [s.v((cx + r1 * math.cos(2 * math.pi * i / seg), cy + r1 * math.sin(2 * math.pi * i / seg), z1)) for i in range(seg)]
        for i in range(seg):
            j = (i + 1) % seg; s.f([b[i], b[j], t[j], t[i]])
        s.f(b[::-1]); s.f(t)
    def grid_solid(s, T, B, ends=True, sides=True):
        nu, nv = len(T), len(T[0])
        tv = [[s.v(p) for p in row] for row in T]; bv = [[s.v(p) for p in row] for row in B]
        for i in range(nu - 1):
            for j in range(nv - 1):
                s.f([tv[i][j], tv[i + 1][j], tv[i + 1][j + 1], tv[i][j + 1]])
                s.f([bv[i][j], bv[i][j + 1], bv[i + 1][j + 1], bv[i + 1][j]])
        if sides:
            for i in range(nu - 1):
                for j in (0, nv - 1): s.f([tv[i][j], bv[i][j], bv[i + 1][j], tv[i + 1][j]])
        if ends:
            for j in range(nv - 1):
                for i in (0, nu - 1): s.f([tv[i][j], tv[i][j + 1], bv[i][j + 1], bv[i][j]])
    def obj(s, name, coll, merge=False):
        if merge: bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
        return ob

lerp = lambda a, b, t: a + (b - a) * t

# ---------- key dimensions ----------
Xc, Yf, Yb = -0.385, -1.221, 3.279           # building center X, front / back column lines
Ym = (Yf + Yb) / 2
XS = [-3.0355, -1.477, 0.7065, 2.2655]        # column X (bays 1.56 / 2.18 / 1.56)
XwL, XwR = XS[0], XS[3]
Ymid = Yf + 2.25
Zd = 0.674                                    # deck / floor top
COL_R, Z_COLTOP = 0.14, 3.09
OVH = 2.5                                     # eave overhang from column lines
XeL, XeR, YeF, YeB = XwL - OVH, XwR + OVH, Yf - OVH, Yb + OVH
SORI = 0.38                                   # eave corner upsweep
DECK = (-4.181, 3.411, -2.239, 4.26)          # x0, x1, y0, y1
G = 3.937                                     # upper roof half width (barge line)
GF = G - 0.35                                 # gable face plane offset
YBU, ZBU, ZR = -0.87, 4.92, 7.07              # upper roof base Y / top Z, ridge top Z
ZLI, YLI = 4.78, -0.70                        # lower roof inner edge height / front Y

columns = [(x, Yf) for x in XS] + [(x, Yb) for x in XS] + [(XwL, Ymid), (XwR, Ymid)]

# ---------- base slab ----------
m = MB(); m.box(-5.93, 5.16, -3.60, 4.50, -0.15, 0.012); m.obj("Base_Slab", sub("Base"))  # top just above grid to avoid z-fighting

# ---------- stone at stair foot ----------
m = MB(); bm = m.bm
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(0.62, 0.50, 0.42), verts=bm.verts)
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.08, segments=1, affect='EDGES')
rnd = random.Random(7)
for vt in bm.verts:
    vt.co += V((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(-0.02, 0.03)))
    vt.co.z = max(vt.co.z, -0.21)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(math.radians(22), 3, 'Z'))
bmesh.ops.translate(bm, verts=bm.verts, vec=(0.98, -2.98, 0.21))
m.obj("Step_Stone", sub("Base"))

# ---------- deck ----------
dx0, dx1, dy0, dy1 = DECK
m = MB()
n = 22; w = (dy1 - dy0) / n
for i in range(n): m.box(dx0, dx1, dy0 + i * w, dy0 + (i + 1) * w, Zd - 0.06, Zd)
m.obj("Deck_Floor", sub("Deck"))

m = MB()
# fascia boards and bottom sills
for (x0, x1, y0, y1) in [(dx0, dx1, dy0 - 0.03, dy0 + 0.03), (dx0, dx1, dy1 - 0.03, dy1 + 0.03),
                         (dx0 - 0.03, dx0 + 0.03, dy0, dy1), (dx1 - 0.03, dx1 + 0.03, dy0, dy1)]:
    m.box(x0, x1, y0, y1, 0.50, Zd - 0.06)
for (x0, x1, y0, y1) in [(dx0 - 0.06, dx1 + 0.06, dy0 - 0.06, dy0 + 0.06), (dx0 - 0.06, dx1 + 0.06, dy1 - 0.06, dy1 + 0.06),
                         (dx0 - 0.06, dx0 + 0.06, dy0, dy1), (dx1 - 0.06, dx1 + 0.06, dy0, dy1)]:
    m.box(x0, x1, y0, y1, 0.0, 0.09)
# skirt slats + backing panels
SL, SP = 0.06, 0.14
def slats_x(y, x0, x1, skip=None, out=-1):
    k = int((x1 - x0) / SP)
    for i in range(k):
        x = x0 + (i + 0.5) * (x1 - x0) / k
        if skip and skip[0] < x < skip[1]: continue
        m.box(x - SL / 2, x + SL / 2, y - 0.015, y + 0.015, 0.09, 0.50)
    m.box(x0, x1, y - out * 0.05 - 0.01, y - out * 0.05 + 0.01, 0.09, 0.50)
def slats_y(x, y0, y1, out=1):
    k = int((y1 - y0) / SP)
    for i in range(k):
        y = y0 + (i + 0.5) * (y1 - y0) / k
        m.box(x - 0.015, x + 0.015, y - SL / 2, y + SL / 2, 0.09, 0.50)
    m.box(x - out * 0.05 - 0.01, x - out * 0.05 + 0.01, y0, y1, 0.09, 0.50)
slats_x(dy0, dx0, dx1, skip=(Xc - 1.0, Xc + 1.0), out=-1)
slats_x(dy1, dx0, dx1, out=1)
slats_y(dx0, dy0, dy1, out=-1)
slats_y(dx1, dy0, dy1, out=1)
m.obj("Deck_Skirt", sub("Deck"))

# ---------- stairs ----------
m = MB()
RISE, NT, TD = Zd / 6, 5, 0.17
ys0 = -3.087
for k in range(1, NT + 1):
    m.box(Xc - 0.93, Xc + 0.93, ys0 + (k - 1) * TD, dy0, (k - 1) * RISE, k * RISE)
    m.box(Xc - 0.93, Xc + 0.93, ys0 + (k - 1) * TD - 0.03, ys0 + (k - 1) * TD + 0.06, k * RISE - 0.035, k * RISE)  # nosing
for sx in (-0.98, 0.98):
    m.beam((Xc + sx, -3.14, 0.11), (Xc + sx, -2.18, 0.80), 0.10, 0.24)
m.obj("Stairs", sub("Deck"))

# ---------- railings ----------
m = MB()
def post(x, y, z0, top, r):
    m.cyl(x, y, z0, top - 0.07, r, 12)
    m.cyl(x, y, top - 0.07, top - 0.035, r + 0.015, 12)
    m.cyl(x, y, top - 0.035, top, r + 0.005, 12, r1=r * 0.45)
def rails(p, q):
    for z0, z1 in ((1.08, 1.15), (0.86, 0.92)):
        m.beam((p[0], p[1], (z0 + z1) / 2), (q[0], q[1], (z0 + z1) / 2), 0.06, z1 - z0)
RY = -2.18
FL = [(-4.12, RY), (-2.80, RY), (Xc - 0.98, RY)]
FR = [(Xc + 0.98, RY), (1.99, RY), (3.35, RY)]
SY = [RY, -0.90, 0.38, 1.66, 2.94, 4.20]
LS = [(-4.12, y) for y in SY]; RS = [(3.35, y) for y in SY]
BK = [(lerp(-4.12, 3.35, i / 6), 4.20) for i in range(7)]
corners = {(-4.12, RY), (3.35, RY), (-4.12, 4.20), (3.35, 4.20)}
allp = []
for seq in (FL, FR, LS, RS, BK):
    for a, b in zip(seq, seq[1:]): rails(a, b)
    allp += seq
for p in set(allp):
    if p in corners: post(p[0], p[1], 0.0, 1.31, 0.07)
    else: post(p[0], p[1], Zd - 0.06, 1.28, 0.055)
m.obj("Railings", sub("Deck"))

# ---------- columns ----------
m = MB()
for (x, y) in columns:
    m.cyl(x, y, Zd, Z_COLTOP, COL_R, 16)
    m.cyl(x, y, Zd, Zd + 0.08, COL_R + 0.035, 16)   # base ring
m.obj("Columns", sub("Hall"))

# ---------- walls (per wall line) ----------
walls = [  # name, column points, outward normal, bay kinds
    ("Front", [(x, Yf) for x in XS], V((0, -1, 0)), ["win", "door", "win"]),
    ("Back", [(x, Yb) for x in XS], V((0, 1, 0)), ["plain", "plain", "plain"]),
    ("Left", [(XwL, Yf), (XwL, Ymid), (XwL, Yb)], V((-1, 0, 0)), ["win", "win"]),
    ("Right", [(XwR, Yf), (XwR, Ymid), (XwR, Yb)], V((1, 0, 0)), ["win", "win"]),
]
EZ = V((0, 0, 1))
for name, pts, nrm, kinds in walls:
    m = MB()
    P0, PN = V((*pts[0], 0)), V((*pts[-1], 0))
    eu = (PN - P0).normalized(); Lw = (PN - P0).length
    # continuous members along the whole wall line
    for (w0, w1, hv, ext) in ((Zd, 0.80, 0.10, 0.10), (2.44, 2.57, 0.07, 0.22), (2.79, Z_COLTOP, 0.11, 0.30), (3.62, 3.76, 0.10, 0.62)):
        m.lbox(P0, eu, nrm, EZ, -ext, Lw + ext, -hv, hv, w0, w1)
    for (a, b), kind in zip(zip(pts, pts[1:]), kinds):
        O = V((*a, 0)); L = (V((*b, 0)) - O).length
        u0, u1 = COL_R * 0.8, L - COL_R * 0.8
        lb = lambda *k: m.lbox(O, eu, nrm, EZ, *k)
        if kind == "win":
            lb(u0, u1, -0.03, 0.03, 0.80, 1.43)
            lb(u0, u1, -0.07, 0.07, 1.43, 1.52)
            lb(u0, u0 + 0.07, -0.05, 0.05, 1.52, 2.44); lb(u1 - 0.07, u1, -0.05, 0.05, 1.52, 2.44)
            a0, a1 = u0 + 0.07, u1 - 0.07; k = int((a1 - a0) / 0.05)
            for i in range(k):
                c = a0 + (i + 0.5) * (a1 - a0) / k; lb(c - 0.0125, c + 0.0125, -0.02, 0.02, 1.52, 2.44)
            for zz in (1.82, 2.13): lb(a0, a1, -0.045, -0.02, zz, zz + 0.025)
            lb(a0, a1, -0.14, -0.12, 1.52, 2.44)
        elif kind == "door":
            lb(u0, u1, -0.03, 0.03, 0.80, 1.34)
            lb(u0, u1, -0.06, 0.06, 1.34, 1.44)
            for (z0, z1) in ((1.44, 1.85), (1.90, 2.25)):
                st = 0.05; pw = (u1 - u0 - 6 * st) / 5
                for i in range(6): lb(u0 + i * (pw + st), u0 + i * (pw + st) + st, -0.04, 0.05, z0, z1)
                for i in range(5):
                    c0 = u0 + st + i * (pw + st); lb(c0, c0 + pw, -0.01, 0.03, z0 + 0.03, z1 - 0.03)
                lb(u0, u1, -0.02, 0.02, z0, z1)
            lb(u0, u1, -0.05, 0.05, 1.85, 1.90)
            lb(u0, u1, -0.05, 0.05, 2.25, 2.28)
            lb(u0, u1, -0.02, 0.02, 2.28, 2.44)
            nc = 6; cw = (u1 - u0) / nc
            for i in range(nc): lb(u0 + i * cw + 0.04, u0 + (i + 1) * cw - 0.04, 0.02, 0.05, 2.315, 2.405)
        else:
            lb(u0, u1, -0.03, 0.03, 0.80, 2.44)
            lb(u0, u1, -0.06, 0.06, 1.43, 1.52)
        # transom with studs, upper wall between brackets, centre strut
        lb(u0, u1, -0.02, 0.02, 2.57, 2.79)
        for t in (1 / 3, 2 / 3): lb(L * t - 0.035, L * t + 0.035, -0.05, 0.05, 2.57, 2.79)
        lb(u0, u1, -0.03, 0.03, Z_COLTOP, 3.62)
        lb(L / 2 - 0.06, L / 2 + 0.06, -0.08, 0.08, Z_COLTOP, 3.36)
        lb(L / 2 - 0.10, L / 2 + 0.10, -0.10, 0.10, 3.36, 3.47)
        lb(L / 2 - 0.36, L / 2 + 0.36, -0.07, 0.07, 3.47, 3.62)
    m.obj("Wall_" + name, sub("Hall"))

# ---------- bracket sets (tokyo) ----------
m = MB()
def makito(x, y, z0):
    m.frustum(x, y, 0.065, 0.085, z0, z0 + 0.10)
for (x, y) in columns:
    on_fb = abs(y - Yf) < 1e-6 or abs(y - Yb) < 1e-6
    on_lr = abs(x - XwL) < 1e-6 or abs(x - XwR) < 1e-6
    m.frustum(x, y, 0.13, 0.17, Z_COLTOP, 3.24)                         # daito
    m.box(x - 0.50, x + 0.50, y - 0.07, y + 0.07, 3.24, 3.37)           # tier-1 cross arms
    m.box(x - 0.07, x + 0.07, y - 0.50, y + 0.50, 3.24, 3.37)
    for dx, dy in ((0, 0), (0.42, 0), (-0.42, 0), (0, 0.42), (0, -0.42)): makito(x + dx, y + dy, 3.37)
    outs = []
    if on_fb: outs.append(V((0, -1 if abs(y - Yf) < 1e-6 else 1, 0)))
    if on_lr: outs.append(V((-1 if abs(x - XwL) < 1e-6 else 1, 0, 0)))
    if on_fb: m.box(x - 0.42, x + 0.42, y - 0.07, y + 0.07, 3.47, 3.62)
    if on_lr: m.box(x - 0.07, x + 0.07, y - 0.42, y + 0.42, 3.47, 3.62)
    for o in outs:                                                       # tier-2 outward arms to the eave purlin
        a = V((x, y, 3.545)) - o * 0.2; b = V((x, y, 3.545)) + o * 0.74
        m.beam(a, b, 0.14, 0.15)
        makito(*(V((x, y, 0)) + o * 0.42).xy, 3.37)
    if len(outs) == 2:                                                   # corner: diagonal arm
        dvec = (outs[0] + outs[1]).normalized()
        m.beam(V((x, y, 3.545)), V((x, y, 3.545)) + dvec * 1.0, 0.14, 0.15)
m.obj("Brackets", sub("Hall"))

# eave purlin (dashi-geta) ring at 0.6 outside the column lines
m = MB()
o6 = 0.6
m.box(XwL - o6 - 0.07, XwR + o6 + 0.07, Yf - o6 - 0.07, Yf - o6 + 0.07, 3.62, 3.76)
m.box(XwL - o6 - 0.07, XwR + o6 + 0.07, Yb + o6 - 0.07, Yb + o6 + 0.07, 3.62, 3.76)
m.box(XwL - o6 - 0.07, XwL - o6 + 0.07, Yf - o6 - 0.07, Yb + o6 + 0.07, 3.62, 3.76)
m.box(XwR + o6 - 0.07, XwR + o6 + 0.07, Yf - o6 - 0.07, Yb + o6 + 0.07, 3.62, 3.76)
m.obj("Eave_Purlins", sub("Hall"))

# ---------- plaque (hengaku) ----------
m = MB()
tilt = math.radians(10)
a_ = V((1, 0, 0)); b_ = V((0, math.sin(tilt), math.cos(tilt))); n_ = V((0, -math.cos(tilt), math.sin(tilt)))
PW, PH, FW = 1.15, 1.05, 0.09
O = V((Xc + 0.08 - PW / 2, Yf - 0.34, 3.22 - PH / 2))
pb = lambda *k: m.lbox(O, a_, n_, b_, *k)
pb(0, PW, 0, 0.07, 0, FW); pb(0, PW, 0, 0.07, PH - FW, PH)
pb(0, FW, 0, 0.07, FW, PH - FW); pb(PW - FW, PW, 0, 0.07, FW, PH - FW)
pb(FW, PW - FW, 0, 0.035, FW, PH - FW)
m.obj("Plaque", sub("Hall"))

# ---------- eave geometry helpers ----------
def rise_x(x):
    half = (XeR - XeL) / 2; a = half - 3.0; t = max(0.0, (abs(x - (XeL + XeR) / 2) - a) / (half - a)); return SORI * t * t
def rise_y(y):
    half = (YeB - YeF) / 2; a = half - 3.0; t = max(0.0, (abs(y - (YeF + YeB) / 2) - a) / (half - a)); return SORI * t * t
Z_FT, Z_SOF_E, Z_SOF_W = 4.02, 3.885, 3.845      # fascia top, soffit at eave / at wall line

eave_c = [V((XeL, YeF)), V((XeR, YeF)), V((XeR, YeB)), V((XeL, YeB))]
wall_c = [V((XwL, Yf)), V((XwR, Yf)), V((XwR, Yb)), V((XwL, Yb))]
inner_c = [V((Xc - GF, YLI)), V((Xc + GF, YLI)), V((Xc + GF, 2 * Ym - YLI)), V((Xc - GF, 2 * Ym - YLI))]

# ---------- lower (hip) roof: closed shell, 4 sides merged along the hips ----------
m = MB()
NV = 5
for k in range(4):
    e0, e1 = eave_c[k], eave_c[(k + 1) % 4]; w0, w1 = wall_c[k], wall_c[(k + 1) % 4]; i0, i1 = inner_c[k], inner_c[(k + 1) % 4]
    nu = 28 if k % 2 == 0 else 22
    T, B = [], []
    for iu in range(nu + 1):
        u = iu / nu; eo = lerp(e0, e1, u)
        r = rise_x(eo.x) if k % 2 == 0 else rise_y(eo.y)
        trow, brow = [], []
        for iv in range(NV + 1):
            v = iv / NV; fall = (1 - v) ** 1.5
            pt = lerp(eo, lerp(i0, i1, u), v)
            trow.append(V((pt.x, pt.y, lerp(Z_FT, ZLI, v) - 0.06 * math.sin(math.pi * v) + r * fall)))
            pb_ = lerp(eo, lerp(w0, w1, u), v)
            brow.append(V((pb_.x, pb_.y, lerp(Z_SOF_E, Z_SOF_W, v) + r * fall)))
        T.append(trow); B.append(brow)
    m.grid_solid(T, B, ends=False)
m.obj("Roof_Lower", sub("Roof"), merge=True)

# ---------- rafters (taruki) + corner rafters + corner bells ----------
m = MB()
RW, RH, RS = 0.075, 0.085, 0.22
def soffit_z(v, r): return lerp(Z_SOF_E, Z_SOF_W, v) + r * (1 - v) ** 1.5
def rafter(p_out, p_in, z_out, z_in):
    m.beam(V((p_out.x, p_out.y, z_out - RH / 2)), V((p_in.x, p_in.y, z_in - RH / 2)), RW, RH)
# front / back
for (ye, yw, sgn) in ((YeF, Yf, 1), (YeB, Yb, -1)):
    k = int((XeR - XeL - 0.2) / RS)
    for i in range(k + 1):
        x = XeL + 0.1 + i * (XeR - XeL - 0.2) / k
        r = rise_x(x)
        if x > XwR: vh = (XeR - x) / OVH; yin = ye + sgn * OVH * vh; zin = soffit_z(vh, SORI)
        elif x < XwL: vh = (x - XeL) / OVH; yin = ye + sgn * OVH * vh; zin = soffit_z(vh, SORI)
        else: yin = yw; zin = soffit_z(1.0, r)
        rafter(V((x, ye + sgn * 0.03)), V((x, yin)), soffit_z(0, r), zin)
# sides
for (xe, xw, sgn) in ((XeL, XwL, 1), (XeR, XwR, -1)):
    k = int((YeB - YeF - 0.2) / RS)
    for i in range(k + 1):
        y = YeF + 0.1 + i * (YeB - YeF - 0.2) / k
        r = rise_y(y)
        if y > Yb: vh = (YeB - y) / OVH; xin = xe + sgn * OVH * vh; zin = soffit_z(vh, SORI)
        elif y < Yf: vh = (y - YeF) / OVH; xin = xe + sgn * OVH * vh; zin = soffit_z(vh, SORI)
        else: xin = xw; zin = soffit_z(1.0, r)
        rafter(V((xe + sgn * 0.03, y)), V((xin, y)), soffit_z(0, r), zin)
for ec, wc in zip(eave_c, wall_c):
    d = (ec - wc).normalized()
    tip = ec + d * 0.12
    m.beam(V((wc.x, wc.y, 3.70)), V((tip.x, tip.y, Z_SOF_E + SORI - 0.08)), 0.15, 0.19)
m.obj("Rafters", sub("Roof"))

m = MB()
for ec, wc in zip(eave_c, wall_c):
    p = lerp(wc, ec, 0.40)
    m.cyl(p.x, p.y, 3.58, 3.84, 0.015, 8)
    m.cyl(p.x, p.y, 3.46, 3.58, 0.06, 12, r1=0.045)
    m.cyl(p.x, p.y, 3.37, 3.46, 0.005, 12, r1=0.06)
m.obj("Corner_Bells", sub("Roof"))

# ---------- upper (gable) roof ----------
def up_top(t, x):
    edge = max(0.0, (abs(x - Xc) - (G - 0.75)) / 0.75)
    return lerp(ZBU, ZR, t) - 0.14 * math.sin(math.pi * t) + 0.10 * min(edge, 1.0) ** 1.5
def up_y(t, front=True):
    y = lerp(YBU, Ym, t); return y if front else 2 * Ym - y
UT = 0.15
xs_u = sorted(set([Xc - G, Xc - G + 0.25, Xc - G + 0.75, Xc + G - 0.75, Xc + G - 0.25, Xc + G] +
                  [lerp(Xc - G + 0.75, Xc + G - 0.75, i / 10) for i in range(11)]))
NT_ = 10
m = MB()
for front in (True, False):
    T = [[V((x, up_y(j / NT_, front), up_top(j / NT_, x))) for j in range(NT_ + 1)] for x in xs_u]
    B = [[V((p.x, p.y, p.z - UT)) for p in row] for row in T]
    m.grid_solid(T, B)
m.obj("Roof_Upper", sub("Roof"))

# ridge + ornaments
m = MB()
m.box(Xc - G - 0.02, Xc + G + 0.02, Ym - 0.20, Ym + 0.20, ZR - 0.12, ZR + 0.13)
m.box(Xc - G - 0.05, Xc + G + 0.05, Ym - 0.13, Ym + 0.13, ZR + 0.13, ZR + 0.19)
m.obj("Ridge", sub("Roof"))
m = MB()
for sx in (-1, 1):
    x0 = Xc + sx * (G - 0.10); zb = ZR + 0.19
    m.box(x0 - 0.09, x0 + 0.09, Ym - 0.08, Ym + 0.08, zb, zb + 0.20)
    R, zc, na = 0.36, zb + 0.20 + 0.36, 14
    T, B = [], []
    for i in range(na + 1):
        a = i / na; th = math.radians(200 + 140 * a); thick = 0.17 * (1 - 0.6 * abs(2 * a - 1))
        po = V((x0 + R * math.cos(th), 0, zc + R * math.sin(th))); pi_ = V((x0 + (R - thick) * math.cos(th), 0, zc + (R - thick) * math.sin(th)))
        T.append([V((po.x, Ym + 0.07, po.z)), V((pi_.x, Ym + 0.07, pi_.z))])
        B.append([V((po.x, Ym - 0.07, po.z)), V((pi_.x, Ym - 0.07, pi_.z))])
    m.grid_solid(T, B)
m.obj("Ridge_Ornaments", sub("Roof"))

# barge boards (hafu) + end blocks + gegyo
m = MB()
ts = [j / NT_ for j in range(NT_ + 1)]
for sx in (-1, 1):
    xo = Xc + sx * G; xi = Xc + sx * (G - 0.10)
    path = [(up_y(t, True), up_top(t, xo) - UT) for t in ts] + [(up_y(t, False), up_top(t, xo) - UT) for t in reversed(ts[:-1])]
    T = [[V((xo, y, z)), V((xi, y, z))] for y, z in path]
    B = [[V((xo, y, z - 0.30)), V((xi, y, z - 0.30))] for y, z in path]
    m.grid_solid(T, B)
    for yb_ in (YBU + 0.06, 2 * Ym - YBU - 0.06):
        xa, xb = sorted((xo + sx * 0.02, xo - sx * 0.16))
        m.box(xa, xb, yb_ - 0.10, yb_ + 0.10, ZBU - UT - 0.40, ZBU - UT - 0.12)
    xg = xo - sx * 0.04
    m.box(min(xg, xg - sx * 0.06), max(xg, xg - sx * 0.06), Ym - 0.28, Ym + 0.28, ZR - UT - 0.62, ZR - UT - 0.25)
m.obj("Barge_Boards", sub("Roof"))

# gable faces (tsuma) with vertical battens and base beam
m = MB()
for sx in (-1, 1):
    xp = Xc + sx * GF
    ys_ = [lerp(YLI, 2 * Ym - YLI, i / 16) for i in range(17)]
    def under(y):
        front = y <= Ym; yy = y if front else 2 * Ym - y; t = (yy - YBU) / (Ym - YBU)
        return up_top(t, xp) - UT
    T = [[V((xp, y, ZLI)), V((xp, y, under(y)))] for y in ys_]
    B = [[V((xp - sx * 0.06, y, ZLI)), V((xp - sx * 0.06, y, under(y)))] for y in ys_]
    m.grid_solid(T, B)
    m.box(min(xp, xp + sx * 0.10), max(xp, xp + sx * 0.10), YLI - 0.05, 2 * Ym - YLI + 0.05, ZLI, ZLI + 0.16)
    k = 12
    for i in range(1, k):
        y = lerp(YLI, 2 * Ym - YLI, i / k); zt = under(y) - 0.02
        if zt > ZLI + 0.25: m.box(min(xp, xp + sx * 0.05), max(xp, xp + sx * 0.05), y - 0.03, y + 0.03, ZLI + 0.16, zt)
m.obj("Gable_Faces", sub("Roof"))

# ---------- side gate (two posts, curved gable roof, ridge along Y) ----------
GX, GY1, GY2 = 4.15, -1.983, 0.658
m = MB()
for gy in (GY1, GY2):
    m.cbox(GX, gy, 0.30, 0.30, 0.0, 0.08)
    m.cbox(GX, gy, 0.24, 0.24, 0.08, 0.16)
    m.cyl(GX, gy, 0.16, 0.40, 0.19, 16)
    m.cyl(GX, gy, 0.40, 2.50, 0.14, 16)
    m.frustum(GX, gy, 0.15, 0.19, 2.50, 2.60)
    m.box(GX - 0.35, GX + 0.35, gy - 0.07, gy + 0.07, 2.60, 2.70)
m.box(GX - 0.06, GX + 0.06, GY1 - 0.22, GY2 + 0.22, 2.02, 2.17)
m.box(GX - 0.06, GX + 0.06, GY1 - 0.16, GY2 + 0.16, 2.30, 2.40)
m.box(GX - 0.08, GX + 0.08, GY1 - 0.33, GY2 + 0.33, 2.70, 2.85)
m.obj("Gate_Frame", sub("Gate"))
GRY0, GRY1, GHW = GY1 - 0.32, GY2 + 0.32, 1.15
gz = lambda s: 2.95 - 0.52 * (0.75 * abs(s) + 0.25 * s * s)
m = MB()
ss = [lerp(-1, 1, i / 14) for i in range(15)]
T = [[V((GX + s * GHW, GRY0, gz(s))), V((GX + s * GHW, GRY1, gz(s)))] for s in ss]
B = [[V((p.x, p.y, p.z - 0.09)) for p in row] for row in T]
m.grid_solid(T, B)
for (y0, y1) in ((GRY0 - 0.06, GRY0 + 0.01), (GRY1 - 0.01, GRY1 + 0.06)):
    sb = [lerp(-1.05, 1.05, i / 14) for i in range(15)]
    T = [[V((GX + s * GHW, y0, gz(s) + 0.02)), V((GX + s * GHW, y1, gz(s) + 0.02))] for s in sb]
    B = [[V((p.x, p.y, p.z - 0.18)) for p in row] for row in T]
    m.grid_solid(T, B)
m.box(GX - 0.12, GX + 0.12, GRY0 - 0.03, GRY1 + 0.03, 2.92, 3.04)
m.frustum(GX, GRY0 - 0.06, 0.15, 0.19, 2.86, 3.13, hby=0.06, hty=0.06)
m.frustum(GX, GRY1 + 0.06, 0.13, 0.16, 2.86, 3.10, hby=0.05, hty=0.05)
m.obj("Gate_Roof", sub("Gate"))

result = {"objects": len(root.all_objects), "polys": sum(len(o.data.polygons) for o in root.all_objects)}
