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

## Look study with real hair (2026-12-26, pictures only; game version: next section)
For pictures and films without a triangle limit: Blender hair curves instead of leaf tufts. Method that worked:
- **Order**: head alone (3 views) → muscles as melted signed distances from joint tables → hands and feet as own finer clay → fur → props → poses. A new pose is only a new joint table. Show the user the steps (muscles, skin, fur) side by side.
- **Fur by zones**: every bone has a length for the inner and the outer side (belly .12, mane 1.3, forearm back .6, tail 1.7 at 10.5 units height). Strands lean towards one leader per lock; lock width grows with the length.
- **Short fur disappears** when the root is pushed a fixed depth into the skin: push only 6 % of the hair length.
- **Colours**: hair in moonlight looks much lighter than its number. Black fur needs values around .006 to .03, else he is grey.
- **Marking in the fur** (moon on the chest): own hair layer, short, almost no locks, else it looks like popcorn or a tooth necklace. Keep it below the jaw or nobody sees it.
- **Eyes** from the side become ovals: turn them to the front and cut the top with the lid.
- **Arena made for the game is too bright** for a dark beast: lamps .3, sky .3, glowing signs .13, then strong cold rim lights from behind.
- **Prop on a chain**: never between camera and leg; the chain must be seen until its ring.

## Game version from the hair study (2026-12-26, checked on the computer, not yet in Studio)
Private vault: `Games/RainCatcher/design/bosse_v3/wolf_studie/spiel_wolf.py` (model), `wolf_spiel/` (install package). What worked:
- **Keep the joints of the old boss** and build the new clay around them (arms, legs, trunk as own closed shapes that overlap under the fur). Then every old attack works at once and the old model stays as a way back.
- **One fur function, two uses**: the numbers of the hair study (length, direction, colour per point) paint thin strokes into the picture **and** place bent opaque locks (6 to 10 triangles). No see-through cards needed. 90,000 triangles, every mesh under 20,000.
- **Short fur as tiny locks looks like lizard scales**: make body locks at least .3 long (10.5 units height) and narrow, or leave them out and only paint.
- **Ground under long locks dark**, else every gap shines. Under a marking that can glow: dark as well, else white dots.
- **Marking as an own part** (moon locks): it can turn to Neon in the rage. Take off `SurfaceAppearance` and `TextureID` for that.
- **Hanging chain without physics parts**: points with fixed distance, solved in the rig code. Measure the stretch: pulling both ends evenly gave 2.2 times the length in fast attacks; a last pass from top to bottom gives exactly 1.
- **Test with the real motion code first**, then look at the joints from near in the wildest poses, front and back.
- **Import check**: compare centre and size of every part with a table, try four turns, refuse everything that is more than .3 studs off. Test it with imports that are wrong on purpose.

## Hair turntable for videos (26.12.2026)
- Fur needs at least 14 samples, an ACCURATE denoiser prefilter and a close camera (wolf fills the frame). With 8 samples from far away the denoiser turns the hair into plastic.
- Parent camera, lights and moon to one empty and turn that: every side gets the same rim light.
- When the camera circles inside a set, set `clip_start` and compare neighbouring frames by numbers. A single frame inside a prop is easy to miss by eye.

## He moves: skeleton, gallop, attacks (27.12.2026)
Private vault: `bosse_v3/wolf_leben/`. Measured from reference clips (numbers only, no pictures or sound taken over):
- **Sprint = gallop on four legs**, .53 to .57 s per stride. Hands land as a pair (45 to 90 ms apart), feet as a pair about .27 s later. Hips highest while the hands push, back round when the hind legs swing in, long and flat at the push-off. Tail steep, one beat late.
- **Heavy landing**: feet, hands .07 to .13 s later, deepest at .3 to .4 s, standing after 1.1 s, the tail whips last. **Jump on the spot**: crouch held .4 s, air .75 s.
- **Howl and roar need a breath first**: dip and inhale .4 s, a short stop, then head back and mouth open.
- **One skinned mesh with bones** instead of stiff limbs is the big step: back, neck, shoulders and tail bend. Compare old and new side by side at the same times, that convinces faster than words.
- **Attacks keep the times of the game table** (t = 0 warning, t = w hit): then damage and warning rings stay right.
- **Mistakes found by comparing bones frame by frame (60 fps)**: elbow flips when the arm is straight (keep its side, smooth it), fingers and toes jump at contact (smooth .05 s), a prop on a chain turns 180 degrees (carry its frame along the chain), a claw stroke over 60 degrees per frame looks like a cut (longer stroke).
- **Slow motion belongs in the air**, never over the landing. Dust in front of the face hides the best moment: keep it low and thin.

## Game version with bones for Roblox (27.12.2026, checked on the computer, not yet in Studio)
Private vault: `bosse_v3/wolf_einbau/` (read its `EINBAU.md` first).
- **Limits**: 20,000 triangles per mesh, 4 bones per point, bone names not equal to mesh names or R15 names. Import: Rig Type Custom, keep zero influence bones, do not merge.
- **One skeleton for many meshes**: it sits in one anchored part, the other parts hang on it by welds. Move only this part and set `Bone.Transform` = inverse(rest place under the parent now) * wanted place. Read the rest place from the imported model, never assume bone axes.
- **Film engine to game**: a film knows the future, a game does not. New in the game: attack before the first frame, warning cut short, freeze in the middle, attack after attack, 20 to 144 fps. Each of these broke something. Test them all in one hard test (jerk, foot slide, floor depth, NaN).
- **When a move is cut**, keep the place he has and let the rest fade; never jump back.
- **Setup script checks before it builds**: names, bone places, size, four turns, scale. Test it with faked imports (turned, small, one model per mesh, missing bone).
- **Bones only on the body.** Effect parts stay without: Roblox rebuilds skinned parts when a colour or material changes.
