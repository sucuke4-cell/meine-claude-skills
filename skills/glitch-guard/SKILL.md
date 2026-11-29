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
