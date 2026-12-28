# MoveKit: our own building kit for playable moves

A move (attack, spell, summoned creature) is a short list. Each line names a **piece** and when it plays. 50 pieces, 23 materials, 201 own shapes, 19 own surfaces, 95 own sounds, 39 finished moves.
Everything here is ours: code, shapes (computed in `tools/shapes.py`), pictures (`tools/pictures.py`), moves. Free to use in the user's games.
Sounds are built from recordings of [BigSoundBank](https://bigsoundbank.com) (CC0). Several body movements are cleaned recordings of real people: *the data used in this project was obtained from mocap.cs.cmu.edu, the database was created with funding from NSF EIA-0196217*. Keep that line in the credits of a game.

**Honest state:** checked with an imitation of Roblox (types, compile, every move from click to end, server rules, every shape built). **Played in Roblox Studio on 2026-12-28:** all 39 moves with the uploaded pictures, 20 surfaces, 201 shapes and sound, no red line, mostly 47 to 60 frames per second on a laptop (`MirrorMob` 30 to 44); button, key with mouse aim, death in the middle of a move and the simulated phone work. **Not yet on a real phone, not yet with two players.** The pictures and films in this repo come from our preview and were made before that test: in Studio line pictures now stand upright, craters are dark earth and the light is Realistic.

## Try it

1. Download `out/MoveKit_TestWorld.rbxlx`, open it in Roblox Studio, press Play.
2. Right side: the list of moves. Tap one, or press its key and aim with the mouse. The dummies stand up again after 2.5 s.
3. Look at the Output window. Red lines are mistakes: copy them to Claude.

Pictures, surfaces, shapes and sound come from the user's Roblox account (uploaded privately, see [UPLOAD.md](UPLOAD.md)). Signed in with another account Roblox does not hand them out: shapes are then built from data while Studio runs (EditableMesh), fire, smoke, water and foam look **plainer**, surfaces fall back to Roblox materials, and there is **no sound**.

## Into your own game

Drag `out/MoveKit.rbxmx` into Studio. It holds three folders; move what is inside each one to the place in its name (ReplicatedStorage, ServerScriptService, StarterPlayerScripts). Then:

- Give every monster that may be hit the tag `MoveTarget` (it needs a Humanoid and a HumanoidRootPart). Players are always targets.
- Send a wish from your own button: `ReplicatedStorage.MoveKit_Wish:FireServer("AnchorDrop", aimPosition)`.
- Your own rules (teams, safe zones), in a server script: `Judge.mayHit = function(caster, victim) return ... end`; `Judge.mayHelp` for healing.
- **Sound:** already uploaded for the user's games. For another account upload `MoveKit.ogg` (made by `tools/sounds.py`, 177 s, one file for everything), then `Kit.setup{ sounds = "rbxassetid://..." }`. Every piece already knows its sounds and when they play; `mute = true` in a cue switches one off, `Voice.volume` sets all.
- **Surfaces:** already uploaded for the user's games. For another account upload the pictures in `surfaces/`, write the ids into `surfaces/ids.json` (`{ "stone_c": "rbxassetid://..." }`), run `tools/build_place.py`: it writes MaterialVariants named `MK_...`.
- **All uploads in one list:** [UPLOAD.md](UPLOAD.md); `tools/put_ids.py` writes the numbers to their places.
- **Before you publish:** in the user's own games nothing more is needed, the ids are inside. For another account upload `out/shapes.glb` and the pictures and write the ids into `Shapes.IDS` and `PictureIds.luau`: EditableMesh needs a special permission in a published game ("Allow Mesh / Image APIs") and takes memory on phones.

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
| `Acting`, `Recorded` | 14 body poses for R6 and R15, half of them from recordings of real people; victims fold round the blow, tumble, land on the back and get up |
| `Doll` | our own figures for tests and films. **Block figures `storm`, `rainy`, `night` are the standard** (classic Roblox body, real hair, folds, faces that change); `Doll.power` makes eyes, seams and hair burn |
| `Aura` | energy that looks real: flames on every limb, smoke, lightning, burst, floor wave, burning blade, slash, galaxy (pictures from `vfx-kit/tools/sim_textures.py`) |
| `Voice`, `Sounds` | which sound, when, how loud, from where; at most 26 at once |
| `Skins` | our surfaces, falls back to Roblox materials |
| `Lens` | camera and air. `Lens.on = false` switches it off (offer this in your settings) |
| `Stuff` | what something is made of: colours, smoke, chips, glow |

## Check and change

```bash
bash tools/check.sh <folder with luau, luau-lsp, luau-compile, globalTypes.d.luau>
```

About one minute, all in parallel. It also writes the two Studio files again. New shape: a function in `tools/shapes.py`, then run it. New picture: `tools/pictures.py`. The four pages of pictures: `tools/gallery.py`. Look at a move without Roblox: `tools/film.py` (records) + `tools/film/render.mjs` (pictures and films). A whole film with moving cameras and sound: `tools/cut.py` (first `--still`, then the long run; example `tools/film/trailer.json`). After a new piece: `python3 tools/docs.py`.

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
- Big things, smoke and thrown people between camera and player turn clear (`Easel.veil`, `Easel.settle`, `fade` in `Stage`).
- Heaviest move: EelCall (about 370 beams for a moment). Phones draw fewer forks, particles and no lamps, but nobody has measured it on a real phone yet.
- All pictures stay on the graphics card (35 tiny, nearly clear beams in front of the camera). `Pictures.keep = false` stops that outside of fights.
