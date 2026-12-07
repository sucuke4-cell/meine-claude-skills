---
name: hand-props
description: "Props that really sit in the characters' hands in the user's three.js story videos (hand_kit.js): grip kinds fist / thrust / up / hang / palm / pinch that follow the arm, two-handed carry (front, overhead, back, hip), lanterns and cups that stay upright, toss on an arc with spin, hand-over between characters, handPos() for effects, and the 1.6× scale rule for the ~2.8 m block avatars. Use whenever a character holds, carries, gives, throws or picks up anything."
---

# Hand Props

```js
import { grip, carry, toss, handOver, handPos, place } from '../../shared/hand_kit.js';
grip(av, sword, { kind: 'fist' });          // every frame (idempotent)
grip(av, lantern, { kind: 'hang' });        // stays vertical
grip(av, cup, { kind: 'palm' });            // stays upright on the hand
carry(av, crate, { kind: 'front' });        // + M.move('carry', …) for the arms
toss(scene, ball, handPos(av), target, t, t0, 0.8, { height: 1.4, size: 1.6 });
handOver(t, tSwap, letter, avA, avB, { kind: 'pinch' });
```

- **Grip kinds:**
  - `fist` (stick/sword pointing forward)
  - `thrust` (the prop continues the arm when pointing a wand or stabbing)
  - `up` (torch upright)
  - `hang` (lantern, bucket)
  - `palm` (cup, apple)
  - `pinch` (letter, key)
- **Scale:** the block avatars are ~1.6× a real person. Hand props are scaled to match automatically. Props standing next to them in the world should also be ×1.6.
- **Pose the arm with move_kit:** carry, carryOverhead, eat, read, castSpell, throwIt, pickUp.
- **Time grip changes to the move:** pickUp at d > 0.6, throwIt at d ≈ 0.45.
- **Test:** `episodes/_hands`.

## grip() makes the prop visible (shop1 lesson, 2026-11-30)
`grip()` always sets `prop.visible = true`. To hide a held prop in a shot (a close-up where it would block the face), set `prop.visible = false` **after** the grip call, not before. Build props in real metres (a trash bag has a 0.2 m radius, not 0.35): grip scales them by HAND × avatar scale.

- scare1b (2026-12-07): a pocket watch built with radius 0.5 came out as a 1 m disc in the hand — grip() scales props to the character from REAL metres. Build hand props at real size (watch ≈ 0.1 m wide) or wrap them in a group with an inner scale; never set the scale of the gripped object itself (grip overwrites it).
