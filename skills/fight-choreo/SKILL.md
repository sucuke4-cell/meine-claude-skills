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
