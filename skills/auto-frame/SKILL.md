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
