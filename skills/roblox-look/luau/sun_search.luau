--[[
sun_search.luau  (Studio Edit datamodel; Studio MCP execute_luau, or the command bar)

Roblox has no date, only ClockTime and GeographicLatitude. This searches both so the sun
(day looks) or the moon (night looks) sits at the elevation you want, and its light
crosses your map's main axis at a chosen angle instead of running straight down it.
It sets the best pair and returns the direction for make_sky.py / pano_to_skybox.py --sun-dir.

Use the preset's "sun" block for BODY and ELEVATION. MAIN_AXIS is your main street, path or
arena axis on the ground (X and Z).
]]

local BODY = "sun" -- "sun" or "moon"
local ELEVATION = 45 -- degrees above the horizon
local MAIN_AXIS = Vector3.new(1, 0, 0)
local ANGLE_TO_AXIS = 35 -- 30-60 gives raking light and readable shadows
local WINDOW = "afternoon" -- sun: "morning" or "afternoon"; moon: "night"

local Lighting = game:GetService("Lighting")
local HttpService = game:GetService("HttpService")

local function finish(result)
	local text = HttpService:JSONEncode(result)
	print(text) -- the command bar shows printed output, not return values
	return text
end
local before = { ClockTime = Lighting.ClockTime, GeographicLatitude = Lighting.GeographicLatitude }
local axis = Vector3.new(MAIN_AXIS.X, 0, MAIN_AXIS.Z).Unit

local function direction()
	if BODY == "moon" then
		return Lighting:GetMoonDirection()
	end
	return Lighting:GetSunDirection()
end

local function score(clock, latitude)
	Lighting.ClockTime = clock % 24
	Lighting.GeographicLatitude = latitude
	local d = direction()
	local elevation = math.deg(math.asin(math.clamp(d.Y, -1, 1)))
	local flat = Vector3.new(d.X, 0, d.Z)
	local angle = 90
	if flat.Magnitude > 1e-4 then
		angle = math.deg(math.acos(math.clamp(math.abs(flat.Unit:Dot(axis)), 0, 1)))
	end
	local s = math.abs(elevation - ELEVATION) * 2
	if ELEVATION < 80 then -- azimuth means little when the light is nearly overhead
		s += math.abs(angle - ANGLE_TO_AXIS) * 0.5
	end
	if BODY == "moon" and Lighting:GetSunDirection().Y > 0 then
		s += 1000 -- moonlight only counts with the sun down
	end
	return s, elevation, angle, d
end

local from, to = 13, 19.5
if BODY == "moon" or WINDOW == "night" then
	from, to = 19, 29 -- through midnight; % 24 wraps it
elseif WINDOW == "morning" then
	from, to = 4.5, 11
end

local best = { s = math.huge, clock = before.ClockTime, latitude = before.GeographicLatitude }
for latitude = -66, 66, 3 do
	for clock = from, to, 0.25 do
		local s = score(clock, latitude)
		if s < best.s then
			best = { s = s, clock = clock, latitude = latitude }
		end
	end
end
local coarse = best
for latitude = coarse.latitude - 3, coarse.latitude + 3, 0.5 do
	for clock = coarse.clock - 0.25, coarse.clock + 0.25, 0.02 do
		local s = score(clock, latitude)
		if s < best.s then
			best = { s = s, clock = clock, latitude = latitude }
		end
	end
end

local _, elevation, angle, d = score(best.clock, best.latitude)
return finish({
	body = BODY,
	old = { ["Lighting.ClockTime"] = before.ClockTime, ["Lighting.GeographicLatitude"] = before.GeographicLatitude },
	new = { ["Lighting.ClockTime"] = best.clock % 24, ["Lighting.GeographicLatitude"] = best.latitude },
	elevation_deg = math.round(elevation * 10) / 10,
	angle_to_axis_deg = math.round(angle * 10) / 10,
	sun_dir = string.format("%.4f,%.4f,%.4f", d.X, d.Y, d.Z),
	sky_arg = string.format("--sun-dir=%.4f,%.4f,%.4f", d.X, d.Y, d.Z),
	note = "Paste sky_arg into make_sky.py or pano_to_skybox.py (keep the = sign). Leave the 'time' pass out of apply_look from now on. To undo, paste old into apply_look's REVERT_JSON.",
})
