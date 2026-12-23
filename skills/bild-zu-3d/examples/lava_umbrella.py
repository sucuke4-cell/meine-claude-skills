# Lava umbrella from ONE picture, complete on all sides. blender -b -P lava_umbrella.py -- <job> <out> [size] [spp]
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
from photo3d import *
A = sys.argv[sys.argv.index("--")+1:]; JOB, OUT = A[0], A[1]; SIZE = int(A[2]) if len(A) > 2 else 700; SPP = int(A[3]) if len(A) > 3 else 24
start(yaw=2.7, pitch=8)
ROCK = mat("Rock", "3a3338", .33, .5); painted(ROCK, "1b161a", "2c2529", 1.6, True); DARK = mat("RockDark", "151114", .5, .3); painted(DARK, "0b090a", "151113", 1.6); EDGE = mat("RockEdge", "7d7480", .28, .6)
SHAFT = mat("Shaft", "3a2622", .34, .1); painted(SHAFT, "33211f", "4a2f2a", .9); GOLD = mat("Gold", "e39a3c", .36, .3); GOLDE = mat("GoldEdge", "ffce7a", .3, .4)
SKIN = glowpaint("LavaWing", .97, .9, .1); WEB = glowpaint("DarkWing", .12, .5, 1); GLOW = glowpaint("Glow", 1.25, .35, .12)
HEM = mat("Hem", "ff7a10", .4, 0, "ff5c06", .85); HEMD = mat("HemDark", "3a2229", .5); HEMY = mat("HemBright", "ffc818", .4, 0, "ffc414", 1); STRUT = mat("Strut", "5a1512", .6, 0, "8c1d10", .35)
HOT = (hotrock("LavaRock", "3a3034", "1f181b", "33292c"), hotrock("LavaRockEdge", "a08c8e"))
# ============ 1. the canopy is ROUND: one quarter of ribs measured in the picture, repeated around the pole
# (distance from the pole, height) from the crown to the tip, for the directions 0 = side, 45, 70 = thin strut, 90 = front/back
KEY = {0: [(.3,4.10),(1.2,4.0),(2.65,3.55),(4.12,2.88),(5.08,1.86),(5.56,.80)], 45: [(.3,4.10),(1.25,3.97),(2.74,3.45),(4.16,2.70),(5.33,1.30),(5.61,.27)],
       70: [(.3,4.08),(1.2,3.93),(2.5,3.42),(3.7,2.72),(4.42,1.88),(4.72,1.20)], 90: [(.3,4.08),(1.2,3.95),(2.5,3.45),(3.75,2.76),(4.6,1.95),(4.92,1.30)]}
RIBS = [i*45 for i in range(8)]; STRUTS = [70, 110, 250, 290]
def fold(a): a = a % 180; return 180-a if a > 90 else a
def place(a, r, z): t = math.radians(a); return Vector((r*math.cos(t), r*math.sin(t), z))
NT = 160; CURVE = {k: [(q.x, q.y) for q in spline([(r, z, 0) for r, z in v], NT)] for k, v in KEY.items()}
def at(k, t): t = max(0, min(1, t))*NT; i = min(NT-1, int(t)); f = t-i; a, b = CURVE[k][i], CURVE[k][i+1]; return a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f
def canopy(a, t, lift=0):
    """point of the skin: direction a, t from crown 0 to edge 1. Half taut cloth, half dome."""
    marks = sorted(RIBS+STRUTS)+[360]; a = a % 360; k = max(i for i in range(len(marks)-1) if marks[i] <= a+1e-6); a0, a1 = marks[k], marks[k+1]; u = (a-a0)/(a1-a0)
    (r0, z0), (r1, z1) = at(fold(a0), t), at(fold(a1), t); flat = place(a0, r0, z0).lerp(place(a1, r1, z1), u); dome = place(a, r0+(r1-r0)*u, z0+(z1-z0)*u); q = flat.lerp(dome, .5)
    if lift: q = q+Vector((q.x*.02, q.y*.02, lift))
    return q, u, a1-a0
def edge(u, wide): return .965-(.15 if wide > 40 else .115 if wide > 22 else .09)*(1-abs(2*u-1)**2.1)      # scalloped edge between two bones
FIRE = [(0,"3a1218"),(.2,"6e1a1a"),(.36,"b52a16"),(.55,"ec3f0a"),(.74,"fb6604"),(.9,"ff9a05"),(1,"ffc010")]
def skin(name, angles, rows, m, top, limit, colour, solid, lift=0, closed=True, hem=None):
    V, F, Cc = [], [], []; n = len(angles)
    for a in angles:
        _, u, wd = canopy(a, .5); e = limit(u, wd)
        for j in range(rows+1): v = j/rows; V.append(canopy(a, top+(e-top)*v, lift)[0]); Cc.append(colour(u, v, wd))
    for i in range(n if closed else n-1):
        for j in range(rows): p, q = i*(rows+1)+j, ((i+1) % n)*(rows+1)+j; F.append((p, p+1, q+1, q))
    obj(name, V, F, [m], 0, False, Cc, True, solid)
    if hem: tube(name+"_hem", [V[i*(rows+1)+rows] for i in range(n)], hem[0], hem[1], closed)
def fire(u, v, wd):
    x = u-.5+.06*v; w = .95*v**2.5+(.13*math.exp(-abs(x)*9)*(1.1/(1+math.exp(-max(-9, min(9, x*70))))-.1) if v > 0 else 0); 
    near = min(u, 1-u)*(2 if wd > 40 else 1); s = .42+.58*min(1, near*5.5); s += (1-s)*v**7      # shadow beside every bone, none at the glowing hem
    return tuple(c*s for c in ramp(FIRE, w*(.62+.38*min(1, v*1.5))+.05))
q = 8 if LITE else 26; marks = sorted(RIBS+STRUTS)+[360]; angles = [a+(b-a)*i/(q*(2 if b-a > 40 else 1)) for a, b in zip(marks, marks[1:]) for i in range(q*(2 if b-a > 40 else 1))]
skin("Canopy", angles, 18 if LITE else 64, SKIN, .02, edge, fire, .045, hem=(.028, HEM))
for i, s in enumerate((0, 135, 180, 315)):      # dark upper web between the side bones and the corner bones
    dark = lambda u, v, wd: ramp([(0,"352c37"),(.6,"43333e"),(.85,"583a40"),(1,"4a2c30")], v)
    skin("DarkWeb%d" % i, [s+45*k/(10 if LITE else 30) for k in range((10 if LITE else 30)+1)], 8 if LITE else 24, WEB, .05, lambda u, wd: .665-.075*(1-abs(2*u-1)**2.4), dark, .05, .09, False, (.045, HEMD))
SEC = [(-.15,.27),(.15,.27),(.25,-.12),(.1,-.3),(-.1,-.3),(-.25,-.12)]
for a in RIBS:                                  # eight thick stone bones with real kinks
    pts = [place(a, r, z) for r, z in KEY[fold(a)]]; ups = []
    for i in range(6): t = (pts[min(i+1, 5)]-pts[max(i-1, 0)]).normalized(); s = Vector((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0)); ups.append(s.cross(t)*(1 if s.cross(t).z > 0 or i > 3 and s.cross(t).dot(place(a, 1, 0)) > 0 else -1))
    if a == 270: pts = [p-Vector((0, 0, .16)) for p in pts]      # hidden under the crest
    sweep("Bone%d" % a, pts[:5], SEC, [.7, .7, .7, .6, .4] if a == 270 else [.8, 1.1, 1.3, 1.25, .85], [ROCK, EDGE], ups, .024, tip=pts[5]+Vector((0, 0, -.06)))
for a in STRUTS: tube("Strut%d" % a, [canopy(a, .02+.95*i/20, .012)[0] for i in range(21)], .055, STRUT, taper=lambda t: 1.1-.75*t)
def ground(x, y):
    """height of the canopy above a place (None outside)"""
    a, r = math.degrees(math.atan2(y, x)) % 360, math.hypot(x, y); lo, hi = 0, 1
    if r > canopy(a, 1)[0].to_2d().length: return None
    for _ in range(18): m = (lo+hi)/2; lo, hi = (m, hi) if canopy(a, m)[0].to_2d().length < r else (lo, m)
    return canopy(a, lo)[0].z
def seat(v, gap=.03):
    """go back and down from a front point until it sits on the canopy, so nothing floats"""
    p = Vector((v.x*.94, v.y, v.z))
    for _ in range(80):
        g = ground(p.x, p.y)
        if g is not None and p.z <= g+gap: break
        p += Vector((0, .05, -.022))
    return p
# ============ 2. crown, dragon crest, gem (sit on the canopy)
turned("Hub", [(3.72,.62),(3.86,1.02),(4.16,.98),(4.36,.62),(4.52,.46)], [ROCK, EDGE], 8, .02, math.pi/8, False)
turned("TopSpike", [(4.40,.44),(4.62,.42),(4.72,.23),(4.98,.42)], [ROCK, EDGE], 4, .018, 0, False, tip=Vector((0, 0, 5.72)))
def half(name, pts, faces, wall, bevel=.017, gap=.03, stone=ROCK):
    """left half in facets, mirrored; its outline runs back down to the canopy"""
    V = [P(*p) for p in pts]; F = [tuple(f) for f in faces]
    for v in V:
        if abs(v.x) < .02: v.x = 0
    b = len(V); V += [seat(V[i], gap) for i in wall]
    for i, k in enumerate(wall):
        if V[k].x == 0: V[b+i].x = 0
    F += [(wall[i], wall[i+1], b+i+1, b+i) for i in range(len(wall)-1)]; return obj(name, V, F, [stone, EDGE], bevel, True)
half("Crest", [mid(172,200), mid(225,285), (604,189,190), (623,216,262), (558,215,215), (594,247,285), (603,274,312), (556,262,235), (592,291,328), (564,318,310), mid(354,384), mid(405,415), (566,344,300), (590,371,335), mid(414,395)],
     [(0,2,3),(0,3,1),(3,5,1),(5,6,1),(6,8,1),(2,4,5,3),(4,7,6,5),(7,9,8,6),(8,9,11,10),(9,12,13,11),(13,14,11)], [0,2,4,7,9,12,13,14])
half("CrestClaw", [(560,255,235), (606,264,270), (566,316,342), (507,350,328), (565,347,322), (507,361,312)], [(0,1,2),(0,2,3),(3,2,4,5)], [1,0,3,5,4], gap=.12)
half("Tongue", [(611,372,380), mid(395,400), (594,372,350), (579,419,385), mid(457,455), (606,447,420), mid(470,424)], [(0,1,4),(0,4,3),(2,0,3),(3,4,6,5)], [2,3,5,6], stone=DARK)
half("FrontSpike", [(603,430,415), mid(430,440), (609,447,425), (631,533,482), mid(571,510)], [(0,1,2),(2,1,3),(3,1,4)], [0,2,3,4], stone=DARK)
def diamond(t, l, b): v = [P(*mid(*t)), P(*l), P(*mid(*b))]; v[0].x = v[2].x = 0; return v+[Vector((-v[1].x, v[1].y, v[1].z))]
so, si, ge = diamond((225,289), (592,291,333), (355,389)), diamond((237,300), (603,291,338), (344,384)), diamond((240,306), (606,291,344), (341,384))
obj("Socket", so+si, [(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]+[(4,5,6,7)], [GLOW], cols=[lin("5e1206")]*4+[lin("ee4c06")]*4); tube("SocketEdge", so, .016, EDGE, True)
c = P(*mid(289,378)); c.x = 0; V, F, K = [], [], []
for (a, b), (c1, c2) in zip(((0,1),(1,2),(2,3),(3,0)), (("ff980a","ffac0c"),("ffa508","ffbc0a"),("ffc404","ffdc18"),("ffca22","ffee60"))): i = len(V); V += [ge[a], ge[b], c]; F.append((i, i+1, i+2)); K += [lin(c1), lin(c1), lin(c2)]
obj("Gem", V, F, [GLOW], cols=K, fix=False)
for v in ge: tube("GemEdge", [v, c], .008, HEMY)
# ============ 3. shoulders and horns
R = [[P(530,152,126), P(505,186,160), P(510,222,152), P(524,245,115), P(520,200,60)], [P(596,178,185), P(559,214,215), P(557,250,205), P(560,266,140), P(580,215,80)], [P(640,190,170), P(612,220,200), P(612,250,200), P(612,266,140), P(630,215,70)]]
mirrored(loft("Shoulder", R, [ROCK, EDGE], .017))
heat = lambda x, y: max(0, min(1, (150-y)/75+(x-430)/160))*(1.0 if y > 75 else 1+(75-y)/160) if x < 520 and y < 150 else 0
mirrored(lava("Horn", [((524,246),(530,152),108,46),((486,238),(508,160),112,42),((454,236),(486,163),116,40),((411,224),(456,151),122,38),((363,172),(437,128),128,34),((370,127),(436,106),134,29),((388,99),(441,90),140,24),((431,61),(462,59),148,14)],
     (501,33,156), [[(500,33),(462,58),(440,76),(425,92),(413,122),(424,148),(410,170),(402,190),(412,224)],[(425,92),(410,88),(394,92)],[(425,92),(441,104)],[(413,122),(390,127),(370,142)],[(413,122),(437,132)],[(424,148),(456,151)],
      [(470,185),(451,181)],[(462,183),(478,170),(502,163)],[(462,183),(470,185),(472,205),(487,234)]], heat, HOT))
# ============ 4. pole, rings, hook, claws
turned("Pole", [(-2.25+6.2*i/12,.26) for i in range(13)], [SHAFT], 16 if LITE else 40); turned("PoleLow", [(-3.24,.31),(-2.5,.31)], [SHAFT], 16, .006, .2, False)
ang = [math.tau*i/32 for i in range(32)]
loft("GlowRing", [[Vector((r*math.cos(a), r*math.sin(a), z)) for a in ang] for z, r in ((-1.14,.27),(-1.06,.335),(-.98,.335),(-.9,.335),(-.83,.27))], [GLOW], 0, cols=[ramp([(0,"e84805"),(.5,"ff8a08"),(1,"ffd01c")], (.95, 1, .95)[k-1] if 0 < k < 4 else .1) for k in range(5) for a in ang])
turned("GoldRing", [(-2.6,.33),(-2.49,.415),(-2.28,.415),(-2.16,.27)], [GOLD, GOLDE], 16, .012, 0, False)
hh = lambda x, y: .55*max(0, 1-math.hypot(x-688, y-1048)/26)+.75*max(0, 1-math.hypot(x-786, y-1068)/20)
lava("Hook", [((588,1020),(662,1006),0,37),((627,1096),(682,1033),0,37),((705,1128),(707,1043),0,36),((774,1093),(741,1026),0,33),((803,1050),(746,1016),0,29),((822,998),(747,1003),0,25)], (793,981,6),
     [[(627,1097),(652,1072),(675,1058),(681,1032)],[(675,1058),(708,1075),(711,1100),(706,1129)],[(708,1075),(706,1043)],[(742,1022),(764,1028),(778,1050),(792,1064),(774,1093)],[(764,1028),(769,1008)],[(792,1064),(800,1056)]], hh, HOT, start=[((595,943),(655,943),0,35),((587,954),(661,954),0,37)], wide=2.2)
def claw(name, rings, tip):
    full = refine([(a, b, 0, h) for a, b, h in rings], 1 if LITE else 2); n = len(full); R, K = [], []; rp = [(0,"8e1c04"),(.25,"d93804"),(.5,"ff6a05"),(.78,"ffa40a"),(1,"ffd428")]
    for i, ((ox, oy), (ix, iy), d, h) in enumerate(full):
        m = lambda k: (ox+(ix-ox)*k, oy+(iy-oy)*k); R.append([P(ox, oy, 0), P(*m(.36), h), P(*m(.52), h*.95), P(ix, iy, 0), P(*m(.52), -h*.95), P(*m(.36), -h)]); t = i/n
        K += [ramp(rp, x) for x in (t*.5+.7, t*.5+.78, t*.7+.24, t*.6-.05, t*.7+.24, t*.5+.78)]
    loft(name, R, [GLOW], 0, tip=P(*tip), cols=K+[lin("ffd84a")])
claw("ClawBig", [((822,1002),(774,990),18),((819,965),(778,955),16),((803,936),(771,934),12),((781,919),(763,919),7)], (753,908,0)); claw("ClawSmall", [((772,994),(746,1002),12),((766,968),(747,972),10),((752,951),(742,954),6)], (736,939,0))
# ============ 5. sparks: some in front, some behind
def ember(x, y, d, w, h, rot):
    p = P(x, y, d); r = lambda a, b: p+Vector((a*math.cos(rot)-b*math.sin(rot), 0, a*math.sin(rot)+b*math.cos(rot)))/100
    obj("Ember", [r(0, h), r(-w, 0), r(0, -h), r(w, 0), r(0, 0)+Vector((0, -w/100, 0)), r(0, 0)+Vector((0, w/100, 0))], [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,5,1),(1,5,2),(2,5,3),(3,5,0)], [GLOW], cols=[lin(k) for k in ("ff9408","f46004","f46a04","ffb010","ffdc34","ffb818")])
for e in ((246,173,60,9,20,-.68),(176,284,-120,8,17,-.72),(323,238,-40,6,12,-.78),(1042,234,90,9,20,.6),(979,129,-90,5,7,-.6),(321,107,130,3.6,3.6,0),(940,230,-150,3.6,3.6,0),(1095,312,40,4,4,0)): ember(*e)
# ============ jobs
bpy.context.view_layer.update()
if JOB == "page": export_page(OUT, "Lava-Regenschirm", "Aus einem einzigen Bild gebaut")
elif JOB == "glb": export_glb(OUT, "LavaUmbrella")
else:
    studio(shadow_y=(1254-1112)/1254)
    if JOB == "picture":
        S = bpy.context.scene; S.cycles.samples = SPP; S.render.resolution_x = S.render.resolution_y = SIZE; bpy.ops.wm.save_as_mainfile(filepath=OUT[:-4]+".blend", compress=True); render(OUT, SIZE, SPP)
    else:                                       # sheet:0,1,2 -> those views
        for i in map(int, JOB.split(":")[1].split(",")):
            aim(VIEWS[i][1], VIEWS[i][2], fit=True); render("%s_%d.png" % (OUT, i), SIZE, SPP)
