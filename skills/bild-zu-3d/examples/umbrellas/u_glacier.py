TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Glacier Brolly", "Glacier Brute", 0, 9, (.6,.95,1), .45
start(0, 9)
ICEP = glowpaint("IcePlate", .28, .16, .75); FUR = paint("SnowFur", .55, .12); HORN = paint("Horn", .4, .06); HIDE = mat("Hide", "2a3a70", .6); painted(HIDE, "212e5c", "36498a", 1.4); LEA = mat("Leather", "6e432a", .55); painted(LEA, "5a3421", "85553a", 1.4); LE = mat("LeatherEdge", "b98458", .5); IRON = mat("Iron", "7c8798", .3, .7); IE = mat("IronEdge", "d6e2f2", .25, .6)
EDGE = mat("IceEdge", "e8fbff", .15, 0, "b8f0ff", .4); HEART = glowpaint("Heart", 1.05, .15, .3); GOLDX = mat("Navy", "18254c", .4, .3)
f = dome([(.05,3.5),(1.3,3.4),(2.8,2.8),(4.0,1.85),(4.7,.85),(5.0,.1)], 8, .9, 0, 1/16)
skin("Inner", lambda a, t: f(a, t)*.96-UP*.12, 32, 8, [paint("InnerIce", .4, .15)], lambda a, t: ramp([(0,"13224a"),(1,"2f6fa8")], t), .04)
rnd.seed(9)
for i in range(8):                                    # eight heavy slabs of glacier ice, each with its own facets
    a0, a1 = (i+.5+.035)/8, (i+1.5-.035)/8; am = (a0+a1)/2; w = lambda a, t, l: on(f, a, t, l)[0]
    top = [w(a0,.3,.12), w(am,.26,.22), w(a1,.3,.12), w(a0,.62,.16), w(am-.012+.006*(i % 3),.6,.42), w(a1,.64,.16), w(a0,.97,.1), w(am-.02,1.0,.24), w(a1,.95,.1)]; tip = w(am+.004,1.0,.2)-UP*.5; low = [v*.97-UP*.16 for v in top]
    V = top+[tip]+low+[tip*.98-UP*.05]; T = [(0,3,4),(0,4,1),(1,4,2),(4,5,2),(3,6,4),(6,7,4),(7,8,4),(4,8,5),(6,9,7),(7,9,8)]; F = T+[tuple(x+10 for x in q)[::-1] for q in T]+[(x, y, y+10, x+10) for x, y in ((3,0),(6,3),(9,6),(8,9),(5,8),(2,5),(1,2),(0,1))]
    tone = lambda j: lerp(lin(("2f8fd0","4ab4e8","2a86c8","5cc4f0")[(i+j) % 4]), lin("d8f8ff"), (0,.1,0,.1,.55,.1,.25,.45,.25,.7)[j % 10]); obj("Slab%d" % i, V, F, [ICEP, EDGE], .035, cols=[tone(j) for j in range(20)])
ic = Shards()
for i in range(24):
    a = (i+.5)/24; p = f(a, .98); o = V3((p.x,p.y,0)).normalized(); L = (1.45,.75,1.05)[i % 3]*rnd.uniform(.9,1.15); ic.add(p-o*.12, -UP+o*.06, o, L, .42, .36, "3aa4dc", "e8fcff", .16)
ic.done("Icicles", ICEP)
s = Shards()
for t, n, L, c0, c1, l in ((.37,24,1.45,"86abe0","dcecff",.3),(.25,20,1.45,"a4c4f0","f2f8ff",.45),(.12,14,1.4,"c0d8f8","ffffff",.6)):
    for i in range(n): p, nn, d = on(f, (i+rnd.uniform(-.2,.2))/n, t, .14); s.add(p-d*.2, d+nn*l*rnd.uniform(.7,1.3), nn, L*rnd.uniform(.8,1.2), .72, .4, c0, c1, .4)
for i in range(7): s.add(place(i*360/7, .2, 3.4), place(i*360/7, .55, 1), place(i*360/7, 1, 0), 1.5*rnd.uniform(.8,1.15), .62, .4, "b8d2f6", "ffffff", .4)
s.done("SnowMane", FUR)
# the big curved horns of the brute
hc = lambda t, j: ramp([(0,"22305a"),(.45,"3c5080"),(.72,"6f8cb8"),(.8,"f0f8ff"),(1,"ffffff")], t); k = Q(14,26)
for q in (-1, 1):
    p = spline([(q*.5,-.35,3.55),(q*1.6,-.55,3.95),(q*2.75,-.7,4.05),(q*3.6,-.75,4.75),(q*3.75,-.6,5.8),(q*3.35,-.45,6.75)], k); pipe("Horn", p[:-1], [.62*(1-.8*(i/k)**1.25)*(1.07 if i % 3 == 0 and i < k*.7 else 1) for i in range(k)], [HORN], 9, .012, tip=p[-1], colf=hc)
    a = p[int(k*.3)]; b = p[int(k*.3)+1]; d = (b-a).normalized(); pipe("HornBand", [a-d*.13, a+d*.13], .64, [IRON, IE], 9, .02)
# leather belt with buckle, chains and frozen crystals
def band(t, w, m): skin("Strap", lambda a, z: on(f, a, t+(z-.5)*w, .47-.2*abs(((a-1/16)*8) % 1*2-1))[0], Q(48,96), 1, m, None, .1, smooth=False)
band(.72, .1, [LEA, LE])
for i in (x for x in range(16) if x != 12): p, nn, d = on(f, i/16, .72, .4 if i % 2 else .58); pipe("Stud", [p, p+nn*.1], .15, [IRON, IE], 6, tip=p+nn*.5)
c, n_, d = on(f, .75, .6); n_ = (n_+V3((0,-1.1,0))).normalized(); M = frame(c+n_*.55+UP*.1, n_)
six = lambda r, sy=1.12: [(r*math.sin(math.tau*i/6), r*sy*math.cos(math.tau*i/6)) for i in range(6)]
prism("HeartFrame", six(1.12), six(.8), .4, M, [IRON, IE], .035); prism("HeartBack", six(.9), None, .2, M, [GOLDX], 0)
V = [M @ V3((x,y,.12)) for x, y in six(.8)]+[M @ V3((x,y,.42)) for x, y in six(.45)]+[M @ V3((0,0,.52))]; F = [(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(6+i,6+(i+1)%6,12) for i in range(6)]; obj("HeartOfIce", V, F, [HEART], cols=[lin(c) for c in ("1484d8","20a4ec","1c98e4","1070c4","1c98e4","20a4ec")]+[lin(c) for c in ("9cf2ff","6fe0ff","58d0fc","4cc4f8","58d0fc","6fe0ff")]+[lin("e4fdff")])
def chain(a, n, cry=True):
    p, nn, d = on(f, a, .97, .3); o = V3((p.x,p.y,0)).normalized(); sd = V3((-o.y,o.x,0))
    for i in range(n): q = p+o*.12-UP*(.1+.27*i); ring("Link", frame(q, o if i % 2 else sd) @ Matrix.Diagonal((1,1.45,1,1)), .125, .045, IRON, seg=10, k=6)
    q = p+o*.12-UP*(.27*n+.12); turned_ = turned("Crystal", [(-.25,.2),(.0,.24)], [ICEP], 6, 0, 0, False, tip=V3((0,0,.35)), cols=[lin("8fe8ff")]*6+[lin("4cc0f0")]*6+[lin("ffffff")]); turned_.data.transform(Matrix.Translation(q-UP*.25)); u = turned("CrystalLow", [(-.25,.2),(-.27,.19)], [ICEP], 6, 0, 0, False, tip=V3((0,0,-.85)), cols=[lin("4cc0f0")]*12+[lin("f0fdff")]); u.data.transform(Matrix.Translation(q-UP*.25))
for a, n in ((.645,4),(.855,4),(.5,3),(0,3),(.2,4),(.3,4)): chain(a, n)
turned("Pole", [(-2.7,.28),(3.3,.28)], [HIDE], 8, .02, smooth=False)
tube("Wrap", twine([V3((0,0,-.9-.1*i)) for i in range(17)], .3, 5, Q(60,120)), .1, LEA)
turned("Cuff", [(-2.95,.38),(-2.85,.47),(-2.35,.47),(-2.25,.38)], [LEA, LE], 8, .02, smooth=False)
for i in range(4): p = place(90*i+45, .45, -2.6); pipe("CuffStud", [p, p+place(90*i+45,.06,0)], .1, [IRON, IE], 6, tip=p+place(90*i+45,.32,0))
h = hook(.92, -3.85, 5, -2.6); n = len(h); pipe("Hook", h, [.38+.05*math.sin(math.pi*i/n) for i in range(n)], [HIDE, mat("HideEdge", "7c96d8", .5)], 8, .025); t = Shards(); q = h[-1]
for i in range(12): g = math.tau*i/12; o = V3((math.cos(g),math.sin(g),0)); t.add(q+o*.3-UP*.1, o*.6-UP, o, .75, .36, .22, "a4c4f0", "ffffff", .35)
t.done("HookFur", FUR)
for g in (-1, 0, 1): pipe("HookClaw", [q+V3((-.05,g*.22,0)), q+V3((-.05,g*.27,.42)), q+V3((-.22,g*.25,.72))], [.17,.14,.08], [EDGE], 6, tip=q+V3((-.52,g*.2,.92)), smooth=True)
sn = Shards()
for x, y, z, r in ((-4.9,-.6,3.4,.2),(4.9,-.5,3.2,.22),(-2.2,.6,5.6,.15),(2.1,.5,5.9,.17),(-2.8,-.7,-2.3,.2),(3.0,.6,-2.2,.18)): sn.add((x,y,z-r), UP, V3((0,-1,0)), r*2.6, r*1.3, r, "5cc8f4", "f0fdff", .4)
sn.done("Splinters", ICEP)
