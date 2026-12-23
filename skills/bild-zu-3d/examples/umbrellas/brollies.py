# blender -b -P brollies.py -- <which> <job> <out> [size] [spp]     job: front | sheet:0,1 | page | glb
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import *
A = sys.argv[sys.argv.index("--")+1:]; WHICH, JOB, OUT = A[:3]; SIZE = int(A[3]) if len(A) > 3 else 600; SPP = int(A[4]) if len(A) > 4 else 16
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "u_%s.py" % WHICH), encoding="utf8").read())
bpy.context.view_layer.update()
if JOB == "page": export_page(OUT, TITLE, SUB)
elif JOB == "glb": export_glb(OUT, WHICH)
else:
    studio(shadow_y=.09); rig = bpy.data.objects["Rig"]; area("Low", (-2,-11,-4), 5, 400, "fff0e0", rig, (0,0,-2.5)); area("LowR", (7,-6,-3), 3, 260, "ffe2c8", rig, (0,0,-3)); area("LowRim", (-6,5,-3), 3, 260, "9fc0ff", rig, (0,0,-3))
    for n in bpy.context.scene.compositing_node_group.nodes:
        if n.bl_idname == "CompositorNodeGlare": n.inputs["Tint"].default_value = (*TINT, 1); n.inputs["Threshold"].default_value = .8; n.inputs["Strength"].default_value = BLOOM
    if JOB == "front":
        aim(YAW, PITCH, fit=True)
        if SIZE >= 900: bpy.ops.wm.save_as_mainfile(filepath=OUT[:-4]+".blend", compress=True)
        render(OUT, SIZE, SPP)
    else:
        for i in map(int, JOB.split(":")[1].split(",")): aim(VIEWS[i][1], VIEWS[i][2], fit=True); render("%s_%d.png" % (OUT, i), SIZE, SPP)
print("TRIS", WHICH, len(triangles()[0])//3)
