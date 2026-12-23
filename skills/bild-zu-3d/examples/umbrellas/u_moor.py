TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Moor Brolly", "Werewolf", 0, 9, (.75,.5,1), .5
start(0, 9)
SKIN = glowpaint("NightSkin", .85, .8, .15); FUR = paint("Fur", .6, .07); FURM = mat("FurDark", "232842", .55); painted(FURM, "1b1f34", "30375a", 1.4); FE = mat("FurEdge", "465080", .5, .1); CLAW = mat("Claw", "f1ecdc", .3); EYE = mat("Eye", "ffffff", .4, 0, "ffffff", 2.4); NOSE = mat("Nose", "0b0c14", .25); MOON = glowpaint("Moon", 1.0, .5, .25)
GEM = glowpaint("Gem", 1.1, .25, .3); STONE = mat("Stone", "4b3d70", .6); painted(STONE, "3c3060", "5f4f8c", 1.5); SE = mat("StoneEdge", "a894dc", .5); HEM = mat("Hem", "c98cff", .4, 0, "b060ff", 1.0); MOUTH = mat("Mouth", "3c1630", .6)
f = dome([(.05,3.6),(1.2,3.5),(2.6,2.95),(3.9,2.05),(4.7,1.0),(5.05,.1)], 8, .75, .95, 1/16)
def night(a, t):
    u = (((a-1/16)*8) % 1); s = .4+.6*min(1, min(u, 1-u)*5); s += (1-s)*t**6; c = ramp([(0,"120c2a"),(.35,"241250"),(.65,"4c1f9c"),(.86,"8636e0"),(1,"cc7cff")], t); return tuple(x*s for x in c)
skin("Skin", f, Q(64,160), Q(14,36), [SKIN], night, .05); tube("Hem", loop(f, 1), .035, HEM, True)
s = Shards(); rnd.seed(4)
for i in range(8):                                   # eight furry legs with a claw at the end
    a = (i+.5)/8; k = 7; pts = [on(f, a, .1+.88*j/k, .1) for j in range(k+1)]; pipe("Bone%d" % i, [p for p, n, d in pts], [.3,.32,.33,.32,.29,.26,.23,.2], [FURM, FE], 6, .02)
    p, n, d = pts[-1]
    for g in (-1, 0, 1): o = V3((p.x,p.y,0)).normalized(); x = d.cross(n); pipe("Claw", [p+x*g*.17-d*.05, p+x*g*.24+d*.28+o*.05, p+x*g*.24+d*.5-o*.03], [.12,.09,.05], [CLAW], 6, tip=p+x*g*.2+d*.72-o*.16, smooth=True)
    for j in range(1, 7):
        for g in (-1, 1): q, n, d = pts[j]; x = d.cross(n); s.add(q+x*g*.14, d+x*g*.55+n*.25, n, rnd.uniform(.65,.95), .36, .22, "20263f", "56639a", .3)
for t, n, L, c0, c1 in ((.3,22,1.5,"1c2138","414c7c"),(.2,18,1.45,"232a46","5663a0"),(.08,12,1.3,"2c3456","7885c0")):      # mane on the crown
    for i in range(n): p, nn, d = on(f, (i+rnd.uniform(-.2,.2))/n, t, .1); s.add(p-d*.15, d+nn*rnd.uniform(.35,.65), nn, L*rnd.uniform(.8,1.2), .62, .3, c0, c1, .36)
# wolf head looking out of the front
c, n_, d = on(f, .75, .3); n_ = V3((0,-1,-.12)).normalized(); M = frame(c+UP*.55+V3((0,.35,0)), n_); W = M.to_3x3()
def head(rows, m, name, bev=.03, tip=None): return loft(name, [[M @ V3((w*math.cos(g)*(1 if abs(math.cos(g)) > .4 else .8), y+h*math.sin(g), z)) for g in [math.tau*(i+.5)/8 for i in range(8)]] for z, y, w, h in rows], m, bev, tip=tip)
head([(-.6,.1,.95,.95),(0,.15,1.15,1.05),(.55,.15,1.02,.85),(.85,.0,.72,.58),(1.15,-.12,.5,.38),(1.75,-.2,.4,.29),(1.95,-.2,.3,.22)], [FURM, FE], "Head"); head([(.5,-.6,.6,.25),(1.0,-.68,.42,.18),(1.6,-.66,.3,.13),(1.72,-.62,.2,.1)], [FURM, FE], "Jaw", .02); head([(.4,-.42,.6,.22),(1.1,-.45,.38,.16),(1.6,-.45,.26,.12)], [MOUTH], "Mouth", 0)
ball("Nose", (0,0,0), .2, NOSE, (1.1,.8,.8), M=M @ Matrix.Translation((0,-.02,1.98)))
for q in (-1, 1):
    for z, x, L in ((1.72,.22,.36),(1.45,.3,.2),(1.2,.36,.2),(.98,.42,.18)): pipe("Tooth", [M @ V3((q*x,-.4,z)), M @ V3((q*x,-.4-L*.4,z))], [.075,.06], [CLAW], 5, tip=M @ V3((q*x*.96,-.4-L,z)))
    pipe("ToothLow", [M @ V3((q*.2,-.55,1.55)), M @ V3((q*.21,-.42,1.57))], [.06,.05], [CLAW], 5, tip=M @ V3((q*.21,-.22,1.6)))
    E1 = Matrix.Translation((q*.5,.32,.86)) @ Matrix.Rotation(q*.38, 4, "Y") @ Matrix.Rotation(q*.42, 4, "Z") @ Matrix.Rotation(-.5, 4, "X"); e = Shards(); e.box(M @ E1, .46, .15, .12, "ffffff"); e.done("EyeSlit", EYE, .02)
    loft("Ear", [[M @ V3((q*(.62+x), .85+y, z)) for x, y, z in ((-.34,0,.25),(.36,-.18,.12),(.28,-.1,-.3),(-.26,.02,-.25))], [M @ V3((q*(.78+x), 1.45+y, z)) for x, y, z in ((-.2,0,.12),(.22,-.05,.05),(.17,-.03,-.2),(-.14,.02,-.18))]], [FURM, FE], .02, tip=M @ V3((q*.98,2.2,-.12)))
    loft("EarIn", [[M @ V3((q*(.64+x), .95+y, z)) for x, y, z in ((-.17,0,.27),(.22,-.08,.2),(.1,0,.1))]], [mat("EarIn", "8a4fd0", .6, 0, "7a34d8", .5)], 0, tip=M @ V3((q*.92,1.85,.08)))
    for i in range(9): g = math.radians(-70+i*20); s.add(M @ V3((q*.95*math.cos(g), .1+.9*math.sin(g), .2-.05*(i % 2))), W @ V3((q*math.cos(g), math.sin(g)*.8, -.35)), W @ V3((0,0,1)), rnd.uniform(.7,1.05), .5, .28, "262d4a", "6a78b4", .35)
for i in range(5): s.add(M @ V3((-.3+.15*i,.95,.3)), W @ V3(((i-2)*.12,.5,-.7)), W @ V3((0,.8,.5)), .8, .32, .2, "2c3456", "7885c0")
s.done("FurShards", FUR)
# full moon behind the head, craters on both sides
k = Q(28,56); V, K = [], []
for z in (.14,-.14): V += [V3((2.0*math.cos(math.tau*i/k), .95+z, 5.5+2.0*math.sin(math.tau*i/k))) for i in range(k)]
obj("Moon", V, [tuple(range(k)), tuple(range(k,2*k))[::-1]]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)], [MOON], .03, cols=[lerp(lin("ffe6a0"), lin("fff6d4"), .5+.5*v.z/7) for v in V])
CR = glowpaint("Crater", .8, .5, .25)
for x, z, r in ((1.15,6.0,.3),(-1.3,5.9,.22),(-.5,6.55,.2),(1.55,5.2,.18),(.45,6.6,.13),(-1.6,5.1,.26),(.2,5.6,.4),(-.8,4.6,.3)):
    for sd in (-1,1): ball("Crater", (x,.95+sd*.15,z+.45), r, CR, (1,.09,1), 14, lambda v: lin("e2c274"))
# standing stones with runes hang from the hem
for a in (.25-.125,.25,.25+.125,.5,0,.625,.875):
    p = f(a, 1); o = V3((p.x,p.y,0)).normalized(); q = p-UP*.75; tube("StoneCord", [p, q+UP*.4], .03, HEM); N = frame(q, o); prism("Stone", [(-.26,-.45),(.24,-.48),(.28,.3),(.1,.45),(-.2,.42),(-.29,.2)], None, .22, N, [STONE, SE], .02)
    for z in (1, -1): V = [N @ V3(v) for v in ((0,.24,z*.12),(-.14,0,z*.12),(0,-.24,z*.12),(.14,0,z*.12),(0,0,z*.2))]; obj("RuneGem", V, [(0,1,4),(1,2,4),(2,3,4),(3,0,4)], [GEM], cols=[lin("c060ff")]*4+[lin("f4c8ff")])
turned("Pole", [(-2.7,.25),(3.3,.25)], [STONE, SE], 7, .02, smooth=False)
for z in (-1.0, -2.4): turned("PoleBand", [(z-.16,.3),(z-.12,.38),(z+.12,.38),(z+.16,.3)], [FURM, FE], 8, .015, smooth=False)
V = [V3((0,-.42,-1.4)), V3((-.2,-.32,-1.72)), V3((0,-.42,-2.04)), V3((.2,-.32,-1.72)), V3((0,-.52,-1.72))]; obj("PoleGem", V, [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,3,2,1)], [GEM], cols=[lin("c060ff")]*4+[lin("f4c8ff")])
h = hook(.9, -3.85, 5, -2.6); n = len(h); pipe("Tail", h, [.34+.1*math.sin(math.pi*i/n) for i in range(n)], [FURM, FE], 7, .02); t = Shards(); H = spline(h, 26)
for i in range(4, 25):
    d = (H[min(i+1,26)]-H[i-1]).normalized(); 
    for j in range(5): g = math.tau*(j+.5*(i % 2))/5; x = V3((0,-1,0)); y = d.cross(x); nn = x*math.cos(g)+y*math.sin(g); t.add(H[i]+nn*.24, d+nn*.42, nn, .62, .34, .2, "20263f", "5c69a4", .35)
t.done("TailFur", FUR); q = h[-1]
for g in (-1, 0, 1): pipe("HookClaw", [q+V3((-.05,g*.2,.0)), q+V3((-.06,g*.24,.4)), q+V3((-.22,g*.22,.68))], [.15,.12,.07], [CLAW], 6, tip=q+V3((-.5,g*.18,.85)), smooth=True)
for x, y, z, r in ((-4.6,-.6,3.6,.16),(4.5,-.5,3.8,.19),(-3.6,.6,5.0,.12),(3.5,.5,5.1,.13),(-2.6,-.7,-2.3,.14),(2.9,.6,-2.2,.15)): obj("Spark", [V3((x,y,z))+V3(v)*r for v in ((0,0,1.6),(-1,0,0),(0,0,-1.6),(1,0,0),(0,-.7,0),(0,.7,0))], [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,5,1),(1,5,2),(2,5,3),(3,5,0)], [GEM], cols=[lin("b050ff")]*4+[lin("eab8ff")]*2)
