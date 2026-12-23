# Small template: a round potion bottle. blender -b -P potion.py -- <sheet:0,1,..|picture|page|glb> <out> [size] [spp]
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
from photo3d import *
A = sys.argv[sys.argv.index("--")+1:]; JOB, OUT = A[0], A[1]; SIZE = int(A[2]) if len(A) > 2 else 500; SPP = int(A[3]) if len(A) > 3 else 16
start(yaw=0, pitch=8)
ROCK = mat("Rock", "3a3338", .48); painted(ROCK, "1b161a", "2c2529", 1.6, True); EDGE = mat("RockEdge", "9c919c", .4); GLOW = glowpaint("Glow", .9, .3, .2); GOLD = mat("Gold", "e39a3c", .36, .3); GOLDE = mat("GoldEdge", "ffce7a", .3, .4); CORK = mat("Cork", "a8713f", .8)
prof = [(-3.4,1.2),(-3.1,2.2),(-2.2,2.95),(-1,3.1),(.2,2.6),(1.1,1.5),(1.7,.85),(3,.8)]; ring = [(q.x, q.y) for q in spline([(z, r, 0) for z, r in prof], 28)]
turned("Bottle", ring, [GLOW], 40, cols=[ramp([(0,"0c5c4a"),(.5,"18c08a"),(1,"a4ffd0")], i/28) for i in range(29) for _ in range(40)])
turned("Collar", [(2.6,.9),(2.75,1.12),(3.15,1.12),(3.3,.9)], [GOLD, GOLDE], 16, .02, 0, False); turned("Cork", [(3.1,.7),(4.3,.85)], [CORK], 20)
turned("Base", [(-3.8,1.9),(-3.65,2.25),(-3.2,2.35),(-2.9,1.9)], [ROCK, EDGE], 10, .03, 0, False)
for a in range(0, 360, 60):                 # six stone claws all around, not only the ones the picture shows
    t = math.radians(a); d = Vector((math.cos(t), math.sin(t), 0)); path = [d*r+Vector((0, 0, z)) for r, z in ((2.1,-3.2),(2.95,-2.4),(3.3,-1.2))]
    sweep("Claw%d" % a, path, [(-.3,.2),(.3,.2),(.35,-.15),(-.35,-.15)], [1, .8, .5], [ROCK, EDGE], [d]*3, .025, tip=d*3.0+Vector((0, 0, -.2)))
bpy.context.view_layer.update()
if JOB == "page": export_page(OUT, "Potion")
elif JOB == "glb": export_glb(OUT, "Potion")
else:
    studio()
    if JOB == "picture": render(OUT, SIZE, SPP)
    else:
        for i in map(int, JOB.split(":")[1].split(",")): aim(*VIEWS[i][1:], fit=True); render("%s_%d.png" % (OUT, i), SIZE, SPP)
