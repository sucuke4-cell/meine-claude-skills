TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Lantern Brolly", "Gulpmaw", 0, 9, (1,.75,.4), .45
start(0, 9)
SKIN = paint("GulpSkin", .5, .1); FIN = glowpaint("GulpFin", .45, .5, .62); LIP = mat("Lip", "e8848a", .4); TOOTH = mat("Tooth", "fff3d2", .3); DARK = mat("Socket", "1e0a26", .7); EYE = mat("Eye", "ffffff", .4, 0, "ffffff", 2.4)
IRON = mat("Iron", "2b3448", .4, .3); IE = mat("IronEdge", "8a9abc", .35, .4); LAMP = glowpaint("LampGlow", 1.5, .4, .3); SPOT = mat("GlowSpot", "ffa53a", .4, 0, "ff8a12", 1.4); WART = mat("Wart", "ffb95e", .5); SHELL = mat("Shell", "d9c9b8", .7); HOLE = mat("Hole", "4a3a44", .8)
RED = mat("Red", "e2304a", .5); CREAM = mat("Cream", "fff0d2", .5); WOOD = mat("Wood", "a9713c", .6); TONG = mat("Tongue", "f0587c", .35); MOUTH = paint("MouthIn", .5, .16)
BODY = [(0,"3f2b6c"),(.35,"54307c"),(.62,"7c3a82"),(.82,"bb5580"),(.94,"ee9a7e"),(1,"ffd2a2")]; FR = [(0,"5a2a78"),(.35,"c23f86"),(.7,"ff8a4c"),(1,"ffd65c")]
f0 = dome([(.05,3.75),(1.5,3.62),(3.1,3.0),(4.25,2.0),(4.85,.95),(4.95,.15)], 10, .22, .18, 0)
def f(a, t):
    q = f0(a, t); r = math.hypot(q.x, q.y); q.z += .85*max(0, -q.y/r)**3*t**5 if r > .01 else 0; return q
def body(a, t):
    c = ramp(BODY, t+.03*math.sin(a*math.tau*10)*t); k = abs(((a*10) % 1)*2-1); return lerp(c, lin("341f5c"), .28*(1-k)**6*(1-t**4))
skin("Head", f, Q(60,150), Q(14,34), [SKIN], body, .12); skin("Palate", lambda a, t: f(a, t)*.965-UP*.1, Q(40,80), Q(8,14), [MOUTH], lambda a, t: ramp([(0,"ff9a3c"),(.12,"c22a4c"),(.45,"7d1840"),(1,"3a0d2a")], t), .03)
tube("LipRoll", loop(f, 1, .02), .24, LIP, True); tube("Gum", [p*.955-UP*.1 for p in loop(f, 1)], .17, mat("GumIn", "c23a62", .4), True)
rnd.seed(3); N = 30
for i in range(N):                                                    # teeth all around, long and uneven like his
    a = (i+.5)/N; p = f(a, 1); o = V3((p.x,p.y,0)).normalized(); fr = max(0, -o.y); L = (.75+.35*rnd.random()+(.5 if i % 3 == 1 else 0))*(1+.35*fr); w = .2+.05*fr
    b = p-o*.05-UP*.08; pipe("Fang", [b, b-UP*L*.5+o*.1], [w, w*.72], [TOOTH], Q(6,10), tip=b-UP*L-o*.1, smooth=True)
def S_(a, t, l=0): return on(f, a, t, l)[0]
for s in (-1, 1):                                                     # his angry face
    c = lambda d: .75+s*d
    pipe("Socket", [S_(c(.022),.665,.0), S_(c(.065),.6,.2), S_(c(.115),.5,.16), S_(c(.14),.44,-.05)], [.1,.3,.3,.08], [DARK], 10, smooth=True)
    pipe("EyeSlit", spline([S_(c(.034),.665,.3), S_(c(.075),.6,.42), S_(c(.122),.5,.3)], 8), [.04,.12,.18,.21,.21,.19,.15,.1,.03], [EYE], 8, smooth=True)
    B = spline([S_(c(.012),.6,.12), S_(c(.05),.5,.24), S_(c(.11),.385,.26), S_(c(.165),.33,.02)], 12); pipe("Brow", B, [.16+.34*math.sin(math.pi*min(1,(i+1.5)/11))**.7 for i in range(13)], [SKIN], Q(8,14), smooth=True, colf=lambda u, v: lerp(lin("4a2d74"), lin("8a4a9a"), .5+.5*math.cos(v*math.tau)))
    for a, t, r in ((.2,.42,.24),(.225,.55,.17),(.17,.62,.15),(.3,.3,.22),(.33,.47,.16),(.09,.25,.14),(.4,.62,.2)): q, n, d = on(f, c(a), t); ball("Wart", (0,0,0), r, WART, (1,1,.6), M=frame(q, n))
for i in range(22):                                                   # glowing side line
    a = (i+.5)/22; g = abs(((a-.75+.5) % 1)-.5)
    if g > .13: q, n, d = on(f, a, .8+.03*math.sin(i*2.1), .02); ball("SideLight", (0,0,0), .15, SPOT, (.8,1.35,.5), 8, M=frame(q, n))
def fin(name, B, T_, rad, sag=.2, k=None, back=None, th=.07):
    """webbed fin: rays from B[i] to T_[i], cloth between them that hangs in at the edge; purple -> pink -> orange -> yellow"""
    k = k or Q(3,6); m = Q(5,10); V, K = [], []; n = len(B); back = back or V3((0,0,0)); g = lambda b, t, u: b.lerp(t, u)+back*math.sin(math.pi*u*.5)
    B = [V3(b) for b in B]; T_ = [V3(t) for t in T_]; w = (n-1)*k+1
    for j in range(w):
        i = min(n-2, j//k); h = j/k-i; b, t = B[i].lerp(B[i+1], h), T_[i].lerp(T_[i+1], h); e = 1-sag*(1-(2*h-1)**2)
        for r in range(m+1): u = r/m; V.append(g(b, t, u*e)); K.append(ramp(FR, u))
    obj(name, V, [(j*(m+1)+r, j*(m+1)+r+1, (j+1)*(m+1)+r+1, (j+1)*(m+1)+r) for j in range(w-1) for r in range(m)], [FIN], 0, False, K, True, th)
    for i in range(n): pipe(name+"Ray", [g(B[i], T_[i], u) for u in (-.04,.35,.7,1)], [rad, rad*.85, rad*.6, rad*.35], [SKIN], 6, tip=g(B[i], T_[i], 1.08), smooth=True, colf=lambda u, v: lerp(lin("4a2d74"), lin("a8508c"), u))
cr = [(.75,.12),(.75,.02),(.25,.16),(.25,.36),(.25,.56),(.25,.76)]; ln = [(0,.35,1.3),(0,.75,2.0),(0,1.25,2.2),(0,1.65,1.75),(0,1.8,1.15),(0,1.55,.45)]
fin("Crest", [S_(a,t,-.05) for a, t in cr], [S_(a,t)+V3(v) for (a, t), v in zip(cr, ln)], .13, .2)
for s, a in ((-1,.5),(1,0)):                                          # ear-like side fins
    an = [(-.05,.5,1.05,1.3),(-.022,.52,1.65,.95),(.01,.56,1.8,.35),(.04,.63,1.45,-.25)]; fin("SideFin", [S_(a+s*q[0],q[1],-.05) for q in an], [S_(a+s*q[0],q[1])+V3((s*q[2],.55+1.2*(q[0]+.05)*5,q[3])) for q in an], .12, .22, back=V3((0,-.15,0)))
# the lost umbrella that is stuck in him, barnacles around it
q, n, d = on(f, .6, .3); M = frame(q+n*.1, (n+V3((-.25,0,.35)))); pipe("StuckStick", [M @ V3((0,0,-.3)), M @ V3((0,0,1.6))], .06, [WOOD], 6)
mini = lambda a, t: M @ V3((1.05*math.sin(t*1.25)*math.cos(math.tau*a), 1.05*math.sin(t*1.25)*math.sin(math.tau*a), 1.5-.62*(1-math.cos(t*1.25))))
for i in range(8):
    if i != 5: skin("Mini%d" % i, lambda a, t: mini(a, max(.02,t)), 3, Q(4,7), [RED if i % 2 else CREAM], None, .05, i/8, (i+1)/8, closed=False)
for a, t, r in ((.655,.34,.3),(.57,.44,.26),(.55,.25,.2),(.9,.2,.3),(.94,.32,.22),(.08,.3,.28),(.4,.42,.3),(.43,.55,.2)):
    q, n, d = on(f, a, t, -.05); W = frame(q, n); R = lambda z, k: [W @ V3((k*r*math.cos(math.tau*j/10), k*r*math.sin(math.tau*j/10), z*r)) for j in range(10)]
    split(loft("Barnacle", [R(0,1), R(.35,.95), R(.8,.74), R(1.15,.5)], [SHELL], 0, smooth=True), 50); ball("BarnHole", (0,0,0), r*.4, HOLE, (1,1,.25), 8, M=W @ Matrix.Translation((0,0,1.15*r)))
def lantern(name, c, s, n=6):
    """his storm lantern: ring, cap, cage and the warm light. c = hanging point"""
    c = V3(c); z = lambda v: c.z-v*s; T1 = lambda nm, prof, m, **k: [setattr(o, "location", (c.x, c.y, 0)) for o in [turned(nm, prof, m, Q(10,18), **k)]]
    ring(name+"Ring", frame(c-UP*.16*s, V3((0,-1,0))), .2*s, .055*s, IE, seg=Q(10,18), k=5)
    T1(name+"Cap", [(z(.98),.62*s),(z(.86),.8*s),(z(.62),.5*s),(z(.4),.16*s),(z(.32),.1*s)], [IRON, IE], bevel=.012); T1(name+"Foot", [(z(2.62),.3*s),(z(2.5),.62*s),(z(2.28),.78*s),(z(2.18),.6*s)], [IRON, IE], bevel=.012)
    T1("Lamp", [(z(2.2),.42*s),(z(1.95),.56*s),(z(1.58),.61*s),(z(1.2),.56*s),(z(.96),.42*s)], [LAMP], cols=[lin(x) for x in ("ff9a2a","ffc24e","fff0b4","ffc24e","ff9a2a") for _ in range(Q(10,18))])
    for i in range(n): a = math.tau*(i+.5)/n; o = V3((math.cos(a), math.sin(a), 0)); pipe(name+"Bar", [V3((c.x,c.y,z(v)))+o*r*s for v, r in ((.95,.6),(1.55,.74),(2.25,.6))], .055*s, [IRON], 5)
LU = spline([S_(.75,.1,-.1), (0,-1.35,5.1), (0,-2.6,6.9), (0,-4.2,7.55), (0,-5.2,7.1), (0,-5.4,6.6)], Q(14,26)); n = len(LU)
pipe("Lure", LU, [.4*(1-i/n)**.8+.1 for i in range(n)], [SKIN], Q(8,12), smooth=True, colf=lambda u, v: lerp(lin("4a2d74"), lin("c65f80"), u))
for u in (.34, .56): i = int(u*(n-1)); d = (LU[i+1]-LU[i-1]).normalized(); w = V3((1,0,0)).cross(d); w = w if w.z > 0 else -w; fin("LureFin", [LU[i]-d*.35, LU[i], LU[i]+d*.35], [LU[i]-d*.75+w*.75, LU[i]-d*.3+w*1.0, LU[i]+d*.15+w*.7], .06, .2, 2)
lantern("Big", LU[-1]+UP*.05, 1.05)
for a in (0, .5, .14, .36, .25): p = f(a, 1); o = V3((p.x,p.y,0)).normalized(); p = p+o*.18; tube("Cord", [p, p-UP*.75], .035, IRON); lantern("Small", p-UP*.7, .46, 5)
# pole: his tongue winds around the iron, the grip is his tail
turned("Pole", [(-2.7,.23),(3.5,.23)], [IRON], Q(10,18)); 
for z in (-.9, -2.5): turned("PoleBand", [(z-.17,.3),(z-.12,.38),(z+.12,.38),(z+.17,.3)], [IE], Q(10,18), .015)
TW = twine([(0,0,3.0),(0,0,1.0),(0,0,-.75)], .3, 2.6, Q(30,60), 1.2); m = len(TW); pipe("Tongue", TW, [.3-.2*(i/(m-1))**2 for i in range(m)], [TONG], Q(6,10), smooth=True)
h = hook(.9, -3.85, 10, -2.6); n = len(h); pipe("Tail", h, [.36+.12*math.sin(math.pi*i/n)-.12*(i/n)**3 for i in range(n)], [SKIN], Q(10,18), smooth=True, colf=lambda u, v: ramp(BODY, .15+.75*(.5-.5*math.cos(math.tau*v))))
for i in range(5, n-2, Q(2,4)): d = (h[i+1]-h[i-1]).normalized(); w = V3((0,1,0)).cross(d); c0 = h[i]+w*(.42 if (w.dot(h[i]-V3((.9,0,-3.85))) > 0) else -.42); ball("TailLight", c0, .1, SPOT, (1,1,1), 8)
q = h[-1]; d = (h[-1]-h[-3]).normalized(); x = V3((0,1,0)).cross(d); fin("TailFin", [q+x*k*.16-d*.1 for k in (-1,-.5,0,.5,1)], [q+(d*math.cos(k)+x*math.sin(k))*l for k, l in ((-1.0,1.1),(-.5,1.45),(0,1.35),(.5,1.45),(1.0,1.1))], .11, .25)
for x, y, z, r in ((-4.7,-.6,4.4,.17),(4.7,-.5,4.6,.2),(-2.7,-.7,-2.4,.15),(3.1,.6,-1.9,.15),(2.4,-1,6.3,.13)): ball("Bubble", (x,y,z), r, SPOT, (1,1,1), 12)
