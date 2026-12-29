--!strict
-- Build: small helpers that create VFX instances with safe defaults.
-- Every part: Anchored, CanCollide/CanQuery/CanTouch false, CastShadow false, Massless.
-- Textures stay white/greyscale; colour comes from Color sequences (tintable per element/rarity).
local Textures = require(script.Parent.Textures)

local Build = {}

-- NumberSequence from pairs: ns({0, 0}, {0.5, 1}, {1, 0}) or ns(1) for a constant, or ns(1, 3, 0): plain numbers lie at equal distances.
function Build.ns(...: any): NumberSequence
	local args = { ... }
	if #args == 1 and typeof(args[1]) == "number" then
		return NumberSequence.new(args[1] :: number)
	end
	local keys = {}
	for i, p in args do
		if typeof(p) == "number" then
			table.insert(keys, NumberSequenceKeypoint.new((i - 1) / (#args - 1), p :: number))
		else
			table.insert(keys, NumberSequenceKeypoint.new(p[1], p[2], p[3] or 0))
		end
	end
	return NumberSequence.new(keys)
end

-- ColorSequence from pairs: cs({0, Color3}, {1, Color3}) or cs(Color3), or cs(a, b, c): colours at equal distances.
function Build.cs(...: any): ColorSequence
	local args = { ... }
	if #args == 1 and typeof(args[1]) == "Color3" then
		return ColorSequence.new(args[1] :: Color3)
	end
	local keys = {}
	for i, p in args do
		if typeof(p) == "Color3" then
			table.insert(keys, ColorSequenceKeypoint.new((i - 1) / (#args - 1), p :: Color3))
		else
			table.insert(keys, ColorSequenceKeypoint.new(p[1], p[2]))
		end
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

-- Flat textured card (Decal on both faces of a thin part): ground symbols, rune circles, shock rings, slash cards.
-- The card lies in its local XZ plane (normal = local Y). Until the texture is uploaded it shows a thin glowing disc.
function Build.card(parent: Instance, cf: CFrame, size: Vector2, textureName: string, color: Color3, transparency: number?): Part
	local p = Build.part(parent, cf, Vector3.new(size.X, 0.05, size.Y), { Transparency = 1, Material = Enum.Material.SmoothPlastic })
	local id = Textures.get(textureName)
	if id ~= "" then
		for _, face in { Enum.NormalId.Top, Enum.NormalId.Bottom } do
			local d = Instance.new("Decal")
			d.Face = face
			d.Texture = id
			d.Parent = p
		end
	else
		p:SetAttribute("Placeholder", true)
		p.Shape = Enum.PartType.Cylinder
		p.Material = Enum.Material.Neon
	end
	p:SetAttribute("CardCF", cf)
	Build.cardSet(p, size, color, transparency or 0)
	return p
end

-- Change a card's size, colour and/or transparency (works for real decal cards and placeholders).
function Build.cardSet(card: BasePart, size: Vector2?, color: Color3?, transparency: number?)
	local placeholder = card:GetAttribute("Placeholder") == true
	if size then
		local cf = card:GetAttribute("CardCF")
		local base: CFrame = if typeof(cf) == "CFrame" then cf else card.CFrame
		if placeholder then
			card.Size = Vector3.new(0.05, size.X, size.Y)
			card.CFrame = base * CFrame.Angles(0, 0, math.rad(90))
		else
			card.Size = Vector3.new(size.X, 0.05, size.Y)
			card.CFrame = base
		end
	end
	for _, d in card:GetChildren() do
		if d:IsA("Decal") then
			if color then
				d.Color3 = color
			end
			if transparency then
				d.Transparency = transparency
			end
		end
	end
	if placeholder then
		if color then
			card.Color = color
		end
		if transparency then
			card.Transparency = 0.55 + 0.45 * transparency
		end
	end
end

-- Move a card (keeps its size); use every frame for cards that follow a character.
function Build.cardMove(card: BasePart, cf: CFrame)
	card:SetAttribute("CardCF", cf)
	if card:GetAttribute("Placeholder") == true then
		card.CFrame = cf * CFrame.Angles(0, 0, math.rad(90))
	else
		card.CFrame = cf
	end
end

-- Flat GLOWING textured card (additive, not lit by the scene) with a fixed direction: the top edge of the texture
-- points forward (-Z of `cf`), the card lies in the local XZ plane. Made of one wide Beam, because flat particles
-- (VelocityPerpendicular) choose their own in-plane rotation. Starts hidden; the returned function sets size + fade.
function Build.glowCard(parent: Instance, cf: CFrame, textureName: string, color: Color3, zOffset: number?): (number, number) -> ()
	local holder = Build.anchor(parent, cf)
	local front, back = Build.attachment(holder), Build.attachment(holder)
	local beam = Build.beam(holder, front, back, {
		TextureName = textureName,
		TextureMode = Enum.TextureMode.Stretch,
		TextureLength = 1,
		TextureSpeed = 0,
		FaceCamera = false,
		Segments = 1,
		Color = ColorSequence.new(color),
		ZOffset = zOffset or 0,
		Enabled = false,
	})
	return function(size: number, transparency: number)
		-- beam runs front -> back (+Z), its width lies along X, its normal is Y
		front.CFrame = CFrame.fromMatrix(Vector3.new(0, 0, -size / 2), Vector3.zAxis, Vector3.xAxis, Vector3.yAxis)
		back.CFrame = CFrame.fromMatrix(Vector3.new(0, 0, size / 2), Vector3.zAxis, Vector3.xAxis, Vector3.yAxis)
		beam.Width0 = size
		beam.Width1 = size
		beam.Transparency = NumberSequence.new(math.clamp(transparency, 0, 1))
		beam.Enabled = transparency < 0.99
	end
end

-- Pointed crystal / spike: a four-sided pyramid made of 4 corner wedges, each side in its own shade (light -> dark).
-- `cf` = ground point, +Y = up along the spike. Returns set(width, height, transparency); starts hidden.
function Build.spike(parent: Instance, cf: CFrame, light: Color3, dark: Color3): (number, number, number) -> ()
	local sides: { CornerWedgePart } = {}
	for i = 1, 4 do
		local p = Instance.new("CornerWedgePart")
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Massless = true
		p.Material = Enum.Material.SmoothPlastic
		p.Reflectance = 0.08
		p.Color = light:Lerp(dark, ({ 0, 0.45, 1, 0.65 })[i])
		p.Transparency = 1
		p.Size = Vector3.one * 0.05
		p.CFrame = cf
		p.Parent = parent
		sides[i] = p
	end
	return function(width: number, height: number, transparency: number)
		local half = math.max(0.05, width / 2)
		local h = math.max(0.05, height)
		for i, p in sides do
			p.Size = Vector3.new(half, h, half)
			-- the high corner of a CornerWedgePart is at (+X, -Z): put it on the spike's axis
			p.CFrame = cf * CFrame.Angles(0, math.rad(90 * i), 0) * CFrame.new(-half / 2, h / 2, half / 2)
			p.Transparency = transparency
		end
	end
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
