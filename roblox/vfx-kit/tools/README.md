# Learn an effect from a .rbxm and rebuild it (no Studio needed)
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
