# Learn, rebuild and design effects (no Studio needed)
Skill: `skills/vfx-meister`. All steps for a new file in one go: `bash tools/learn.sh file.rbxm work <luau folder> "r=10"`.
Weak attack? `move_check.py <film or frames> --hit s --day film2 --sheet out.jpg` measures size on the screen, flash, standstill, dead ending, cut off top, flicker, daylight and prints FIX lines (7 self-tests with drawn films passed). `blast_textures.py out all` calculates our own smoke, earth, stone, crack and ring pictures (numba; about 20 s each for smoke and earth). `play.mjs` options new: `real=1` = Size drawn as half the side, `cyc=9` = longer cycle for bursts.

Own effect: `vfx_recipe.py` (blocks + our pictures) → `vfx_score.py` → `preview/play.mjs` → `vfx_to_luau.py` → `verify_luau.py`.

Single steps:
```bash
pip install lz4 zstandard            # once
python3 -I tools/rbxm_read.py Aura.rbxm --json Aura.json --tree   # reads bytes only, runs nothing from the file; read its scripts!
python3 tools/fetch_textures.py tex Aura.json
node tools/preview/play.mjs Aura.json tex out "r=8" ".5,1,2"      # pictures; "0-3@24" = frames for a video
python3 tools/vfx_digest.py Aura                                   # one line per layer, to study it
python3 tools/vfx_to_luau.py Aura.json Aura.luau --name Aura [--hue "#38b6ff"] [--scale 1.5] [--mobile] [--only regex] [--json new.json]
python3 tools/verify_luau.py Aura.json Aura.luau <luau binary> --name Aura [same options]   # every number against the original
```
- Camera options of play.mjs: `r` radius, `at=x,y,z`, `yaw`, `pitch`, `spin`, `bg=r,g,b`, `only`/`hide` regex, `parts=0`, `floor=0`, `w`, `h`, `bloom`.
- The module: `local fx = require(m).new(character.HumanoidRootPart)`, `fx:Emit()` (bursts with their delays), `fx:SetEnabled(false)`, `fx:Destroy()`. Layers on body parts follow the same limb (R6 exactly, R15 roughly). `<name>_Anim.luau` holds the character animation.
- Not rebuilt: meshes, lights, sounds, scripts, post effects. For those insert the original .rbxm in Studio.
- The player is an approximation of Roblox (glow strength, sorting and light differ a little). "Verified" means the numbers match, never "tested in Studio".

## Cinematic scenes (`tools/cine`)
Preview films of whole moves: hero, camera cuts, sky, impact frames. `cine.js` = player (API in its comments), `scenes/*.js` = 10 finished scenes, `cine_textures.py` = extra pictures, `render.mjs` = film or contact sheet. Needs `npm i` in `video-studio` (three). Usage: skill vfx-meister, job 4. No Luau export; films that shall run in Roblox are written as Luau and filmed with `preview/record_cutscene.py`.

## film
Rich films with real light: `core.js` = renderer, `render.mjs` = sheet or film, `star_eye` = example (51 s: observatory, star eye, fall, star whale). Usage and lessons: `skills/vfx-meister/references/film-qualitaet.md`. Not Roblox code.

## Recovered from old sessions (2026-12-30)
| Tool | What for |
|---|---|
| `kfseq.py` | R6 animations out of .rbxlx (or .rbxm through `rbxm_read.py --json`): numbers and a drawn sheet |
| `glb_look.py` | what is in a GLB: skins, bones per mesh, triangles, pictures, import traps |
| `glb_validate.sh` | official Khronos check of a GLB (errors, warnings) before it goes to Roblox |
| `move_check_selftest.py` | seven small films with planted faults; run after every change to `move_check.py` |
| `preview/film_slow.py` | a film, then its best moments in slow motion with sound |
