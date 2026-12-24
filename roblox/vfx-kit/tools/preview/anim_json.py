"""Solve a character animation (anims/VFX_*.py) without Blender, run the kit's checks and write what the packer and films need.
    python3 tools/preview/anim_json.py <copy of the make-anim pack> VFX_IceSlam <out folder>     (pip install mathutils)
Writes <out>/<Name>.json for tools/pack_anims.js. The kit's `bpy` is only needed to draw in Blender, so an empty stand-in is used."""
import json, os, sys, types
pack, name, out = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.modules["bpy"] = types.ModuleType("bpy")
sys.path[:0] = [os.path.join(HERE, "../../anims"), os.path.join(pack, "kit"), os.path.join(pack, "anims")]
import importlib
import animkit as ak, checks, rigs
a = importlib.import_module(name).build(); rig = a.rig
poses = [{j: v for f, j, v, _ in a.keys if f == n} for n in range(a.length + 1)]
T = [ak.pose_transforms(p, rig) for p in poses]
data = {"rig": "R15", "props": list(a.props), "fps": 60, "length": a.length, "loop": a.loop, "slides": a.slides, "priority": a.priority,
        "parents": {p1: p0 for _, p0, p1, _, _ in rig["joints"]},
        "markers": [[f, n, v] for f, n, v in a.markers],
        "keyframes": [{"time": f / 60, "markers": [[n, v] for g, n, v in a.markers if g == f],
                       "poses": {j: {"cf": rigs.cf_components(m), "style": "Linear"} for j, m in t.items()}} for f, t in enumerate(T)]}
os.makedirs(out, exist_ok=True); json.dump(data, open(os.path.join(out, name + ".json"), "w"))
issues = checks.run(None, data, T); print("CHECKS:", "all clear" if not issues else "", *issues, sep="\n  ")
low = min((min(c.y for c in checks._corners(checks.forward_kinematics(rig, t)[p], rig["parts"][p])) + 3, p, f) for f, t in enumerate(T) for p in rig["parts"] if p not in ("Handle", "HumanoidRootPart"))
print("  lowest point of any body part: %.2f studs (%s, frame %d)" % low)
