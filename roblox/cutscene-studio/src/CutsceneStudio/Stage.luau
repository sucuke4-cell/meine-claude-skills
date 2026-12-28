-- Stage: clears the way for a scene on this screen (menus, prompts, the real player figures) and gives everything back afterwards. Also turns the sky.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local Workspace = game:GetService("Workspace")
local Stage = {}
function Stage.clear(): () -> ()
	local me = Players.LocalPlayer :: Player
	local root = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local held = root ~= nil and not (root :: BasePart).Anchored
	if root and held then root.Anchored = true end -- nobody walks off a roof while watching
	local off: { ScreenGui } = {}
	for _, g in (me:WaitForChild("PlayerGui")):GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled and g.Name ~= "SceneOverlay" and g.Name ~= "CutsceneSkip" then g.Enabled = false; table.insert(off, g) end
	end
	local core: { Enum.CoreGuiType } = {}
	for _, k in { Enum.CoreGuiType.Health, Enum.CoreGuiType.Backpack, Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.EmotesMenu } do
		if StarterGui:GetCoreGuiEnabled(k) then StarterGui:SetCoreGuiEnabled(k, false); table.insert(core, k) end
	end
	local prompts = ProximityPromptService.Enabled
	ProximityPromptService.Enabled = false
	local function see(v: number)
		for _, p in Players:GetPlayers() do
			for _, x in (if p.Character then p.Character:GetDescendants() else {}) do
				if x:IsA("BasePart") or x:IsA("Decal") then (x :: any).LocalTransparencyModifier = v end
			end
		end
	end
	RunService:BindToRenderStep("CutsceneStage", Enum.RenderPriority.Last.Value, function() see(1) end) -- after the camera scripts, which set it too
	return function()
		RunService:UnbindFromRenderStep("CutsceneStage")
		see(0)
		if root and held and root.Parent then root.Anchored = false end
		for _, g in off do if g.Parent then g.Enabled = true end end
		for _, k in core do StarterGui:SetCoreGuiEnabled(k, true) end
		ProximityPromptService.Enabled = prompts
	end
end
-- scene.sky(second, show) -> { cover = -0.3..0.4 more or less cloud than now, stars = times as many, hole = { direction, size } the clouds are torn open }
function Stage.sky(): ((any) -> (), () -> ())
	local clouds = Workspace.Terrain:FindFirstChildOfClass("Clouds")
	local sky = Lighting:FindFirstChildOfClass("Sky")
	local cover, stars, moon = clouds and clouds.Cover, sky and sky.StarCount, sky and sky.CelestialBodiesShown
	local shown = -1
	return function(q: any)
		if clouds then clouds.Cover = math.clamp((cover :: number) + (q.cover or 0) - (if q.hole then 0.6 * math.min(1, q.hole[2]) else 0), 0, 1) end -- Roblox clouds cannot be torn at one place: they thin out
		if sky then
			local n = math.floor(math.min(5000, (stars :: number) * (q.stars or 1)) / 250) * 250
			if n ~= shown then shown = n; sky.StarCount = n end -- a new number builds the sky anew: only in steps
			sky.CelestialBodiesShown = q.moon == true
		end
	end, function()
		if clouds then clouds.Cover = cover :: number end
		if sky then sky.StarCount, sky.CelestialBodiesShown = stars :: number, moon :: boolean end
	end
end
return Stage
