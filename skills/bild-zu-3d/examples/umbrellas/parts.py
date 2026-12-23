"""building blocks shared by all umbrellas (on top of photo3d)"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from photo3d import *
import random
Q = lambda lo, hi: lo if LITE else hi
V3 = Vector; UP = V3((0, 0, 1)); rnd = random.Random(7)
def place(a, r, z): t = math.radians(a); return V3((r*math.cos(t), r*math.sin(t), z))
def curve(tab, t):
    for (a, x), (b, y) in zip(tab, tab[1:]):
        if t <= b: k = (t-a)/(b-a); return x+(y-x)*k
    return tab[-1][1]
def paint(name, rough=.5, es=.07, diff=1): return glowpaint(name, es, rough, diff)
def split(o, deg=35): o.modifiers.new("Split", "EDGE_SPLIT").split_angle = math.radians(deg); return o
def frame(c, n, up=UP):
    """x right, y up, z = n (towards the viewer)"""
    n = n.normalized(); x = up.cross(n).normalized(); y = n.cross(x); return Matrix.Translation(c) @ Matrix((x, y, n)).transposed().to_4x4()
def pipe(name, pts, rad, mats, sides=8, bevel=0, tip=None, colf=None, smooth=False, rot=0, sx=1):
    pts = [V3(p) for p in pts]; n = len(pts); R, K = [], []; u = None
    for i, p in enumerate(pts):
        t = (pts[min(i+1, n-1)]-pts[max(i-1, 0)]).normalized()
        if u is None: u = V3((0, -1, 0)) if abs(t.y) < .9 else V3((1, 0, 0))
        u = (u-t*u.dot(t)).normalized(); v = t.cross(u); r = rad[i] if isinstance(rad, (list, tuple)) else rad
        R.append([p+(u*math.cos(a)+v*math.sin(a)*sx)*r for a in [math.tau*j/sides+rot for j in range(sides)]])
        if colf: K += [colf(i/(n-1), j/sides) for j in range(sides)]
    if colf and tip is not None: K.append(colf(1, 0))
    o = loft(name, R, mats, bevel, tip=tip, cols=K or None, smooth=smooth); return split(o) if smooth else o
def ball(name, c, r, m, sc=(1, 1, 1), seg=None, colf=None, M=None):
    n = seg or Q(10, 20); k = n//2; R = []; c = V3(c)
    for i in range(1, k): R.append([V3((r*sc[0]*math.sin(math.pi*i/k)*math.cos(math.tau*j/n), r*sc[1]*math.sin(math.pi*i/k)*math.sin(math.tau*j/n), r*sc[2]*math.cos(math.pi*i/k))) for j in range(n)])
    A = V3((0, 0, r*sc[2])); V = [A]+[v for q in R for v in q]+[-A]; F = [(0, 1+j, 1+(j+1) % n) for j in range(n)]; b = len(V)-1
    for i in range(k-2): F += [(1+i*n+j, 1+(i+1)*n+j, 1+(i+1)*n+(j+1) % n, 1+i*n+(j+1) % n) for j in range(n)]
    F += [(b, b-n+(j+1) % n, b-n+j) for j in range(n)]; K = [colf(v) for v in V] if colf else None
    return obj(name, [(M @ v) if M else v+c for v in V], F, [m], cols=K, smooth=True)
def ring(name, M, R, r, m, sx=1, sy=1, seg=None, k=8, smooth=True):
    n = seg or Q(20, 40); V = [M @ V3(((R+r*math.cos(b))*math.cos(a)*sx, (R+r*math.cos(b))*math.sin(a)*sy, r*math.sin(b))) for a in [math.tau*i/n for i in range(n)] for b in [math.tau*j/k for j in range(k)]]
    return obj(name, V, [(i*k+j, ((i+1) % n)*k+j, ((i+1) % n)*k+(j+1) % k, i*k+(j+1) % k) for i in range(n) for j in range(k)], [m], smooth=smooth)
def prism(name, outer, inner, h, M, mats, bevel=.02):
    """flat plate with an optional hole; outlines are 2D lists, both with the same number of points"""
    n = len(outer); V = [M @ V3((x, y, z)) for z in (h/2, -h/2) for x, y in outer]; F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    if inner:
        V += [M @ V3((x, y, z)) for z in (h/2, -h/2) for x, y in inner]
        for i in range(n): j = (i+1) % n; F += [(i, j, 2*n+j, 2*n+i), (n+i, n+j, 3*n+j, 3*n+i), (2*n+i, 2*n+j, 3*n+j, 3*n+i)]
    else: F += [tuple(range(n)), tuple(range(n, 2*n))[::-1]]
    return obj(name, V, F, mats, bevel)
def gear(name, n, r0, r1, r2, h, M, mats, bevel=.02, rot=0):
    o, i = [], []
    for k in range(n):
        for f, r in ((-.27, r1), (-.2, r2), (.2, r2), (.27, r1)): a = math.tau*(k+f)/n+rot; o.append((r*math.cos(a), r*math.sin(a))); i.append((r0*math.cos(a), r0*math.sin(a)))
    return prism(name, o, i if r0 else None, h, M, mats, bevel)
PET = [(0,.38),(.12,.6),(.28,.86),(.45,1),(.6,.97),(.74,.78),(.86,.48),(.95,.18),(1,.01)]
LEAF = [(0,.05),(.12,.5),(.3,.9),(.45,1),(.65,.8),(.85,.36),(1,.01)]
def petal(name, o, d, up, L, W, mats, colf, bend=0, cup=.14, thick=.09, prof=PET, ridge=0, rows=None, half=None, curl=1):
    """thick curved petal or leaf. d = direction, up = its upper side, bend = how far it bows down (radians)"""
    rows = rows or Q(8, 16); half = half or Q(2, 5); d = d.normalized(); up = (up-d*up.dot(d)).normalized(); s = d.cross(up); p = V3(o); V, K = [], []
    for i in range(rows+1):
        u = i/rows; g = bend*u**curl; n = up*math.cos(g)+d*math.sin(g); w = W/2*curve(prof, u)
        for j in range(-half, half+1): v = j/half; V.append(p+s*(v*w)+n*(cup*2*w*v*v+ridge*(1-abs(v))*min(1, u*4)*(1-u))); K.append(colf(u, abs(v)))
        p = p+(d*math.cos(g)-up*math.sin(g))*(L/rows)
    m = 2*half+1; q = obj(name, V, [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(rows) for j in range(m-1)], mats, 0, False, K, True, thick)
    if len(mats) > 1: q.modifiers["Solid"].material_offset_rim = 1
    return split(q, 50)
class Shards:
    """many pointed low-poly shards (fur, feathers, icicles) in one mesh"""
    def __init__(s): s.V, s.F, s.K = [], [], []
    def add(s, o, d, up, L, W, T, c0, c1, belly=.35, droop=0):
        d = d.normalized(); up = (up-d*up.dot(d)).normalized(); x = d.cross(up); b = len(s.V); o = V3(o); m = o+d*(L*belly); g = -UP*droop*L
        s.V += [o+x*W*.3, o+up*T*.4, o-x*W*.3, o-up*T*.4, m+x*W*.5+g*.1, m+up*T*.5+g*.1, m-x*W*.5+g*.1, m-up*T*.5+g*.1, o+d*L+g]
        s.F += [(b+3, b+2, b+1, b)]+[(b+i, b+(i+1) % 4, b+4+(i+1) % 4, b+4+i) for i in range(4)]+[(b+4+i, b+4+(i+1) % 4, b+8) for i in range(4)]
        a, e = lin(c0), lin(c1); s.K += [a]*4+[lerp(a, e, .45), lerp(a, e, .7), lerp(a, e, .45), lerp(a, e, .3)]+[e]
    def box(s, M, w, h, t, c, skew=0):
        b = len(s.V); s.V += [M @ V3((x*w/2+y*skew, y*h/2, z*t/2)) for z in (1, -1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.K += [lin(c)]*8
        s.F += [(b, b+1, b+2, b+3), (b+7, b+6, b+5, b+4)]+[(b+i, b+4+i, b+4+(i+1) % 4, b+(i+1) % 4) for i in range(4)]
    def done(s, name, m, bevel=0): return obj(name, s.V, s.F, [m], bevel, cols=s.K)
def skin(name, fn, n, rows, mats, colf=None, thick=.06, a0=0, a1=1, closed=True, smooth=True, bevel=0):
    """surface fn(a 0..1 around, t 0..1 crown to hem) with thickness"""
    N = n if closed else n+1; V = [fn(a0+(a1-a0)*i/n, j/rows) for i in range(N) for j in range(rows+1)]; m = rows+1
    K = [colf(a0+(a1-a0)*i/n, j/rows) for i in range(N) for j in range(rows+1)] if colf else None
    return obj(name, V, [(i*m+j, i*m+j+1, ((i+1) % N)*m+j+1, ((i+1) % N)*m+j) for i in range(n) for j in range(rows)], mats, bevel, False, K, smooth, thick)
def dome(prof, ribs, taut=.5, scallop=0, phase=0):
    """round canopy from (distance, height) points; taut 1 = flat cloth between the ribs; scallop = hem lifts between ribs"""
    c = [(q.x, q.y) for q in spline([(r, z, 0) for r, z in prof], 96)]
    def fn(a, t):
        i = min(95, int(max(0, min(1, t))*96)); f = t*96-i; r, z = (c[i][k]+(c[i+1][k]-c[i][k])*f for k in (0, 1)); x = (a-phase)*ribs; k = math.floor(x+1e-9); u = x-k
        A, B = place(360*(k/ribs+phase), r, z), place(360*((k+1)/ribs+phase), r, z); q = A.lerp(B, u).lerp(place(360*a, r, z), 1-taut); b = 1-abs(2*u-1)**2.2
        q.z += scallop*b*t**4; q.x *= 1-.06*scallop*b*t**4; q.y *= 1-.06*scallop*b*t**4; return q
    return fn
def on(fn, a, t, lift=0):
    """point on a canopy, its outward normal and the direction down to the hem"""
    p = fn(a, t); e = .004; d = (fn(a, min(1, t+e))-fn(a, max(0, t-e))).normalized(); s = (fn(a+e, t)-fn(a-e, t)).normalized(); n = d.cross(s); n = n if n.dot(V3((p.x, p.y, 3))) > 0 else -n; return p+n*lift, n, d
def loop(fn, t, lift=0, n=None): n = n or Q(32, 96); return [on(fn, i/n, t, lift)[0] for i in range(n)]
def hook(r=.8, zc=-4, over=20, top=-2.6, n=None):
    n = n or Q(12, 26); return [V3((0, 0, top)), V3((0, 0, (top+zc)/2))]+[V3((r+r*math.cos(math.radians(180+(180+over)*i/n)), 0, zc+r*math.sin(math.radians(180+(180+over)*i/n)))) for i in range(n+1)]
def twine(path, R, turns, n, phase=0, a=0, b=1):
    """spiral around a path"""
    P_ = spline(path, n); out = []; u = V3((0, -1, 0))
    for i in range(int(a*n), int(b*n)+1):
        t = (P_[min(i+1, n)]-P_[max(i-1, 0)]).normalized(); u = (u-t*u.dot(t)).normalized(); g = math.tau*turns*i/n+phase; out.append(P_[i]+(u*math.cos(g)+t.cross(u)*math.sin(g))*R)
    return out
def drop(name, c, r, m, colf=None):
    prof = [(1.9, .02), (1.3, .28), (.7, .62), (.1, .92), (-.35, .93), (-.75, .66), (-.98, .2)]; n = Q(8, 16); return loft(name, [[V3(c)+V3((r*q*math.cos(math.tau*j/n), r*q*math.sin(math.tau*j/n), r*z)) for j in range(n)] for z, q in prof], [m], 0, smooth=True)
def eyes(name, M, dx, w, h, m, tilt=.35, dy=0, z=0):
    """two white glowing slits, inner ends lower"""
    s = Shards()
    for k in (-1, 1): s.box(M @ Matrix.Translation((k*dx, dy, z)) @ Matrix.Rotation(k*tilt, 4, "Z"), w, h, .08, "ffffff")
    s.done(name, m, .02)
