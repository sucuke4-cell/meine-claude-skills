"""Frost Uppercut (84 f). VfxKit's FrostSpecial starts on frame 0: charge 0-0.55 s, release at 0.55 s = frame 33."""
from _r15 import fk, fighter, STANCE
from _r15sword import toe
from _vfx import F, timeline
from _r15 import joint_pos

_P = fighter()
R0, L0 = tuple(joint_pos(_P, "RightHand")), tuple(joint_pos(_P, "LeftHand"))
REAR = toe(-50, 0)


def build():
    keys = [
        (0, F(R0, L0, rear_foot=REAR), "sine_inout"),
        # coil: sink on both knees, turn right, fist drawn low behind the hip, left guards
        (6, F((1.6, -0.1, -0.75), (-0.6, 0.45, -1.95), relbow=(0.9, -0.5, 0.8), hips=(-7, -42, 0), move=(0, -0.55, 0.05),
              chest=(-16, -5, 0), head=(12, 40, 0), rear_foot=REAR), "sine_inout"),
        (12, F((1.45, -0.95, 0.35), (-0.35, 0.1, -2.1), relbow=(0.9, 0.1, 1), lelbow=(-0.7, -1, 0.1), hips=(-10, -52, 0), move=(0, -0.8, 0.12),
               chest=(-22, -14, 0), head=(16, 58, 0), rear_foot=REAR), "sine_inout"),
        (28, F((1.45, -1.1, 0.5), (-0.35, -0.05, -2.1), relbow=(0.9, 0.1, 1), lelbow=(-0.7, -1, 0.1), hips=(-12, -58, 0), move=(0, -0.95, 0.16),
               chest=(-25, -18, 0), head=(18, 66, 0), rear_foot=REAR), "quad_in"),
        (31, F((0.95, -0.35, -1.15), (-1.5, 0.0, -1.35), relbow=(0.4, -0.8, 0.7), hips=(-6, -22, 0), move=(0, -0.55, -0.12),
               chest=(-10, 4, 0), head=(10, 20, 0), rear_foot=toe(-36, -14)), "linear"),
        # release: legs drive up, hips and chest open left, fist straight up over the head
        (33, F((0.6, 1.95, -1.05), (-1.3, -0.35, -0.3), relbow=(0.5, -0.6, -0.8), hips=(2, -4, 0), move=(0, -0.12, -0.18),
               chest=(4, 24, 0), head=(14, -14, 0), rear_foot=toe(-22, -30)), "linear"),
        (36, F((0.55, 2.3, -0.45), (-1.4, -0.6, 0.1), relbow=(0.7, -0.5, -0.6), hips=(5, 0, 0), move=(0, -0.06, -0.2),
               chest=(10, 32, 0), head=(20, -24, 0), rear_foot=toe(-18, -34)), "cubic_out"),
        (52, F((0.58, 2.26, -0.5), (-1.38, -0.58, 0.05), relbow=(0.7, -0.5, -0.6), hips=(4, -1, 0), move=(0, -0.08, -0.19),
               chest=(9, 30, 0), head=(18, -22, 0), rear_foot=toe(-19, -32)), "sine_inout"),
        (66, F((1.25, 0.75, -1.5), (-1.15, 0.35, -1.45), hips=(-3, -16, 0), move=(0, -0.42, -0.14),
               chest=(-8, 8, 0), head=(8, 8, 0), rear_foot=toe(-38, -10)), "sine_inout"),
        (84, F(R0, L0, rear_foot=REAR), "linear"),
    ]
    a = timeline("VFX_FrostUppercut", keys)
    a.marker(0, "Vfx", "FrostSpecial").marker(33, "Hit", "uppercut")
    return a
