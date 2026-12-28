--[[
snapshot_look.luau  (Studio Edit datamodel; Studio MCP execute_luau, or the command bar)

Saves the game's current look so it can be put back exactly with restore_look.luau. Run it
before trying any preset or variant. It stores, in ServerStorage.LookSnapshots.<NAME>:
- copies of every Sky, Atmosphere and post effect in Lighting, the Terrain's Clouds,
  workspace.LookFillLights and ReplicatedStorage.LookPresets (if they exist)
- every Lighting, wind and terrain-grass value the look scripts can change, as attributes
- what it couldn't copy, as a Skipped attribute (restore_look then refuses unless FORCE = true)
It refuses to overwrite an existing snapshot unless OVERWRITE = true, so the original can't
be lost by snapshotting again halfway through testing. Returns the saved values as JSON;
keep that in look/snapshots/<NAME>.json too.
]]

local NAME = "original"
local OVERWRITE = false

local Lighting = game:GetService("Lighting")
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local function finish(result)
	local text = HttpService:JSONEncode(result)
	print(text) -- the command bar shows printed output, not return values
	return text
end

local LIGHTING_PROPS = {
	"LightingStyle", "PrioritizeLightingQuality", "Brightness", "ExposureCompensation",
	"EnvironmentDiffuseScale", "EnvironmentSpecularScale", "Ambient", "OutdoorAmbient",
	"ColorShift_Top", "ColorShift_Bottom", "ShadowSoftness", "GlobalShadows",
	"ClockTime", "GeographicLatitude", "FogColor", "FogStart", "FogEnd",
}

local root = ServerStorage:FindFirstChild("LookSnapshots")
if not root then
	root = Instance.new("Folder")
	root.Name = "LookSnapshots"
	root.Parent = ServerStorage
end
local existing = root:FindFirstChild(NAME)
if existing and not OVERWRITE then
	return finish({
		saved = false,
		reason = "A snapshot named " .. NAME .. " already exists. Restore it, pick another NAME, or set OVERWRITE = true on purpose.",
	})
end
if existing then
	existing:Destroy()
end

local snap = Instance.new("Folder")
snap.Name = NAME
local copies = { Lighting = Instance.new("Folder"), Terrain = Instance.new("Folder"), Workspace = Instance.new("Folder"), ReplicatedStorage = Instance.new("Folder") }
for name, f in copies do
	f.Name = name
	f.Parent = snap
end

local saved, skipped, values = {}, {}, {}
local function keep(inst, into)
	local ok, clone = pcall(function()
		return inst:Clone()
	end)
	if ok and clone then
		clone.Parent = into
		table.insert(saved, inst:GetFullName())
	else
		table.insert(skipped, inst:GetFullName() .. " (not Archivable, so it can't be copied)")
	end
end

for _, child in Lighting:GetChildren() do
	if child:IsA("PostEffect") or child:IsA("Sky") or child:IsA("Atmosphere") then
		keep(child, copies.Lighting)
	end
end
for _, child in workspace.Terrain:GetChildren() do
	if child:IsA("Clouds") then
		keep(child, copies.Terrain)
	end
end
local fill = workspace:FindFirstChild("LookFillLights")
if fill then
	keep(fill, copies.Workspace)
end
local module = ReplicatedStorage:FindFirstChild("LookPresets")
if module then
	keep(module, copies.ReplicatedStorage)
end

local function record(prefix, inst, prop)
	local ok, v = pcall(function()
		return (inst :: any)[prop]
	end)
	if not ok then
		return
	end
	if typeof(v) == "EnumItem" then
		v = v.Name
	end
	snap:SetAttribute(prefix .. prop, v)
	if typeof(v) == "Color3" then
		values[prefix .. prop] = v:ToHex()
	elseif typeof(v) == "Vector3" then
		values[prefix .. prop] = { v.X, v.Y, v.Z }
	else
		values[prefix .. prop] = v
	end
end
for _, prop in LIGHTING_PROPS do
	record("L_", Lighting, prop)
end
record("W_", workspace, "GlobalWind")
record("T_", workspace.Terrain, "Decoration")
record("T_", workspace.Terrain, "GrassLength")
snap:SetAttribute("A_ActiveLook", Lighting:GetAttribute("ActiveLook") or "")
snap:SetAttribute("SavedAt", os.time())
if #skipped > 0 then
	snap:SetAttribute("Skipped", table.concat(skipped, "; ")) -- restore_look refuses while this is set
end
snap.Parent = root

return finish({ saved = true, name = NAME, copied = saved, skipped = skipped, values = values })
