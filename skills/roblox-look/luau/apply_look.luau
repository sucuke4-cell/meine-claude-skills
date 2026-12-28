--[[
apply_look.luau  (Studio Edit datamodel: Studio MCP execute_luau, or the command bar)

Applies a look preset from ReplicatedStorage.LookPresets (install it with the installer
that preset_to_luau.py writes). Prints and returns JSON with every value changed, old and
new, plus any effect it had to create, so the change can be logged and undone.

  PRESET       the preset name, e.g. "brainrot_pop"
  PASSES       which parts to apply: "light", "time", "sky", "air", "camera", "wind", "terrain"
               "time" sets the preset's latitude, then searches ClockTime so the sun (or moon)
               sits at the preset's intended height. Leave it out after running sun_search.
  OVERRIDES    property values to change on top, e.g. { ["BloomEffect.Intensity"] = 0.3 }
  REVERT_JSON  paste an earlier result's "old" JSON between the brackets to undo that run.
               It restores the values and removes the effects that run created.
For a full return to the place's original look, use snapshot_look / restore_look instead.
]]

local PRESET = "brainrot_pop"
local PASSES = { "light", "time", "sky", "air", "camera", "wind", "terrain" }
local OVERRIDES = {}
local REVERT_JSON = nil -- e.g. [[{"Lighting.Brightness":2,"__created":["BloomEffect"]}]]

local Lighting = game:GetService("Lighting")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local function finish(result)
	local text = HttpService:JSONEncode(result)
	print(text) -- the command bar shows printed output, not return values
	return text
end

local PASS_OF_CLASS = {
	Lighting = "light",
	Sky = "sky",
	Clouds = "sky",
	Atmosphere = "air",
	BloomEffect = "camera",
	SunRaysEffect = "camera",
	ColorCorrectionEffect = "camera",
	ColorGradingEffect = "camera",
	DepthOfFieldEffect = "camera",
	Workspace = "wind",
	Terrain = "terrain",
}
local TIME_PROPS = { ClockTime = true, GeographicLatitude = true }

-- Use the look's own instance ("Look<Class>"). Post effects stack, so gameplay effects of the
-- same class (a damage flash, an underwater tint) are never taken over. Atmosphere, Sky and
-- Clouds are one per place (a second one would clash), so those fall back to the place's own.
local function existing(className)
	if className == "Lighting" then
		return Lighting
	elseif className == "Workspace" then
		return workspace
	elseif className == "Terrain" then
		return workspace.Terrain
	end
	local parent = if className == "Clouds" then workspace.Terrain else Lighting
	local own = parent:FindFirstChild("Look" .. className)
	if own or not (className == "Atmosphere" or className == "Sky" or className == "Clouds") then
		return own
	end
	return parent:FindFirstChildOfClass(className)
end

local function create(className)
	local inst = Instance.new(className)
	inst.Name = "Look" .. className
	if inst:IsA("PostEffect") or inst:IsA("Clouds") then
		(inst :: any).Enabled = false -- starts off; the preset turns it on if it wants it
	elseif inst:IsA("Atmosphere") then
		inst.Density = 0 -- no surprise haze before the preset's values land
		inst.Haze = 0
	end
	inst.Parent = if className == "Clouds" then workspace.Terrain else Lighting
	return inst
end

local function encode(v)
	local t = typeof(v)
	if t == "Color3" then
		return "#" .. v:ToHex()
	elseif t == "Vector3" then
		return { v.X, v.Y, v.Z }
	elseif t == "EnumItem" then
		return "Enum:" .. tostring(v.EnumType) .. ":" .. v.Name
	end
	return v
end

local function decode(v)
	if type(v) == "string" and string.match(v, "^#%x%x%x%x%x%x$") then
		return Color3.fromHex(v)
	elseif type(v) == "string" and string.sub(v, 1, 5) == "Enum:" then
		local enumName, item = string.match(v, "^Enum:(.-):(.+)$")
		enumName = string.gsub(enumName, "^Enum%.", "")
		return (Enum :: any)[enumName][item]
	elseif type(v) == "table" and #v == 3 then
		return Vector3.new(v[1], v[2], v[3])
	end
	return v
end

local function split(key)
	return string.match(key, "^(%w+)%.([%w_]+)$")
end

-- Undo an earlier run.
if REVERT_JSON then
	local old = HttpService:JSONDecode(REVERT_JSON)
	local restored, removed, skipped = 0, {}, {}
	for key, value in old do
		local className, prop = split(key)
		local inst = className and existing(className)
		if inst then
			local ok = pcall(function()
				(inst :: any)[prop] = decode(value)
			end)
			restored += if ok then 1 else 0
		elseif className then
			table.insert(skipped, key)
		end
	end
	for _, className in old.__created or {} do
		local inst = existing(className)
		if inst and inst.Name == "Look" .. className then
			inst:Destroy()
			table.insert(removed, className)
		end
	end
	if old.__ActiveLook ~= nil then
		Lighting:SetAttribute("ActiveLook", if old.__ActiveLook == "" then nil else old.__ActiveLook)
	end
	return finish({ reverted = restored, removed = removed, skipped = skipped })
end

local module = ReplicatedStorage:FindFirstChild("LookPresets")
assert(module, "ReplicatedStorage.LookPresets is missing. Run the installer from preset_to_luau.py first.")
local presets = require(module:Clone() :: any) -- a fresh clone dodges Studio's require cache after reinstalling
local preset = presets[PRESET]
assert(preset, "No preset named " .. PRESET .. " in LookPresets")

local wanted = {}
for _, pass in PASSES do
	wanted[pass] = true
end

local plan = {}
for key, value in preset.props do
	local className, prop = split(key)
	local pass = PASS_OF_CLASS[className]
	if className == "Lighting" and TIME_PROPS[prop] then
		pass = "time"
	end
	if pass and wanted[pass] then
		plan[key] = value
	end
end
for key, value in OVERRIDES do
	plan[key] = value
end

-- A post effect this preset lacks would keep an earlier look's grade on: switch the look's own off.
if wanted.camera then
	local has = {}
	for key in plan do
		local className = split(key)
		if className then
			has[className] = true
		end
	end
	for className, pass in PASS_OF_CLASS do
		if pass == "camera" and not has[className] and existing(className) then
			plan[className .. ".Enabled"] = false
		end
	end
end

-- A class the preset switches off is never created just to hold its other values.
local offClasses = {}
for key, value in plan do
	local className, prop = split(key)
	if prop == "Enabled" and value == false and not existing(className) then
		offClasses[className] = true
	end
end

local old, new, skipped, created = { __ActiveLook = Lighting:GetAttribute("ActiveLook") or "" }, {}, {}, {}
local function write(key, value)
	local className, prop = split(key)
	if not className then
		table.insert(skipped, key .. ": not Class.Property")
		return
	end
	if offClasses[className] then
		return
	end
	local inst = existing(className)
	if not inst then
		inst = create(className)
		table.insert(created, className)
	end
	local ok, previous = pcall(function()
		return (inst :: any)[prop]
	end)
	local wrote, err = pcall(function()
		(inst :: any)[prop] = value
	end)
	if ok and wrote then
		if old[key] == nil then
			old[key] = encode(previous)
		end
		new[key] = encode(value)
	else
		table.insert(skipped, key .. ": " .. tostring(err))
	end
end

-- Enabled first, so a created effect is on (or off) before its values land.
for key, value in plan do
	if select(2, split(key)) == "Enabled" then
		write(key, value)
	end
end
for key, value in plan do
	if select(2, split(key)) ~= "Enabled" then
		write(key, value)
	end
end

-- Put the sun or moon at the preset's intended height. Roblox's sun path depends on its own
-- date model, so search ClockTime near the preset's value instead of trusting the number.
local sunReport = nil
if wanted.time and preset.sun and preset.sun.elevation then
	local body = preset.sun.body or "sun"
	local start = Lighting.ClockTime
	local function elevation()
		local d = if body == "moon" then Lighting:GetMoonDirection() else Lighting:GetSunDirection()
		return math.deg(math.asin(math.clamp(d.Y, -1, 1)))
	end
	local bestClock, bestError = start, math.huge
	for step = -180, 180 do
		local clock = (start + step / 60) % 24 -- every minute within 3 hours
		Lighting.ClockTime = clock
		local e = math.abs(elevation() - preset.sun.elevation)
		if body == "moon" and Lighting:GetSunDirection().Y > 0 then
			e += 1000 -- moonlight only counts with the sun down
		end
		if e < bestError then
			bestClock, bestError = clock, e
		end
	end
	Lighting.ClockTime = bestClock
	new["Lighting.ClockTime"] = bestClock
	sunReport = { body = body, wanted = preset.sun.elevation, got = math.round(elevation() * 10) / 10, clock = math.round(bestClock * 100) / 100 }
end

old.__created = created
Lighting:SetAttribute("ActiveLook", PRESET)
return finish({ preset = PRESET, passes = PASSES, old = old, new = new, created = created, skipped = skipped, sun = sunReport })
