TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Rime Brolly", "Rime Warden", 0, 9, (.6,.85,1), .45
start(0, 9)
FEA = paint("Feather", .5, .1); CLOAK = paint("Cloak", .7, .07); BONE = glowpaint("Antler", .5, .4, .7); WOOD = mat("Staff", "3a4152", .5, .2); painted(WOOD, "2b3142", "4a5468", 1.3); WE = mat("StaffEdge", "8c9cc0", .4, .3); DARK = mat("Face", "0a0d16", .7); EYE = mat("Eye", "ffffff", .4, 0, "ffffff", 2.2)
IRON = mat("Iron", "39435a", .35, .6); IE = mat("IronEdge", "93a8cc", .3, .6); ICE = mat("IceGlow", "c8f4ff", .2, 0, "8fe4ff", 1.5); RUNE = mat("Rune", "eafcff", .3, 0, "a8ecff", 1.6); BELT = mat("Belt", "2b2f45", .5)
f = dome([(.05,3.5),(1.2,3.4),(2.6,2.75),(3.8,1.75),(4.5,.8),(4.8,.2)], 10, .5, .15)
skin("Cloak", f, Q(40,100), Q(8,20), [CLOAK], lambda a, t: ramp([(0,"31457c"),(.6,"22315e"),(1,"182448")], t), .06)
s = Shards(); rnd.seed(11)
for t, n, L, W_, lift, c0, c1 in ((.86,26,1.9,.8,.25,"1d2c58","4f74c0"),(.7,24,1.9,.82,.32,"2a4180","6f9ae0"),(.52,22,1.8,.85,.4,"3d5ea8","9cc4f6"),(.33,18,1.7,.85,.5,"6f97dc","d2e9ff"),(.16,12,1.5,.8,.62,"a9cbf6","f4fbff")):
    for i in range(n):
        a = (i+.5*(int(t*100) % 2)+rnd.uniform(-.15,.15))/n; p, nn, d = on(f, a, t, .06); s.add(p-d*.2, d+nn*lift*rnd.uniform(.7,1.2), nn, L*rnd.uniform(.85,1.2), W_*rnd.uniform(.85,1.1), .28, c0, c1, .38, .08)
s.done("Feathers", FEA)
ic = Shards()
for i in range(20): p = f((i+.5)/20, 1); o = V3((p.x,p.y,0)).normalized(); ic.add(p-o*.12+UP*.1, -UP+o*.08, o, (1.5 if i % 2 else .9)*rnd.uniform(.85,1.15), .3, .3, "8fd4f8", "f2fdff", .2)
ic.done("Icicles", glowpaint("Icicle", .35, .15, .7))
# hood with the glowing slits
c, n_, d = on(f, .75, .42); n_ = (n_+V3((0,-1.4,0))).normalized(); M = frame(c+n_*.75+UP*.25, n_)
hood = lambda v: lerp(lin("2b3d72"), lin("4a66aa"), max(0, min(1, .4+v.y*.5)))
ball("Hood", (0,0,0), 1.2, CLOAK, (1,1.2,.6), Q(8,10), hood, M @ Matrix.Translation((0,0,-.45))); hs = Shards()
hs.add(M @ V3((0,1.0,-.35)), (M.to_3x3() @ V3((0,1,-.45))), M.to_3x3() @ V3((0,0,1)), 1.2, .95, .8, "35498a", "6f92d8")
R = 26
for i in range(R): a = math.tau*i/R; q = M @ V3((.92*math.cos(a), 1.12*math.sin(a), .25)); hs.add(q, M.to_3x3() @ V3((math.cos(a), math.sin(a), -.15)), M.to_3x3() @ V3((0,0,1)), .55 if math.sin(a) > -.3 else .95, .42, .25, "7ea6ea", "f0f8ff", .4)
hs.done("Mane", FEA); ring("HoodRim", M @ Matrix.Translation((0,0,.3)), .86, .13, mat("HoodRim", "4562a4", .5), 1, 1.22); ball("Dark", (0,0,0), .86, DARK, (1,1.2,.25), Q(14,24), M=M @ Matrix.Translation((0,0,.34))); eyes("Eyes", M, .36, .46, .16, EYE, .3, .05, .6)
# antlers
bone = lambda t, j: ramp([(0,"8fb4e4"),(.5,"d8ecff"),(1,"ffffff")], t); k = Q(8,16)
def tine(pts, r): p = spline(pts, k); pipe("Antler", p[:-1], [r*(1-.75*i/k) for i in range(k)], [BONE], 6, tip=p[-1], colf=bone, smooth=True)
for q in (-1, 1):
    g = lambda x, z, y=-.2: V3((q*x, y, z)); tine([g(.45,3.4), g(1.1,4.1), g(1.75,4.9,-.1), g(2.0,5.9), g(1.8,6.9,.1)], .24); tine([g(1.0,4.0), g(1.75,4.25,-.5), g(2.35,4.85,-.6)], .15); tine([g(1.6,4.7), g(2.4,5.15), g(3.05,5.95,.1)], .16); tine([g(1.95,5.5), g(2.55,6.05,.2), g(2.75,6.8,.2)], .12); tine([g(1.75,4.95), g(1.25,5.5,.1), g(1.15,6.15,.1)], .12); tine([g(2.0,6.1), g(1.5,6.4), g(1.35,6.85)], .09)
turned("Crown", [(3.2,.85),(3.6,.7),(3.8,.35)], [IRON, IE], 8, .02, smooth=False); turned("CrownIce", [(3.75,.25),(4.1,.36)], [ICE], 6, .01, 0, False, tip=V3((0,0,4.9)))
# staff, rune belt, crook with the lantern
turned("Staff", [(-2.6,.25),(3.3,.25)], [WOOD, WE], 7, .02, smooth=False)
turned("Belt", [(-1.75,.36),(-1.65,.42),(-1.15,.42),(-1.05,.36)], [BELT, IE], 8, .015, math.pi/8, False)
for i in range(4): a = 90*i+270; M2 = frame(place(a,.42,-1.4), place(a,1,0)); prism("Rune", [(-.13,-.18),(.13,-.18),(.13,.18),(-.13,.18)], None, .1, M2, [RUNE], .01)
h = hook(1.05, -3.6, 40, -2.5); pipe("Hook", h, [.31]*(len(h)-6)+[.3,.28,.25,.21,.16,.1], [WOOD, WE], 7, .02, tip=h[-1]+V3((-.3,0,-.15)))
L = V3((1.05,0,-3.35)); ch = h[-3]
tube("LChain", [h[-1]+V3((-.12,0,0)), L+UP*.62], .035, IRON); turned_ = lambda n, pr, m, **k: turned(n, pr, m, **k)
def lantern(c, s):
    for n, pr, m in (("LTop", [(.3,.3),(.42,.26),(.62,.08)], [IRON, IE]), ("LBot", [(-.42,.2),(-.34,.32),(-.28,.32)], [IRON, IE]), ("LGlow", [(-.3,.2),(0,.25),(.3,.2)], [ICE])): o = turned(n, [(z*s, r*s) for z, r in pr], m, 6, 0 if n == "LGlow" else .012, smooth=False); o.data.transform(Matrix.Translation(c))
    for i in range(6): p = place(60*i, .29*s, 0)+c; tube("LBar", [p-UP*.3*s, p+UP*.32*s], .025, IRON)
lantern(L, 1.0)
for a in (.62,.88): p = f(a, 1); o = V3((p.x,p.y,0)).normalized(); q = p+o*.25-UP*1.6; tube("LanternChain", [p+o*.1, q+UP*.55], .035, IRON); lantern(q, .95)
sn = Shards()
for x, y, z, r in ((-4.6,-.6,3.7,.22),(4.5,-.5,3.6,.26),(-3.7,.6,5.0,.16),(3.9,.4,4.9,.18),(-2.6,-.7,-2.3,.2),(2.9,.6,-2.2,.18),(-5.2,.5,1.9,.14),(5.2,.4,1.7,.15)):
    for i in range(6): g = math.tau*i/6; sn.add((x,y,z), V3((math.cos(g),0,math.sin(g))), V3((0,-1,0)), r*1.5, r*.45, r*.3, "e8fbff", "8fdcff")
sn.done("Snow", glowpaint("Snow", .9, .3, .3))
