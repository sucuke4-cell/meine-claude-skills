"""Own example: a koi carp as a water blaster. python koi_blaster.py OUT [--quick]     (bpy, numpy, Pillow)
The fish IS the machine: mouth = muzzle, gill cover = moving plate over the water core, back fin = sight line, tail = stock."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
from weapon_kit import *
OUT = sys.argv[1]; QUICK = "--quick" in sys.argv; reset()

pearl = paint("pearl", "F1E6D2", "7D5648", "FFFFFF", .32, .0, vary=.18)
coral = paint("coral", "E4552B", "7A1E18", "FFB07A", .34, .0, vary=.2)
gold = paint("gold", "D9A23C", "5E3512", "FFE9A6", .28, .85, vary=.25, grain=5)
navy = paint("navy", "24344F", "0B1220", "6E8FB5", .42, .5, vary=.3)
wrap = paint("wrap", "7A3A2C", "2E1210", "B86A50", .75, 0., vary=.35, grain=9)
finm = paint("fin", "F08A4B", "A8331F", "FFE3BD", .4, 0., vary=.35, grain=2)
water = paint("water", "46E6F2", "0C7FB4", None, .15, 0., glow=2.4, vary=.75, grain=7); slit = paint("slit", "F4FFFF", "F4FFFF", None, .2, 0., glow=3., vary=0)

Z = .62                                                     # height of the bore
#        y     z     width up    down      tail root -> lips
B = [(-1.10, .60, .085, .15, .14), (-.80, .60, .13, .22, .19), (-.40, .61, .20, .31, .27), (.10, .62, .265, .40, .34), (.60, .63, .295, .43, .37),
     (1.05, .63, .29, .40, .36), (1.40, .63, .265, .345, .32), (1.70, .62, .235, .28, .27), (1.92, .62, .205, .225, .225)]
def body_at(y):
    for a, b in zip(B, B[1:]):
        if a[0] <= y <= b[0]: t = (y - a[0]) / (b[0] - a[0]); return [u + (v - u) * t for u, v in zip(a, b)]
rings = [body_at(B[0][0] + (B[-1][0] - B[0][0]) * i / 30) for i in range(31)]
skin = loft("skin", rings, pearl, 14)

PATCH = [(-.62, .85, .34), (.02, .98, .42), (.35, .45, .25), (.72, .95, .30), (-.25, .42, .2)]           # koi pattern: soft islands on the back
def koi(p):
    d = min(math.hypot(p.y - y, (p.z - z) * 1.25) / r for y, z, r in PATCH) + .09 * math.sin(p.y * 13 + p.z * 9)
    return (*lin("E2502A")[:3], 1.) if d < .95 else (1, 1, 1, 0)
rows = [(-.98 + i * .135, 4 + min(i, 8) // 2, body_at(-.98 + i * .135)[1]) for i in range(14)]
scale = scales("scales", skin, rows, .19, pearl, color=koi, skip=lambda p: p.x < .19 and p.z < .37 and p.y > -.5)     # none under the belly plate

# head: bony plates in layers, a gap of light behind the gill cover
crown = plate("crown", spline([(.98, 1.02), (.98, 1.02), (1.35, .965), (1.72, .86), (1.78, .80), (1.78, .80), (1.45, .82), (1.12, .86), (.92, .90), (.92, .90)], 4), .05, .215, coral, .035, .012)
brow = sweep("brow", spline([(.225, 1.02, .87), (.262, 1.3, .835), (.255, 1.55, .79), (.22, 1.78, .73)], 5), [.012] + [.024] * 13 + [.02, .008], gold)
cheek = plate("cheek", spline([(1.36, .80), (1.62, .755), (1.86, .69), (1.86, .69), (1.84, .52), (1.60, .43), (1.36, .44), (1.36, .44), (1.42, .62)], 4), .10, .275, pearl, .04, .014)
jaw = plate("jaw", spline([(1.10, .33), (1.10, .33), (1.50, .335), (1.90, .42), (1.90, .42), (1.80, .33), (1.45, .235), (1.10, .24), (1.10, .24)], 4), 0, .16, gold, .03)
eye_ring = turned("eye_ring", [(0, .085), (.03, .092), (.055, .074)], 0, gold, 14); eye = turned("eye", [(0, .07), (.045, .06), (.06, .03)], 0, navy, 10)
for o, d in ((eye_ring, .235), (eye, .255)):               # turn the discs so that they look sideways
    for v in o.data.vertices: x, y, z = v.co; v.co = (d + y, 1.60 + z, .725 + x)
    m = o.data; import bmesh as _b; bm = _b.new(); bm.from_mesh(m); g = _b.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
    for v in g:
        if isinstance(v, _b.types.BMVert): v.co.z = 2 * .725 - v.co.z
    _b.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); _b.ops.delete(bm, geom=[f for f in bm.faces if all(abs(v.co.z - .725) < 1e-4 for v in f.verts)], context="FACES"); _b.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); bm.free()
spark = sweep("spark", [(.312, 1.545, .738), (.322, 1.585, .73), (.322, 1.625, .72), (.312, 1.66, .705)], [.004, .017, .017, .004], slit)     # a glowing slit, no painted eye
# mouth = muzzle: three lips, dark throat, light deep inside
lips = turned("lips", [(1.86, .20), (1.90, .245), (1.97, .25), (2.00, .215), (2.03, .215), (2.06, .235), (2.13, .232), (2.17, .20), (2.17, .145), (2.04, .13), (1.92, .125)], Z, gold, 14)
throat = turned("throat", [(1.90, .15), (2.10, .142), (2.105, .10), (1.96, .095)], Z, navy, 14); glow_in = turned("glow_in", [(1.94, .10), (2.00, .09), (2.02, .03)], Z, water, 12)
barbel = [sweep("barbel1", spline([(.19, 1.98, .50), (.27, 1.96, .40), (.33, 1.78, .33), (.35, 1.52, .36), (.37, 1.32, .30)], 5), [.026 - .001 * i for i in range(21)], gold), sweep("barbel2", spline([(.12, 2.00, .42), (.16, 1.96, .30), (.19, 1.80, .23), (.20, 1.62, .25)], 5), [.02 - .0009 * i for i in range(16)], gold)]

# core under the gill cover: glass organ between gold ribs
core = loft("core", [(1.02, .62, .285, .19, .18), (1.10, .62, .315, .22, .20), (1.20, .62, .32, .22, .20), (1.30, .62, .30, .19, .18)], water, 12)
ribs = [sweep(f"rib{i}", spline([(.05 + .22, y, .62 + .27), (.325, y - .03, .74), (.345, y - .045, .62), (.325, y - .03, .50), (.27, y, .62 - .27)], 4), .017, gold) for i, y in enumerate((1.06, 1.17, 1.28))]
gill = plate("gill", spline([(1.10, .93), (1.10, .93), (.98, .86), (.80, .74), (.745, .60), (.80, .45), (.98, .36), (1.10, .33), (1.10, .33), (1.055, .47), (1.03, .62), (1.055, .78)], 5), .27, .345, coral, .03, .012)
gillrim = sweep("gillrim", spline([(.345, 1.09, .90), (.355, .99, .835), (.355, .83, .73), (.355, .785, .60), (.355, .835, .47), (.355, .99, .39), (.345, 1.09, .35)], 5), .017, gold)
gillmark = [sweep(f"gillmark{i}", [(.338, 1.0, .62 + z), (.354, .95, .62 + z * .93), (.354, .88, .62 + z * .8), (.34, .845, .62 + z * .72)], [.004, .013, .013, .004], gold) for i, z in enumerate((-.10, 0, .10))]
# fins
back = fin("back", [(1.0, 1.00), (.55, 1.03), (.1, 1.00), (-.45, .89)], [(.74, 1.30), (.42, 1.47), (.02, 1.45), (-.38, 1.31), (-.76, 1.10)], finm, .055, across=7)
backr = rays("backr", [(1.0, 1.00), (.55, 1.03), (.1, 1.00), (-.45, .89)], [(.74, 1.30), (.42, 1.47), (.02, 1.45), (-.38, 1.31), (-.76, 1.10)], gold, .022, .05)
tailroot = [(-1.0, .73), (-1.06, .66), (-1.08, .60), (-1.06, .54), (-1.0, .47)]
tailtips = [(-1.62, 1.18), (-1.98, 1.07), (-1.96, .84), (-1.62, .62), (-1.92, .40), (-1.90, .14), (-1.55, .03)]
tail = fin("tail", tailroot, tailtips, finm, .07, across=8); tailr = rays("tailr", tailroot, tailtips, gold, .026, .062)
cuff = turned("cuff", [(-1.13, .13), (-1.10, .165), (-1.02, .175), (-.98, .15)], .60, gold, 12); cuff2 = turned("cuff2", [(-.93, .165), (-.91, .19), (-.86, .195), (-.84, .175)], .60, gold, 12)
side = plate("sidefin", spline([(.60, .42), (.60, .42), (.42, .47), (.12, .33), (-.12, .13), (-.12, .13), (.10, .12), (.36, .20), (.60, .33), (.60, .33)], 4), .28, .335, finm, .02)
sider = [sweep(f"sider{i}", [(.338, .57, .385), (.35, .57 + (y - .57) * .5, .385 + (z - .385) * .5), (.335, y, z)], [.02, .015, .006], gold) for i, (y, z) in enumerate(((.08, .285), (-.07, .155), (.16, .145)))]
def flame(root, reach):                                     # deep red where it grows, light at the hem
    def f(p):
        d = min(math.hypot(p.y - y, p.z - z) for y, z in root) / reach
        return (*lin("B3261C")[:3], max(0, 1 - d * 1.7)) if d < .59 else (*lin("FFD9A0")[:3], min(1, (d - .59) * 2.1))
    return f
tint(back, flame([(1.0 - i * .1, 1.0 + .03 * math.sin(i)) for i in range(15)], .46)); tint(tail, flame(tailroot, .95)); tint(side, flame([(.60, .38)], .75))
tint(core, lambda p: (*lin("0A5FA8")[:3], min(1, max(0, abs(p.z - .62) / .2 - .25))))       # deep water at the rim, light in the middle
# belly, guard, grip
keel = plate("keel", spline([(1.10, .36), (1.10, .36), (.6, .31), (0, .33), (-.45, .39), (-.45, .39), (-.36, .29), (-.05, .21), (.5, .20), (1.10, .24), (1.10, .24)], 4), 0, .15, navy, .03)
strip = plate("strip", spline([(1.0, .30), (1.0, .30), (.6, .27), (.22, .27), (.22, .27), (.22, .245), (.22, .245), (.6, .24), (1.0, .265), (1.0, .265)], 3), .10, .162, water, .008)
grip = plate("grip", spline([(.16, .24), (.16, .24), (.10, .02), (.02, -.24), (-.02, -.46), (-.02, -.46), (-.27, -.42), (-.27, -.42), (-.21, -.18), (-.17, .04), (-.24, .26), (-.24, .26)], 4), 0, .115, wrap, .05, 0, 3)
def lace(z):                                                # the grip's front and back at this height
    f = lambda T: next(y0 + (y1 - y0) * (z - z0) / (z1 - z0) for (y0, z0), (y1, z1) in zip(T, T[1:]) if z1 <= z <= z0)
    return f([(.13, .12), (.10, .02), (.02, -.24), (-.02, -.47)]), f([(-.20, .16), (-.17, .04), (-.21, -.18), (-.275, -.47)])
bands = []
for i in range(6):                                          # a cord wound around the leather, a little higher at the back
    z = .06 - i * .088; (f, _), (_, b) = lace(z), lace(z + .03); g = .012
    bands.append(sweep(f"band{i}", spline([(0, f + g, z), (.07, f + g * .6, z), (.118, f - .05, z + .004), (.122, (f + b) / 2, z + .015), (.118, b + .05, z + .026), (.07, b - g * .6, z + .03), (0, b - g, z + .03)], 3), .02, gold if i in (0, 5) else coral, 6, half=False))
butt = plate("butt", spline([(.02, -.42), (.02, -.42), (.03, -.52), (-.10, -.56), (-.29, -.50), (-.30, -.40), (-.30, -.40)], 4), 0, .135, gold, .03)
guard = sweep("guard", spline([(0, .52, .22), (0, .50, .06), (0, .38, -.06), (0, .20, -.07), (0, .06, -.02)], 5), .032, gold, 5, 1.2, half=True)
trigger = plate("trigger", spline([(.30, .24), (.30, .24), (.27, .12), (.31, .02), (.31, .02), (.26, .02), (.215, .12), (.23, .24), (.23, .24)], 4), 0, .032, gold, .01)

region(barbel, "barbel")
part("Body", [skin, scale, crown, brow, cheek, jaw, eye_ring, eye, spark, cuff, cuff2, keel, ribs])
part("Muzzle", [lips, throat, barbel], (0, 2.0, Z)); part("MuzzleGlow", [glow_in], (0, 1.98, Z)); part("Core", [core], (0, 1.16, Z)); part("Strip", [strip], (0, .6, .26))
part("Gill", [gill, gillrim, gillmark], (0, 1.08, Z)); part("BackFin", [back, backr], (0, 1.0, 1.0)); part("SideFin", [side, sider], (0, .58, .39)); part("Tail", [tail, tailr], (0, -1.06, .60))
part("Grip", [grip, bands, butt, guard]); part("Trigger", [trigger], (0, .27, .22))
point("Grip", 0, 0); point("Muzzle", 2.2, Z); point("Core", 1.16, Z); point("HandLeft", .75, .24); point("Splash", -1.75, .60)
os.makedirs(OUT, exist_ok=True); done = join_parts()
if not QUICK: bake(done, OUT, "Koi", 512 if "--small" in sys.argv else 2048, {"Core": .5, "MuzzleGlow": .5, "Strip": .5, "Body": 1.1}, 10)
finish(done)
spine(done, {"Spine": dict(parts=["Body", "Tail"], path=[(0, -.38, .61), (0, -.62, .60), (0, -.86, .60), (0, -1.08, .60), (0, -1.38, .60), (0, -1.68, .60), (0, -1.98, .60)]),
             "Back": dict(parts=["BackFin"], path=[(0, .30, 1.0), (0, .22, 1.17), (0, .12, 1.33), (0, .02, 1.50)]),
             "Side": dict(parts=["SideFin"], path=[(.30, .60, .39), (.325, .34, .31), (.325, .10, .22), (.325, -.14, .13)], mirror=True),
             "Barb": dict(parts=["Muzzle"], path=[(.19, 1.98, .50), (.27, 1.95, .39), (.33, 1.77, .33), (.35, 1.54, .35), (.37, 1.32, .30)], mirror=True, region="barbel")})
export(OUT, "KoiBlaster")
