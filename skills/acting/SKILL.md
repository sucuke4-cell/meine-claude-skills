---
name: acting
description: "Makes the block characters in the user's three.js story videos act instead of standing still: heads that look at what matters (lookAt), a startle on every scare (flinch), listeners who nod while others talk (listen), comedy double takes, shivering, plus rules for reaction shots and who looks where in every shot. acting_kit.js, pure functions of t, combined with story_kit act(). Use in every scene with more than one character, on every scare or reveal, and when the user says characters look stiff or robotic."
---

# Acting: characters react, look and listen

Tool: `video-studio/shared/acting_kit.js`.

```js
import { lookAt, flinch, listen, doubleTake, shiver } from '../../shared/acting_kit.js';
act(tamsin, 'scared', { ...HOLD, ...lookAt(tamsin, twinA.position.clone().add(v3(0, 2.4, 0))), ...flinch(t, vs('coats') + 1.15) }, 0.5);
act(odell, 'flat', { ...listen(t, 3) }, 0.4);                         // listening while Tamsin talks
act(kid, 'surprise', { headY: doubleTake(t, vs('gag'), 1) }, 0.6);    // comedy double take
```

## Rules
1. **Eyes and head go to the story's point of interest** in every shot: the speaker, the monster, the object that matters. Use `lookAt` with a world point at head height. Nobody stares into empty space unless the script wants it.
2. **Every scare gets a flinch** on the frame of the sound hit (`flinch(t, tHit)`). Every reveal gets a reaction shot of a face (0.6–1.2 s) before the next line.
3. **Listeners are never frozen:** `listen(t, seed)` gives small nods and tilts, and each character gets a different seed.
4. **Comedy beats:** `doubleTake` (look, away, snap back), a held deadpan face for 0.8 s after a silly line, a shiver for cold or fear.
5. The face expression and the body agree: scared face → hands up/back; happy → open arms; sad → head down (headX +).
6. One clear action per character per shot. Too many moves at once read as noise.

Related: `motion-director` (smooth motion), `move-library` (85 moves), `lip-sync`, `shot-guard`.
