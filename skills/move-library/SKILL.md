---
name: move-library
description: "A library of 85 ready, smooth character moves for the block avatars in the user's three.js story videos (move_kit.js): locomotion (walk, run, sneak, tiptoe, march, skip, limp, backstep, stagger, carry), idles (proud, nervous, tired, cold, bored, arms crossed, look around), gestures (wave, point, beckon, stop, shrug, nod, head shake, thumbs up, clap, salute, facepalm, think, scratch head, shush, bow, hug, handshake, high five), emotions (cheer, jump for joy, laugh, cry, sad slump, scared, jump back, angry stomp, fist shake, sigh, gasp, proud), actions (knock, pick up, throw, push, pull, dig, hammer, stir, type, read, eat, yawn, peek, hide, kneel, sit down, stand up, jump, fall, get up, climb, swim, sleep), fight/magic (punch, block, dodge, cast spell, victory) and dances — each with anticipation, ease, overshoot/settle and follow-through built in, plus blend/sequence/chain helpers for smooth transitions. Use whenever a character has to DO something in a story video, when planning shots, or when the user says movement is stiff, repetitive, limited or 'always the same'."
---

# Move Library — 85 smooth moves, ready to use

Tool: `video-studio/shared/move_kit.js`. Preview sheets: `episodes/_moves` (one still per move), smoothness test: `episodes/_moveseq`.

## Research basis (2026-11-29)
- **Which moves a story needs:** big motion libraries group clips into locomotion, idles, gestures, emotes/dances, fighting and everyday actions (Mixamo / Meshy categories; Roblox's default emotes are wave, point, cheer, laugh and dance).
- **How they stay smooth:** the 12 principles of animation (Thomas & Johnston): anticipation before the action, slow in/slow out, overshoot + settle (follow-through), overlapping action (head and arms lag the body), arcs, and timing.
Everything here is our own code; nothing is copied from those libraries.

## How to use
```js
import * as M from '../../shared/move_kit.js';
T.act(av, 'beam', M.move('wave', t, t0), 0.6);                         // one move started at t0
T.act(av, 'smile', M.blend(t, [['walk', t0, { dist }], ['wave', t1]]));  // layered: walking legs + waving arm
T.act(av, 'smile', M.sequence(t, [['walk', 0, { dist }], ['wave', 1.6], ['shrug', 3.2], ['bow', 5]]));  // a chain with 0.25 s crossfades
M.duration('jumpJoy')   // seconds a one-shot needs (loops = Infinity)
```
- Cycles (walk/run/sneak/carry…) take `{dist, stride}`; with `travel()` the feet match the ground speed.
- `{k: 0.5}` makes any move smaller (a subtle version).
- Keep the idle energy low while a move plays (`T.act(..., pose, 0.4–0.6)`) so the move reads clearly.
- Moves that change the body height (sitDown/standUp/kneel/fallBack/jump) also need the root moved (`T.sitY`, root y) over the same time.

## Rig facts (measured on the avatar, front view)
- **Arms forward:** raw `armLx` / `armRx` negative.
- **Arms out and up:** raw `armLz` NEGATIVE, `armRz` POSITIVE. The opposite sign crosses the arm in front of the chest. Older episodes used `armLz +2.4` for "arms up", which crossed the arms over the head.
- **Legs forward:** `legL` / `legR` negative.
- **Head and body:** `headX` + looks down, `bodyX` + leans forward.
- **Conversion:** `move_kit` is written in a readable convention (+ = raise) and converts it to the rig automatically. When writing raw poses by hand, use the measured signs above.

## Picking moves for a scene (variety rules)
1. **Every speaking beat gets a gesture**, and the same gesture is never used twice in a row by the same character.
2. **Every emotion beat gets a full-body move** (cheer, sadSlump, scared, angryStomp), not just a face.
3. **Every action in the narration is shown** (knock, pickUp, push, climb, castSpell).
4. **Background characters get different idles** (proud, bored, nervous, lookAround) so a crowd never moves in sync.
5. **One-shots get their real duration** (`M.duration`); don't cut a move off mid-way. Start the next move with `sequence`, so there are no pops.

## All moves
| Move | Use for |
|---|---|
| `walk` | normal walk — loop |
| `run` | run / chase — loop |
| `sneak` | creep, sneak up, burglar — loop |
| `tiptoe` | quiet steps, past a sleeping monster — loop |
| `march` | proud / soldier / parade — loop |
| `skip` | happy kid, carefree — loop |
| `limp` | hurt, tired, old — loop |
| `backstep` | backing away scared — loop |
| `stagger` | dizzy, drunk on magic, hit — loop |
| `idleProud` | hands on hips, hero, boss — loop |
| `idleNervous` | anxious, fidgety hands — loop |
| `idleTired` | exhausted, sad, sleepy — loop |
| `idleCold` | shivering, winter, scared — loop |
| `idleBored` | waiting, bored, unimpressed — loop |
| `armsCrossed` | stubborn, judging, cool — loop |
| `lookAround` | searching, lost, suspicious — loop |
| `wave` | hello / goodbye (right hand) — 1.6s |
| `waveBig` | calling from far away, over here! — 1.8s |
| `point` | look there! / accuse (right arm) — 1.4s |
| `pointUp` | idea!, the sky, up there — 1.4s |
| `beckon` | come here — 1.8s |
| `stopHand` | stop! / wait — 1.3s |
| `shrug` | I don't know — 1.2s |
| `nod` | yes — 1s |
| `headShake` | no — 1.1s |
| `thumbsUp` | great! / approve — 1.3s |
| `clap` | applause, happy — 1.6s |
| `salute` | yes sir, respect — 1.6s |
| `facepalm` | oh no / embarrassed — 1.6s |
| `thinkChin` | thinking, planning, hmm — 2.2s |
| `scratchHead` | confused — 1.8s |
| `shush` | be quiet! — 1.4s |
| `handsHips` | confident, scolding — 1.8s |
| `bow` | thank you, respect, apology — 1.6s |
| `wipeBrow` | phew, relief — 1.5s |
| `callOut` | shouting, hands round mouth — 1.6s |
| `hug` | hug (place the 2 avatars 1.1 m apart) — 2.2s |
| `handshake` | deal, meeting — 1.6s |
| `highFive` | team win — 1.1s |
| `cheer` | yay! win — 1.8s |
| `jumpJoy` | jump for joy — 1.2s |
| `laugh` | belly laugh — 1.8s |
| `cry` | sobbing, hands over face — 2.4s |
| `sadSlump` | disappointed, lost hope — 2.2s |
| `scared` | flinch / cower — 1.6s |
| `jumpBack` | surprise jump-back (move the root back 0.6 m too) — 1s |
| `angryStomp` | tantrum, furious — 1.4s |
| `fistShake` | angry threat — 1.5s |
| `sigh` | sigh, give up — 1.8s |
| `proudChest` | proud, showing off — 1.8s |
| `gasp` | shock, hands to mouth — 1.2s |
| `knock` | knock on a door (stand 0.7 m in front) — 1.4s |
| `pickUp` | bend down and pick something up (attach the prop to armR at d > 0.6) — 1.6s |
| `throwIt` | throw (release the prop at d = 0.45) — 1.2s |
| `push` | push a heavy door / cart — 2s |
| `pull` | pull rope / lever / root — 2s |
| `carry` | carry a box / basket in front (walks if o.dist given) — loop |
| `carryOverhead` | carry something big overhead — loop |
| `dig` | dig / shovel / sweep — loop |
| `hammer` | hammer, chop, work at a bench — loop |
| `stir` | stir a pot, cook, magic potion — loop |
| `type` | typing, phone, writing — loop |
| `read` | reading a book / letter — loop |
| `eat` | eating, drinking (cup in armR) — loop |
| `yawnStretch` | wake up, tired — 2.4s |
| `peek` | peek around a corner / tree (hide behind it) — loop |
| `hide` | crouch and hide, cover head — loop |
| `kneel` | kneel down (talking to a kid, proposing, praying) — loop |
| `sitDown` | sit down (also lower the root with T.sitY over the same time) — 1s |
| `standUp` | stand up (raise the root over the same time) — 1s |
| `jump` | jump up / over a gap — 1s |
| `fallBack` | fall on the back (knocked over, faint) — 1.2s |
| `getUp` | get back up after fallBack — 1.4s |
| `climb` | climb a ladder / rope / tree (move root up) — loop |
| `swim` | swimming (lay root at water level) — loop |
| `sleep` | dozing while standing/sitting — loop |
| `punch` | punch / hit — 0.8s |
| `block` | guard, protect face — loop |
| `dodge` | dodge sideways — 0.9s |
| `castSpell` | magic, release a spell at d = 0.65 — 1.8s |
| `victory` | fist in the air, triumph — 2s |
| `dance1` | party dance — loop |
| `dance2` | groove / twist — loop |
| `dance3` | hands-up jump dance, celebration — loop |
| `celebrate` | bouncing with joy (crowd) — loop |

Related: `motion-director` (principles, walk/run, faces), `story-video-studio`, `creature-craft` (animal moves are in the creature builders).
