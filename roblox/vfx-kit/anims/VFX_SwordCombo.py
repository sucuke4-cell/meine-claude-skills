"""Tide Cutter combo (104 f). Contacts at 12 / 37 / 66 = 0.20 / 0.62 / 1.10 s, i.e. 0.42 and 0.90 s after the first,
the timing of VfxKit's SwordCombo effect: play the effect on the first "Hit" marker ("Vfx")."""
from _r15sword import K, STANCE_K, slash1_keys, slash2_keys, solve, timeline, toe


TURN = {44: -75, 49: -15, 53: 25, 60: 25, 63: 0, 66: 0, 69: 0, 77: 0, 90: 0}


def build():
    s1, s2 = slash1_keys(), slash2_keys()
    s2[2][1]["hand"] = (-0.3, 0.2, -1.85)  # chamber further out in front, clear of the head
    s2[3][1]["hand"] = (0.1, 0.1, -2.05)
    for keys in (s1, s2):  # settle every elbow inside its own slash, then splice
        for i, (_, k, _) in enumerate(keys):
            solve(k, prev=keys[i - 1][1] if i else None)
    keys = s1[:6]  # 0 stance, 4, 8 chamber, 10, 12 contact, 15 follow-through
    keys[5] = (15, keys[5][1], "cubic_out")
    keys += [
        (20, s1[6][1], "sine_inout"),
        (27, s2[1][1], "sine_inout"),
        (33, s2[2][1], "quad_in"),
        (35, s2[3][1], "linear"),
        (37, s2[4][1], "linear"),  # contact 2: backhand, high left -> low right
        (40, s2[5][1], "cubic_out"),
        (44, s2[6][1], "sine_inout"),
        # finisher: low coil behind the right hip, short telegraph, wide flat cut with a deep lunge
        (49, K((1.6, 0.1, -0.65), -4, -118, elbow=(0.9, -0.5, 0.4), hips=(-4, -50, 0), move=(0, -0.45, 0),
               chest=(-9, -17, 0), head=(6, 59, 0), free=((-0.7, 0.5, -1.4), (-0.5, -1, 0.25))), "sine_inout"),
        (53, K((1.4, 0.2, 0.15), 8, -150, elbow=(0.9, -0.5, 0.5), hips=(-3, -56, 0), move=(0, -0.5, 0.16),
               chest=(-8, -18, 0), head=(6, 66, 0), free=((-0.55, 0.55, -1.45), (-0.5, -1, 0.2))), "sine_inout"),
        (60, K((1.4, 0.22, 0.32), 8, -165, elbow=(0.9, -0.5, 0.5), hips=(-3, -60, 0), move=(0, -0.56, 0.22),
               chest=(-8, -21, 0), head=(6, 72, 0), free=((-0.5, 0.55, -1.45), (-0.5, -1, 0.2))), "quad_in"),
        (63, K((1.35, 0.15, -0.95), 4, -100, elbow=(0.7, -0.8, 0.4), hips=(-5, -30, 0), move=(0, -0.55, -0.1),
               chest=(-10, -4, 0), head=(6, 32, 0), free=((-0.85, 0.35, -1.1), (-0.5, -1, 0.2))), "linear"),
        (66, K((0.1, -0.2, -2.35), -3, 0, elbow=(0.1, -1, 0.5), hips=(-7, 8, 0), move=(0, -0.62, -0.42),
               chest=(-14, 22, 0), head=(6, -26, 0), rear_foot=toe(-20, -26),
               free=((-1.2, 0.3, -0.8), (-0.4, -1, 0.3))), "linear"),  # contact 3
        (69, K((-0.6, -0.35, -2.25), -4, 72, elbow=(0.6, -0.2, 0.4), hips=(-7, 18, 0), move=(0, -0.64, -0.46),
               chest=(-15, 32, 0), head=(6, -44, 0), rear_foot=toe(-16, -30),
               free=((-1.6, 0.1, -0.6), (-0.8, -0.8, 0.4))), "cubic_out"),
        (77, K((-0.57, -0.38, -2.22), -6, 70, elbow=(0.6, -0.2, 0.4), hips=(-7, 16, 0), move=(0, -0.62, -0.44),
               chest=(-15, 30, 0), head=(6, -41, 0), rear_foot=toe(-17, -29),
               free=((-1.6, 0.1, -0.65), (-0.8, -0.8, 0.4))), "sine_inout"),
        (90, K((0.3, -0.3, -1.85), 4, 30, hips=(-5, -10, 0), move=(0, -0.48, -0.18), chest=(-13, 14, 0),
               head=(7, -2, 0), rear_foot=toe(-36, -12), free=((-1.2, 0.35, -1.25), (-0.8, -0.9, 0.3))), "sine_inout"),
        (104, STANCE_K, "linear"),
    ]
    # keep the elbow on one side through the whole finisher wind-up (the search would flip it half-way)
    for f, k, _ in keys:
        if f in TURN:
            k["turn"] = TURN[f]
    a = timeline("VFX_SwordCombo", keys, priority="Action", style="snappy")
    a.marker(12, "Vfx", "SwordCombo")
    for f, n in ((12, 1), (37, 2), (66, 3)):
        a.marker(f, "Hit", str(n))
    return a
