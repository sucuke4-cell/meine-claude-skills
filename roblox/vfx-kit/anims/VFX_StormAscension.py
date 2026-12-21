"""Storm Ascension (180 f = 3 s). VfxKit's Transformation starts on frame 0: wind-up 0-1.2 s, strike at 1.2 s = frame 72,
burst at 1.7 s = frame 102, aura from 2.0 s."""
from _vfx import F, timeline

FEET = dict(lead_foot={"x": -0.6, "z": 0.0, "yaw": 8}, rear_foot={"x": 0.6, "z": 0.0, "yaw": -8})
WIDE = dict(lead_foot={"x": -0.95, "z": 0.0, "yaw": 18}, rear_foot={"x": 0.95, "z": 0.0, "yaw": -18})


def P(right, left, hips, move, chest, head, feet=WIDE, relbow=(0.7, -1, 0.4), lelbow=(-0.7, -1, 0.4), ease="sine_inout"):
    return F(right, left, relbow=relbow, lelbow=lelbow, hips=hips, move=move, chest=chest, head=head, **feet)


def build():
    idle = P((1.55, -1.05, -0.2), (-1.55, -1.05, -0.2), (0, 0, 0), (0, -0.06, 0), (-2, 0, 0), (2, 0, 0), FEET,
             (0.5, -0.4, 1), (-0.5, -0.4, 1))
    # wind-up: sink down, fists drawn together in front of the chest, head bowed
    low = P((0.62, -0.75, -1.7), (-0.62, -0.75, -1.7), (-9, 0, 0), (0, -0.95, 0.12), (-15, 0, 0), (-14, 0, 0),
            relbow=(1, -0.4, 0), lelbow=(-1, -0.4, 0))
    lower = P((0.6, -1.0, -1.75), (-0.6, -1.0, -1.75), (-11, 0, 0), (0, -1.12, 0.14), (-18, 0, 0), (-18, 0, 0),
              relbow=(1, -0.4, 0), lelbow=(-1, -0.4, 0))
    # strike: the bolt stretches the body upright, arms thrown down and out, chest open, head back
    jolt = P((1.75, -0.55, 0.35), (-1.75, -0.55, 0.35), (6, 0, 0), (0, -0.08, -0.1), (16, 0, 0), (26, 0, 0),
             relbow=(0.8, -0.2, 1), lelbow=(-0.8, -0.2, 1))
    held = P((1.7, -0.65, 0.3), (-1.7, -0.65, 0.3), (4, 0, 0), (0, -0.22, -0.08), (12, 0, 0), (22, 0, 0),
             relbow=(0.8, -0.2, 1), lelbow=(-0.8, -0.2, 1))
    coil = P((1.05, -0.35, -1.45), (-1.05, -0.35, -1.45), (-8, 0, 0), (0, -0.6, 0.06), (-14, 0, 0), (4, 0, 0),
             relbow=(1, -0.6, 0.3), lelbow=(-1, -0.6, 0.3))
    # burst: arms flung wide, palms up, chest out
    burst = P((2.35, 0.75, -0.35), (-2.35, 0.75, -0.35), (4, 0, 0), (0, -0.2, -0.06), (12, 0, 0), (18, 0, 0),
              relbow=(0.3, -1, 0.5), lelbow=(-0.3, -1, 0.5))
    burst2 = P((2.3, 0.55, -0.45), (-2.3, 0.55, -0.45), (2, 0, 0), (0, -0.28, -0.03), (8, 0, 0), (12, 0, 0),
               relbow=(0.3, -1, 0.5), lelbow=(-0.3, -1, 0.5))
    keys = [
        (0, idle, "sine_inout"),
        (11, P((1.35, -0.75, -1.15), (-1.35, -0.75, -1.15), (-5, 0, 0), (0, -0.5, 0.06), (-8, 0, 0), (-4, 0, 0),
               relbow=(1, -0.5, 0.4), lelbow=(-1, -0.5, 0.4)), "sine_inout"),
        (22, low, "sine_inout"),
        (68, lower, "quad_in"),
        (70, P((1.5, -0.75, -1.0), (-1.5, -0.75, -1.0), (-3, 0, 0), (0, -0.6, 0.02), (-3, 0, 0), (4, 0, 0),
               relbow=(1, -0.4, 0.5), lelbow=(-1, -0.4, 0.5)), "linear"),
        (72, jolt, "cubic_out"),
        (90, held, "sine_inout"),
        (98, coil, "quad_in"),
        (102, burst, "cubic_out"),
        (128, burst2, "sine_inout"),
        (152, P((1.7, -0.7, -0.35), (-1.7, -0.7, -0.35), (0, 0, 0), (0, -0.24, 0), (0, 0, 0), (4, 0, 0),
                relbow=(0.6, -0.5, 1), lelbow=(-0.6, -0.5, 1)), "sine_inout"),
        (180, idle, "linear"),
    ]
    a = timeline("VFX_StormAscension", keys, slides=True)
    a.marker(0, "Vfx", "Transformation").marker(72, "Hit", "strike").marker(102, "Hit", "burst")
    return a
