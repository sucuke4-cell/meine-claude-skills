---
name: wordless-action-film
description: Makes action short films WITHOUT words (about 60-90 s, Roblox block figures, film light, one small object, one big fight) with the user's own characters and stories, in the style family measured from three reference films. Holds the story recipe, a beat table with seconds, the exact hit recipe (wind-up, two-step comic impact frames, slow flight, dust), camera, light and sound rules, a kit (video-studio/film_rt/action_kit.js, or video-studio/blender_film for Blender) and a measuring tool (video-studio/shared/action_check.py). Use when the user wants a fight film, an epic or anime-like Roblox short, 'genau so was' like One Bowl, Last Stop or Hedge Knight, impact frames, slow motion hits, or a video that works without a narrator. Not for narrated stories (story-video-studio) and not for effects inside a Roblox game (roblox-vfx).
---

# Wordless action film

**Never a copy.** The references teach technique only. No character, place, object, story, name, music or watermark from them.
Own hero, own object, own place, every time. Measured numbers and scene notes: `references/analysis-2026-12-23.md`.

## Order of work
1. **3 own ideas**, recommend one (idea test below). Ask the user about humor (none / light / strong) before the script.
2. **Beat table with seconds** (template below). Retell test: can someone who saw it once, with the sound off, tell it in 2 sentences?
3. **6-8 preview pictures**, show them, wait for the OK.
4. **Short preview** of the first big hit (about 8 s), wait for the OK.
5. Build, measure, look, mix, `ship-gate`, send.

## Idea test (all five must be yes)
- One small object everybody understands (food, toy, letter, instrument) and the hero cares for it in the first 5 seconds.
- The enemy hurts the OBJECT first, not the hero. That is why we want the fight.
- Hero small, enemy big, both readable as black shapes: test it, impact frames show nothing else.
- The object or the room gives the hero the power for the last hit.
- The last picture answers the first one, something is changed.

## Beat table for 75-90 s (scale it for 60 s)
| seconds | beat | cuts per 10 s | light | sound |
|---|---|---|---|---|
| 0-8 | hero + object, calm. In a vertical short put ONE moving, strange thing in the first second | 3 | warm | -28 dB, room sounds |
| 8-16 | threat appears behind the hero or in the door | 4 | warm, colder edge | goes thin |
| 16-24 | object is hurt, hero's face, first hit | 5-6 | tips over | first loud hit |
| 24-45 | fight in 2-3 steps, each in a new place, one long shot of 4-8 s | 5-10 | cold or neon | -13 to -17 dB |
| 45-55 | hero loses, on the floor, close on the eyes | 3-5 | almost dark | nearly silent |
| 55-68 | eyes change, light flows to the hero, one last big hit | 8-12 | hero is the only warm light | silence just before the hit, then the loudest second |
| 68-85 | quiet, dust, object is mended and shared, small gag | 3-4 | warm again | soft end |

## Hit recipe (60 fps, read frame by frame)
1. Wind-up 0.3-0.5 s, the body goes AWAY from the target. The dodge or wind-up may run at speed 0.2.
2. Strike 3-6 pictures.
3. **Impact frame A**, 2 pictures: light background, attacker black, victim grey, spiky star at the contact point.
4. **Impact frame B**, 2 pictures: the same drawing with light and dark swapped. Only 2-4 such pairs in one film.
5. First real picture is already wide: burst, ring, sparks, camera shake.
6. Victim flies slowly (speed 0.15-0.25, about 0.4 s), then normal speed into something that breaks.
7. Dust hangs 1-2 s. The hero holds the pose. No new event in this time.
Photosensitivity: at most 3 flashes in one second, never a row of A-B-A-B.

## Second way: the same film in Blender Cycles (kit `video-studio/blender_film/`, first film 2026-12-26, "skill reel", 22 s)
Use it when light, stone, cloth and big creatures must look real. No GPU: about 5.5 s per picture at 1280x720 with 6 samples plus denoiser on 4 cores, so 22 s of film take about 50 minutes. For quick drills stay with three.js.
1. **Choreography first, in grey blocks**, one key per beat, sheet after every change. Then `pair_check.py motion.npz`: on the first try the sheets looked good, but the runners went 1.4 studs through each other and a blade stood inside the hero for 8 frames.
2. **Freeze, sparks and sound belong on the frame where the blades really touch** (`TOUCH` line), not on the frame you planned: it was 2 frames later, both times.
3. **Every effect is a function of film time** (`fx.py`: sparks, dust, blade light, lightning). Any picture renders alone, two programs share the work, a stopped render simply goes on.
4. Camera table: one line per shot (place, target, lens). Render every 15th picture small (2 minutes for the whole film) and list: cut heads, attacker hides the hit, empty first second. Look at the FIRST frame of every shot too, not only the middle: two faults slipped through and cost a second render (the dragon's eye was already open before it "woke up", its head was cut off at the start of the last shot).
5. Real light: low warm sun from the side, blue rim from behind, haze inside every material (`fogged`). The denoiser is fine with 6 samples on stone and steel.
6. Ink pictures of the kick are cut out of the real pose: hero solid, victim grey, scarf the only colour, jagged star (round star with needles looks like clip art), 2 light + 2 dark, once per film.
Mistakes: transparent bounces too low = dust becomes black lumps (set 96). Blade light of a parried blade looks like a red board: only for the one who strikes. Lightning thicker than a finger looks like tape. Hair locks need 12 sides and a smooth curve. `np.load` of an npz reads the disk at every access: wrap it in `dict()` (150 s became 2 s).

## Practise before a new film (order that worked)
Put a reference strip and our strip side by side, name the ONE biggest gap, build a 6 s drill for only that, look at stills, foot check, small motion test (360x640, 24 fps, about 2 min), write the lesson here.
Drills in `video-studio/episodes/`: `drill_combo` (7 hits without a cut), `drill_power` (eyes, flames, fist against fist), `drill_prop` (cake thrown up, fight, catch), `drill_staff` (broom, crate breaks, jump), `drill_calm` (quiet acting in a warm room), `drill_look` (faces and clothes).
Stage and light: `episodes/drills/common.js`, own props: `drills/props.js`.

## The look: `film_rt/anime_look.js` (use it for every figure of this film kind)
`animeLook(S, actor, { iris, hair, hairHi, sash, patch, linen, studs, scar, lash, len, skin })` right after `makeActor`. Drawn face (moods from `film_kit.js` still work), smooth hair locks with grooves, seams, patches, wraps, belt, ink edge.
- Hair: few long locks from the crown, smooth normals, two dark grooves, light only on the ridge. Flat facets look like scales or paper.
- Skin a little lighter than you think, warm light makes it orange. In warm rooms saturation 1.0, outside at night 1.22.

## Quiet scenes (the biggest jump in quality came from here)
- The reaction has an order: freeze, eyes open (0.1 s), eyes move, 0.2 s later the head, 0.3 s later the shoulders. Never everything at once.
- Three layers: something in front on the table, the figure, a full background (shelves with 25+ small things of three kinds, lamp, door). An empty wall makes it look cheap.
- The danger walks into the soft background while the hero is still happy. We see it before the hero does.
- Light: warm lamp, neutral key, a cold door or window as the only blue. Plaster and wood nearly grey-brown, the light makes the colour.
- Nobody stands frozen: `track()` lets every held pose breathe.

## Kit: `video-studio/film_rt/action_kit.js` (example: `episodes/practice1/film.js`)
- `film_rt/fight_moves.js`: `key(t, 'hookR', { at, yaw })`, about 25 poses, each right move also exists as left. New pose about every 0.13-0.15 s in a fight.
- `ink` (white star with black edge), `flames`, `swoosh`, `ghosts` (coloured after images), `ribbon` (scarf that flies), `eyeGlow`, `debris` (pieces that stay on the ground), `paths` + `trail`.
- Things in the hand: one hand = put it on `palm(actor,'L')`. A stick = the line through BOTH palms, then both hands always hold it. Throw = parabola between the real hand position at release and at catch.
- After images: 0.35 is too strong in close shots, use 0.15-0.25.
- `clock([[second, speed], ...])` film time to scene time: 0 = freeze, 0.2 = slow, 1 = normal.
- `track(keys, U)` + `act(actor, state)`: body keys. `feet:'keep'` nails the feet to the ground, they cannot slide. `air:1` for flying.
- `impactFrames(S)({actors, at, star, seed, inv})`: pictures A and B from the real figures.
- `hitFx(S)`: `burst`, `smoke`, `dash`, `glint`. `shake(S, t, hits, tilt)` after `S.cam`.
Figures: `film_rt/char_sdf.py` (shape) + `LOOKS` in `film_rt/actor.js` (colours).
Test pictures first: `FILM3D_WORK=... node film_rt/render_film.mjs episodes/EP 60 432 768 3 0.3,1.1,...`

## Last layer: `film_rt/finish.js` (use it in EVERY action shot, comes with `drills/common.js`)
- End the film file with `await D.finish({ keep: [shots] })` instead of `window.READY = true`. It measures the fighters over the whole film and does three things:
  1. **Framing**: crops every shot so the fighters fill about 88 % of the width, follows softly, never cuts off a head. Shots listed in `keep` stay untouched (planned close-ups, wide opening, top view).
  2. **Motion blur**: averages up to 7 pictures per frame, only where something is fast. Never on the two impact pictures, never across a cut. So no coloured ghost copies any more.
  3. **Hits**: every `fx.ink()` becomes a textured hit (flash, star, rays, a small ball of real fire, smoke along the blow, dust on the floor). It is drawn 32 cm in FRONT of the contact, so no body hides it. `fx.flames()` becomes a burning cloud with smoke (`C.blast`).
- Quick draft of a whole drill in one minute: `BLUR=0 node film_rt/render_film.mjs episodes/X 15 288 512 3`. Look at the strip, fix, repeat. Only then render 720x1280.
- A fight needs a camera that sees BOTH faces or at least the hero's head: check the first two seconds from both sides, take the side where `motion_check.mjs` reports fewer covered heads.

## Places and crowds: `film_rt/places.js`, `places_sea.js`, `crowd.js` (examples: `episodes/drill_market`, `drill_harbour`, `drill_snow`)
Every film needs at least two places that look different at a glance (night warm, day bright, dusk blue and pink). Build them with the kit:
- `const K = placeKit(S, { snow, dirt })`, then `K.pavers planks house stall lantern string crate barrel sack pot fir puddle litter sheet`, `K.at(x, y, z, yaw, () => ...)` turns a whole group, `K.build()` at the end. Every piece gets its own tint, grain and worn edges, all pieces of one surface are one mesh. `snow: 1` puts snow on everything that points up.
- `enterPlace(D, { sky, grade, fog, sun | moon, lamps })` hides the street and sets the time of day, then `P.env([x,y,z])` once, AFTER `K.build()`. `glowLamp` = lamp that lights the place (five are enough), `drift` = snow, dust or sparks in the air.
- `makeCrowd(S, [people], { set: 'market' | 'winter' | 'harbour' })`, every frame `C.update(t)`. Walkers `{ from, to, v, stop }`, standers `{ at, yaw, act }` with act talk, sell, carry, cheer, wave, arms, sweep. `scare: { t, at, back, calm }` = they flinch, look there, step back, calm down again. `joy: t` = cheering from then on. 35 people cost almost nothing.
- Lanes: middle free for the action, people who stand at 1.0 m, walkers at 1.8 m, one speed per lane. Then nobody walks through anybody. The camera never stands in a lane.
- Build in three depths: something close to the camera (crate, back of a spectator), the action, the crowd, then stalls, houses and one landmark (clock tower, lighthouse, big fir).
- The crowd must REACT to the hits, about 0.15-0.3 s late and not all at once. It makes the hit feel bigger than one more effect.
- Floor: when it fills the lower third, aim the camera 0.2 m higher and put prints, litter or puddles on it.

## Camera and picture
- 9:16: two fighters side by side do not fit. Stagger them in depth or camera at 30-50 degrees to the fight line, faces in the upper middle.
- Low camera makes the enemy big. Tilt 4-11 degrees only in the fight, level when it is calm.
- New angle at every new action, and cut ON the movement. One long shot shows that the fight is real.
- Side-on fight in 9:16: hit with the arm that is FAR from the camera, or the arm hides the face. Turn heads a little to the camera.
- Top-down shot for a thrown object: the object big in the upper half, fight small below. Dim the light by half, everything faces up.
- A big lying enemy must fall AWAY from the hero, otherwise he covers the hero's legs in the last picture.
- One strong colour belongs to the hero (scarf, jacket) and to nothing else. Loose cloth shows speed.
- Broken things stay broken until the end.
- Faces tell the story: anger needs frown, a tilted lid AND low brows, one of them alone reads as sad.

## Sound
No narrator. Sounds sit on actions, not on cuts. Every hit = whoosh before + body + low boom + debris after. Half a second of near silence
before the biggest hit. `shared/action_sfx.py` builds the whole track from a list of words (`hit`, `block`, `big`, `crash`, `land` ...) with film seconds. Loud and quiet seconds must differ by more than 12 dB. Effects from earshot, music from `orchestra-score`.

- `shared/action_sfx.py` reads a folder of sounds. With `body_1.wav, body_2.wav, snap_1.wav, blast_1.wav ...` in it (real recordings, kept private, never in this repo) every hit gets a body, a crack and a deep layer on top; without them it still works with our own synthetic sounds.
- Rules built in: whooshes are placed by their loudest moment, 35 ms before the contact; a new impact pushes the older tails down to 35 %; 60 ms hole before a big hit; bed steps back under hits; rumble below 32 Hz is removed BEFORE the limiter (it made the whole mix flutter); small hits about 7 dB under the big one; -16 LUFS for fights (at -14 everything was equally loud), `"lufs": -21` in sounds.json for quiet scenes.
- Measure every hit: level in the 60 ms after it against the moment before. Under +5 dB it is not heard. Tool: `video-studio/shared/film_hits.py <film> <sounds.json>`.

## Check
- `node film_rt/crop_check.mjs <episode>`: the automatic framing must not jump (under 2.5 widths per second).
- FIRST `node film_rt/motion_check.mjs <episode>` (20 s, renders nothing): inside each other, joint pops, head cut off or covered, camera jerks, nobody moves, figure too small, percent of pictures with the hero's face. Fix until only wanted marks are left, then `foot_check.mjs`, with a crowd also `crowd_check.mjs` (needs `window.CROWD`), then stills, then the long render. Needs `drills/common.js` (`D.out()` answers with the probe).
`python3 video-studio/shared/action_check.py film.mp4` (cuts, impact frames, movement, loudness, warm/cold). It misses impact frames with many colours (it found none of the five in The Hedge Knight)
and counts some cuts wrong in fast fights, so still look at a contact sheet. Then `short-form` and `ship-gate`.

## Honest limits
- Still behind the references: cloth folds that move, painted wear on every object, faces in fast action. Sets need as much work as fights.
- Render time is long: see the learning log for the last measured value. Start early, use `RESUME=1`.
- Proven in short drills only: one-take, object in the hand, stick, two enemies, clash, quiet acting. NOT proven: a whole 60-90 s film, more than three FIGHTING figures (a watching crowd works), sword fights.

## Learning log (newest on top, add one block after every film)

**All 8 drills reworked (2026-12-24): framing, blur, hits, sound.** Same animation data, very different result.
- Biggest win by far: figures were too small, half of the picture was empty floor. Automatic framing fixed it in all drills at once.
- Second: hits were drawn at the contact point INSIDE the bodies, so nobody saw them. In front of the bodies they read at once.
- First try was far too bright (white blob over both figures). Star about a third of a body, under 0.15 s, then colour.
- Soft single-colour fire cards look like cotton wool. A picture strip with its own colours (yellow core, red edge, dark cracks) looks like fire.
- A thin ring looks like a wire. Leave it out or make it fat and short.
- The hit star of the broom sat above the hero's head: the swing passes the chin 45 ms before its highest point. The hit belongs to the moment the weapon passes the target, not to the last pose.
- Heroine looked away in the last picture. The last second always belongs to her face: turn her to the camera.
- Camera shake smeared the whole picture exactly at the hit, the one moment that must be crisp. The shake is now frozen while the blur pictures are drawn (`S.subT`): only bodies blur.
- The automatic framing jumped (up to 12.9 picture widths per second) when a new fighter came in, one totally smeared picture each time. Smoothing is now always the last step. `node film_rt/crop_check.mjs episodes/X` must stay under 2.5.
- Compare old and new at the SAME moment, side by side, before calling it better. Two faults (shake blur, splash behind the hero's head) only showed there.
- Something important behind the hero (a splash) lies on the line camera-hero-event: move the camera sideways, cropping cannot fix it.
- 1530 pictures at 720x1280 took about 60 minutes with 3 workers (1.4 to 4.1 s per picture).
- Motion blur by drawing each picture 9 times cost 14 s per picture. Shadows and mirrors only once, at most 7: about a third of the time.

**New places (2026-12-23), 3 drills: night market, harbour in the morning, snowy square at dusk.** Up to 36 people, 0 crowd slides.
- First pictures had people walking through each other for seconds. Fix: the lanes above. A walker also passed right in front of the lens.
- Large hard shadows without any object: the shadow map had been resized after its first use. Dispose the old map (`enterPlace` does it now). `ray_probe.mjs <episode> <t> x,y,z` tells what really stands between a point and the sun; "free" means the fault is in the shadow map.
- `hip` in a pose is metres, not units: more than 0.36 for Juno puts her under the floor.
- White snow burns out: base colour a mid blue-grey (#a3aec6), prints and dents do the rest.
- Black puddles look like holes: 60 % see-through.
- Extras wore the hero's green and she drowned in the picture. Keep the hero's colour out of the crowd colours.
- An arm of a waving person came right in front of the lens: next to the camera path only people who talk or stand.
- Four renders with checks next to them ran out of memory (`Target crashed`): at most one long render plus one check.
- A face vanished behind her own breath: cloud small, below the chin, alpha .16.
- Harbour flip: the leg passed 24 cm into the enemy's head. Fixed 2026-12-24 by jumping 22 cm higher.
- `motion_check` with a place: small heads in the opening wide shot are wanted.
**Repair round (2026-12-23), same 5 drills, every single picture measured.** `film_rt/motion_check.mjs` set 594 marks on 1032 pictures (one picture can get several) that I had called good after looking at contact strips. Contact strips lie: measure first, then look.
- Biggest hidden mistake: figures stood up to half a body inside each other. `spread(hero, heroKeys, [[enemy, keys]], seconds)` before `track()` moves the enemies apart, neighbouring keys come along so that nobody jumps.
- Fists inside heads: `clear(attacker, victim)` in both directions after `act()`. A blow that lands on a weapon needs `gripAt` onto the weapon, or it goes through it.
- A flip over a big enemy goes in FRONT of him (0.9 m towards the camera), never through him.
- Face visible went from 19 % to 72 % in the one-take: the camera stands on the side of the ENEMY the hero looks at (0.6-1.4 m off the middle) and swings over when the hero turns. For a block turn the hero 40 degrees towards the camera.
- A thrown back enemy needs 0.13-0.24 s from hit to flying (`ease: 'lin'`), 0.07 s is a teleport at 30 fps.
- Camera moves use `smooth(T_)(t)`, never the clock with freezes, or the camera jerks at every hit.
- Folded enemy (`fold`) reaches 0.9 m forward with the head: put him that much farther away.
- Third number of `D.cam` is the LENS (small = wide). After images: alpha .09, not .4.
- Red skin in the dark: `S.grade.tone.value = .7` keeps the colour when the contrast is pushed.
- Rest marks that are fine: own arm in front of the face while blocking or drawing back, an enemy arm over the head while ducking.

**Practice rounds (2026-12-23), 5 drills, no film.** Foot check: 0 slides in all of them.
- Round 1-3: haze away, more poses, ink stars, flames, after images. Round 4: faces and clothes were the real gap, not effects. Round 5: warm full room plus slow acting looked closest to the references.
- Hair took four tries: scales (too many short locks), palm tree (tips too far off), paper (flat facets), good (long, wide, smooth, grooves).
- A flip must turn around the middle of the body (`spin`), not around the feet.
- The dim value of `light()` is 0 = bright, 1 = dark. I mixed it up once and got black figures.
- A candle light on top of a cake burns the picture out from above. Put the light 15 cm higher and weak.
- Weapon missing in the impact frame: give it as one more actor, `[{ root: broom }, '#0a0a0c']`, and set `visible = true` again at the start of every picture.
- After the last hit the camera belongs to the hero, not to the middle between both, or the hero stands at the edge.
- Quiet rooms need a sound bed about three times as loud as outside, or it feels like the sound is broken. Example lists: `episodes/drill_*/sounds.json`.
- Speed: about 0.8-1.0 s per picture at 540x960 with 3 workers. Next weak points: empty wood in the lower third of the bakery shot, only two sets (solved in the round above).
- From the user's Film-Atelier package (method only): `references/film-method.md`.

**practice1 (2026-12-23), 7.2 s, first exercise.** Lunge, slow duck, uppercut, impact frames A/B, flight into crates, hero looks back.
- First try: fist and chin were 40 cm apart, the drawing made it obvious. Always look at impact frame A first, it is the honest test of the pose.
- First try: figures cut off in 9:16. Fighters stand closer than feels right (0.5 m between the chests).
- `foot_check.mjs` found slides up to 5 cm, although the feet were nailed: the body leaned so far that the back leg could not reach.
  Rule: if hip sinks more than 0.3 m or leans more than 0.4, give the feet a real step in the same key. After that 0 slides.
- Anger read as sadness until frown, tilted lid and low brows came together.
- Render: about 1.3 s per picture at 720x1280 with 3 workers, so about 2 hours for 90 s at 60 fps. 30 fps with 60 fps only in the fight halves it.
- Next to learn: a second weapon or object in the hand during the fight, a 4-8 s one-take, a push-against-push moment, cloth that flies.
- Since 2026-12-26 the clock, shake, looks, slow motion and camera check for Blender films are ready in `film-scene-kit` (`video-studio/scene_kit`); burst glass, suction and black hole too. Sparks, dust and glow stay in `blender_film/`.
