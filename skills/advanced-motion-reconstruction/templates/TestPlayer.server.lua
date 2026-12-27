-- TEST ONLY (Studio). Put this Script in ServerScriptService of an empty test place.
-- Import Moveset_R6_ALL.rbxmx or Moveset_R15_ALL.rbxmx into ServerStorage first (right click > Insert from File).
-- It plays every clip once on a dummy named "Rig" in Workspace (R6 rig for the R6 file, R15 rig for the R15 file).
local Provider = game:GetService("KeyframeSequenceProvider")
local Storage = game:GetService("ServerStorage")
local rig = workspace:WaitForChild("Rig")
local humanoid = rig:WaitForChild("Humanoid")
local kind = humanoid.RigType == Enum.HumanoidRigType.R6 and "R6" or "R15"
local folder = Storage:WaitForChild("Moveset_" .. kind)
local animator = humanoid:FindFirstChildOfClass("Animator") or Instance.new("Animator", humanoid)
rig.HumanoidRootPart.Anchored = true
local clips = folder:GetChildren()
table.sort(clips, function(a, b) return a.Name < b.Name end)
for _, sequence in clips do
	local animation = Instance.new("Animation")
	animation.AnimationId = Provider:RegisterKeyframeSequence(sequence) -- temporary id, only works in Studio
	local track = animator:LoadAnimation(animation)
	while track.Length == 0 do task.wait() end
	print(kind, sequence.Name, track.Length)
	track:Play(0.1)
	task.wait(sequence.Loop and math.max(2, track.Length * 2) or track.Length + 0.3)
	track:Stop(0.1)
end
