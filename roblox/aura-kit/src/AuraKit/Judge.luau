-- Judge: the server half. Says who burns and how strong. The whole state is one attribute on the body, so everybody sees it, also who joins later.
--   Judge.set(body, 2)        level 0 (off) .. 3, for players, monsters, statues ... from any server script
--   Judge.allowed = function(player, level) return level <= 1 or hasPass(player) end        the highest level somebody may have
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
-- Judge.skip = function(player, level) return if level == 3 then 4 else 0 end      starts that many seconds into the transformation (in a fight nobody wants to wait)
local Judge = { TAG = "Aura", most = 3, wait = 0.6 }
function Judge.allowed(player: any, level: number): boolean
	return true
end
function Judge.skip(player: any, level: number): number
	return 0
end
-- "before level time": before = level that burned until then, time = server time of the change
function Judge.read(body: Instance): (number, number, number)
	local s = body:GetAttribute("Aura")
	if type(s) ~= "string" then
		return 0, 0, 0
	end
	local a, b, t = string.match(s, "^(%d) (%d) ([%d%.]+)$")
	return tonumber(a) or 0, tonumber(b) or 0, tonumber(t) or 0
end
function Judge.level(body: Instance): number
	local _, now = Judge.read(body)
	return now
end
function Judge.set(body: Instance, level: number, skip: number?): boolean
	local hum = body:FindFirstChildOfClass("Humanoid")
	local goal = math.clamp(math.floor(level), 0, Judge.most)
	if goal > 0 and hum and hum.Health <= 0 then
		return false
	end
	local now = Judge.level(body)
	if now == goal then
		return false
	end
	body:SetAttribute("Aura", string.format("%d %d %.3f", now, goal, Workspace:GetServerTimeNow() - math.max(0, skip or 0)))
	if not CollectionService:HasTag(body, Judge.TAG) then
		CollectionService:AddTag(body, Judge.TAG)
	end
	return true
end
-- A wish from a player's computer: a number 0..3 and nothing else. Returns whether it was granted.
local last: { [any]: number } = {}
function Judge.wish(player: any, level: any): boolean
	if type(level) ~= "number" or level ~= level or level < 0 or level > Judge.most then
		return false
	end
	local now = Workspace:GetServerTimeNow()
	if last[player] and now - last[player] < Judge.wait then
		return false
	end
	local body = player.Character
	level = math.floor(level)
	if not body or level > 0 and not Judge.allowed(player, level) then
		return false
	end
	if not Judge.set(body, level, if level > Judge.level(body) then Judge.skip(player, level) else 0) then
		return false
	end
	last[player] = now
	return true
end
function Judge.forget(player: any)
	last[player] = nil
end
function Judge.serve(remote: RemoteEvent) -- called once by AuraServer
	remote.OnServerEvent:Connect(function(player: Player, level: any)
		Judge.wish(player, level)
	end)
	local function body(m: Model)
		local hum = m:WaitForChild("Humanoid", 10) :: Humanoid?
		if hum then
			hum.Died:Once(function() -- the fire goes out with him
				Judge.set(m, 0)
			end)
		end
	end
	local function join(p: Player)
		p.CharacterAdded:Connect(body)
		if p.Character then
			task.spawn(body, p.Character)
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, p in Players:GetPlayers() do
		join(p)
	end
	Players.PlayerRemoving:Connect(Judge.forget)
end
return Judge
