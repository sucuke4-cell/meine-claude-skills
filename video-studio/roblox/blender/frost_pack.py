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
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(argv[0] if argv else "frost_pack")
ONLY = set(argv[1:])
os.makedirs(OUT, exist_ok=True)


def sym(x, *rest):
    """helper: both sides"""
    return [(x, *rest), (-x, *rest)]

# ============================================================================================ glacier_brute
def glacier_brute():
    skin = K.mat("gb_skin", "#2B3E6B", rough=0.8)
    fur1 = K.mat("gb_fur", "#EEF3FA"); fur2 = K.mat("gb_fur2", "#BFD0EA")
    hornm = K.mat("gb_horn", "#3C5A73", rough=0.6)
    hoof = K.mat("gb_hoof", "#3A3F4D")
    iron = K.mat("gb_iron", "#5E6E86", rough=0.45, metal=0.6)
    rope = K.mat("gb_rope", "#6B4A32")
    glow = K.mat("gb_glow", "#7FE9FF", emit=6)
    # separate blobs per body part, so arms/legs/head stay readable instead of melting into one lump
    torso = K.blob([K.ell((0, 0.4, 8.4), (2.7, 2.0, 2.4)), K.ell((0, -0.6, 9.6), (2.6, 1.7, 1.6)),
                    K.ell((0, 0.2, 6.2), (2.0, 1.6, 1.5))], "gb_torso", skin, 1100, seed=11)
    head = K.blob([K.ell((0, -3.3, 10.1), (1.25, 1.3, 1.15)), K.ell((0, -4.55, 9.6), (0.95, 0.9, 0.7)),
                   K.ell((0, -4.15, 10.65), (1.35, 0.5, 0.34))], "gb_head", skin, 500, seed=12)
    limbs = []
    for s in (1, -1):
        limbs.append(K.blob([K.ball((3.0 * s, -0.4, 10.1), 1.45),
                             K.cap((3.3 * s, -0.5, 9.7), (4.0 * s, -0.9, 6.9), 1.0),
                             K.cap((4.0 * s, -0.9, 6.9), (4.15 * s, -1.4, 4.0), 1.1),
                             K.ell((4.15 * s, -1.6, 3.2), (0.95, 0.95, 0.85))], "gb_arm", skin, 700, seed=13))
        limbs.append(K.blob([K.cap((1.4 * s, 0.3, 5.4), (1.7 * s, 0.1, 2.9), 1.05),
                             K.cap((1.7 * s, 0.1, 2.9), (1.7 * s, -0.2, 1.0), 0.9),
                             K.ell((1.7 * s, -0.8, 0.5), (0.95, 1.35, 0.5))], "gb_leg", skin, 500, seed=14))

    def fur_region(p, n):
        if p.z > 9.0 and n.z > -0.4:                    # shoulders, back, mane
            return 1.0
        if abs(p.x) > 3.3 and 3.3 < p.z < 4.7:          # wrist cuffs
            return 0.9
        if 1.0 < p.z < 2.4:                             # shins
            return 0.8
        return 0.0
    furs = [K.shards(b, 260 if b.name.startswith("gb_torso") else 170, 1.2, 1.0, [fur1, fur1, fur2],
                     seed=5 + i, region=fur_region, name="gb_fur") for i, b in enumerate([torso] + limbs)]
    mane = K.shards(head, 110, 1.1, 0.9, [fur1, fur2], seed=7, name="gb_mane",
                    region=lambda p, n: 1.0 if (p.y > -3.0 and n.z > -0.2) or (p.y < -4.3 and p.z < 9.2) else 0)
    parts = [torso, head, mane] + limbs + furs
    # horns: thick, out to the side then sweeping BACK and up (reference swept up/forward); glowing ice tips
    for s in (1, -1):
        base = Vector((0.95 * s, -3.2, 10.9))
        pts = K.curve_pts(base, (s, 0.35, 0.35), 5.4, bend=(-9, 0, -13 * s), steps=8)
        radii = [0.75 * (1 - i / 8) ** 0.8 for i in range(9)]
        parts.append(K.tube(pts, radii, "gb_horn", hornm, sides=7))
        parts.append(K.ico(pts[-1], 0.32, "gb_tip", glow, subdiv=0, scale=(1, 1, 1.7)))
        # iron bracers with spikes (reference: leather straps with buckles)
        parts.append(K.ring((4.1 * s, -1.2, 5.4), 1.12, 1.7, "gb_brace", iron, sides=8, axis=(0.05 * s, -0.17, 1)))
        parts.append(K.ring((4.0 * s, -1.0, 6.6), 1.08, 0.45, "gb_brace2", iron, sides=8, axis=(0.05 * s, -0.17, 1), thick=0.2))
        for k in range(3):
            a = math.radians(-50 + 50 * k)
            d = Vector((math.cos(a) * s, math.sin(a), 0.15)).normalized()
            parts.append(K.spike(Vector((4.1 * s, -1.2, 5.5)) + d * 1.25, d, 0.85, 0.2, "gb_sp", iron))
        # claws and toes
        for k in range(3):
            parts.append(K.spike((4.15 * s + (k - 1) * 0.42, -2.4, 2.7), (0, -0.5, -1), 0.75, 0.17, "gb_claw", hoof))
            parts.append(K.spike((1.7 * s + (k - 1) * 0.45, -2.0, 0.3), (0, -1, -0.2), 0.55, 0.17, "gb_toe", hoof))
        # glowing eyes under the brow
        parts.append(K.ico((0.5 * s, -4.72, 10.38), 0.17, "gb_eye", glow, subdiv=0, scale=(1.4, 0.6, 0.7)))
    # rope belt + crystal pendant
    parts.append(K.ring((0, 0.2, 6.5), 2.05, 0.5, "gb_belt", rope, sides=10, axis=(0, 0.05, 1), thick=0.22))
    parts.append(K.ico((0, -1.95, 5.9), 0.42, "gb_crystal", glow, subdiv=0, scale=(0.8, 0.5, 1.6)))
    return parts

# ============================================================================================ dawn_elk
def dawn_elk():
    coat = K.mat("de_coat", "#F4F1EA"); coat2 = K.mat("de_coat2", "#DCD8E6")
    gold = K.mat("de_antler", "#C99A4B", rough=0.5, metal=0.3)
    hoofm = K.mat("de_hoof", "#8C6A3A", rough=0.4, metal=0.4)
    glow = K.mat("de_glow", "#FFD36B", emit=5)
    eye = K.mat("de_eye", "#FFE9A8", emit=8)
    body = K.blob([K.ell((0, 0.6, 6.6), (1.55, 3.1, 1.55)), K.ell((0, -2.1, 7.1), (1.45, 1.5, 1.7)),
                   K.ell((0, 2.8, 6.8), (1.45, 1.2, 1.45))], "de_body", coat, 900, seed=21)
    neck = K.blob([K.cap((0, -2.6, 8.0), (0, -3.5, 10.2), 0.85), K.ell((0, -4.1, 10.7), (0.68, 1.05, 0.72)),
                   K.ell((0, -5.0, 10.35), (0.42, 0.7, 0.42))], "de_neck", coat, 500, seed=22)
    legs = []
    for s in (1, -1):
        legs.append(K.blob([K.cap((0.85 * s, -2.3, 6.0), (0.95 * s, -2.5, 3.0), 0.55),
                            K.cap((0.95 * s, -2.5, 3.0), (0.95 * s, -2.4, 0.6), 0.38)], "de_leg", coat, 250, seed=23))
        legs.append(K.blob([K.ell((0.95 * s, 2.7, 6.2), (0.75, 1.15, 1.3)),
                            K.cap((0.95 * s, 2.9, 5.0), (1.0 * s, 3.5, 2.8), 0.5),
                            K.cap((1.0 * s, 3.5, 2.8), (1.0 * s, 3.2, 0.6), 0.36)], "de_leg", coat, 300, seed=24))
    parts = [body, neck] + legs
    parts.append(K.shards(body, 330, 0.9, 0.75, [coat, coat, coat2], seed=25, down=0.55, out=0.25, along=(0, 0.6, 0)))
    parts.append(K.shards(neck, 150, 1.15, 0.8, [coat, coat2], seed=26, down=0.9, out=0.35,
                          region=lambda p, n: 1.0 if p.z < 10.0 else 0.15))
    for i, l in enumerate(legs):
        parts.append(K.shards(l, 40, 0.8, 0.6, [coat, coat2], seed=27 + i, region=lambda p, n: 1.0 if 0.9 < p.z < 2.0 or p.z > 4.5 else 0))
    # glowing gold rune markings: a few flat glowing plates in swirl lines on the flanks
    for s in (1, -1):
        for k in range(7):
            t = k / 6
            y = -1.6 + 3.8 * t
            z = 6.6 + 0.8 * math.sin(t * 5.5)
            parts.append(K.box((1.55 * s, y, z), (0.08, 0.5, 0.16), "de_rune", glow, rot=(math.degrees(math.cos(t * 5.5) * 0.7), 0, 0)))
        # hooves
        for (x, y) in ((0.95 * s, -2.4), (1.0 * s, 3.2)):
            parts.append(K.tube([(x, y - 0.05, 0.75), (x, y - 0.15, 0.0)], [0.4, 0.5], "de_hoof", hoofm, sides=6))
        # eyes
        parts.append(K.ico((0.45 * s, -4.75, 10.85), 0.12, "de_eye", eye, subdiv=0, scale=(0.8, 1.6, 0.6)))
        # big golden antlers (reference: copper, wider; ours: golden, taller, more tines, glowing tips)
        parts.append(K.antler((0.45 * s, -3.95, 11.3), (1.5 * s, 0.5, 0.9), 4.8, 0.3, "de_antler", gold,
                              depth=3, seed=40 if s > 0 else 41, spread=34, rise=0.45))
    # floating halo ring behind the head (reference: star)
    parts.append(K.ring((0, -3.0, 13.2), 1.05, 0.14, "de_halo", glow, sides=14, axis=(0, 1, 0.25), thick=0.14))
    # tail plume
    parts.append(K.shards(K.ico((0, 3.9, 7.0), 0.5, "de_tailbase", coat, subdiv=1), 40, 1.2, 0.7, [coat, coat2],
                          seed=29, down=0.7, out=0.6, along=(0, 0.8, 0)))
    return parts


# ============================================================================================ hollow_stag
def hollow_stag():
    hide = K.mat("hs_hide", "#1E2A4F", rough=0.85); hide2 = K.mat("hs_hide2", "#34477A")
    mane1 = K.mat("hs_mane", "#E9EEF6"); mane2 = K.mat("hs_mane2", "#AFC0DC")
    bone = K.mat("hs_bone", "#E6E1D4", rough=0.6)
    dark = K.mat("hs_dark", "#0D0F18")
    antm = K.mat("hs_antler", "#24305A", rough=0.6)
    ice = K.mat("hs_ice", "#BFE6FF", rough=0.15, emit=0.6)
    eye = K.mat("hs_eye", "#C58BFF", emit=9)
    body = K.blob([K.ell((0, 0.8, 6.4), (1.9, 3.0, 1.8)), K.ell((0, -1.9, 7.6), (2.0, 1.7, 2.1)),
                   K.ell((0, 2.9, 6.3), (1.7, 1.3, 1.6))], "hs_body", hide, 900, seed=31)
    neck = K.blob([K.cap((0, -2.4, 8.6), (0, -3.6, 9.8), 1.05)], "hs_neck", hide, 300, seed=32)
    legs = []
    for s in (1, -1):
        legs.append(K.blob([K.cap((1.1 * s, -2.0, 6.4), (1.25 * s, -2.4, 3.2), 0.7),
                            K.cap((1.25 * s, -2.4, 3.2), (1.25 * s, -2.7, 0.7), 0.5),
                            K.ell((1.25 * s, -3.0, 0.4), (0.6, 0.75, 0.4))], "hs_leg", hide, 300, seed=33))
        legs.append(K.blob([K.ell((1.15 * s, 2.8, 6.0), (0.9, 1.3, 1.4)),
                            K.cap((1.2 * s, 3.1, 4.6), (1.25 * s, 3.7, 2.6), 0.58),
                            K.cap((1.25 * s, 3.7, 2.6), (1.25 * s, 3.3, 0.7), 0.45),
                            K.ell((1.25 * s, 3.0, 0.4), (0.55, 0.7, 0.4))], "hs_leg", hide, 300, seed=34))
    parts = [body, neck] + legs
    # long shaggy mane over neck, chest and shoulders (the white beard-like curtain)
    parts.append(K.shards(neck, 160, 2.2, 0.8, [mane1, mane1, mane2], seed=35, down=1.0, out=0.3))
    parts.append(K.shards(body, 300, 1.9, 0.8, [mane1, mane2], seed=36, down=1.0, out=0.25,
                          region=lambda p, n: 1.0 if p.y < -0.5 else (0.25 if n.z > 0.5 else 0)))
    parts.append(K.shards(body, 220, 1.4, 0.8, [hide, hide2], seed=37, down=0.9, out=0.3,
                          region=lambda p, n: 1.0 if p.y > -0.5 else 0))
    for i, l in enumerate(legs):
        parts.append(K.shards(l, 50, 1.0, 0.6, [mane1, mane2], seed=38 + i,
                              region=lambda p, n: 1.0 if 0.8 < p.z < 2.0 else 0))
    # skull head: cranium + long snout tube, eye sockets, teeth
    hz, hy = 9.9, -4.0
    parts.append(K.ico((0, hy, hz), 1.0, "hs_skull", bone, subdiv=1, scale=(1.05, 1.0, 0.85)))
    snout = [(0, hy - 0.5, hz - 0.1), (0, hy - 1.5, hz - 0.45), (0, hy - 2.5, hz - 0.85), (0, hy - 3.1, hz - 1.1)]
    parts.append(K.tube(snout, [0.8, 0.62, 0.45, 0.2], "hs_snout", bone, sides=6))
    parts.append(K.tube([(0, hy - 0.8, hz - 0.85), (0, hy - 2.3, hz - 1.3), (0, hy - 2.9, hz - 1.45)], [0.5, 0.35, 0.12],
                        "hs_jaw", bone, sides=5))
    for s in (1, -1):
        parts.append(K.ico((0.48 * s, hy - 0.75, hz + 0.1), 0.32, "hs_socket", dark, subdiv=1, scale=(1, 0.7, 0.8)))
        parts.append(K.ico((0.5 * s, hy - 0.95, hz + 0.1), 0.12, "hs_eye", eye, subdiv=0))
        for k in range(4):
            parts.append(K.spike((0.3 * s, hy - 1.4 - k * 0.42, hz - 0.72 - k * 0.12), (0, -0.15, -1), 0.45, 0.08, "hs_tooth", bone, sides=3))
        # dark antlers from the skull with hanging glowing icicles (reference: plain icicles)
        a = K.antler((0.55 * s, hy + 0.1, hz + 0.6), (1.6 * s, 0.6, 0.7), 4.4, 0.32, "hs_antler", antm,
                     depth=3, seed=50 if s > 0 else 51, spread=42, rise=0.35)
        parts.append(a)
        vs = sorted(a.data.vertices, key=lambda v: -v.co.z)
        rnd = __import__("random").Random(52 if s > 0 else 53)
        for v in rnd.sample(vs[len(vs) // 4: len(vs) * 3 // 4], 7):
            parts.append(K.spike(v.co, (0, 0, -1), rnd.uniform(0.5, 1.1), 0.1, "hs_icicle", ice, sides=4))
        # claws
        for (x, y) in ((1.25 * s, -3.5), (1.25 * s, 2.3)):
            for k in range(3):
                parts.append(K.spike((x + (k - 1) * 0.3, y, 0.35), (0, -1, -0.5), 0.5, 0.12, "hs_claw", bone, sides=4))
    return parts


# ============================================================================================ rime_warden
def rime_warden():
    robe = K.mat("rw_robe", "#3D5E9C"); robe2 = K.mat("rw_robe2", "#6E93CF"); robe3 = K.mat("rw_robe3", "#28406E")
    collar1 = K.mat("rw_collar", "#CFE2F7"); collar2 = K.mat("rw_collar2", "#9FC0E8")
    void = K.mat("rw_void", "#06070C")
    wood = K.mat("rw_wood", "#1C2238", rough=0.6)
    band = K.mat("rw_band", "#7F8AA6")
    crystal = K.mat("rw_crystal", "#BDEBFF", rough=0.1, emit=1.5)
    glow = K.mat("rw_glow", "#8AF3FF", emit=8)
    leather = K.mat("rw_leather", "#4A3A2E")
    body = K.blob([K.ell((0, 0, 4.2), (2.4, 2.0, 4.2)), K.ell((0, -0.2, 8.6), (1.9, 1.5, 1.6)),
                   K.ell((0, -0.6, 10.6), (1.15, 1.25, 1.3))], "rw_body", robe3, 900, seed=61)
    parts = [body]
    # long hanging robe shards down to the ground + layered collar
    parts.append(K.shards(body, 420, 2.4, 1.1, [robe, robe2, robe3], seed=62, down=1.0, out=0.12,
                          region=lambda p, n: 1.0 if p.z < 8.6 else 0))
    parts.append(K.shards(body, 230, 1.6, 1.2, [collar1, collar2], seed=63, down=0.55, out=0.6,
                          region=lambda p, n: 1.0 if 8.4 < p.z < 10.0 else 0))
    # hood face: dark void with TWO glowing eyes (reference: one empty void)
    parts.append(K.ico((0, -1.55, 10.4), 0.72, "rw_face", void, subdiv=1, scale=(1, 0.5, 1.25)))
    for s in (1, -1):
        parts.append(K.ico((0.28 * s, -1.85, 10.55), 0.11, "rw_eye", glow, subdiv=0, scale=(1.4, 0.6, 0.7)))
    # arms: sleeves with bands, grey hands
    for s in (1, -1):
        arm = K.blob([K.cap((1.9 * s, -0.2, 9.0), (2.4 * s, -0.9, 6.7), 0.62),
                      K.cap((2.4 * s, -0.9, 6.7), (2.5 * s, -1.9, 5.6), 0.55)], "rw_arm", robe3, 260, seed=64)
        parts.append(arm)
        for k in range(3):
            t = 0.25 + k * 0.25
            c = Vector((2.4 * s, -0.9, 6.7)).lerp(Vector((2.5 * s, -1.9, 5.6)), t)
            parts.append(K.ring(c, 0.5, 0.18, "rw_band", band, sides=7, axis=(0, -1, -1.1), thick=0.1))
        parts.append(K.ico((2.55 * s, -2.35, 5.35), 0.38, "rw_hand", band, subdiv=1, scale=(0.9, 1, 1.1)))
    # crystal antlers from the hood (reference: dark wooden antlers)
    for s in (1, -1):
        parts.append(K.antler((0.7 * s, -0.2, 11.4), (1.3 * s, 0.5, 1.0), 3.6, 0.24, "rw_antler", crystal,
                              depth=2, seed=70 if s > 0 else 71, spread=36, rise=0.5))
    # pointed hood: peak leaning back + rim around the face opening
    parts.append(K.tube([(0, -0.4, 10.2), (0, 0.1, 11.4), (0, 0.9, 12.2), (0, 1.5, 12.4)], [1.35, 1.1, 0.5, 0.0],
                        "rw_hood", robe3, sides=7))
    parts.append(K.ring((0, -1.4, 10.4), 0.78, 0.35, "rw_hoodrim", robe, sides=9, axis=(0, -1, 0.15), thick=0.22))
    # staff with a hanging lantern-crystal and moon hook (reference: orb in a cage)
    sx, sy = 2.75, -2.4
    parts.append(K.tube([(sx, sy, 0.0), (sx, sy, 6), (sx - 0.05, sy, 12.0), (sx - 0.3, sy, 12.8)], [0.18, 0.2, 0.2, 0.15],
                        "rw_staff", wood, sides=6))
    hook = K.curve_pts((sx - 0.3, sy, 12.8), (-1, 0, 0.6), 2.4, bend=(0, 32, 0), steps=6)
    parts.append(K.tube(hook, [0.15, 0.14, 0.13, 0.12, 0.1, 0.08, 0.0], "rw_hook", wood, sides=5))
    hx = hook[3]
    parts.append(K.tube([hx, hx + Vector((0, 0, -1.0))], [0.03, 0.03], "rw_chain", band, sides=4))
    parts.append(K.ico(hx + Vector((0, 0, -1.55)), 0.55, "rw_lantern", glow, subdiv=0, scale=(0.8, 0.8, 1.25)))
    # rope belt with hanging rune stones (reference: little skulls)
    parts.append(K.ring((0, -0.1, 7.2), 2.0, 0.32, "rw_belt", leather, sides=10, axis=(0, 0.1, 1), thick=0.16))
    for k, x in enumerate((-1.0, 0.1, 1.1)):
        parts.append(K.tube([(x, -1.95, 7.0), (x, -2.0, 6.4)], [0.03, 0.03], "rw_cord", leather, sides=3))
        parts.append(K.box((x, -2.02, 6.15), (0.4, 0.14, 0.5), "rw_stone", band, rot=(0, 0, (k - 1) * 12)))
        parts.append(K.box((x, -2.1, 6.15), (0.16, 0.05, 0.26), "rw_rune", glow))
    return parts


# ============================================================================================ shard_crawler
def shard_crawler():
    hide = K.mat("sc_hide", "#2F2C40", rough=0.8)
    plate = K.mat("sc_plate", "#E7EAF0", rough=0.5)
    ice = K.mat("sc_ice", "#A9DDFF", rough=0.15, emit=0.5)
    claw = K.mat("sc_claw", "#F2F2F2")
    eye = K.mat("sc_eye", "#55F2FF", emit=9)
    sting = K.mat("sc_sting", "#7FE9FF", emit=5)
    body = K.blob([K.ell((0, 0.2, 2.9), (2.0, 3.6, 1.35)), K.ell((0, -3.0, 3.2), (1.6, 1.4, 1.2)),
                   K.ell((0, -4.6, 3.0), (0.9, 1.4, 0.75))], "sc_body", hide, 800, seed=81)
    parts = [body]
    # splayed legs
    for s in (1, -1):
        for (y, fwd) in ((-2.4, -1), (2.4, 1)):
            parts.append(K.blob([K.cap((1.6 * s, y, 3.0), (3.2 * s, y + 0.3 * fwd, 2.6), 0.55),
                                 K.cap((3.2 * s, y + 0.3 * fwd, 2.6), (3.4 * s, y - 0.4, 0.5), 0.45)], "sc_leg", hide, 220, seed=82))
            for k in range(3):
                parts.append(K.spike((3.4 * s + (k - 1) * 0.3, y - 0.8, 0.35), (0.2 * s * (k - 1), -1, -0.35), 0.75, 0.13,
                                     "sc_claw", claw, sides=4))
            parts.append(K.box((3.2 * s, y + 0.3 * fwd, 2.9), (1.0, 1.1, 0.5), "sc_kneeplate", plate, rot=(0, 20 * s, 0)))
    # white armour plates along the back (overlapping like roof tiles)
    for i in range(7):
        y = -3.6 + i * 1.05
        w = 2.6 - abs(i - 3) * 0.2
        parts.append(K.box((0, y, 4.3 - abs(i - 3) * 0.1), (w, 1.3, 0.5), "sc_plate", plate, rot=(-12, 0, 0)))
    # tall ICE crystal spikes along the spine (reference: white bone spikes)
    import random as _r
    rnd = _r.Random(83)
    for i in range(9):
        y = -3.2 + i * 0.8
        for s in ((1, -1) if i % 2 else (0,)):
            h = 3.2 - abs(i - 3.5) * 0.35 + rnd.uniform(-0.3, 0.3)
            base = Vector((0.55 * s, y, 4.1))
            parts.append(K.spike(base, (0.35 * s, 0.25, 1), max(h, 1.2), 0.32, "sc_spike", ice, sides=5))
    # curled tail rising over the back (scorpion-like) with small spikes and a glowing stinger
    tail = [Vector((0, 3.6, 3.0))]
    d = Vector((0, 1, 0.35))
    for i in range(12):   # +X rotation turns a +Y direction upward, then forward over the back
        d = (__import__("mathutils").Matrix.Rotation(math.radians(19), 3, "X") @ d).normalized()
        tail.append(tail[-1] + d * 0.95)
    rad = [0.85 * (1 - i / 14) for i in range(len(tail))]
    parts.append(K.tube(tail, rad, "sc_tail", hide, sides=6))
    for i in range(2, len(tail) - 1, 2):
        dd = (tail[i + 1] - tail[i]).normalized()
        up = dd.cross(Vector((1, 0, 0))).normalized()
        parts.append(K.spike(tail[i] + up * rad[i] * 0.8, up, 0.7, 0.14, "sc_tspike", plate, sides=4))
    parts.append(K.spike(tail[-1], (tail[-1] - tail[-2]).normalized(), 1.4, 0.35, "sc_sting", sting, sides=5))
    # head: long armoured snout, crown spikes, glowing eyes (reference: red eyes)
    parts.append(K.tube([(0, -4.0, 3.2), (0, -5.4, 3.0), (0, -6.6, 2.6), (0, -7.4, 2.3)], [0.95, 0.75, 0.45, 0.0],
                        "sc_snout", plate, sides=5))
    for s in (1, -1):
        parts.append(K.ico((0.62 * s, -5.0, 3.35), 0.16, "sc_eye", eye, subdiv=0, scale=(1, 1.6, 0.7)))
        for k in range(3):
            parts.append(K.spike((0.5 * s, -4.4 + k * 0.45, 3.6), (0.5 * s, 0.9, 0.55 - k * 0.1), 1.3 - k * 0.25, 0.16,
                                 "sc_crown", plate, sides=4))
        parts.append(K.spike((0.75 * s, -5.6, 2.8), (0.6 * s, -0.4, -0.2), 0.8, 0.12, "sc_cheek", plate, sides=4))
    return parts


# ============================================================================================ registry
BUILDERS = {"rime_warden": rime_warden, "dawn_elk": dawn_elk, "hollow_stag": hollow_stag,
            "glacier_brute": glacier_brute, "shard_crawler": shard_crawler}


def main():
    K.reset()
    made = []
    for name, fn in BUILDERS.items():
        if ONLY and name not in ONLY:
            continue
        parts = fn()
        ob = K.join(parts, name)
        K.ground(ob)
        print(f"[frost] {name}: {K.tris(ob)} tris, size {tuple(round(v, 1) for v in ob.dimensions)}")
        K.export_glb([ob], os.path.join(OUT, name + ".glb"))
        made.append(ob)
    x = 0
    for ob in made:  # line them up for the .blend overview
        ob.location.x = x; x += max(ob.dimensions.x, 8) + 6
    K.bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "frost_pack.blend"))
    for ob in made:
        loc = ob.location.copy(); ob.location.x = 0
        K.preview([ob], os.path.join(OUT, "preview"))
        ob.location = loc


main()
