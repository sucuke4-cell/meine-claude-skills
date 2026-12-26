---
name: vfx
description: "Effects for magic and danger beats in the user's three.js story videos (fx_kit.js): fire with flame tongues, embers and flickering light; explosions with flash, fireball, smoke, debris, shock ring and light pulse; magic bursts; glowing auras with orbiting sparkles; branching lightning; rising smoke columns; glowing trails behind wands or fairies. All deterministic with update(t). Use for spells, wishes, transformations, fights, fireplaces, campfires, storms and every 'something magical happens' moment."
---

# VFX

```js
import { fire, explosion, magicBurst, aura, lightning, smokeColumn, trail } from '../../shared/fx_kit.js';
const boom = explosion({ position, t0: 12.4, size: 1.5 }); scene.add(boom);   // every frame: boom.userData.update(t, camera)
```
- **Effects are beats:** put them exactly on the word ("Poof", "BOOM", "wish") and add a sound (foley: impact, magic_rise, chime) and a flash cut (cut_kit `flash`).
- **Light matters:** every effect brings its own point light, which lights faces and walls. Keep it.
- **Scale:** the size is in metres for ~2.8 m avatars. Fire size 1 suits a campfire, 0.45 a fireplace.
- **Night:** effects shine most against `mood-skies` night and `creature-craft` readable darkness.
- **Test:** `episodes/_fx`.
- **Black hole, suction, cracking glass, burst in steps:** recipes and the painted disc picture are in `film-scene-kit` (`video-studio/scene_kit`). Its curves (`steps`, `thrown`, `spiral`, `decay`) are plain JavaScript and fit every `renderAt(t)` scene.
