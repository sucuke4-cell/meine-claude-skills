-- Only for the test place: plays the scene for everybody who joins, then puts a plate on the ground that plays it again.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local Cutscenes = require(script.Parent:WaitForChild("CutsceneServer")) :: any
local Square = require(script:WaitForChild("Set")) :: any
Square.build(Workspace)
Square.air(nil)
local NAME, LENGTH = "MoonCatch", 33
local plate = Instance.new("Part")
plate.Name, plate.Anchored, plate.Size, plate.Position = "Again", true, Vector3.new(8, 0.4, 8), Vector3.new(20, 0.2, 20)
plate.Material, plate.Color, plate.Parent = Enum.Material.Neon, Color3.fromRGB(255, 190, 110), Workspace
plate.Touched:Connect(function(hit)
	local p = hit.Parent and Players:GetPlayerFromCharacter(hit.Parent)
	if p then Cutscenes.play(p, NAME, LENGTH) end
end)
local function join(p: Player)
	if not p.Character then p.CharacterAdded:Wait() end
	task.wait(2)
	Cutscenes.play(p, NAME, LENGTH)
end
Players.PlayerAdded:Connect(join)
for _, p in Players:GetPlayers() do task.spawn(join, p) end
