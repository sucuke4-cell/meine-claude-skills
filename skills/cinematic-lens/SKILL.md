---
name: cinematic-lens
description: "Gives the user's three.js story videos a film camera look (lens_kit.js): depth of field for close-ups (sharp face, soft background), directional motion blur for flights, chases and whip pans, film grain and a touch of chromatic aberration so CG does not look plastic, light shafts (god rays) through clouds, windows and cave mouths, dust bursts for landings and stomps, and footprints in snow/sand/mud. Use for close-ups, emotional beats, action shots, any scene with strong sunlight, every landing/impact, and when the user says it looks flat, cheap or not realistic."
---

# Cinematic lens

```js
import { addLens, godRays, dustBurst, footprints } from '../../shared/lens_kit.js';
const lens = addLens(stage);                                    // once, after setupStage
// every frame, before T.finish:
lens.set({ t, focusOn: headP(otto), aperture: 0.004 });         // close-up: background soft
lens.set({ t, blur: { x: 1, y: 0.3, amt: 0.6 } });               // fast flight / chase / whip
lens.set({ t });                                                // wide shot: only grain 0.035 + ca 0.3 (default)
const rays = godRays({ pos: v3(-2, 14, -8), dir: v3(0.25, -1, 0.35), length: 18 }); scene.add(rays);   // rays.userData.update(t)
const dust = dustBurst({ pos: landingPoint, t0: vs('land'), size: 1.4 }); scene.add(dust);              // dust.userData.update(t)
```
## When to use what
| Shot | Lens |
|---|---|
| Close-up / emotional line | `focusOn` the speaker's head, aperture 0.003–0.005 |
| Medium two-shot | focus on the speaker, aperture 0.002 |
| Wide / establishing | no DOF (everything sharp), grain only |
| Flight, chase, fall, whip pan | `blur.amt` 0.4–0.8 in the movement direction |
| Sunny forest, church, cave, clouds | `godRays` behind the subject, opacity 0.12–0.2 |
| Landing, stomp, fall, explosion | `dustBurst` at the contact point on the exact frame |
| Snow, sand, mud walks | `footprints` along the path |
## Costs / rules
- DOF renders the scene twice → only in close-ups/medium shots (`focusOn: null` turns it off).
- Keep grain ≤ 0.05 and ca ≤ 0.5 (more looks broken on phones).
- Render one still of a DOF shot first: the first frame of a page once came out wrong (WebGL warm-up), check stills from all workers.

Related: `threejs-postprocessing`, `vfx`, `mood-skies`, `cuts-and-camera`, `fine-details`.
Light moods that blend over time (exposure, fog colour, lamp strength as one table): `looks` in `film-scene-kit` (`video-studio/scene_kit`).
