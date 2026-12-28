# MoveKit: our own building kit for playable moves

A move (attack, spell, summoned creature) is a short list. Each line names a **piece** and when it plays. 50 pieces, 23 materials, 54 own shapes, 39 finished moves.
Everything here is ours: code, shapes (computed in `tools/shapes.py`), pictures (`tools/pictures.py`), moves. Free to use in the user's games.

**Honest state:** checked with an imitation of Roblox (types, compile, every move from click to end, server rules, every shape built). **Not yet opened in Roblox Studio, not yet on a phone.** The pictures in this repo come from our preview, not from the game.

## Try it (nothing is uploaded)

1. Download `out/MoveKit_TestWorld.rbxlx`, open it in Roblox Studio, press Play.
2. Right side: the list of moves. Tap one, or press its key and aim with the mouse. The dummies stand up again after 2.5 s.
3. Look at the Output window. Red lines are mistakes: copy them to Claude.

Shapes are built from data while Studio runs (EditableMesh). Pictures without an id show a simpler stand-in, so fire, smoke, water and foam look **plainer** than in our preview until the pictures are uploaded.

## Into your own game

Drag `out/MoveKit.rbxmx` into Studio. It holds three folders; move what is inside each one to the place in its name (ReplicatedStorage, ServerScriptService, StarterPlayerScripts). Then:

- Give every monster that may be hit the tag `MoveTarget` (it needs a Humanoid and a HumanoidRootPart). Players are always targets.
- Send a wish from your own button: `ReplicatedStorage.MoveKit_Wish:FireServer("AnchorDrop", aimPosition)`.
- Your own rules (teams, safe zones), in a server script: `Judge.mayHit = function(caster, victim) return ... end`; `Judge.mayHelp` for healing.
- **Before you publish:** upload `out/shapes.glb` and the pictures, write the ids into `Shapes.IDS` and `PictureIds.luau`. EditableMesh needs a special permission in a published game ("Allow Mesh / Image APIs") and takes memory on phones.

## Write a move

```lua
MyMove = {
	say = "One sentence the player reads.", key = "F", range = 50, cooldown = 9, stuff = "stone",
	cues = {
		{ piece = "act", pose = "raise" },                       -- the body starts first
		{ piece = "warn", radius = 9, time = 0.7 },              -- fair: everybody sees where it will hurt
		{ piece = "fall", at = 0.2, what = "anvil" },
		{ piece = "blow", when = "fall.hit", radius = 9 },      -- exactly when it lands
		{ piece = "sound", when = "fall.hit", id = "rbxassetid://..." },
	},
},
```

Put it into `src/MoveKit/Moves.luau`. Words every line knows: `at` (seconds), `when` ("piece.mark"), `each` (once per caught person), `place` (self, aim, hand ...), `as` (a second name), `color`, `stuff`, `from`, `to`.
Pictures of all moves: `docs/moves_1.jpg` to `moves_4.jpg`. All pieces with settings and marks: [docs/pieces.md](docs/pieces.md). All moves: [docs/moves.md](docs/moves.md). A typing mistake is reported at the start ("there is no piece called ...").

Good moves in short: one clear picture nobody has seen a hundred times; the body begins; something heavy arrives; then the consequence stays for a moment. One big thing, not five. The rules with numbers: `skills/vfx-meister/references/spielbare-moves.md`.

## How it works

| file | job |
|---|---|
| `Score` | works out the whole move at the click; every player sees the same |
| `Judge` (server) | cooldown, range, who is hit, who is held, solid walls, dash without going through walls. Believes nothing the player sends except name and aim |
| `Stage` (screen) | draws every frame only from the time, so any moment can be tested and filmed |
| `Easel`, `Pen` | parts, pictures, bands, particles, light, all with a limit; cleared away at the end |
| `Acting` | 14 body poses for R6 and R15, victims that get hit, get carried and stagger |
| `Lens` | camera and air. `Lens.on = false` switches it off (offer this in your settings) |
| `Stuff` | what something is made of: colours, smoke, chips, glow |

## Check and change

```bash
bash tools/check.sh <folder with luau, luau-lsp, luau-compile, globalTypes.d.luau>
```

About 15 seconds, all in parallel. It also writes the two Studio files again. New shape: a function in `tools/shapes.py`, then run it. New picture: `tools/pictures.py`. Look at a move without Roblox: `tools/film.py` (records) + `tools/film/render.mjs` (pictures and films). After a new piece: `python3 tools/docs.py`.

## What it can do, by wish

| I want ... | piece |
|---|---|
| the body, something in the hand, a mark on the floor, damage, camera, film shot, a sound | `act` `carry` `warn` `harm` `feel` `film` `sound` |
| a mark that runs after somebody (ring, eye, giant hand above him) | `hunt` |
| explosion, ring of fire, ghost fire that lifts people, splash | `blow` `surge` `splash` |
| bullets, a flock, something thrown in a bow | `shot` `swarm` `toss` |
| laser, breath, lightning, sword cuts, flying crescent, a cut through the world | `ray` `breath` `bolt` `cuts` `crescent` `rip` |
| crystals, flowers, pillars, stairs out of the floor; dominoes | `erupt` `topple` |
| shield, prison bubble, ice block, cage, chains, hands from the floor | `bubble` `block` `cage` `tether` `grasp` |
| puddles, great wave, whirlpool with plug, pouring from a cauldron | `pool` `wave` `drain` `pour` |
| tornado, portal, black star, petals / coins / notes, dash and vanish, weather, aura, burning | `vortex` `rift` `well` `scatter` `dash` `weather` `aura` `afire` |
| giant hand, arms, sea serpent, shark, giant (with horns), copies of yourself, guards, eye in the sky | `fist` `arms` `serpent` `shark` `giant` `twin` `guards` `eye` |
| things that fall, a wrecking swing, turning somebody into stone or gold | `fall` `swing` `change` |

## What it cannot do yet

- Real slow motion of the whole game (Roblox has none).
- Change into another whole figure (only into a material). No talking giant face, only the eye.
- No sounds are included: put your own ids into the `sound` piece.
- Heaviest move: EelCall (about 370 beams for a moment). Phones draw fewer forks, particles and no lamps, but nobody has measured it on a phone yet.
