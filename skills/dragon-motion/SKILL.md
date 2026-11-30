---
name: dragon-motion
description: "Makes the dragons in the user's three.js story videos move like living animals instead of statues: varied idle (breathing, looking around, tail swish, wing stretch, sniff, head tilt, shake, yawn), lizard-like walk/run with correct footfall order and spine wave, takeoff with crouch and steep leap, flight with strong downstroke and folded upstroke, glide, landing with wing flare and knee absorb, roar with anticipation and wing flare, sneeze, eat, sleep curled up, happy, bow, curious, plus look-at with head leading the neck. Use whenever a westernDragon / wyvern appears in a scene, when a dragon should act (fly, land, roar, eat …), or when the user says the dragons look stiff, robotic or lifeless."
---

# Dragon Motion — dragons that feel alive

Code: `video-studio/shared/dragon_moves.js` → `dragonMove(dragon, t, { mode, k, dist, pos, yaw, look })`.
Works with `westernDragon` and `westernDragon({ wyvern: true })` from `creature_kit.js` (all DRAGON_TYPES, any `age`, with or without saddle).
Demo of every move: `episodes/_dragonmoves` (24 s clip, each move labelled).

## How to use it in scene.js
```js
import { dragonMove } from '../../shared/dragon_moves.js';
// call it INSTEAD of dragon.userData.update(...) — once per frame
dragonMove(nugget, t, { mode: 'idle', pos: v3(2, 0, -4), yaw: 0.6, look: headP(otto) });
dragonMove(nugget, t, { mode: 'walk', dist: metresWalked, pos, yaw });
dragonMove(nugget, t, { mode: 'roar', k: (t - vs('roar')) / 1.8, pos, yaw });   // one-shot moves take k = 0..1
```
| mode | what it does | k? |
|---|---|---|
| `idle` | breathing + weight shift always; every ~3.5 s a new behaviour: look around, tail swish, wing stretch, sniff the ground, curious head tilt, head shake, yawn | – |
| `walk` / `run` | lateral-sequence footfalls (LH → LF → RH → RF), swing legs lift, spine bends side to side with the feet, hips/chest bounce twice per stride, head stays steady, tail follows the hips. Pass `dist` (metres moved) so feet never slide | – |
| `takeoff` | 0–0.3 crouch + wings raised high (wind-up), 0.3–0.55 leap at ~55°, then powerful flaps while climbing (moves the dragon up/forward from `pos`) | ✓ |
| `fly` | flap cycle: downstroke 42 % (strong, wide), upstroke 58 % with the wing folded in; body rises on the downstroke, head stays steady, legs tucked, tail streams | – |
| `glide` | wings flat and open, slow soaring wobble | – |
| `land` | slower flaps, wings flare up and back to brake, legs reach forward, touchdown at k 0.7, knees absorb with a small overshoot, wings fold | ✓ |
| `roar` | anticipation (head back, mouth shut) → thrust forward, jaw wide, wings flare, body lunges, jaw/neck tremble → settle | ✓ |
| `sneeze` | small jerky wind-up with the head lifting, then a snap forward + down | ✓ |
| `eat` | head down, chomping jaw, side-to-side tilt | – |
| `sleep` | curled up: head on the ground, tail around, wings tucked, slow breathing | – |
| `happy` | fast tail wag, little hops, head bobbing | – |
| `bow` | head low, front leg forward, wings open a little | ✓ |
| `curious` | leans in, head tilts left/right, small sniffs | – |
| `look: Vector3` | (any mode) turns the head toward a world point; the head turns most, the neck less | – |

## Rules (from the research, applied in the code)
1. **Never one loop.** Idle behaviour changes every few seconds (game idle practice: longer, varied idles stop the robot look).
2. **Head leads, tail follows.** The head moves first, the neck follows, the tail reacts last (overlapping action).
3. **Flight:** the downstroke is the power (wide, fast), the upstroke is a tight, folded recovery (bats fold the wings on the upstroke). Big dragons flap slower than small ones.
4. **Walk like a lizard, not a robot:** footfall order LH, LF, RH, RF; the spine bends to the side in time with the feet; the body bobs twice per stride; feet are synced to the distance moved.
5. **Anticipation before every big action:** crouch before takeoff, head back before the roar, wind-up before the sneeze.
6. **Takeoff steep, landing braked:** leap at 30–60°, land with flared wings, legs forward, knees absorbing the weight.
7. **Size = speed:** time runs × 1/√scale, so a baby Nugget is quick and twitchy, the giant Nugget slow and heavy.
8. Every joint is set absolutely every frame (frames render out of order in parallel workers).

## Story tips
- Show emotion with the body, not only the face: happy = tail wag + hops; scared = crouch (use `bow` with small k); proud = `roar`; tired = `sleep`.
- Dialogue next to a dragon: give it `idle` + `look` at the speaker, so it listens.
- Cut on the action: start a shot on the anticipation (crouch), cut at the peak (leap), as in `cuts-and-camera`.

## Sources (2026-11-30 web research)
- DreamWorks, "Flap Flap Away — Animation Cycle Multiplexing" (8 flap phases, tip overshoot, several cycles needed): https://research.dreamworks.com/wp-content/uploads/2019/10/talk_multiplexing_stage2.pdf
- Animation Mentor, birds in flight (strong broad downstroke, tight upstroke, head leads, tail last): https://www.animationmentor.com/blog/tutorial-how-to-animate-birds-in-flight/
- Game Developer, "Animating four-legged beasts" (shared footfall pattern): https://gamedeveloper.com/art/animating-four-legged-beasts
- Autodesk 3ds Max help (a quadruped walk = two offset biped cycles; hips/chest as offset bounces): https://download.autodesk.com/us/3dsmax/2011/help/files/WS1a9193826455f5ff-40ceff981229d6a8d2c-5e1e.htm
- Scientific Reports 2020, 3D motion of the lizard spine (side bending synced to the limbs): https://www.nature.com/articles/s41598-020-64140-y
- PLOS ONE, bat takeoff from a platform (steep 30–60° ascent): https://pmc.ncbi.nlm.nih.gov/articles/PMC3290531
- Phys.org, bats fold the wings on the upstroke: https://phys.org/news/2012-04-energy-wings-upstroke.pdf
- Wikipedia, idle animation (varied, longer idles avoid a robotic look): https://en.wikipedia.org/wiki/Idle_animation
- Animation Mentor on How to Train Your Dragon 2 (eagles, bats, owls, albatross as reference): https://www.animationmentor.com/?p=39090

Related: `creature-craft` (the dragon models), `motion-director`, `move-library` (humans), `cuts-and-camera`, `acting`.
