---
name: dance-rig
description: "Makes characters in the user's three.js videos MOVE like real people for dances, workouts and meme remakes: a jointed humanoid (rig_kit.js) with knees, elbows, a 2-part spine and head, whose feet and hands are pinned to targets (pedals, handlebar, floor, a wall, another person's hand) by analytic 2-bone IK while the hips and torso dance; beat helpers (beat, pump = pulse peaking ON the beat, phases = smooth choreography blocks, mixPose); a spin-bike prop with turning cranks; and the workflow to copy a dance from a reference video 1:1 (timestamped 8 fps contact sheet + librosa beat times → phase table). Use when a character must dance, squat, pedal standing, climb or do any move the block avatars (no knees) cannot do, and for every 'make this TikTok dance/meme 1:1' request."
---

# Dance Rig (jointed body + IK + beats)

Built 2026-12-02 for **spin1** (spin-bike dance meme the user sent: "mach das 1 zu 1 … mach einen neuen Skill für die Movements"). Block avatars (avatars_block) have no knees/elbows → standing pedalling and hip pumps looked impossible.

## Tools — `video-studio/shared/rig_kit.js`
- `makeRig({ skin, shirt, glowShirt, shorts, shoes, socks, hair, band })` → `R.group` (add to scene once) + `R.pose({...})` every frame:
  - `pelvis` (world V3), `pelvisRot [pitch, yaw, roll]` ('YXZ'; +pitch = lean forward, yaw = facing), `spine [p, y, r]` (split over 2 segments = smooth curve), `head [p, y, r]` (negative pitch = look up).
  - `footL/footR`, `handL/handR` = world targets; `kneePole`, `elbowPole` = where knees/elbows should point (in front of the body for knees, behind/below for elbows).
  - Limbs are capsules re-placed between joints each frame (no skinning → never breaks). Ankles stay on the targets: if a target is out of reach the limb straightens towards it (clamped), so keep pelvis heights reachable (thigh 0.45 + shin 0.45).
- `spinBike()` → bike group; `bike.userData.crank(angle)` returns the two pedal points (bike-local) and turns the cranks; `bike.userData.bar` = handlebar centre. Convert with `bike.localToWorld()` after `bike.updateMatrixWorld(true)`.
- Beats: `beat(t, bpm, off)` → `{i, ph}`; `pump(t, bpm, off, sharp)` 0..1 peaking exactly on each beat (hip thrusts, bounces, nods); `phases(t, [[a, b, 'name'], …], blend)` → weights; `mixPose(weights, poses)` blends numeric pose tables.

## Copying a dance 1:1 from a reference video
1. `ffmpeg -t <len> -i ref.mp4 -vf "fps=8,scale=220:-1,drawtext=…%{pts\:flt}…,tile=11x4"` → one timestamped sheet; read the big blocks (e.g. crouch 0.25–1.25, upright 1.38–2.42 …).
2. librosa `beat_track` on the audio → BPM + first beat offset (spin1: 125 BPM, off 0.19). Put every accent ON `pump()` of that grid — the user adds the original sound in TikTok, so the beat grid must start at 0:00 like the original.
3. Write the phase table + one pose per block (pelvis height/back, pitch, spine, head) and add beat accents on top (crouch: hips down + back on the beat; upright: hip thrust forward).
4. Stills at one moment per block with `RAW` (effects off) first, then with the edit look. Watch the 8 fps sheet of the render against the reference sheet.
5. End the video where the reference FOOTAGE ends (spin1: 5.45 s) — after that the original has the TikTok outro (logo + jingle); a sound version made from the reference audio must be cut there too (`-t 5.45` + 0.2 s fade), user 2026-12-02.
6. Deliver silent (`-an`) + a `_sync_check.mp4` with the original audio (only for the user to check, never in the public repo).

## Twerk / butt shake (spin1 v2 — user: "mit seinem Arsch wackeln, 1 zu 1")
- Reference at 20 fps: in the crouch the hips pop back + up TWICE per beat and tip left/right every beat.
- `twerk(t, bpm, off, k)` → offsets: `pelvis.y += dy`, `pelvis.z += dz` (back), `pitch += tw.pitch`, `roll += tw.roll`, `yaw += tw.yaw`, and `R.pose({ jiggle: tw.jiggle, jiggleSide: tw.side })`; k = 1 in the crouch, ~0.35 when upright.
- `makeRig({ glutes: 1.35, shortsShine: true })`: two round cheeks that lag + squash (jiggle). Black matte shorts hid the shape → sheen (roughness 0.32) + camera more BEHIND the rider (spin1: cam (2.15, 1.38, 1.35) instead of the side view).

## Lessons (spin1)
- First stills were a white blur: 2 point lights at 18/10 + bloom 0.9 + bloom threshold 0.55 + strong DOF. For neon "edit" looks: lights 2.5–4, bloom 0.35 / threshold 0.82, aperture ≤ 0.0012; glow comes from the shirt's small emissive + bloom, not from blowing out the room.
- Crouch pitch 0.95 + spine 0.45 laid the torso flat (head hidden) → pitch 0.62–0.72 + spine 0.38–0.42 looks like a real out-of-saddle crouch.
- Big hue turns in the per-beat colour edit turned the neon shirt pink/purple; the reference keeps the shirt yellow and only tints the frame → hue ±0.25 + RGB tint (green / blue / orange) per beat.
- A metal mirror without an env map renders black → light-blue emissive panel instead.
- Crank arm boxes: rotation.x = −angle (the box points along −y at angle 0).

## Snowmen with stick arms (snow1, 2026-12-03) — `shared/snow_kit.js`
- `snowman({ crooked, hat, scarf, monocle, shades, size })` uses `ik2` for its two-part stick arms: hands go to LOCAL targets (shovel handle, door, bell rope, wave, push-up floor) while the body hops, leans, tips over (`fall`) or melts (`melt` + puddle).
- Push-ups for a body without legs: `lean` ≈ 2.6 tips the snowman forward and the IK hands stay on the floor targets; bounce the lean with sin(t).
- Lumpy "handmade" snowballs: noise on x/z + (x+y) only — noise on y alone makes horizontal rings (looked like a tyre man).

## Duo selfie lip-sync remakes with BLOCK avatars (side1 "From side ta side", 2026-12-03)
- Block avatars: `armR` sits at +x = the screen RIGHT when the avatar faces the camera (it is NOT the anatomical right). I first "mirrored" the arms and the hug arm hung down in the middle — check the first still.
- Hands at chest/face with long nails pointing up: upper arm slightly forward (armX ≈ −0.6 … −1.0) + elbow folded strongly (elbowX ≈ −1.9 … −2.35). armX −1.25 with elbow −1 left the forearm hanging and the nails pointing down.
- Phone-selfie framing for two people shoulder to shoulder: camera ≈ 3.3 m away, low (chest height), looking up, fov ≈ 62 → the ceiling fills the top third like a real front-camera video; characters ≈ ±0.6 m apart.
- Mouths: vocal band (300–3400 Hz) RMS of the reference at 30 fps (voice.json) → '~a/~e/~o' face shapes, only inside the lyric windows read from the TikTok captions.

## "Give the viewer the hand" (cat1 v3, 2026-12-04)
A paw/hand held out TO THE VIEWER = body stays square to the camera (no turn), `armRx ≈ −1.9` (forward AND up towards a camera that looks down),
`armRz` slightly negative for the right arm (positive swung it out to the side), elbow straight, a small up-down shake (`sin(t·9)·0.08`).
Check from the real camera: from above a forward arm is foreshortened — the open hand must face the lens.

## Meme remakes: overlays from the reference (bru1, 2026-12-05)
Do NOT copy the reference's text box / emoji caption into the remake by default — the user found the "ay bru 😭😭😭" box ugly and had it
removed. Copy the picture (framing, people, timing, black bars), leave the creator's caption and the TikTok end screen out; ask only if
the text IS the joke.
Also leave out the reference's black letterbox bars: the user wants the full 9:16 picture (bru1). Re-frame for portrait: tighter FOV
(head + chest, shoulders may be cut at the sides) and fill the top with a raised back row of people instead of empty wall.

**Silent lip-sync remake:** `video-studio/shared/ref_voice.py <video> voice.json en` reads mouth opening per picture, syllable starts, words and tempo out of the reference sound.
