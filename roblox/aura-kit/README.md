# AuraKit: an aura one can wear in the game

Blue and violet star fire in three levels, for players, monsters and statues, on bodies with 15 or 6 parts, big and small. Everything is ours: code, pictures (computed air, `../vfx-kit/tools/sim_textures.py`), sounds (BigSoundBank, CC0). Breath and swaying come from a cleaned recording, the poses of the transformation are set by hand: *the data used in this project was obtained from mocap.cs.cmu.edu, the database was created with funding from NSF EIA-0196217.*

**Honest state (2026-12-28):** checked in an imitation of Roblox (`tools/check.sh`: types, compile, 80 rules, four plays). **Seen in Roblox Studio on 2026-12-28:** three levels, three scenes, skipping, walking, no error, about 30 frames per second with five other auras on a laptop. Not on a phone, not with two real players. Fire, smoke, burst, ring, bolts and shapes are uploaded (private, with the MoveKit). The five pictures below came up on 2026-12-28. The aura's **own sound file** came up the same day and plays in Studio (measured, not yet heard by a person). The five pictures: the galaxy fire and the star dust of level 3 (until then level 3 burns with the usual blue fire, that is built in on purpose), thin threads of light, light in the cracks, dark cracks (until then the threads look plainer and the cracks are missing). Uploads are private: only games of this account get them.

| Level | What one sees |
|---|---|
| 1 | fire on arms, legs, shoulders and behind him, eyes glow, first bolts, flares up every 2 seconds |
| 2 | big fire behind him, lightning strikes from him into the floor, dark smoke, ribbons of light on the hands, stones circle, prints of fire while running, proud stand |
| 3 | twice as many strikes, he hangs in the air and glides, **the fire itself is a galaxy**: flames of blue gas with pink clouds and stars in them, two spiral arms wind up round him, the floor breaks open when it starts |

**The transformation is a scene of its own** (`src/AuraKit/Scene.luau`), only for the player himself, everybody else sees it happen in the world:

| Level | Length | What happens |
|---|---|---|
| 1 | 4.3 s | head down in the dark, he looks at his palm, a flame ignites in it, he crushes it, looks up, burst |
| 2 | 5.3 s | seen from behind, arms open, the fire rears up three times, eyes, he curls up, burst with two bolts out of the sky |
| 3 | 9.5 s | hand over half his face, one eye burns, he rises, everything is pulled into him, silence, burst with a column of fire and four bolts, then he closes his fist at the camera |

It never traps anyone: a tap on the key, a jump, the SKIP button, a blow, death or a new level end it at once and give camera and legs back. It does not start in the air, in a seat or while another film runs, and the camera stops in front of walls. The hit box stays where it is, so for fights use `Judge.skip` (below) or `settings.scene = false`.

It answers the body: gathering and burst when it starts (pillar of fire, lightning in all directions, bigger every level), every few seconds the fire **flares up** with tongues of flame, sparks and its own sound, flames bend while running, comet tail in a jump, ring of dust on landing, last sparks when it goes out.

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
In a fight nobody should stand still for six seconds. This jumps ahead in the transformation (seconds; the server decides):
```lua
Judge.skip = function(player, level) return if player:GetAttribute("InFight") then ({ 1.4, 2.2, 5 })[level] else 0 end
```
Without `Judge.allowed` everybody may use all three levels. Do not want key and button? Replace `AuraClient` by your own LocalScript with one line: `require(game.ReplicatedStorage.AuraKit).start({ shapes = game.ReplicatedStorage.MoveKit_Shapes })`.

On the **client**: `AuraKit.settings.scene` (true = always, `"first"` = each level once per visit, false = never), `.shake`, `.sound` (loudness), `.stance` (false = no own stands, no hovering), `.flashes`, `.day` (nil = by the clock of the game), `.most` (how many people in full detail).

## How it works
- The server writes one attribute `Aura` on the body (`before level time`) and a tag. Nothing else travels. Wishes from players are checked: kind, range, 0.6 s wait, alive, `allowed`.
- Every screen draws for itself. Nearest four in full, then fewer layers, then only the big fire, beyond 280 studs nothing. Phones: two in full, no lamps.
- The real body is never moved, only the joints on the screen. Hovering changes no hit box.
- Who joins later sees the fire at once, without the burst.

Load, counted in the imitation: one person on level 3 has at most 46 parts, 326 beams, 3 lamps and 408 living particles in the moment of the burst, later far fewer. Five people bursting at once: 102 parts, 955 beams, 1130 particles at most. The many beams last a third of a second (the lightning of the burst). **On a weak phone this has to be looked at**; phones draw fewer already.

## What one hears
Own sounds, made with the sfx-designer: a wind that sings a chord and **throbs** (3 to 4.4 times a second, one loop per level), not a camp fire. The gathering follows the scene second by second (flame ignites, fist closes, every surge, the pull inwards), a tenth of a second of silence, then the blast, with the bolts out of the sky in it; while he runs or falls a second loop comes up, level 3 has a soft choir for the hovering, every bolt into the floor and every flare has its sound (four takes each).
`src/AuraKit/Ear.luau` plays, `src/AuraKit/Tones.luau` says where each sound lies in the one file. Make them again: `SFX_LIB=<recordings> python3 tools/sounds.py <folder>` (12 s). Fetch the recordings with `video-studio/shared/sfx_designer.py fetch`.

## Change the look
All numbers stand in `src/AuraKit/Look.luau`: colours at the top, `Look.levels`, one row per layer. After a change: `tools/aura.py still close out.jpg 2.4,7`, look, then `tools/check.sh`.

## Tools
`tools/aura.py` still, film, hear, load, test (`AURA_SOUNDS` = folder of tools/sounds.py) · `tools/ear.py` mixes the film as the game does, loops run on without a break · `tools/plays/` film (the whole game in one go), cut1 to cut3 (the three scenes), run (camera of the player), day and night (R15, R6, giant), close, detail, levels, rules · `tools/build.py` writes `out/` · `tools/poses.py` makes the movement again from the recordings · uploads: [UPLOAD.md](UPLOAD.md)
