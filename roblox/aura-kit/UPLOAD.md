# What is still missing in Roblox (private, free; the user has NOT said yes to this list yet)

Five pictures from `../vfx-kit/textures/`, upload as Image: `sim_starfire_8x8.png`, `sim_stardust_8x8.png` (the galaxy in the fire of level 3; both 2048 px, tried at the 1024 px Roblox shows: still good), `sim_wisp_8x8.png`, `sim_crack.png`, `sim_gaps.png`.
**One sound file**, `AuraKit.ogg` (60 s, about 520 KB, mono sound sheet), upload as Audio, private. It is not in the repo: make it with `SFX_LIB=<recordings> python3 tools/sounds.py <folder>`. Its number goes into `src/AuraKit/Tones.luau`, `id = "rbxassetid://..."`; `tools/sounds.py` keeps the number, but **changed sounds need a new upload**, otherwise the pieces lie at other places in the file. Without it the aura is silent.
Everything else the aura needs came up with the MoveKit on 2026-12-28 (pictures, shapes). `sim_slash1` to `4` also stand empty in the list, the aura does not use them (sword of Star Tide).

1. How: `../move-kit/UPLOAD.md`, "Next time something new has to go up". Numbers into `ids.json`, then `python3 ../move-kit/tools/put_ids.py ids.json`, then `python3 tools/build.py`.
2. **Look first, upload later:** `File:GetTemporaryId()` in Studio shows the real pictures without any upload. Never commit those ids.
3. Look at in Studio: flipbooks run (8x8), pictures are not square plates, brightness by night and by day, the burst does not blind, he hovers and lands cleanly, frames per second with five people, the energy sound stays pleasant after five minutes and has no gap where the loop starts again, phone button above the jump button, two players see each other.
