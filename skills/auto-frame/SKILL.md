---
name: auto-frame
description: "Stops trial-and-error in the user's three.js story videos: frame_kit.js frameOn() places the camera so chosen characters/creatures fit the 9:16 frame (caption and title zones kept free), model_check.mjs renders any new model from 4 angles with automatic warnings (feet not on the ground, floating parts, NaN), and code_guard.py catches editing mistakes in scene.js (syntax, code swallowed by an inline // comment, objects created but never added to the scene). Use for every new model or creature, every shot that must show a whole body or two characters, and before every render."
---

# Auto-frame + model-check + code-guard (2026-11-30)

Why: in the dragon sessions many renders were wasted — heads/feet/wings cut off in portrait, a giraffe-necked dragon, floating hats, hidden eyes, legs bent backwards, and twice an inline comment that swallowed code (the dragon was invisible in every frame).

## 1. Framing: `shared/frame_kit.js`
```js
import { frameOn, frameShot } from '../../shared/frame_kit.js';
C = frameOn([dragon, otto], { dir: 0.4, elev: 0.15, fov: 52 });            // both fully in frame, seen from angle 0.4 (0 = from +z)
C = frameOn([dragon.userData.head], { dir: 0.5, pad: 1.5, fov: 40 });       // head close-up
C = frameShot([otto], { dir: -0.2, push: 0.15 })(u);                       // with a slow push-in
```
- Portrait: horizontal view ≈ 56 % of the vertical one — frameOn computes both and takes the larger distance.
- Keeps the subject between the title zone (top 12 %) and the caption zone (bottom 18 %).
- `pad` 1.1 = tight, 1.5 = room around, 2+ = wide.
- **Close-ups inside a circle/crowd** (crew1 lesson: 4 of 29 shots showed only the back of the person opposite): `clearView(C, headP(who), [...people])` after the shot hides everyone standing on the sight line between camera and face. Use it in every scene where people stand in a ring, queue or crowd.
- **Winged creatures are framed by their core automatically** (`corePoints`: feet + body + head + saddle, not wing tips + tail). A grown westernDragon: 7.8 m camera distance instead of 18.9 m → the dragon is ~2.4× bigger in frame. Wings-spread hero shot on purpose: `frameOn([d], { core: false })`. The local `dp()` helper of dragonegg1 is no longer needed.

## 2. New models: `shared/model_check.mjs`
```bash
node shared/model_check.mjs creature_kit.js westernDragon '{"color":11022380,"age":0.5}' out/check.jpg
```
→ sheet front · 3/4 · side · back + size + warnings (feet not on y = 0, parts touching nothing, NaN). Then LOOK at it: face visible from the side? proportions? hats/props attached? Only then use the model in a story.

## 3. Before every render: `shared/code_guard.py <ep>` (runs in build.sh)
Fails on syntax errors, on code after an inline `//` comment (`… ; // note scene.add(x)`), and on avatars/creatures that are created but never added. Rule for me: never put a `//` comment into the middle of a line during replacements — use `/* … */`.

Related: `glitch-guard`, `cuts-and-camera`, `story-shorts-playbook`.

## 9:16 line-ups (trend batch 2026-12-04)
Portrait width is only ~0.55 × the height: a row of 5 characters needs ~2× the distance you think (mars1: 2.4 m → 4.6 m). Seated couples:
frame on the midpoint of their HEADS (`headP`), not on the seat (kisscam1: faces ended at the bottom edge).

## Angles, not guesses (lights1, 2026-12-09)
Horizontal field of view in 9:16 = `2·atan(tan(fov/2)·0.5625)` → fov 40 ≈ 23°, fov 50 ≈ 29°, fov 60 ≈ 36°. Before placing a two-person shot,
compute the angle between the two heads as seen from the camera: if it is more than ~70 % of that number, one of them is cut off
(lights1 scene 5: Nell and the neighbour were 39° apart → empty wall in the middle, nobody in frame). Fix by putting them in DEPTH
(one near, one far, nearly on one line, ~10° apart) instead of side by side, or by moving the camera back and widening the lens.
Same rule for "character + something behind them" (the flickering porch light of no. 15): first compute where the target projects
(`pos.project(camera)`), then make sure no post or wall stands on that line (pick.mjs).
- Over-the-shoulder on a small character with big hair = a wall of hair. For "what she sees" use a TRUE POV (camera just in front of
  her eyes) and hide her for that shot — the shot guard then no longer complains that the speaker is off-screen.
- A camera that stands inside a tree crown, wall or another person is blocked: shot guard reports "view blocked 0.x m in front of the
  camera". Move it, or hide the object if it is entirely behind the lens.
- Overhead/drone shots from 70–90 m: point-light glows must be ~5× bigger there (sprite scale 7 instead of 1.3), or the "map of lights"
  is unreadable.
- glitch_check's z-fight audit uses world bounding boxes: identical houses rotated around a circle can be reported as z-fighting with
  their neighbours. Give each copy a tiny height offset (num·2 mm).
