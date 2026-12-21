--!strict
-- Char: character helpers for effects (R15 and R6).
local Runner = require(script.Parent.Runner)
type Job = Runner.Job

local Char = {}

function Char.root(character: Model?): BasePart?
	if not character then
		return nil
	end
	local r = character:FindFirstChild("HumanoidRootPart")
	if r and r:IsA("BasePart") then
		return r
	end
	return nil
end

-- First existing body part from a list (R15 name first, then R6).
function Char.part(character: Model?, ...: string): BasePart?
	if not character then
		return nil
	end
	for _, name in { ... } do
		local p = character:FindFirstChild(name)
		if p and p:IsA("BasePart") then
			return p
		end
	end
	return nil
end

function Char.rightHand(character: Model?): BasePart?
	return Char.part(character, "RightHand", "Right Arm")
end

-- A function that returns where the effect should be this frame: the root if the character exists,
-- else the fixed fallback (so effects also work on a dummy or at a point).
function Char.follower(character: Model?, fallback: CFrame): () -> CFrame
	local root = Char.root(character)
	return function(): CFrame
		if root and root.Parent then
			return root.CFrame
		end
		return fallback
	end
end

-- Distance from the root's centre to the ground. Avatars differ (scaled R15 is not always 3 studs), so measure it.
function Char.rootHeight(character: Model?): number
	local root = Char.root(character)
	local hum = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not hum then
		return 3
	end
	local height = hum.HipHeight + root.Size.Y / 2
	if hum.RigType == Enum.HumanoidRigType.R6 then
		local leg = Char.part(character, "Left Leg", "Right Leg") -- R6 HipHeight does not include the legs
		height += if leg then leg.Size.Y else 2
	end
	return height
end

-- Feet position on the ground under `cf` (the root's CFrame), flat, facing the character's look direction.
function Char.feet(cf: CFrame, character: Model?): CFrame
	local look = Vector3.new(cf.LookVector.X, 0, cf.LookVector.Z)
	if look.Magnitude < 1e-3 then
		look = Vector3.new(0, 0, -1)
	end
	local p = cf.Position - Vector3.new(0, Char.rootHeight(character), 0)
	return CFrame.lookAt(p, p + look.Unit)
end

-- Horizontal speed of the character (studs/s), 0 without a root.
function Char.speed(character: Model?): number
	local root = Char.root(character)
	if not root then
		return 0
	end
	local v = root.AssemblyLinearVelocity
	return Vector3.new(v.X, 0, v.Z).Magnitude
end

-- Hit-stop: slow every playing animation on the character for `dur` seconds, then restore.
function Char.hitStop(job: Job, start: number, character: Model?, dur: number)
	Runner.at(job, start, function(j: Job)
		local hum = character and character:FindFirstChildOfClass("Humanoid")
		local animator = hum and hum:FindFirstChildOfClass("Animator")
		if not animator then
			return
		end
		local saved: { [AnimationTrack]: number } = {}
		for _, track in animator:GetPlayingAnimationTracks() do
			saved[track] = track.Speed
			track:AdjustSpeed(0.05)
		end
		local function restore()
			for track, speed in saved do
				if track.IsPlaying then
					track:AdjustSpeed(speed)
				end
			end
			table.clear(saved)
		end
		Runner.onCleanup(j, restore)
		Runner.at(j, j.t + dur, function()
			restore()
		end)
	end)
end

return Char
