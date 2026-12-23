TITLE, SUB, YAW, PITCH, TINT, BLOOM = "Lotuslicht", "Lotus Light", 0, 9, (1,.8,.5), .5
start(0, 9)
PINK = paint("Pink", .45, .16); RIM = mat("PinkRim", "ffc9cd", .4, 0, "ff9aa8", .12); GRN = paint("Leaf", .45, .08); GOLD = mat("LeafRim", "e8c33c", .35, .3, "e8a020", .15)
STEM = mat("Stem", "4f8f1e", .4); painted(STEM, "478a1e", "7ab82e", 1.2); VINE = mat("Vine", "7fb52a", .35); painted(VINE, "8fbe2c", "d2cf3e", .8); LIME = paint("Lime", .4, .12); LRIM = mat("LimeRim", "b9e83c", .4); GLOW = glowpaint("Glow", 1.1, .4, .2)
def pinkc(lo, hi, hot=0):
    def f(u, v):
        c = lerp(lin(lo), lin(hi), min(1, .15+.85*u)); c = lerp(c, lin("ffd9dc"), .35*max(0, 1-v*5)*u); return lerp(c, lin("ffb43c"), hot*(1-u)**1.2)
    return f
def ringof(name, n, phase, r0, z0, elev, L, W, mats, col, bend, cup, thick=.1, prof=PET, ridge=0):
    for i in range(n):
        a = phase+360*i/n; e = math.radians(elev); d = place(a, math.cos(e), math.sin(e)); petal("%s%d" % (name, i), place(a, r0, z0), d, UP*math.cos(e)-place(a, math.sin(e), 0), L, W, mats, col, bend, cup, thick, prof, ridge)
grn = lambda u, v: lerp(lerp(lin("1f6b3c"), lin("58ad5c"), u), lin("7fd07a"), .5*max(0, 1-v*6))
ringof("Sepal", 10, 270, .5, .95, 4, 4.9, 2.5, [GRN, GOLD], grn, .75, .05, .11)
ringof("Low", 8, 292.5, .6, 1.25, 17, 4.7, 2.3, [PINK, RIM], pinkc("d4567c", "f3a0bc"), .5, .1)
ringof("Mid", 6, 270, .75, 1.4, 34, 4.1, 2.55, [PINK, RIM], pinkc("d9566f", "f79aa8"), .3, .14)
ringof("High", 6, 300, .7, 1.6, 52, 3.7, 2.1, [PINK, RIM], pinkc("e0596a", "fa9da0", .35), .1, .16)
ringof("Inner", 6, 330, .55, 1.7, 64, 2.7, 1.5, [PINK, RIM], pinkc("ee6a5c", "ffb09a", .9), .05, .16)
turned("Bud", [(1.3,.5),(1.7,.95),(2.1,.9),(2.35,.55),(2.45,.1)], [GLOW], Q(14,28), cols=[lin(c) for c in ("ff9a20","ff9a20","ffb52c","ffc840","ffd850") for _ in range(Q(14,28))])
yel = lambda t, j: ramp([(0,"f08a10"),(.5,"ffb21c"),(1,"ffd84a")], t)
for i, (a, r, h) in enumerate([(270,.35,3.9),(90,.3,4.75),(30,.85,4.5),(150,.85,4.5),(330,1.15,3.95),(210,1.15,3.95),(0,1.75,3.45),(180,1.75,3.45),(60,1.4,3.8),(120,1.4,3.8)]):
    h += .55; tp = place(a, r, h); pipe("Stamen%d" % i, spline([place(a, .2, 2.2), place(a, r*.45, 2.2+(h-2.2)*.55), tp], Q(5,10)), .085, [GLOW], 6, colf=yel, smooth=True); ball("Pollen%d" % i, tp, .27, GLOW, colf=lambda v: ramp([(0,"ffc52e"),(1,"fff2a0")], .5+v.z*2))
path = [V3((0,0,1.1))]+hook(.78, -3.75, 28, -1.6)
pipe("Stem", path, [.27]*(len(path)-3)+[.27,.29,.27], [STEM, VINE], Q(10,16), smooth=True)
pipe("Vine", twine(path, .24, 3.1, Q(44,110), .6, .16, .93), [.15]*(int(.93*Q(44,110))-int(.16*Q(44,110))+1), [VINE], Q(6,10), smooth=True)
lime = lambda u, v: lerp(lerp(lin("4f9a12"), lin("a4e02a"), u), lin("d8f56a"), .5*max(0, 1-v*5))
for i, (z, a, up, L) in enumerate(((-.95,180,.75,1.15),(-1.75,0,.5,1.3),(-3.0,180,.45,1.25))): petal("StemLeaf%d" % i, place(a, .2, z), place(a, 1, up), V3((0,-.9,.55)), L, .72, [LIME, LRIM], lime, .35, .1, .06, LEAF, .05)
for x, y, z, r, s in ((-3.5,-1.2,4.4,.5,1.2),(3.2,1.2,4.4,2.6,.95),(-4.7,.9,2.9,1.0,1),(4.4,-1.1,3.3,2.2,1),(4.9,.8,2.0,2.3,.85),(-3.0,-1.2,-1.4,.8,1.35),(2.8,.9,-1.4,1.0,1.1)): petal("Loose", V3((x,y,z)), V3((math.cos(r),.2,math.sin(r))), V3((.1,-1,.4)), s, .42*s, [PINK, RIM], pinkc("f08aa0", "ffc0c8"), .5, .1, .05, LEAF)
