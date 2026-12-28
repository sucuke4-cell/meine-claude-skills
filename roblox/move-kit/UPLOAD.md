# Upload list (private, needs Roblox Studio)

The user said yes on 2026-12-28 to a **private** upload of everything in this list. Not covered: publishing a game, building it into Rain Catcher, anything that costs Robux (stop and ask).

| What | Files | How many | Upload as |
|---|---|---|---|
| Pictures of the effects | every name with an empty number in `src/MoveKit/PictureIds.luau`, the path stands behind it | 28 | Image |
| Surfaces | `surfaces/*.jpg` | 62 | Image |
| Shapes | `out/shapes.glb`, one import, do not turn or scale, keep the names | 83 meshes in 1 file | Model or meshes |
| Sound | `MoveKit.ogg` (177 s), private vault `Assets/MoveKit/` | 1 | Audio |

**Changed on 2026-12-28 after the Studio test:** `band_core`, `band_fire`, `band_soft`, `band_water` now stand upright (a Beam puts the top edge at Attachment0), new are `band_blade` and `band_bolt`; use only the files of this state. The laptop session asks the user once more before uploading.
**Look first, upload later:** `StudioService:PromptImportFilesAsync` + `File:GetTemporaryId()` give working ids until Studio is closed. Never commit those (`rbxtemp://`).

**New since that yes, so still without one:** the shapes `moon`, `d_brow`, `d_smile`, `d_grin` (they are now also inside `out/shapes.glb`, 87 meshes) and six pictures of the sky in `../vfx-kit/textures/` for StarTideAura: `galaxy_arms`, `star_river`, `tide_foam`, `tide_pool`, `comet`, `star_panel` (numbers go into `vfx-kit/src/VfxKit/Textures.luau`). Ask first.

1. Pull both repos. `python3 tools/put_ids.py` lists what is still missing. Look first whether a picture is already in the inventory.
2. If the audio quota or the limit for uploads is reached: do the rest and note what is left. Never pay.
3. Write the numbers into a file `{ "band_fire": 123, "stone_c": 456, "palm": 789, "MoveKit": 1011 }` (picture, surface and mesh names without ending; for shapes the **mesh** id, not the model id), then `python3 tools/put_ids.py ids.json`. It writes every number to its place and builds `out/` again. Can be done in several parts.
4. Open `out/MoveKit_TestWorld.rbxlx`, Play, try ten moves. Look at: red lines in Output, brightness of the shapes (they carry vertex colours, an import may lose them: then empty `Shapes.IDS` again and say so), surfaces of stone, gold and scales, whether the sounds come at the right moment, big things in front of the camera.
5. Commit and push. Write the result into `skills/mein-assistent/uebergabe.md`.
