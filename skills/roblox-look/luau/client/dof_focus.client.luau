--[[
dof_focus.client.luau  -> a LocalScript in StarterPlayer.StarterPlayerScripts

Depth of field that focuses on whatever the camera looks at. Near blur stays at whatever the
look set (0 for most; the toybox preset uses it for tilt-shift). Finds LookDepthOfFieldEffect
every frame, so it also works when a zone or the director creates one later, and re-reads
the look's in-focus ratio whenever the active look changes. Roblox only draws depth of field
on higher graphics levels.
]]

local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")

local MAX_FOCUS = 200 -- Studio clamps FocusDistance around here
local MAX_RADIUS = 50 -- and InFocusRadius around here
local MIN_FOCUS = 12 -- never focus closer than this, so nothing near the player blurs
local SMOOTHING = 6 -- higher follows faster

local params = RaycastParams.new()
params.FilterType = Enum.RaycastFilterType.Exclude

local share, focus = nil, nil
Lighting:GetAttributeChangedSignal("ActiveLook"):Connect(function()
	share = nil -- re-read the ratio once the new look's values have landed
	task.delay(3, function()
		share = nil
	end)
end)

RunService.RenderStepped:Connect(function(dt)
	local dof = Lighting:FindFirstChild("LookDepthOfFieldEffect") -- only the look's own: the game's effects are left alone
	local camera = workspace.CurrentCamera
	if not dof or not dof.Enabled or not camera then
		return
	end
	if share == nil then
		share = if dof.FocusDistance > 0 then math.clamp(dof.InFocusRadius / dof.FocusDistance, 0.1, 2) else 0.6
		focus = dof.FocusDistance
	end
	local character = Players.LocalPlayer.Character
	params.FilterDescendantsInstances = character and { character } or {}
	local ray = camera:ViewportPointToRay(camera.ViewportSize.X / 2, camera.ViewportSize.Y / 2)
	local hit = workspace:Raycast(ray.Origin, ray.Direction * MAX_FOCUS, params)
	local wanted = math.clamp(hit and (hit.Position - ray.Origin).Magnitude or MAX_FOCUS, MIN_FOCUS, MAX_FOCUS)
	focus += (wanted - focus) * math.min(1, dt * SMOOTHING)
	dof.FocusDistance = focus
	dof.InFocusRadius = math.clamp(focus * share, MIN_FOCUS, MAX_RADIUS)
end)
