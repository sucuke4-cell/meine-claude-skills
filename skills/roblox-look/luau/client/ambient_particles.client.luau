--[[
ambient_particles.client.luau  -> a LocalScript in StarterPlayer.StarterPlayerScripts

Air that matches the look: dust, sparkles, embers, snow, fireflies, ash, bubbles, petals,
rain or spores, from the active preset's "particles" block. One emitter box follows the
camera, so the cost stays small on any map size. It follows Lighting's ActiveLook attribute
(set by apply_look.luau in Studio, or by look_director.client.luau in game) and lowers the
rate on phones and low graphics settings.
Optional: a Texture attribute on this script (an rbxassetid) replaces the default mote image.
]]

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local UserInputService = game:GetService("UserInputService")
local module = ReplicatedStorage:WaitForChild("LookPresets", 10)
if not module then
	warn("ambient_particles: ReplicatedStorage.LookPresets is missing.")
	return
end
local presets = require(module :: any)

-- Per-kind motion. Color, rate, size, lifetime and light come from the preset.
local KINDS = {
	dust = { box = Vector3.new(70, 26, 70), offset = 0, dir = Enum.NormalId.Top, speed = NumberRange.new(0.05, 0.3), accel = Vector3.zero, drag = 0.6, rot = 20 },
	sparkles = { box = Vector3.new(50, 20, 50), offset = 0, dir = Enum.NormalId.Top, speed = NumberRange.new(0.2, 0.6), accel = Vector3.new(0, 0.3, 0), drag = 0.3, rot = 60, twinkle = true },
	embers = { box = Vector3.new(60, 12, 60), offset = -6, dir = Enum.NormalId.Top, speed = NumberRange.new(1, 3), accel = Vector3.new(0, 1.5, 0), drag = 0.4, rot = 90, twinkle = true },
	snow = { box = Vector3.new(80, 30, 80), offset = 12, dir = Enum.NormalId.Bottom, speed = NumberRange.new(3, 5), accel = Vector3.zero, drag = 0.5, rot = 40 },
	fireflies = { box = Vector3.new(60, 10, 60), offset = -4, dir = Enum.NormalId.Top, speed = NumberRange.new(0.3, 0.8), accel = Vector3.zero, drag = 1, rot = 0, twinkle = true },
	ash = { box = Vector3.new(70, 26, 70), offset = 6, dir = Enum.NormalId.Bottom, speed = NumberRange.new(0.5, 1.5), accel = Vector3.zero, drag = 0.6, rot = 30 },
	bubbles = { box = Vector3.new(50, 16, 50), offset = -8, dir = Enum.NormalId.Top, speed = NumberRange.new(2, 4), accel = Vector3.new(0, 2, 0), drag = 0.2, rot = 0 },
	petals = { box = Vector3.new(70, 26, 70), offset = 10, dir = Enum.NormalId.Bottom, speed = NumberRange.new(1, 2), accel = Vector3.zero, drag = 0.8, rot = 120 },
	rain = { box = Vector3.new(60, 10, 60), offset = 25, dir = Enum.NormalId.Bottom, speed = NumberRange.new(60, 80), accel = Vector3.zero, drag = 0, rot = 0, streak = true },
	spores = { box = Vector3.new(60, 20, 60), offset = 0, dir = Enum.NormalId.Top, speed = NumberRange.new(0.1, 0.4), accel = Vector3.new(0, 0.15, 0), drag = 0.7, rot = 20, twinkle = true },
}

local holder = Instance.new("Part")
holder.Name = "LookAmbientParticles"
holder.Anchored = true
holder.Transparency = 1
holder.CanCollide = false
holder.CanQuery = false
holder.CanTouch = false
holder.CastShadow = false
local emitter = Instance.new("ParticleEmitter")
emitter.Shape = Enum.ParticleEmitterShape.Box
emitter.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
emitter.LockedToPart = false
emitter.WindAffectsDrag = true
emitter.Enabled = false
emitter.Parent = holder
holder.Parent = workspace

local customTexture = script:GetAttribute("Texture")
if customTexture then
	emitter.Texture = customTexture
end

local function qualityScale()
	local ok, level = pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel
	end)
	if ok and level ~= Enum.SavedQualitySetting.Automatic then
		return if level.Value <= 3 then 0.5 else 1
	end
	-- Automatic (most players): treat touch-only devices as phones.
	if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then
		return 0.6
	end
	return 1
end

local offset = 0
local function configure(name)
	local preset = name and presets[name]
	local p = preset and preset.particles
	local kind = p and KINDS[p.kind]
	if not kind or (p.rate or 0) <= 0 then
		emitter.Enabled = false
		return
	end
	p = {
		rate = p.rate,
		lifetime = p.lifetime or { 4, 8 },
		size = p.size or { 0.04, 0.08 },
		color = p.color or Color3.new(1, 1, 1),
		light_emission = p.light_emission or 0,
		light_influence = p.light_influence or 1,
	}
	holder.Size = kind.box
	offset = kind.offset
	emitter.EmissionDirection = kind.dir
	emitter.Speed = kind.speed
	emitter.Acceleration = kind.accel
	emitter.Drag = kind.drag -- WindAffectsDrag only works with Drag above 0
	emitter.SpreadAngle = Vector2.new(30, 30)
	emitter.RotSpeed = NumberRange.new(-kind.rot, kind.rot)
	emitter.Rate = p.rate * qualityScale()
	emitter.Lifetime = NumberRange.new(p.lifetime[1], p.lifetime[2])
	local lo, hi = p.size[1], p.size[2]
	emitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, lo),
		NumberSequenceKeypoint.new(0.5, hi),
		NumberSequenceKeypoint.new(1, lo),
	})
	if kind.twinkle then
		emitter.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.15, 0.2),
			NumberSequenceKeypoint.new(0.5, 0.7),
			NumberSequenceKeypoint.new(0.75, 0.15),
			NumberSequenceKeypoint.new(1, 1),
		})
	else
		emitter.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.2, 0.45),
			NumberSequenceKeypoint.new(0.8, 0.5),
			NumberSequenceKeypoint.new(1, 1),
		})
	end
	if kind.streak then
		emitter.Orientation = Enum.ParticleOrientation.VelocityParallel
		emitter.Squash = NumberSequence.new(2) -- above 0 stretches along the fall: long thin drops
	else
		emitter.Orientation = Enum.ParticleOrientation.FacingCamera
		emitter.Squash = NumberSequence.new(0)
	end
	emitter.Color = ColorSequence.new(p.color)
	emitter.LightEmission = p.light_emission
	emitter.LightInfluence = p.light_influence
	emitter.Enabled = true
end

configure(Lighting:GetAttribute("ActiveLook"))
Lighting:GetAttributeChangedSignal("ActiveLook"):Connect(function()
	configure(Lighting:GetAttribute("ActiveLook"))
end)

RunService.RenderStepped:Connect(function()
	local camera = workspace.CurrentCamera
	if camera and emitter.Enabled then
		local cf = camera.CFrame
		holder.CFrame = CFrame.new(cf.Position + cf.LookVector * (holder.Size.Z * 0.3) + Vector3.new(0, offset, 0))
	end
end)
