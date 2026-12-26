---
name: fight-choreo
description: "Fight scenes that feel like the viral Roblox 'cutscene test' fights for the user's three.js story videos (R6-style block avatars): a pose library for fighting (guard, crouch, dash, dodge, claw strikes, flip, air kick, block, uppercut, landing, recoil, flying, sword poses), keyframed tracks with snap/overshoot easing, hit-stop on every hit, impact frames (red with white silhouettes), speed-line tunnels, white flashes, sparks/shockwaves, and a shot list with Dutch angles and a new camera angle every 0.3–1.0 s. Kit: video-studio/shared/fight_kit.js; example: episodes/level0/fight2.js. Use for every fight, duel, battle, boss, sword or martial-arts scene and when the user says a fight looks stiff, slow, boring or not like the reference."
---

# Fight Choreo — R6 fights that hit hard

Reference studied 2026-12-18 (user's TikTok screen recording: two Roblox R6 "cutscene test" fights, ~24 s and ~13 s).
Copy the TECHNIQUES only, never characters, names or the exact choreography of someone else's video.

## 1. What the reference does (measured frame by frame, 4 fps)
- **Whole body in every move:** deep wide stances (hips low, legs spread sideways), torso leans 30–40° into strikes, twists for wind-ups, full-body flips in the air, characters thrown through the air and landing in a crouch with one hand down.
- **Rhythm:** short anticipation (2–6 frames) → strike in 2–4 frames (snap) → freeze 2–4 frames (hit-stop) → follow-through and recovery. Big moments get slow motion instead (jumps, flips).
- **Camera:** a new angle every 0.3–1.0 s; Dutch tilt (horizon at 10–20°) on most shots; very low angles looking up; extreme close-ups of faces between exchanges; tracking shots that follow a thrown body; wide establishing shots with the fighters small on a tilted floor.
- **Effects:** radial speed-line tunnel behind a charging fighter; white flash on hits; the impact frame = picture turned into white silhouettes on red with white diagonal streaks (a few frames); weapon thrown/stuck in the ground; debris.
- **Story inside the fight:** exchange → advantage → reversal → final blow. A face close-up (smirk / glowing eyes) before the turn.

## 2. Craft rules (research: animation mentor / CG wire / game-dev hit-feel / StudioBinder fight coverage)
- Anticipation makes a hit heavy; a short one feels explosive, a long one menacing. Strikes use `ease: 'snap'`.
- Hit-stop (`impact_fx.hitTime(u, HITS, {hold: 0.12})`) on EVERY landed hit, not just the big ones.
- One impact frame (`redImpact`) per fight, on the turning point. White flashes ≤ 0.7 opacity, 2 frames.
- Plan it like a storyboard first: a table of beats (time, attacker move, defender reaction, shot, effect).

## 3. Tools — shared/fight_kit.js
- `FP` poses, `applyFP(av, pose)`, `blendFP(a, b, k)`; `track(keys)(t)` → sample; `place(av, sample)` (rotation order YXZ, hip drop).
- Keys: `{ t, p: 'pose', pos: [x,y,z], ry, rx, rz, arc, ease }` — `arc` lifts the move into a jump, `rx: -2π` = a flip (keep it on all later keys).
- `speedTunnel(t, amt, {y})`, `redImpact(t, on)`, `whiteFlash(t, times)`, `resetOverlays()` — call the overlays EVERY frame (they hide themselves).
- Reset fighters at the start of every segment (`applyFP(av, 'idle')`, rotation 0) or a lean leaks into the next scene.

## 4. Camera + light rules
- Portrait frame: two fighters 2–5 m apart need the camera 6–8 m to the side (fov 60–66) or put them one behind the other.
- Close-ups: light by distance — `camFill = clamp((dist − 1) × 2.4, 0.8, 10)`, lift ≤ 1.35 when the camera is < 2.5 m away (faces blew out white at camFill 10).
- A face close-up of a fighter who is blocking: shoot from the side (yaw ≈ 1 rad) — from the front the crossed arms hide the face.
- Never put the camera where a fighter will dash through (it ended up inside the knight).

## 5. Checklist before rendering
1. Beat table written (≥ 6 exchanges for 8–12 s, one reversal, one finisher).
2. Every hit: sound + spark/burst + shake + hit-stop (+ flash on the big ones).
3. Shots: ≥ 10 angles in 10 s, ≥ 1 low angle, ≥ 1 tracking, ≥ 2 face close-ups, ≥ 1 wide.
4. Stills at every shot start; then a preview clip for the user BEFORE the real render (user rule).

## 6. More references (2026-12-18): anime dagger cutscene + energy fight
- **Weapon reveal:** the weapon floats in the air and slowly turns in a close hero shot (1 s), then flies into the hand with a flash → `shadowDagger()` rising from the hero's shadow (fight3.js 0.6–2.05 s).
- **Dash smoke streak** behind every dash/teleport → `dashTrail(scene).draw(t, [{t0, a, b}], cam)`.
- **Slash barrage:** the attacker becomes a blur that hits from 6 sides in 1.5 s while the camera orbits the victim; crisscrossing white→violet crescents + orange spark streaks → `slashFX(scene).draw(t, [{t0, pos, rot, r, col}])`.
- **Delayed cut:** the hero lands behind the enemy in a finishing pose, a beat of stillness, THEN all slashes flash at once.
- **Negative impact frame** (`impact_fx.animeImpact`) for one hit, **cosmic star-burst frame** (`cosmicFrame`) for the aerial finisher, **red impact frame** (`redImpact`) for the slam — max one of each per fight.
- **Launch → air combo → slam:** uppercut sends the enemy up, the hero jumps after him, spinning slash, slam into the ground with a white ring + crater dust + shake.
- Example with all of it: `episodes/level0/fight3.js` (14 s, 9 hit-stops, ~25 shots).

## 7. v4 — fluid bodies (user 2026-12-18: "the characters still don't move right — make it alive, 1:1 like the dagger video")
Frame study of the dagger reference at 10–12 fps (2.8–5.8 s and 13.4–17.4 s):
- The fighter lives LOW: slides in with the body almost horizontal, grabs the weapon in a one-knee crouch, then a deep split lunge
  (front leg far forward, back leg far back, hips near the floor, torso 40–45° forward, one blade low along the ground, the other high behind).
- In that lunge the body keeps turning slowly (torso twist + arms circling) while the camera orbits close and low — calm before the storm,
  then a face close-up, then a painted smear transition straight into the slash barrage.
Tools that make this possible on rigid R6 blocks:
- `track2` = Catmull-Rom through all keys (no stop at every key → fluid); `hard: true` / `ease: 'snap'` only on strikes.
- `placeG` plants the lowest sole on the floor every frame (deep stances never float or sink); keys with `air: true` for jumps.
- Overlapping action: `placeG(av, s, { lag: track(t - 0.07) })` → arms and head trail the body.
- `paintWipe` for the smear transition; `shadowDagger` v2 (serrated spine, lightning inlay, prong guard, ridged grip, gem).
- `shadowArmor(av, { claws: false })` → plain gauntlets when the hero holds weapons.
- Example: `episodes/level0/fight4.js`.

## 8. v5 — READABLE over flashy (user 2026-12-18 after v4: "I watched it several times and still don't know when he took the dagger;
##    it looks like he does the splits and flails around; the aura is stuck in his legs; I want to SEE what happens, then a clear finisher")
- One action per shot, every beat ≥ 0.8 s, medium-wide framing with BOTH fighters fully in frame (camera 5–7 m away, fov 54–60);
  close-ups only for the weapon catch, one roar, one face. Slow motion on the flip and the finisher instead of more cuts.
- Important moments get their OWN shot: the weapon must visibly land in the open hands (hands + weapon in frame, flash on contact).
- No extreme split stances on R6 blocks (rigid legs read as "doing the splits"); wide lunges ≤ 0.6 rad per leg.
- Hide body auras during fights (the flames sit inside the legs in low stances); keep the glow on eyes/blade/wisps.
- Always end with a clear finisher: launch → air X-slash that breaks the enemy's weapon → slam into a crater → hero pose from behind → the enemy tries to rise and kneels.
- Check every shot direction: in which way does the hero FACE? (A summon shot from his back hid the whole moment.)
- Example: `episodes/level0/fight5.js`.

## 9. Roblox Studio as a second engine (2026-12-18, test clip `video-studio/out/roblox_fight_test.mp4`, 15.7 s)
Since the move to the user's Windows PC, Roblox Studio is connected (MCP). A fight can be built and filmed there instead of three.js:
- `video-studio/roblox/build_fight_scene.lua` (Edit): night arena + two R6 block fighters (body parts + extra parts with attribute `Bone`).
- `video-studio/roblox/FightDirector.lua` (ModuleScript in ReplicatedStorage, run on the **Client** in a playtest): same ideas as fight_kit —
  poses, keys with `snap`, floor planting by the lowest corner, hit-stop holds, slow motion window, 15 shots, sparks/burst/flash/red impact/ring+dust/shake.
  `M.Setup()`, `M.Preview(t)` for stills, `M.Play()`; `M.Events` logs every sound cue in real time.
- Recording: `video_capture` (Client) gives an mp4 (1168×656, 30 fps). Find the start with `ffmpeg freezedetect` (end of the first freeze = Play start),
  event video time = start + logged time. SFX with earshot, mixed by peak offset (earshot prints "peak at X s": start the file X s earlier).
Lessons:
- **White viewport** after the Claude app restarted = Studio window minimized/hung, not the lighting. Ask the user to bring Studio to the front.
- The default camera scripts overwrite a Scriptable camera → `BindToRenderStep(..., RenderPriority.Last)` that re-applies the CFrame every frame.
- Edit changes do not reach a running playtest → stop + start after every module change.
- Night scenes: torches alone leave fighters black. Key + blue rim PointLights + a soft light that follows the camera, dimmed by distance
  (`clamp((dist−1)×0.16, 0.35, 1.8)`); turn off the place's default Bloom/SunRays/DoF and `Sky.CelestialBodiesShown` (second white moon).
- R6 contact distance ≈ 3.3–4.4 studs between torsos (arms 2 studs) — at 3.2 they overlapped; kicks need ≈ 2.5.
- Rigid R6 legs: "kneel" with one leg forward + one back reads as splits → defeated pose = slumped sitting (both legs forward 1.15–1.35 rad, head down).
- **Bosses with weapons:** take the strike from a real recording (skill `real-motion`, table of clips), let the solver find the weapon path, measure how far the blade passes from the player and set jump or roll to that moment. Write one line per attack: who is hit, how high, how he escapes.
- **Measure two fighters against each other** (2026-12-26): `video-studio/blender_film/pair_check.py motion.npz` finds bodies and blades inside each other and the true frame of contact. In a running pass give each one a lane of 1.5 studs or more. A guard points the blade ACROSS the own body, never at the other one, or it stands in his chest.
