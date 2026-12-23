---
name: wordless-action-film
description: Makes action short films WITHOUT words (about 60-90 s, Roblox block figures, film light, one small object, one big fight) with the user's own characters and stories, in the style family measured from three reference films. Holds the story recipe, a beat table with seconds, the exact hit recipe (wind-up, two-step comic impact frames, slow flight, dust), camera, light and sound rules, a kit (video-studio/film_rt/action_kit.js) and a measuring tool (video-studio/shared/action_check.py). Use when the user wants a fight film, an epic or anime-like Roblox short, 'genau so was' like One Bowl, Last Stop or Hedge Knight, impact frames, slow motion hits, or a video that works without a narrator. Not for narrated stories (story-video-studio) and not for effects inside a Roblox game (roblox-vfx).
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

## Kit: `video-studio/film_rt/action_kit.js` (example: `episodes/practice1/film.js`)
- `clock([[second, speed], ...])` film time to scene time: 0 = freeze, 0.2 = slow, 1 = normal.
- `track(keys, U)` + `act(actor, state)`: body keys. `feet:'keep'` nails the feet to the ground, they cannot slide. `air:1` for flying.
- `impactFrames(S)({actors, at, star, seed, inv})`: pictures A and B from the real figures.
- `hitFx(S)`: `burst`, `smoke`, `dash`, `glint`. `shake(S, t, hits, tilt)` after `S.cam`.
Figures: `film_rt/char_sdf.py` (shape) + `LOOKS` in `film_rt/actor.js` (colours).
Test pictures first: `FILM3D_WORK=... node film_rt/render_film.mjs episodes/EP 60 432 768 3 0.3,1.1,...`

## Camera and picture
- 9:16: two fighters side by side do not fit. Stagger them in depth or camera at 30-50 degrees to the fight line, faces in the upper middle.
- Low camera makes the enemy big. Tilt 4-11 degrees only in the fight, level when it is calm.
- New angle at every new action, and cut ON the movement. One long shot shows that the fight is real.
- One strong colour belongs to the hero (scarf, jacket) and to nothing else. Loose cloth shows speed.
- Broken things stay broken until the end.
- Faces tell the story: anger needs frown, a tilted lid AND low brows, one of them alone reads as sad.

## Sound
No narrator. Sounds sit on actions, not on cuts. Every hit = whoosh before + body + low boom + debris after. Half a second of near silence
before the biggest hit. Loud and quiet seconds must differ by more than 12 dB. Effects from earshot, music from `orchestra-score`.

## Check
`python3 video-studio/shared/action_check.py film.mp4` (cuts, impact frames, movement, loudness, warm/cold). It misses impact frames with many colours (it found none of the five in The Hedge Knight)
and counts some cuts wrong in fast fights, so still look at a contact sheet. Then `short-form` and `ship-gate`.

## Honest limits
- Reference detail (stitched armour, cloth folds, big sets) is above our level. Win with story, light and timing.
- Render time is long: see the learning log for the last measured value. Start early, use `RESUME=1`.
- One exchange is proven (practice1). Weapons, long one-take fights and more than two fighters are NOT proven yet.

## Learning log (newest on top, add one block after every film)
**practice1 (2026-12-23), 7.2 s, first exercise.** Lunge, slow duck, uppercut, impact frames A/B, flight into crates, hero looks back.
- First try: fist and chin were 40 cm apart, the drawing made it obvious. Always look at impact frame A first, it is the honest test of the pose.
- First try: figures cut off in 9:16. Fighters stand closer than feels right (0.5 m between the chests).
- `foot_check.mjs` found slides up to 5 cm, although the feet were nailed: the body leaned so far that the back leg could not reach.
  Rule: if hip sinks more than 0.3 m or leans more than 0.4, give the feet a real step in the same key. After that 0 slides.
- Anger read as sadness until frown, tilted lid and low brows came together.
- Render: about 1.3 s per picture at 720x1280 with 3 workers, so about 2 hours for 90 s at 60 fps. 30 fps with 60 fps only in the fight halves it.
- Next to learn: a second weapon or object in the hand during the fight, a 4-8 s one-take, a push-against-push moment, cloth that flies.
