---
name: cuts-and-camera
description: "Transitions and camera tricks that keep attention in the user's story Shorts (cut_kit.js): whip pan, white flash, dip to black, iris circle, zoom-blur punch, glitch, coloured swipe — drawn as overlays exactly at the cut — plus crash zoom, dolly zoom (vertigo), POV through a character's eyes, over-the-shoulder dialogue, dutch angle (roll) and slow orbit. Use when planning shots, for every location or time change, and when the user says the video feels flat or the cuts are boring."
---

# Cuts & Camera

```js
import { cuts, crashZoom, dollyZoom, pov, overShoulder, dutch, orbit } from '../../shared/cut_kit.js';
const cut = cuts(stage.renderer.domElement, [['whip', 8.2], ['flash', 13.5], ['dip', 20.1], ['iris', 36.0]]);
// in renderAt: cut.update(t)  ·  C = dutch(crashZoom(C, t, 14.0), 0.15)  ·  C = overShoulder(a, b)
```

**Which cut for what**

| Cut | Use for |
|---|---|
| `whip` | another place / "meanwhile" |
| `flash` | magic, memory, impact |
| `dip` | time passes, sad beat |
| `iris` | storybook ending |
| `zoomBlur` | sudden realisation |
| `glitch` | curse, dream, tech |
| `swipe` | playful change |

- **Place the scene switch exactly at the cut time.** The effect hides the jump.
- **Use transitions on purpose:** 2–4 per video. A hard cut is still the default.
- **Camera tricks:**
  - crash zoom on reactions
  - dolly zoom once per video at most (realisation or horror)
  - POV when the character discovers something
  - over-the-shoulder for every dialogue exchange
  - dutch angle for danger
- **Roll:** `story_kit.finish` applies `C.roll`.

## POV rule (aboard_full, 2026-11-30)
In a point-of-view shot (camera at a character's eyes), hide that character for the shot (`av.visible = false`). Otherwise the back of their own head or hair fills half the frame. The same goes for any shot where the camera sits inside or just behind a character. A close-up of A that points toward B, who stands close by, puts the camera inside B: hide B for that shot (Odell in Tamsin's "home" close-up).

- Lesson (crew1, 2026-12-02): shot cycles like `[a,b,c][Math.floor((t - start)/0.45) % 4]` crash when the cut happens a few ms BEFORE `start` (cut offset −0.06): negative floor → −1 % 4 = −1 → undefined character → render dies at 75 %. Always `Math.max(0, Math.floor(...))` for cycle indices.

## Reaction inserts need ≥ 0.8 s (pets1, 2026-12-03)
- A shot list that switches speaker ↔ listener at every line boundary produced 0.25 s listener inserts; qa.py flagged them as "single-frame pops" and they feel like glitches. Merge any shot shorter than 0.8 s into its neighbour (or hold the listener for a full beat after the line).

## Tension scenes
Breaking in steps, black before the bang, slow motion after the first instant: `film-scene-kit` (`video-studio/scene_kit`). Rule for neighbouring shots: angle at least 25 degrees different or size at least 1.6 times different.
