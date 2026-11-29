---
name: living-worlds
description: "Brings the environments of the user's three.js story videos to life so places never look empty or dead: birds and clouds in the sky, wind in trees, waving flags and bunting, chimney smoke and steam, background people walking, cars, pets, flickering windows, falling leaves, dust motes, butterflies — chosen per location and mood. Use whenever a scene/location is built or a shot looks empty, lifeless, static or 'like a dead set'."
---

# Living Worlds

Tool: `video-studio/shared/life_kit.js` (pure functions of t; call `updateAll(list, t)` once per frame). Works with `motion_kit.js` for walkers.

## The 3-layer rule — every outdoor shot has at least ONE moving thing in EACH layer
| Layer | Pick 1–3 | Helpers |
|---|---|---|
| SKY (far) | flock of birds, drifting clouds, sun glare, plane/balloon, stars twinkle at night | `birds()`, `cloudField` + move x |
| MID (world) | trees/bushes swaying, flags, bunting, chimney smoke, background walkers, a passing car, a dog/cat, lit windows that change | `windSway()`, `flag()`, `bunting()`, `smoke()`, `walker()`, `car()`, `dog()` (cat: `dog(c, seed, { cat: true })`), `livingWindows()` |
| NEAR (in front of camera) | falling leaves/petals, dust motes in sunbeams, butterflies/moths, steam, rain/snow | `leaves()`, `motes()`, `butterflies()`, `smoke({color:0xffffff,height:1})` |
Indoors: NEAR = dust in window light, steam from a cup/pot; MID = curtain sway, clock hand, TV flicker, a pet; window = trees moving / a bird outside.

## Mood → life
- Happy/day: birds, butterflies, bunting, walkers greeting, kids playing, dog trotting.
- Sad/grey: fewer people, slow leaves, drizzle, one empty swing (`swing()`), a lonely flickering lamp.
- Tension/night: moths around a lamp, one window light switching off, wind gusts, a distant dog.
- Golden/ending: warm dust motes, slow birds home, smoke from every chimney, people together.
- Rich/poor contrast: show it with life too (rich = fountains, confetti, shiny cars; poor = laundry lines, stray cat, kids playing with a can).

## Rules
1. Background people always do something (walk with feet synced, chat in pairs with idle + talk faces, sweep, carry bags) — never stand frozen. Give each a different outfit (see story-video-studio crowd rule).
2. Life must not steal focus: keep it behind/around the hero, smaller and slower; no fast motion crossing the hero's face; stop near-layer particles in emotional close-ups (or keep 2–3 slow motes).
3. Loops must not visibly repeat inside one shot (life_kit uses per-item offsets; vary `seed`).
4. Keep it cheap for the renderer: ≤ 40 leaves, ≤ 150 motes, ≤ 10 birds, ≤ 6 walkers per shot; reuse geometry.
5. Sound follows life: birds → chirps, car → pass-by whoosh, dog → bark/tag jingle, wind → soft noise (see `sound-design`).

## Check before render
For each location write: "SKY: … / MID: … / NEAR: …". If a layer is empty, add something. Then a 1-fps sheet: any frame that looks like a photo of an empty set gets more life.
