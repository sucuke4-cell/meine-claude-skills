---
name: power-rise
description: "Power-fantasy / leveling / 'weakest becomes strongest' stories for the user's anime-realism Shorts (dark hunter manhwa genre like Solo Leveling — techniques only, never its characters, names, armour or story): hero at the very bottom, a visible game SYSTEM window with one rule, gates/portals in a normal town, the low point that is also the awakening, a level/rank counter, the silent 'rise' beat before a mass reveal, low-angle power shots with aura and glowing eyes, a doubter's reaction payoff; ≤ 120 s. Visual kit shared/armor_kit.js (shadowArmor, powerAura, gate, shadowSoldier, spikyHair) + the SYSTEM window card (episodes/_powertest/index.html #sys). Use for every leveling, hunter, gate, system, awakening, shadow-army, 'level 0' or anime power-up story, and when the user mentions Solo Leveling, manhwa or power-ups."
---

# Power Rise — weakest → strongest in under 2 minutes

Study: `video-studio/creator-pack/07-reference-dark-hunter-manhwa.md`. Test scene: `video-studio/episodes/_powertest` (armour, aura, face, gate, system window, army).
Use together with: `story-architect` (STORY.json), `world-realism` (worlds, anime faces, eyes), `impact-fx` (hits), `hook-lab`, `voice-emotion`.

## 1. Beats (STORY.json roles)
| Role | Time | Must show |
|---|---|---|
| `bottom` | 0–20 s | the hero is the weakest, through ONE humiliating detail (a rank card "E", a broom, a laugh) |
| `rule` | ≤ 6 s | the world rule in the title + a SYSTEM window or rank board |
| `gate` | 20–40 s | danger in a normal place (portal in a laundromat or bus stop); he is the one who stays |
| `awaken` | 40–55 s | near-death = the awakening; system window "You have been chosen…" |
| `level` | 55–75 s | the counter goes up + his posture changes (hunched → straight) |
| `rise` | 75–100 s | 1 s of silence → one whispered word → mass reveal wide shot |
| `doubter` | 100–120 s | the person who mocked him reacts; twist line; question to the viewer |

## 2. Kit
```js
import { shadowArmor, powerAura, gate, shadowSoldier, spikyHair } from '../../shared/armor_kit.js';
spikyHair(hero, {}); shadowArmor(hero, { glow: 0x9a4aff });         // in renderAt: hero.userData.armorUpdate(t)
const aura = powerAura(hero, { color: 0x9a4aff }); scene.add(aura);  // aura.userData.update(t)
const g = gate({ radius: 2.6, color: 0x7a3aff }); scene.add(g);      // g.userData.update(t)
const s = shadowSoldier({ seed }); scene.add(s); s.userData.riseAt(t, t0);   // rises out of the floor
```
- Armour can appear piece by piece: hide `hero.userData.armor.parts` and show them over 1–2 s from the feet up (the transformation beat).
- SYSTEM window: an HTML card (`#sys` in `_powertest/index.html`): 1 rule window + 1 LEVEL UP window per video, max 3; hide the caption while it shows.
- Army: always a purple BACKLIGHT (DirectionalLight from behind, ~4) or the soldiers vanish in the dark; read them as silhouettes with eye dots.

## 3. Shots
- Power reveal: low camera (y 0.4–0.7), look up, backlight, aura, slow push-in; the bystanders step back.
- Calm hero, chaos around him: the hero barely moves; camera shake only on the world.
- Silhouette before face: the first shot of the new form shows eyes + outline only.
- Colour code: purple = hero power, blue = system, red = danger / red gate.

## 4. Rules
- OWN designs only: no copies of existing characters, armour, emblems or names. Our emblem = crescent split by a bolt.
- Max 2 min, one complete story; Part 2 only if Part 1 clearly blows up.
- Always send the test images (armour, world, system window) to the user BEFORE building the video.
- Clothes: normal clothes before the awakening (worn only if the genre is dark/survival), armour after.
