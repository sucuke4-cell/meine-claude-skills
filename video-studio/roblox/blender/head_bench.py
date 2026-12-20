"""Head test bench: build ONE snout head alone and render 3/4, front and profile close-ups (fast iteration).

Run:  python head_bench.py OUT_DIR wolf     (pip bpy)   |   blender -b -P head_bench.py -- OUT_DIR wolf
Heads are built in local units (head length about 3), nose towards -Y, then can be scaled/moved into a creature
with K.transform(). Every builder returns {"Body": [...], "Gear": [...]} like frost_pack builders.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shard_kit as K
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(argv[0] if argv else "head_bench")
WHICH = argv[1] if len(argv) > 1 else "wolf"
AS_LIBRARY = False   # werewolf.py etc. set this before importing, to use the head builders only


def wolf_head(fur="#5E6E93", fur2="#8C9BBD", mask="#E6ECF5", eye_hex="#FFB020", snarl=1.0, prefix="wh", calm=False,
              inner_ear="#3A3346", mark_hex=None, ears_up=False, eye_style="pupil", muzzle_k=1.0, soft=False,
              face_hex=None, ear_size=1.0, eye_area_hex="#0B0B10", eye_area=1.45):
    """Werewolf / dire wolf head: cranium, cheekbones, stop, overhanging brow, boxy muzzle, nose block,
    separate open jaw, curled upper lip with gums, fangs, snout wrinkles, angry forward eyes, ears laid back."""
    m_fur = K.mat(prefix + "_fur", fur); m_fur2 = K.mat(prefix + "_fur2", fur2); m_mask = K.mat(prefix + "_mask", mask)
    m_dark = K.mat(prefix + "_dark", "#0E0F16"); m_nose = K.mat(prefix + "_nose", "#1A1B24", rough=0.35)
    m_gum = K.mat(prefix + "_gum", "#B4475A", rough=0.5); m_tooth = K.mat(prefix + "_tooth", "#F1ECDF", rough=0.4)
    m_mouth = K.mat(prefix + "_mouth", "#3A1820"); m_eye = K.mat(prefix + "_eye", eye_hex, emit=3)
    m_inner = K.mat(prefix + "_earin", inner_ear)
    body, gear = [], []
    # ---- upper head: cranium -> cheekbones -> brow/stop -> muzzle -> nose (7 points per right half)
    S = [
        (0.35, [(0, 0.95), (0.5, 0.85), (0.78, 0.42), (0.78, -0.1), (0.6, -0.45), (0.3, -0.6), (0, -0.62)]),
        (0.0, [(0, 1.12), (0.6, 1.0), (0.95, 0.52), (1.0, 0.0), (0.82, -0.42), (0.42, -0.6), (0, -0.62)]),
        (-0.55, [(0, 1.12), (0.62, 1.02), (1.02, 0.56), (1.12, 0.0), (0.9, -0.38), (0.45, -0.5), (0, -0.52)]),   # cheekbones
        (-0.95, [(0, 1.02), (0.5, 1.02), (0.88, 0.64), (0.9, 0.05), (0.7, -0.34), (0.38, -0.44), (0, -0.46)]),   # brow ridge
        (-1.15, [(0, 0.8), (0.4, 0.8), (0.62, 0.5), (0.64, 0.02), (0.56, -0.3), (0.32, -0.4), (0, -0.42)]),     # STOP (step down)
        (-1.35, [(0, 0.6), (0.3, 0.58), (0.5, 0.38), (0.54, 0.0), (0.5, -0.28), (0.3, -0.37), (0, -0.39)]),
        (-1.9, [(0, 0.55), (0.27, 0.53), (0.44, 0.33), (0.47, -0.02), (0.44, -0.27), (0.27, -0.34), (0, -0.35)]),  # boxy muzzle
        (-2.45, [(0, 0.48), (0.22, 0.47), (0.37, 0.29), (0.4, -0.03), (0.37, -0.25), (0.22, -0.31), (0, -0.32)]),
        (-2.85, [(0, 0.42), (0.18, 0.41), (0.3, 0.25), (0.33, -0.03), (0.31, -0.22), (0.18, -0.28), (0, -0.29)]),
        (-3.0, [(0, 0.33), (0.13, 0.32), (0.22, 0.2), (0.25, -0.03), (0.22, -0.18), (0.13, -0.23), (0, -0.24)]),
    ]
    head = K.loft_profile(S, prefix + "_head", m_fur)
    K.smooth(head, subdiv=1, angle=38)
    body.append(head)
    # ---- lower jaw (separate mass), opened by `snarl`
    J = [
        (-0.4, [(0, -0.5), (0.62, -0.5), (0.7, -0.72), (0.4, -0.95), (0, -0.98)]),
        (-1.3, [(0, -0.42), (0.5, -0.42), (0.55, -0.62), (0.32, -0.82), (0, -0.85)]),
        (-2.3, [(0, -0.38), (0.4, -0.38), (0.43, -0.54), (0.26, -0.7), (0, -0.72)]),
        (-2.8, [(0, -0.36), (0.3, -0.36), (0.32, -0.5), (0.2, -0.62), (0, -0.64)]),
    ]
    J = [
        (-0.4, [(0, -0.48), (0.6, -0.48), (0.66, -0.7), (0.38, -0.92), (0, -0.95)]),
        (-1.3, [(0, -0.4), (0.46, -0.4), (0.5, -0.6), (0.3, -0.78), (0, -0.8)]),
        (-2.3, [(0, -0.36), (0.34, -0.36), (0.37, -0.5), (0.22, -0.64), (0, -0.66)]),
        (-2.75, [(0, -0.34), (0.26, -0.34), (0.28, -0.46), (0.17, -0.56), (0, -0.58)]),
    ]
    jaw = K.loft_profile(J, prefix + "_jaw", m_mask)
    K.smooth(jaw, subdiv=1, angle=38)
    if calm:
        snarl = 0.0
    JAW_ROT = (20 * snarl, 0, 0); JAW_PIVOT = (0, -0.3, -0.48)   # +X rotation moves the front DOWN = opens the mouth
    K.transform(jaw, rot=JAW_ROT, pivot=JAW_PIVOT)
    if calm:   # closed mouth: tuck the jaw up under the muzzle (otherwise it hangs out like a double chin)
        K.transform(jaw, loc=(0, 0, 0.1), scale=0.86, pivot=(0, -1.5, -0.55))
    body.append(jaw)
    # mouth: dark throat at the back, tongue lying in the jaw, gum strips on the jaw edge (all turn with the jaw)
    throat = K.loft_profile([(-0.55, [(0, -0.3), (0.5, -0.32), (0.5, -0.55), (0, -0.6)]),
                             (-0.75, [(0, -0.3), (0.48, -0.32), (0.48, -0.55), (0, -0.6)])], prefix + "_throat", m_dark)
    if not calm:
        body.append(throat)
    tongue = K.loft_profile([(-0.7, [(0, -0.38), (0.26, -0.4), (0.3, -0.48), (0, -0.5)]),
                             (-1.8, [(0, -0.36), (0.22, -0.38), (0.25, -0.46), (0, -0.48)]),
                             (-2.4, [(0, -0.37), (0.14, -0.39), (0.15, -0.44), (0, -0.46)])], prefix + "_tongue", m_gum)
    K.smooth(tongue, subdiv=1, angle=70)
    K.transform(tongue, rot=JAW_ROT, pivot=JAW_PIVOT)
    if not calm:
        body.append(tongue)
    floor = K.loft_profile([(-0.6, [(0, -0.4), (0.5, -0.42), (0.5, -0.52), (0, -0.54)]),
                            (-1.8, [(0, -0.37), (0.4, -0.38), (0.4, -0.48), (0, -0.5)]),
                            (-2.85, [(0, -0.36), (0.24, -0.36), (0.24, -0.44), (0, -0.46)])], prefix + "_floor", m_mouth)
    K.transform(floor, rot=JAW_ROT, pivot=JAW_PIVOT)
    if not calm:
        body.append(floor)
    # cheeks (masseter) bridging the upper head and the jaw hinge, so the jaw does not float
    for s in (1, -1):
        ck = K.ico((0.62 * s, -0.7, -0.42 if calm else -0.5), 0.5 if not calm else 0.38, prefix + "_cheek", m_fur, subdiv=2,
                   scale=(0.55, 1.15, 0.75))
        K.smooth(ck, angle=60)
        body.append(ck)
        if soft:
            gear.append(K.soft_fur(ck, 60, 0.3, [m_fur, m_fur2], seed=9 + (s > 0), out=0.45, down=0.5, along=(0, 1.0, 0), aspect=2.0,
                                   region=lambda p, n: 1.0 if abs(p.x) > 0.55 else 0.0, name=prefix + "_cheekruff", curl=0.35))
        else:
            gear.append(K.crystal_fur(ck, 40, 0.24, [m_fur, m_fur2], seed=9 + (s > 0), out=0.7, down=0.5, along=(0, 1.0, 0), aspect=1.8,
                                      region=lambda p, n: 1.0 if abs(p.x) > 0.6 else 0.0, name=prefix + "_cheekruff"))
    for s in (1, -1):
        jg = K.tube([(0.5 * s, -0.9, -0.38), (0.42 * s, -1.7, -0.36), (0.34 * s, -2.3, -0.35), (0.22 * s, -2.72, -0.34), (0, -2.8, -0.34)],
                    [0.06] * 5, prefix + "_jawgum", m_gum, sides=5)
        jl = K.tube([(0.55 * s, -0.9, -0.42), (0.46 * s, -1.7, -0.4), (0.37 * s, -2.3, -0.39), (0.25 * s, -2.74, -0.38), (0, -2.83, -0.38)],
                    [0.035] * 5, prefix + "_jawlip", m_dark, sides=4)
        for t in (jg, jl):
            K.transform(t, rot=JAW_ROT, pivot=JAW_PIVOT)
            if not calm:
                body.append(t)
    # ---- nose block on the front-top of the muzzle + nostrils + centre groove
    nose = K.loft_profile([(-2.8, [(0, 0.47), (0.15, 0.46), (0.22, 0.33), (0.17, 0.18), (0, 0.15)]),
                           (-3.02, [(0, 0.42), (0.15, 0.41), (0.21, 0.3), (0.15, 0.17), (0, 0.15)]),
                           (-3.09, [(0, 0.36), (0.1, 0.35), (0.14, 0.28), (0.1, 0.2), (0, 0.19)])], prefix + "_nose", m_nose)
    K.smooth(nose, subdiv=1, angle=60)
    if soft or calm:
        K.transform(nose, scale=0.72, pivot=(0, -2.95, 0.32))
    body.append(nose)
    for s in (1, -1):
        body.append(K.ico((0.085 * s, -3.09, 0.26), 0.045, prefix + "_nostril", m_dark, subdiv=1, scale=(1.4, 0.5, 0.8)))
    # ---- eyes: forward-facing, at the stop, under the brow ridge; angry tilt; heavy upper lid
    for s in (1, -1):
        if eye_style == "white":
            # design-sheet eyes: dark almond eye area, pure white glowing almond eye (no pupil), angry slant
            m_white = K.mat(prefix + "_eyewhite", eye_hex, emit=4.5 if eye_hex.upper() == "#FFFFFF" else 3.0)
            m_area = K.mat(prefix + "_eyearea", eye_area_hex)
            loc, n = K.on_surface(head, (0.52 * s, -1.1, 0.55))
            n = (n + Vector((0.05 * s, -0.9, 0.1))).normalized()
            nn, up, side = K._eye_basis(n); side = side * s
            t = math.radians(20)
            def P(u, v, sc=1.0):
                uu = u * math.cos(t) - v * math.sin(t); vv = u * math.sin(t) + v * math.cos(t)
                return loc + side * uu * 0.24 * sc + up * vv * 0.1 * sc
            ea = eye_area
            area = [P(-1.35, 0.0, ea), P(-0.5, 0.75, ea), P(0.6, 0.7, ea), P(1.5, 0.25, ea), P(1.0, -0.6, ea), P(-0.3, -0.7, ea)]
            gear.append(K.decal(head, area, prefix + "_eyearea", m_area, lift=0.03))
            gear += K.almond_eye(loc + n * 0.035, n, 0.23, 0.055, 18, prefix + "_eye", m_white, m_area, pupil=None,
                                 side_sign=s, depth=0.02, socket_scale=1.35)
            # light 'eyebrow' spot above each eye (classic wolf marking, also on the sheet)
            m_spot = K.mat(prefix + "_spot", face_hex or "#6A6A75")
            gear.append(K.decal(head, [P(-0.9, 1.6), P(-0.2, 2.5), P(0.7, 2.4), P(1.1, 1.7), P(0.2, 1.4)], prefix + "_browspot", m_spot,
                                lift=0.025))
        else:
            gear += K.eye_detail(head, (0.5 * s, -1.08, 0.55), 0.22 if calm else 0.2, 0.1, 8 if calm else 22, prefix + "_eye", m_eye,
                                 m_dark, m_dark, socket=None, side_sign=s, lid=m_fur, lid_cover=0.55 if calm else 0.45,
                                 out_dir=(0.1 * s, -0.9, 0.05))
        # brow ridge: a raised fur bar that presses down towards the nose (angry)
        if calm:   # soft brow arching UP over the eye (gentle), no angry press
            body.append(K.surface_line(head, [(0.22 * s, -1.15, 0.8), (0.45 * s, -1.08, 0.9), (0.72 * s, -0.9, 0.86)],
                                       0.05, prefix + "_brow", m_fur, lift=0.03, sides=5))
        else:
            body.append(K.surface_line(head, [(0.12 * s, -1.2, 0.76), (0.4 * s, -1.05, 0.86), (0.7 * s, -0.9, 0.82), (0.86 * s, -0.75, 0.64)],
                                       0.075, prefix + "_brow", m_fur, lift=0.035, sides=5))
        if mark_hex:
            m_mark = K.mat(prefix + "_mark", mark_hex, emit=2.5)
            gear.append(K.blade_mark(head, (0.62 * s, -1.05, 0.62), (0.55 * s, -0.1, 0.95), 0.16, prefix + "_mark", m_mark, curve=0.1))
            gear.append(K.blade_mark(head, (0.66 * s, -1.0, 0.3), (0.75 * s, -0.2, 0.05), 0.12, prefix + "_mark", m_mark, curve=-0.06))
            gear.append(K.blade_mark(head, (0.12 * s, -1.3, 0.72), (0.28 * s, -2.0, 0.52), 0.07, prefix + "_mark", m_mark))
    # ---- snarl: upper lip curling up at the fangs, gum strip above the teeth, wrinkles on the snout
    lower = []
    for s in ((1, -1) if not calm else ()):
        lip = [(0.62 * s, -0.55, -0.32), (0.52 * s, -1.4, -0.26), (0.46 * s, -2.0, -0.2 + 0.06 * snarl), (0.4 * s, -2.45, -0.14 + 0.08 * snarl),
               (0.31 * s, -2.85, -0.2), (0.12 * s, -3.0, -0.23)]
        gear.append(K.surface_line(head, lip, 0.035, prefix + "_lip", m_dark, lift=0.02, sides=4))
        gear.append(K.decal(head, [(0.5 * s, -1.6, -0.27), (0.46 * s, -2.05, -0.18 + 0.05 * snarl), (0.4 * s, -2.5, -0.13 + 0.06 * snarl),
                                   (0.32 * s, -2.85, -0.22), (0.35 * s, -2.6, -0.3), (0.45 * s, -2.0, -0.32)],
                            prefix + "_gum", m_gum, lift=0.03))
        for k in range(3):
            y = -1.5 - k * 0.2
            gear.append(K.surface_line(head, [(0.06 * s, y, 0.57), (0.25 * s, y - 0.05, 0.53), (0.42 * s, y - 0.12, 0.36)],
                                       0.02, prefix + "_wrinkle", m_dark, lift=0.015, sides=3))
        # upper teeth hang from the gum line: big fang, incisors, premolars
        gear.append(K.horn((0.33 * s, -2.55, -0.24), (0.06 * s, -0.12, -1), 0.55, 0.075, prefix + "_fang", m_tooth, bend=(8, 0, 0), steps=3, sides=5))
        for k in range(3):
            gear.append(K.spike((0.05 * s + k * 0.07 * s, -2.98 + k * 0.04, -0.24), (0, -0.1, -1), 0.13, 0.03, prefix + "_inc", m_tooth, sides=4))
        for k in range(4):
            y = -2.25 + k * 0.33
            gear.append(K.spike(((0.37 + 0.03 * k) * s, y, -0.3), (0.04 * s, 0, -1), 0.15 + 0.03 * (k % 2), 0.045, prefix + "_premolar", m_tooth, sides=4))
        # lower teeth stand on the jaw top and turn with it
        lower.append(K.horn((0.27 * s, -2.45, -0.34), (0.05 * s, -0.15, 1), 0.46, 0.07, prefix + "_lfang", m_tooth, bend=(-8, 0, 0), steps=3, sides=5))
        for k in range(4):
            y = -2.15 + k * 0.33
            lower.append(K.spike(((0.33 + 0.045 * k) * s, y, -0.35), (0.03 * s, 0, 1), 0.17 + 0.03 * (k % 2), 0.05, prefix + "_lpre", m_tooth, sides=4))
        for k in range(2):
            lower.append(K.spike((0.05 * s + k * 0.08 * s, -2.76, -0.34), (0, -0.1, 1), 0.12, 0.03, prefix + "_linc", m_tooth, sides=4))
    for t in lower:
        K.transform(t, rot=JAW_ROT, pivot=JAW_PIVOT)
    gear += lower
    if calm:   # closed mouth: a calm lip line along the muzzle, tiny smile corner
        for s in (1, -1):
            gear.append(K.surface_line(head, [(0.55 * s, -1.3, -0.3), (0.47 * s, -2.0, -0.3), (0.38 * s, -2.5, -0.27),
                                              (0.25 * s, -2.85, -0.24), (0.08 * s, -2.98, -0.23)], 0.025, prefix + "_lip", m_dark,
                                       lift=0.015, sides=4))
    if face_hex:
        # paint the head's own faces: grey lower muzzle + lips area, cheeks and under the eyes (wolf face pattern)
        m_face = K.mat(prefix + "_face", face_hex)
        def face_region(p, n):
            if p.y < -1.25 and p.z < 0.05:                       # lower half of the muzzle
                return True
            if -1.3 < p.y < -0.35 and abs(p.x) > 0.62 and p.z < 0.3:   # cheeks under the eyes
                return True
            return False
        K.paint_faces(head, m_face, face_region)
    # ---- ears: thick CUPPED ears (outer shell + dark hollow + light inner fur + rim tufts), not flat leaves
    for s in (1, -1):
        b0 = Vector((0.55 * s, -0.3, 0.88))
        up = Vector((0.38 * s, 0.22, 1.0)) if ears_up else Vector((0.35 * s, 0.85, 0.5))
        opening = Vector((0.45 * s, -1.0, 0.1))
        outer, inner = K.cup_ear(b0, up, opening, 1.05 * ear_size, 0.78 * ear_size, 0.24 * ear_size, prefix + "_ear",
                                 m_fur, m_inner, side_sign=s, lean=0.08)
        body += [outer, inner]
        if soft:
            m_earfur = K.mat(prefix + "_earfur", face_hex or "#6E6E7A")
            gear.append(K.soft_fur(inner, 24, 0.13, [m_earfur, m_fur2], seed=50 + (s > 0), out=0.55, down=-0.6, aspect=2.4,
                                   curl=0.2, region=lambda p, n: 1.0 if p.z < 0.88 + 0.55 * ear_size else 0.0, name=prefix + "_earinfur"))
            gear.append(K.soft_fur(outer, 30, 0.16, [m_fur, m_dark], seed=52 + (s > 0), out=0.3, down=0.2, aspect=2.2, curl=0.25,
                                   region=lambda p, n: 1.0 if p.z < 0.88 + 0.45 * ear_size else 0.0, name=prefix + "_earbasefur"))
    # ---- fur: cheek ruff sweeping back, forehead tufts, chin tuft (frames the face, never covers it)
    FUR = K.soft_fur if soft else K.crystal_fur
    if soft:
        gear.append(K.soft_fur(head, 160, 0.3, [m_fur, m_fur2, m_dark], seed=5, out=0.5, down=0.35, along=(0, 1.3, 0), aspect=2.0,
                               region=lambda p, n: 1.0 if (abs(p.x) > 0.7 and p.y > -1.05) else 0.0, name=prefix + "_cheekfur", curl=0.45))
        gear.append(K.soft_fur(head, 90, 0.24, [m_fur, m_dark], seed=6, out=0.4, down=0.0, along=(0, 1.3, 0.3), aspect=1.9,
                               region=lambda p, n: 1.0 if (p.z > 0.85 and p.y > -1.0) else 0.0, name=prefix + "_topfur", curl=0.3))
    else:
        gear.append(K.crystal_fur(head, 120, 0.26, [m_fur, m_fur2], seed=5, out=0.8, down=0.25, along=(0, 1.2, 0), aspect=1.8,
                                  region=lambda p, n: 1.0 if (abs(p.x) > 0.75 and p.y > -1.0) else 0.0, name=prefix + "_cheekfur"))
        gear.append(K.crystal_fur(head, 70, 0.22, [m_fur, m_fur2], seed=6, out=0.7, down=0.0, along=(0, 1.3, 0.3), aspect=1.8,
                                  region=lambda p, n: 1.0 if (p.z > 0.9 and p.y > -0.9) else 0.0, name=prefix + "_topfur"))
    res = {"Body": body, "Gear": [g for g in gear if g]}
    if muzzle_k < 1.0:
        K.squash_y(res["Body"] + res["Gear"], -1.15, muzzle_k)
    return res


def sheet_wolf_head(prefix="sw", snarl=0.4):
    """The user's design-sheet werewolf head: shorter muzzle, white glowing eyes in a dark eye area,
    grey muzzle/cheeks, big upright ears, soft fur."""
    return wolf_head(fur="#26262E", fur2="#3E3E48", mask="#62626D", eye_hex="#FFFFFF", snarl=snarl, prefix=prefix,
                     inner_ear="#1B1B22", ears_up=True, eye_style="white", muzzle_k=0.5, soft=True,
                     face_hex="#6E6E7A", ear_size=1.2)


def elk_face(prefix="ek"):
    """dawn_elk v5 face: calm spirit-fox head (the reference 'elk' has a fox-like face), slender muzzle, golden glowing
    slit eyes in a soft dark eye area, light face mask, big cupped ears with pink inside, amber blade markings."""
    return wolf_head(fur="#F2EFE8", fur2="#DCD8E6", mask="#E8E5EE", eye_hex="#FFC24A", prefix=prefix, calm=True,
                     inner_ear="#E9A9B8", mark_hex="#FF8A1E", ears_up=True, eye_style="white", muzzle_k=0.62, soft=False,
                     face_hex="#FFFFFF", ear_size=1.15, eye_area_hex="#6B5E70", eye_area=1.18)


def skull_head(prefix="sk", snarl=1.0):
    """hollow_stag v5: a real deer-skull built from planes: domed cranium, deep ROUND eye orbits (holes, glowing pupil
    far inside), brow ridge over them, zygomatic arch, long tapering snout with a nasal opening, separate open lower
    jaw with fangs, cracks. Bone, not skin: hard edges kept."""
    bone = K.mat(prefix + "_bone", "#E6E0D2", rough=0.55); bone2 = K.mat(prefix + "_bone2", "#BDB4A0", rough=0.6)
    dark = K.mat(prefix + "_dark", "#07080D"); eye = K.mat(prefix + "_eye", "#A35CFF", emit=5)
    crack = K.mat(prefix + "_crack", "#6E6658"); tooth = K.mat(prefix + "_tooth", "#F2EEE4", rough=0.4)
    body, gear = [], []
    S = [   # cranium -> orbits -> snout (8 points per right half: top, upper side, orbit rim, cheek, lower side, bottom)
        (0.4, [(0, 0.7), (0.4, 0.66), (0.62, 0.4), (0.66, 0.0), (0.58, -0.35), (0.4, -0.52), (0.2, -0.58), (0, -0.6)]),
        (0.0, [(0, 1.02), (0.55, 0.94), (0.82, 0.55), (0.88, 0.02), (0.74, -0.38), (0.5, -0.55), (0.24, -0.6), (0, -0.62)]),
        (-0.55, [(0, 0.98), (0.6, 0.92), (0.95, 0.6), (0.98, 0.05), (0.8, -0.32), (0.52, -0.48), (0.25, -0.52), (0, -0.54)]),   # orbits/brow
        (-1.0, [(0, 0.56), (0.38, 0.55), (0.58, 0.38), (0.62, 0.02), (0.54, -0.28), (0.36, -0.4), (0.17, -0.44), (0, -0.45)]),   # deep stop
        (-1.7, [(0, 0.5), (0.3, 0.48), (0.44, 0.3), (0.47, -0.02), (0.42, -0.26), (0.3, -0.35), (0.14, -0.38), (0, -0.39)]),
        (-2.4, [(0, 0.38), (0.22, 0.37), (0.33, 0.22), (0.36, -0.04), (0.32, -0.22), (0.22, -0.3), (0.1, -0.32), (0, -0.33)]),
        (-2.85, [(0, 0.26), (0.14, 0.25), (0.22, 0.14), (0.24, -0.05), (0.21, -0.18), (0.14, -0.24), (0.06, -0.26), (0, -0.27)]),
    ]
    skull = K.loft_profile(S, prefix + "_skull", bone)
    K.smooth(skull, subdiv=1, angle=30)
    body.append(skull)
    J = [(-0.5, [(0, -0.5), (0.62, -0.5), (0.66, -0.66), (0.4, -0.82), (0, -0.85)]),
         (-1.6, [(0, -0.36), (0.42, -0.36), (0.45, -0.5), (0.28, -0.64), (0, -0.66)]),
         (-2.6, [(0, -0.28), (0.26, -0.28), (0.28, -0.4), (0.16, -0.5), (0, -0.52)])]
    jaw = K.loft_profile(J, prefix + "_jaw", bone2)
    K.smooth(jaw, subdiv=1, angle=30)
    JR = (15 * snarl, 0, 0); JP = (0, -0.4, -0.5)
    K.transform(jaw, rot=JR, pivot=JP)
    body.append(jaw)
    throat = K.loft_profile([(-0.6, [(0, -0.3), (0.55, -0.32), (0.55, -0.6), (0, -0.64)]),
                             (-0.8, [(0, -0.3), (0.52, -0.32), (0.52, -0.6), (0, -0.64)])], prefix + "_throat", dark)
    body.append(throat)
    floor = K.loft_profile([(-0.6, [(0, -0.46), (0.58, -0.48), (0.58, -0.56), (0, -0.58)]),
                            (-2.5, [(0, -0.26), (0.24, -0.27), (0.24, -0.33), (0, -0.35)])], prefix + "_floor", dark)
    K.transform(floor, rot=JR, pivot=JP)
    body.append(floor)
    for s in (1, -1):
        # orbit: a deep dark hole (sunk sphere + dark rim decal) with a small glowing pupil far inside
        loc, n = K.on_surface(skull, (0.86 * s, -0.62, 0.28))
        n = (n + Vector((0, -0.6, 0.1))).normalized()
        nn, up, side = K._eye_basis(n)
        # angry orbit: wider at the outer top, inner top corner pulled down
        ring_pts = [loc + side * s * 0 + (side * math.cos(a) * 0.36 + up * math.sin(a) * (0.3 - 0.08 * max(0, math.sin(a)) * (math.cos(a) * s < 0)))
                    for a in [i * math.pi / 6 for i in range(12)]]
        body.append(K.decal(skull, ring_pts, prefix + "_orbit", dark, lift=0.02, centre=loc))
        gear.append(K.ico(loc + n * 0.04, 0.07, prefix + "_eye", eye, subdiv=2, scale=(1.5, 0.5, 0.8)))
        # brow ridge arching over the orbit, pressing down at the inner corner (angry)
        body.append(K.surface_line(skull, [(0.3 * s, -0.95, 0.68), (0.62 * s, -0.78, 0.8), (0.95 * s, -0.5, 0.72), (1.02 * s, -0.25, 0.5)],
                                   0.12, prefix + "_brow", bone, lift=0.03, sides=6))
        # zygomatic arch: bone bar from under the orbit back to the jaw hinge
        body.append(K.surface_line(skull, [(0.82 * s, -0.75, -0.08), (0.9 * s, -0.35, -0.2), (0.82 * s, 0.05, -0.3)], 0.08,
                                   prefix + "_cheekbone", bone, lift=0.0, sides=6))
        # nasal opening near the snout tip, top
        body.append(K.decal(skull, [(0.03 * s, -2.35, 0.36), (0.16 * s, -2.3, 0.34), (0.2 * s, -2.55, 0.28), (0.12 * s, -2.75, 0.22),
                                    (0.03 * s, -2.7, 0.24)], prefix + "_nasal", dark, lift=0.02))
        # fangs on the outer edge: upper row + lower row (lower ones turn with the jaw)
        rnd = __import__("random").Random(7 + (s > 0))
        for k in range(7):
            y = -1.15 - k * 0.24; t = k / 6
            L = (0.42 if k in (1, 4) else 0.26) * rnd.uniform(0.9, 1.1)
            gear.append(K.spike(((0.46 - 0.2 * t) * s, y, -0.28 + 0.08 * t), (0.06 * s, -0.05, -1), L, 0.06, prefix + "_tooth", tooth, sides=4))
            lt = K.spike(((0.42 - 0.18 * t) * s, y + 0.08, -0.38 + 0.1 * t), (0.06 * s, -0.05, 1), (0.34 if k in (2, 5) else 0.2), 0.05,
                         prefix + "_ltooth", tooth, sides=4)
            K.transform(lt, rot=JR, pivot=JP)
            gear.append(lt)
        # cracks
        for c in ([(0.25 * s, 0.1, 0.88), (0.35 * s, -0.15, 0.85), (0.3 * s, -0.35, 0.86), (0.42 * s, -0.55, 0.82)],
                  [(0.45 * s, -1.5, 0.35), (0.4 * s, -1.75, 0.3), (0.44 * s, -1.95, 0.22)]):
            gear.append(K.surface_line(skull, c, 0.015, prefix + "_crack", crack, lift=0.015, sides=3))
    return {"Body": body, "Gear": [g for g in gear if g]}


def reptile_head(prefix="rp", snarl=1.0, plate="#E9ECF2", plate2="#BFC6D4", eye_hex="#3FE8FF"):
    """shard_crawler v5: armoured reptile/dragon skull: wide flat cranium, heavy horned brow ridges over narrow eyes,
    long flat snout with nostrils at the tip, cheek plates, separate open jaw with fangs, crest horns behind."""
    m_p = K.mat(prefix + "_plate", plate, rough=0.45); m_p2 = K.mat(prefix + "_plate2", plate2, rough=0.5)
    dark = K.mat(prefix + "_dark", "#07080D"); m_eye = K.mat(prefix + "_eye", eye_hex, emit=3.2)
    claw = K.mat(prefix + "_claw", "#F4F4F4", rough=0.4); gum = K.mat(prefix + "_gum", "#5A2A3A")
    body, gear = [], []
    S = [   # wide and FLAT: reptile skulls are broad and low, snout long and wedge-shaped
        (0.4, [(0, 0.5), (0.55, 0.46), (0.82, 0.25), (0.86, -0.05), (0.7, -0.32), (0.4, -0.42), (0, -0.44)]),
        (0.0, [(0, 0.6), (0.7, 0.56), (1.0, 0.3), (1.02, -0.05), (0.85, -0.32), (0.45, -0.44), (0, -0.46)]),
        (-0.55, [(0, 0.62), (0.72, 0.6), (1.0, 0.34), (0.98, -0.04), (0.8, -0.3), (0.42, -0.4), (0, -0.42)]),   # brow
        (-1.05, [(0, 0.46), (0.5, 0.44), (0.72, 0.24), (0.74, -0.04), (0.62, -0.26), (0.34, -0.34), (0, -0.36)]),
        (-1.8, [(0, 0.38), (0.42, 0.36), (0.58, 0.18), (0.6, -0.05), (0.52, -0.22), (0.28, -0.29), (0, -0.3)]),
        (-2.5, [(0, 0.3), (0.32, 0.28), (0.45, 0.13), (0.47, -0.05), (0.4, -0.18), (0.22, -0.23), (0, -0.24)]),
        (-2.9, [(0, 0.22), (0.2, 0.21), (0.3, 0.09), (0.31, -0.05), (0.26, -0.14), (0.14, -0.18), (0, -0.19)]),
    ]
    head = K.loft_profile(S, prefix + "_head", m_p)
    K.smooth(head, subdiv=1, angle=28)
    body.append(head)
    J = [(-0.3, [(0, -0.4), (0.78, -0.4), (0.82, -0.56), (0.45, -0.7), (0, -0.72)]),
         (-1.5, [(0, -0.3), (0.56, -0.3), (0.58, -0.44), (0.32, -0.56), (0, -0.58)]),
         (-2.7, [(0, -0.22), (0.3, -0.22), (0.32, -0.32), (0.18, -0.4), (0, -0.42)])]
    jaw = K.loft_profile(J, prefix + "_jaw", m_p2)
    K.smooth(jaw, subdiv=1, angle=28)
    JR = (16 * snarl, 0, 0); JP = (0, -0.3, -0.42)
    K.transform(jaw, rot=JR, pivot=JP)
    body.append(jaw)
    floor = K.loft_profile([(-0.4, [(0, -0.36), (0.72, -0.38), (0.72, -0.46), (0, -0.48)]),
                            (-2.6, [(0, -0.2), (0.28, -0.21), (0.28, -0.27), (0, -0.29)])], prefix + "_floor", gum)
    K.transform(floor, rot=JR, pivot=JP)
    body.append(floor)
    throat = K.loft_profile([(-0.35, [(0, -0.2), (0.7, -0.22), (0.7, -0.5), (0, -0.54)]),
                             (-0.5, [(0, -0.2), (0.68, -0.22), (0.68, -0.5), (0, -0.54)])], prefix + "_throat", dark)
    body.append(throat)
    for s in (1, -1):
        # narrow angry slit eye UNDER a heavy brow ridge that ends in a horn
        loc, n = K.on_surface(head, (0.86 * s, -0.75, 0.32))
        n = (n + Vector((0, -0.7, 0.2))).normalized()
        nn, up, side = K._eye_basis(n)
        area = [loc + side * s * 0 + (side * math.cos(a) * 0.3 + up * math.sin(a) * 0.12) for a in [i * math.pi / 5 for i in range(10)]]
        gear.append(K.decal(head, area, prefix + "_eyearea", dark, lift=0.02, centre=loc))
        gear += K.almond_eye(loc + n * 0.035, n, 0.24, 0.07, 18, prefix + "_eye", m_eye, dark, pupil=dark, side_sign=s,
                             pupil_w=0.1, depth=0.02, socket_scale=1.0)
        body.append(K.surface_line(head, [(0.3 * s, -1.0, 0.5), (0.62 * s, -0.82, 0.62), (0.95 * s, -0.5, 0.56)], 0.11,
                                   prefix + "_brow", m_p2, lift=0.03, sides=6))
        gear.append(K.horn((0.95 * s, -0.45, 0.55), (0.6 * s, 1.0, 0.35), 0.9, 0.12, prefix + "_browhorn", claw, bend=(0, 0, -10 * s), steps=4, sides=5))
        for k in range(3):     # crest horns sweeping back
            gear.append(K.horn((0.45 * s, 0.1 + k * 0.25, 0.55 - k * 0.04), (0.35 * s, 1.0, 0.45 - k * 0.1), 1.2 - k * 0.25, 0.12,
                               prefix + "_crest", m_p, bend=(-8, 0, 0), steps=4, sides=5))
        for k in range(2):     # cheek spikes
            gear.append(K.spike((0.95 * s, -0.25 - k * 0.3, -0.12), (1.0 * s, 0.4, -0.15), 0.55 - k * 0.15, 0.09, prefix + "_cheek", m_p2, sides=4))
        body.append(K.decal(head, [(0.06 * s, -2.86, 0.1), (0.14 * s, -2.84, 0.11), (0.16 * s, -2.9, 0.04), (0.08 * s, -2.92, 0.03)],
                            prefix + "_nostril", dark, lift=0.02))
        for k in range(7):     # outer fangs
            y = -0.9 - k * 0.28; t = k / 6
            gear.append(K.spike(((0.62 - 0.3 * t) * s, y, -0.22 + 0.06 * t), (0.08 * s, -0.05, -1), 0.34 if k % 2 else 0.24, 0.06,
                                prefix + "_tooth", claw, sides=4))
            lt = K.spike(((0.55 - 0.27 * t) * s, y + 0.1, -0.32 + 0.08 * t), (0.08 * s, -0.05, 1), 0.24 if k % 2 == 0 else 0.18, 0.05,
                         prefix + "_ltooth", claw, sides=4)
            K.transform(lt, rot=JR, pivot=JP)
            gear.append(lt)
    for k in range(5):         # spike row along the snout ridge
        y = -2.6 + k * 0.38
        loc, n = K.on_surface(head, (0, y, 0.6))
        gear.append(K.spike(loc - n * 0.02, n + Vector((0, 0.7, 0)), 0.22 + k * 0.05, 0.06, prefix + "_nosespike", claw, sides=4))
    return {"Body": body, "Gear": [g for g in gear if g]}


def place(res, loc=(0, 0, 0), scale=1.0):
    """Move a finished head (all its parts) into a creature: bench units -> studs."""
    for parts in res.values():
        for o in parts:
            K.transform(o, loc=loc, scale=scale)
    return res


def deer_head(coat="#F6F3EC", coat2="#E2DEEA", eye_hex="#FFC24A", mark_hex="#FF8A1E", prefix="dh"):
    """Calm, elegant spirit-deer head: gentle straight profile (no stop), long tapering muzzle, wet dark nose pad,
    closed mouth, eyes on the SIDES with a dark tear-gland line in front, big ears, chin tuft, amber blade markings."""
    m_c = K.mat(prefix + "_coat", coat); m_c2 = K.mat(prefix + "_coat2", coat2)
    m_dark = K.mat(prefix + "_dark", "#16121C"); m_nose = K.mat(prefix + "_nose", "#2A2430", rough=0.3)
    m_in = K.mat(prefix + "_earin", "#E9A9B8"); m_eye = K.mat(prefix + "_eye", eye_hex, emit=2.2)
    m_mark = K.mat(prefix + "_mark", mark_hex, emit=2.5)
    body, gear = [], []
    S = [   # a WEDGE: wide cheeks + high forehead at the back, slim slightly bulbous nose at the front
        (0.3, [(0, 0.72), (0.44, 0.66), (0.62, 0.34), (0.64, -0.1), (0.52, -0.46), (0.27, -0.62), (0, -0.65)]),
        (0.0, [(0, 0.86), (0.52, 0.8), (0.74, 0.42), (0.76, -0.05), (0.62, -0.48), (0.32, -0.66), (0, -0.7)]),
        (-0.5, [(0, 0.95), (0.5, 0.86), (0.74, 0.42), (0.74, -0.08), (0.56, -0.48), (0.26, -0.6), (0, -0.62)]),
        (-1.0, [(0, 0.66), (0.36, 0.61), (0.52, 0.3), (0.53, -0.08), (0.42, -0.4), (0.2, -0.5), (0, -0.52)]),
        (-1.6, [(0, 0.48), (0.27, 0.45), (0.38, 0.2), (0.39, -0.1), (0.32, -0.35), (0.15, -0.43), (0, -0.45)]),
        (-2.1, [(0, 0.34), (0.21, 0.32), (0.3, 0.13), (0.31, -0.12), (0.26, -0.31), (0.12, -0.38), (0, -0.4)]),
        (-2.45, [(0, 0.27), (0.19, 0.26), (0.28, 0.1), (0.29, -0.12), (0.25, -0.28), (0.11, -0.34), (0, -0.36)]),
        (-2.62, [(0, 0.18), (0.13, 0.17), (0.2, 0.06), (0.21, -0.12), (0.17, -0.24), (0.08, -0.28), (0, -0.29)]),
    ]
    head = K.loft_profile(S, prefix + "_head", m_c)
    K.smooth(head, subdiv=1, angle=40)
    body.append(head)
    # closed mouth: thin lower jaw under the muzzle + dark mouth line ending in a slight smile corner
    jaw = K.loft_profile([(-0.6, [(0, -0.45), (0.5, -0.45), (0.5, -0.6), (0, -0.66)]),
                          (-1.9, [(0, -0.36), (0.28, -0.36), (0.28, -0.46), (0, -0.5)]),
                          (-2.42, [(0, -0.31), (0.18, -0.31), (0.18, -0.4), (0, -0.43)])], prefix + "_jaw", m_c2)
    K.smooth(jaw, subdiv=1, angle=40)
    body.append(jaw)
    for s in (1, -1):
        gear.append(K.surface_line(head, [(0.27 * s, -2.0, -0.33), (0.22 * s, -2.35, -0.3), (0.1 * s, -2.55, -0.27)],
                                   0.02, prefix + "_mouth", m_dark, lift=0.015, sides=3))
    # wet nose pad (rhinarium): a small dark cap over the muzzle tip, nostrils, centre groove
    npad = K.loft_profile([(-2.55, [(0, 0.24), (0.12, 0.23), (0.19, 0.12), (0.15, -0.02), (0, -0.05)]),
                           (-2.65, [(0, 0.19), (0.11, 0.18), (0.16, 0.09), (0.12, -0.03), (0, -0.05)]),
                           (-2.69, [(0, 0.13), (0.07, 0.12), (0.1, 0.06), (0.07, -0.01), (0, -0.02)])], prefix + "_nosepad", m_nose)
    K.smooth(npad, subdiv=1, angle=70)
    body.append(npad)
    for s in (1, -1):
        body.append(K.ico((0.07 * s, -2.68, 0.08), 0.035, prefix + "_nostril", m_dark, subdiv=1, scale=(0.9, 0.5, 1.3)))
    # eyes on the sides, calm half-closed lid, dark tear-gland line running forward-down from the inner corner
    for s in (1, -1):
        gear += K.eye_detail(head, (0.76 * s, -0.6, 0.45), 0.31, 0.17, 10, prefix + "_eye", m_eye, m_dark, m_dark,
                             socket=None, side_sign=s, lid=m_c, lid_cover=0.38, out_dir=(0.2 * s, -0.55, 0.15))
        gear.append(K.decal(head, [(0.66 * s, -0.95, 0.42), (0.6 * s, -1.1, 0.36), (0.5 * s, -1.35, 0.2), (0.56 * s, -1.12, 0.28),
                                   (0.64 * s, -0.98, 0.32)], prefix + "_gland", m_dark, lift=0.02))
        # soft brow: a slight fur ridge over the eye
        gear.append(K.surface_line(head, [(0.5 * s, -0.85, 0.62), (0.68 * s, -0.6, 0.6), (0.74 * s, -0.35, 0.48)], 0.05,
                                   prefix + "_brow", m_c, lift=0.025, sides=5))
        # amber blade markings: from the eye sweeping back, under the eye, and a V on the forehead
        gear.append(K.blade_mark(head, (0.66 * s, -0.85, 0.5), (0.48 * s, 0.15, 0.78), 0.14, prefix + "_mark", m_mark, curve=0.08))
        gear.append(K.blade_mark(head, (0.72 * s, -0.75, 0.05), (0.64 * s, 0.1, -0.2), 0.11, prefix + "_mark", m_mark, curve=-0.05))
        gear.append(K.blade_mark(head, (0.1 * s, -1.0, 0.75), (0.32 * s, -1.55, 0.5), 0.07, prefix + "_mark", m_mark))
        # big ears out to the sides, pink inside, double-sided
        b0 = Vector((0.45 * s, 0.05, 0.75)); d = Vector((1.0 * s, 0.4, 0.35))
        for flip in (0, 1):
            body.append(K.leaf(b0, d, 1.45, 0.68, prefix + "_ear", m_c, bend=0.16 if flip else -0.16))
        gear.append(K.leaf(b0 + Vector((0, -0.06, 0.0)), d, 1.15, 0.4, prefix + "_earin", m_in, bend=-0.16))
    # fur: cheek tufts sweeping back, chin tuft, tuft on the forehead between the antlers
    gear.append(K.crystal_fur(head, 160, 0.26, [m_c, m_c2], seed=11, out=0.9, down=0.3, along=(0, 1.2, 0), aspect=1.8,
                              region=lambda p, n: 1.0 if (abs(p.x) > 0.5 and p.y > -0.25 and p.z < 0.25) or p.y > 0.15 else 0.0,
                              name=prefix + "_cheek"))
    gear.append(K.crystal_fur(jaw, 18, 0.14, [m_c, m_c2], seed=12, out=0.4, down=1.0, aspect=1.6,
                              region=lambda p, n: 1.0 if (p.y < -1.7 and p.z < -0.4) else 0.0, name=prefix + "_chin"))
    gear.append(K.crystal_fur(head, 30, 0.18, [m_c, m_c2], seed=13, out=0.8, down=0.0, along=(0, 1.2, 0.4), aspect=1.8,
                              region=lambda p, n: 1.0 if (p.z > 0.75 and abs(p.x) < 0.3 and p.y > -0.5) else 0.0, name=prefix + "_tuft"))
    return {"Body": body, "Gear": [g for g in gear if g]}


def spirit_head(prefix="sp"):
    """Calm spirit-fox face for the dawn_elk (the reference 'elk' has a fox-like face): white, closed mouth,
    sleepy golden eyes, upright ears with pink inside, glowing amber blade markings."""
    return wolf_head(fur="#F4F1EA", fur2="#DCD8E6", mask="#ECE9F2", eye_hex="#FFC24A", prefix=prefix, calm=True,
                     inner_ear="#E9A9B8", mark_hex="#FF8A1E", ears_up=True)


BUILD = {"wolf": wolf_head, "deer": deer_head, "spirit": spirit_head, "sheetwolf": sheet_wolf_head, "elk": elk_face, "skull": skull_head, "reptile": reptile_head}


def main():
    K.reset()
    res = BUILD[WHICH]()
    obs = [K.join(p, f"{WHICH}_{g}") for g, p in res.items() if p]
    K.bpy.context.view_layer.update()
    print(f"[bench] {WHICH}: " + ", ".join(f"{o.name} {K.tris(o)}" for o in obs))
    lift = 3.0
    for o in obs:
        o.location.z += lift
    K.preview(obs, os.path.join(OUT), prefix=WHICH, size=700, zoom=1.35, samples=24,
              views=(("q", -35, 8), ("front", 0, 4), ("profile", -90, 2)), focus=((0, -1.2, lift), 3.6))


import builtins
if not getattr(builtins, "HEAD_BENCH_LIBRARY", False):
    main()
