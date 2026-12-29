-- Does everything go back to normal? Takes a picture of the player's state before a fight, scene, window or mini-game and compares it afterwards.
-- ModuleScript in ReplicatedStorage while testing (delete it before saving), used on the CLIENT of a running play session:
--   local N = require(game.ReplicatedStorage.NothingLeft)
--   local before = N.look()          -- standing still in the town, nothing open
--   ... win / lose / die / walk out / leave in the middle of a scene ...
--   task.wait(4) print(N.compare(before, N.look()))
-- An empty answer ("nothing left over") is the only good one. Things that really move by themselves (day and night, coins) go into the ignore list.
local Players, Lighting, SoundService, UserInputService = game:GetService("Players"), game:GetService("Lighting"), game:GetService("SoundService"), game:GetService("UserInputService")
local me = Players.LocalPlayer
local N = {}
export type Look = { [string]: any }

local LIGHT = { "Brightness", "Ambient", "OutdoorAmbient", "FogEnd", "FogStart", "FogColor", "ExposureCompensation", "ColorShift_Top", "ColorShift_Bottom", "EnvironmentDiffuseScale", "EnvironmentSpecularScale" }
local EFFECT = { ParticleEmitter = true, Trail = true, Beam = true, PointLight = true, SpotLight = true, SurfaceLight = true, Highlight = true, BillboardGui = true, Smoke = true, Fire = true, Sparkles = true }

function N.look(): Look
	local s: Look = {}
	local cam = workspace.CurrentCamera
	s["camera type"], s["camera fov"], s["camera subject"] = cam.CameraType.Name, cam.FieldOfView, if cam.CameraSubject then cam.CameraSubject.ClassName else "none"
	s["mouse"], s["mouse icon"] = UserInputService.MouseBehavior.Name, UserInputService.MouseIconEnabled
	local character = me.Character
	local hum = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if hum then
		for _, p in { "WalkSpeed", "JumpHeight", "JumpPower", "AutoRotate", "PlatformStand", "Sit" } do s["humanoid " .. p] = (hum :: any)[p] end
		local animator = hum:FindFirstChildOfClass("Animator")
		if animator then
			for _, t in animator:GetPlayingAnimationTracks() do
				if t.Looped and t.Priority.Value >= Enum.AnimationPriority.Action.Value and t.Priority ~= Enum.AnimationPriority.Core then s["looping move " .. t.Name] = true end
			end
		end
	end
	if root then s["root anchored"] = root.Anchored end
	for k, v in me:GetAttributes() do s["player." .. k] = v end
	if character then
		for k, v in character:GetAttributes() do s["character." .. k] = v end
	end
	for _, p in LIGHT do s["light " .. p] = (Lighting :: any)[p] end
	for _, d in { Lighting, cam } do
		for _, e in d:GetChildren() do
			if e:IsA("PostEffect") then s["post " .. e.Name] = e.Enabled end
		end
	end
	for _, home in { workspace, SoundService, me.PlayerGui } :: { Instance } do
		for _, d in home:GetDescendants() do
			if d:IsA("Sound") and d.Looped and d.IsPlaying and d.Volume > 0 then
				local k = "loop sound " .. d.Name
				s[k] = (s[k] or 0) + 1
			end
		end
	end
	for _, g in me.PlayerGui:GetChildren() do
		if g:IsA("ScreenGui") then s["screen " .. g.Name] = g.Enabled end
	end
	local glass = 0
	for _, top in workspace:GetChildren() do
		if top == character then continue end
		local on = 0
		for _, d: any in top:GetDescendants() do
			if EFFECT[d.ClassName] then
				if d.Enabled then on += 1 end
			elseif d:IsA("BasePart") and d.LocalTransparencyModifier > 0 then
				glass += 1
			end
		end
		s["effects in " .. top.Name] = (s["effects in " .. top.Name] or 0) + on
	end
	s["see-through parts"] = glass
	for _, home in { workspace, me.PlayerGui, SoundService, game:GetService("ReplicatedStorage") } :: { Instance } do s["count " .. home.Name] = #home:GetDescendants() end
	return s
end

-- ignore: patterns of keys that may change ("^player%.Coins$"). loose: how many pieces a count may grow (default 40: streaming, birds, coins on the floor)
function N.compare(before: Look, after: Look, ignore: { string }?, loose: number?): string
	local out, keys = {}, {}
	for k in before do keys[k] = true end
	for k in after do keys[k] = true end
	for k in keys do
		local skip = false
		for _, p in ignore or {} do
			if k:match(p) then skip = true break end
		end
		if skip then continue end
		local a, b = before[k], after[k]
		local same = a == b
		if not same and type(a) == "number" and type(b) == "number" then
			same = if k:match("^count ") then b - a <= (loose or 40) elseif k:match("^effects ") or k == "see-through parts" then b - a <= 3 else math.abs(a - b) < 0.05 * math.max(1, math.abs(a))
		elseif not same and (k:match("^effects ") or k:match("^loop sound ")) then
			same = (b or 0) <= (a or 0)
		end
		if not same then table.insert(out, ("%s: %s -> %s"):format(k, tostring(a), tostring(b))) end
	end
	table.sort(out)
	return if #out == 0 then "nothing left over" else table.concat(out, "\n")
end
return N
