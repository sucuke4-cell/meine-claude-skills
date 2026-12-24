"""Ice Slam (138 f = 2.3 s): crouch, jump, swing the closed umbrella over the head, slam with both hands on one knee, rise.
VfxKit's IceSlam starts on frame 0: drops freeze 0-0.7 s, hit at 0.70 s = frame 42, crystals break from 1.95 s = frame 117.
The body is solved with the feet on the ground; HEIGHT lifts the whole figure (only the LowerTorso moves, the character's
root stays where it is, so nothing changes for physics or the server)."""
import math

from mathutils import Matrix, Vector

import animkit as ak
from _r15 import _pivot, fighter, fk, reach
from _r15sword import EASE, _catmull, _lerp, aim, direction

HIT = 42
UP, TOP, FALL = 12, 27, 33  # leaves the ground, highest point, starts to fall
JUMP = 5.0  # studs


def height(f):
    if f <= UP or f >= HIT:
        return 0.0
    if f <= TOP:
        return JUMP * math.sin(math.pi / 2 * (f - UP) / (TOP - UP))
    if f <= FALL:
        return JUMP
    return JUMP * (1 - ((f - FALL) / (HIT - FALL)) ** 2)


def foot(x, z, yaw=0, pitch=0, lift=0.0):  # x, z = front edge of the foot, so the heel can lift without sliding
    return {"x": x, "z": z, "yaw": yaw, "pitch": pitch, "lift": lift, "anchor": "toe"}


def P(hand, blade, hips, move, chest, head, right, left, free=(-1.5, -1.0, -0.3), both=0.0, elbow=(0.8, -0.6, 0.5),
      lelbow=(-0.8, -0.6, 0.5)):
    """hand = right wrist (studs), blade = (pitch, yaw) of the umbrella, both = 1: left fist beside the right one on the handle."""
    return dict(hand=hand, pitch=blade[0], yaw=blade[1], hips=hips, move=move, chest=chest, head=head, rear_foot=right,
                lead_foot=left, free=free, both=both, elbow=elbow, lelbow=lelbow)


def solve(k, h=0.0):
    pose = fighter({**k, "lead_fist": ((-0.8, 0.5, -1), (-0.3, -1, 0)), "rear_fist": ((0.8, 0.5, -1), (0.3, -1, 0)),
                    "lead_hand": (0, 0, 0), "rear_hand": (0, 0, 0)})
    blade = direction(k["pitch"], k["yaw"])
    reach(pose, "Right", Vector(k["hand"]), elbow=k["elbow"])
    aim(pose, blade)
    wrist = _pivot(fk(pose), "RightHand").to_translation()
    grip = wrist + Vector((-1.02, 0, 0))
    reach(pose, "Left", Vector(k["free"]).lerp(grip, k["both"]), elbow=k["lelbow"])
    t = list(pose["LowerTorso"])
    t[4] += h
    pose["LowerTorso"] = tuple(t)
    return pose


REST = P((1.6, -0.9, -0.5), (-24, -6), (0, 0, 0), (0, -0.08, 0), (-2, 0, 0), (2, 0, 0), foot(0.6, -0.5, -8), foot(-0.6, -0.5, 8),
         free=(-1.6, -0.95, -0.3))
KNEEL_R, KNEEL_L = foot(0.75, 0.75, -10, -48), foot(-0.65, -1.35, 8)
SLAM = dict(right=KNEEL_R, left=KNEEL_L, both=1.0, elbow=(1, -0.5, 0.2), lelbow=(-1, -0.5, 0.2))


def build():
    keys = [
        (0, REST, "sine_inout"),
        # crouch: weight down, both arms swing back
        (7, P((1.75, -1.15, 0.5), (-34, -14), (-14, -6, 0), (0, -0.8, 0.26), (-20, -4, 0), (24, 8, 0),
              foot(0.6, -0.5, -8), foot(-0.6, -0.5, 8), free=(-1.75, -1.1, 0.35), elbow=(0.6, -0.3, 0.8), lelbow=(-0.6, -0.3, 0.8)), "sine_inout"),
        # take-off: everything stretches, arms swing through the front
        (UP, P((1.6, 0.05, -1.05), (20, 0), (0, -4, 0), (0, 0.12, -0.1), (2, -2, 0), (12, 4, 0),
               foot(0.6, -0.5, -8, -46), foot(-0.6, -0.5, 8, -46), free=(-1.6, 0.05, -1.05), lelbow=(-0.7, -0.5, 0.7)), "linear"),
        # rising: left knee up, umbrella goes up beside the head, left arm leads
        (20, P((1.55, 1.9, -0.55), (78, 0), (4, -14, 0), (0, 0, 0), (6, -8, 0), (4, 18, 0),
               foot(0.5, 0.25, -6, -50, 0.35), foot(-0.55, -0.95, 6, -22, 1.05), free=(-1.5, 1.0, -1.15), elbow=(1, 0, -0.5),
               lelbow=(-1, -0.4, 0)), "sine_inout"),
        # highest point: bow, umbrella far back, legs folded behind, eyes on the target
        (TOP, P((1.6, 1.85, 0.1), (118, 0), (12, -20, 0), (0, 0, 0), (13, -12, 0), (-22, 28, 0),
                foot(0.5, 0.6, -6, -62, 0.9), foot(-0.5, 0.15, 6, -48, 0.75), free=(-1.2, 0.7, -1.35), elbow=(1, 0.2, -0.4),
                lelbow=(-1, -0.5, 0)), "sine_inout"),
        (34, P((1.6, 1.75, 0.3), (136, 0), (15, -24, 0), (0, 0, 0), (17, -14, 0), (-28, 34, 0),
               foot(0.5, 0.75, -6, -66, 1.0), foot(-0.5, 0.35, 6, -54, 0.9), free=(-1.15, 0.65, -1.4), elbow=(1, 0.2, -0.4),
               lelbow=(-1, -0.5, 0)), "quad_in"),
        # down: hips first, then chest, then the umbrella
        (39, P((1.15, 1.2, -1.5), (48, 4), (-6, -4, 0), (0, -0.2, 0), (-8, 0, 0), (-8, 6, 0),
               foot(0.6, 0.6, -8, -40, 0.35), foot(-0.6, -0.95, 8, -8, 0.3), free=(-1.0, 0.5, -1.55), elbow=(1, -0.2, 0),
               lelbow=(-1, -0.5, 0)), "linear"),
        (HIT, P((0.55, -0.85, -2.0), (-43, 6), (-8, 0, 0), (0, -1.14, -0.25), (-18, 0, 0), (2, 0, 0), **SLAM), "cubic_out"),
        (47, P((0.55, -1.0, -2.0), (-39, 6), (-10, 0, 0), (0, -1.3, -0.28), (-22, 0, 0), (0, 0, 0), **SLAM), "sine_inout"),
        (60, P((0.55, -0.95, -1.98), (-40, 6), (-8, 0, 0), (0, -1.24, -0.26), (-18, 0, 0), (8, 0, 0), **SLAM), "sine_inout"),
        (96, P((0.55, -0.93, -1.98), (-41, 6), (-7, 0, 0), (0, -1.2, -0.26), (-16, 0, 0), (15, 0, 0), **SLAM), "sine_inout"),
        # rise: push up on the umbrella, right foot steps in, left foot follows
        (104, P((0.62, -0.72, -2.0), (-46, 5), (-8, 0, 0), (0, -0.9, -0.42), (-15, 0, 0), (14, 0, 0),
                foot(0.7, 0.2, -10, -30, 0.3), KNEEL_L, free=(-1.2, -0.6, -1.5), both=1.0, elbow=(1, -0.5, 0.2), lelbow=(-1, -0.5, 0.2)), "sine_inout"),
        (113, P((1.2, -0.45, -1.6), (-46, -4), (-3, -4, 0), (0, -0.36, -0.42), (-6, -4, 0), (8, 8, 0),
                foot(0.65, -0.55, -10, 0, 0.0), KNEEL_L, free=(-1.6, -0.6, -1.1)), "sine_inout"),
        (121, P((1.75, -0.6, -0.95), (-14, -34), (0, -4, 0), (0, -0.16, -0.3), (2, -6, 0), (4, 8, 0),
                foot(0.65, -0.55, -10), foot(-0.62, -0.95, 8, -10, 0.25), free=(-1.65, -0.85, -0.6)), "sine_inout"),
        (129, P((1.65, -0.85, -0.6), (-26, -12), (0, 0, 0), (0, -0.14, -0.08), (-1, 0, 0), (3, 2, 0),
                foot(0.65, -0.55, -10), foot(-0.6, -0.55, 8), free=(-1.6, -0.95, -0.35)), "sine_inout"),
        (138, dict(REST, rear_foot=foot(0.65, -0.55, -10), lead_foot=foot(-0.6, -0.55, 8)), "linear"),
    ]
    a = ak.Anim("VFX_IceSlam", rig="R15", props=("Sword",), length=keys[-1][0], priority="Action", style="weighty")
    for f in range(keys[-1][0] + 1):
        i = min(max(j for j in range(len(keys)) if keys[j][0] <= f), len(keys) - 2)
        (f0, k0, ease), (f1, k1, _) = keys[i], keys[i + 1]
        u = EASE[ease]((f - f0) / (f1 - f0))
        k = _lerp(k0, k1, u)
        if ease == "sine_inout":  # hand on a curve through its keys
            k["hand"] = _catmull(*(keys[min(max(j, 0), len(keys) - 1)][1]["hand"] for j in (i - 1, i, i + 1, i + 2)), u)
        a.full(f, solve(k, height(f)), "linear")
    return a.marker(0, "Vfx", "IceSlam").marker(HIT, "Hit", "slam")
