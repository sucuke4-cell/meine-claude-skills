---
name: motion-presets
description: "Gives every sticker, title card and prop in the user's story videos a lively, varied entrance and exit instead of the same pop: 10 families (bounce, fade, zoom, slide, flip, lightspeed, pinwheel, roll, rotate, stretch) with directions, real physical springs with presets (gentle, bouncy, wobbly, snappy, heavy), drops that bounce off the floor (land), things that slide out with friction (decay) and timing combinators (seq, delay, repeat) — shared/motion_presets.js, ideas adapted from react-native-reanimated (MIT) without installing it. Use for every comic sticker, title or counter card, prop that appears/lands/is thrown, and when the user says stickers or objects all move the same or look stiff."
---

# Motion presets (2026-12-01)

Ideas from **react-native-reanimated** (Software Mansion, MIT) rebuilt as pure functions of time for our three.js/HTML videos — nothing installed (decision log 2026-12-01). File: `video-studio/shared/motion_presets.js`. Test sheet: `video-studio/episodes/_motionpresets`.

## 1. Stickers: just add `anim`
```js
T.S('chomp', 'CHOMP', head, t0, { dur: 0.9, size: 64, anim: 'auto' });            // a family picked from the id (varied, deterministic)
T.S('k3', 'SPIN KICK!!', null, t0, { x: 540, y: 430, dur: 0.8, anim: 'pinwheel' });
T.S('lake', 'LAKE →', null, t0, { x: 700, y: 560, anim: 'slide', dir: 'R', out: 'slide' });
```
No `anim` = the old pop (old videos render exactly as before).

| Beat | Family |
|---|---|
| comic sound word (CHOMP, SPLASH, KICK) | `bounce`, `zoom`, `stretch` |
| big punchline / twist word | `pinwheel`, `lightspeed` |
| arrow / pointer / "LAKE →" | `slide` from the side it points from |
| counter / title card ("DAY 3", "12:00") | `flip` (axis X) or `zoom` |
| something rolling in (coin, ball, emoji) | `roll` |
| quiet info ("…sleep?", "(no wings)") | `fade` |
Never the same family twice in a row; at most one strong family (pinwheel/lightspeed) per 10 s.

## 2. Props and characters in 3D
```js
import { spring, land, SPRING, decay, seq, delay, repeat, enter, apply3D } from '../../shared/motion_presets.js';
hat.position.y = land(t, t0, 3.0, 1.9, SPRING.wobbly);            // drops onto a head and bounces (never sinks through)
burglar.position.x = decay(t, t0, 0, 12, { deceleration: 0.997 }); // pushed → slides out with friction and stops
apply3D(sign, enter('zoom', springK(t, t0, SPRING.bouncy)), { pos: base, scale: 1 }); // a sign pops into the world
```
Springs: `gentle` (titles), `bouncy` (default, stickers/props), `wobbly` (comedy), `snappy` (UI, counters), `heavy` (giants, doors).
**Lesson:** a plain `spring()` to the floor overshoots THROUGH it — use `land()` for every drop.

## 3. Timing
`seq([[0.3, u => …], [0.5, u => …]])(t, t0)` = this, then that · `delay(0.2, f)` · `repeat(3, 0.4, f, true)` (yoyo). Good for joke rhythm: anticipation → hit → hold.

Related: `motion-director` (motion_kit: walks, takes, easing), `move-library`, `pace-and-polish`, `cuts-and-camera`, `hook-lab`.
