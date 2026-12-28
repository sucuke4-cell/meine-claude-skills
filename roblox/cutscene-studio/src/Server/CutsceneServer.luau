-- The server's side: it starts scenes and waits for them. A player's computer only says "finished"; what the player gets is decided here, by whoever calls play.
--   local Cutscenes = require(ServerScriptService.CutsceneServer)
--   Cutscenes.play(player, "MoonCatch", 33)   -- name of a module in ReplicatedStorage.Cutscenes, its length; waits until it is over (or the player left)
--   giveReward(player)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local remote = Instance.new("RemoteEvent")
remote.Name = "CutscenePlay"
remote.Parent = ReplicatedStorage
local Server = {}
local running: { [Player]: { id: number, done: boolean } } = {}
local count = 0
remote.OnServerEvent:Connect(function(player, id)
	local r = running[player]
	if r and type(id) == "number" and id == r.id then r.done = true end
end)
Players.PlayerRemoving:Connect(function(p) running[p] = nil end)
function Server.play(player: Player, name: string, length: number): boolean
	if running[player] then return false end -- one at a time
	count += 1
	local mine = { id = count, done = false }
	running[player] = mine
	local character = player.Character
	local shield: ForceField? = nil
	if character then -- nobody is hit while he watches
		local f = Instance.new("ForceField")
		f.Visible, f.Parent = false, character
		shield = f
	end
	remote:FireClient(player, name, mine.id)
	local latest = os.clock() + length + 12 -- time to load; a silent computer does not hold up the game
	while running[player] == mine and not mine.done and os.clock() < latest do task.wait(0.1) end
	if shield then shield:Destroy() end
	if running[player] == mine then running[player] = nil end
	return player.Parent ~= nil
end
return Server
