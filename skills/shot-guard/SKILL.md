---
name: shot-guard
description: "Finds camera mistakes in the user's three.js story videos BEFORE the long render: during glitch_check's smoke test story_kit checks every frame where a character speaks — is the face on screen, is something between the camera and the face (a seat, another character, a railing, the camera inside an object), and does the caption line sit over the mouth. Prints the times and the blocking object. Use before every full render (glitch_check runs it automatically) and whenever a shot shows the back of a seat, a head cut off or someone talking off-screen."
---

# Shot Guard — catch bad shots before rendering

Built after "41 Aboard", where more than 15 camera mistakes were only found on test stills (camera behind the seats, inside Odell, Tamsin's own hair in a POV shot, a speaker off-screen).

## How it works
- `glitch_check.mjs` sets `window.SHOTGUARD = true` and calls `renderAt` around every cut and voice line (smoke test).
- In `story_kit.finish`, for every character who is speaking (SPEAK map in `storyTools(stage, TL, { T: [tamsin], … })`):
  1. **Off-screen:** the head projects outside the frame or behind the camera.
  2. **Blocked:** a raycast from the camera to the head hits another visible mesh first (not transparent, not `userData.noGuard`). It names the object and the distance.
  3. **Caption over mouth:** the mouth sits in the caption band (≈ y 1130–1260 px).
- Output: the `SHOT GUARD` section of glitch_check, one line per distinct problem.

## Fixes
| Finding | Fix |
|---|---|
| speaks but the face is off-screen | cut to their close-up for the line, or turn them to the camera (lip-sync rule: the speaker stays on screen for the whole line) |
| face blocked by … | move the camera in front of the row/object, hide the neighbour for a close-up, or hide the POV owner |
| caption covers the mouth | `cu(av, { ly: -0.6 … -0.7 })` so the face sits higher |

- Give every character a `name` (`av.name = 'Odell'`) so the messages are readable.
- An intentional off-screen voice (a radio voice, a voice from behind a door): mark it in the scene comment and ignore the finding.

Related: `glitch-guard`, `cuts-and-camera`, `lip-sync`, `interiors`.

## View guard (kappa1 lesson, 2026-11-30)
Every frame of the smoke test also casts a ray from the camera toward the look point. If something visible sits in the first 35 % of the way (max 3 m), it reports "view blocked … by …". A tree wall placed right at the river bank had turned three close-ups black. Keep tree walls and big set dressing ≥ 15 units away from where the cameras stand.

## Lessons scare1 (2026-12-06)
- A 9:16 frame is only ~27° wide (fov 48 vertical). A POV from a porch sees a narrow cone: place every object that must be counted inside that cone (check with a still), not spread across a wide field.
- Porch posts and rails between camera and actor ruin close-ups: put the camera on the open side, in front of the rail, and check the line camera→head against every post.
- Orbits and close-ups around props (scarecrows) can end INSIDE the prop: pick.mjs on a bad still names the mesh at the centre; move the angle, don't shrink the prop.
- A cuCam `dir` that shows the back of the head: turn the actor's look target toward the camera instead of fighting the angle.

## Before anything is built
`film-scene-kit` (`video-studio/scene_kit`): `check.mjs` finds gaps, jerks, a lost subject and weak cuts from the camera numbers alone, in a second, also for Blender. It does not see walls: this skill still runs on the finished scene.
