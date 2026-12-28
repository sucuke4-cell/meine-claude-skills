---
name: film-scene-kit
description: "Tension scenes for channel VIDEOS and any film made in code, without Roblox (video-studio/scene_kit): one clock for picture, camera, light, shake, flashes, slow motion and sound marks, the same in JavaScript (three.js) and Python (Blender); automatic check for camera and rhythm mistakes before the render; glass that cracks in steps and bursts, suction spirals, a glowing black hole. Use for 'Szene', 'Kino-Szene', 'Video für meinen Kanal', 'schwarzes Loch', 'Glas zerbricht', 'Zeitlupe', 'Trailer ohne Roblox', 'cinematic scene', 'black hole', 'shatter'. For Roblox games: roblox-scene-kit."
---
# Film scene kit

**No advertising:** no Discord, links, "made by" or foreign names in the scene, in object names, descriptions or the final message (user rule, 2026-12-28). A credit only where a licence demands it, in the README.

Folder `video-studio/scene_kit/`. The sister of `roblox-scene-kit`: same idea, no Roblox needed.

| File | What |
|---|---|
| `clock.js`, `clock.py` | the clock, same names and numbers. JavaScript for three.js, canvas; Python for Blender and sound programs |
| `check.mjs` | lists mistakes of a scene: `node check.mjs scene.js 9:16` or `scene.json` written by Python |
| `breach.py` | Blender: `web` + `crack_mesh`, `shards`, `streaks`, `Hole`, `glass`, `glow` |
| `examples/jar_film.py`, `jar_times.py` | own scene "DO NOT FEED": pictures and time plan |
| `test.mjs` | `node test.mjs <python>`: 17 tests, compares both languages |

Story and shots first: `film-director`, `wordless-action-film`. Ready three.js story videos keep `story_kit`; take from here the clock, looks, shake and check. Effects there: `vfx`, `impact-fx`. Before showing: `detail-lupe`.

## 1. One clock
Every picture is a function of the film time `t`: nothing remembers the last picture. So any picture renders alone, several programs share the work, and sound fits.
- **Every mark stands once in a table** (`M = {crack: [...], burst: 9.15}`). Picture, camera, light, shake and sound read it. Never type the number a second time.
- `scene.at(t)` gives `cam, shake, look, flash, black, world`. Then `applyCamera(camera, s)` in three.js or `apply_camera(cam, s)` in Blender.
- Slow motion: `tempo`. Things move with `s.world`, camera and sound marks with `t`.
```js
const scene = new Scene({ name, length: 12,
  shots: [{ name, from: 0, to: 3, view: (u, t) => ({ pos, at, fov, roll }), subject: t => [x, y, z] }],
  looks: [{ at, fade, look: { expo: .7, room: 1, fog: [r, g, b] } }], kicks: [{ at, power, half }], rumbles: [{ from, to, power }],
  flashes: [{ at, len, power }], blacks: [{ from, to }], tempo: [{ from, to, speed, ease }], cues: [{ at, sound }] });
```
In Python `from` is a reserved word: write `from_`.

## 2. What makes a burst feel big
1. **Calm place first**, small and warm. The danger is small too.
2. **It breaks in steps** (`steps(t, marks)`): crack, wait, crack, crack-crack. The waits get shorter.
3. **Black and silence** for a quarter of a second, then the bang. Without the hole before it the bang is small.
4. **One front runs outwards** and switches on light, dust and sound where it arrives: `delay = distance / speed`.
5. **Slow motion after the first instant**, not from the start: at full speed 0.05 s, then 15 %.
6. **Fades in order**: light, colour, dark shapes, last embers.
7. **Everything lands** (`thrown`) or gets sucked in (`spiral`). Nothing just vanishes.
8. Shake: `kicks` add up and are squared, so small ones stay small. Strong ones need a sound on the same picture (the check says so).

## 3. Black hole
- Black ball + disc in its own plane + thin halo that always faces the camera. The disc is a picture painted by numbers: thin streaks that wind inwards, hot inside, torn outside, one side brighter.
- **Not too bright.** First try was one white blob. Strength 1.8; the streaks must be visible.
- Its lamp is hidden from the camera, also through glass, or a white ball stands in the picture. The same for reflections (`visible_glossy = False`), or the glass shows bright spots that look like cut-off hands.
- Order of a hit: flash, ball grows in 0.14 s, pieces fly out, turn round and fall in (`spiral`), ball shrinks fast, one last ring.
- three.js: save `disc_picture()` as PNG and lay it on two planes, one turned to the camera.

## 4. Glass at night
- Clear glass needs a bright thing behind or inside it. Splinters in the dark: `glass(lit=.10)`.
- Things on clear glass (label) must not cast a shadow, and the jar needs a coaster, or it seems to float.
- Lamps must be invisible through glass (`visible_transmission = False`).

## 5. Before every render
1. `check.mjs`: gaps, jerks, lost subject, weak cuts, too many flashes, light jumps, hits without sound. 0 errors.
2. One small picture per shot (0.36 size, 12 samples, about 20 s each). Is face, hand and danger free? **Flying things may never cross the eyes**, a hand never the face.
3. Repair, repeat, then bigger. Show the user the pictures and wait for the OK before the film.

## Limits, honest
Tested 2026-12-26: 17 tests, camera equal in three.js and Blender, six Blender stills. **Not tested yet: a finished moving film with it, and a three.js scene with it.** Blender on this computer is slow: count the render time before promising a film.

## Lessons from the first six pictures
- A forced hand direction tore the wrist open and showed a black hole in the cuff. Let the forearm decide the direction of the hand, move the elbow instead, and fix the held thing to the hand, never to a number in the room.
- Give the arm room: with the hand at full reach the elbow cannot bend and the forearm points at the camera.
- Inside a glass use smooth glass (`bump` under .01), or the face behind it looks melted.
- Eyebrows under the fringe = no feeling in the face. Check that brows, eyes and mouth are all visible in every shot.
- The last picture tells the joke with the same objects as the first: same jar, new label, empty room.
