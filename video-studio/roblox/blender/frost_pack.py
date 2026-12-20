"""Frost Pack — own low-poly 'shard fur' monsters for Roblox games (built with shard_kit, no AI credits).
2026-12-21: the user kept ONLY rime_warden and glacier_brute (plus the separate werewolf.py). dawn_elk, hollow_stag and
shard_crawler were removed at the user's request (their faces never reached the quality the user wanted; old code in git).

Inspired by the LOOK of AI-made Roblox frost monsters (TikTok, 2026-12-20). Designs are our own variations:
other silhouettes details, colours, accessories and names. Never copy a reference 1:1.

  rime_warden    hooded ice shaman with crystal antlers, lantern staff, rune talismans   (boss / NPC caster)
  glacier_brute  horned frost brute, iron bracers, rope belt with crystal                  (tank enemy / boss)

Run:  blender -b -P frost_pack.py -- OUT_DIR [names...]
      python frost_pack.py OUT_DIR [names...]        (pip bpy)
Writes OUT_DIR/<name>.glb, OUT_DIR/frost_pack.blend and preview PNGs in OUT_DIR/preview/.
Units: studs. Front = -Y. Feet on Z = 0.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shard_kit as K
import builtins
builtins.HEAD_BENCH_LIBRARY = True
import head_bench as HB      # designed heads (v5, 2026-12-21): elk_face, skull_head, reptile_head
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


# ============================================================================================ registry
BUILDERS = {"rime_warden": rime_warden, "glacier_brute": glacier_brute}


FACE = {"glacier_brute": ((0, -4.0, 10.0), 3.2), "rime_warden": ((0, -1.6, 10.4), 3.2)}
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
