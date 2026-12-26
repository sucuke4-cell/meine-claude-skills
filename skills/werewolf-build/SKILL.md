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

## v2 after user feedback (2026-12-21): "eyes look painted on, muzzle too long, fur too spiky — make it 1:1 like my sheet"
- **Eyes**: `eye_style="white"` = narrow pure-white glowing almond (h ≈ 0.055 of w 0.23, tilt 18-20, emit 4.5), NO pupil,
  dark almond eye area around it, light grey 'eyebrow' spot above each eye (wolf marking). If pupils do not work, white.
- **Muzzle**: `muzzle_k=0.5` → `K.squash_y(parts, -1.15, k)` shortens everything in front of the stop (teeth/lips move along).
- **Face colours**: paint the head's OWN faces (`K.paint_faces`) – lower muzzle + cheeks grey – instead of decals
  (decal fans on curved, subdivided heads come out patchy).
- **Fur**: `K.soft_fur` = flat wide curled leaf tufts lying on the body (6 tris each). Body tufts: out 0.03, curl 0.08,
  size 0.17-0.2 (texture); long tufts out 0.12, curl 0.2-0.25 only on back/shoulders/neck/forearms/thighs; tail out 0.6.
  Too much `out`/`curl` = fur coat that hides the muscles. Keep Fur under 20k tris (≈ 2,500 tufts).
- **Chest**: `paint_faces(torso, chest_mat, region)` light grey chest/belly + only a few light tufts.
- **Proportions** (sheet): lean, narrow waist (0.88), sinewy long arms (upper 0.4 / fore 0.34), not a gorilla.
- `head_bench.py sheetwolf` = the head alone for fast checks.
- **Ears** (user 2026-12-21: "they look like a leaf"): `K.cup_ear(base, up, opening, height, width, depth, ...)` = thick
  cupped ear: outer shell bulging BACK (fur colour) + shallower dark hollow facing forward-outward + light soft_fur tufts
  inside + fur at the base. Never flat `leaf` ears for mammals. Check with the `backq` head close-up.

## Look study with real hair (2026-12-26, pictures only, never for Roblox)
For pictures and films without a triangle limit: Blender hair curves instead of leaf tufts. Method that worked:
- **Order**: head alone (3 views) → muscles as melted signed distances from joint tables → hands and feet as own finer clay → fur → props → poses. A new pose is only a new joint table. Show the user the steps (muscles, skin, fur) side by side.
- **Fur by zones**: every bone has a length for the inner and the outer side (belly .12, mane 1.3, forearm back .6, tail 1.7 at 10.5 units height). Strands lean towards one leader per lock; lock width grows with the length.
- **Short fur disappears** when the root is pushed a fixed depth into the skin: push only 6 % of the hair length.
- **Colours**: hair in moonlight looks much lighter than its number. Black fur needs values around .006 to .03, else he is grey.
- **Marking in the fur** (moon on the chest): own hair layer, short, almost no locks, else it looks like popcorn or a tooth necklace. Keep it below the jaw or nobody sees it.
- **Eyes** from the side become ovals: turn them to the front and cut the top with the lid.
- **Arena made for the game is too bright** for a dark beast: lamps .3, sky .3, glowing signs .13, then strong cold rim lights from behind.
- **Prop on a chain**: never between camera and leg; the chain must be seen until its ring.
