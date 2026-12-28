# AuraKit: an aura one can wear in the game

Blue and violet star fire in three levels, for players, monsters and statues, on bodies with 15 or 6 parts, big and small. Everything is ours: code, pictures (computed air, `../vfx-kit/tools/sim_textures.py`), sounds (BigSoundBank, CC0). One body movement is a cleaned recording: *the data used in this project was obtained from mocap.cs.cmu.edu, the database was created with funding from NSF EIA-0196217.*

**Honest state (2026-12-28):** checked in an imitation of Roblox (`tools/check.sh`: types, compile, 50 rules, three plays). **Not yet in Roblox Studio, not on a phone, not with two real players.** Fire, smoke, burst, ring, galaxy, bolts, shapes and sound are uploaded (private, with the MoveKit). Three pictures are not: thin threads of light, light in the cracks, dark cracks. Until then the threads look plainer and the cracks are missing. Uploads are private: only games of this account get them.

| Level | What one sees |
|---|---|
| 1 | small fire on arms, legs and shoulders, eyes glow, first bolts |
| 2 | big fire behind him, dark smoke, ribbons of light on the hands, stones circle, prints of fire while running, proud stand |
| 3 | he hangs in the air and glides, galaxy turns behind him, stars rise, the floor breaks open when it starts |

It answers the body: gathering and burst when it starts (a little stronger every level), flames bend while running, comet tail in a jump, ring of dust on landing, last sparks when it goes out.

## Try it
Open `out/AuraKit_TestWorld.rbxlx` in Studio, Play. **G** = next level (after level 3: off), hold **G** = off. On a phone: the round button above the jump button. Five people stand in the square and switch by themselves.

## Into your own game
Drag `out/AuraKit.rbxmx` into Studio, move what is inside each folder to the place in its name. If the game has the whole MoveKit already, leave the small `MoveKit` and `MoveKit_Shapes` folders out. Then in a **server** script:

```lua
local Judge = require(game.ReplicatedStorage.AuraKit).Judge
Judge.set(monster, 3)                              -- any body with a Humanoid; 0 = off
Judge.allowed = function(player, level)            -- who may wear what: shop, level, rank
	return level <= (player:GetAttribute("AuraLevel") or 0)
end
```
Without `Judge.allowed` everybody may use all three levels. Do not want key and button? Replace `AuraClient` by your own LocalScript with one line: `require(game.ReplicatedStorage.AuraKit).start({ shapes = game.ReplicatedStorage.MoveKit_Shapes })`.

On the **client**: `AuraKit.settings.shake`, `.sound` (loudness), `.stance` (false = no own stands, no hovering), `.flashes`, `.day` (nil = by the clock of the game), `.most` (how many people in full detail).

## How it works
- The server writes one attribute `Aura` on the body (`before level time`) and a tag. Nothing else travels. Wishes from players are checked: kind, range, 0.6 s wait, alive, `allowed`.
- Every screen draws for itself. Nearest four in full, then fewer layers, then only the big fire, beyond 280 studs nothing. Phones: two in full, no lamps.
- The real body is never moved, only the joints on the screen. Hovering changes no hit box.
- Who joins later sees the fire at once, without the burst.

Load, counted in the imitation: one person on level 3 has at most 37 parts, 140 beams, 3 lamps and 239 living particles in the moment of the burst, later 80 to 110 particles. Five people at once: 95 parts, 401 beams, 929 particles at most.

## Change the look
All numbers stand in `src/AuraKit/Look.luau`: colours at the top, `Look.levels`, one row per layer. After a change: `tools/aura.py still close out.jpg 2.4,7`, look, then `tools/check.sh`.

## Tools
`tools/aura.py` still, film, load, test · `tools/plays/` show (three levels), run (camera of the player), day and night (R15, R6, giant), close, detail, levels, rules · `tools/build.py` writes `out/` · `tools/poses.py` makes the movement again from the recordings · uploads: [UPLOAD.md](UPLOAD.md)
