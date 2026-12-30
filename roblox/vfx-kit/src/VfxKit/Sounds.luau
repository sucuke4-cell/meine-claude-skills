--!strict
-- Sounds: effect sounds, played at a point in the world. "" = not uploaded yet: the effect stays silent. Never invent ids.
-- Files: vault AI-Roblox-Games, Games/RainCatcher/design/eis_schlag_ton_v1 (real CC0 recordings).
local Runner = require(script.Parent.Runner)

local Sounds = {}

Sounds.volume = 1 -- 0 = off; connect the game's "Sound effects" switch here

Sounds.ids = {
	ice_slam_charge = "", -- cold wind rises, the umbrella swings down (ends at the hit)
	ice_slam_hit = "", -- weight on the ground, ice grows
	ice_slam_shatter = "", -- crystals break, snow and small pieces fall
	blast_small = "", -- explosions, see Blast.luau. The files belong to video-studio/shared/sfx_lib/blasts.py, 0 s = the flash
	blast_fire = "",
	blast_giant = "",
	cut_water = "", -- cuts and lightning, see Cuts.luau and Bolts.luau (files: video-studio/shared/sfx_lib/cuts.py and kinds.py)
	cut_ink = "",
	cut_prism = "",
	bolt_sky = "",
	bolt_arc = "",
	bolt_black = "",
	veil_smoke = "", -- smoke, wind, cloth: see Veils.luau (files: video-studio/shared/sfx_lib/veils.py)
	veil_wind = "",
	veil_cloth = "",
	force_sand = "", -- sand, gravity, holy light: see Forces.luau (files: video-studio/shared/sfx_lib/forces.py)
	force_gravity = "",
	force_light = "",
	speed_run = "", -- speed lightning, see Speed.luau (file: video-studio/shared/sfx_lib/speed.py)
	toy_box = "", -- toys, see Toy.luau (sfx_lib/toy.py)
	last_note = "", -- orchestra, see Orchestra.luau (sfx_lib/orchestra.py)
	great_bear = "", -- stars, see Stars.luau (sfx_lib/stars.py)
	wild_deck = "", -- cards, see Cards.luau (sfx_lib/cards.py)
	thread_dance = "", -- threads, see Puppet.luau (sfx_lib/puppet.py)
	paper_dragon = "", -- paper, see Paper.luau (sfx_lib/paper.py)
	delete_file = "", -- delete, see Delete.luau (sfx_lib/delete.py)
	wonder_grow = "", -- plants, metal, sound, time, see Wonders.luau (files: video-studio/shared/sfx_lib/wonders.py)
	wonder_forge = "",
	wonder_sound = "",
	wonder_still = "",
	marvel_mirror = "", -- mirror, ravens, wave, shadow giant, see Marvels.luau (files: video-studio/shared/sfx_lib/marvels.py)
	marvel_swarm = "",
	marvel_tide = "",
	marvel_shade = "",
}

-- Play a sound `at` seconds into the job. It hangs on `holder`, so it ends with the effect. reach = heard up to so many studs (default 120).
function Sounds.at(job: Runner.Job, at: number, name: string, holder: Instance, volume: number, reach: number?)
	local id = Sounds.ids[name]
	if id == nil then
		warn("[VfxKit] unknown sound name: " .. name)
		return
	end
	if id == "" or Sounds.volume <= 0 then
		return
	end
	-- made right away, so it is loaded when it is needed
	local sound = Instance.new("Sound")
	sound.Name = name
	sound.SoundId = id
	sound.Volume = volume * Sounds.volume
	sound.RollOffMode = Enum.RollOffMode.InverseTapered
	sound.RollOffMinDistance = 15
	sound.RollOffMaxDistance = reach or 120
	sound.Parent = holder
	-- far away the bang comes after the light: 1225 studs per second (1 stud = 0.28 m), never more than half a second
	local cam = workspace.CurrentCamera
	local far = if reach and cam and holder:IsA("BasePart") then (cam.CFrame.Position - holder.Position).Magnitude else 0
	Runner.at(job, at + (if far > 55 then math.min(0.5, far / 1225) else 0), function()
		sound:Play()
	end)
end

return Sounds
