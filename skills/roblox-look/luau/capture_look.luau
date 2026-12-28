--[[
capture_look.luau  (Studio Edit datamodel; Studio MCP execute_luau, or the command bar)

Look capture: tune the lighting by eye in Studio, then run this. It returns the current
lighting, sky, clouds, atmosphere, camera effects, wind and grass as JSON in the preset
format, ready to save as presets/<name>.json. Add a label, genres and sky_paint, then run
validate_presets.py. Effects that don't exist are recorded as disabled.
]]

local NAME = "my_look"
local LABEL = "My look"

local Lighting = game:GetService("Lighting")
local HttpService = game:GetService("HttpService")

local function finish(result)
	local text = HttpService:JSONEncode(result)
	print(text) -- the command bar shows printed output, not return values
	return text
end

local function hex(c: Color3)
	return string.format("#%02X%02X%02X", math.round(c.R * 255), math.round(c.G * 255), math.round(c.B * 255))
end

local function round(x, places)
	local m = 10 ^ (places or 3)
	return math.round(x * m) / m
end

local function grab(inst, props)
	local out = {}
	for _, prop in props do
		local ok, v = pcall(function()
			return (inst :: any)[prop]
		end)
		if ok then
			local t = typeof(v)
			if t == "Color3" then
				out[prop] = hex(v)
			elseif t == "Vector3" then
				out[prop] = { round(v.X), round(v.Y), round(v.Z) }
			elseif t == "EnumItem" then
				out[prop] = v.Name
			elseif t == "number" then
				out[prop] = round(v)
			else
				out[prop] = v
			end
		end
	end
	return out
end

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local preset = {
	name = NAME,
	label = LABEL,
	genres = {},
	lighting = grab(Lighting, {
		"LightingStyle", "PrioritizeLightingQuality", "Brightness", "ExposureCompensation",
		"EnvironmentDiffuseScale", "EnvironmentSpecularScale", "Ambient", "OutdoorAmbient",
		"ColorShift_Top", "ColorShift_Bottom", "ShadowSoftness", "GlobalShadows", "ClockTime", "GeographicLatitude",
	}),
	wind = grab(workspace, { "GlobalWind" }),
	terrain = grab(workspace.Terrain, { "Decoration", "GrassLength" }),
}

local function section(key, className, props)
	local inst = if className == "Clouds" then workspace.Terrain:FindFirstChildOfClass("Clouds") else Lighting:FindFirstChildOfClass(className)
	if inst then
		preset[key] = grab(inst, props)
	elseif table.find(props, "Enabled") then
		preset[key] = { Enabled = false }
	end
end
section("sky", "Sky", { "CelestialBodiesShown", "SunAngularSize", "MoonAngularSize", "StarCount" })
section("clouds", "Clouds", { "Enabled", "Cover", "Density", "Color" })
section("atmosphere", "Atmosphere", { "Density", "Offset", "Color", "Decay", "Glare", "Haze" })
section("bloom", "BloomEffect", { "Enabled", "Intensity", "Size", "Threshold" })
section("sun_rays", "SunRaysEffect", { "Enabled", "Intensity", "Spread" })
section("color_grade", "ColorCorrectionEffect", { "Enabled", "Brightness", "Contrast", "Saturation", "TintColor" })
section("tonemapper", "ColorGradingEffect", { "Enabled", "TonemapperPreset" })
if not Lighting:FindFirstChildOfClass("Atmosphere") then
	preset.atmosphere = { Density = 0, Haze = 0, Glare = 0 } -- no atmosphere means no haze
end
if preset.lighting.LightingStyle == "Soft" then
	preset.lighting.ShadowSoftness = nil -- Roblox ignores it in Soft style
end
-- Particles and fill lights live in client scripts and LookPresets, so copy them from the active look.
local active = Lighting:GetAttribute("ActiveLook")
local module = ReplicatedStorage:FindFirstChild("LookPresets")
if active and module then
	local ok, presets = pcall(function()
		return require(module:Clone() :: any)
	end)
	local from = ok and presets[active]
	if from then
		for _, block in { "particles", "fill_lights" } do
			if from[block] then
				local copy = {}
				for k, v in from[block] do
					copy[k] = if typeof(v) == "Color3" then hex(v) else v
				end
				preset[block] = copy
			end
		end
		preset.budget = from.budget
		preset.based_on = active
	end
end
for key, value in preset do
	if type(value) == "table" and next(value) == nil and key ~= "genres" then
		preset[key] = nil -- an empty block would encode as [] and fail validation
	end
end
section("depth_of_field", "DepthOfFieldEffect", { "Enabled", "FarIntensity", "NearIntensity", "FocusDistance", "InFocusRadius" })

local sun = Lighting:GetSunDirection()
local body = if sun.Y > 0 then "sun" else "moon"
local dir = if sun.Y > 0 then sun else Lighting:GetMoonDirection()
preset.sun = { body = body, elevation = math.max(-30, round(math.deg(math.asin(math.clamp(dir.Y, -1, 1))), 1)) }

return finish(preset)
