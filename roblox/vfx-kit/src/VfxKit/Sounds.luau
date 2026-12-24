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
}

-- Play a sound `at` seconds into the job. It hangs on `holder`, so it ends with the effect.
function Sounds.at(job: Runner.Job, at: number, name: string, holder: Instance, volume: number)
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
	sound.RollOffMaxDistance = 120
	sound.Parent = holder
	Runner.at(job, at, function()
		sound:Play()
	end)
end

return Sounds
