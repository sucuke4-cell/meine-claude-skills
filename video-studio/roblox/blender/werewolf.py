"""Werewolf (from the user's own design sheet, 2026-12-20): a wolf turned into a humanoid beast.

Dark charcoal / black shaggy fur, lighter grey chest, belly and muzzle, glowing pale amber eyes, long arms with
clawed hands, digitigrade legs (walks on its toes), big bushy tail, snarling wolf head (head_bench.wolf_head).
Built for Roblox: Body / Fur / Gear MeshParts, each under 20,000 triangles. Units = studs, front = -Y, feet on Z = 0.

Run:  python werewolf.py OUT_DIR [--snarl 1.0] [--sheet]      (pip bpy)
      blender -b -P werewolf.py -- OUT_DIR
--sheet renders a design sheet: front, back, left, right, 3/4 + head close-ups.
"""
import sys, os, math, builtins
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
builtins.HEAD_BENCH_LIBRARY = True
import shard_kit as K
import head_bench as HB
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(argv[0] if argv else "werewolf_out")
SNARL = float(argv[argv.index("--snarl") + 1]) if "--snarl" in argv else 0.6
SHEET = "--sheet" in argv
os.makedirs(OUT, exist_ok=True)

BLACK, CHAR, GREY, LIGHT = "#1C1C22", "#2F2F38", "#4A4A55", "#6E6E7A"


def werewolf(snarl=1.0):
    K.ORGANIC = True                                   # smooth sculpted bodies, no blocky facets
    m_skin = K.mat("ww_skin", CHAR, rough=0.85); m_chest = K.mat("ww_chest", "#5C5C68", rough=0.85)
    f_black = K.mat("ww_fur_black", BLACK); f_char = K.mat("ww_fur_char", CHAR); f_grey = K.mat("ww_fur_grey", GREY)
    f_light = K.mat("ww_fur_light", LIGHT)
    claw = K.mat("ww_claw", "#0D0D10", rough=0.3); pad = K.mat("ww_pad", "#101014", rough=0.6)
    body, furs, gear = [], [], []

    # ---------------- torso: chest, pecs, abs, lats, traps (slightly hunched, chest forward)
    torso = K.blob([K.ell((0, 0.2, 5.55), (1.25, 0.9, 0.8)),                       # pelvis
                    K.ell((0, 0.05, 6.55), (1.1, 0.8, 0.9)),                       # waist
                    K.ell((0, -0.15, 7.85), (1.65, 1.15, 1.15)),                   # rib cage
                    K.ell((0.7, -1.05, 8.05), (0.78, 0.42, 0.55)), K.ell((-0.7, -1.05, 8.05), (0.78, 0.42, 0.55)),   # pecs
                    K.ell((0.32, -0.85, 7.1), (0.3, 0.25, 0.24)), K.ell((-0.32, -0.85, 7.1), (0.3, 0.25, 0.24)),     # abs
                    K.ell((0.32, -0.8, 6.6), (0.29, 0.24, 0.23)), K.ell((-0.32, -0.8, 6.6), (0.29, 0.24, 0.23)),
                    K.ell((0.3, -0.76, 6.12), (0.27, 0.22, 0.22)), K.ell((-0.3, -0.76, 6.12), (0.27, 0.22, 0.22)),
                    K.ell((1.25, 0.25, 7.6), (0.55, 0.85, 1.1)), K.ell((-1.25, 0.25, 7.6), (0.55, 0.85, 1.1)),       # lats
                    K.ell((0, 0.45, 8.75), (1.35, 0.85, 0.7))],                                                      # traps
                   "ww_torso", m_chest, 2600, seed=1)     # torso skin = lighter grey (chest/belly read through)
    body.append(torso)
    neck = K.blob([K.cap((0, 0.0, 8.6), (0, -0.85, 9.3), 0.68)], "ww_neck", m_skin, 500, seed=2)
    body.append(neck)

    # ---------------- arms: deltoid, biceps, forearm, hand with 4 fingers + thumb and curved claws (reach the knees)
    arms = []
    for s in (1, -1):
        sh = Vector((1.8 * s, -0.05, 8.3)); el = Vector((2.1 * s, -0.25, 6.55)); wr = Vector((2.2 * s, -0.6, 4.8))
        arm = K.blob([K.ball(sh, 0.55), K.ell(sh + Vector((0.12 * s, 0, -0.3)), (0.5, 0.55, 0.65)),
                      K.cap(sh, el, 0.48), K.ell(sh.lerp(el, 0.55) + Vector((0, -0.18, 0)), (0.42, 0.4, 0.6)),
                      K.cap(el, wr, 0.42), K.ell(el.lerp(wr, 0.3) + Vector((0.05 * s, -0.05, 0)), (0.45, 0.42, 0.62)),
                      K.ell(wr + Vector((0, -0.12, -0.35)), (0.32, 0.28, 0.38))], "ww_arm", m_skin, 1500, seed=3)
        arms.append(arm); body.append(arm)
        palm = wr + Vector((0, -0.14, -0.4))
        for k in range(4):
            fx = palm.x + (k - 1.5) * 0.16 * s
            p0 = Vector((fx, palm.y - 0.12, palm.z - 0.18)); p1 = p0 + Vector((0.02 * s * (k - 1.5), -0.18, -0.32))
            p2 = p1 + Vector((0, -0.12, -0.25))
            body.append(K.blob([K.cap(p0, p1, 0.085), K.cap(p1, p2, 0.075)], "ww_finger", m_skin, 120, seed=10 + k))
            gear.append(K.horn(p2, (0, -0.35, -1), 0.34, 0.06, "ww_claw", claw, bend=(26, 0, 0), steps=3, sides=5))
        t0 = palm + Vector((-0.22 * s, -0.15, 0.05)); t1 = t0 + Vector((-0.1 * s, -0.25, -0.22))
        body.append(K.blob([K.cap(t0, t1, 0.09)], "ww_thumb", m_skin, 80, seed=15))
        gear.append(K.horn(t1, (-0.3 * s, -0.6, -0.6), 0.28, 0.055, "ww_claw", claw, bend=(20, 0, 0), steps=3, sides=5))

    # ---------------- digitigrade legs: thigh forward, knee, shin back to a HIGH hock, long foot, toes on the ground
    legs = []
    for s in (1, -1):
        hip = Vector((0.95 * s, 0.2, 5.35)); knee = Vector((1.1 * s, -0.75, 3.75)); hock = Vector((1.1 * s, 0.75, 1.75))
        ball_ = Vector((1.1 * s, -0.3, 0.35))
        leg = K.blob([K.ell(hip + Vector((0, -0.2, -0.45)), (0.75, 0.85, 1.05)),           # big thigh
                      K.cap(hip, knee, 0.62), K.ball(knee, 0.45),
                      K.cap(knee, hock, 0.4), K.ell(knee.lerp(hock, 0.3) + Vector((0, 0.15, 0)), (0.38, 0.45, 0.6)),  # calf
                      K.ball(hock, 0.3), K.cap(hock, ball_, 0.26),
                      K.ell(ball_ + Vector((0, -0.3, -0.05)), (0.42, 0.55, 0.28))], "ww_leg", m_skin, 1500, seed=20)
        legs.append(leg); body.append(leg)
        for k in range(4):                                                     # toes + claws
            tx = ball_.x + (k - 1.5) * 0.2 * s
            t0 = Vector((tx, ball_.y - 0.55, 0.25)); t1 = t0 + Vector((0.03 * s * (k - 1.5), -0.3, -0.08))
            body.append(K.blob([K.cap(t0, t1, 0.1)], "ww_toe", m_skin, 80, seed=21 + k))
            gear.append(K.horn(t1 + Vector((0, -0.05, 0)), (0, -1, -0.45), 0.3, 0.06, "ww_toeclaw", claw, bend=(28, 0, 0), steps=3, sides=5))
        gear.append(K.ico((ball_.x, ball_.y - 0.35, 0.06), 0.28, "ww_pad", pad, subdiv=1, scale=(1.3, 1.2, 0.3)))

    # ---------------- tail: thick base, big bushy fur
    tail_pts = [Vector((0, 0.95, 5.6)), Vector((0, 1.6, 5.0)), Vector((0, 2.1, 4.1)), Vector((0, 2.35, 3.1)), Vector((0, 2.4, 2.2))]
    tail = K.tube(tail_pts, [0.42, 0.4, 0.34, 0.26, 0.12], "ww_tail", m_skin, sides=8)
    K.smooth(tail, subdiv=1)
    body.append(tail)

    # ---------------- head: the snarling wolf head from the head bench, scaled into the body
    head = HB.wolf_head(fur=CHAR, fur2=GREY, mask=GREY, eye_hex="#FFD27A", snarl=snarl, prefix="wwh")
    HB.place(head, loc=(0, -0.95, 9.5), scale=0.66)
    body += head["Body"]; gear += head["Gear"]

    # ---------------- fur v2: muscles stay visible. Long shaggy clumps ONLY on shoulders/upper back, mane, forearm
    # cuffs, outer thighs, hock tufts and the tail; short dark fur elsewhere; chest/belly bare-ish light grey.
    long_mats = [f_black, f_black, f_char, f_grey]
    short_mats = [f_char, K.mat("ww_fur_skinmatch", "#34343E")]
    def torso_long(p, n):
        return 1.0 if (p.z > 8.2 or (p.y > 0.5 and p.z > 6.8)) else 0.0
    def torso_short(p, n):
        if p.y < -0.5 and abs(p.x) < 1.0 and 5.6 < p.z < 8.3:
            return 0.0
        return 0.0 if torso_long(p, n) else 0.55
    furs.append(K.crystal_fur(torso, 300, 0.36, long_mats, seed=31, region=torso_long, aspect=2.4, out=0.25, down=0.9,
                              along=(0, 0.3, 0), name="ww_fur_back"))
    furs.append(K.crystal_fur(torso, 420, 0.2, short_mats, seed=32, region=torso_short, aspect=2.2, out=0.08, down=1.0, name="ww_fur_side"))
    furs.append(K.crystal_fur(torso, 140, 0.18, [f_grey, f_light], seed=33, aspect=1.5, out=0.25, down=0.9,
                              region=lambda p, n: 0.5 if (p.y < -0.5 and abs(p.x) < 1.0 and 5.6 < p.z < 8.3) else 0.0, name="ww_fur_chest"))
    furs.append(K.crystal_fur(neck, 200, 0.4, long_mats, seed=34, aspect=2.6, out=0.4, down=0.8, name="ww_fur_mane"))
    for i, a in enumerate(arms):
        # forearm tufts on the OUTER/back side only, short fur elsewhere so the arm shape reads
        furs.append(K.crystal_fur(a, 90, 0.3, long_mats, seed=35 + i, aspect=2.4, out=0.3, down=0.9,
                                  region=lambda p, n: 1.0 if (4.9 < p.z < 6.2 and (n.y > 0.1 or abs(n.x) > 0.6)) else 0.0,
                                  name="ww_fur_armlong"))
        furs.append(K.crystal_fur(a, 320, 0.16, short_mats, seed=37 + i, aspect=2.2, out=0.08, down=1.0, name="ww_fur_armshort"))
    for i, l in enumerate(legs):
        furs.append(K.crystal_fur(l, 120, 0.32, long_mats, seed=39 + i, aspect=2.4, out=0.3, down=0.9,
                                  region=lambda p, n: 1.0 if (p.z > 4.2 and n.x * (1 if p.x > 0 else -1) > -0.2) or 1.3 < p.z < 2.1 else 0.0,
                                  name="ww_fur_leglong"))
        furs.append(K.crystal_fur(l, 300, 0.17, short_mats, seed=41 + i, aspect=2.2, out=0.08, down=1.0, name="ww_fur_legshort"))
    furs.append(K.crystal_fur(tail, 380, 0.55, [f_black, f_char, f_grey, f_light], seed=43, aspect=3.0, out=0.9, down=0.55,
                              along=(0, 0.6, 0), size_fn=lambda p, n: 1.4 if p.z < 4.0 else 1.0, name="ww_fur_tail"))
    hb = [o for o in head["Body"] if o.name.startswith("wwh_head")][0]
    furs.append(K.crystal_fur(hb, 160, 0.36, long_mats, seed=44, aspect=2.4, out=0.8, down=0.6, along=(0, 0.8, 0),
                              region=lambda p, n: 1.0 if p.y > -1.3 else 0.0, name="ww_fur_ruff"))
    K.ORGANIC = False
    return {"Body": body, "Fur": furs, "Gear": [g for g in gear if g]}


def main():
    K.reset()
    res = werewolf(SNARL)
    obs = [K.join(p, f"werewolf_{g}") for g, p in res.items() if p]
    zmin = min((o.matrix_world @ v.co).z for o in obs for v in o.data.vertices)
    for o in obs:
        o.location.z -= zmin
    K.bpy.context.view_layer.update()
    info = ", ".join(f"{o.name.split('_')[-1]} {K.tris(o)}" for o in obs)
    print(f"[werewolf] {sum(K.tris(o) for o in obs)} tris ({info}), height {max(o.dimensions.z for o in obs):.1f}")
    K.export_glb(obs, os.path.join(OUT, "werewolf.glb"))
    K.bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "werewolf.blend"))
    sc = K.bpy.context.scene
    # neutral grey studio like the design sheet (no studs: the user wants realistic, not blocky)
    views = (("front", 0, 4), ("q34", -35, 8), ("left", -90, 3), ("right", 90, 3), ("back", 180, 5)) if SHEET else \
            (("q34", -35, 8), ("front", 0, 4), ("left", -90, 3))
    K.preview(obs, os.path.join(OUT, "preview"), prefix="werewolf", views=views, studs=False, size=760, zoom=1.55, studio="#6E6E78")
    hz = 9.5 - zmin
    K.preview(obs, os.path.join(OUT, "preview"), prefix="werewolf_head", views=(("q", -35, 4), ("front", 0, 2), ("side", -90, 2)),
              studs=False, size=700, zoom=1.4, focus=((0, -1.7, hz), 2.6), studio="#6E6E78")


main()
