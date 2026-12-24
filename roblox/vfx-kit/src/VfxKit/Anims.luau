--!strict
-- Anims: plays the character animation that belongs to an effect and calls back on the frame where the effect starts.
-- Data: ReplicatedStorage.VfxAnims/<effect> (packed R15 keyframes). Unpublished clips only play in Studio; for a live
-- game publish them (right-click the KeyframeSequence -> Save to Roblox) and paste the ids below. Never invent ids.
local AnimationClipProvider = game:GetService("AnimationClipProvider")
local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Anims = {}
Anims.ids = { -- owned by the user's account: they only play in experiences of the same owner
	SwordCombo = "rbxassetid://134121019430360",
	FrostSpecial = "rbxassetid://94185765299555",
	Transformation = "rbxassetid://128381160879533",
} :: { [string]: string }

local PROP = { SwordCombo = "sword", IceSlam = "umbrella" } :: { [string]: string } -- what the hand holds in these animations
local PARENT = {
	LowerTorso = "HumanoidRootPart", UpperTorso = "LowerTorso", Head = "UpperTorso",
	RightUpperArm = "UpperTorso", RightLowerArm = "RightUpperArm", RightHand = "RightLowerArm",
	LeftUpperArm = "UpperTorso", LeftLowerArm = "LeftUpperArm", LeftHand = "LeftLowerArm",
	RightUpperLeg = "LowerTorso", RightLowerLeg = "RightUpperLeg", RightFoot = "RightLowerLeg",
	LeftUpperLeg = "LowerTorso", LeftLowerLeg = "LeftUpperLeg", LeftFoot = "LeftLowerLeg",
}
local cache: { [string]: string } = {}
local running: { [Model]: AnimationTrack } = {}

local function dataOf(name: string): any
	local folder = ReplicatedStorage:FindFirstChild("VfxAnims")
	local module = folder and folder:FindFirstChild(name)
	return if module and module:IsA("ModuleScript") then require(module) :: any else nil
end

-- Packed tracks -> KeyframeSequence (also handy for publishing: parent it somewhere and Save to Roblox).
function Anims.build(name: string): KeyframeSequence?
	local data = dataOf(name)
	if not data then
		return nil
	end
	local frames: { [number]: { [string]: CFrame } } = { [data.vfx] = {} }
	for joint, text in data.tracks do
		for _, key in string.split(text, ",") do
			local v: { number } = {}
			for _, s in string.split(key, " ") do
				table.insert(v, tonumber(s) :: number)
			end
			local move = if v[5] then CFrame.new(v[5] / 100, v[6] / 100, v[7] / 100) else CFrame.identity
			frames[v[1]] = frames[v[1]] or {}
			frames[v[1]][joint] = move * CFrame.Angles(math.rad(v[2]), math.rad(v[3]), math.rad(v[4]))
		end
	end
	local clip = Instance.new("KeyframeSequence")
	clip.Name = "Vfx" .. name
	clip.Loop = false
	clip.Priority = Enum.AnimationPriority.Action
	for frame, poses in frames do
		local keyframe = Instance.new("Keyframe")
		keyframe.Time = frame / 60
		local made: { [string]: Pose } = {}
		local function pose(joint: string): Pose
			if made[joint] then
				return made[joint]
			end
			local p = Instance.new("Pose")
			p.Name = joint
			p.EasingStyle = Enum.PoseEasingStyle.Linear
			p.Weight = if poses[joint] then 1 else 0 -- weight 0: only a parent for the poses below it
			p.CFrame = poses[joint] or CFrame.identity
			made[joint] = p
			local parent = (PARENT :: any)[joint]
			if parent then
				pose(parent):AddSubPose(p)
			else
				keyframe:AddPose(p)
			end
			return p
		end
		for joint in poses do
			pose(joint)
		end
		if frame == data.vfx then
			local marker = Instance.new("KeyframeMarker")
			marker.Name = "Vfx"
			marker.Parent = keyframe
		end
		clip:AddKeyframe(keyframe)
	end
	return clip
end

local function idOf(name: string): string?
	if Anims.ids[name] and Anims.ids[name] ~= "" then
		return Anims.ids[name]
	end
	if not cache[name] and RunService:IsStudio() then
		local clip = Anims.build(name)
		if clip then
			cache[name] = AnimationClipProvider:RegisterAnimationClip(clip)
		end
	end
	return cache[name]
end

-- Download the published clips in the background. Call it once at the start of the game, or the first use has to wait.
function Anims.preload()
	task.spawn(function()
		local list: { Instance } = {}
		for _, id in Anims.ids do
			if id ~= "" then
				local animation = Instance.new("Animation")
				animation.AnimationId = id
				table.insert(list, animation)
			end
		end
		pcall(function()
			ContentProvider:PreloadAsync(list)
		end)
	end)
end

type Piece = (class: string, size: Vector3, at: CFrame, color: Color3, material: Enum.Material) -> BasePart

-- Model held in the right hand (this client only). Its +Y points along the hand's -Z, like the animations expect.
local function held(character: Model, name: string, build: (piece: Piece) -> ()): Model?
	local found = character:FindFirstChild("RightHand")
	if not found or not found:IsA("BasePart") then
		return nil
	end
	local hand: BasePart = found
	local model = Instance.new("Model")
	model.Name = name
	local grip = CFrame.new(0, -0.15, 0) * CFrame.Angles(math.rad(-90), 0, 0)
	build(function(class: string, size: Vector3, at: CFrame, color: Color3, material: Enum.Material): BasePart
		local p = Instance.new(class) :: BasePart
		p.Size = size
		p.Color = color
		p.Material = material
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.Massless = true
		p.CFrame = hand.CFrame * grip * at
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = hand
		weld.Part1 = p
		weld.Parent = p
		p.Parent = model
		return p
	end)
	model.Parent = character
	return model
end

-- Closed umbrella: grip in the hand, tip 3.1 studs away (the attachment "Tip" is where IceSlam gathers the frozen drops).
function Anims.umbrella(character: Model, color: Color3?): Model?
	return held(character, "VfxUmbrella", function(piece: Piece)
		local cloth, white, dark = color or Color3.fromRGB(232, 48, 58), Color3.fromRGB(240, 243, 250), Color3.fromRGB(74, 46, 32)
		local plastic = Enum.Material.SmoothPlastic
		piece("Part", Vector3.new(0.12, 3.1, 0.12), CFrame.new(0, 1.35, 0), white, Enum.Material.Metal) -- shaft
		piece("Part", Vector3.new(0.24, 0.85, 0.24), CFrame.new(0, -0.05, 0), dark, plastic) -- handle
		piece("Part", Vector3.new(0.24, 0.2, 0.45), CFrame.new(0, -0.5, 0.12), dark, plastic) -- hook
		piece("Part", Vector3.new(0.6, 0.75, 0.6), CFrame.new(0, 1, 0), cloth, plastic) -- folded cloth, thinner towards the tip
		piece("Part", Vector3.new(0.68, 0.16, 0.68), CFrame.new(0, 1.05, 0), white, plastic) -- strap
		piece("Part", Vector3.new(0.46, 0.7, 0.46), CFrame.new(0, 1.7, 0), cloth, plastic)
		piece("Part", Vector3.new(0.3, 0.6, 0.3), CFrame.new(0, 2.33, 0), cloth, plastic)
		local ferrule = piece("Part", Vector3.new(0.14, 0.46, 0.14), CFrame.new(0, 2.87, 0), white, Enum.Material.Metal)
		local tip = Instance.new("Attachment")
		tip.Name = "Tip"
		tip.CFrame = CFrame.new(0, 0.23, 0)
		tip.Parent = ferrule
	end)
end

-- Simple one-handed sword.
function Anims.sword(character: Model): Model?
	return held(character, "VfxSword", function(piece: Piece)
		local steel, dark, teal = Color3.fromRGB(205, 215, 225), Color3.fromRGB(40, 44, 60), Color3.fromRGB(47, 214, 200)
		piece("Part", Vector3.new(0.18, 0.8, 0.18), CFrame.new(0, 0, 0), dark, Enum.Material.SmoothPlastic) -- grip
		piece("Part", Vector3.new(0.24, 0.16, 0.95), CFrame.new(0, 0.45, 0), dark, Enum.Material.Metal) -- guard
		piece("Part", Vector3.new(0.1, 2.5, 0.36), CFrame.new(0, 1.75, 0), steel, Enum.Material.Metal) -- blade
		piece("Part", Vector3.new(0.12, 2.4, 0.08), CFrame.new(0, 1.7, 0), teal, Enum.Material.Neon) -- glowing line
		piece("WedgePart", Vector3.new(0.1, 0.45, 0.36), CFrame.new(0, 3.22, 0), steel, Enum.Material.Metal) -- tip
	end)
end

-- The prop of an animation. A character that already holds something with a "Tip" (its own umbrella) keeps that one.
function Anims.prop(name: string, character: Model): Model?
	if PROP[name] == "sword" then
		return Anims.sword(character)
	elseif PROP[name] == "umbrella" and not character:FindFirstChild("Tip", true) then
		return Anims.umbrella(character)
	end
	return nil
end

-- Play the animation for `name`; onVfx runs on its effect frame. Without a usable animation (other rig, not published)
-- the effect starts at once, so nothing ever waits for a missing clip.
function Anims.play(name: string, character: Model?, onVfx: () -> ()): AnimationTrack?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	local data = dataOf(name)
	local id = if humanoid and animator and data and humanoid.RigType == Enum.HumanoidRigType.R15 then idOf(name) else nil
	if not (character and animator and id) then
		onVfx()
		return nil
	end
	if running[character] then
		running[character]:Stop(0.05)
	end
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	local track = animator:LoadAnimation(animation)
	track.Priority = Enum.AnimationPriority.Action
	track.Looped = false
	running[character] = track
	local prop: Model? = nil
	track.Stopped:Once(function()
		if prop then
			prop:Destroy()
		end
		if running[character] == track then
			running[character] = nil
		end
	end)
	track.Ended:Once(function() -- after the fade-out, so the pose never pops
		track:Destroy()
	end)
	local function start()
		local loaded = track.Length > 0
		if loaded and data.vfx > 0 then
			track:GetMarkerReachedSignal("Vfx"):Once(onVfx)
		end
		if loaded then
			prop = Anims.prop(name, character)
			track:Play(0.08)
		else -- the clip did not arrive in time: show the effect without it
			running[character] = nil
			track:Destroy()
		end
		if not loaded or data.vfx <= 0 then
			onVfx()
		end
	end
	if track.Length > 0 then
		start()
	else -- still downloading: wait for it, so effect and movement stay in time
		task.spawn(function()
			local t0 = os.clock()
			while track.Length == 0 and os.clock() - t0 < 1.5 do
				task.wait()
			end
			if running[character] == track then
				start()
			else -- replaced or stopped in the meantime
				track:Destroy()
			end
		end)
	end
	return track
end

function Anims.stopAll()
	for _, track in table.clone(running) do
		track:Stop(0.1)
	end
	table.clear(running) -- also cancels clips that are still downloading
end

return Anims
