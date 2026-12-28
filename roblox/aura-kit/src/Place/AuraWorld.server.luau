-- The test world: the town square at night, three people who show the levels, one big and one small one. Leave it out of your game.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local Square = require(script.Square)
local Aura = require(ReplicatedStorage:WaitForChild("AuraKit") :: ModuleScript) :: any
local V3 = Vector3.new
Square.build(workspace)
Square.air(nil) -- "day" for daylight
for i = 1, 5 do -- steps to jump from
	local p = Instance.new("Part")
	p.Anchored, p.Size, p.Position, p.Color, p.Material = true, V3(12, i * 3, 6), V3(-34, i * 1.5, -6 - i * 6), Color3.fromRGB(104, 100, 112), Enum.Material.Slate
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Parent = workspace
end
local function person(at: Vector3, rig: Enum.HumanoidRigType, level: number, size: number, shirt: Color3)
	local d = Instance.new("HumanoidDescription")
	d.HeadColor, d.LeftArmColor, d.RightArmColor = Color3.fromRGB(226, 182, 142), Color3.fromRGB(226, 182, 142), Color3.fromRGB(226, 182, 142)
	d.TorsoColor, d.LeftLegColor, d.RightLegColor = shirt, Color3.fromRGB(40, 42, 60), Color3.fromRGB(40, 42, 60)
	local m = Players:CreateHumanoidModelFromDescriptionAsync(d, rig)
	m.Name = "Level " .. level
	if size ~= 1 then
		m:ScaleTo(size)
	end
	m:PivotTo(CFrame.new(at + V3(0, 3.2 * size, 0)) * CFrame.Angles(0, math.pi, 0))
	m.Parent = workspace
	while true do -- off and on again, so that one can watch the burst
		task.wait(2 + level)
		Aura.Judge.set(m, level)
		task.wait(16)
		Aura.Judge.set(m, 0)
	end
end
task.spawn(person, V3(-12, 0, -26), Enum.HumanoidRigType.R15, 1, 1, Color3.fromRGB(92, 150, 84))
task.spawn(person, V3(0, 0, -30), Enum.HumanoidRigType.R15, 2, 1, Color3.fromRGB(60, 66, 120))
task.spawn(person, V3(13, 0, -28), Enum.HumanoidRigType.R15, 3, 1, Color3.fromRGB(196, 74, 64))
task.spawn(person, V3(30, 0, -18), Enum.HumanoidRigType.R6, 2, 1, Color3.fromRGB(190, 150, 70))
task.spawn(person, V3(2, 0, -58), Enum.HumanoidRigType.R15, 3, 2.4, Color3.fromRGB(70, 60, 90))
