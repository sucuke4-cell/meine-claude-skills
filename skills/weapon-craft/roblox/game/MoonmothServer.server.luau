-- ServerScriptService. Decides about time, distance and damage. The pictures are made by every player's own computer.
local Players, Storage, RunService = game:GetService("Players"), game:GetService("ReplicatedStorage"), game:GetService("RunService")
local Rules = require(Storage:WaitForChild("Moonmoth"):WaitForChild("MoonmothRules"))
local event = Instance.new("RemoteEvent")
event.Name, event.Parent = "MoonmothEvent", Storage
local states: { [Player]: any } = {}

local function sword(player: Player): (Tool?, BasePart?)
	local body = player.Character
	local tool = body and body:FindFirstChildOfClass("Tool")
	local human = body and body:FindFirstChildOfClass("Humanoid")
	if not body or not tool or not tool:HasTag("Moonmoth") or not human or human.Health <= 0 then return nil, nil end
	return tool, body:FindFirstChild("HumanoidRootPart") :: BasePart?
end
local function hurt(player: Player, at: CFrame, size: Vector3, damage: number, done: { [Humanoid]: boolean })
	local params = OverlapParams.new()
	params.FilterDescendantsInstances = { player.Character :: Instance }
	for _, p in workspace:GetPartBoundsInBox(at, size, params) do
		local m = p:FindFirstAncestorOfClass("Model")
		local h = m and m:FindFirstChildOfClass("Humanoid")
		if h and not done[h] and h.Health > 0 and (Rules.HURT_PLAYERS or not Players:GetPlayerFromCharacter(m)) then
			done[h] = true
			h:TakeDamage(damage)
			event:FireAllClients(player, "hit", p.Position)
		end
	end
end
event.OnServerEvent:Connect(function(player, action, look)
	local tool, root = sword(player)
	if not tool or not root then return end
	local s = states[player] or Rules.new()
	states[player] = s
	local what = Rules.ask(s, os.clock(), action)
	if not what then return end
	local dir = Rules.direction(look, root.CFrame.LookVector)
	local from = CFrame.lookAlong(root.Position + Vector3.new(0, .6, 0) + dir * 3, dir) * CFrame.Angles(0, 0, math.rad(-24))
	event:FireAllClients(player, what, from, Rules.WAVE.studs)
	if what == "slash" or what == "wave" then
		local done = {}
		hurt(player, CFrame.lookAlong(root.Position, dir) * CFrame.new(0, 0, -Rules.SLASH.reach / 2), Vector3.new(Rules.SLASH.wide, 6, Rules.SLASH.reach), Rules.SLASH.damage, done)
		if what == "wave" then
			local W, t, was = Rules.WAVE, 0, 0
			local flown = {}
			while t < W.seconds do
				t += RunService.Heartbeat:Wait()
				local u = math.min(1, t / W.seconds)
				local way = W.studs * u * (1.35 - .35 * u) -- the same way as the picture
				hurt(player, from * CFrame.new(0, 0, -(was + way) / 2), Vector3.new(W.wide, W.wide, way - was + 1.5), W.damage, flown)
				was = way
			end
		end
	end
end)
Players.PlayerRemoving:Connect(function(p) states[p] = nil end)
