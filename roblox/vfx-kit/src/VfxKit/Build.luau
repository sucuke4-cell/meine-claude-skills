--!strict
-- Build: small helpers that create VFX instances with safe defaults.
-- Every part: Anchored, CanCollide/CanQuery/CanTouch false, CastShadow false, Massless.
-- Textures stay white/greyscale; colour comes from Color sequences (tintable per element/rarity).
local Textures = require(script.Parent.Textures)

local Build = {}

-- NumberSequence from pairs: ns({0, 0}, {0.5, 1}, {1, 0}) or ns(1) for a constant.
function Build.ns(...: any): NumberSequence
	local args = { ... }
	if #args == 1 and typeof(args[1]) == "number" then
		return NumberSequence.new(args[1] :: number)
	end
	local keys = {}
	for _, p in args do
		table.insert(keys, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0))
	end
	return NumberSequence.new(keys)
end

-- ColorSequence from pairs: cs({0, Color3}, {1, Color3}) or cs(Color3).
function Build.cs(...: any): ColorSequence
	local args = { ... }
	if #args == 1 and typeof(args[1]) == "Color3" then
		return ColorSequence.new(args[1] :: Color3)
	end
	local keys = {}
	for _, p in args do
		table.insert(keys, ColorSequenceKeypoint.new(p[1], p[2]))
	end
	return ColorSequence.new(keys)
end

function Build.part(parent: Instance, cf: CFrame, size: Vector3, props: { [string]: any }?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Massless = true
	p.Material = Enum.Material.Neon
	p.Size = size
	p.CFrame = cf
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if props then
		for k, v in props do
			(p :: any)[k] = v
		end
	end
	p.Parent = parent
	return p
end

-- Invisible anchor part (holder for attachments / emitters).
function Build.anchor(parent: Instance, cf: CFrame): Part
	return Build.part(parent, cf, Vector3.one * 0.2, { Transparency = 1, Material = Enum.Material.SmoothPlastic })
end

function Build.attachment(parent: Instance, cf: CFrame?): Attachment
	local a = Instance.new("Attachment")
	a.CFrame = cf or CFrame.identity
	a.Parent = parent
	return a
end

-- ParticleEmitter, disabled by default (use :Emit(n) for bursts or Enabled = true for streams).
-- props.TextureName = a key from Textures (falls back to Roblox's default sparkle if not uploaded).
function Build.emitter(parent: Instance, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightEmission = 1
	e.LightInfluence = 0
	e.Rate = 0
	for k, v in props do
		if k == "TextureName" then
			local id = Textures.get(v)
			if id ~= "" then
				e.Texture = id
			end
		else
			(e :: any)[k] = v
		end
	end
	e.Parent = parent
	return e
end

function Build.beam(parent: Instance, a0: Attachment, a1: Attachment, props: { [string]: any }): Beam
	local b = Instance.new("Beam")
	b.Attachment0 = a0
	b.Attachment1 = a1
	b.LightEmission = 1
	b.LightInfluence = 0
	b.FaceCamera = true
	b.Segments = 10
	for k, v in props do
		if k == "TextureName" then
			local id = Textures.get(v)
			if id ~= "" then
				b.Texture = id
			end
		else
			(b :: any)[k] = v
		end
	end
	b.Parent = parent
	return b
end

function Build.trail(parent: Instance, a0: Attachment, a1: Attachment, props: { [string]: any }): Trail
	local t = Instance.new("Trail")
	t.Attachment0 = a0
	t.Attachment1 = a1
	t.LightEmission = 1
	t.LightInfluence = 0
	t.FaceCamera = true
	for k, v in props do
		if k == "TextureName" then
			local id = Textures.get(v)
			if id ~= "" then
				t.Texture = id
			end
		else
			(t :: any)[k] = v
		end
	end
	t.Parent = parent
	return t
end

-- Flat textured card (Decal on both faces of a thin part): ground symbols, rune circles, shock rings.
function Build.card(parent: Instance, cf: CFrame, size: Vector2, textureName: string, color: Color3, transparency: number?): Part
	local p = Build.part(parent, cf, Vector3.new(size.X, 0.05, size.Y), { Transparency = 1, Material = Enum.Material.SmoothPlastic })
	local id = Textures.get(textureName)
	for _, face in { Enum.NormalId.Top, Enum.NormalId.Bottom } do
		local d = Instance.new("Decal")
		d.Face = face
		d.Color3 = color
		d.Transparency = transparency or 0
		if id ~= "" then
			d.Texture = id
		end
		d.Parent = p
	end
	if id == "" then -- placeholder look until the texture is uploaded: a thin glowing disc
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(0.05, size.X, size.Y)
		p.CFrame = cf * CFrame.Angles(0, 0, math.rad(90))
		p.Material = Enum.Material.Neon
		p.Color = color
		p.Transparency = math.max(transparency or 0, 0.55)
	end
	return p
end

function Build.light(parent: Instance, color: Color3, brightness: number, range: number): PointLight
	local l = Instance.new("PointLight")
	l.Color = color
	l.Brightness = brightness
	l.Range = range
	l.Shadows = false
	l.Parent = parent
	return l
end

return Build
