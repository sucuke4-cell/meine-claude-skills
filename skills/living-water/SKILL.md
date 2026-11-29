---
name: living-water
description: "Makes water look alive in the user's three.js story videos instead of a flat blue plane: GPU Gerstner ocean waves with sharp crests, moving ripple glints, deep-to-turquoise depth colour, sky reflection (fresnel), crest and shoreline foam, storm strength and sky colour per shot (water_kit.ocean), a heightAt() for floating boats and fish, splashes with droplets and a spray ring, expanding ripple rings, and flowing rivers/waterfalls with scrolling foam streaks. Use for every sea, lake, river, pond, well, rain puddle or magic liquid, and when the user says water looks flat, dead, still or just blue."
---

# Living Water

Tool: `video-studio/shared/water_kit.js`. Example: `episodes/fish1` (sea, storm, fish splash, release ripples).

## Why (user feedback, 2026-11-29)
"Liquid like water is just blue with nothing behind it — it looks a bit dead. It should look like it moves" (example: the fish story).

## What real-looking cartoon water needs (and what the kit does)
1. **Shape that moves:** several waves with different directions and wavelengths travelling at different speeds (Gerstner sum). Crests are sharp and troughs round. Amplitude follows `storm` (0 calm … 1 storm).
2. **Small detail on top:** animated noise bent into the normal. The sun then sparkles in moving glints, even on calm water.
3. **Colour with depth:** dark deep blue in the troughs and turquoise on the wave faces. Grazing angles reflect the sky colour (fresnel), so the water picks up the mood (blue day, grey storm, orange sunset).
4. **Foam where water breaks:** white on the crests (much more in a storm) and a foam band at the beach (`shoreZ`, `shoreDir`).
5. **Interaction:** splashes when something jumps or falls in, ripples where something touches the surface, boats and fish ride the waves via `heightAt(x, z, t)`.
6. **Never a single flat colour, never still.**

## Use
```js
import { ocean, splash, ripples, stream } from '../../shared/water_kit.js';
const sea = ocean({ size: 900, segments: 260, shoreZ: -2, shoreDir: -1, deep: 0x0a3550, shallow: 0x1a8aa0, sky: 0xa8d4ff }); sea.position.set(0, 0, -200); scene.add(sea);
// every frame:
sea.userData.update(t, { storm, sky: moodSkyColour });          // storm 0..1; pass deep/shallow for night or storm colours
boat.position.y = sea.userData.heightAt(boat.position.x, boat.position.z, t);
const sp = splash({ position, t0: 3.2, power: 1 }); scene.add(sp); sp.userData.update(t);
const rp = ripples({ position, rings: 4, period: 1.4, radius: 2 }); scene.add(rp); rp.userData.update(t);
const river = stream({ width: 4, length: 40, speed: 1.2 }); river.userData.update(t);   // { vertical: true } = waterfall
```
- **Shore:** `shoreZ` is the z of the beach line. With `shoreDir` +1 the water lies at larger z, with −1 at smaller z. Waves calm down near the shore, and nothing is drawn on the land side.
- **Segments:** 200–260 for a camera close to the water. Fewer is fine for far views.
- **Night:** `deep: 0x061a2a, shallow: 0x123a50, sky: 0x2a3a6a`, plus the moon from `mood-skies`. The glints then come from the moon and key light.
- **Ponds and wells:** use `ocean({ size: 10, segments: 60, calm: 0 })` (`calm: 0` gives tiny waves) plus `ripples`.

## Checklist
- [ ] Water moves in every shot (also when the shot is "calm").
- [ ] Colour has depth + reflects the sky mood; foam on crests/shore.
- [ ] Anything entering/leaving the water makes a splash or ripples; floating things use `heightAt`.
- [ ] Water never shows through the beach/land (shoreZ set).

Related: `mood-skies` (sky colour + moon for reflections), `living-worlds`, `fine-details`, `glitch-guard`.
