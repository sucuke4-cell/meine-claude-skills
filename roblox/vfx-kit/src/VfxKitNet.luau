--!strict
-- VfxKitNet: server decides, clients draw. Put this ModuleScript in ReplicatedStorage next to VfxKit.
-- Server:  Net.fire(caster, "SwordCombo", { target = pos })   -- validated, rate-limited, sent to nearby players
-- Client:  Net.listen()                                        -- plays what the server sends
-- Only names in ALLOWED replicate; ctx is rebuilt from plain values (never trust client tables).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Net = {}
Net.ALLOWED = { BrainrotAura = true, CosmicAura = true, SwordCombo = true, FrostSpecial = true, IceSlam = true, Transformation = true, FireBreath = true, FrostBreath = true, StormBreath = true }
Net.RANGE = 250 -- studs: players further away do not receive the effect
Net.MIN_GAP = 0.15 -- seconds between effects per caster

local remote: RemoteEvent
if RunService:IsServer() then
	local r = ReplicatedStorage:FindFirstChild("VfxKit_Play")
	if not r then
		r = Instance.new("RemoteEvent")
		r.Name = "VfxKit_Play"
		r.Parent = ReplicatedStorage
	end
	remote = r :: RemoteEvent
else
	remote = ReplicatedStorage:WaitForChild("VfxKit_Play") :: RemoteEvent
end

local last: { [Player]: number } = {}

-- Server only. caster = the player whose character plays the effect.
function Net.fire(caster: Player, name: string, data: { target: Vector3?, seed: number? }?)
	assert(RunService:IsServer(), "Net.fire is server-only")
	if not Net.ALLOWED[name] then
		return
	end
	local now = os.clock()
	if last[caster] and now - last[caster] < Net.MIN_GAP then
		return
	end
	last[caster] = now
	local character = caster.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then
		return
	end
	local seed = (data and data.seed) or math.random(1, 2 ^ 20)
	local target = data and data.target
	for _, p in Players:GetPlayers() do
		local c = p.Character
		local r = c and c:FindFirstChild("HumanoidRootPart")
		if r and r:IsA("BasePart") and (r.Position - root.Position).Magnitude <= Net.RANGE then
			remote:FireClient(p, name, caster, seed, target)
		end
	end
end

Players.PlayerRemoving:Connect(function(p: Player)
	last[p] = nil
end)

-- Client only. kit = the required VfxKit module (with effects registered).
function Net.listen(kit: any)
	assert(RunService:IsClient(), "Net.listen is client-only")
	remote.OnClientEvent:Connect(function(name: any, caster: any, seed: any, target: any)
		if typeof(name) ~= "string" or not Net.ALLOWED[name] then
			return
		end
		if typeof(caster) ~= "Instance" or not (caster :: Instance):IsA("Player") then
			return
		end
		local player = caster :: Player
		kit.play(name, {
			character = player.Character,
			seed = if typeof(seed) == "number" then seed else nil,
			target = if typeof(target) == "Vector3" then target else nil,
		})
	end)
end

return Net
