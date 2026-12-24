---
name: world-realism
description: "Believable, atmospheric worlds for the user's three.js story videos in the anime-realism look (from the viral reference study 06-reference-anime-monster-story.md): realism from DEPTH LAYERS and ATMOSPHERE instead of detail on one object. shared/realism_kit.js gives a shader sky with two lit cloud decks and a sun/moon glow (skyDome), mountain ridges that fade into the horizon colour (mountainRings), rolling hills with a flat play area (terrain + heightAt), instanced wind-blown grass (grassField), half-buried noise rocks (rocks), drifting mist sheets (fogCards), embers/fireflies/dust (embers), a far skyline with fires and smoke (distantCity), a real mirror floor for void/dream places (mirrorFloor) and glowing creature eyes (glowEyes); buildWorld(scene, 'duskHill' | 'nightVillage' | 'void') wires a whole preset. Use for every new exterior and every dream/void place, and whenever the user says a world looks fake, flat, empty, cheap or not like the reference."
---

# World Realism — depth + atmosphere

Tools: `video-studio/shared/realism_kit.js`. Test scene: `video-studio/episodes/_worldtest` (4 shots per preset with one character for scale).
Characters for this look: `shared/avatars_anime.js` (`makeAnimeAvatar`: anime eyes, tears, wrinkles, worn clothes), test scene `episodes/_animetest`.

## 1. Three layers in every shot
| Layer | What | Kit |
|---|---|---|
| FAR | sky with lit cloud decks + sun/moon glow, 2–3 mountain rings, far city/fires | `skyDome`, `mountainRings`, `distantCity` |
| MID | hills (never a flat plane), rocks, houses/props from prop_kit | `terrain`, `rocks`, `timberHouse`, `lantern` |
| NEAR | grass at the lens, mist sheets, particles in the air | `grassField`, `fogCards`, `embers` |
If a shot shows only one layer behind the character, move the camera lower (grass in front) or turn it toward the far layer.

## 2. Aerial perspective
Farther = lighter + closer to the horizon colour. Mountains and the far city are `MeshBasicMaterial` already blended toward `horizon` (fog: false), the near land gets `FogExp2` (density 0.004–0.014). Never let far objects stay crisp and dark: that is what makes worlds look like a toy box.

## 3. Use
```js
import { buildWorld, glowEyes } from '../../shared/realism_kit.js';
const W = await buildWorld(scene, 'duskHill', { keepClear: [[x, z, r]] });   // r around houses/sets (no grass/rocks inside)
scene.fog = W.fog;                       // in renderAt, after the camera is placed:
W.update(t, camera);                     // sky follows the camera, grass wind, mist, embers, fire flicker
y = W.heightAt(x, z);                    // put characters/props ON the hills
T.finish(t, C, { mood: W.mood, night: mood === 'night' });
```
Override any preset part: `buildWorld(scene, 'duskHill', { override: { sky: {...}, fog: [col, dens] } })`. Several worlds in one episode: build all, toggle `W.group.visible` per scene.

## 4. Presets (light_kit moods `duskred`, `night`, `void`)
- **duskHill** — red/orange sky with lit clouds, dark-red ridges, dusty hills, dry grass, rocks, embers, a burning city on the horizon.
- **nightVillage** — moonlit blue, stars, mist in the valley, dark green grass, fireflies; add `timberHouse` + `lantern` + warm PointLights.
- **void** — black-blue nothing, real mirror floor (reflections of eyes and the hero), faint blue mist; add `glowEyes` and a soft blue PointLight near the hero (else the hero disappears).

## 5. Lessons (2026-12-17 test)
1. Smoke as big flat sheets high in the sky reads as dark STAINS. Smoke = columns of puffs above each fire, coloured into the haze.
2. The terrain edge is visible from aerials: terrain size ≥ 900 and mountains beyond it.
3. Warm/red light + warm skin = orange faces. Keep the camera fill (`edge`) neutral white in red moods and use paler skin tones (0xf0d0bc).
4. The camera fill (`camFill`) of night moods washes out close-ups: camFill ≤ 2 for faces at ≤ 3 m.
5. Grass blades ≥ 0.02 wide look like paper strips at the lens: blade 0.012, clumps 0.5–1.1 scale.
6. Before using a new world in a video: render the 4-shot test (wide low, aerial, front medium, over-the-shoulder) and SEND it to the user first (user rule: show designs first, wait for OK).

## 5b. Night, light beams, wet floor, waterfall (learned 2026-12-24)
- **Night = cold light from above + small warm pools + real black between them.** Put the warm spots on what matters (door, stairs, hero).
- A lamp inside a lantern: the paper must not cast a shadow, or the box swallows the light. Add a soft glow card in front.
- Small hidden warm lamps under roofs make wood readable. A mountain in front of the moon may get its own light, films cheat like this too.
- **Light beams** need four things: strong sun, thin haze, DARK shade, narrow openings. More fill light kills the beam. A beam starts inside a window or roof, never in the air.
- **Wet floor**: dark stone, weak bumps, puddles from one large noise, and something bright BEHIND the wet place that can mirror.
- **Waterfall**: rock right behind the lip, water first goes forward and then down, many single streams of different width, drops at the edges, spray at the foot.
- Mist: half as much as you think. Render once without it and compare.
- Rocks: a ball pressed flat by about 11 planes, little noise, always sunk into the ground, in groups of large, medium, small.
- Trees from leaf cards: dark cards inside, light ones on top, and shading normals pointing away from the middle of the crown.
- Try six light settings on one small contact sheet before the big render.

## 6. Clothes per genre (user rule 2026-12-17)
Worn/dirty clothes (`makeAnimeAvatar` `wear` 0.5–0.8) ONLY for dark anime monster/fantasy/survival stories. Every other genre gets its own style:
| Genre | Clothes | `wear` |
|---|---|---|
| Monster / dark fantasy / survival | vests, torn sleeves, patches, dirt | 0.6–0.8 |
| Comedy / meme | clean, bright, bold colours, fun accessories | 0–0.1 |
| Mystery / Krimi | coats, scarves, muted browns/greys, uniforms | 0.1–0.2 |
| Heart / wholesome | soft knits, warm pastels, school clothes | 0–0.15 |
| Horror (everyday) | plain normal clothes, pyjamas, rain jackets | 0.2–0.3 |
| Adventure / action | jackets, boots, backpacks, belts | 0.3–0.5 |
Write the chosen style next to each character in STORY.json before building.

## 7. Eyes (test scene `episodes/_eyetest`)
- **User picks (2026-12-17): ray aura (`halo`, now the default glowStyle) for characters, scary BLUE monster eyes (now the default of `glowEyes`).**
- Character glow: `face: { glow: 0x4a9aff, glowStyle: 'halo' | 'ring' | 'sparks' | 'soft' }` (anime_face.js). 'sparks' also needs `eyeSparks(av)` from realism_kit added to the scene + `.userData.update(t)` each frame.
- Monster eyes: `glowEyes({ scary: true, size: 7, color, hot })`: slanted, bloodshot, slit pupils, a soft darkness behind them that hides the stars, slow narrowing and twitching pupils. Put them high (y ≥ 15 at 70 m) so the hero's head never covers them.
