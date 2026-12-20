---
name: shard-beasts
description: "Builds the user's own low-poly 'shard fur' monsters for Roblox games and videos for free in Blender with Python: faceted bodies from metaball blobs, fur made of pointed plates, branching antlers, curved horns, spikes, skull heads, robes, bracers, glowing eyes/crystals. Kit video-studio/roblox/blender/shard_kit.py, ready pack frost_pack.py (rime_warden, dawn_elk, hollow_stag, glacier_brute, shard_crawler). Use when the user wants a frost/fantasy monster, boss, mount or NPC model for Roblox, a variation of an existing creature, or a reference model 'but not 1:1'."
---

# Shard Beasts: own frost/fantasy monsters, built in code

Studied 2026-12-20 from a 21-second TikTok the user sent (AI-made Roblox monsters: a hooded antler shaman, a white spirit stag,
a skull-faced antler beast, a horned frost brute, a spiked bone lizard). **We copy the LOOK and the techniques, never the models.**
Every creature gets at least 3 visible changes (silhouette part, accessory, colour/glow, name). Show previews before use.

## 1. What makes the look work
- **Big silhouette first:** one oversized feature per creature (antlers, horns, spine spikes, tail, staff). It reads at 50+ studs.
- **Shard fur:** hundreds of chunky pointed plates hanging DOWN over a faceted body. 2–3 shades of the same colour. Fur only in
  zones (shoulders, mane, cuffs, shins); bare skin elsewhere shows the anatomy.
- **Palette:** 1 dark base (navy/slate), 1 light fur (white/ice), 1 material accent (bone, gold, iron, leather), 1 GLOWING accent
  (eyes, crystals, runes). Max ~6 colours.
- **Faceted low-poly**, flat shading, studs material added in Roblox Studio afterwards (see roblox-creatures §4).
- **Grounded poses:** quadrupeds with heavy front, brutes hunched with long arms, casters tall and narrow.

## 1b. Detail checklist (v2, 2026-12-20: user called v1 "low quality" and wanted detail like the video)
Close-up study of the reference showed what v1 was missing. Every creature needs ALL of these:
- **Crystal-pyramid fur** (`crystal_fur`): chunky 4-sided crystals, width about equal to length, sorted bottom to top so
  rows overlap. Size zones: big mane/shoulders 1.0-1.3, body 0.6-0.9, tiny face mask 0.3-0.45, long mane/beard aspect 2.4-2.6.
- **Real anatomy under the fur**: chest, pecs, abs, lats (brutes); chest, belly, haunches (quadrupeds); knees, hocks,
  fetlocks; hands with 4 fingers + thumb; toes; claws; cloven hooves. One `blob` per part.
- **A readable face**: brow ridge (angry = wedges tilted down towards the nose), sockets with glowing eyes placed by
  `eye_on()` (ON the surface, never guessed inside the head), nose pad + nostrils, teeth/tusks, ears (`leaf`, double-sided).
  Keep fur off eyes and muzzle (region by y/z). Check the face close-up (`FACE` dict gives `<name>_face_close.png`).
- **Gear with sub-details**: `strap_wrap` (bands + `buckle` frames), double belts, diagonal chest strap, `chain`, rings,
  `skull` trinkets, cloth `leaf` strips, wrapped staff, lantern with cage bars.
- **Glow accents**: eyes, crystal tips, runes on the skin (`surface_line`), gems, halo with orbiting crystals.
- **Studs** (`apply_studs`, automatic in `preview()`): fine Roblox studs on every non-glowing material.
- **3 MeshParts**: Body / Fur / Gear, each under 20,000 tris (Roblox limit per MeshPart); builders return a dict.

## 2. Kit (video-studio/roblox/blender/shard_kit.py)
| Function | Makes |
|---|---|
| `blob([ell(), cap(), ball()], name, mat, tris_target)` | body part from metaballs, decimated to faceted low-poly. **One blob per body part** (torso, head, each limb) or they melt into a lump |
| `shards(base, count, length, width, mats, region=fn, down, out, along)` | shard fur on a mesh; `region(p, n)` returns 0..1 per surface point |
| `antler(base, dir, length, r, ..., depth, spread, rise)` | branching antler; low `rise` + sideways `dir` = wide antlers |
| `horn(...)`, `tube(points, radii)`, `curve_pts(start, dir, len, bend)` | horns, tails, staffs, snouts (radius 0 = sharp tip) |
| `spike`, `box`, `ring` (bracers, belts, halos), `ico` (eyes, crystals, skulls) | details |
| `join(parts, name)`, `ground(ob)`, `export_glb([ob], path)` | one mesh per creature, feet on Z = 0 |
| `preview([ob], dir, focus=(centre, size))` | 4 stills (or a close-up) on a Roblox-like baseplate, studs on (Cycles CPU, no GPU needed) |
| `crystal_fur`, `eye_on`, `on_surface`, `surface_line`, `leaf` | v2: crystal fur, eyes on the skin, runes, ears and cloth strips |
| `strap_wrap`, `buckle`, `chain`, `torus`, `skull` | v2: gear details |
| `apply_studs`, `studs_image(path)` | Roblox studs look + PNG tile (usable for a MaterialVariant in Studio) |
Materials: `mat(name, "#hex", emit=6)` → emit > 0 = glow part (set to Neon in Studio).

## 3. The pack (frost_pack.py) — our own variations
**2026-12-21: the user kept only rime_warden + glacier_brute (and werewolf.py). dawn_elk, hollow_stag, shard_crawler
were removed from frost_pack.py at the user's request; their rows below are history (code in git before commit "keep only").**
| Name | Changes vs. the reference type | Tris | Size (studs) |
|---|---|---|---|
| rime_warden | crystal antlers, pointed hood with arch opening and TWO glowing eyes, hook staff with caged lantern and cloth tails, skulls plus rune stones | ~11.9k | 18 tall |
| dawn_elk | golden antlers with burr and glowing tips, gold rune swirls, halo with 5 orbiting crystals, cloven hooves with gold anklets, forehead gem | ~15.7k | 17 tall |
| hollow_stag | purple eyes, glowing icicles, skull with cracks and upper/lower teeth, dark spine ridge | ~16.5k | 15 tall |
| glacier_brute | horns sweep back with glowing tips, tusks, angry brow, fur face mask, leather wraps with iron buckles, chain ending in a crystal | ~19.2k | 14 tall |
| shard_crawler | ice-crystal spine of mixed heights, rib plates, plated segmented tail with glowing double stinger, angular skull head | ~7.6k | 9 tall |

Run (cloud: pip bpy, see roblox-creatures §3):
```bash
python video-studio/roblox/blender/frost_pack.py OUT_DIR                # all 5 → OUT_DIR/*.glb, frost_pack.blend, preview/ (about 4 min)
python video-studio/roblox/blender/frost_pack.py OUT_DIR glacier_brute  # one creature
```

## 4. Making a new creature (recipe)
1. Ask the user: role (boss/enemy/mount/NPC), size in studs, mood, humour none/light/strong only if it is for a story.
2. Pick an archetype from the pack and change ≥ 3 things (feature shape, accessory, palette/glow, proportions). Name it.
3. Copy a builder in frost_pack.py → new function, register in `BUILDERS`. Coordinates in studs, front = −Y.
4. Build → look at ALL 4 preview angles. Typical fixes (all found 2026-12-20):
   - head hidden in the mane → move head forward/down and limit mane `region` to behind the head
   - limbs melted into the torso → separate `blob` per part
   - fur looks like hair strands → shorter plates, width ≈ 0.8 × length, `out` 0.25–0.35
   - antlers straight up → sideways `dir` (1.3–1.6 on X) and `rise` 0.35–0.5
   - tail goes into the ground → rotate the other way (+X rotation turns +Y upward)
   - creature not centred in the preview → `view_layer.update()` before reading `matrix_world` (done in preview())
   - `mesh.materials.clear()` resets every face to material 0 → never clear after joining
   - generated image comes out black → set `colorspace_settings` BEFORE writing pixels; Mix node colour sockets are inputs[6]/[7], output[2]
   - eyes invisible → use `eye_on()`; close-up focus must add the ground shift (SHIFT dict in frost_pack.py)
   - editing a long builder by slicing the file once duplicated functions → after edits run grep -n "^def " frost_pack.py
5. Show the user the 4 stills (and a lineup). Only after OK: rig + idle (roblox-creatures §1.5) and import (roblox-creatures §4).
6. Stay under 20k triangles per MeshPart (Body/Fur/Gear).

## 4b. Honest gap to AI image-to-3D models (2026-12-20)
Side by side with the reference, v2 matches the style (crystal fur, studs, gear, faces), but AI-sculpted meshes still
have smoother organic anatomy and more dynamic poses. Ways to close it: more blob elements per muscle, posing (head
turned, one leg forward), or image-to-3D for the base body (costs credits, ask first) plus our kit for fur, gear and cleanup.

## 4c. Faces and smooth bodies (v3, 2026-12-20)
User feedback: liked ONLY the glacier_brute v2 face; all other faces were "ugly", and the bodies looked like "odd blocks"
compared with the AI models (smooth, real-animal shapes). What worked / what we changed:
- **The liked face (brute v2)**: heavy brow plates in skin colour, SMALL intense glowing eye slits inside dark sockets,
  a chunky nose pad, a beard, crystal fur that FRAMES the face (forehead, cheeks, behind) but never covers it.
  That face is kept as it is in frost_pack.py (marked "v2 face kept on purpose").
- Heads for the others are now `loft()` heads (clean symmetric cross-sections) instead of metaball potatoes.
- Eyes: dark socket SUNK into the head (`loc - n*0.1..0.16`) + glowing slit in front (`loc + n*0.06`), else the socket hides the eye.
- Brows must sit ON the skin (`on_surface` for both ends, pushed slightly inward), never floating boxes; same colour as the head.
- `--organic` (`K.ORGANIC = True`): finer metaballs, 2.5x triangles, no jitter, smooth shading by angle, subdivided lofts.
  Removes the blocky facets; the Body part grows to about 17k tris (still under 20k).
- Honest limit: code-built bodies stay simpler than AI-sculpted ones. The video's models were almost certainly made with
  image/text-to-3D. Cheapest test found (2026-12-20, Higgsfield, price check only): Hyper3D Rodin Gen-2.5 Fast text-to-3D
  = 3 credits; Meshy image-to-3D = 20; Meshy 6 text-to-3D = 25. Always ask the user before spending credits.
  Plan for AI bodies: generate the base body → creature_cleanup.py (palette, mirror, size) → our kit adds fur, eyes, gear, studs.

## 4d. AI body test (2026-12-20, user approved 3 credits) — RESULT: big jump in quality
- Model: Higgsfield `hyper3d_rodin_v2_5_fast_text_to_3d`, tier `Gen-2.5-Low` (same 3 credits as the default tier),
  material `Shaded`, mesh `Auto` → 20,000 tris, textured GLB in about 1 minute. Prompt = OUR design (dawn_elk), not the reference.
- Result: real animal anatomy, a nice face, leaf-like fur, gold antlers, glowing runes, anklets. Far better than code-built bodies.
- Roblox pass with our kit:
  `creature_cleanup.py elk_ai.glb out/dawn_elk_ai --tris 14000 --height 17 --palette F6F3EC,D9DDE7,B8BDC8,D4A24E,9C6B34,2E2A33,FFE08A --glow FFE08A`
  → 14.6k tris, flat palette, mirrored, 17 studs tall, rune colour glowing (Neon). Saved in video-studio/roblox/models/.
- Notes: baked shading makes k-means colours grey → always pass `--palette` with the design colours. Decimating + mirroring
  loses part of thin rune swirls (only the circle stayed); if runes matter, keep more tris or add them with `surface_line`.
- Best workflow from now on: our design prompt → AI base body (ask before credits) → creature_cleanup → kit extras
  (eyes, crystal fur, gear, halo) → preview with studs → user OK → rig + Roblox import.

## 4e. Face detail rounds (v4, 2026-12-20) — user: "stay with OUR models, much more face detail, redo until perfect"
Tools added: `decal` (shapes painted on the skin: nose pads, nostrils, sockets, scale plates), `blade_mark` (tapered
glowing markings), `eye_detail` (almond iris + slit pupil + glint + eyeliner wing + optional upper lid + optional socket),
`--faceonly` (renders only the two face close-ups, about 3x faster for iterating), `K.smooth(head, subdiv=1, angle=32)`
(smooth heads that keep crisp armour edges).
What each round fixed (check `<name>_face_close.png` + `_face_front.png` after EVERY change):
- Studs were huge on faces → `apply_studs` default 7 studs per unit, strength 0.4 (fine like the reference).
- Eyes too far to the side / like stuck-on goggles → place near the front-top of the head, out_dir towards -Y, upper lid 0.35-0.45.
- Gold marks vanished on white fur → saturated amber (#FF8A1E, emit 2.5), wider blades (0.15-0.2).
- Ears hidden → longer (1.9), more sideways, keep head fur away from the ear base.
- Skull looked cute (dog with eye patches) → narrower boxy snout (squareness 3.6-3.8), angry socket shape (inner top
  corner low), raised brow ridge pressing down, OPEN maw with dark interior, fangs on the OUTER snout/jaw edge.
- Glowing eyes looked white → lower emission (3.5-4.5) on saturated colours.
- `eye_detail(socket=...)` on a narrow armoured head makes black blocks that hide the eyes → `socket=None` there.

## 5. Next steps for these models
Rig (≤ 25 bones), idle loop, export FBX, import into Roblox Studio with studs + Neon on glow parts. In videos they load as GLB in three.js.

## 4f. Heads v5 (2026-12-21) — designed heads from head_bench.py, with everything learned on the werewolf
The frost_pack snout heads are now built on the head bench and placed with `HB.place(res, loc, scale)`:
- dawn_elk → `HB.elk_face` (calm spirit-fox: closed tucked jaw, glowing gold slit eyes in a soft eye area, cupped pink
  ears, amber blade marks, smaller nose, muzzle_k 0.62); antlers moved behind the ears, gem on the forehead surface.
- hollow_stag → `HB.skull_head` (domed cranium, deep stop, flat dark orbits + hot purple pupils, thick brow ridges and
  cheek arches embedded in the bone, nasal opening, open jaw with dark floor and outer fangs, cracks).
- shard_crawler → `HB.reptile_head` (wide FLAT skull, horned brow ridges over narrow slit eyes, crest horns, cheek spikes,
  snout spike row, nostrils at the tip, open jaw with gums and fangs).
- glacier_brute keeps its v2 face (the user's favourite); rime_warden unchanged.
Rules that made the difference: build heads from planes (`loft_profile`) not blobs; eyes = narrow glowing slit in a dark
area, never a painted iris; ears = `cup_ear`; face colours = `paint_faces`; closed mouths need the jaw tucked up;
iterate every head alone on the bench (q/front/profile) before putting it on the body.
