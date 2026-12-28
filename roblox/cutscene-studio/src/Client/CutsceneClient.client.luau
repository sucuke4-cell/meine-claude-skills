-- Plays what the server asks for. The scenes are modules in ReplicatedStorage.Cutscenes.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")
local Studio = require(ReplicatedStorage:WaitForChild("CutsceneStudio")) :: any
local MoveKit = require(ReplicatedStorage:WaitForChild("MoveKit")) :: any
local kits: any = { MoveKit = MoveKit, SceneKit = require(ReplicatedStorage:WaitForChild("SceneKit")) :: any }
local vfx, effects = ReplicatedStorage:FindFirstChild("VfxKit"), ReplicatedStorage:FindFirstChild("VfxEffects")
if vfx and effects then -- only games that have VfxKit: scenes may then use `effects`
	kits.VfxKit = require(vfx :: ModuleScript) :: any
	for _, m in effects:GetChildren() do
		if m:IsA("ModuleScript") then kits.VfxKit.register(m.Name, require(m) :: any) end
	end
end
Studio.setup(kits)
local remote = ReplicatedStorage:WaitForChild("CutscenePlay") :: RemoteEvent
remote.OnClientEvent:Connect(function(name: string, id: number)
	local module = ReplicatedStorage:WaitForChild("Cutscenes"):FindFirstChild(name)
	if not (module and module:IsA("ModuleScript")) then
		remote:FireServer(id)
		return
	end
	local scene = require(module) :: any
	Studio.play(scene, { place = scene.set and Workspace:FindFirstChild(scene.set), onEnd = function() remote:FireServer(id) end })
end)
