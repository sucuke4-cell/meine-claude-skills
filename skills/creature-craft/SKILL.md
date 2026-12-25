---
name: creature-craft
description: "Builds animals and monsters with real anatomy instead of blocks for the user's three.js story videos — horse (barrel body, arched neck, long head with muzzle and nostrils, strand mane and tail, jointed legs with hooves, saddle and bridle), wolf, dog, fox, bear, cat (snout, ears, ruff, fluffy tail, paws), birds (crow, owl, songbird with flapping feathered wings), dragon (horned head with jaw and teeth, spine spikes, membrane wings, belly plates, tail spade, glowing eyes), ghost (flowing sheet with wavy hem and glow) and troll (tusks, big nose, long arms, club), all animated via creature_kit.js. Also keeps dark and night scenes READABLE (bright_check.py + lighting rules). Use whenever a story has an animal, creature or monster, when the user says an animal looks like blocks, weird or fake, and whenever a scene is at night, in a cave, spooky or dark."
---

# Creature Craft — animals & monsters with anatomy, scenes you can actually see

Tools: `video-studio/shared/creature_kit.js`, `video-studio/shared/bright_check.py`. Test scene: `episodes/_creatures`.

## Why (user feedback, 2026-11-29)
"The horse in the headless-rider story was almost only blocks and looked weird" and "some stories are so dark you can't see properly".
Measured: rider1 average luma 46, yaga1 29 (too dark) vs fish1 86, garden1 82 (fine).

## Style decisions by the user (2026-11-29)
- **Small animals (dog, cat, fox, birds, rabbits …) stay in the BLOCK style** (`life_kit.dog`, the avatars `animal` option) — the round detailed version did not look good on them.
- **Big animals (horse) and monsters/creatures get the detailed anatomy** from this kit.
- **Not everything round.** Only round blobs looks fat. Mix shapes: cylinders/tapered limbs for barrel, neck and legs, angular 6–7-sided torsos for trolls/ogres, spheres only for joints, muzzles, eyes and muscle accents. Keep bodies slim (scale the width to ~0.8 of the height).

## Anatomy rules (what makes an animal read as that animal)
1. **Masses, not boxes.** The body is overlapping ellipsoids (chest, barrel, rump/belly), the neck a tapered cylinder that is deeper than wide, legs taper from a muscled top to a thin lower leg.
2. **Joints are visible.** Shoulder/hip muscle → knee/hock ball → thin cannon → fetlock → hoof/paw. Legs bend at the knee when walking (front and back bend opposite ways).
3. **The head carries the identity.** Horse: long face, soft dark muzzle, nostrils, cheek, ears, forelock. Wolf/fox: pointed snout + black nose, triangle ears with pink inside, ruff. Cat: short face, whiskers. Dragon: long snout, jaw with teeth, brow ridges, horns.
4. **Eyes with life.** White + iris + pupil + white shine dot (`eye()`), placed on the side for prey animals (horse), more forward for predators; monsters get glowing eyes (`glow`).
5. **Hair and fur as strands.** Mane, tail, forelock, ruff and feathering are bundles of tapered curved strands (`strands()`), never a stack of boxes; coats get the fine-stroke `furTex` (low contrast, otherwise it looks spotted).
6. **Secondary motion.** Tails and manes sway, heads nod, ears/tails react; wings flap; ghosts' hems ripple. Everything is a pure function of `t` (deterministic).
7. **Silhouette test.** Look at a black silhouette of the creature: if you cannot tell what it is, fix the head/ears/tail first.

## Builders (front = +z, origin on the ground, `g.userData.update(t, pos, yaw, dist, mode, k)`)
| Builder | Modes | Notes |
|---|---|---|
| `horse2(color, {seed, mane, eyes, saddle, blanket, socks, feathers, muzzle})` | `gallop`, `walk`, `rear`, `stand`, `graze` | drop-in for `life_kit.horse` (same `userData.saddle/head/body`, same update) — `saddle:false` for a wild horse |
| `beast({kind:'wolf'|'bear', color, belly, eyes, seed})` | `trot`, `run`, `sit`, `howl`, `stand` | big/monster-like beasts only (werewolf, bear); small animals → block style |
| `bird({kind:'crow'|'owl', color, eyes})` | `perch`, `fly` | only for a big magical/creepy bird; everyday small birds → `life_kit.birds` / block style |
| `dragon({scale, color, belly, wing, eyes, wingSpan, neck, headPitch})` | `stand`, `walk`, `fly`, `roar` | `userData.jaw` opens on roar; `userData.neck` = 5 joints; head local +y = snout, origin = top of the skull |
| `ghost({scale, color, glow})` | `float`, `boo` | has its own point light, noBlock |
| `troll({scale, color, cloth, eyes})` | `stand`, `walk`, `smash`, `roar` | club in the right hand |
Always call `rimShade(creature)` (light_kit) so dark coats get a rim and don't melt into the background.

## Readable darkness (night, caves, storms, spooky)
- **Dark ≠ black.** Night = blue tint + contrast, not low exposure. Faces and creatures in the centre must stay readable.
- Use `night = 0` with `mood: 'night'` (the `night = 1` env dimming made rider1 and yaga1 too dark) and add light where the story is: a moon key, warm practicals (lanterns, windows, fire), a soft fill near the camera, rim light on silhouettes.
- Dark animals (black horse, black cat, crow) need a lighter coat value (0x2a2228–0x3a3038 instead of 0x1a1414), a rim light and a fill light near the camera.
- Glowing eyes and lit windows are the accents — they only work if the rest is not pitch black.
- **Check:** `python3 shared/bright_check.py out/<ep>.mp4` (runs automatically in `render_queue.sh`). FAIL when the average frame luma < 60 or > 30 % of the seconds have a centre < 55. Fix the listed seconds before delivery (brighten the lights, then RANGE re-render).

## Checklist
- [ ] No animal/monster is made of boxes; head, ears, eyes, mane/tail/fur read in silhouette.
- [ ] Legs have joints and bend correctly when moving; tail/mane sway.
- [ ] `rimShade` on every creature; dark coats lifted; glowing eyes only for magical creatures.
- [ ] `bright_check.py` = OK.

Related: `object-craft` (props and buildings), `fine-details` (hair, grade), `living-worlds` (background life), `motion-director` (movement), `glitch-guard`.

**Built-in night lift (2026-11-29):** `story_kit.finish` now lifts dark moods automatically — `mood: 'night'|'whisper'` → exposure ×1.25 + gamma 0.78 in the grade, interiors ×1.15 / 0.86, a soft camera fill light, and a brighter blue-moonlight `night` mood in light_kit. Override per shot with `finish(..., { lift, liftGamma, camFill })`. Tested on rider1/yaga1 stills: shadows open up, lit windows and eyes still pop.

## Dragon lessons (dragon1, 2026-11-30)
- The kit dragon had a **giraffe neck with the snout pointing at the sky** (every neck joint -0.12 cancelled the base tilt, head pitch 0.9). Fixed in the kit: S-curve `neck: [0.1, -0.05, -0.12, -0.15, -0.2]`, `headPitch: 1.9` (snout forward, a bit down). Check any creature with a 3-angle test sheet (`episodes/_dragontest`) before using it in a story.
- **Never film a dragon head-on in a close-up**: the snout hides the whole face. Use a 3/4 profile (camera 60–100° off the snout direction), a bit above the head, ~6 m away, and stage the dragon so that this side faces the open side of the set.
- Hats / props on a creature head: compute the real "up" in head space every frame (`v3(0,1,0).applyQuaternion(head.getWorldQuaternion().invert())`) — the head pitch changes with the pose. For the dragon the head origin is the top of the skull (offset ≈ 0).
- A creature talking: open `userData.jaw.rotation.x` (−0.12 … −0.34) while its line plays; the dragon's mouth carries props too (paper, a loaf) via `jaw.localToWorld`.
- Any pose you set on a joint (neck lift for a sneeze) must be set in EVERY frame, not only in the scene that uses it (frames render out of order in parallel workers).

- **Moving dragons:** use the `dragon-motion` skill (`shared/dragon_moves.js`, `dragonMove(...)`) instead of `userData.update` — varied idle, lizard walk, flap with folded upstroke, takeoff/landing, roar with anticipation.

## Pet moves (meme1 "karate cat", 2026-11-30)
- `beast()` (wolf/dog/fox/bear/cat) now has `userData.update(t, pos, yaw, dist, mode, k)` modes **rear** (on the hind legs, karate guard), **punch** (rear + paw jabs), **kick** (rear + one hind leg high), **loaf** (lying with folded paws, sleeping), **lick** (sit + licks a raised paw). Pass `pos` every frame in rear/punch/kick (the pitch lifts the body). Test sheet: `episodes/_cattest`.
- Decision log: SMALL animals stay block style. A pet that must act like a person (karate, talking, flexing) = block avatar with `animal: { kind: 'cat' }` (ears, muzzle, tail; face decal still acts) at scale ~0.2; the karate poses are in `episodes/meme1/scene.js` (`KA.guard/punch/kick/sleep`). Make its tail bigger (`P.tail.scale`) when a story needs it (stepped on).

## Hare / Feldhase (hare1 "Patrick" meme remake, 2026-12-02) — `shared/hare_kit.js`
`hare({ seed, scale })` (metres, upright ≈ 0.8 m incl. ears) + every frame `h.userData.pose({ up, groom, headYaw, headPitch, chew, sniff, earL, earR, legPh, hopY, lean }, t)`. Model check scene: `episodes/_haretest`.
What makes it read as a HARE (not a rabbit, not a chocolate Easter bunny) — learned in 4 still rounds:
- Colour: greyish tawny `#9e8a70` with dense SHORT speckle strokes (black tips + cream flecks, 16k strokes, repeat 2×). A warm `#9a7148` base + the default grade (vibrance 0.42) looked orange/chocolate → for real animals use `setupStage(…, { vibrance: ~0.12, contrast: ~0.16 })`.
- Ears very long (≈ 1.5× the head+neck) with a BLACK TIP cap; inner ear pink-grey with veins, no white flecks (looked like salami).
- Eyes: big, dark brown, almost no white, sitting INSIDE the head outline on the sides (a white sclera = googly cartoon eye). Pale ring around the eye.
- No white jaw/chin pad seen from the front — it reads as a cartoon smile. Keep the muzzle the fur colour.
- Body tall + slim (sx 0.78), front legs long + thin (tripod meme pose: paws on the seat), big haunches + long hind feet.
- Close-ups INTO the animal ("nose on the lens"): hang the camera off the head (`headWorld + forward * dist`, dist ≥ 0.128 m at scale 1.08) instead of moving camera and animal separately — otherwise the camera ends up inside the body. Use a pure `pose(t)` function so the camera can be pinned to the head position at a fixed time (render workers are out of order). Heavy blur there: BokehPass aperture 0.12, maxblur 0.07 (0.02/0.03 was invisible).

## Talking animal with HUMAN LIPS (pigeon1 "Mommy" meme, 2026-12-02) — `shared/pigeon_kit.js`
- `pigeon({ seed })` (front-facing chubby city pigeon, iridescent neck, wing bars, tan boots) + `pose({ open, wide, smile, lashes, blink, headTilt, headNod }, t)`; `g.userData.mouth` = lips anchor for screen overlays.
- `lips({ scale, color })` is reusable on ANY animal: extruded cupid-bow upper + full lower lip, dark mouth, teeth, tongue; `set(open, wide, smile)`.
- Lip-sync from the REFERENCE audio: faster-whisper word timestamps + librosa RMS at 30 fps (voice.json) → mouth open only inside words, `o/u` → rounder (wide −0.7), `e/i` → wider.
- Lessons: lips must sit ON the face surface (head radius → z), not at the head/neck seam (v1 was half inside the neck sphere); warm key light + grade turn natural lip colours orange/red → use mauve-pink 0x9c5c68; eyelids as thin feather caps read as angry brows if thick; keep the last close-up wide enough for both eyes.
- Screen overlays (captions word by word, hearts, glitter, pink flashes) are drawn on a 2D `<canvas id="fx">` ABOVE the WebGL canvas — render.mjs screenshots the whole page, so DOM overlays are in the frames and are simpler than 3D sprites.

## Talking PETS for stories (pets1 "Pets Can Talk… on Christmas Eve", 2026-12-03) — `shared/pet_kit.js`
- `talkingDog({ old, cat, fat, color, collar })`, `talkingParrot()`, `talkingFish()` (in a glass bowl), `talkingHamster()` (in its wheel): block-style pets (user rule) + human lips + a face that acts.
  Every frame: `pet.userData.pose(t, { mode: 'sit'|'stand'|'lie'|'trot', open, wide, smile, sad, angry, sleepy, blink, headX/Y/Z, wag, flap, run })`.
- Lips from the real voice: `visMouth(stage.visemes, VO, ['key1','key2'], t)` → `{ open, wide }` (visemes.json from build.sh) — spread it into pose().
- Sad brows = INNER ends UP. With the sign flipped the old dog looked angry in every goodbye shot — check brows on the first stills.
- Close-ups of pets: do NOT use frameOn on a tiny face (it pads the box to ~1 m → the pet comes out small in a wide shot). Use an explicit camera on `pet.userData.mouthP()` (pets1 `petCam`: distance ≈ 2.4–2.6 × pet scale, look a bit above the lips).
- Dark-coated dogs at night: coat ≥ 0x6a5a52 or they turn into a black hole next to bright snow.
- Snow characters at night: emissive on snow ≥ 0.15 + bloom 0.45 + the camera fill light = glowing white blobs. Keep snow emissive ≈ 0.06 and night bloom ≈ 0.32 (snow1 lesson).

## Smooth sculpted humans with MARCHING CUBES (chad1, 2026-12-04) — `shared/chad_kit.js`
- Separate spheres per muscle look like a lumpy action figure. `MarchingCubes` metaballs melt them into one skin: torso with pecs, abs, lats and V-taper reads well even close up.
- Tuning that worked: isolation 80, subtract 70 (three's default 12 blends ~2.8 r → one sausage); limbs = many balls along a line, spacing ≈ 0.45 r (single balls = beads); a separate finer volume for the head (res 72, half 0.17 m); eye sockets/mouth = negative balls.
- Limits: faces stay "clay/sculpture" — fine for stylised edits, NOT photoreal. For a real photo look (e.g. B&W "gigachad" edits) the user must choose AI images (credits) — ask, don't promise.
- Portrait framing: the visible WIDTH is 9/16 of the height → a face close-up needs ≈ 1.1 m at fov 30 (0.6 m showed only the nose). Lights in this rig: SpotLight intensities ≈ 5–9 (50–90 blew everything out).

## Standing block cat for meme remakes (cat1 v2, 2026-12-04, user: "more details, not fully 1:1")
- Compare side by side with the reference at the SAME times (strip of 12 frames, reference on top, ours below) before rendering — that showed every gap at once.
- Cat ≠ block human: legs scaled to 0.5 (and lower the avatar), a flattened fur belly sphere, fur-strand canvas texture on all fur materials, whiskers, a segmented tail.
- Meme gestures are rarely symmetric: one arm wide with spread fingers while the other stays bent; "thinking" = hunch forward (bodyX ≈ 0.3) + paw over the mouth; the ending turn ≈ 0.85 rad with the near arm swung far out.

## New kits from the trend batch (2026-12-04)
- **penguin_kit.js** `penguin({ seed, scale, tie, scarf, hat:'cap'|'headband', glasses })` — round body with a white belly that sits IN FRONT of the
  body (belly z ≥ body front + 0.04, else it z-fights / hides), face patch, eyes with lids (`lid` 0..1 = deadpan), hinged beak (`open` from
  `visMouth()`), flippers, feet. `pose(t, {waddle, slide, sit, lookUp, turnHead, flapL/R, brow, bob})`. Forward = +z: a walker with
  rotation π walks to −z, so put the camera AHEAD of it (−z side) or you film its back (penguin1: half the first stills were backs).
- **Monkeys**: `makeBlockAvatar({ skin: FACE colour, animal:{ kind:'monkey', fur, inner, light }, shirt:'fur', chest, hands })` — fur cap around a
  light face, side ears, curled tail. `shirt:'fur'` = plain fur torso (no zip), `hands` = palm colour on the forearm band. Hide shoe laces.
- Small characters (kids, babies, monkeys at scale 0.15–0.25) in a big set: shrink the set, not the camera skill — rocks/hay/props must be in
  THEIR scale, and they sit on the ground (`y = −1.75 × scale` with legs −1.5), not on 3 m rocks (punch1 v1: invisible).

## Scarecrows (scarecrow_kit.js, scare1 2026-12-06)
`scarecrow({H, coat, hat, beanie, empty, tilt, glow, eyes})` — post + crossbar, burlap sack head with a canvas face (button or X eyes, stitched mouth), plaid shirt or coat, straw tufts, rope ties. `g.userData.update(t, lookPos, k)` sways and turns the head toward `lookPos` (k = 0..1) — heads that slowly follow the hero are the creepiest effect and need no violence. `cornfield({x0,x1,z0,z1,path,clear,seed})` makes instanced corn with a walking path and clearings. Hats/beanies added to block avatars have no reference: find them by exact material colour to hide them.


## Dogs for block-avatar stories: dog_kit.js (2026-12-09)
`makeDog({old, seed, scale, round})` in shared/dog_kit.js matches the block avatars: **blocky is the default** (the user preferred it), `round:true` for a soft look. Scale 0.82 sits right next to a 0.3 avatar (1.68 m). `userData.pose(t,{sit,lie,walk,wag,tilt,look,headDown,brows,tongue,tired,sleepy})`, `headP()`, `legs[i].hip/knee` (paw lift: hip.x −1.05, knee 0.35), `tag`. Close-ups of a paw or a hand on a post: frame from the side, wide enough to show who does it — a tight insert from behind only shows an arm.

## One skin instead of single balls (2026-12-25, bosses)
Bodies and faces of bosses are modelled as clay: distances in a grid, pieces melt, cuts get a lip or a rim, one closed skin comes out. Full method, table "which method for which part" and mistakes with tests: `vfx-meister/references/boss-models.md`.

## Attacks look stiff?
Read `references/skeleton-motion.md` first: real bones instead of rigid parts, order of a hit, planted feet, gaits, cameras and the strip check.
