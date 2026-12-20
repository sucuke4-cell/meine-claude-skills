---
name: werewolf-build
description: "Builds realistic-style humanoid beasts (werewolf, wolf-man, beast-man) for Roblox games and videos in Blender with Python, free: muscular smooth body (pecs, abs, lats, deltoids), long arms with clawed hands, digitigrade legs, bushy tail, and the designed snarling wolf head from head_bench.py; fur in zones (long shaggy clumps only on back/shoulders/mane/forearm tufts/outer thighs/tail, flat short fur elsewhere, light chest). Script video-studio/roblox/blender/werewolf.py (--sheet = design sheet views, --snarl = mouth/expression). Use when the user wants a werewolf, lycan, beast-man, wolf monster or any humanoid animal creature."
---

# Werewolf build (2026-12-20, from the user's own design sheet)

The user sent a design sheet (dark charcoal/black shaggy werewolf, light grey chest/abs, pale glowing eyes,
long clawed arms, digitigrade legs, huge bushy tail, snarling heads). Built in werewolf.py.

## Recipe
1. **Head first, on the bench** (`head_bench.py wolf`): designed cross-section head (loft_profile) with cranium,
   cheekbones, STOP, brow ridge over forward eyes, boxy muzzle, nose block, separate jaw opened by `snarl`, curled lip,
   gums, fangs standing in the gums, tongue, throat, mouth floor, cheeks bridging the jaw hinge, wrinkles, ears back.
   Iterate with q/front/profile close-ups until it reads at a glance. Then `HB.place(head, loc, scale)`.
2. **Body with `K.ORGANIC = True`** (smooth metaball muscles): pelvis, waist, rib cage, pecs, 3 pairs of abs, lats,
   traps; deltoid ball + biceps + forearm bulk; digitigrade leg = big thigh forward → knee → calf back to a HIGH hock
   (z ≈ 1.75 of 10.7) → long foot → 4 toes + curved claws + pad. Arms reach the knees.
3. **Fur in zones (most important lesson)**: round 1 put long fur everywhere → "haystack", no anatomy.
   - long clumps (aspect 2.4-2.6, out 0.25-0.4) ONLY: upper back/shoulders, mane/neck, ruff behind the head,
     forearm tufts on the outer/back side, outer thighs, hock tufts, tail (aspect 3, out 0.9)
   - short fur: dense (300-420), small (0.16-0.2), FLAT (out 0.08, down 1.0), in skin-matching tones → reads as texture;
     few/scattered short shards look like specks
   - chest/belly: skin in light grey + a few light shards, so pecs/abs show
4. Colours: black #1C1C22, charcoal #2F2F38, grey #4A4A55, light #6E6E7A, chest skin #5C5C68, eyes pale amber emit 3.
5. Previews without studs on a grey studio (`preview(..., studs=False, studio="#6E6E78")`); `--sheet` for 5 views.
6. Roblox: Body ≈ 19k, Fur ≈ 13k, Gear ≈ 2.4k tris → 3 MeshParts, each under 20k.

## Known limits / next steps
Code-built fur is stylised clumps, not photoreal strands (true strand fur cannot run in Roblox anyway; AAA look there
comes from textured cards/normal maps). Next: rig (≤ 30 bones: spine 4, neck 2, head, jaw, arms 4×2, hands, legs 4×2
digitigrade, tail 4), idle/roar animations, Studio import.
