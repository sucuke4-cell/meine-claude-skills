# CutsceneStudio: our own cutscenes for Roblox

One scene is one file. It says who stands where, what the camera sees, what happens and what is heard. The kit plays it in the game, and the tools turn the same file into pictures, a film with sound and a test place, without Roblox Studio.
All code here is ours. No advertising inside, no foreign packages. Shapes, figures, effects and sounds come from our `move-kit`, clock and light from `scene-kit`, auras from `vfx-kit`.

**Honest state:** checked with an imitation of Roblox. **Not yet opened in Studio, not on a phone.** Our films look richer than Roblox will (light, haze, blur). Pictures without an id show a simpler stand-in until they are uploaded.

## Try it
1. Download `out/MoonCatch.rbxlx` (or `out/StarTide.rbxlx`), open it in Roblox Studio, press Play. The scene starts after two seconds; the glowing plate plays it again.
2. Hold the button (touch, Space, B on the pad) to skip.
3. Red lines in the Output window are mistakes: copy them to Claude.

## Into your game
Drag `out/CutsceneStudio.rbxmx` into Studio and move what is inside each folder to the place in its name. Scenes go to `ReplicatedStorage.Cutscenes`. Then in a server script:
```lua
local Cutscenes = require(game.ServerScriptService.CutsceneServer)
Cutscenes.play(player, "MoonCatch", 33) -- waits until the scene is over (33 = its length); a hanging game is not waited for
giveReward(player)
```
The reward is given by the server, also when the player skips or his game hangs. While the scene runs he cannot be hurt.

## Tools (`tools/studio.py`)
`new`, `check`, `test`, `still`, `board`, `film`, `place`: run it without words to read what each one does. `tools/check.sh <folder with luau tools>` checks everything at once.

## Words of a scene
| Word | Meaning |
|---|---|
| `length`, `set` | story seconds; the place (`Square` of MoveKit, or a file in `scenes/sets`) |
| `slow = { { at, speed, last, back } }` | slow motion: from `at` the story runs at `speed` for `last` seconds, then needs `back` seconds to normal. Everything else is written in story seconds |
| `cast.name.look` | a figure of MoveKit (`"keeper"`, or `{ from = "keeper", brolly = false }`); `player = true` = the player's own figure; `model = ...` = any R15 body |
| `plan` | where he walks: `stand = { place, degrees }`, `{ second, go = { points }, speed, step }`, `{ second, face, time }`. The feet stay planted by themselves |
| `acts` | poses in keys: `lean turn side nod` (degrees), `y x z` (studs), `r1 l1` arm forward, `r2 l2` outward, `r3 l3` elbow (or `r = { 40, 10, 20 }`), `rf lf` foot `{ x, up, z, toes out, tip }`. A word left out keeps its value |
| `reach`, `move`, `eyes`, `moods`, `hands` | hands on a thing; jumps; where he looks; face; fingers |
| `shots` | `{ at, name, ease, hand, keys = { { 0..1, camera, looks at, fov, roll, blur } } }`. Places may be functions `(t, d)` |
| `beats` | `{ from, to, draw = function(p, k, d) }`: `p` = pen of MoveKit (flash, ring, sparks, shapes ...), `k` = seconds since `from`, `d:hand("hero", "r")`, `d:at("hero", "Head")`, `d:floor(point)` |
| `effects` | finished effects of VfxKit on a person: `{ at, to, name = "StarTideAura", who = "hero" }` |
| `looks`, `kicks`, `flashes`, `sky`, `lamps` | light, shaking, flashes, clouds and stars, lanterns of the set |
| `sounds` | `{ second, sound of MoveKit, place, loud, speed, seconds of a loop }` |

Whatever is seen depends on the second alone. So any moment can be drawn, repeated and skipped to.

## Scenes
- **Moon Catch** (32 s): the moon falls on the town, a small man with an umbrella has another opinion.
- **Star Tide** (16 s): shows our aura of the same name.

## Scenes for looking
- `HeroSheet`: a figure from all sides, faces, three colours. `AuraLook`: standing fire, burst, hovering with a galaxy, burning blade (9 s, with sound). Render them before a new figure or effect goes into a film.
