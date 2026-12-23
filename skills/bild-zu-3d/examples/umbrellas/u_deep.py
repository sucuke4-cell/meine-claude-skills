TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Tiefsee", "Deep Sea", 0, -5, (.3,1,1), .55
start(0, -5)
BELL = glowpaint("Bell", .5, .6, .3); GLOW = glowpaint("Glow", .6, .45, .45); LINE = mat("Line", "7ff6ff", .3, 0, "4aeaff", .9); INNER = glowpaint("Inner", .22, .5, .7); DARK = mat("Teal", "0e3a48", .25, .35); painted(DARK, "0a2c38", "12495a", 1.2); DARKE = mat("TealEdge", "3fb8cc", .3, .3, "2aa0b8", .25); RINGM = mat("RingGlow", "3fe6f2", .3, 0, "22d8ea", .7)
BUB = mat("Bubble", "9fc4dc", .05); b_ = BUB.node_tree.nodes["Principled BSDF"].inputs; b_["Transmission Weight"].default_value = .92; b_["IOR"].default_value = 1.12
f = dome([(.05,3.75),(1.1,3.7),(2.4,3.25),(3.6,2.35),(4.4,1.3),(4.75,.5)], 8, .35, .42, 1/16)
def bell(a, t): c = ramp([(0,"2a9ed4"),(.22,"0c5c9a"),(.55,"0a679a"),(.8,"109db8"),(1,"30e2e6")], t); u = abs((((a-1/16)*8) % 1)*2-1); return lerp(c, lin("5fe8f4"), .35*u**8)
skin("Bell", f, Q(48,128), Q(12,30), [BELL], bell, .08)
skin("Under", lambda a, t: f(a, t)*.965-UP*.08, Q(32,64), Q(6,14), [INNER], lambda a, t: ramp([(0,"05222e"),(.7,"0b4a5c"),(1,"17a0ac")], t), .03)
for i in range(8): tube("Rib%d" % i, [on(f, (i+.5)/8, .03+.95*k/Q(12,24), .03)[0] for k in range(Q(12,24)+1)], .035, LINE)
# frilled hem: a thick faceted band that waves with the scallops
n = 48; EDG = mat("EdgeGlow", "9ffcff", .3, 0, "62f0f6", .8); R, K = [], []
for i in range(n):
    a = i/n; p, nn, d = on(f, a, 1); u = 1-abs(((((a-1/16)*8) % 1)*2)-1); o = V3((p.x,p.y,0)).normalized(); w = .06*math.cos(a*math.tau*24); q = [p-o*.1+UP*.42, p+o*(.1+w)+UP*.16, p+o*(.3+w)-UP*.2, p+o*.12-UP*.42, p-o*.25-UP*.22, p-o*.22+UP*.15]; R += q; K += [lin(c) for c in ("1298b4","1cc4d2","3fe6e6","1cbcca","0c86a0","086a84")]
obj("Frill", R, [(i*6+j, ((i+1)%n)*6+j, ((i+1)%n)*6+(j+1)%6, i*6+(j+1)%6) for i in range(n) for j in range(6)], [GLOW, EDG], .022, cols=K)
SPOT = glowpaint("Spot", 1.05, .4, .3)
def spot(a, t, r, m=GLOW):
    p, nn, d = on(f, a, t, .03); ball("Spot", p, r, m, (1,1.18,.16), Q(12,24), lambda v: ramp([(0,"22d6e4"),(1,"7dfff4")], .5+v.z*4), frame(p, nn, UP if abs(nn.z) < .95 else V3((0,1,0))))
for i in range(8): spot((i+.02)/8, .6, .55, SPOT)
for i in range(8): spot((i+.27)/8, .33, .22, SPOT); spot((i+.2)/8, .74, .13); spot((i-.27)/8, .7, .1)
tc = lambda t, j: ramp([(0,"086078"),(.35,"0f98ae"),(.8,"22d2da"),(1,"7af8f2")], t*.8+(.2 if .3 < j < .6 else 0))
for i in range(10):
    a = 360*i/10; r = 3.75 if i % 2 else 2.7; L = (2.9, 2.2, 2.6, 1.9, 2.5)[i % 5]; s = 1 if math.cos(math.radians(a)) < 0 else -1; o = place(a, 1, 0); w = lambda k, x: place(a, r+x, .75-L*k)
    top = min((f(0, j/60) for j in range(61)), key=lambda v: abs(v.to_2d().length-r+.1)).z-.12      # grows out of the inside of the bell
    q = [place(a, r-.1, top), w(0,0), w(.22,-.1), w(.45,.5), w(.68,.62), w(.9,.2), w(1.0,-.18), w(.95,-.48), w(.8,-.5), w(.78,-.34)]; k = 14; pipe("Tentacle%d" % i, spline(q, k), [.3-.2*(j/k)**1.3 for j in range(k+1)], [GLOW, EDG], 5, .018, colf=tc)
turned("Cap", [(3.55,.85),(3.78,.62),(3.92,.3)], [BELL], 8, cols=[lin("38d8ea")]*24, smooth=False)
turned("Crystal", [(3.88,.24),(4.35,.47)], [GLOW], 6, .015, 0, False, tip=V3((0,0,5.05)), cols=[lin(c) for c in ("12a8c0",)*6+("30e0ec","7ffaf6")*3+("c0ffff",)])
turned("Pole", [(-2.9,.24),(3.5,.24)], [DARK], Q(10,20)); turned("PoleTop", [(.1,.28),(.5,.45),(1.4,.5)], [DARK], Q(10,20)); turned("PoleGlow", [(-2.45,.27),(-1.75,.27)], [RINGM], Q(10,20))
for z, r in ((0,.34),(-1.75,.36),(-2.5,.38)): turned("Ring", [(z-.1,r-.05),(z-.07,r),(z+.07,r),(z+.1,r-.05)], [RINGM], Q(12,24), .01)
h = hook(.85, -3.9, 22, -2.55); pipe("Hook", h, [.36]*(len(h)-5)+[.36,.35,.33,.28,.2], [DARK, DARKE], 8, .02, tip=h[-1]+V3((-.42,0,.42)), rot=math.pi/8)
for x, y, z, r in ((-4.7,-.8,3.3,.32),(-3.9,1,4.3,.12),(4.1,-.8,3.5,.36),(4.95,1,2.5,.2),(-5.3,.9,1.6,.13),(-5.2,-.9,-1.1,.27),(4.7,.8,-1.4,.25),(5.3,-.8,-.2,.11),(5.4,.5,1.5,.08)): ball("Bubble", (x,y,z), r, BUB); ball("Shine", (x-.3*r,y-.8*r,z+.45*r), r*.17, LINE, seg=8)
