---
name: impact-fx
description: "Punchy hit, text and light effects for the user's story Shorts (shared/impact_fx.js, recipes adapted from video-shotcraft, Apache-2.0): anime impact frame (3 negative frames + speed lines) for the one biggest hit, hit-stop (the picture freezes 2 frames per hit and catches up), combo counter ×1 ×2 ×3 + flying hit numbers, flying-word tunnel, typewriter that types the wrong word and corrects it, glitch text, linear spotlight reveal, paparazzi flashes, empty black beat and a freeze-frame tag ('Yep. That's me.'). Use on fight/kick/slap/landing beats, comedy corrections, reveals, dream or overthinking moments, and when the user says hits feel weak or text is boring."
---

# Impact FX (2026-12-01)

Recipes studied in **video-shotcraft** (Vincentwei1021, Apache-2.0 — attribution kept in the file) and rebuilt for our three.js pipeline: DOM/canvas overlays, pure functions of `t`, no installation, **no sounds copied**. File `video-studio/shared/impact_fx.js`, test sheet `video-studio/episodes/_impactfx`.

## Setup (once per scene.js)
```js
import { animeImpact, hitTime, comboCounter, hitNumber, flyingWords, typewriter, glitchText, spotlight, flashes, blackBeat, freezeFrame, useCanvas } from '../../shared/impact_fx.js';
useCanvas(stage.renderer.domElement);
```
Call every effect **every frame** (it hides itself when inactive).

## Which effect for which beat
| Beat | Effect | Rule from the recipe |
|---|---|---|
| THE biggest hit of the video (spin kick, giant landing) | `animeImpact(t, t0, {x, y})` | exactly 3 frames, once per video; x/y = the point of impact |
| every hit in a fight | `hitTime(t, HITS)` for the picture (captions stay on real t) | freeze 2 frames, then catch up — no lasting delay |
| 2–3 hits in a row | `comboCounter('k', t, HITS, {label: 'KICK '})` + `hitNumber(...)` | every hit BIGGER (pulse 1.3/1.45/1.6, tilt −2/−4/−6°) or it does not read as a combo |
| dream, overthinking, a list ("nap, snack, nap…") | `flyingWords(id, t, t0, 2, words, {hot: [...]})` | 12–30 words, one highlighted word |
| comedy correction ("Mango is LAZY → A LEGEND") | `typewriter(id, t, t0, {prefix, wrong, right})` | slow wrong word, hesitation, fast right word |
| something is wrong / a strange word ("MATTE?!") | `glitchText(id, t, t0, 1.4, text)` | glitch at start and end, a tiny flicker in the middle |
| reveal / "only Dex could see" | `spotlight(t, t0, dur, {x0, y0})` | grow LINEARLY — no easing |
| fame, photos, a celebrity moment | `flashes(t, [t1, t2, t3])` | 2 frames per flash, 3 flashes |
| silence before a punchline | `blackBeat(t, t0, 0.2)` | the black frame stays EMPTY |
| "Yep. That's me." freeze meme | `freezeFrame(t, t0, 1.0, {label})` + `hitTime(t, [t0], {hold: 1.0})` | shutter flash + corner brackets |

Use at most 2 different strong effects per video (animeImpact, flyingWords, glitch); hits and flashes are fine more often. Combine with `motion-presets` (stickers) and `cuts-and-camera` (crash zoom before an anime impact).

Related: `motion-presets`, `cuts-and-camera`, `vfx`, `motion-graphics-styles`, `sound-world` (a hit needs a hit sound on the same frame).

## Lesson 2026-12-02 (scam1 + meta1): effects called inside ONE scene stayed on screen for the rest of the video
freezeFrame / typewriter / glitchText layers were only hidden when the effect was called again — once the scene changed, nobody called it,
so the last frame of the overlay stayed until the end (scam1: "STEVE #14" frame for 100 s → 3000 frames re-rendered). Fixed in the tools:
storyTools.begin() calls window.__fxReset() every frame, so every impact_fx layer starts hidden and only effects called in that frame show.
Still: check a contact sheet with stills AFTER every effect's scene.

## Hits that share one clock
For a scene with many hits put all marks in one table and take shake, flash, black and slow motion from `film-scene-kit` (`video-studio/scene_kit`); `node check.mjs` finds hits without a sound and more than 3 flashes in a second.
