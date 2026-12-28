--[[
restore_look.luau  (Studio Edit datamodel; Studio MCP execute_luau, or the command bar)

Puts the look saved by snapshot_look.luau back exactly. It removes the look scripts' own
"Look..." effects, sky, atmosphere and clouds, anything a saved copy replaces (same name and
class), workspace.LookFillLights and ReplicatedStorage.LookPresets, puts back the saved
copies, and restores every saved value. The game's other effects stay. Safe to run more than once.
Set KEEP_PRESETS_MODULE = true while comparing variants, so the session's LookPresets (with
the trial looks) stays installed; leave it false for the final restore.
Set DELETE_SNAPSHOT = true once the user is done testing and doesn't need it anymore.
Set FORCE = true to restore even though the snapshot couldn't copy some objects (it refuses
otherwise, since those can't be put back); they keep their current state.
]]

local NAME = "original"
local KEEP_PRESETS_MODULE = false
local DELETE_SNAPSHOT = false
local FORCE = false

local Lighting = game:GetService("Lighting")
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local function finish(result)
	local text = HttpService:JSONEncode(result)
	print(text) -- the command bar shows printed output, not return values
	return text
end

local root = ServerStorage:FindFirstChild("LookSnapshots")
local snap = root and root:FindFirstChild(NAME)
if not snap then
	return finish({ restored = false, reason = "No snapshot named " .. NAME .. " in ServerStorage.LookSnapshots." })
end

local skippedAtSnapshot = snap:GetAttribute("Skipped")
if skippedAtSnapshot and not FORCE then
	return finish({
		restored = false,
		reason = "The snapshot couldn't copy " .. skippedAtSnapshot .. ", so restoring wouldn't be exact. Set FORCE = true to restore the rest anyway.",
	})
end

-- Only the look scripts' own objects, and ones a saved copy replaces, are removed.
local function replaceable(folderName, child)
	if string.sub(child.Name, 1, 4) == "Look" then
		return true
	end
	local saved = snap:FindFirstChild(folderName)
	if saved then
		for _, copy in saved:GetChildren() do
			if copy.Name == child.Name and copy.ClassName == child.ClassName then
				return true
			end
		end
	end
	return false
end

-- Clear what the look scripts may have created or changed.
for _, child in Lighting:GetChildren() do
	if (child:IsA("PostEffect") or child:IsA("Sky") or child:IsA("Atmosphere")) and replaceable("Lighting", child) then
		child:Destroy()
	end
end
for _, child in workspace.Terrain:GetChildren() do
	if child:IsA("Clouds") and replaceable("Terrain", child) then
		child:Destroy()
	end
end
local fill = workspace:FindFirstChild("LookFillLights")
if fill then
	fill:Destroy()
end
local module = ReplicatedStorage:FindFirstChild("LookPresets")
if module and not KEEP_PRESETS_MODULE then
	module:Destroy()
end

-- Put the saved copies back.
local targets = { Lighting = Lighting, Terrain = workspace.Terrain, Workspace = workspace, ReplicatedStorage = ReplicatedStorage }
local restored = {}
for name, parent in targets do
	local saved = snap:FindFirstChild(name)
	if saved and not (name == "ReplicatedStorage" and KEEP_PRESETS_MODULE) then
		for _, copy in saved:GetChildren() do
			copy:Clone().Parent = parent
			table.insert(restored, parent.Name .. "." .. copy.Name)
		end
	end
end

-- Restore the values.
local failed = {}
for key, value in snap:GetAttributes() do
	local prefix, prop = string.match(key, "^(%a)_(.+)$")
	local inst = if prefix == "L" then Lighting elseif prefix == "W" then workspace elseif prefix == "T" then workspace.Terrain else nil
	if inst then
		if prop == "LightingStyle" then
			value = (Enum.LightingStyle :: any)[value]
		end
		local ok, err = pcall(function()
			(inst :: any)[prop] = value
		end)
		if not ok then
			table.insert(failed, prop .. ": " .. tostring(err))
		end
	elseif prefix == "A" and prop == "ActiveLook" then
		Lighting:SetAttribute("ActiveLook", if value == "" then nil else value)
	end
end

if DELETE_SNAPSHOT then
	snap:Destroy()
	if #root:GetChildren() == 0 then
		root:Destroy()
	end
end

return finish({ restored = true, name = NAME, instances = restored, failed = failed, snapshotDeleted = DELETE_SNAPSHOT })
