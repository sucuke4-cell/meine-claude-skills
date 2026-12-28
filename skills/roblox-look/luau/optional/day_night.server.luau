--[[
day_night.server.luau  -> a Script in ServerScriptService. OPTIONAL.
Install only when the user asks for a day/night cycle.

Moves the time of day for everyone and switches the look by phase. Each phase names a
look preset; look_director.client.luau (on every client) blends to it, and
ambient_particles.client.luau follows. Lights tagged NightLight switch on at dusk and off at
dawn. Needs ReplicatedStorage.LookPresets to hold every preset named in PHASES.

Controls while the game runs (Lighting attributes, server side):
  CyclePaused = true   freezes the clock (events, cutscenes)
  CycleTime = 6.5      jumps the clock to that hour once, then clears itself
]]

-- Start hour and look for each phase; keep all phases on the same LightingStyle.
-- fast = true makes that phase pass NIGHT_SPEED times quicker; lights = true turns NightLight lamps on.
local PHASES = {
	{ name = "dawn", starts = 5.5, preset = "synthwave_sunset" },
	{ name = "day", starts = 7.5, preset = "brainrot_pop" },
	{ name = "dusk", starts = 17.5, preset = "synthwave_sunset", lights = true },
	{ name = "night", starts = 19.5, preset = "brainrot_neon", fast = true, lights = true },
}
local DAY_MINUTES = 20 -- real minutes for a full 24 in-game hours
local NIGHT_SPEED = 1.5 -- phases marked fast pass this much quicker (1 = same speed)
local START_TIME = 9
local LATITUDE = nil -- e.g. 35 to fix the sun's path; nil keeps the place's own
local BLEND_SECONDS = 20 -- how long each phase change blends on clients
local NIGHT_LIGHT_TAG = "NightLight"
local UPDATES_PER_SECOND = 10

local Lighting = game:GetService("Lighting")
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

table.sort(PHASES, function(a, b)
	return a.starts < b.starts
end)
local module = ReplicatedStorage:FindFirstChild("LookPresets")
if module then
	local presets = require(module :: any)
	for _, phase in PHASES do
		if not presets[phase.preset] then
			warn(("day_night: preset %q for %s is not in LookPresets; clients will keep the previous look during it"):format(phase.preset, phase.name))
		end
	end
else
	warn("day_night: ReplicatedStorage.LookPresets is missing; clients can't blend looks")
end

if LATITUDE then
	Lighting.GeographicLatitude = LATITUDE
end
Lighting:SetAttribute("CycleRunning", true)
Lighting:SetAttribute("CycleBlendSeconds", BLEND_SECONDS)

local function phaseAt(hour)
	local found = PHASES[#PHASES] -- before the first start, it's still the last phase (night)
	for _, phase in PHASES do
		if hour >= phase.starts then
			found = phase
		end
	end
	return found
end

local nightLightsOn = false
local function setLight(inst, on)
	if inst:IsA("Light") then
		inst.Enabled = on
	end
	for _, d in inst:GetDescendants() do
		if d:IsA("Light") then
			d.Enabled = on
		end
	end
end
local function setNightLights(on)
	nightLightsOn = on
	for _, inst in CollectionService:GetTagged(NIGHT_LIGHT_TAG) do
		setLight(inst, on)
	end
end
CollectionService:GetInstanceAddedSignal(NIGHT_LIGHT_TAG):Connect(function(inst)
	setLight(inst, nightLightsOn)
end)

local clock = START_TIME
local current = nil
local function step(dt)
	local jump = Lighting:GetAttribute("CycleTime")
	if typeof(jump) == "number" then
		clock = jump % 24
		Lighting:SetAttribute("CycleTime", nil)
	elseif not Lighting:GetAttribute("CyclePaused") then
		local speed = 24 / (DAY_MINUTES * 60)
		if current and current.fast then
			speed *= NIGHT_SPEED
		end
		clock = (clock + dt * speed) % 24
	end
	Lighting.ClockTime = clock
	local phase = phaseAt(clock)
	if phase ~= current then
		current = phase
		Lighting:SetAttribute("CyclePhase", phase.name)
		Lighting:SetAttribute("CyclePreset", phase.preset)
		setNightLights(phase.lights == true)
	end
end

step(0)
local acc = 0
RunService.Heartbeat:Connect(function(dt)
	acc += dt
	if acc >= 1 / UPDATES_PER_SECOND then
		step(acc)
		acc = 0
	end
end)
