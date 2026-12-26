"""python render.py ITEM.blend OUT_FOLDER view[,view] [samples] : side, front, back, top, low, hero"""
import os, sys, bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit"))
from weapon_kit import studio, shoot
from mathutils import Vector
import numpy as np
blend, out, views = sys.argv[1:4]; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 24
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend)); P = np.array([o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]); mid = (P.min(0) + P.max(0)) / 2; L = np.ptp(P[:, 1])
V = {"side": ((1, 0, .06), 2.15), "left": ((-1, 0, .06), 2.15), "front": ((.55, 1, .25), 1.7), "back": ((.8, -1, .35), 1.9), "top": ((.15, 0, 1), 2.1), "low": ((.8, .5, -.6), 2.0), "hero": ((1, .62, .32), 1.95)}
cam = studio((1200, 640), spp); os.makedirs(out, exist_ok=True)
for v in views.split(","): d, k = V[v]; shoot(cam, os.path.abspath(f"{out}/{v}.png"), d, mid, L * k)
