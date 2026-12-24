"""Packed animation (src/VfxAnims/<Name>.luau = exactly what ships) -> part positions per frame for films and the recorder.
    python3 tools/preview/anim_figure.py <make-anim pack> IceSlam figure.json [umbrella length]
figure.json: {"n": frames, "parts": {name: size}, "f": [{part: [x,y,z, r00..r22]}], "tip": [[x,y,z]]}; feet on y = 0."""
import json, os, re, sys, types
pack, name, out = sys.argv[1:4]; L = float(sys.argv[4]) if len(sys.argv) > 4 else 3.1
HERE = os.path.dirname(os.path.abspath(__file__)); sys.modules["bpy"] = types.ModuleType("bpy"); sys.path.insert(0, os.path.join(pack, "kit"))
from mathutils import Matrix, Vector
import checks, rigs
src = open(os.path.join(HERE, "../../src/VfxAnims", name + ".luau")).read(); n = int(re.search(r"length = (\d+)", src)[1])
tr = {j: [list(map(float, k.split())) for k in t.split(",")] for j, t in re.findall(r'(\w+) = "([^"]+)"', src)}
rig = rigs.RIGS["R15"]; F, tip = [], []
def at(keys, f):
    i = max(j for j in range(len(keys)) if keys[j][0] <= f); a, b = keys[i], keys[min(i + 1, len(keys) - 1)]
    u = (f - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0
    q = rigs.angles(*a[1:4]).to_quaternion().slerp(rigs.angles(*b[1:4]).to_quaternion(), u)
    p = Vector(a[4:7]).lerp(Vector(b[4:7]), u) / 100 if len(a) > 4 else Vector((0, 0, 0))
    return Matrix.Translation(p) @ q.to_matrix().to_4x4()
for f in range(n + 1):
    fk = checks.forward_kinematics(rig, {j: at(k, f) for j, k in tr.items()})
    F.append({p: [round(v, 4) for v in (m[0][3], m[1][3] + 3, m[2][3], *m[0][:3], *m[1][:3], *m[2][:3])] for p, m in fk.items() if p != "HumanoidRootPart"})
    t = fk["RightHand"] @ Vector((0, -0.15, -L)); tip.append([round(t.x, 3), round(t.y + 3, 3), round(t.z, 3)])
json.dump({"n": n, "parts": {p: s for p, s in rig["parts"].items() if p != "HumanoidRootPart"}, "f": F, "tip": tip}, open(out, "w"), separators=(",", ":"))
print(f"{name}: {n + 1} frames, tip at hit frame 42: {tip[min(42, n)]}, lowest tip {min(t[1] for t in tip):.2f} at frame {min(range(n + 1), key=lambda i: tip[i][1])}")
