--[[
audit.luau  (Studio Edit datamodel; Studio MCP execute_luau, or the command bar)

Read-only check of the look against a device budget. Changes nothing. Returns JSON with the
current settings, light counts, effects, and warnings. BUDGET defaults to the active
preset's budget ("mobile_first", "balanced" or "pc_high").
]]

local BUDGET = nil -- nil uses the active preset's budget, else "mobile_first" | "balanced" | "pc_high"
local ROOT = workspace

local Lighting = game:GetService("Lighting")
local HttpService = game:GetService("HttpService")

local function finish(result)
	local text = HttpService:JSONEncode(result)
	print(text) -- the command bar shows printed output, not return values
	return text
end
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LIMITS = {
	mobile_first = { shadowLights = 4, lights = 80, dof = false, bloomIntensity = 0.8, particleRate = 40 },
	balanced = { shadowLights = 10, lights = 160, dof = true, bloomIntensity = 1.2, particleRate = 120 },
	pc_high = { shadowLights = 24, lights = 300, dof = true, bloomIntensity = 2, particleRate = 300 },
}

local active = Lighting:GetAttribute("ActiveLook")
if not BUDGET and active then
	local module = ReplicatedStorage:FindFirstChild("LookPresets")
	if module then
		local ok, presets = pcall(function()
			return require(module:Clone() :: any)
		end)
		if ok and presets[active] then
			BUDGET = presets[active].budget
		end
	end
end
BUDGET = BUDGET or "balanced"
local limit = LIMITS[BUDGET] or LIMITS.balanced

local report = {
	activeLook = active,
	budget = BUDGET,
	lights = { total = 0, withShadows = 0, fillLights = 0, shadowExamples = {} },
	particles = { emitters = 0, totalRate = 0 },
	settings = {},
	warnings = {},
}

for _, inst in ROOT:GetDescendants() do
	if inst:IsA("Light") then
		report.lights.total += 1
		if inst.Shadows then
			report.lights.withShadows += 1
			if #report.lights.shadowExamples < 10 then
				table.insert(report.lights.shadowExamples, inst:GetFullName())
			end
		end
		if inst.Parent and inst.Parent:GetAttribute("LookFill") then
			report.lights.fillLights += 1
		end
	elseif inst:IsA("ParticleEmitter") and inst.Enabled then
		report.particles.emitters += 1
		report.particles.totalRate += inst.Rate
	end
end
-- Ambient particles run in a client script, so add the active look's rate.
if active then
	local module = ReplicatedStorage:FindFirstChild("LookPresets")
	local ok, presets = pcall(function()
		return module and require(module:Clone() :: any)
	end)
	local p = ok and presets and presets[active] and presets[active].particles
	if p and p.kind ~= "none" then
		report.particles.totalRate += p.rate or 0
		report.particles.fromLook = p.rate
	end
end

local function has(className)
	local e = Lighting:FindFirstChildOfClass(className)
	return e ~= nil and (not e:IsA("PostEffect") or e.Enabled)
end
local sky = Lighting:FindFirstChildOfClass("Sky")
local clouds = workspace.Terrain:FindFirstChildOfClass("Clouds")
local bloom = Lighting:FindFirstChildOfClass("BloomEffect")
report.settings = {
	LightingStyle = Lighting.LightingStyle.Name,
	Brightness = Lighting.Brightness,
	ExposureCompensation = Lighting.ExposureCompensation,
	EnvironmentDiffuseScale = Lighting.EnvironmentDiffuseScale,
	EnvironmentSpecularScale = Lighting.EnvironmentSpecularScale,
	OutdoorAmbient = "#" .. Lighting.OutdoorAmbient:ToHex(),
	ShadowSoftness = Lighting.ShadowSoftness,
	ClockTime = Lighting.ClockTime,
	sky = sky ~= nil,
	skyIsDefault = sky == nil or string.find(sky.SkyboxFt, "rbxasset://textures/sky", 1, true) ~= nil,
	atmosphere = Lighting:FindFirstChildOfClass("Atmosphere") ~= nil,
	clouds = clouds ~= nil and clouds.Enabled,
	bloom = has("BloomEffect"),
	sunRays = has("SunRaysEffect"),
	colorGrade = has("ColorCorrectionEffect"),
	depthOfField = has("DepthOfFieldEffect"),
}

local w = report.warnings
local function warn(text)
	table.insert(w, text)
end
if report.lights.withShadows > limit.shadowLights then
	warn(string.format("%d lights cast shadows; the %s budget allows about %d. Turn Shadows off on fill, sign and decorative lights.", report.lights.withShadows, BUDGET, limit.shadowLights))
end
if report.lights.total > limit.lights then
	warn(string.format("%d lights in total; the %s budget suggests at most %d.", report.lights.total, BUDGET, limit.lights))
end
if report.settings.depthOfField and not limit.dof then
	warn("Depth of field is on in a phone-first look; it costs a lot on phones and only draws on high graphics anyway.")
end
if bloom and bloom.Enabled and bloom.Intensity > limit.bloomIntensity then
	warn("Bloom intensity is high for this budget; neon may smear on small screens.")
end
if report.particles.totalRate > limit.particleRate then
	warn(string.format("Particles emit %d per second in total; aim for under %d on this budget.", report.particles.totalRate, limit.particleRate))
end
if Lighting.EnvironmentDiffuseScale == 0 and Lighting.EnvironmentSpecularScale == 0 then
	warn("Environment light is off, so colors don't pick up the sky and shiny surfaces have nothing to reflect.")
end
if report.settings.skyIsDefault then
	warn("The default sky stays midday blue at every hour; it fights most looks. Make one with make_sky.py.")
end
-- Roblox uses the brighter of Ambient and OutdoorAmbient in each channel.
local a, o = Lighting.Ambient, Lighting.OutdoorAmbient
local shade = (math.max(a.R, o.R) + math.max(a.G, o.G) + math.max(a.B, o.B)) / 3
local night = Lighting.ClockTime > 18.5 or Lighting.ClockTime < 5.5
if night and shade < 0.06 then
	warn("Night with a near-black OutdoorAmbient: players may not see the ground. Raise it a little or add fill lights.")
end

return finish(report)
