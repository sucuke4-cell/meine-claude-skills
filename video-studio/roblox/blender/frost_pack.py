"""Frost Pack — 5 own low-poly 'shard fur' monsters for Roblox games (built with shard_kit, no AI credits).

Inspired by the LOOK of AI-made Roblox frost monsters (TikTok, 2026-12-20). Designs are our own variations:
other silhouettes details, colours, accessories and names. Never copy a reference 1:1.

  rime_warden    hooded ice shaman with crystal antlers, lantern staff, rune talismans   (boss / NPC caster)
  dawn_elk       white spirit elk, golden branching antlers, glowing gold markings, halo  (rare mount / guardian)
  hollow_stag    skull-faced antler beast, shaggy shard mane, hanging icicles             (night boss)
  glacier_brute  horned frost brute, iron bracers, rope belt with crystal                  (tank enemy / boss)
  shard_crawler  low crystal-spined lizard with a curled crystal stinger tail              (fast enemy)

Run:  blender -b -P frost_pack.py -- OUT_DIR [names...]
      python frost_pack.py OUT_DIR [names...]        (pip bpy)
Writes OUT_DIR/<name>.glb, OUT_DIR/frost_pack.blend and preview PNGs in OUT_DIR/preview/.
Units: studs. Front = -Y. Feet on Z = 0.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shard_kit as K
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(argv[0] if argv else "frost_pack")
ONLY = set(a for a in argv[1:] if not a.startswith("--"))
K.ORGANIC = "--organic" in argv
FACE_ONLY = "--faceonly" in argv
os.makedirs(OUT, exist_ok=True)


def sym(x, *rest):
    """helper: both sides"""
    return [(x, *rest), (-x, *rest)]

# ============================================================================================ glacier_brute (v2, high detail)
def glacier_brute():
    skin = K.mat("gb_skin", "#253A66", rough=0.8); skin2 = K.mat("gb_skin2", "#1B2B4F", rough=0.85)
    fur1 = K.mat("gb_fur", "#F1F5FB"); fur2 = K.mat("gb_fur2", "#C9D8EE"); fur3 = K.mat("gb_fur3", "#9DB4D8")
    hornm = K.mat("gb_horn", "#3E5C74", rough=0.55); hornd = K.mat("gb_horn2", "#2C4256", rough=0.6)
    nail = K.mat("gb_nail", "#2E323F", rough=0.5)
    leather = K.mat("gb_leather", "#5A3E2B", rough=0.7); leather2 = K.mat("gb_leather2", "#3F2B1F", rough=0.75)
    iron = K.mat("gb_iron", "#7D8799", rough=0.35, metal=0.8)
    dark = K.mat("gb_dark", "#0C1020")
    glow = K.mat("gb_glow", "#8FF0FF", emit=6)
    eyem = K.mat("gb_eyemat", "#5FE6FF", emit=2.2)
    tusk = K.mat("gb_tusk", "#E9E2CF", rough=0.5)
    body, furs, gear = [], [], []

    # ---- torso with chest, abs and lats (hunched: chest forward and high)
    torso = K.blob([K.ell((0, 0.5, 8.4), (2.6, 2.0, 2.3)), K.ell((0, -0.5, 9.7), (2.7, 1.7, 1.5)),
                    K.ell((0.95, -1.75, 9.0), (1.15, 0.6, 0.85)), K.ell((-0.95, -1.75, 9.0), (1.15, 0.6, 0.85)),   # pecs
                    K.ell((0.42, -1.55, 7.65), (0.4, 0.38, 0.33)), K.ell((-0.42, -1.55, 7.65), (0.4, 0.38, 0.33)),  # abs
                    K.ell((0.42, -1.45, 6.95), (0.38, 0.36, 0.32)), K.ell((-0.42, -1.45, 6.95), (0.38, 0.36, 0.32)),
                    K.ell((0, 0.1, 6.2), (2.0, 1.55, 1.4)),
                    K.ell((1.9, 0.6, 8.6), (0.8, 1.2, 1.5)), K.ell((-1.9, 0.6, 8.6), (0.8, 1.2, 1.5))],         # lats
                   "gb_torso", skin, 3200, seed=11)
    body.append(torso)
    # (v2 face kept on purpose: the user liked exactly this face, 2026-12-20)
    # ---- head (bull-like): broad skull, dark muzzle with nose pad, angry brow wedges, slit eyes, fur face mask
    head = K.blob([K.ell((0, -3.3, 10.15), (1.3, 1.15, 1.05)), K.ell((0, -3.9, 10.55), (1.25, 0.55, 0.42))],
                  "gb_head", skin, 1100, seed=12)
    body.append(head)
    muzzle = K.blob([K.ell((0, -4.45, 9.7), (0.9, 0.75, 0.6)), K.ell((0, -4.25, 9.2), (0.75, 0.65, 0.35))],
                    "gb_muzzle", skin2, 600, seed=13)
    body.append(muzzle)
    body.append(K.ico((0, -5.12, 9.85), 0.42, "gb_nosepad", dark, subdiv=1, scale=(1.25, 0.45, 0.75)))
    for s in (1, -1):
        body.append(K.ico((0.2 * s, -5.25, 9.8), 0.1, "gb_nostril", skin2, subdiv=0, scale=(1, 0.5, 0.8)))
        # eye socket + glowing slit eye, angled brow wedge pressing down towards the nose (angry look)
        body.append(K.ico((0.52 * s, -4.2, 10.32), 0.3, "gb_socket", dark, subdiv=1, scale=(1.3, 0.6, 0.7)))
        gear.append(K.ico((0.52 * s, -4.36, 10.32), 0.2, "gb_eye", glow, subdiv=1, scale=(1.6, 0.5, 0.55)))
        body.append(K.box((0.55 * s, -4.42, 10.62), (0.95, 0.42, 0.24), "gb_brow", skin2, rot=(0, -16 * s, 0)))
        gear.append(K.horn((0.55 * s, -4.65, 9.25), (0.25 * s, -0.35, 1), 0.85, 0.16, "gb_tusk", tusk, bend=(-12, 0, 0),
                           steps=4, sides=5))
    # ---- arms: deltoid, biceps, forearm, hand with 4 fingers + claws
    for s in (1, -1):
        arm = K.blob([K.ball((2.95 * s, -0.45, 10.05), 1.4), K.ell((3.15 * s, -0.4, 10.1), (1.1, 1.2, 1.05)),
                      K.cap((3.3 * s, -0.5, 9.6), (3.95 * s, -0.85, 7.0), 0.95),
                      K.ell((3.6 * s, -1.0, 8.4), (0.75, 0.7, 0.95)),                                  # biceps
                      K.cap((3.95 * s, -0.85, 7.0), (4.1 * s, -1.4, 4.2), 1.05),
                      K.ell((4.05 * s, -1.0, 6.2), (0.95, 0.9, 1.0)),                                  # forearm bulk
                      K.ell((4.15 * s, -1.65, 3.45), (0.85, 0.8, 0.7))], "gb_arm", skin, 1700, seed=14)
        body.append(arm)
        for k in range(4):
            fx = 4.15 * s + (k - 1.5) * 0.36 * s
            p0 = Vector((fx, -2.05, 3.25)); p1 = Vector((fx, -2.35, 2.65)); p2 = Vector((fx, -2.4, 2.2))
            body.append(K.blob([K.cap(p0, p1, 0.2), K.cap(p1, p2, 0.17)], "gb_finger", skin, 80, seed=15 + k))
            gear.append(K.spike(p2, (0, -0.5, -1), 0.45, 0.14, "gb_claw", nail, sides=4))
        thumb = [Vector((4.15 * s - 0.55 * s, -2.0, 3.6)), Vector((4.15 * s - 0.75 * s, -2.35, 3.15))]
        body.append(K.blob([K.cap(thumb[0], thumb[1], 0.22)], "gb_thumb", skin, 60, seed=19))
        gear.append(K.spike(thumb[1], (-0.4 * s, -0.6, -0.6), 0.4, 0.13, "gb_claw", nail, sides=4))
        # forearm leather wraps with iron buckles + spikes
        gear += K.strap_wrap((4.05 * s, -1.15, 5.45), 1.12, 2.2, (0.05 * s, -0.17, 1), 4, "gb_wrap", leather, iron,
                             buckle_dir=(0.6 * s, -1, 0), seed=20 + (s > 0))
        for k in range(3):
            a = math.radians(-60 + 45 * k)
            d = Vector((math.cos(a) * s, math.sin(a), 0.1)).normalized()
            gear.append(K.spike(Vector((4.05 * s, -1.15, 5.9)) + d * 1.25, d, 0.75, 0.18, "gb_sp", iron, sides=5))

    # ---- legs: thigh, knee, calf, foot with 3 toes + claws
    for s in (1, -1):
        leg = K.blob([K.cap((1.35 * s, 0.3, 5.6), (1.65 * s, 0.0, 3.1), 1.05), K.ell((1.6 * s, 0.1, 4.6), (0.95, 0.95, 1.1)),
                      K.ball((1.65 * s, -0.2, 3.0), 0.72),
                      K.cap((1.65 * s, 0.0, 2.9), (1.7 * s, -0.1, 1.0), 0.82), K.ell((1.7 * s, 0.35, 2.2), (0.7, 0.6, 0.8)),
                      K.ell((1.7 * s, -0.75, 0.45), (0.95, 1.35, 0.45))], "gb_leg", skin, 1300, seed=22)
        body.append(leg)
        for k in range(3):
            tx = 1.7 * s + (k - 1) * 0.5
            body.append(K.blob([K.cap((tx, -1.6, 0.4), (tx, -2.05, 0.3), 0.24)], "gb_toe", skin, 60, seed=23 + k))
            gear.append(K.spike((tx, -2.2, 0.3), (0, -1, -0.35), 0.45, 0.15, "gb_toenail", nail, sides=4))

    # ---- crystal fur: big on shoulders/back/mane, medium on cuffs/shins, small on cheeks; long beard
    def big_zone(p, n):
        if p.z > 9.3 and n.z > -0.35: return 1.0                 # shoulders, upper back, top of arms
        if p.z > 8.2 and p.y > 0.4: return 0.9                   # back
        return 0.0
    def size_big(p, n):
        return 1.25 if p.z > 10.3 else 1.0
    furs.append(K.crystal_fur(torso, 430, 1.15, [fur1, fur1, fur2, fur3], seed=31, region=big_zone, size_fn=size_big))
    for i, a_ in enumerate([b for b in body if b.name.startswith("gb_arm")]):
        furs.append(K.crystal_fur(a_, 200, 1.0, [fur1, fur2, fur3], seed=32 + i,
                                  region=lambda p, n: 1.0 if p.z > 9.2 else (1.0 if 2.9 < p.z < 4.3 else 0.0),
                                  size_fn=lambda p, n: 1.15 if p.z > 9.2 else 0.75))
    for i, l in enumerate([b for b in body if b.name.startswith("gb_leg")]):
        furs.append(K.crystal_fur(l, 120, 0.9, [fur1, fur2, fur3], seed=34 + i,
                                  region=lambda p, n: 1.0 if 0.75 < p.z < 2.6 else (0.5 if p.z > 4.8 else 0.0)))
    # face mask: small crystals on forehead + cheeks (face stays readable), big mane behind, beard under the muzzle
    furs.append(K.crystal_fur(head, 150, 0.42, [fur1, fur1, fur2], seed=36, out=1.0, down=0.25,
                              region=lambda p, n: 1.0 if (p.z > 10.75 or abs(p.x) > 0.95) and p.y < -3.0 else 0.0))
    furs.append(K.crystal_fur(head, 170, 0.95, [fur1, fur2, fur3], seed=38, out=0.9, down=0.45,
                              region=lambda p, n: 1.0 if p.y > -3.4 else 0.0))
    furs.append(K.crystal_fur(muzzle, 80, 0.5, [fur1, fur2], seed=37, out=0.35, down=1.0, aspect=2.4,
                              region=lambda p, n: 1.0 if p.z < 9.35 else 0.0, name="gb_beard"))
    # ---- horns: thick, ridged (alternating radius), sweep out and back; glowing crystal tips (our change)
    for s in (1, -1):
        base = Vector((0.95 * s, -3.4, 10.85))
        pts = K.curve_pts(base, (s, 0.35, 0.3), 5.8, bend=(-8, 0, -12 * s), steps=14)
        radii = [0.82 * (1 - i / 14) ** 0.75 * (1.0 if i % 2 == 0 else 0.9) for i in range(15)]
        body.append(K.tube(pts, radii, "gb_horn", hornm, sides=8))
        body.append(K.ring(pts[1], radii[1] * 0.95, 0.35, "gb_hornband", hornd, sides=8, axis=pts[2] - pts[0], thick=0.12))
        gear.append(K.horn(pts[-3], pts[-1] - pts[-3], 1.1, 0.26, "gb_tip", glow, bend=(0, 0, 0), steps=2, sides=6))

    # ---- belts, straps, chain, loincloth flaps
    gear.append(K.ring((0, 0.2, 6.75), 2.08, 0.55, "gb_belt", leather, sides=14, axis=(0, 0.05, 1), thick=0.2))
    gear.append(K.ring((0, 0.25, 6.15), 2.12, 0.42, "gb_belt2", leather2, sides=14, axis=(0, -0.05, 1), thick=0.2))
    gear.append(K.buckle((0, -1.92, 6.75), (0, -1, 0), 0.75, 0.5, "gb_bk", iron))
    gear.append(K.buckle((0.9, -1.85, 6.15), (0.4, -1, 0), 0.6, 0.4, "gb_bk2", iron))
    # diagonal chest strap from right shoulder to left hip
    strap = [Vector((2.3, -0.9, 10.3)), Vector((1.0, -2.05, 8.9)), Vector((-0.6, -2.0, 7.7)), Vector((-1.8, -1.3, 6.9))]
    gear.append(K.tube(strap, [0.2] * 4, "gb_strap", leather, sides=4))
    gear.append(K.buckle((0.25, -2.25, 8.3), (0, -1, 0.2), 0.5, 0.42, "gb_bk3", iron))
    # big ring with hanging chains on the belt (ours: chain ends in a glowing crystal)
    gear.append(K.torus((0.0, -2.15, 6.0), (0, -1, 0), 0.38, 0.07, "gb_ring", iron, seg=12, sides=5))
    for x, L in ((-0.35, 1.6), (0.3, 2.1)):
        gear.append(K.chain((x, -2.2, 5.75), (x + 0.2, -2.25, 5.75 - L), 0.22, 0.05, "gb_chain", iron))
    gear.append(K.ico((0.5, -2.25, 3.45), 0.28, "gb_crystal", glow, subdiv=1, scale=(0.8, 0.6, 1.6)))
    for k, (x, y) in enumerate(((0.0, -1.85), (1.1, -1.5), (-1.1, -1.5), (0.0, 1.9), (1.2, 1.5), (-1.2, 1.5))):
        gear.append(K.box((x, y, 5.35), (0.95, 0.14, 1.5), "gb_flap", leather2, rot=(8 if y < 0 else -8, 0, (x * 18))))
    return {"Body": body, "Fur": furs, "Gear": gear}


# ============================================================================================ dawn_elk (v2, high detail)
def dawn_elk():
    coat = K.mat("de_coat", "#F6F3EC"); coat2 = K.mat("de_coat2", "#E2DEEA"); coat3 = K.mat("de_coat3", "#C9C6DA")
    skin = K.mat("de_skin", "#ECE8E0", rough=0.8)
    gold = K.mat("de_antler", "#C9954A", rough=0.45, metal=0.35); gold2 = K.mat("de_antler2", "#9C6B34", rough=0.55)
    hoofm = K.mat("de_hoof", "#6E5232", rough=0.4, metal=0.3)
    nose = K.mat("de_nose", "#3A3140"); inner = K.mat("de_inner", "#E9A9B8"); dark_n = K.mat("de_nostrilmat", "#120E16")
    glow = K.mat("de_glow", "#FFD36B", emit=5)
    eye = K.mat("de_eye", "#FFE9A8", emit=9)
    body, furs, gear = [], [], []
    torso = K.blob([K.ell((0, -1.9, 7.3), (1.45, 1.6, 1.75)), K.ell((0, 0.4, 7.2), (1.3, 1.9, 1.35)),       # chest, belly
                    K.ell((0, 2.5, 7.35), (1.45, 1.35, 1.45)), K.ell((0.85, 2.7, 6.9), (0.75, 1.1, 1.3)),     # rump, haunches
                    K.ell((-0.85, 2.7, 6.9), (0.75, 1.1, 1.3)), K.ell((0.9, -2.0, 7.0), (0.6, 0.9, 1.1)),
                    K.ell((-0.9, -2.0, 7.0), (0.6, 0.9, 1.1))], "de_torso", skin, 2600, seed=21)
    neck = K.blob([K.cap((0, -2.5, 8.2), (0, -3.4, 10.0), 0.85), K.ell((0, -2.9, 8.6), (0.95, 0.9, 1.2))],
                  "de_neck", skin, 700, seed=22)
    # head v4: refined smooth deer head (more cross-sections, subdivided), detailed eyes with lids + liner wings,
    # glowing gold blade markings painted on the skin, shaped nose with nostrils, mouth line, gem in a gold setting
    head = K.loft([(-3.35, 0.55, 0.6, 10.8, 2.2), (-3.7, 0.68, 0.66, 10.8, 2.4), (-4.05, 0.72, 0.62, 10.76, 2.5),
                   (-4.4, 0.6, 0.55, 10.62, 2.6, 0.9), (-4.8, 0.46, 0.45, 10.42, 2.6, 0.85), (-5.2, 0.38, 0.37, 10.22, 2.5, 0.85),
                   (-5.5, 0.33, 0.31, 10.12, 2.3, 0.9), (-5.7, 0.25, 0.24, 10.08, 2.1), (-5.8, 0.12, 0.12, 10.07, 2.0)],
                  "de_head", skin, sides=14)
    K.smooth(head, subdiv=1)
    body += [torso, neck, head]
    body.append(K.decal(head, [(0.0, -5.83, 10.2), (0.2, -5.78, 10.17), (0.27, -5.7, 10.05), (0.17, -5.75, 9.93),
                               (0.0, -5.8, 9.95), (-0.17, -5.75, 9.93), (-0.27, -5.7, 10.05), (-0.2, -5.78, 10.17)],
                        "de_nosepad", nose, lift=0.03, centre=(0, -5.85, 10.06)))
    body.append(K.surface_line(head, [(0, -5.82, 9.95), (0, -5.78, 9.86)], 0.022, "de_philtrum", nose, lift=0.02, sides=3))
    body.append(K.surface_line(head, [(0.3, -5.45, 9.84), (0.15, -5.7, 9.85), (0, -5.75, 9.86), (-0.15, -5.7, 9.85),
                                      (-0.3, -5.45, 9.84)], 0.022, "de_mouth", nose, lift=0.015, sides=3))
    eyem = K.mat("de_eyemat", "#FFC24A", emit=2.2)
    markm = K.mat("de_markmat", "#FF8A1E", emit=2.5)        # saturated amber so the marks read on white fur
    gearpos = K.on_surface(head, (0, -4.45, 11.3))
    gear.append(K.torus(gearpos[0], gearpos[1], 0.17, 0.05, "de_gemset", gold, seg=12, sides=4))
    for s in (1, -1):
        gear += K.eye_detail(head, (0.64 * s, -4.42, 10.92), 0.27, 0.12, 18, "de_eye", eyem, nose, nose, side_sign=s,
                             lid=skin, lid_cover=0.42, out_dir=(0, -0.55, 0.1))
        body.append(K.decal(head, [(0.07 * s, -5.86, 10.08), (0.15 * s, -5.84, 10.12), (0.2 * s, -5.8, 10.05), (0.13 * s, -5.84, 10.0)],
                            "de_nostril", dark_n, lift=0.05))
        # glowing amber blade markings (reference: red blades)
        gear.append(K.blade_mark(head, (0.6 * s, -4.62, 11.02), (0.38 * s, -3.4, 11.45), 0.2, "de_mark", markm, curve=0.1))
        gear.append(K.blade_mark(head, (0.7 * s, -4.55, 10.66), (0.62 * s, -3.45, 10.38), 0.15, "de_mark", markm, curve=-0.06))
        gear.append(K.blade_mark(head, (0.12 * s, -4.62, 11.22), (0.42 * s, -5.0, 10.95), 0.09, "de_mark", markm))   # forehead V
        # ears: long leaves with pink inner leaf
        ear_b = Vector((0.62 * s, -3.75, 11.05)); ear_d = Vector((1.0 * s, 0.25, 0.05))
        for flip in (0, 1):   # double-sided ear
            body.append(K.leaf(ear_b, ear_d, 1.9, 0.8, "de_ear", skin, bend=0.15 if flip else -0.15))
        gear.append(K.leaf(ear_b + Vector((0, -0.1, 0.0)), ear_d, 1.55, 0.48, "de_earin", inner, bend=-0.15))
        # legs: front (shoulder, forearm, knee, cannon, fetlock), hind (thigh, hock, cannon)
        fl = K.blob([K.cap((0.85 * s, -2.2, 6.6), (0.9 * s, -2.45, 4.4), 0.62), K.ball((0.9 * s, -2.45, 4.3), 0.45),
                     K.cap((0.9 * s, -2.45, 4.3), (0.9 * s, -2.4, 1.3), 0.36), K.ball((0.9 * s, -2.42, 1.2), 0.4),
                     K.cap((0.9 * s, -2.42, 1.2), (0.9 * s, -2.55, 0.45), 0.32)], "de_leg", skin, 500, seed=24)
        hl = K.blob([K.ell((0.95 * s, 2.7, 5.9), (0.75, 1.1, 1.3)), K.cap((0.95 * s, 3.0, 5.0), (1.0 * s, 3.65, 3.4), 0.52),
                     K.ball((1.0 * s, 3.7, 3.3), 0.42), K.cap((1.0 * s, 3.7, 3.3), (1.0 * s, 3.35, 1.25), 0.36),
                     K.ball((1.0 * s, 3.33, 1.15), 0.4), K.cap((1.0 * s, 3.33, 1.15), (1.0 * s, 3.2, 0.45), 0.32)],
                    "de_leg", skin, 550, seed=25)
        body += [fl, hl]
        for (x, y) in ((0.9 * s, -2.6), (1.0 * s, 3.1)):
            for k in (-1, 1):   # cloven hoof: two wedges
                gear.append(K.tube([(x + k * 0.13, y, 0.5), (x + k * 0.15, y - 0.12, 0.0)], [0.2, 0.25], "de_hoof", hoofm, sides=5))
            gear.append(K.ring((x, y + 0.05, 1.5), 0.42, 0.2, "de_anklet", gold, sides=10, thick=0.07))   # our change: gold anklets
            gear.append(K.ico((x, y - 0.5, 1.5), 0.1, "de_anklet_gem", glow, subdiv=0))
        # golden antlers: burr ring at the base, thick beam, many tines, glowing tips
        base = Vector((0.4 * s, -3.75, 11.15))
        gear.append(K.torus(base + Vector((0, 0, 0.05)), (0.3 * s, 0, 1), 0.27, 0.1, "de_burr", gold2, seg=10, sides=5))
        ant = K.antler(base, (1.5 * s, 0.5, 0.95), 5.4, 0.46, "de_antler", gold, depth=3, seed=40 if s > 0 else 41,
                       spread=34, rise=0.45)
        body.append(ant)
        tips = sorted(ant.data.vertices, key=lambda v: -(v.co - base).length)[:6]
        for v in tips:
            gear.append(K.ico(v.co, 0.11, "de_tipglow", glow, subdiv=0))
    # glowing gold rune swirls lying on the coat (our change: gold, reference: cyan)
    for s in (1, -1):
        sw = [Vector((1.6 * s, -1.6 + 3.2 * t, 7.2 + 0.7 * math.sin(t * 9))) for t in [i / 24 for i in range(25)]]
        gear.append(K.surface_line(torso, sw, 0.07, "de_rune", glow))
        spiral = [Vector((1.6 * s, 2.5 + 0.55 * math.cos(a) * (1 - a / 14), 7.3 + 0.55 * math.sin(a) * (1 - a / 14)))
                  for a in [i * 0.5 for i in range(28)]]
        gear.append(K.surface_line(torso, spiral, 0.06, "de_rune", glow))
    gear.append(K.ico((0, -4.35, 11.05), 0.16, "de_gem", glow, subdiv=1, scale=(0.8, 0.5, 1.4)))       # forehead gem
    # halo ring + 5 orbiting crystal shards (reference: a single star)
    hc = Vector((0, -2.9, 13.6))
    gear.append(K.torus(hc, (0, 1, 0.25), 1.15, 0.08, "de_halo", glow, seg=24, sides=5))
    for k in range(5):
        a = 2 * math.pi * k / 5
        gear.append(K.ico(hc + Vector((math.cos(a) * 1.15, 0.28 * math.sin(a), math.sin(a) * 1.15)), 0.14, "de_orb",
                          glow, subdiv=0, scale=(0.7, 0.7, 1.5)))
    # crystal coat: medium all over, big ruff on neck + chest, fine on legs and face, plume tail
    furs.append(K.crystal_fur(torso, 650, 0.62, [coat, coat, coat2, coat3], seed=26, out=0.55, down=0.55,
                              along=(0, 0.35, 0), size_fn=lambda p, n: 1.25 if p.y < -1.5 else 1.0))
    furs.append(K.crystal_fur(neck, 260, 0.85, [coat, coat2, coat3], seed=27, out=0.7, down=0.65, aspect=1.5,
                              region=lambda p, n: 0.0 if p.z > 10.3 else 1.0))
    # face framing like the brute: small crystals on the cheeks and forehead, bigger ones behind the head
    furs.append(K.crystal_fur(head, 150, 0.3, [coat, coat2], seed=28, out=0.9, down=0.3, along=(0, 0.5, 0),
                              region=lambda p, n: 1.0 if (p.y > -3.6) or (abs(p.x) > 0.5 and p.z < 10.5 and p.y > -4.9) else 0.0))
    for i, l in enumerate([b for b in body if b.name.startswith("de_leg")]):
        furs.append(K.crystal_fur(l, 120, 0.38, [coat, coat2], seed=29 + i, out=0.4, down=0.8,
                                  size_fn=lambda p, n: 1.6 if 1.0 < p.z < 1.7 else (1.0 if p.z > 1.7 else 0.0)))
    tailb = K.blob([K.ell((0, 3.95, 7.75), (0.35, 0.5, 0.45))], "de_tail", skin, 120, seed=30)
    body.append(tailb)
    furs.append(K.crystal_fur(tailb, 60, 0.55, [coat, coat2], seed=31, out=0.9, down=0.5, along=(0, 0.6, 0), aspect=1.7))
    return {"Body": body, "Fur": furs, "Gear": [g for g in gear if g]}


# ============================================================================================ hollow_stag (v2, high detail)
def hollow_stag():
    hide = K.mat("hs_hide", "#1C2850", rough=0.85); hide2 = K.mat("hs_hide2", "#2E4277"); hide3 = K.mat("hs_hide3", "#3E5795")
    mane1 = K.mat("hs_mane", "#EEF2F8"); mane2 = K.mat("hs_mane2", "#C3D0E6"); mane3 = K.mat("hs_mane3", "#94A9CF")
    bone = K.mat("hs_bone", "#E8E3D6", rough=0.55); bone2 = K.mat("hs_bone2", "#BDB5A3", rough=0.6)
    dark = K.mat("hs_dark", "#090A12")
    antm = K.mat("hs_antler", "#22305C", rough=0.55); antm2 = K.mat("hs_antler2", "#151E3D")
    ice = K.mat("hs_ice", "#C6ECFF", rough=0.1, emit=0.8)
    eye = K.mat("hs_eye", "#C58BFF", emit=10)
    body, furs, gear = [], [], []
    torso = K.blob([K.ell((0, -1.8, 7.6), (1.9, 1.8, 2.1)), K.ell((0, 0.6, 7.0), (1.7, 2.2, 1.7)),
                    K.ell((0, 2.8, 6.9), (1.65, 1.4, 1.6)), K.ell((0, -0.9, 8.9), (1.5, 1.6, 0.9))],     # hump
                   "hs_torso", hide, 2400, seed=31)
    neck = K.blob([K.cap((0, -2.4, 8.3), (0, -3.6, 9.4), 1.05), K.ell((0, -3.1, 8.3), (1.1, 1.0, 1.3))], "hs_neck", hide, 700, seed=32)
    body += [torso, neck]
    legs = []
    for s in (1, -1):
        legs.append(K.blob([K.cap((1.15 * s, -2.0, 6.6), (1.3 * s, -2.35, 3.3), 0.75), K.ell((1.2 * s, -2.1, 5.4), (0.7, 0.75, 1.0)),
                            K.ball((1.3 * s, -2.4, 3.2), 0.5), K.cap((1.3 * s, -2.4, 3.2), (1.3 * s, -2.7, 0.75), 0.52),
                            K.ell((1.3 * s, -3.05, 0.4), (0.62, 0.8, 0.4))], "hs_leg", hide, 650, seed=33))
        legs.append(K.blob([K.ell((1.15 * s, 2.8, 6.1), (0.95, 1.35, 1.45)), K.cap((1.2 * s, 3.1, 4.8), (1.25 * s, 3.75, 2.8), 0.62),
                            K.ball((1.25 * s, 3.75, 2.7), 0.45), K.cap((1.25 * s, 3.75, 2.7), (1.25 * s, 3.35, 0.75), 0.48),
                            K.ell((1.25 * s, 3.0, 0.4), (0.58, 0.75, 0.4))], "hs_leg", hide, 650, seed=34))
    body += legs
    # ---- skull head: cranium, brow ridges, long tapering snout, nasal hole, upper teeth, open lower jaw
    hz, hy = 9.85, -4.0
    # skull v4: smooth subdivided bone skull with raised brow ridges and cheek arches, big dark sockets painted on the
    # bone + sunk hollows with a small hot pupil, heart-shaped nasal cavity, dark mouth interior, long irregular fangs, cracks
    skull = K.loft([(-3.35, 0.88, 0.82, 10.05, 2.3), (-3.9, 1.05, 0.9, 10.12, 2.6), (-4.4, 0.98, 0.78, 10.05, 3.0, 0.75),
                    (-4.85, 0.66, 0.56, 9.86, 3.6, 0.7), (-5.4, 0.5, 0.42, 9.66, 3.8, 0.7), (-5.95, 0.4, 0.33, 9.48, 3.6, 0.7),
                    (-6.4, 0.28, 0.24, 9.36, 3.0), (-6.7, 0.12, 0.12, 9.3, 2.4)], "hs_skull", bone, sides=14)
    K.smooth(skull, subdiv=1)
    body.append(skull)
    jaw = K.loft([(-4.5, 0.58, 0.2, 8.88, 3.4), (-5.3, 0.46, 0.17, 8.6, 3.4), (-6.0, 0.33, 0.14, 8.38, 3.2), (-6.35, 0.18, 0.09, 8.3, 2.4)],
                 "hs_jaw", bone2, sides=10)
    K.smooth(jaw, subdiv=1)
    body.append(jaw)
    body.append(K.loft([(-4.6, 0.5, 0.32, 9.08, 3), (-5.5, 0.38, 0.27, 8.86, 3), (-6.15, 0.24, 0.2, 8.72, 3)], "hs_mouth", dark, sides=8))
    eyem = K.mat("hs_eyemat", "#8A3BFF", emit=4.5)
    crackm = K.mat("hs_crackmat", "#6E6658")
    for s in (1, -1):        # two slanted nostril slits near the tip (instead of one big hole)
        body.append(K.decal(skull, [(0.05 * s, -6.2, 9.62), (0.16 * s, -6.12, 9.6), (0.2 * s, -6.3, 9.5), (0.08 * s, -6.42, 9.48)],
                            "hs_nasal", dark, lift=0.03))
    for s in (1, -1):
        # socket: angry slanted shape (inner top corner LOW), deep hollow, bright hot pupil in front
        so = [(0.38 * s, -4.98, 10.42), (0.7 * s, -4.75, 10.66), (1.0 * s, -4.4, 10.56), (1.04 * s, -4.25, 10.2),
              (0.85 * s, -4.45, 9.95), (0.55 * s, -4.78, 9.98), (0.38 * s, -4.98, 10.15)]
        body.append(K.decal(skull, so, "hs_socket", dark, lift=0.03))
        loc, n = K.on_surface(skull, (0.82 * s, -4.62, 10.25))
        body.append(K.ico(loc - n * 0.14, 0.28, "hs_hollow", dark, subdiv=1, scale=(1.2, 0.6, 1.0)))
        gear += K.almond_eye(loc + n * 0.08, n + Vector((0, -0.4, 0)), 0.2, 0.1, 20, "hs_eye", eyem, dark, pupil=dark,
                             side_sign=s, pupil_w=0.15, socket_scale=1.2)
        # raised brow ridge pressing down towards the snout (angry), cheek arch back to the jaw hinge
        body.append(K.surface_line(skull, [(0.25 * s, -5.05, 10.5), (0.55 * s, -4.88, 10.76), (0.95 * s, -4.5, 10.76), (1.1 * s, -4.15, 10.5)],
                                   0.11, "hs_ridge", bone, lift=0.04, sides=5))
        body.append(K.surface_line(skull, [(0.95 * s, -4.35, 9.85), (0.98 * s, -3.95, 9.7), (0.92 * s, -3.55, 9.55)], 0.1,
                                   "hs_cheek", bone2, lift=0.03, sides=5))
        # fangs on the OUTER edge of the snout and jaw, so they read from the front and the side
        rnd = __import__("random").Random(60 if s > 0 else 61)
        for k in range(7):
            ty = -4.8 - k * 0.24
            t = (ty + 4.85) / -1.55
            xu = (0.62 - 0.27 * t) * s
            zu = 9.42 - 0.27 * t - 0.12
            L = (0.62 if k in (1, 4) else 0.36) * rnd.uniform(0.85, 1.15)
            gear.append(K.spike((xu, ty, zu), (0.12 * s, -0.08, -1), L, 0.085 if L > 0.45 else 0.06, "hs_tooth", bone, sides=4))
            xl = (0.55 - 0.25 * t) * s
            zl = 8.95 - 0.5 * t
            Ll = (0.5 if k in (2, 5) else 0.3) * rnd.uniform(0.85, 1.15)
            gear.append(K.spike((xl, ty + 0.05, zl), (0.1 * s, -0.08, 1), Ll, 0.065, "hs_ltooth", bone, sides=4))
        # jagged cracks
        for crack in ([(0.3 * s, -3.6, 10.95), (0.42 * s, -3.85, 10.85), (0.36 * s, -4.05, 10.88), (0.5 * s, -4.3, 10.8)],
                      [(0.62 * s, -5.25, 9.95), (0.55 * s, -5.45, 9.85), (0.6 * s, -5.6, 9.72)],
                      [(0.1 * s, -4.4, 11.02), (0.18 * s, -4.62, 10.98), (0.12 * s, -4.85, 10.86)]):
            gear.append(K.surface_line(skull, crack, 0.013, "hs_crack", crackm, lift=0.015, sides=3))
        # heavy dark antlers with a burr, glowing icicles hanging from the branches (our change: they glow)
        base = Vector((0.6 * s, hy + 0.1, hz + 0.75))
        gear.append(K.torus(base, (0.3 * s, 0.2, 1), 0.32, 0.12, "hs_burr", antm2, seg=10, sides=5))
        a_ = K.antler(base, (1.6 * s, 0.6, 0.75), 4.8, 0.42, "hs_antler", antm, depth=3, seed=50 if s > 0 else 51,
                      spread=42, rise=0.35)
        body.append(a_)
        rnd = __import__("random").Random(52 if s > 0 else 53)
        vs = [v.co.copy() for v in a_.data.vertices if v.co.z > hz + 1.2]
        for v in rnd.sample(vs, min(11, len(vs))):
            L = rnd.uniform(0.5, 1.3)
            gear.append(K.spike(v, (rnd.uniform(-.1, .1), rnd.uniform(-.1, .1), -1), L, 0.1 + L * 0.05, "hs_icicle", ice, sides=4))
        # big white claws
        for (x, y) in ((1.3 * s, -3.75), (1.25 * s, 2.3)):
            for k in range(3):
                gear.append(K.horn((x + (k - 1) * 0.3, y + 0.15, 0.45), (0, -1, -0.6), 0.65, 0.13, "hs_claw", bone,
                                   bend=(18, 0, 0), steps=3, sides=4))
    # ---- long shaggy mane (white, hanging), dark back fur, white paw cuffs, spine ridge
    furs.append(K.crystal_fur(neck, 260, 0.75, [mane1, mane1, mane2, mane3], seed=37, out=0.35, down=1.0, aspect=2.6))
    furs.append(K.crystal_fur(torso, 330, 0.75, [mane1, mane2, mane3], seed=38, out=0.35, down=1.0, aspect=2.4,
                              region=lambda p, n: 1.0 if p.y < -1.0 else 0.0))
    furs.append(K.crystal_fur(torso, 420, 0.7, [hide, hide2, hide3], seed=39, out=0.45, down=0.8, aspect=1.9,
                              along=(0, 0.5, 0), region=lambda p, n: 1.0 if p.y >= -1.0 else 0.0))
    furs.append(K.crystal_fur(skull, 140, 0.5, [mane1, mane2], seed=40, out=0.8, down=0.6, aspect=1.6,
                              region=lambda p, n: 1.0 if p.y > -4.1 or (abs(p.x) > 0.85 and p.z < 10.0) else 0.0))
    for i, l in enumerate(legs):
        furs.append(K.crystal_fur(l, 130, 0.55, [mane1, mane2, mane3], seed=41 + i, out=0.55, down=0.8, aspect=1.5,
                                  region=lambda p, n: 1.0 if 0.6 < p.z < 2.2 else (0.6 if p.z > 5.0 else 0.0)))
    for i in range(9):         # dark spine shards along the hump
        y = -2.2 + i * 0.6
        z = 9.4 - abs(i - 2.5) * 0.18
        gear.append(K.spike((0, y, z), (0, 0.6, 1), 0.9 - abs(i - 3) * 0.08, 0.2, "hs_ridge", antm2, sides=4))
    return {"Body": body, "Fur": furs, "Gear": [g for g in gear if g]}


# ============================================================================================ rime_warden (v2, high detail)
def rime_warden():
    robe = K.mat("rw_robe", "#3B5C9C"); robe2 = K.mat("rw_robe2", "#6A90CC"); robe3 = K.mat("rw_robe3", "#26406F")
    robe4 = K.mat("rw_robe4", "#8DB0E0")
    collar1 = K.mat("rw_collar", "#D6E7F8"); collar2 = K.mat("rw_collar2", "#A9C7EA"); collar3 = K.mat("rw_collar3", "#86A9DA")
    void = K.mat("rw_void", "#04050A")
    wood = K.mat("rw_wood", "#1B2036", rough=0.6); wood2 = K.mat("rw_wood2", "#2C3352")
    band1 = K.mat("rw_band", "#8A93AD"); band2 = K.mat("rw_band2", "#3A4363")
    glove = K.mat("rw_glove", "#5B6378")
    leather = K.mat("rw_leather", "#4B392B"); metal = K.mat("rw_metal", "#8E97A8", rough=0.35, metal=0.8)
    bone = K.mat("rw_bone", "#E7E1D2"); dark = K.mat("rw_dark", "#0B0D16")
    crystal = K.mat("rw_crystal", "#C8EEFF", rough=0.08, emit=1.6)
    glow = K.mat("rw_glow", "#8AF3FF", emit=8)
    body, furs, gear = [], [], []
    core = K.blob([K.ell((0, 0.1, 4.0), (2.3, 2.0, 4.0)), K.ell((0, -0.1, 8.5), (1.85, 1.45, 1.5))], "rw_core", robe3, 1600, seed=61)
    body.append(core)
    # hood: rounded back, pointed peak, deep opening
    hood = K.blob([K.ell((0, -0.2, 10.55), (1.2, 1.25, 1.3)), K.ell((0, 0.35, 11.4), (0.8, 0.9, 0.8)),
                   K.ell((0, 0.8, 12.0), (0.45, 0.5, 0.5))], "rw_hood", robe3, 900, seed=62)
    body.append(hood)
    body.append(K.tube([(0, 0.8, 12.0), (0, 1.25, 12.55), (0, 1.75, 12.7)], [0.42, 0.22, 0.0], "rw_peak", robe3, sides=6))
    # pointed-arch face opening: dark void with two glowing eyes (reference: empty void)
    loc, n = K.on_surface(hood, (0, -1.6, 10.4))
    body.append(K.ico(loc + n * 0.05, 0.6, "rw_void", void, subdiv=1, scale=(0.95, 0.35, 1.45)))
    body.append(K.tube([loc + Vector((-0.6, -0.1, -0.85)), loc + Vector((-0.65, -0.15, 0.15)), loc + Vector((-0.35, -0.2, 0.75)),
                        loc + Vector((0, -0.22, 1.05)), loc + Vector((0.35, -0.2, 0.75)), loc + Vector((0.65, -0.15, 0.15)),
                        loc + Vector((0.6, -0.1, -0.85))], [0.14] * 7, "rw_rim", robe, sides=5))
    for s in (1, -1):
        gear.append(K.ico(loc + n * 0.25 + Vector((0.24 * s, 0, 0.15)), 0.1, "rw_eye", glow, subdiv=1, scale=(1.5, 0.5, 0.7)))
    # long layered cloak (3 rows, longest at the bottom), big feather collar
    furs.append(K.crystal_fur(core, 520, 1.05, [robe, robe2, robe3, robe4], seed=63, out=0.15, down=1.0, aspect=2.4,
                              region=lambda p, n: 1.0 if 1.2 < p.z < 8.0 and (p.y > -0.9 or abs(p.x) > 0.9) else 0.0,
                              size_fn=lambda p, n: 1.3 if p.z < 4 else 1.0))
    furs.append(K.crystal_fur(core, 260, 1.2, [collar1, collar2, collar3], seed=64, out=0.8, down=0.6, aspect=1.4,
                              region=lambda p, n: 1.0 if 7.9 < p.z < 9.7 else 0.0,
                              size_fn=lambda p, n: 0.75 if (p.y < -0.9 and p.z > 9.0) else 1.0))
    furs.append(K.crystal_fur(hood, 90, 0.75, [collar1, collar2, collar3], seed=65, out=0.9, down=0.45, aspect=1.4,
                              region=lambda p, n: 1.0 if p.z < 10.2 and p.y > -0.4 else 0.0))
    # inner robe front with ragged hem strips
    for k in range(9):
        x = -0.95 + k * 0.24
        L = 2.2 + (k % 3) * 0.5
        body.append(K.leaf((x, -1.95, 3.4), (0, -0.08, -1), L, 0.4, "rw_strip", robe3 if k % 2 else robe))
    # arms: striped sleeves, gloved hands with fingers; left hand holds the staff
    for s in (1, -1):
        p0 = Vector((1.85 * s, -0.2, 8.9)); p1 = Vector((2.35 * s, -0.95, 6.8)); p2 = Vector((2.45 * s, -1.9, 5.7))
        arm = K.blob([K.cap(p0, p1, 0.6), K.cap(p1, p2, 0.52)], "rw_arm", band2, 500, seed=66)
        body.append(arm)
        for k in range(7):
            t = 0.12 + k * 0.12
            c = p0.lerp(p1, t * 2) if t < 0.5 else p1.lerp(p2, (t - 0.5) * 2)
            ax = (p1 - p0) if t < 0.5 else (p2 - p1)
            gear.append(K.ring(c, 0.5 if t < 0.5 else 0.45, 0.17, "rw_stripe", band1, sides=8, axis=ax, thick=0.08))
        hand = K.blob([K.ell(p2 + Vector((0, -0.45, -0.25)), (0.38, 0.4, 0.42))], "rw_hand", glove, 150, seed=67)
        body.append(hand)
        for f in range(4):
            fb = p2 + Vector(((f - 1.5) * 0.17 * s, -0.75, -0.25 - f * 0.05))
            body.append(K.blob([K.cap(fb, fb + Vector((0.1 * s, -0.25, -0.35)), 0.09)], "rw_finger", glove, 50, seed=68 + f))
    # crystal antlers through the hood (reference: dark wood antlers)
    for s in (1, -1):
        b0 = Vector((0.65 * s, -0.1, 11.3))
        a_ = K.antler(b0, (1.3 * s, 0.4, 1.0), 4.0, 0.3, "rw_antler", crystal, depth=3, seed=70 if s > 0 else 71, spread=36, rise=0.45)
        body.append(a_)
    # staff: wrapped wood, crescent hook, hanging lantern, cloth tails
    sx, sy = 2.55, -2.75
    shaft = [(sx, sy, 0.0), (sx, sy, 5.0), (sx - 0.05, sy, 10.5), (sx - 0.2, sy, 12.6)]
    gear.append(K.tube(shaft, [0.2, 0.22, 0.22, 0.18], "rw_staff", wood, sides=7))
    for z in (5.0, 5.4, 5.8, 9.8, 10.2):
        gear.append(K.ring((sx, sy, z), 0.22, 0.16, "rw_wrap", wood2, sides=8, thick=0.06))
    hook = K.curve_pts((sx - 0.2, sy, 12.6), (-1, 0, 0.7), 2.8, bend=(0, 30, 0), steps=8)
    gear.append(K.tube(hook, [0.18 * (1 - i / 9) for i in range(9)], "rw_hook", wood, sides=6))
    hx = hook[4]
    gear.append(K.chain(hx, hx + Vector((0, 0, -1.1)), 0.16, 0.035, "rw_chain", metal))
    lc = hx + Vector((0, 0, -1.75))
    gear.append(K.ico(lc, 0.42, "rw_lantern", glow, subdiv=1, scale=(0.8, 0.8, 1.2)))
    for z in (0.5, -0.5):
        gear.append(K.ring(lc + Vector((0, 0, z)), 0.38, 0.1, "rw_cage", metal, sides=8, thick=0.05))
    for k in range(4):
        a = k * math.pi / 2
        d = Vector((math.cos(a) * 0.4, math.sin(a) * 0.4, 0))
        gear.append(K.tube([lc + d + Vector((0, 0, -0.55)), lc + d * 1.15, lc + d + Vector((0, 0, 0.55))], [0.04] * 3, "rw_bar", metal, sides=3))
    for k, (dx, L) in enumerate(((-0.1, 1.6), (0.12, 2.1))):
        gear.append(K.leaf((sx + dx, sy, 11.6), (0.15 * (k * 2 - 1), -0.1, -1), L, 0.3, "rw_cloth", collar2, bend=0.1))
    # belt + crossing straps with skulls and rune stones
    gear.append(K.ring((0, 0.05, 7.15), 1.98, 0.32, "rw_belt", leather, sides=14, axis=(0, 0.1, 1), thick=0.15))
    gear.append(K.buckle((0, -1.95, 7.15), (0, -1, 0), 0.45, 0.32, "rw_bk", metal))
    gear.append(K.tube([(1.7, -0.9, 9.0), (0.5, -1.95, 7.9), (-0.8, -1.95, 6.6), (-1.6, -1.2, 5.6)], [0.13] * 4, "rw_strap", leather, sides=4))
    gear.append(K.tube([(-1.75, -0.9, 9.0), (-0.6, -1.9, 8.0), (0.7, -1.85, 6.8)], [0.12] * 3, "rw_strap2", leather, sides=4))
    for (pos, sz) in (((0.6, -2.15, 7.75), 0.36), ((-0.95, -2.1, 6.4), 0.3)):
        gear += K.skull(pos, sz, (0, -1, 0), "rw_skull", bone, dark)
    for k, x in enumerate((-0.9, 0.15, 1.1)):
        gear.append(K.tube([(x, -1.98, 7.0), (x, -2.02, 6.35)], [0.03, 0.03], "rw_cord", leather, sides=3))
        gear.append(K.box((x, -2.05, 6.1), (0.36, 0.13, 0.46), "rw_stone", band2, rot=(0, 0, (k - 1) * 12)))
        gear.append(K.box((x, -2.13, 6.1), (0.14, 0.05, 0.24), "rw_rune", glow))
    return {"Body": body, "Fur": furs, "Gear": [g for g in gear if g]}


# ============================================================================================ shard_crawler (v2, high detail)
def shard_crawler():
    hide = K.mat("sc_hide", "#2B2A3D", rough=0.8); hide2 = K.mat("sc_hide2", "#3C3A55", rough=0.8)
    plate = K.mat("sc_plate", "#E9ECF2", rough=0.45); plate2 = K.mat("sc_plate2", "#BFC6D4", rough=0.5)
    ice = K.mat("sc_ice", "#A9DDFF", rough=0.1, emit=0.6); ice2 = K.mat("sc_ice2", "#D9F3FF", rough=0.1, emit=0.4)
    claw = K.mat("sc_claw", "#F4F4F4", rough=0.4)
    dark = K.mat("sc_dark", "#07080D")
    eye = K.mat("sc_eye", "#55F2FF", emit=10); sting = K.mat("sc_sting", "#7FE9FF", emit=6)
    body, gear = [], []
    torso = K.blob([K.ell((0, 0.3, 3.0), (2.0, 3.4, 1.3)), K.ell((0, -2.6, 3.35), (1.75, 1.6, 1.3)),
                    K.ell((0, 2.8, 3.0), (1.6, 1.3, 1.1)), K.ell((0, -4.2, 3.35), (1.0, 1.2, 0.85))], "sc_torso", hide, 1800, seed=81)
    body.append(torso)
    # rib-like white plates wrapping the flanks (reference look: bone armour)
    for i in range(6):
        y = -2.4 + i * 0.9
        for s in (1, -1):
            pts = [Vector((0.4 * s, y, 4.35)), Vector((1.6 * s, y, 3.9)), Vector((2.1 * s, y + 0.1, 3.0)), Vector((1.8 * s, y + 0.2, 2.2))]
            gear.append(K.tube(pts, [0.28, 0.26, 0.22, 0.1], "sc_rib", plate if i % 2 else plate2, sides=4))
    # overlapping back plates
    for i in range(8):
        y = -3.5 + i * 0.95
        w = 2.4 - abs(i - 3.5) * 0.18
        gear.append(K.box((0, y, 4.3 - abs(i - 3.5) * 0.08), (w, 1.15, 0.42), "sc_plate", plate, rot=(-14, 0, 0)))
        gear.append(K.box((0, y + 0.45, 4.42 - abs(i - 3.5) * 0.08), (w * 0.9, 0.2, 0.2), "sc_plate_edge", plate2, rot=(-14, 0, 0)))
    # legs: shoulder, armoured upper leg, elbow spike, forearm, 4 big claws
    for s in (1, -1):
        for (y, fwd) in ((-2.4, -1), (2.3, 1)):
            sh = Vector((1.7 * s, y, 3.0)); el = Vector((3.3 * s, y + 0.35 * fwd, 2.9)); wr = Vector((3.5 * s, y - 0.35, 0.7))
            body.append(K.blob([K.cap(sh, el, 0.62), K.ell(sh.lerp(el, 0.5) + Vector((0, 0, 0.2)), (0.8, 0.55, 0.55)),
                                K.cap(el, wr, 0.5), K.ell(wr + Vector((0, -0.25, -0.25)), (0.6, 0.75, 0.35))], "sc_leg", hide, 600, seed=82))
            gear.append(K.box(sh.lerp(el, 0.55) + Vector((0, 0, 0.55)), (1.3, 1.0, 0.32), "sc_legplate", plate, rot=(0, 18 * s, 0)))
            gear.append(K.spike(el + Vector((0.2 * s, 0, 0.3)), (0.6 * s, 0.4 * fwd, 0.7), 1.1, 0.22, "sc_elbow", ice, sides=5))
            gear.append(K.box(el.lerp(wr, 0.45) + Vector((0.35 * s, 0, 0)), (0.25, 0.9, 1.1), "sc_armplate", plate2, rot=(0, -10 * s, 0)))
            for k in range(4):
                a = math.radians(-50 + k * 33)
                d = Vector((math.sin(a) * s, -math.cos(a), -0.4)).normalized()
                gear.append(K.horn(wr + Vector((0, -0.5, -0.4)) + d * 0.3, d, 0.95, 0.16, "sc_claw", claw, bend=(22, 0, 0), steps=3, sides=4))
    # spine: tall ice crystals of mixed heights + small ones between (reference: white bone spikes)
    import random as _r
    rnd = _r.Random(83)
    for i in range(11):
        y = -3.4 + i * 0.68
        hmax = 3.6 - abs(i - 4.5) * 0.4
        for s in ((0,) if i % 2 == 0 else (1, -1)):
            h = max(1.0, hmax + rnd.uniform(-0.4, 0.4)) * (1.0 if s == 0 else 0.8)
            gear.append(K.spike((0.6 * s, y, 4.35), (0.45 * s, 0.3, 1), h, 0.3 + h * 0.05, "sc_spike", ice if i % 3 else ice2, sides=6))
    for i in range(14):
        y = -3.6 + i * 0.5
        for s in (1, -1):
            gear.append(K.spike((1.25 * s, y, 4.05), (1 * s, 0.2, 0.8), 0.6, 0.12, "sc_small", plate, sides=4))
    # tail: segmented, plated, side spikes, curling up over the back, glowing stinger
    tail = [Vector((0, 3.7, 3.0))]
    d = Vector((0, 1, 0.35))
    for i in range(16):
        d = (Matrix.Rotation(math.radians(15), 3, "X") @ d).normalized()
        tail.append(tail[-1] + d * 0.78)
    rad = [0.85 * (1 - i / 19) for i in range(len(tail))]
    body.append(K.tube(tail, rad, "sc_tail", hide2, sides=7))
    for i in range(1, len(tail) - 1):
        dd = (tail[i + 1] - tail[i - 1]).normalized()
        gear.append(K.ring(tail[i], rad[i] * 1.02, 0.42, "sc_tailseg", plate if i % 2 else plate2, sides=7, axis=dd, thick=0.1))
        if i % 2 == 0:
            up = dd.cross(Vector((1, 0, 0))).normalized()
            for side in (1, -1):
                gear.append(K.spike(tail[i] + Vector((side * rad[i] * 0.9, 0, 0)), Vector((side, 0, 0)) + up * 0.4, 0.55, 0.1,
                                    "sc_tspike", claw, sides=4))
    sd = (tail[-1] - tail[-2]).normalized()
    gear.append(K.spike(tail[-1], sd, 1.6, 0.4, "sc_sting", sting, sides=6))
    gear.append(K.spike(tail[-1], (sd + Vector((0, 0, -0.6))).normalized(), 0.8, 0.18, "sc_sting2", sting, sides=5))
    # head: armoured skull with crest, open jaw with teeth, glowing eyes in dark sockets
    # head v4: crisp armoured reptile skull (subdivided but sharp edges kept), deep angry lidded eyes with slit pupils,
    # brow ridges + brow horns, spike row on the snout, scale plates painted on top, open jaw with outer fangs
    head = K.loft([(-4.35, 0.82, 0.58, 3.62, 2.6), (-4.9, 0.9, 0.6, 3.64, 3.2), (-5.5, 0.74, 0.47, 3.55, 3.6, 0.75),
                   (-6.2, 0.53, 0.37, 3.36, 3.6, 0.75), (-6.9, 0.38, 0.27, 3.16, 3.4, 0.75), (-7.35, 0.24, 0.17, 3.06, 2.8),
                   (-7.55, 0.1, 0.08, 3.02, 2.2)], "sc_head", plate, sides=12)
    K.smooth(head, subdiv=1, angle=32)
    body.append(head)
    jaw = K.loft([(-4.9, 0.64, 0.22, 2.78, 3.4), (-6.0, 0.5, 0.18, 2.48, 3.4), (-7.0, 0.3, 0.13, 2.26, 3.2), (-7.3, 0.15, 0.08, 2.2, 2.4)],
                 "sc_jaw", plate2, sides=10)
    K.smooth(jaw, subdiv=1, angle=32)
    body.append(jaw)
    body.append(K.loft([(-4.95, 0.58, 0.3, 3.0, 3), (-6.1, 0.42, 0.25, 2.78, 3), (-7.0, 0.24, 0.17, 2.62, 3)], "sc_mouth", dark, sides=8))
    gear.append(K.spike((0, -7.5, 3.02), (0, -1, -0.35), 0.75, 0.2, "sc_beak", claw, sides=5))
    eyem = K.mat("sc_eyemat", "#3FE8FF", emit=3.2)
    for k in range(6):                     # spike row along the snout ridge
        y = -6.95 + k * 0.32
        loc, n = K.on_surface(head, (0, y, 4.2))
        gear.append(K.spike(loc - n * 0.03, n + Vector((0, 0.6, 0)), 0.35 + k * 0.05, 0.08, "sc_nosespike", claw, sides=4))
    for i, (x, y) in enumerate(((0.0, -5.15), (0.3, -5.45), (-0.3, -5.45), (0.0, -5.75), (0.22, -6.1), (-0.22, -6.1))):
        c = Vector((x, y, 4.1)); r = 0.16
        body.append(K.decal(head, [c + Vector((0, -r, 0)), c + Vector((r, 0, 0)), c + Vector((0, r, 0)), c + Vector((-r, 0, 0))],
                            "sc_scale", plate2, lift=0.025))
    for s in (1, -1):
        gear += K.eye_detail(head, (0.66 * s, -5.5, 3.98), 0.32, 0.12, 22, "sc_eye", eyem, dark, dark, socket=None,
                             side_sign=s, lid=plate2, lid_cover=0.35, out_dir=(0.05 * s, -0.5, 0.3))
        body.append(K.surface_line(head, [(0.2 * s, -5.75, 4.12), (0.55 * s, -5.45, 4.3), (0.9 * s, -5.0, 4.32), (1.0 * s, -4.6, 4.2)],
                                   0.1, "sc_brow", plate2, lift=0.05, sides=5))
        gear.append(K.spike((0.95 * s, -4.85, 4.3), (0.55 * s, 1.0, 0.55), 1.5, 0.18, "sc_browhorn", claw, sides=4))
        body.append(K.decal(head, [(0.08 * s, -7.3, 3.16), (0.17 * s, -7.22, 3.15), (0.2 * s, -7.36, 3.08), (0.1 * s, -7.42, 3.1)],
                            "sc_nostril", dark, lift=0.03))
        for k in range(6):                 # outer fangs, upper + lower
            ty = -5.15 - k * 0.36
            t = k / 5
            gear.append(K.spike(((0.66 - 0.34 * t) * s, ty, 3.2 - 0.25 * t), (0.1 * s, -0.08, -1), 0.42 if k % 2 else 0.3,
                                0.075, "sc_tooth", claw, sides=4))
            gear.append(K.spike(((0.56 - 0.3 * t) * s, ty + 0.12, 2.88 - 0.5 * t), (0.1 * s, -0.08, 1), 0.3 if k % 2 == 0 else 0.22,
                                0.06, "sc_ltooth", claw, sides=4))
        for k in range(4):                 # crest spikes sweeping back
            gear.append(K.spike((0.4 * s, -4.5 + k * 0.32, 4.05), (0.4 * s, 1.0, 0.5 - k * 0.08), 1.5 - k * 0.22, 0.16,
                                "sc_crest", plate, sides=4))
        for k in range(3):                 # cheek spikes fanning out
            gear.append(K.spike((0.82 * s, -5.0 - k * 0.3, 3.3 - k * 0.08), (0.9 * s, 0.3 - k * 0.25, -0.1 + k * 0.05),
                                0.75 - k * 0.15, 0.1, "sc_cheek", plate2, sides=4))
    return {"Body": body, "Gear": gear}


# ============================================================================================ registry
BUILDERS = {"rime_warden": rime_warden, "dawn_elk": dawn_elk, "hollow_stag": hollow_stag,
            "glacier_brute": glacier_brute, "shard_crawler": shard_crawler}


FACE = {"glacier_brute": ((0, -4.0, 10.0), 3.2), "dawn_elk": ((0, -4.6, 10.6), 3.4),
        "hollow_stag": ((0, -5.0, 9.6), 3.6), "rime_warden": ((0, -1.6, 10.4), 3.2), "shard_crawler": ((0, -5.8, 3.3), 3.4)}   # close-up centre + size per creature


SHIFT = {}


def main():
    K.reset()
    made = []
    for name, fn in BUILDERS.items():
        if ONLY and name not in ONLY:
            continue
        res = fn()
        groups = res if isinstance(res, dict) else {"Body": res}
        obs = [K.join(parts, f"{name}_{g}") for g, parts in groups.items() if parts]
        zmin = min((o.matrix_world @ v.co).z for o in obs for v in o.data.vertices)
        for o in obs:
            o.location.z -= zmin
        SHIFT[name] = -zmin
        K.bpy.context.view_layer.update()
        info = ", ".join(f"{o.name.split('_')[-1]} {K.tris(o)}" for o in obs)
        print(f"[frost] {name}: {sum(K.tris(o) for o in obs)} tris ({info})")
        for o in obs:
            if K.tris(o) > 20000:
                print(f"[frost] WARNING {o.name} over 20000 tris (Roblox MeshPart limit)")
        K.export_glb(obs, os.path.join(OUT, name + ".glb"))
        made.append(obs)
    x = 0
    for obs in made:  # line them up for the .blend overview
        w = max(max(o.dimensions.x for o in obs), 8)
        for o in obs:
            o.location.x = x
        x += w + 6
    K.bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "frost_pack.blend"))
    for obs in made:
        locs = [o.location.x for o in obs]
        for o in obs:
            o.location.x = 0
        nm = obs[0].name.rsplit("_", 1)[0]
        if not FACE_ONLY:
            K.preview(obs, os.path.join(OUT, "preview"), prefix=nm)
        if nm in FACE:
            c, sz = FACE[nm]
            K.preview(obs, os.path.join(OUT, "preview"), prefix=nm + "_face", views=(("close", -30, 2), ("front", 0, 3)),
                      focus=((c[0], c[1], c[2] + SHIFT.get(nm, 0)), sz), zoom=1.6, size=900 if FACE_ONLY else 760)
        for o, lx in zip(obs, locs):
            o.location.x = lx


main()
