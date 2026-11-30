---
name: body-motion
description: "Makes the people in the user's story videos feel alive between and during their lines (body_kit.js for block avatars): idle variety instead of frozen standing (weight shift foot to foot + one small behaviour every 4–7 s: scratch head, look away, cross arms, tap foot, check hand, stretch, shrug), mood sets (nervous, proud, sad), beat gestures on the stressed words while speaking plus a nod at sentence ends, head-first turns (gazeLead) and quick reactions (startle, laugh, wince, proud). Use for every character in every shot, and when the user says characters look stiff, robotic or just stand there."
---

# Body motion — nobody stands like a statue

```js
import { bodyLife, talkBeats, gazeLead, reactTo } from '../../shared/body_kit.js';
const mix = (...ps) => ps.reduce((a, p) => { for (const k in p) a[k] = (a[k] || 0) + p[k]; return a; }, {});
act(otto, 'worried', mix(bodyLife(t, 3, { mood: 'nervous' }), talkBeats(t, VO.rocks), gazeLead(t, vs('notrock'), -0.7), reactTo(t, vs('notrock') + 0.3, 'startle')), 0.6);
```
| Layer | What it adds |
|---|---|
| `bodyLife(t, seed, { mood, calm })` | weight shift + rotating small behaviours (in 0.12 s, hold, out); moods: nervous (scratch, look away, tap), proud (cross arms, stretch), sad (head down, check hand) |
| `talkBeats(t, VO[key])` | hand flick on stressed words (numbers, CAPS, first word, never/only/every…, words before ! ?), nod at sentence ends |
| `gazeLead(t, t0, yaw)` | head turns first, body follows 0.25 s later |
| `reactTo(t, t0, kind)` | startle · laugh · wince · proud, 0.7–1.2 s |
## Rules
1. Every visible character has `bodyLife` (different `seed` each, so they don't move in sync).
2. Speaker: `talkBeats` on its line; listeners: `listen()` (acting_kit) or a `reactTo` on the punchline — never pure idle.
3. One behaviour at a time; big gestures only on stressed words; feet stay planted unless walking (motion-director walk).
4. Use `move-library` for big actions (run, climb, throw); body-motion is the layer that fills the time between them.

Related: `motion-director`, `move-library`, `acting`, `lip-sync`, `dragon-motion`.

## Elbows + biceps (meme2 "bicep heart", 2026-11-30)
- `makeBlockAvatar({ elbows: true, muscles: 0..1.5, muscleColor })` splits each arm into upper arm + forearm. Pose keys `elbowLx/elbowRx` (bend forward, negative) and `elbowLz/elbowRz` (sideways); the biceps bulges the more the elbow bends. Works with `applyBlock`, `T.act` and `grip` (props sit on the forearm). Old avatars without `elbows` are unchanged.
- Ready poses: `FLEX.bicepHeart(k)` (arms + head make a heart; signs found by test: armLz −2.7 / elbowLz −1.3, right side mirrored), `FLEX.doubleBiceps(k)`, `FLEX.noodle(t, k)` (shaky failed flex). Finger heart (hands at the chest, face stays free): `armLx −0.4, armLz 0.35, elbowLx −1.25` (mirror R). Test sheet: `episodes/_flextest`.
- New face `'sleep'` (eyes fully closed) for sleeping characters.
