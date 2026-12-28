-- The screen half: draws what the server tells, and throws the own body when it is hit. Keys and buttons are in the test world, not here.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Players = game:GetService("Players")
local Kit = require(ReplicatedStorage:WaitForChild("MoveKit") :: ModuleScript) :: any
local tell = ReplicatedStorage:WaitForChild("MoveKit_Tell") :: RemoteEvent
Kit.setup({ shapes = ReplicatedStorage:WaitForChild("MoveKit_Shapes") })
local function fit() -- phones: fewer particles, no lamps
	Kit.Easel.detail = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then 0.55 else 1
end
fit()
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(fit)
task.spawn(Kit.warm)

local function push(who: Model, v: Vector3, soft: boolean?)
	Kit.Stage.pushed(who, v)
	if who ~= Players.LocalPlayer.Character then
		return
	end
	local root = who:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = who:FindFirstChildOfClass("Humanoid")
	if not root or not hum or root.Anchored then
		return
	end
	root.AssemblyLinearVelocity = if soft then root.AssemblyLinearVelocity * 0.5 + v else v
	if not soft and v.Magnitude > 24 then -- walking must not brake the flight at once
		hum.PlatformStand = true
		task.delay(math.min(0.55, v.Magnitude / 110), function()
			hum.PlatformStand = false
			if root.Parent then
				root.AssemblyAngularVelocity = Vector3.zero
			end
		end)
	end
end
tell.OnClientEvent:Connect(function(kind: string, ...: any)
	if kind == "cast" then
		local id, name, caster, feet, aim, target, seed, zero = ...
		local move = Kit.Moves[name]
		if move and caster then
			Kit.Stage.start({ id = id, name = name, move = move, caster = caster, feet = feet, aim = aim, target = target, seed = seed, zero = zero })
		end
	elseif kind == "fact" then
		Kit.Stage.fact(...)
	elseif kind == "push" then
		push(...)
	end
end)
