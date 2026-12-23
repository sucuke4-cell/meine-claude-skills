TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Drencher Brolly", "Drencher", 0, 9, (.75,.9,1), .35
start(0, 9)
YEL = paint("Raincoat", .42, .1); HEM = mat("Hem", "f0a818", .3, 0, "e89000", .1); SEAM = mat("Seam", "d98f12", .4); WHITE = mat("Reflect", "d9e0ea", .5); DARK = mat("Face", "0e1016", .7); EYE = mat("Eye", "ffffff", .4, 0, "ffffff", 2.2)
CLOUD = paint("Cloud", .75, .06); BOLT = mat("Bolt", "ffe84a", .4, 0, "ffd21a", 1.3); WATER = glowpaint("Water", .35, .12, .7); GREY = mat("Grey", "4a5468", .35, .3); painted(GREY, "3b4458", "5a667e", 1); GE = mat("GreyEdge", "93a2bd", .3, .4); RUB = mat("Rubber", "f3bd22", .28); BTN = mat("Button", "5b657a", .3, .4)
f = dome([(.05,3.6),(1.3,3.45),(2.7,2.75),(3.9,1.7),(4.6,.75),(4.95,.1)], 8, .5, .3, 1/16)
def coat(a, t):
    u = abs((((a-1/16)*8) % 1)*2-1); c = ramp([(0,"f0b41c"),(.5,"ffc928"),(1,"ffd545")], t); return lerp(c, lin("c98408"), .5*u**10)
skin("Coat", f, Q(48,128), Q(12,28), [YEL], coat, .1); skin("Lining", lambda a, t: f(a, t)*.97-UP*.1, Q(32,64), Q(6,12), [paint("Lining", .6, .05)], lambda a, t: ramp([(0,"2c3344"),(1,"4a556c")], t), .03)
skin("Band", lambda a, t: on(f, a, .8+.09*t, .07)[0], Q(48,96), 2, [WHITE], None, .03)
tube("HemRoll", loop(f, 1, .02), .13, HEM, True)
for i in range(8): tube("SeamLine%d" % i, [on(f, (i+.5)/8, .1+.88*k/12, .06)[0] for k in range(13)], .045, SEAM)
# hood with the dark face and the glowing slits, front of the canopy
c, n_, d = on(f, .75, .5, .0); n_ = (n_+V3((0,-1.1,0))).normalized(); M = frame(c+n_*.32+UP*.1, n_)
ball("Hood", (0,0,0), 1.42, YEL, (1,1.08,.62), Q(16,32), lambda v: lerp(lin("ffcd30"), lin("eaa616"), max(0,-v.z)), M @ Matrix.Translation((0,0,-.35)))
ring("HoodRoll", M @ Matrix.Translation((0,0,.32)), 1.12, .2, HEM, .95, 1.08, k=Q(8,12)); ball("Dark", (0,0,0), 1.02, DARK, (.98,1.1,.28), Q(16,28), M=M @ Matrix.Translation((0,0,.3)))
eyes("Eyes", M, .4, .56, .16, EYE, .42, .05, .62)
for k in (-1, 1): ball("Toggle", (0,0,0), .19, BTN, (1,1,.9), M=M @ Matrix.Translation((k*.5,-1.42,.28))); 
for t in (.76, .97): pass
for a in (.75-.115, .75+.115):
    for t in (.62, .74): q, nn, dd = on(f, a, t, .08); ball("Button", (0,0,0), .19, BTN, (1,1,.45), M=frame(q, nn))
# storm cloud around the crown, lightning and drops
rnd.seed(5)
for i in range(13):
    a = i*360/9; r, z, s = (1.15, 3.85, .82+.16*(i % 3)) if i < 9 else (.45, 4.45, .85); 
    ball("Puff%d" % i, place(a+(i > 8)*30, r, z), s, CLOUD, (1,1,.82), Q(10,20), lambda v: ramp([(0,"39435a"),(.5,"66738f"),(1,"9aa8c2")], .5+v.z/1.5))
for x, y, s, r in ((-1.9,-1.2,1.0,-.2),(1.95,-1.1,.9,.25),(.3,2.2,.9,0)):
    B = Matrix.Translation((x,y,3.55)) @ Matrix.Rotation(r, 4, "Y") @ Matrix.Rotation(math.pi/2, 4, "X"); prism("Bolt", [(px*s, py*s) for px, py in ((-.1,.6),(.32,.6),(.12,.1),(.38,.1),(-.18,-.85),(-.02,-.15),(-.3,-.15))], None, .16, B, [BOLT], .015)
ball("Knob", (0,0,5.3), .2, BTN); 
wat = "6fd2ff"; W2 = mat("Drop", "55c4f8", .1, 0, "2fa4ec", .35)
for i in range(8): q = on(f, (i+.5)/8, 1)[0]; drop("Drip%d" % i, q-UP*.42, .2, W2)
for x, y, z, s in ((-3.2,-1,-.9,.17),(3.4,-.8,-1.2,.2),(-1.7,.8,-1.6,.14),(2.0,.6,-.9,.13),(-4.6,.5,2.9,.17),(4.6,.6,3.1,.15),(-3.9,-.6,4.2,.12),(3.7,-.6,4.4,.15)): drop("Rain", (x,y,z), s, W2)
turned("Pole", [(-2.7,.24),(3.3,.24)], [GREY], Q(10,20)); turned("Cuff", [(-2.95,.36),(-2.85,.44),(-2.4,.44),(-2.3,.36)], [HEM], Q(12,24), .02)
h = hook(.85, -3.9, 20, -2.6); pipe("Hook", h, .36, [RUB], Q(10,20), .03, smooth=True); q = h[-1]; ball("BootTip", q+V3((-.03,0,.05)), .43, BTN, (1,1,.8))
