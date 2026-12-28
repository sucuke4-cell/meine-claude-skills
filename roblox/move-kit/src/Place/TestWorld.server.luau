-- The test world: a town square at night (Square), a ramp, steps, and dummies that stand up again. Only for trying moves; leave it out of your game.
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local Square = require(script.Square)
local V3 = Vector3.new
Square.build(workspace)
Square.air(nil) -- "day" for daylight
local function plank(at: Vector3, size: Vector3, turn: CFrame)
	local p = Instance.new("Part")
	p.Anchored, p.Size, p.CFrame, p.Color, p.Material, p.MaterialVariant = true, size, CFrame.new(at) * turn, Color3.fromRGB(132, 92, 60), Enum.Material.WoodPlanks, "MK_planks"
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = workspace
end
plank(V3(40, 2.4, -14), V3(14, 1, 26), CFrame.Angles(math.rad(12), 0, 0)) -- a ramp: moves must lie on it, not in it
for i = 1, 6 do
	plank(V3(-40, i * 0.75, -8 - i * 3.2), V3(14, 1.5 * i, 3.2), CFrame.identity) -- steps
end

local function dummy(at: Vector3, rig: Enum.HumanoidRigType, name: string)
	local d = Instance.new("HumanoidDescription")
	for _, k in { "HeadColor", "LeftArmColor", "RightArmColor" } do
		(d :: any)[k] = Color3.fromRGB(226, 182, 142)
	end
	d.TorsoColor = if rig == Enum.HumanoidRigType.R6 then Color3.fromRGB(196, 74, 64) else Color3.fromRGB(92, 150, 84)
	d.LeftLegColor, d.RightLegColor = Color3.fromRGB(44, 48, 66), Color3.fromRGB(44, 48, 66)
	local m = Players:CreateHumanoidModelFromDescriptionAsync(d, rig)
	m.Name = name
	local hum = m:FindFirstChildOfClass("Humanoid") :: Humanoid
	hum.MaxHealth, hum.Health, hum.BreakJointsOnDeath = 300, 300, true
	m:PivotTo(CFrame.new(at) * CFrame.Angles(0, math.pi, 0))
	m.Parent = workspace
	CollectionService:AddTag(m, "MoveTarget")
	local root = m:FindFirstChild("HumanoidRootPart") :: BasePart
	pcall(function()
		root:SetNetworkOwner(nil)
	end)
	hum.Died:Once(function()
		task.wait(2.5)
		m:Destroy()
		dummy(at, rig, name)
	end)
	task.spawn(function() -- walks home when nobody hits it
		while m.Parent and hum.Health > 0 do
			task.wait(4)
			if (root.Position - at).Magnitude > 9 and not root.Anchored then
				hum:MoveTo(at)
			end
			hum.Health = math.min(hum.MaxHealth, hum.Health + 25)
		end
	end)
end
for i, at in { V3(0, 3, -26), V3(8, 3, -30), V3(-14, 3, -36), V3(24, 3, -20), V3(40, 6, -14), V3(-26, 3, -14) } do
	task.spawn(dummy, at, if i % 2 == 0 then Enum.HumanoidRigType.R15 else Enum.HumanoidRigType.R6, "Dummy" .. i)
end
