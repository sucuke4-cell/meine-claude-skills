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

## 2. Kit (video-studio/roblox/blender/shard_kit.py)
| Function | Makes |
|---|---|
| `blob([ell(), cap(), ball()], name, mat, tris_target)` | body part from metaballs, decimated to faceted low-poly. **One blob per body part** (torso, head, each limb) or they melt into a lump |
| `shards(base, count, length, width, mats, region=fn, down, out, along)` | shard fur on a mesh; `region(p, n)` returns 0..1 per surface point |
| `antler(base, dir, length, r, ..., depth, spread, rise)` | branching antler; low `rise` + sideways `dir` = wide antlers |
| `horn(...)`, `tube(points, radii)`, `curve_pts(start, dir, len, bend)` | horns, tails, staffs, snouts (radius 0 = sharp tip) |
| `spike`, `box`, `ring` (bracers, belts, halos), `ico` (eyes, crystals, skulls) | details |
| `join(parts, name)`, `ground(ob)`, `export_glb([ob], path)` | one mesh per creature, feet on Z = 0 |
| `preview([ob], dir)` | 4 stills on a Roblox-like blue baseplate (Cycles CPU, no GPU needed) |
Materials: `mat(name, "#hex", emit=6)` → emit > 0 = glow part (set to Neon in Studio).

## 3. The pack (frost_pack.py) — our own variations
| Name | Changes vs. the reference type | Tris | Size (studs) |
|---|---|---|---|
| rime_warden | crystal antlers, pointed hood with TWO glowing eyes, hook staff with hanging lantern, rune stones instead of skulls | ~8.1k | 18 tall |
| dawn_elk | golden antlers with more tines, gold glowing runes, halo ring instead of star, hooves instead of claws | ~10.7k | 17 tall |
| hollow_stag | purple eyes, glowing icicles on antlers, long-snout skull with teeth | ~12.3k | 15 tall |
| glacier_brute | horns sweep back with glowing ice tips, iron spiked bracers, rope belt with crystal | ~13.3k | 14 tall |
| shard_crawler | ice-crystal spine spikes, armour plates, glowing stinger and cyan eyes | ~2.6k | 9 tall |

Run (cloud: pip bpy, see roblox-creatures §3):
```bash
python video-studio/roblox/blender/frost_pack.py OUT_DIR                # all 5 → OUT_DIR/*.glb, frost_pack.blend, preview/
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
5. Show the user the 4 stills (and a lineup). Only after OK: rig + idle (roblox-creatures §1.5) and import (roblox-creatures §4).
6. Stay under 20k triangles; aim 3k–14k.

## 5. Next steps for these models
Rig (≤ 25 bones), idle loop, export FBX, import into Roblox Studio with studs + Neon on glow parts. In videos they load as GLB in three.js.
