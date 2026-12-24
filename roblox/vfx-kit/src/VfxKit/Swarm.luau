--!strict
-- Swarm: draw hundreds of small parts every frame without creating or destroying any (one pool, one BulkMoveTo).
-- Immediate mode: every frame say what is visible NOW, as a pure function of the time t. Nothing to clean up between scenes, any moment can
-- be shown directly, and a slow frame never leaves anything hanging in the air.
--   local swarm = Swarm.new(job.model, 600)
--   Runner.every(job, function(j) swarm:bar(cf, size, color, 0) ... swarm:flush() end)
-- Call the same things in the same order: then a slot keeps its size and colour, and only its CFrame changes (cheap).
local Workspace = game:GetService("Workspace")
local Textures = require(script.Parent.Textures)

local Swarm = {}
Swarm.__index = Swarm

type Slot = { part: Part, size: Vector3, color: Color3, tr: number, solid: boolean, shape: Enum.PartType }
type Flat = { holder: Part, front: Attachment, back: Attachment, beam: Beam, name: string }
type Lane = { holder: Part, a: Attachment, b: Attachment, beam: Beam, name: string, tr: number }
type Picture = { holder: Part, gui: SurfaceGui, image: ImageLabel, corner: UICorner, name: string, round: boolean }
type Sprite = { holder: Part, gui: BillboardGui, image: ImageLabel, name: string }
export type Swarm = typeof(setmetatable({} :: {
	parent: Instance,
	limit: number,
	slots: { Slot },
	parts: { BasePart },
	frames: { CFrame },
	used: number,
	last: number,
	sprites: { Sprite },
	spritesUsed: number,
	flats: { Flat },
	flatsUsed: number,
	lanes: { Lane },
	lanesUsed: number,
	pictures: { Picture },
	picturesUsed: number,
	dropped: number, -- how many bars did not fit (0 = limit is big enough)
}, Swarm))

local AWAY = CFrame.new(0, 60000, 0) -- unused slots wait here
local BLOCK = Enum.PartType.Block

function Swarm.new(parent: Instance, limit: number): Swarm
	return setmetatable({
		parent = parent, limit = limit, slots = {}, parts = {}, frames = {}, used = 0, last = 0, sprites = {}, spritesUsed = 0, flats = {}, flatsUsed = 0, lanes = {}, lanesUsed = 0, pictures = {}, picturesUsed = 0, dropped = 0,
	}, Swarm)
end

local function add(self: Swarm): Slot
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Material = Enum.Material.Neon
	p.Size = Vector3.one
	p.CFrame = AWAY
	p.Parent = self.parent
	local slot: Slot = { part = p, size = Vector3.one, color = p.Color, tr = 0, solid = false, shape = BLOCK }
	table.insert(self.slots, slot)
	table.insert(self.parts, p)
	table.insert(self.frames, AWAY)
	return slot
end

-- Make up to n slots before they are needed (a few per frame during a quiet scene), so the first big moment does not stutter.
function Swarm.warm(self: Swarm, n: number)
	for _ = 1, n do
		if #self.slots >= self.limit then
			return
		end
		add(self)
	end
end

-- One piece. solid = lit by the scene (SmoothPlastic), otherwise glowing (Neon).
function Swarm.bar(self: Swarm, cf: CFrame, size: Vector3, color: Color3, tr: number, solid: boolean?, shape: Enum.PartType?)
	if tr >= 0.98 then
		return
	end
	if self.used >= self.limit then
		self.dropped += 1
		return
	end
	self.used += 1
	local n = self.used
	local slot = self.slots[n] or add(self)
	local p = slot.part
	local lit, form = solid == true, shape or BLOCK
	if slot.solid ~= lit then
		slot.solid = lit
		p.Material = if lit then Enum.Material.SmoothPlastic else Enum.Material.Neon
	end
	if slot.shape ~= form then
		slot.shape = form
		p.Shape = form
	end
	if slot.size ~= size then
		slot.size = size
		p.Size = size
	end
	if slot.color ~= color then
		slot.color = color
		p.Color = color
	end
	if slot.tr ~= tr then
		slot.tr = tr
		p.Transparency = tr
	end
	self.frames[n] = cf
end

-- A bar from a to b.
function Swarm.line(self: Swarm, a: Vector3, b: Vector3, width: number, color: Color3, tr: number, shape: Enum.PartType?, height: number?)
	local d = b - a
	local len = d.Magnitude
	if len < 0.01 then
		return
	end
	local mid = a + d / 2
	local up = if math.abs(d.Y) > len * 0.98 then Vector3.xAxis else Vector3.yAxis
	self:bar(CFrame.lookAt(mid, b, up), Vector3.new(width, height or width, len), color, tr, false, shape)
end

-- The 12 edges of a box: turns any block of the map into a glowing drawing of itself.
function Swarm.edges(self: Swarm, cf: CFrame, size: Vector3, width: number, color: Color3, tr: number)
	width = math.min(width, math.min(size.X, size.Y, size.Z) * 0.25)
	local h = size / 2 + Vector3.one * width * 0.3 -- a little outside, so the line never flickers with the wall
	for i = -1, 1, 2 do
		for k = -1, 1, 2 do
			self:bar(cf * CFrame.new(0, h.Y * i, h.Z * k), Vector3.new(size.X + width, width, width), color, tr)
			self:bar(cf * CFrame.new(h.X * i, 0, h.Z * k), Vector3.new(width, size.Y + width, width), color, tr)
			self:bar(cf * CFrame.new(h.X * i, h.Y * k, 0), Vector3.new(width, width, size.Z + width), color, tr)
		end
	end
end

-- Soft picture that always faces the camera (glow behind the hero, star on a point). pull = studs towards the camera.
function Swarm.glow(self: Swarm, at: Vector3, size: number, color: Color3, tr: number, textureName: string?, pull: number?, bright: number?)
	if tr >= 0.98 or size <= 0 then
		return
	end
	self.spritesUsed += 1
	local name = textureName or "glow_soft"
	local s = self.sprites[self.spritesUsed]
	if not s then
		local holder = Instance.new("Part")
		holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.CastShadow = true, false, false, false, false
		holder.Size, holder.Transparency = Vector3.one * 0.1, 1
		local gui = Instance.new("BillboardGui")
		gui.LightInfluence = 0
		gui.MaxDistance = 5000
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Size = UDim2.fromScale(1, 1)
		image.Image = Textures.get(name)
		image.Parent = gui
		gui.Parent = holder
		holder.Parent = self.parent
		s = { holder = holder, gui = gui, image = image, name = name }
		self.sprites[self.spritesUsed] = s
	end
	if s.name ~= name then
		s.name = name
		s.image.Image = Textures.get(name)
	end
	s.gui.Enabled = true
	s.gui.Size = UDim2.fromScale(size, size)
	s.gui.StudsOffset = Vector3.new(0, 0, pull or 0)
	s.gui.Brightness = bright or 1.5
	s.image.ImageColor3 = color
	s.image.ImageTransparency = tr
	s.holder.CFrame = CFrame.new(at)
end

-- Glowing picture with a fixed direction (tilted disc, halo of a hole): it lies in the XY plane of cf, its top points to +Y, +Z is its front.
-- One wide Beam, seen from both sides, not lit by the scene. Turn it with cf * CFrame.Angles(0, 0, a).
function Swarm.flat(self: Swarm, cf: CFrame, size: number, color: Color3, tr: number, textureName: string, bright: number?)
	if tr >= 0.98 or size <= 0.01 then
		return
	end
	self.flatsUsed += 1
	local f = self.flats[self.flatsUsed]
	if not f then
		local holder = Instance.new("Part")
		holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.CastShadow = true, false, false, false, false
		holder.Size, holder.Transparency = Vector3.one * 0.1, 1
		local front, back = Instance.new("Attachment"), Instance.new("Attachment")
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = front, back
		beam.FaceCamera, beam.Segments, beam.LightEmission, beam.LightInfluence = false, 1, 1, 0
		beam.TextureMode, beam.TextureLength, beam.TextureSpeed = Enum.TextureMode.Stretch, 1, 0
		front.Parent, back.Parent, beam.Parent = holder, holder, holder
		holder.Parent = self.parent
		f = { holder = holder, front = front, back = back, beam = beam, name = "" }
		self.flats[self.flatsUsed] = f
	end
	if f.name ~= textureName then
		f.name = textureName
		f.beam.Texture = Textures.get(textureName)
	end
	-- the beam runs from the top edge to the bottom edge, its width lies along X
	f.front.CFrame = CFrame.fromMatrix(Vector3.new(0, size / 2, 0), -Vector3.yAxis, Vector3.xAxis, Vector3.zAxis)
	f.back.CFrame = CFrame.fromMatrix(Vector3.new(0, -size / 2, 0), -Vector3.yAxis, Vector3.xAxis, Vector3.zAxis)
	f.beam.Width0, f.beam.Width1 = size, size
	f.beam.Color = ColorSequence.new(color)
	f.beam.Transparency = NumberSequence.new(math.clamp(tr, 0, 1))
	f.beam.Brightness = bright or 1
	f.beam.Enabled = true
	f.holder.CFrame = cf
end

-- Curved ribbon of light that faces the camera (streams of stars, arcs, shafts of light): starts at a, leaves along a's right (X) by `bendA`,
-- arrives at b coming from b's right by `bendB`. The picture runs from a to b by itself: long = studs per repeat, speed = repeats of 1 stud per second.
-- Both ends fade out. textureName "" = plain.
function Swarm.lane(self: Swarm, a: CFrame, b: CFrame, bendA: number, bendB: number, widthA: number, widthB: number, color: Color3, tr: number, textureName: string, long: number?, speed: number?, bright: number?)
	if tr >= 0.98 then
		return
	end
	self.lanesUsed += 1
	local l = self.lanes[self.lanesUsed]
	if not l then
		local holder = Instance.new("Part")
		holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.CastShadow = true, false, false, false, false
		holder.Size, holder.Transparency = Vector3.one * 0.1, 1
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		local beam = Instance.new("Beam")
		beam.Attachment0, beam.Attachment1 = a0, a1
		beam.FaceCamera, beam.Segments, beam.LightEmission, beam.LightInfluence = true, 14, 1, 0
		beam.TextureMode = Enum.TextureMode.Wrap
		a0.Parent, a1.Parent, beam.Parent = holder, holder, holder
		holder.Parent = self.parent
		l = { holder = holder, a = a0, b = a1, beam = beam, name = "?", tr = -1 }
		self.lanes[self.lanesUsed] = l
	end
	if l.name ~= textureName then
		l.name = textureName
		l.beam.Texture = if textureName == "" then "" else Textures.get(textureName)
	end
	if math.abs(l.tr - tr) > 0.004 then
		l.tr = tr
		l.beam.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.22, tr), NumberSequenceKeypoint.new(0.82, tr), NumberSequenceKeypoint.new(1, 1),
		})
	end
	l.holder.CFrame = a
	l.b.CFrame = a:ToObjectSpace(b)
	l.beam.CurveSize0, l.beam.CurveSize1 = bendA, bendB
	l.beam.Width0, l.beam.Width1 = widthA, widthB
	l.beam.Color = ColorSequence.new(color)
	l.beam.TextureLength, l.beam.TextureSpeed = long or 1, speed or 0
	l.beam.Brightness = bright or 1
	l.beam.Enabled = true
end

-- Picture on an invisible plate, not lit by the scene and not added to what is behind it: it can also be DARK (sky, eyelids, water, a mask around the
-- lens). Lies in the XY plane of cf, top = +Y, seen from +Z only. w, h up to 2048 studs. cell = part of the picture { x, y, w, h } in pixels of 1024;
-- a negative w or h mirrors it. round = cut out as a circle. Several on one place: give each a little more
-- Z than the one under it (see-through things are drawn from far to near).
function Swarm.picture(self: Swarm, cf: CFrame, w: number, h: number, color: Color3, tr: number, textureName: string, bright: number?, cell: { number }?, round: boolean?)
	if tr >= 0.985 or w <= 0.01 or h <= 0.01 then
		return
	end
	self.picturesUsed += 1
	local p = self.pictures[self.picturesUsed]
	if not p then
		local holder = Instance.new("Part")
		holder.Name = "Picture"
		holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.CastShadow = true, false, false, false, false
		holder.Transparency = 1
		local gui = Instance.new("SurfaceGui")
		gui.Face = Enum.NormalId.Back
		gui.LightInfluence = 0
		gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
		gui.CanvasSize = Vector2.new(1024, 1024)
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.Size = UDim2.fromScale(1, 1)
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0, 0)
		corner.Parent = image
		image.Parent = gui
		gui.Parent = holder
		holder.Parent = self.parent
		p = { holder = holder, gui = gui, image = image, corner = corner, name = "", round = false }
		self.pictures[self.picturesUsed] = p
	end
	if p.name ~= textureName then
		p.name = textureName
		p.image.Image = Textures.get(textureName)
	end
	if p.round ~= (round == true) then
		p.round = round == true
		p.corner.CornerRadius = UDim.new(if round then 0.5 else 0, 0)
	end
	local size = Vector3.new(w, h, 0.05)
	if p.holder.Size ~= size then
		p.holder.Size = size
	end
	p.holder.CFrame = cf
	p.gui.Brightness = bright or 1
	p.gui.ZOffset = self.picturesUsed
	p.gui.Enabled = true
	p.image.ImageColor3, p.image.ImageTransparency = color, math.max(tr, 0)
	p.image.ImageRectOffset = if cell then Vector2.new(cell[1], cell[2]) else Vector2.zero
	p.image.ImageRectSize = if cell then Vector2.new(cell[3], cell[4]) else Vector2.zero
end

-- End of the frame: move everything at once, park what was not used.
function Swarm.flush(self: Swarm)
	for i = self.used + 1, self.last do
		self.frames[i] = AWAY
	end
	if #self.parts > 0 then
		Workspace:BulkMoveTo(self.parts, self.frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
	for i = self.spritesUsed + 1, #self.sprites do
		self.sprites[i].gui.Enabled = false
	end
	for i = self.flatsUsed + 1, #self.flats do
		self.flats[i].beam.Enabled = false
	end
	for i = self.lanesUsed + 1, #self.lanes do
		self.lanes[i].beam.Enabled = false
	end
	for i = self.picturesUsed + 1, #self.pictures do
		self.pictures[i].gui.Enabled = false
	end
	self.lanesUsed, self.picturesUsed = 0, 0
	self.last, self.used, self.spritesUsed, self.flatsUsed = self.used, 0, 0, 0
end

return Swarm
