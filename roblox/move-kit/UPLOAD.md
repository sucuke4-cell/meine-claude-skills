# Upload list (private): done on 2026-12-28

Everything the kit needs is uploaded **privately and free** to the user's Roblox account (user's words: "Hochladen, nicht ins Spiel"). Not covered by that yes: publishing a game, building it into Rain Catcher, anything that costs Robux (stop and ask).

| What | Files | How many | Where the numbers stand |
|---|---|---|---|
| Pictures of the effects | `../vfx-kit/textures/` and `pictures/` | 28 new, 35 in use | `src/MoveKit/PictureIds.luau` |
| Surfaces | `surfaces/*.jpg` | 62 (20 surfaces) | `surfaces/ids.json` |
| Shapes | `out/shapes.glb`, model 116788826693042, revision 2 | 201 meshes in 1 file | `src/MoveKit/Shapes.luau` |
| Sound | `MoveKit.ogg` (177 s), private vault `Assets/MoveKit/` | 1, id 71275683420211 | `src/MoveKit/Sounds.luau` |

**Checked afterwards in Studio with the real numbers:** 201 of 201 shapes come from Roblox in about 2 s, right size and right way round; all 35 pictures load; all 39 moves without a red line and with sound, mostly 47 to 60 frames per second (`MirrorMob` 30 to 44). Not checked: real phone, two players.

**Private means:** only games of this account get the files. In somebody else's game Roblox refuses them; then `Shapes.luau` builds every shape from its data (slower, needs "Allow Mesh / Image APIs"), pictures and sound are missing.

**Not uploaded, no yes yet:** six pictures of the sky in `../vfx-kit/textures/` for StarTideAura: `galaxy_arms`, `star_river`, `tide_foam`, `tide_pool`, `comet`, `star_panel` (numbers go into `vfx-kit/src/VfxKit/Textures.luau`). Ask first.

## Next time something new has to go up

1. Pull both repos. `python3 tools/put_ids.py` lists what is missing. **Ask the user first**, never pay.
2. Open a place of the user's own experience in Studio. In a local file the upload is refused ("Scope 'asset:read' has not been granted").
3. **Pictures:** the Studio tool `upload_image` takes a list of `http://127.0.0.1:<port>/name.png` addresses, so a small local server (`python3 -m http.server`) is enough, no folder release needed.
4. **Shapes and sound:** `open_cloud_invoke` (Assets API) needs the folder released in Studio (Assistant Settings, MCP Permissions, Local file access). For a few files use **Add files** there: only these files are shared, not the folder. Take the release away afterwards and **look into that window**: `get_permissions` shows an empty `upload_directories` even while a folder is released.
5. **Roblox turns every mesh of a GLB by 180 degrees around the upright axis** (x and z change their sign). `tools/shapes_glb.py` turns the data the other way before, so everything arrives right. Size, vertex colours and faces stay exact. A changed file replaces the same model (PATCH), but the mesh ids inside change: read them again.
6. Write the numbers into `{ "band_fire": 123, "stone_c": 456, "palm": 789, "MoveKit": 1011 }` (names without ending, for shapes the **mesh** id), then `python3 tools/put_ids.py ids.json`. It writes every number to its place and builds `out/` again.
7. `tools/check.sh`, then open `out/MoveKit_TestWorld.rbxlx`, Play, try the moves. "No asset content representation found" in the output is only a note from Roblox.
**Look first, upload later:** `StudioService:PromptImportFilesAsync` + `File:GetTemporaryId()` give working ids until Studio is closed. Never commit those (`rbxtemp://`).
