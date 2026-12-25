---
name: motion-director
description: "Makes every movement in the user's code-rendered (three.js) story videos smooth, natural and alive — characters AND objects: easing, anticipation, overshoot and settle, weight, feet that never slide, blinking, breathing, head-before-body turns, reactions, bouncing and swinging props, camera breathing. Use whenever scene.js animation is written or fixed for a story video, or when the user says the movement looks stiff, robotic, jerky, unnatural or 'not fluid enough'."
---

# Motion Director

Goal: no frame of a video may look like a frozen statue or a robot. Tools: `video-studio/shared/motion_kit.js` (characters + objects) — every helper is a **pure function of time t**, because frames are rendered in parallel and out of order (never keep state between frames, never use `Math.random()` in renderAt).

## The 10 rules (check them for EVERY shot)
1. **Nothing is ever 100 % still.** Every visible character gets `idle(t, seed)` added to its pose (breathing, weight shift, head drift) and `faceFrame(base, t, speaking, seed)` for its face (blinks every 2.5–5 s, varied lip flap). Even "steady" cameras get `camBreath(t, 0.015)`.
2. **Never snap between poses.** Use `track([[t0, poseA], [t1, poseB, 'outBack']], t)` or `mixPose(a, b, weight)`. Hard pose changes only on a camera cut.
3. **Ease everything.** Linear movement looks robotic. Starts/stops of walks use `travel()` (accelerate + brake); camera moves use `E.inOut`/`E.smoother`; pops use `E.outBack`.
4. **Anticipation → action → overshoot → settle.** Gestures use `gestureW(t, t0, hold)` (small pull back, fast move, slight overshoot, tiny wobble, relaxed return). Big actions (jump, throw, punch, door slam) get a visible wind-up of 0.15–0.3 s.
5. **Feet never slide.** Walk/run pose comes from DISTANCE travelled: `walk(dist, 2.4 * scale)` / `run(...)`, where `dist` is the same number that moves the character. Fade the walk in/out with speed (no legs swinging while standing).
6. **Overlap: head first, body later.** Turns use `turnTo(t, t0, fromYaw, toYaw)` — eyes/head lead, body follows 0.1–0.2 s later and settles.
7. **Reactions are physical.** Surprise/shock = `take(t, t0)` (squash down, pop up, arms out) plus the face change on the same frame; sad = head drops slowly over 0.6 s; happy = little bounce (`hipY` up 0.05 for 0.3 s).
8. **Objects obey physics.** Dropped/thrown things: `bounce()` (gravity, energy loss, squash on impact, settle), `arc()` for throws, `swing()` for hanging things that get touched, `wind()` for plants/flags/hair, `popScale()` instead of appearing out of nowhere. Coins spin while flying; doors swing open with `E.outBack`; cups/plates never teleport into hands — move them along an arc during the hand move.
9. **Timing tells emotion.** Fast + snappy (0.15–0.3 s) = comedy, shock, action. Slow (0.8–1.5 s) = sadness, love, realisation. Hold still-ish (only idle) for 0.5–1 s after a big reveal so it lands.
10. **Secondary motion sells life.** Hair/hats/bags/ears/tails lag or swing a little after the main move (`swing(t, tStop)` after a stop, dog `update()` wags its tail); clothes/flags ripple in wind.

## How to wire it (block avatars)
```js
import { idle, walk, travel, gestureW, take, turnTo, mixPose, addPose, applyBlock, faceFrame, bounce, camBreath, E, track } from '../../shared/motion_kit.js';
const d = travel(t, 2.0, 3.0, 6);                       // walk 6 m from t=2 to 5 with accel/brake
av.position.set(x0 + d, 0, z);
const spd = clamp(Math.min(t - 2, 5 - t) / 0.4);         // 0 when standing, 1 at full walk
let p = addPose(idle(t, seed), mixPose({}, walk(d, 2.4 * av.scale.x), spd));
p = mixPose(p, addPose(p, { armRz: -2.5 }), gestureW(t, 5.4, 0.8));   // wave with anticipation
p = addPose(p, take(t, 7.1));                             // shocked reaction
applyBlock(av, p); setBlockFace(av, faceFrame('smile', t, speaking(av), seed));
```
`applyBlock` replaces `poseBlock` and also handles hip bob, breathing and squash. Blink texture = face `'<expr>~b'` (built into avatars_block).

## Review step (before the full render)
Render a 3–4 s test clip of the most complex shot at 30 fps (`RANGE=a-b`) and watch it at full speed; check: snaps? sliding feet? frozen characters? objects appearing from nothing? linear camera? Fix, then render the whole video. Example scene: `video-studio/episodes/_motiontest/scene.js`.

## Humanoid bosses and fights
Start with skill `real-motion` (real recordings + a check of every frame). This skill then adds easing, camera and rhythm. Never slow a whole clip down evenly: long load, fast strike, long stop.
