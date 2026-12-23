TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Wreck Brolly", "Wreckwalker", 0, 11, (1,.85,.5), .4
start(0, 11)
W = [mat("Plank%d" % i, "8a5a34", .55) for i in range(3)]
for m, (a, b) in zip(W, (("7a4a28","9a6338"),("5a3520","764a2c"),("8c5832","b07444"))): painted(m, a, b, 1.5)
WE = mat("PlankEdge", "c98f58", .5); IRON = mat("Iron", "4a515e", .35, .7); IE = mat("IronEdge", "9aa6ba", .3, .7); BRASS = mat("Brass", "d99b34", .28, .55); BE = mat("BrassEdge", "ffdf90", .25, .5); ROPE = mat("Rope", "d6b066", .7); GLASS = mat("Glass", "0c1420", .15, .2); EYE = mat("Eye", "ffffff", .4, 0, "ffffff", 2.2)
SAIL = paint("Sail", .75, .1); RED = mat("Red", "d63a30", .4, 0, "c02018", .1); WHT = mat("White", "f6f1e6", .45, 0, "ffffff", .08); LAMP = mat("Lamp", "ffe9a0", .3, 0, "ffd25a", 2.2); WEED = paint("Weed", .5, .1); PEARL = mat("Pearl", "f4ecff", .15, .1, "cfd8ff", .35)
f = dome([(.05,3.3),(1.3,3.2),(2.8,2.65),(4.0,1.75),(4.7,.8),(5.0,-.05)], 16, .8)
end = [.99,.95,1,.97,.93,1,.96,.99,.94,1,.97,.92,.99,.96,1,.95]
for i in range(16): skin("Plank%d" % i, lambda a, t: f(a, .02+(end[i]-.02+.012*math.sin(a*400))*t), Q(2,4), Q(8,14), [W[(i*2+i//3) % 3], WE], None, .2, (i+.03)/16, (i+.97)/16, False, False, .02)
skin("Dark", lambda a, t: f(a, t*.93)*.97-UP*.12, 32, 8, [mat("Dark", "2a1a12", .8)], None, .03)
for t, w in ((.42,.24),(.8,.28)):
    skin("Hoop", lambda a, s: on(f, a, t+(s-.5)*w*.18, .15)[0], 64, 1, [IRON, IE], None, .07, smooth=False)
    for i in range(16): p, nn, d = on(f, (i+.5)/16, t, .2); ball("Rivet", (0,0,0), .095, BRASS, (1,1,.7), 8, M=frame(p, nn))
tube("Rope", [on(f, .56+.36*k/30, .3+.62*k/30, .22)[0] for k in range(31)], .1, ROPE)
# porthole with the look of the boss
c, n_, d = on(f, .75, .55); n_ = (n_+V3((0,-1.2,0))).normalized(); M = frame(c+n_*.42+UP*.1, n_)
pipe("PortBack", [M @ V3((0,0,-.7)), M @ V3((0,0,.12))], 1.2, [IRON, IE], Q(16,28), .02, smooth=True); ring("PortRing", M @ Matrix.Translation((0,0,.15)), 1.1, .23, BRASS, k=Q(8,12)); ball("PortGlass", (0,0,0), 1.0, GLASS, (1,1,.25), Q(16,28), M=M @ Matrix.Translation((0,0,.12)))
for i in range(8): a = math.tau*(i+.5)/8; ball("Bolt", (0,0,0), .09, BRASS, seg=8, M=M @ Matrix.Translation((1.1*math.cos(a),1.1*math.sin(a),.38)))
eyes("Eyes", M, .38, .52, .15, EYE, .42, .0, .42)
# lighthouse
s = Q(16,28); turned("LHBase", [(3.1,1.05),(3.3,1.05),(3.42,.92)], [IRON, IE], s, .02)
for i in range(4): z = 3.4+.34*i; turned("LHStripe%d" % i, [(z,.8-.05*i),(z+.34,.75-.05*i)], [RED if i % 2 == 0 else WHT], s)
turned("LHDeck", [(4.74,.62),(4.8,.82),(4.92,.82),(4.95,.7)], [IRON, IE], s, .015); turned("LHLamp", [(4.92,.4),(5.4,.4)], [LAMP], s)
for i in range(6): p = place(60*i, .5, 0); tube("LHBar", [p+UP*4.92, p+UP*5.42], .045, IRON)
turned("LHRoof", [(5.4,.68),(5.5,.7),(5.72,.52),(5.92,.2),(6.0,.09)], [RED], s); ball("LHKnob", (0,0,6.08), .11, BRASS)
# torn sail with a red stripe, both sides and back
def sail(a0, a1, L, k):
    n = Q(12,28); m = Q(7,14)
    def g(a, t): p = f(a, .97); u = (a-a0)/(a1-a0); o = V3((p.x,p.y,0)).normalized(); l = L*(.8+.12*math.sin(u*17+k)+.14*abs(math.sin(u*31+k))*(t > .9)); return p+o*(.12+.16*math.sin(u*14+t*2.4)*t-.35*t)-UP*(l*t-.05)
    skin("Sail", g, n, m, [SAIL], lambda a, t: lin("c8382e") if .3 < t < .52 else lerp(lin("f0e2bc"), lin("cdb98a"), t), .05, a0, a1, False)
sail(.02,.2,1.7,0); sail(.3,.48,1.7,2)
for a in (.03,.11,.19,.31,.39,.47): p, nn, d = on(f, a, .95, .15); ring("Lash", frame(p-UP*.05, V3((-p.y,p.x,0))), .17, .05, ROPE, seg=10, k=6)
# iron anchors hang from the hem, seaweed and pearls
def anchor(p, s, rot):
    M = Matrix.Translation(p) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(math.pi/2, 4, "X"); prism("Stock", [(-.42*s,-.07*s),(.42*s,-.07*s),(.42*s,.07*s),(-.42*s,.07*s)], None, .13*s, M @ Matrix.Translation((0,-.35*s,0)), [IRON, IE], .012); prism("Shank", [(-.08*s,-1.4*s),(.08*s,-1.4*s),(.08*s,-.05*s),(-.08*s,-.05*s)], None, .15*s, M, [IRON, IE], .012)
    ring("Eye", M @ Matrix.Translation((0,.1*s,0)), .16*s, .05*s, IRON, seg=12, k=6); arc = [(math.cos(x)*.72*s, -.85*s+math.sin(x)*.72*s) for x in [math.radians(200+140*i/10) for i in range(11)]]; ia = [(x*.76, y+.02*s) for x, y in arc]; prism("Arms", arc+ia[::-1], None, .17*s, M, [IRON, IE], .012)
    for k in (-1, 1): prism("Fluke", [(k*.5*s,-1.0*s),(k*.86*s,-1.02*s),(k*.76*s,-.62*s)], None, .24*s, M, [IRON, IE], .012)
for a in (.625,.875): p = f(a, .97); o = V3((p.x,p.y,0)).normalized(); tube("AnchorRope", [p+o*.05+UP*.1, p+o*.05-UP*.5], .05, ROPE); anchor(p+o*.05-UP*.68, .95, a*math.tau+math.pi/2)
weed = lambda t, j: lerp(lin("1f6a34"), lin("6cc04a"), t)
for a in (.68,.82,.54,.96,.25): p = f(a, .95); o = V3((p.x,p.y,0)).normalized(); s_ = V3((-o.y,o.x,0)); pipe("Weed", [p+o*.15+s_*(.14*math.sin(k*1.5+a*50))-UP*(.19*k) for k in range(7)], [.13,.16,.15,.14,.12,.09,.05], [WEED], 5, colf=weed)
turned("Mast", [(-2.7,.27),(3.2,.27)], [W[2]], Q(10,20)); tube("MastRope", twine([V3((0,0,-.5-.1*i)) for i in range(14)], .3, 6, Q(60,140)), .075, ROPE)
turned("MastRing", [(-2.85,.37),(-2.75,.42),(-2.45,.42),(-2.35,.37)], [BRASS, BE], Q(12,24), .015)
h = hook(.95, -3.8, 8, -2.6); pipe("Hook", h, [.33]*(len(h)-3)+[.32,.3,.27], [IRON, IE], 8, .025, rot=math.pi/8); q = h[-1]; prism("HookFluke", [(-.55,-.1),(.45,-.1),(.05,.85)], None, .34, Matrix.Translation(q) @ Matrix.Rotation(math.pi/2, 4, "X"), [IRON, IE], .025)
for x, y, z, r in ((-4.6,-.6,3.6,.17),(4.5,-.6,3.8,.2),(-3.6,.6,4.6,.12),(3.4,.6,4.9,.1),(-2.4,-.8,-2.2,.14),(2.7,.6,-2.2,.16)): ball("Pearl", (x,y,z), r, PEARL)
