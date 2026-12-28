-- The server half: takes the wishes of the players, lets the Judge decide, tells everybody what to draw. Nothing a player sends is believed.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Kit = require(ReplicatedStorage:WaitForChild("MoveKit") :: ModuleScript) :: any
local function remote(name: string): RemoteEvent
	local r = ReplicatedStorage:FindFirstChild(name) or Instance.new("RemoteEvent")
	r.Name = name
	r.Parent = ReplicatedStorage
	return r :: RemoteEvent
end
local wish, tell = remote("MoveKit_Wish"), remote("MoveKit_Tell")
Kit.setup({})
local Judge = Kit.Judge

Judge.tell = function(kind: string, ...: any)
	if kind == "push" then
		local who, v, soft = ...
		local player = Players:GetPlayerFromCharacter(who)
		if player then -- a player's body is moved on his own computer
			tell:FireAllClients("push", who, v, soft)
			return
		end
		local root = who:FindFirstChild("HumanoidRootPart")
		if root and not root.Anchored then
			root.AssemblyLinearVelocity = if soft then root.AssemblyLinearVelocity * 0.5 + v else v
		end
	end
	tell:FireAllClients(kind, ...)
end
-- At most 12 wishes in a second from one player, whatever his computer sends.
local sent: { [Player]: { at: number, n: number } } = {}
wish.OnServerEvent:Connect(function(player: Player, name: any, aim: any)
	local s = sent[player]
	local now = os.clock()
	if not s or now - s.at > 1 then
		s = { at = now, n = 0 }
		sent[player] = s
	end
	s.n += 1
	local body = player.Character
	if s.n > 12 or not body then
		return
	end
	local shot, why = Judge.cast(player, body, name, aim)
	if not shot then
		tell:FireClient(player, "no", if type(name) == "string" then string.sub(name, 1, 40) else "", why)
	end
end)
RunService.Heartbeat:Connect(Judge.step)

local function watch(player: Player)
	player.CharacterRemoving:Connect(function(body)
		Judge.release(body)
	end)
end
Players.PlayerAdded:Connect(watch)
for _, p in Players:GetPlayers() do
	watch(p)
end
Players.PlayerRemoving:Connect(function(player)
	sent[player] = nil
	Judge.forget(player, player.Character)
end)
