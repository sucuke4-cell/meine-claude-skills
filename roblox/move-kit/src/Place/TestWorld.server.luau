-- The test world: floor, ramp, stairs, walls and dummies that stand up again. Only for trying moves; leave it out of your game.
local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local V3 = Vector3.new
local function block(at: Vector3, size: Vector3, color: Color3, mat: Enum.Material, turn: CFrame?): Part
	local p = Instance.new("Part")
	p.Anchored, p.Size, p.CFrame, p.Color, p.Material = true, size, CFrame.new(at) * (turn or CFrame.identity), color, mat
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = workspace
	return p
end
local grey, brick, wood = Color3.fromRGB(124, 120, 116), Color3.fromRGB(128, 96, 82), Color3.fromRGB(126, 88, 56)
block(V3(0, -4, 0), V3(420, 8, 420), grey, Enum.Material.Slate)
block(V3(70, 4, -40), V3(40, 2, 40), brick, Enum.Material.Brick, CFrame.Angles(0, 0, math.rad(14))) -- a slope
for i = 1, 8 do
	block(V3(-70, i, -30 - i * 4), V3(26, 2 * i, 4), wood, Enum.Material.WoodPlanks) -- steps
end
block(V3(0, 9, -110), V3(90, 18, 4), brick, Enum.Material.Brick) -- a wall
block(V3(-110, 9, 0), V3(4, 18, 90), brick, Enum.Material.Brick)
Lighting.ClockTime = 19.2
Lighting.Brightness = 2
Lighting.OutdoorAmbient = Color3.fromRGB(96, 100, 128)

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
for i, at in { V3(0, 3, -26), V3(8, 3, -30), V3(-14, 3, -36), V3(24, 3, -20), V3(70, 14, -40), V3(-26, 3, -14) } do
	task.spawn(dummy, at, if i % 2 == 0 then Enum.HumanoidRigType.R15 else Enum.HumanoidRigType.R6, "Dummy" .. i)
end
