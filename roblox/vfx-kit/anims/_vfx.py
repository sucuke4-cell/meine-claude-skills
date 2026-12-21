"""Shared recipe for the VfxKit animations (our own poses; kit + method by fwjelaa, CC BY 4.0).
Every frame is solved with IK from blended key parameters, so planted feet never slide."""
from mathutils import Vector

import animkit as ak
from _r15 import STANCE as FIST, fighter, fk, reach
from _r15sword import _lerp, _catmull, EASE


def F(right, left, relbow=(0.6, -1, 0.3), lelbow=(-0.6, -1, 0.3), **over):
    """Key: right / left wrist in character space (studs), elbow directions, stance overrides."""
    k = dict(FIST)
    k.update(over)
    k.update(right=tuple(right), left=tuple(left), relbow=tuple(relbow), lelbow=tuple(lelbow))
    return k


def solve(k):
    pose = fighter(k)
    reach(pose, "Right", Vector(k["right"]), elbow=k["relbow"], hand=k.get("rear_hand"))
    reach(pose, "Left", Vector(k["left"]), elbow=k["lelbow"], hand=k.get("lead_hand"))
    return pose


def sample(keys, f):
    f = max(keys[0][0], min(keys[-1][0], f))
    i = max(j for j in range(len(keys) - 1) if keys[j][0] <= f)
    (f0, k0, ease), (f1, k1, _) = keys[i], keys[i + 1]
    u = EASE[ease]((f - f0) / (f1 - f0))
    k = _lerp(k0, k1, u)
    for side in ("right", "left"):
        p = [keys[max(0, i - 1)][1][side], k0[side], k1[side], keys[min(len(keys) - 1, i + 2)][1][side]]
        k[side] = _catmull(*p, u) if ease != "linear" else _lerp(k0[side], k1[side], u)
    return k


def timeline(name, keys, **anim):
    length = keys[-1][0]
    a = ak.Anim(name, rig="R15", length=length, priority="Action", style="snappy", **anim)
    for f in range(length + 1):
        a.full(f, solve(sample(keys, f)), "linear")
    return a
