# A living weapon in Roblox (example: Moonmoth)

**State: tested outside Roblox only** (plain Luau with stand-ins for the Roblox objects, 22 checks, bones compared with the film: worst difference 0.001 studs). Never run in Studio or on a phone. Nothing is uploaded. Work on a COPY of a game first.

| File | Job |
|---|---|
| `src/LivingRig.luau` | general: finds turn, place and size of any imported skeleton from three bones, then turn / spring / chain. Use it for the next weapon too |
| `src/Moonmoth.luau` | wing beat, dust, tip lines, ring, blade line, wave, small moths, light, sounds. Only shows things |
| `src/MoonmothRules.luau` | cooldown, charge time, damage numbers (plain numbers, tested) |
| `game/MoonmothServer.server.luau` | decides time, distance and damage |
| `game/MoonmothClient.client.luau` | input, and shows the swords of ALL players |
| `game/MoonmothSetup.luau` | builds the finished Tool from the imported model |
| `pack.py` | all scripts as one `.rbxmx` to drag into Studio |

## Into Studio
1. `python pack.py Moonmoth_Einbau.rbxmx`, drag the file into Studio. Put folder `Moonmoth` into ReplicatedStorage, `MoonmothServer` into ServerScriptService, `MoonmothClient` into StarterPlayerScripts.
2. Import `Moonmoth.glb` (3D Importer, keep the bones) and `MoonmothFX.glb` (from `examples/moonmoth_fxmesh.py`). Name the second one `MoonmothFX`, put it into ReplicatedStorage. On its pictures set AlphaMode to Transparency. Without it the sword still works, only ring, wave and moths are missing.
3. Click the imported sword, command bar: `require(game.ReplicatedStorage.Moonmoth.MoonmothSetup)()`. The Tool is now in StarterPack.
4. Play: hold = charge, let go = cut. Charged longer than 0.9 s = wave.
5. Sounds: recipes `moonmoth_*` in `video-studio/shared/sfx_recipes`. Upload only with the user's OK, then put the ids into `SOUNDS` in the client script.

Look first at: do the wings move (does the importer keep all 53 bones in one MeshPart), grip in the hand, size, soft edges of the pictures, frame rate with ten swords.

## Test
`sh test/run.sh LUAU_FOLDER NODE_FOLDER WEAPON.glb WORK_FOLDER [FX.glb]`. With the FX file it also writes a scene calculated by the real script; draw it with `examples/moonmoth_live/render.mjs`.
