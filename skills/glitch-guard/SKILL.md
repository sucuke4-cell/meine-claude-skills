---
name: glitch-guard
description: "Prevents and finds visual glitches in the user's three.js story videos before they are rendered: flickering textures between render workers (random numbers), z-fighting (two faces in the same plane), broken or open geometry (roofs as floating X, gaps, parts in the air), shimmering fine patterns (moiré), twisted geometry (shards), transparency sorting errors, cameras inside objects, stuck overlays, popping objects and sky clipping. Ships glitch_check.mjs (lint + two-worker determinism test + scene audit) and a checklist. Use before every full render, whenever a new building, prop or effect is built, and whenever the user says something looks glitched, flickers, is broken, missing or 'not attached'."
---

# Glitch Guard

Goal: no glitch ever reaches a finished video. Every rule below comes from a real bug found in this pipeline.

## 1. Run before EVERY full render
```bash
node video-studio/shared/glitch_check.mjs video-studio/episodes/<name>      # lint + determinism + audit
```
- **LINT**: `Math.random`, `Date.now`/`new Date`/`performance.now`, timers in scene or kit code → each worker would build different textures/props → flicker.
- **DETERMINISM**: renders the same moments on two fresh pages (like two render workers, in different order) and compares pixels. Any difference = flicker in the video.
- **AUDIT** (needs `window.__scene = scene;` in scene.js): z-fighting between flat faces, NaN positions, textures without mipmaps, big transparent meshes writing depth.
- Fix everything it reports (or name a deliberate exception `ok:<name>`), then render. After the encode: `python3 video-studio/shared/qa.py out/<name>.mp4`.

## 2. The glitch catalogue (cause → prevention)
| Glitch | Cause | Prevention (already built in where marked ✔) |
|---|---|---|
| Walls/clothes/bricks flicker frame to frame | `Math.random()` in textures; workers render alternate frames | seeded `rng(seed)` everywhere ✔; `render.mjs` seeds `Math.random` identically in every page ✔ |
| Flimmering stripes where two parts touch | **z-fighting**: two faces in the same plane (post top = wall top, frame = wall face, two equal-width boxes) | offset ≥ 1–2 cm or make one part slightly smaller/bigger ✔ (buildings, beds, window bars, school) |
| Roof missing / floating X / open gable | parts rotated around the wrong axis, no closing faces | closed shapes: gable = extruded prism + 2 slopes + ridge ✔; check every new building from front, side and above |
| Parts floating or sunk | wrong pivot/height; GLB origin not at the base | place by the feet/base; check a low side view |
| Shimmering fine patterns (moiré) far away | thin high-contrast lines + sharpening + no mipmaps | features ≥ ~3 px at shot distance; mipmaps + anisotropy; grade sharpening 0.18 ✔ |
| Splinters/shards in hair, ribbons | Frenet frames twist along curves | flatten along a fixed direction ✔ (hair) |
| See-through/sorting flicker in glass, rain, clouds | transparent meshes writing depth | `depthWrite: false`, `renderOrder`, keep big transparent surfaces flat/opaque |
| Camera inside a wall/tree/person | no line-of-sight check | `safeCam()` with `scene.updateMatrixWorld()` first and hidden objects skipped ✔ |
| First frame of a worker looks different | matrices not updated before the first render / raycast | update matrices before any raycast ✔ |
| Sticker/overlay stays on screen | overlay only updated when requested | hide every overlay id each frame that is not requested ✔ |
| Object pops in/out mid-shot | visibility switched inside a shot | switch only on cuts; QA flags 1-frame pops |
| Black band in the sky | sky dome outside the camera far plane | sky dome follows the camera ✔ |
| Character half inside a prop | positions not checked against the prop's real size | measure the GLB's bounding box; sit/stand heights from it |

## 3. New asset rule (buildings, props, effects)
Before using a new building, Blender prop or effect in a video, render a **3-angle still sheet** (front, side, high ¾) at medium and close distance and look for: gaps, open faces, floating parts, flicker stripes, wrong scale. Only then use it.

## 4. When the user reports a glitch
1. Find the frame, crop it, compare with the next frame (flicker vs static error).
2. Name the cause from the catalogue; if it is new, add a row here and a check to glitch_check.mjs.
3. Fix it in the shared kit (not only in the episode) so it never comes back, then re-run glitch_check and re-render the affected seconds.

## Lessons from alive1 (2026-11-29)
- **Every animated prop is reset at the top of renderAt** (positions, rotations, scale, visibility) — a prop that is only moved inside one
  scene keeps the last frame's state in the other scenes, which differs per worker (found by the determinism test at t=14 s).
- **Never put a `//` comment in the middle of a one-line statement chain** — it silently comments out the rest of the line (the eye pupils vanished).
  Use `/* */` inside long lines.
- The audit now skips meshes whose parent is hidden (no false z-fighting alarms from hidden characters/props).
- Door/window frames: the cross piece must be a hair thinner than the posts, or their side faces z-fight where they overlap.

## Lessons from wolf1 (2026-11-29)
- **glitch_check now lints `//` comments with code after them on the same line** — it found a real old bug (`room()` window frames were
  never positioned/added) and the same mistake again in forest_kit. Always use `/* */` inside one-liners.
- **safeCam never runs on aerials** (story_kit: camera > 8 m above the look point) — it pushed the camera into tree canopies.
- **Forest canopies overhang**: forest_kit keeps each tree's canopy radius (≈1.6·scale) off paths and clearings, not just the trunk.
- **Decoration ("hero") trees ≥ 5 m away from where characters walk/run** — a tree placed on the path ate a whole chase shot.
- **Camera targets must follow the character**: a shot that looks at a place the character reaches later shows an empty spot.
  Aim at the character's position at that time (pp), not at the destination.
- **Small characters (cubs/kids, scale ≤ 0.35)**: cameras placed for adults end up inside them — use `cu()`/`twoShot()` (scale-aware) or
  put the camera on the side the character faces.
- **Night exteriors**: story_kit dims key ×0.75 / hemi ×0.85 only; for blue night readability pass `night: 0` with `mood: 'night'`.
- **Shadows/silhouettes on dark walls are invisible** — give them a lit backdrop (glow gradient) and frame them wide enough.
- Smoke/particles between camera and the subject hide the subject — hide them for that shot.

## Lessons from rider1 / elves1 / piper1 / ripvan1 / paw1 / emperor1 (2026-11-29)
- **Stage characters FACING the camera side**: a shopkeeper stands BEHIND the workbench (facing +z), not in front of it with his back to us.
  The same goes for anyone at a table, piano, bed or counter — decide where the camera will be first, then where people face.
- **`cu(av, { ang })` is relative to the avatar's facing**: ang 0 = in front of the face. Never "compensate" with π (that films the back).
- **Hero props are blockers for safeCam** → mark them `userData.noBlock = true`, or the camera jumps inside them (teapot, horse, bike).
- **Big animals (horse) fill the frame from 3 m** — film riders from 8–10 m to the side, never from in front of the head.
- **Close shots of tiny things (paw, toaster, elves)**: the camera must not be closer than ~1.5 m to anything else; check that no character
  stands between the camera and the prop (twice the camera ended up inside a sitting kid).
- **Steam/smoke puffs next to a close-up read as big white blobs** — hide them in close-ups.
- **build.sh now grades every video** (`eq` contrast/saturation) because dark stories always came out flat and dull.
- **Thumbnail tool auto-shrinks the big line** to one line (a long title wrapped into the small line).
- The small (third) thumbnail line does not shrink: keep it ≤ 22 characters or it wraps to two lines (emperor1/fish1).
- **Hearing aids / pyjamas / costume changes = a second avatar** (clothes can't change after build); keep the same seed for the same face.

**fish1 lessons**
- If the camera's look point sits INSIDE a prop (a small hero like the fish), safeCam's ray hits that prop first and drags the camera to 1.2 m → giant blob filling the frame. Every prop the camera looks at gets `userData.noBlock = true` — before the first still.
- `pier()` from world_kit is centred on its position and its deck is 1.1 m high: put characters on it with the y argument (`put(a, x, z, ry, 1.49)`), else they stand in the water.
- A character between camera and hero blocks the hook shot — check the sight line camera → hero for avatars (they are noBlock, safeCam won't fix it).
- world_kit `building()` knows roofKind flat|hip and wall brick|plaster only; other names silently fall back.

**puppet1 / sesame1 / tower1 lessons**
- Two characters facing each other: a `cu` from the front of one (ang 0) films THROUGH the other one (avatars are noBlock, safeCam won't move). Use ang ±0.8 (over-the-shoulder) or a `twoShot`.
- Never put a camera position within ~1.5 m of a character who is not in the shot (check every `push`/`glide` start against everyone placed in that scene).
- Compute the camera AFTER all `put()` calls of the frame — `cu()`/`twoShot()` read the avatar position at call time.
- Low-roughness water (roughness < 0.5) blows out into a white sun blob in the grade → water roughness ≥ 0.6.
- `night = 1` (env dimming) on top of `mood: 'night'` makes faces black; for a readable night use `night = 0` + mood night + a soft coloured fill light near the faces.
- Characters "in a window" of a solid tower must stand in FRONT of the wall surface (radius + 0.1), else the wall and the dark window plane hide them.
- `shared/pick.mjs <ep> <t> x,y` tells which mesh is under a screen point (needs `window.__THREE = THREE` in scene.js) — use it instead of guessing what blocks a shot. If it times out (READY never comes), the scene uses Math.random at build time: seed Math.random in the page exactly like render.mjs does (dog1 2026-12-09).
- Text on signs: read every sign in the stills letter by letter. interior_kit `sign()` used to cut long names off at both ends (dog1: "LLOWMERE SCHO" in every gate shot); it now squeezes text to fit (fillText maxWidth). Own canvas signs need the same maxWidth.
- Two `makeWorld()` calls in one scene: the second world's horizon hills reach R·2.3–2.9 out and show up behind the first set (dog1: a green hill behind the pond). Keep separate worlds ≥ 3 km apart. makeWorld returns `{group, update, setNight}` — add `.group`, not the object.

**Skill-file lesson (marketplace warning, 2026-11-29):** a SKILL.md `description` longer than 1024 characters makes the marketplace show "1 mit Warnungen" (move-library had 1087). Keep every description ≤ 900 characters; put lists into the body.

## Smoke test before every full render (aboard_full, 2026-11-30)
A shot branch that never set the camera crashed the render 13 minutes in, at 25.8 s. The cause was `if (a) C = …; if (b) T.S(…); else {…}`: the `else` belonged to the second `if`. glitch_check.mjs now has a **SMOKE TEST**. It calls `renderAt` around every scene cut, at the start, middle and end of every voice line, and once per second, and lists every exception. Rules:
- After a one-line `if (…) C = …;` never add a second statement on the same line. Use braces: `if (…) { C = …; extra(); } else { … }`.
- Every branch of a shot switch must set `C`.

## final_check.py on the finished mp4 (from the herk-edit-kit playbook, MIT, 2026-11-30)
Runs at the end of build.sh:
1. **Loudness of the encoded file** (−14 LUFS ±1, true peak ≤ −1.5 dBTP), not of the wav.
2. **Every word understood:** it transcribes the final video with local faster-whisper and compares the result with each voice line. A line where < 70 % of the words are heard is too quiet, clipped or covered. On aboard_full it found exactly the lines the user said had "no voice".
3. **Cut strips:** 10 frames on each side of every scene cut → `out/<ep>_cuts/cut_XX.jpg`. Look at them to spot one-frame flashes and captions over the wrong shot.

Lesson (shop1, 2026-11-30): hiding a prop in one shot (`umb.visible = false` so it doesn't block a close-up) without resetting it at the top of renderAt made it vanish for the rest of the video. **Reset the visibility of every object you ever hide at the start of renderAt.**

## Skill gate + background check (2026-11-30)
build.sh: `skill_gate.py` before anything renders (exit 5 when skills are missing) and `background_check.py` on the final mp4. Both exist because the user saw empty backgrounds and a cluttered scene even though the skills to prevent that were installed.

## Black rectangle for 1–2 frames = a NaN pixel blown up by bloom (party1, 2026-12-04)
- Symptom: a sharp, screen-aligned BLACK block (often a quarter of the frame) on one or two frames, then gone. Not a mesh, not a sticker.
- Cause: one pixel turned NaN/Inf in the scene render (here: hair `MeshPhysicalMaterial` with sheen, seen at a grazing angle in SwiftShader).
  The bloom mip chain averages it → NaN spreads to a whole tile → black rectangle.
- Fix (now built in): `setupComposer` in world_kit.js runs a NaN guard pass right after RenderPass (NaN/Inf → 0, HDR capped at 64) before bloom/DOF.
  Every episode gets it automatically. If a black block still shows up, the composer of that episode is custom — add the same pass.
- How to find the culprit fast: render the frame with groups hidden (`X.visible=false`), then swap each mesh's material for a MeshBasicMaterial
  one by one and measure the brightness of the black area (scratch script, ~2 min). Do not guess.

## Lesson scare1 (2026-12-06): false "not understood" after long silences
final_check matches words in a ±0.4 s window, but faster-whisper's word timestamps drift up to ~1 s early after long silences (horror pauses), so the first word of a line "goes missing". Before changing the voice, cut each flagged line ±0.6 s out of audio/final.wav and transcribe it alone; if it is heard there, the line is fine. Real failures seen: whispered single words ("Eight." → "Thanks").

**Find the cause:** `node shared/scene_probe.mjs <episode> <seconds>` prints the full error with file and line; `--lights` names the light or group that makes the picture bright or dark; `--js "..."` asks the running scene anything.
