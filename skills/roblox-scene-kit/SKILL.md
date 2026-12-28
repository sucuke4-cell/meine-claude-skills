---
name: roblox-scene-kit
description: "Builds cutscenes, intros, boss entrances, unlock and gacha moments for ANY Roblox game with our own SceneKit (one clock for camera, light, effects, sounds, skip). Includes a checker that finds camera jerks, bad cuts and dangerous flashing without Studio, and a storyboard from code. Use for 'cutscene', 'Zwischensequenz', 'Intro', 'Boss kommt', 'Kamerafahrt' in Roblox, or when an existing scene drifts, jumps or cannot be skipped."
---
# Roblox SceneKit

Kit: `roblox/scene-kit/` (`src/SceneKit`, example `demo/SkyGate.luau`, tools). Our own code, free for every game. Client only: the server decides when a scene starts and what it gives.
Effects inside the scene: `roblox-vfx`. Story and shots: `vfx-meister` → `references/kino-sequenz.md`. A scene already built on `VfxKit.Cutscene` stays there; new and long scenes use SceneKit.

People who walk and act, effects and sound in one file, finished film: `cutscene-studio` (stands on this kit).
**No advertising:** no Discord, links, "made by" or foreign names in the scene, in object names, descriptions or the final message (user rule, 2026-12-28). A credit only where a licence demands it, in the README.

## The one rule
Every picture is a function of the time `t`. No tweens, no waiting, no memory of the frame before. Then any second can be frozen, repeated, measured and skipped. Random things use `Ease.hash(id)`, never `math.random`.

## Steps
1. **Name the moments** first, in one place: `local wake, lift, close, open, finish = 1.6, 2.6, 6.2, 7.0, 11`. Camera, effects, light and sounds use the names, never bare seconds.
2. **Shots**: `{ name, from, to, view = function(u, t) return cframe, fov end, subject = function(t) ... end }`. 0.8 to 2.5 s for action, longer for calm. Change size AND angle at every cut (wide, over the shoulder, close, profile). `flows = true` when two shots shall join without a cut.
3. **Layers**: `{ name, from, to, update(t, dt), hide(), destroy() }`. Parts come from `Pool` and exist before the start; `pool:flush()` in the last layer sends all moves at once.
4. **Cues**: sounds and bursts `{ at, run }`. What the game needs (door opens, boss may be hit) gets `must = true`: it also runs when the player skips. Rewards never hang on a cue, the server gives them.
5. **Looks**: rows of light and screen values, blended from one to the next. Everything goes back at the end.
6. `kicks` (hit), `rumbles` (lasting shake), `flashes`, `bars = 2.2`. Offer `Scene.calm = true` in the settings: no shake, soft flashes.
7. Always a skip button: `scene:skip()`.
8. Bodies: `Tracks` puts animations on the same clock (every rig with an Animator).

```lua
local scene = Kit.Scene.new(spec)
scene:seek(4.2)      -- freeze one moment, no sounds
scene:stop()         -- gives camera, light and screen back
Kit.Scene.new(spec):play()   -- one object plays once
```

## Check without Studio, then in Studio
```bash
T=roblox/scene-kit/tools
python3 $T/run.py check <luau folder> my_scene.luau                       # jerks, gaps, weak cuts, lost subject, too many flashes, jumping light
python3 $T/run.py dump  <luau folder> my_scene.luau s.json 0.5,2,3.4      # these moments
python3 $T/storyboard.py s.json board.jpg 3                               # as pictures (needs bpy): look at ALL of them
python3 $T/run.py test  <luau folder>                                     # after a change in the kit itself
```
The storyboard shows places, sizes, colours and camera of Parts. Meshes, particles, real light and speed on a phone are only visible in Studio.

## What makes a scene strong (from studying a finished large scene, own words)
- **Breath before the bang**: short black or silence, one tiny trembling thing, then everything at once.
- **Break in steps**: crack, wait, crack, wait. Four loud jumps feel stronger than one smooth break.
- **Hits overshoot and settle** (`Ease.over`). Heavy things start slowly, land hard and push the ground.
- **One front**: when a wave runs outward, everything asks the same `radius(t)`: light, dust, stones and sound react when it reaches them.
- **Light dies in order**: flash first, then colour, then dark shapes, embers last. Fade glowing parts by making the colour darker, not grey: `Color3.new(b^3, b, b^2)` keeps a green glow green.
- **Free view**: keep a clear corridor between camera and hero, put a bright area behind the hero so the outline reads.
- **Go through things**: push the camera through a screen or a gate instead of cutting. Keep roll small.
- **Feet**: the walk position comes from the distance travelled, not from the time. Then feet do not slide.
- **Long sounds** follow the clock too: after a hitch set `TimePosition` again. Many loud sounds at once clip: put them in one SoundGroup and lower it.

## Traps
- A clock that cuts off long frames falls behind the music. SceneKit uses real time and leaves late sounds out.
- Big effects freeze the game when they first appear: put them in the world before the start, preload pictures and meshes in small groups.
- Things that fly together collide: measure the smallest distance in every frame and let a script try paths. In SkyGate the closest stones went from 0.4 to 2.3 studs (stones lift straight up first, then fly over).
- Phones: count parts and triangles before building. The studied scene had 1.67 million triangles, far too many.
- Reported by its author, not tested by us: Studio can hide hollow meshes that surround the camera; resizing one mesh inside a Humanoid model rebuilds the whole model.

Tested 2026-12-26 on the computer with a stand-in for Roblox: type check, 45 tests and the example. **NOT tested in Roblox Studio.** First use in a game: try `SkyGate` in an empty place, then on a phone.

The same for videos without Roblox (three.js, Blender): `film-scene-kit`.
