TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Waldgeist", "Forest Spirit", 0, -11, (1,.8,.4), .5
start(0, -11)
RED = paint("Red", .6, .1); CREAM = paint("Cream", .5, .1); GILL = glowpaint("Gill", 1.05, .6, .3); WOOD = mat("Wood", "7a4a26", .5); painted(WOOD, "6e3f1f", "a06834", 1.3); WE = mat("WoodEdge", "9a6233", .55); ROOT = mat("Root", "96602e", .5); painted(ROOT, "7a4820", "a86c36", 1.1); LIME = paint("Lime", .4, .14); LRIM = mat("LimeRim", "c4ee4a", .4); FLY = mat("Fly", "ffe680", .4, 0, "ffd040", 1.3)
g = dome([(.05,3.55),(1.4,3.35),(2.9,2.5),(4.1,1.35),(4.8,.25),(4.95,-.3)], 12, .45)
def cap(a, t): p = g(a, t); u = (a*12) % 1; return p-V3((p.x,p.y,0)).normalized()*(.1*max(0, 1-min(u, 1-u)*14)*max(0, t-.72)/.28)
red = lambda a, t: lerp(ramp([(0,"e8442c"),(.45,"d83428"),(.85,"c42a26"),(1,"8e1c1e")], t), lin("a02024"), .5*max(0, 1-min((a*12) % 1, 1-(a*12) % 1)*12)*max(0, t-.7)/.3)
skin("Cap", cap, Q(60,144), Q(12,26), [RED], red, .1)
n = Q(60,144); rows = ((4.95,-.28,"a82422"),(4.9,-.42,"b02824"),(4.7,-.5,"8a1c1c"),(4.42,-.38,"6e1616")); obj("Lip", [place(360*i/n, r, z) for i in range(n) for r, z, c in rows], [(i*4+j, ((i+1)%n)*4+j, ((i+1)%n)*4+j+1, i*4+j+1) for i in range(n) for j in range(3)], [RED], cols=[lin(c) for i in range(n) for r, z, c in rows], smooth=True, solid=.05)
G = 20; N = G*Q(6,10)
def gill(a, t): u = abs(((a*G) % 1)*2-1); r = .3+4.15*t; return place(360*a, r+(.18*(1-u*u) if t > .9 else 0), .55-.95*t**1.6-.16*(1-u**6)*math.sin(math.pi*min(1, t*1.02+.02))**.5)
def gillc(a, t): u = abs(((a*G) % 1)*2-1); return lerp(ramp([(0,"ffe08a"),(.35,"ffe9a0"),(.75,"ffc860"),(1,"f2a040")], t), lin("b8651c"), .85*u**7)
skin("Gills", gill, N, Q(6,14), [GILL], gillc, .04)
def spot(a, t, r, sq=1):
    p, nn, d = on(cap, a, t); s = nn.cross(d).normalized(); V, K = [], []; k = 9; ph = a*40
    def pt(x, y, lift):      # follow the curved cap
        q = p+s*x+d*y; rr = math.hypot(q.x, q.y); aa = math.atan2(q.y, q.x)/math.tau % 1; lo, hi = 0, 1
        for _ in range(16): m = (lo+hi)/2; lo, hi = (m, hi) if cap(aa, m).to_2d().length < rr else (lo, m)
        z, n2, _ = on(cap, aa, lo); return z+n2*lift
    for f_, l, c in ((1,.0,"d8a884"),(.98,.12,"f0cba6"),(.84,.2,"ffe6c8")):
        for i in range(k): w = 1+.08*math.sin(i*2.7+ph); V.append(pt(r*f_*w*math.cos(math.tau*i/k), r*sq*f_*w*math.sin(math.tau*i/k), l)); K.append(lin(c))
    V.append(pt(0,0,.22)); K.append(lin("ffeccf")); F = [(j*k+i, j*k+(i+1)%k, (j+1)*k+(i+1)%k, (j+1)*k+i) for j in range(2) for i in range(k)]+[(2*k+i, 2*k+(i+1)%k, 3*k) for i in range(k)]
    obj("Spot", V, F, [CREAM], cols=K)
for a, t, r, sq in ((.67,.74,.9,.85),(.745,.5,.9,.8),(.85,.72,1.05,.85),(.57,.7,.8,.9),(.485,.86,.6,.8),(.985,.72,.7,.9),(.82,.38,.35,.8),(.08,.5,.85,.85),(.2,.7,.8,.85),(.27,.35,.7,.9),(.35,.66,.95,.8),(.43,.42,.5,.9),(.6,.08,.6,.9),(.14,.9,.4,.8),(.93,.9,.3,.8)): spot(a, t, r, sq)
lime = lambda u, v: lerp(lerp(lin("4f9a12"), lin("9ade26"), u), lin("d8f56a"), .55*max(0, 1-v*5))
def sprout(a, t, s):
    p, nn, d = on(cap, a, t); q = p+(nn+UP*.8).normalized()*.6*s; pipe("Shoot", spline([p-nn*.1, p.lerp(q,.5)+V3((.05,0,0)), q], 5), [.13*s]*5+[.09*s], [STEMG], 6, smooth=True)
    for k in (-1, 1): petal("ShootLeaf", q, V3((k,0,.55 if k < 0 else .3)), V3((-.3*k,-.75,.7)), 1.05*s, .55*s, [LIME, LRIM], lime, .4, .12, .06, LEAF, .05)
STEMG = mat("StemGreen", "6cb01e", .4)
sprout(.86,.1,1.15); sprout(.55,.42,.95); sprout(.955,.58,.95); sprout(.25,.6,1.05)
turned("Collar", [(.25,.62),(.4,.6),(.62,.5)], [WOOD], Q(12,20))
path = [V3((0,0,.6)), V3((.06,0,-.6)), V3((-.05,0,-1.6))]+hook(.85, -3.65, 25, -2.5); m = len(path)
pipe("Trunk", path, [.52,.45,.41]+[.43]*(m-6)+[.42,.4,.36], [WOOD, WE], Q(8,12), .02, smooth=False)
k0 = Q(48,110); pipe("Root", twine(path, .33, 2.6, k0, 2.2, .24, .9), [.2]*(int(.9*k0)-int(.24*k0)+1), [ROOT], Q(6,10), smooth=True)
petal("L1", V3((.3,-.1,-1.55)), V3((.9,0,.6)), V3((-.3,-.8,.5)), 1.15, .7, [LIME, LRIM], lime, .3, .12, .06, LEAF, .05); petal("L2", V3((-.3,-.1,-2.3)), V3((-.5,0,.8)), V3((.4,-.8,.3)), 1.1, .65, [LIME, LRIM], lime, .3, .12, .06, LEAF, .05)
for x, y, z, r in ((-4.0,-.8,2.6,.19),(-2.8,1,3.6,.06),(2.7,-.6,3.6,.13),(-2.1,-.8,-1.5,.2),(-3.4,.8,-1.3,.09),(3.2,-.8,-1.6,.15),(4.1,.9,-1.0,.06)): ball("Firefly", (x,y,z), r, FLY, seg=10)
