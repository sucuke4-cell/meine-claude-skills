---
name: pace-and-polish
description: "Measured tempo and cinematic polish for the user's three.js story shorts, from a study of 58 viral story Shorts (used only as a benchmark, never copied): first word at 0.0 s, fast voice (~260 words/min, almost no silent gaps), a new shot every ~1.5-2.5 s, a camera that never stops (still in only 4 % of frames, pushing in in 56 %), and cinematic light (key + soft fill + strong rim), foreground/middle/background depth, glowing signs, silhouette accessories and white pop-up captions. Ships pace_check.py (measures words/min, gaps, shot length, still frames) and light_kit.js (lightRig, MOODS, rimShade, aimRim, neonSign, priceTag, foreground cards). Use when scripting, timing, staging, lighting or checking any story video, and when the user says a video is slow, boring, flat, dull, empty or not viral enough."
---

# Pace and Polish

Benchmark (median of 58 viral story Shorts on 10 channels). These are TARGETS to measure against — not a style to copy.
Never take another creator's story, characters, names, place or signs. Keep the user's own look (Lilita captions, block avatars).

## 1. Tempo (the biggest weakness found in our own videos)
| Measure | Viral median | Our target | rain1 / bestday1 / words1 (before this skill) |
|---|---|---|---|
| First word | 0.0 s | ≤ 0.3 s | 0.12 / 0.15 / 0.15 ✔ |
| Words/min over the WHOLE video | 261 | ≥ 200 | 127 / 112 / 119 ✘ |
| Silent gaps > 1.2 s | ~0 | ≤ 2 planned beats | 12 in rain1 ✘ |
| Shot length | 1.5 s | 1.5–2.5 s | median 3.0 s, many 5–6.5 s ✘ |
| Still frames | 4 % | < 10 % | 5 % ✔ |

How to get there:
- **Script**: write ~2.3–2.6 words per second of video (a 60 s short ≈ 140–155 words). Cut filler, merge short lines.
- **Voice gaps**: in make_vo.py keep the gap between lines at 0.15–0.35 s. Only 1–2 deliberate pauses (the twist, the last line), max 1.2 s.
  The narrator stays am_adam 0.82 +6 st (do not change the voice); tempo comes from less silence, not faster speech.
- **Shots**: one new framing every 1.5–2.5 s → 2–3 `stations`/`seq` entries per sentence (wide → close → reaction). A shot > 4 s must be split
  (other angle, punch-in, insert of a prop, reaction face).
- **Camera never stops**: every hold creeps in (`creep`, `still()` with lerp toward look); 50–60 % of frames push in.
- **Opening**: start with a rule. "In this world…" is used 3× more often than "In this town…" — alternate both, never the same opener twice in a row.
- After the encode run:
```bash
python3 video-studio/shared/pace_check.py video-studio/episodes/<name>      # reads timeline.json + out/<name>.mp4
```
Fix every `[FIX]` line before sending (re-time the VO, split long shots).

## 2. Cinematic light (light_kit.js)
"Flat" = light from everywhere. Cinematic = one clear direction:
- **KEY**: strong, warm-ish, from 45° beside the camera and above, casts the shadows.
- **FILL**: soft, cooler, from the other side, ~25 % of the key.
- **RIM**: strong light from BEHIND the subject → bright edge on hair, shoulders, head tops; separates characters from the background.
```js
import { lightRig, MOODS, rimShade, RIM, aimRim, neonSign, priceTag, foreground, placeForeground } from '../../shared/light_kit.js';
const rig = lightRig(scene, { mood: 'bright' });          // new episodes: replaces hemi/sun/fill
// per frame: rig.update(camera, subjectPos, 'golden')  |  mood change: rig.blend('bright', 'storm', k)
ALL.forEach(a => rimShade(a)); RIM.set(MOODS.golden.edge, MOODS.golden.edgeI);   // fresnel edge glow on characters
// episodes with their own sun moods: keep them and add only a rim light: aimRim(rimLight, camera.position, C.look)
```
- **One mood per place/beat**: `bright` (shops, happy day), `whisper` (secret, closer, darker), `night` (blue + one warm lamp),
  `golden` (ending, warm), `storm`. Plan the mood row next to the scene list.
- **Glow**: things that shine (signs, screens, lamps, stars) get emissive + bloom. `neonSign('OPEN', {color})` with `.flicker(t)`.

## 3. Depth: foreground / middle / background
- Background: big world (big-worlds skill). Middle: the characters. Depth comes FIRST from these two layers and from the camera angle.
- **Foreground cards (leaves, bush, grass, fence, lamp) are the EXCEPTION, not the default.** The user does not want things covering the
  screen without a reason. Use one ONLY when all of these are true:
  1. the object really exists at that spot in the place (the camera stands behind a hedge, under a tree, behind a fence, inside a shop shelf);
  2. the shot needs it (spying/hiding, peeking, "we are watching from far away", a reveal from behind something);
  3. it stays at the very edge, covers ≤ 1/6 of the frame, never a face, the action, a sticker or the captions.
  If any answer is no → no foreground card. Most shots have none. Never add one just "for depth".
- When used: `placeForeground(foreground('leaves'|'bush'|'grass'|'fence'|'lamp'), shotStartCam, shotLook, { side: ±1, down: ±0.9, fov, frac: 0.35 })`
  with the SHOT'S START camera (parallax), and check the still at 1 fps.
- Fill places instead: shelves with depth, many items in different sizes, small signs and price tags (`priceTag('99c')`), a few background people.

## 4. Characters (avatars_block.js)
- **Silhouette signature**: every main character gets ONE accessory you could recognise as a shadow:
  `hat`, `glasses`, `headphones: color`, `apron: color`, `bowtie: color`, `backpack`, `satchel`, `scarf`, `chain`, `pearls`, `fur`.
  Two main characters never share the same signature. Pick it from their role (seller → apron, music kid → headphones).
- Eyes already have highlights; faces must CHANGE with the story (plan a face per beat).
- Never stiff: idle breathing + blinking always (motion-director), gestures while talking, anticipation and a little overshoot on big moves.

## 5. Captions
Our captions already follow the benchmark (pop-in with a small bounce, thick font, dark outline, inside the safe zone, synced to the voice).
Keep Lilita (the user's signature). Keep them mostly WHITE; colour only for one key word per sentence (rain = blue, sun = yellow…), never boxes.

## 6. Checklist before rendering a new episode
1. Script words ÷ planned seconds ≥ 2.3?  2. VO gaps ≤ 0.35 s except 1–2 beats?  3. 2–3 shots per sentence, none > 4 s?
4. Light mood per scene + rim on all characters?  5. Foreground card ONLY where it fits the place and the shot needs it (usually none)?  6. Each main character has a signature accessory?
7. `glitch_check.mjs` passes (glitch-guard)  8. After encode: `qa.py` and `pace_check.py` without `[FIX]`.

Demo: `video-studio/episodes/_polishtest` (rain1 scenes with rim light, headphones, neon sign, foreground cards) → `out/polish_vorher_nachher.jpg`.
