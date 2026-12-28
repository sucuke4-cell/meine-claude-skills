-- Easel: what one running move shows. Every frame the pieces SAY what is visible now; the easel takes finished parts, beams and lamps from its store,
-- moves all of them in one call and puts away what nobody asked for. So nothing is created in a fight after the first use and nothing is left behind.
-- Particles are the exception: burst() fires once when the clock passes its moment, stream() while it is asked for.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local Shapes = require(script.Parent.Shapes)
local Pictures = require(script.Parent.Pictures)
local Skins = require(script.Parent.Skins)

local Easel = {}
Easel.__index = Easel
Easel.detail = 1 -- 0.5 for weak phones: fewer particles, no lamps
local AWAY = CFrame.new(0, -4000, 0)
local V3 = Vector3.new

local function invisible(p: BasePart)
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Massless = true, false, false, false, false, true
end

function Easel.new(parent: Instance)
	local host = Instance.new("Part")
	invisible(host)
	host.Size, host.Transparency, host.CFrame, host.Name = V3(1, 1, 1), 1, CFrame.identity, "Host"
	host.Parent = parent
	return setmetatable({ parent = parent, host = host, t = 0, before = -1, parts = {}, beams = {}, lamps = {}, dust = {}, fired = {}, moved = {}, frames = {}, usedBeams = 0, usedLamps = 0, usedParts = {} }, Easel)
end
export type Easel = any

function Easel.open(e: Easel, t: number)
	e.before, e.t = e.t, t
	e.usedBeams, e.usedLamps = 0, 0
	for k in e.usedParts do
		e.usedParts[k] = 0
	end
	table.clear(e.moved)
	table.clear(e.frames)
end

function Easel.close(e: Easel)
	for kind, list in e.parts do
		for i = (e.usedParts[kind] or 0) + 1, #list do
			local s = list[i]
			if s.on then
				s.on = false
				table.insert(e.moved, s.part)
				table.insert(e.frames, AWAY)
			end
		end
	end
	for i = e.usedBeams + 1, #e.beams do
		if e.beams[i].on then
			e.beams[i].on = false
			e.beams[i].beam.Enabled = false
		end
	end
	for i = e.usedLamps + 1, #e.lamps do
		e.lamps[i].light.Enabled = false
	end
	for _, d in e.dust do
		if d.live and d.asked ~= e.t then
			d.live = false
			d.emitter.Enabled = false
		end
		if d.flew and e.t - d.flew < d.life then
			Easel.settle(d)
		end
	end
	if #e.moved > 0 then
		Workspace:BulkMoveTo(e.moved, e.frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

-- How clear a big thing must be so that it never hides the own player from his camera: 0 = not in the way .. 0.82 = the look goes right through it.
Easel.eye = nil :: any
function Easel.veil(cf: CFrame, size: Vector3): number
	local eye = Easel.eye
	if not eye or math.max(size.X, size.Y, size.Z) < 3.2 then
		return 0
	end
	local a, b = cf:PointToObjectSpace(eye[1]), cf:PointToObjectSpace(eye[2])
	local near, lens, half = 9, 9, size / 2
	for i = 0, 6 do
		local p = a:Lerp(b, i / 7)
		local d = V3(math.max(0, math.abs(p.X) - half.X), math.max(0, math.abs(p.Y) - half.Y), math.max(0, math.abs(p.Z) - half.Z)).Magnitude
		near = math.min(near, d)
		lens = if i == 0 then d else lens -- how far from the camera itself: a giant's shoe right in front of it fills the picture
	end
	return math.max(0.82 * (1 - math.clamp(near / 2.5, 0, 1)), 0.88 * (1 - math.clamp((lens - 2) / 6, 0, 1)))
end
-- A solid thing. kind = "Block" "Ball" "Cylinder" (lies along X) "Wedge", or "@name" of one of our shapes.
function Easel.part(e: Easel, kind: string, cf: CFrame, size: Vector3, color: Color3, mat: Enum.Material?, tr: number?)
	local see = tr or 0
	if see > 0.985 or size.X < 0.02 and size.Y < 0.02 then
		return
	end
	local list = e.parts[kind]
	if not list then
		if string.byte(kind, 1) == 64 and not Shapes.now(string.sub(kind, 2)) then -- "@name": one of our shapes
			return -- still being built (only right after the start): rather nothing than a grey block
		end
		list = {}
		e.parts[kind] = list
	end
	local n = (e.usedParts[kind] or 0) + 1
	e.usedParts[kind] = n
	local s = list[n]
	if not s then
		local p: any
		local d: any = nil
		if string.byte(kind, 1) == 64 then
			d = Shapes.now(string.sub(kind, 2))
			p = if d.part then d.part:Clone() else Instance.new("Part")
		elseif kind == "Wedge" then
			p = Instance.new("WedgePart")
		else
			p = Instance.new("Part")
			p.Shape = (Enum.PartType :: any)[kind]
		end
		invisible(p)
		p.Name = kind
		p.CastShadow = true
		s = { part = p, info = d, on = false }
		list[n] = s
		p.Parent = e.parent
	end
	local p = s.part
	mat = mat or Enum.Material.SmoothPlastic
	if s.info then
		cf = cf * CFrame.new(s.info.middle * size)
		size = s.info.size * size
	end
	if Easel.eye then
		see = math.max(see, Easel.veil(cf, size))
	end
	size = V3(math.max(size.X, 0.03), math.max(size.Y, 0.03), math.max(size.Z, 0.03))
	if s.size ~= size then
		s.size = size
		p.Size = size
	end
	if s.color ~= color then
		s.color = color
		p.Color = color
	end
	if s.mat ~= mat or s.skinned ~= color and mat == Enum.Material.Metal then
		s.mat, s.skinned = mat, color
		local under, skin = Skins.pick(kind, mat :: Enum.Material, color)
		p.Material, p.MaterialVariant = under, skin
		p.CastShadow = mat ~= Enum.Material.Neon and mat ~= Enum.Material.ForceField
	end
	if s.tr ~= see then
		s.tr = see
		p.Transparency = see
	end
	s.on = true
	table.insert(e.moved, p)
	table.insert(e.frames, cf)
end
-- One of our shapes in its own size times k (number or Vector3).
function Easel.shape(e: Easel, name: string, cf: CFrame, k: any, color: Color3, mat: Enum.Material?, tr: number?)
	e:part("@" .. name, cf, if type(k) == "number" then V3(k, k, k) else k, color, mat, tr)
end

-- The glowing edge of one of our shapes ("name_rim" = the same shape a little thicker, turned inside out). cf and full = middle and size of the part it goes round.
function Easel.rim(e: Easel, name: string, cf: CFrame, full: Vector3, color: Color3, tr: number)
	local own = Shapes.info(name)
	local k = full / own.size
	e:part("@" .. name .. "_rim", cf * CFrame.new(-own.middle * k), k, color, Enum.Material.Neon, tr)

end

local function beam(e: Easel): any
	local n = e.usedBeams + 1
	e.usedBeams = n
	local s = e.beams[n]
	if not s then
		local a, b, m = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		a.Parent, b.Parent = e.host, e.host
		m.Attachment0, m.Attachment1, m.Segments, m.TextureSpeed, m.LightInfluence, m.CurveSize0, m.CurveSize1 = a, b, 1, 0, 0, 0, 0
		m.TextureMode = Enum.TextureMode.Stretch
		m.Parent = e.host
		s = { a = a, b = b, beam = m, on = false }
		e.beams[n] = s
	end
	if not s.on then
		s.on = true
		s.beam.Enabled = true
	end
	return s
end
-- Roblox throws a picture off the graphics card when nobody has drawn it for a while, and the next beam with it is a white plate for one frame
-- (measured in Studio, also for loaded pictures). So a picture that was away for a second is drawn nearly clear for its first two frames. Pictures.warm keeps them all on the card, this is the second net.
Easel.frame = 0 -- counted by look(), once per picture, no matter how many kits draw (MoveKit, AuraKit)
local looked = -1
function Easel.look(veil: boolean) -- veil: big things between the camera and the own player become see-through
	local now = os.clock()
	if now - looked > 0.003 or now < looked then
		looked = now
		Easel.frame += 1
	end
	local me = Players.LocalPlayer
	local head, cam = me and me.Character and me.Character:FindFirstChild("Head"), Workspace.CurrentCamera
	Easel.eye = if veil and head and cam and (cam.CFrame.Position - head.Position).Magnitude < 60 then { cam.CFrame.Position, head.Position } else nil
end
local seen: { [string]: { last: number, since: number } } = {}
local function ready(pic: string): boolean
	local f = Easel.frame
	local r = seen[pic]
	if not r or f - r.last > 60 then
		r = { last = f, since = f }
		seen[pic] = r
	end
	r.last = f
	return f - r.since >= 2 and not Pictures.busy
end
local function dress(s: any, pic: string, color: Color3, t0: number, t1: number, o: any)
	if not ready(pic) then
		t0, t1 = 0.98, 0.98
	end
	local m, key = s.beam, pic .. string.format("%.2f %.2f %.2f %.2f %.2f %.2f", color.R, color.G, color.B, t0, t1, o and o.bright or 1)
	if s.key ~= key then
		s.key = key
		m.Texture = Pictures.get(pic)
		m.Color = ColorSequence.new(color)
		m.Transparency = NumberSequence.new(math.clamp(t0, 0, 1), math.clamp(t1, 0, 1))
		m.Brightness = o and o.bright or 1
	end
	m.LightEmission = o and o.glow or 1
	m.ZOffset = o and o.z or 0
end
-- A flat picture. It lies in the X/Z plane of cf (left edge of the picture towards -Z, top edge towards -X). size = width, o.long = length, o.glow 0 covers, 1 adds light.
function Easel.flat(e: Easel, pic: string, cf: CFrame, size: number, color: Color3, tr: number, o: any?)
	if tr > 0.985 or size < 0.05 or Pictures.get(pic) == "" then
		return -- a beam without a picture would be a solid plate on the floor
	end
	local s, long = beam(e), o and o.long or size
	-- A beam lays the top edge of its picture at Attachment0, the bottom edge at Attachment1 and the left edge at +Y (measured in Studio)
	s.a.CFrame = CFrame.fromMatrix(cf * V3(-size / 2, 0, 0), cf.XVector, -cf.ZVector, cf.YVector)
	s.b.CFrame = CFrame.fromMatrix(cf * V3(size / 2, 0, 0), cf.XVector, -cf.ZVector, cf.YVector)
	s.beam.FaceCamera = false
	s.beam.Width0, s.beam.Width1 = long, long
	s.beam.TextureLength = 1
	dress(s, pic, color, tr, tr, o)
end
-- A band is made of several beams and every beam shows the whole picture: longer lines use pictures that run on without a seam.
local LONG = { glow_soft = "band_soft", spark_streak = "band_core", energy_noise = "band_fire" }
local function more(u: Vector3, v: Vector3, w: number): number -- half the width times the tangent of half the angle
	local a, b = u.Magnitude, v.Magnitude
	if a < 0.01 or b < 0.01 then
		return 0
	end
	return math.min(w / 2 * u:Cross(v).Magnitude / math.max(0.2, a * b + u:Dot(v)), 0.2 * math.min(a, b)) + 0.01
end
-- A picture along a line of points (top edge of the picture = first point, so pictures for lines stand upright: tools/pictures.py). width and tr: number or function(k 0..1). o.up = the band lies flat with this side up, else it turns to the camera.
function Easel.band(e: Easel, pic: string, pts: { Vector3 }, width: any, color: Color3, tr: any, o: any?)
	local n = #pts
	pic = if n > 2 then LONG[pic] or pic else pic
	if Pictures.get(pic) == "" then
		return
	end
	local wide = if type(width) == "function" then width else function()
		return width
	end
	local see = if type(tr) == "function" then tr else function()
		return tr
	end
	for i = 1, n - 1 do
		local p, q = pts[i], pts[i + 1]
		local d = q - p
		local k0, k1 = (i - 1) / (n - 1), i / (n - 1)
		local t0, t1 = see(k0), see(k1)
		if Easel.eye then -- a broad line right in front of the camera would be a white sheet
			local near = 0.8 * (1 - math.clamp((((p + q) / 2 - Easel.eye[1]).Magnitude - 2) / 9, 0, 1)) * math.clamp(wide((k0 + k1) / 2) - 0.4, 0, 1)
			t0, t1 = 1 - (1 - t0) * (1 - near), 1 - (1 - t1) * (1 - near)
		end
		if d.Magnitude > 0.02 and (t0 < 0.985 or t1 < 0.985) then
			local s = beam(e)
			local x = d.Unit
			local up = o and o.up or (if math.abs(x.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis)
			local y = up:Cross(x).Unit
			-- in a bend each piece is just so much longer that no gap opens outside; on a straight line they only touch, or every seam would show as a bright bar
			local a = more(if i > 1 then p - pts[i - 1] else d, d, wide(k0))
			local b = more(d, if i < n - 1 then pts[i + 2] - q else d, wide(k1))
			s.a.CFrame = CFrame.fromMatrix(p - x * a, x, y, x:Cross(y))
			s.b.CFrame = CFrame.fromMatrix(q + x * b, x, y, x:Cross(y))
			s.beam.FaceCamera = not (o and o.up)
			s.beam.Width0, s.beam.Width1 = wide(k0), wide(k1)
			s.beam.TextureLength = 1
			dress(s, pic, color, t0, t1, o)
		end
	end
end
function Easel.lamp(e: Easel, pos: Vector3, color: Color3, bright: number, range: number)
	if bright <= 0.02 or Easel.detail < 0.6 then
		return
	end
	local n = e.usedLamps + 1
	if n > 5 then
		return -- lamps add up to a white sheet: one budget for the whole move
	end
	e.usedLamps = n
	local s = e.lamps[n]
	if not s then
		local a, l = Instance.new("Attachment"), Instance.new("PointLight")
		l.Brightness, l.Shadows = 0, false
		a.Parent = e.host
		l.Parent = a
		s = { at = a, light = l }
		e.lamps[n] = s
	end
	s.at.CFrame = CFrame.new(pos)
	-- Roblox lamps burn out fast (a 5 near a pale floor is a white sheet): the wishes 0..8 of the pieces are pressed into 0..2
	s.light.Enabled, s.light.Color, s.light.Brightness, s.light.Range = true, color, 2 * (1 - math.exp(-bright / 3)), math.min(range, 60)
end

-- Gives an emitter its look. Names of our pictures become ids, films get their grid, dust takes the light of the place (LightInfluence).
function Easel.dress(m: any, props: any)
	-- Dust, smoke and foam take the light of the place (grey at night, golden beside a fire); whatever burns or shines keeps its own
	local soft = (props.LightEmission or 0) <= 0.12 and (string.find(props.Texture, "smoke") or string.find(props.Texture, "billow"))
	m.LightInfluence = 0
	if soft and props.Color and (props.Brightness or 1) < 1.3 then
		local hot = 0
		for _, q in props.Color.Keypoints do
			hot = math.max(hot, math.max(q.Value.R, q.Value.G, q.Value.B) - math.min(q.Value.R, q.Value.G, q.Value.B))
		end
		m.LightInfluence = if hot < 0.5 then 0.6 else 0
	end
	-- Roblox lays the LEFT side of a picture along the flight, our pictures point UP (seen in Studio, 28.12.2026: sparks flew sideways, flames foot first)
	m.Rotation = NumberRange.new(if props.Orientation == Enum.ParticleOrientation.VelocityParallel then -90 else 0)
	for k, v in props do
		if k == "Texture" then
			m.Texture = Pictures.get(v)
			if string.find(v, "_4x4") and Pictures.own(v) then
				m.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
				m.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
			elseif string.find(v, "_8x8") and Pictures.own(v) then -- the simulated ones (Aura)
				m.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid8x8
				m.FlipbookMode = props.FlipbookMode or Enum.ParticleFlipbookMode.OneShot
			end
		elseif k ~= "FlipbookMode" then
			m[k] = v
		end
	end
end
function Easel.emitter(props: any): any -- a new emitter that is still off
	local m = Instance.new("ParticleEmitter")
	m.Enabled, m.Rate = false, 0
	Easel.dress(m, props)
	return m
end
local function dust(e: Easel, key: string, props: any): any
	local d = e.dust[key]
	if not d then
		local box = Instance.new("Part")
		invisible(box)
		box.Transparency, box.Name = 1, "Dust"
		local m = Easel.emitter(props)
		m.Parent = box
		box.Parent = e.parent
		d = { box = box, emitter = m, live = false, props = props }
		e.dust[key] = d
	end
	return d
end
-- A cloud or a flash that fills the picture of the own camera: 1 = far enough away .. 0.25 = right in front of it.
function Easel.clear(pos: Vector3, props: any): number
	local eye = Easel.eye
	if not eye or typeof(props.Size) ~= "NumberSequence" then
		return 1
	end
	local big = 0
	for _, q in props.Size.Keypoints do
		big = math.max(big, q.Value)
	end
	if big < 4 then
		return 1
	end
	return math.clamp(1.45 - 0.9 * big / math.max((pos - eye[1]).Magnitude, 1), 0.25, 1)
end
-- Such a cloud becomes see-through, and the player finds himself in it.
local function see(d: any, props: any, thin: number)
	if thin == 1 and not d.thin then
		return
	end
	d.thin = thin
	local way = if typeof(props.Transparency) == "NumberSequence" then props.Transparency.Keypoints else { { Time = 0, Value = 0 }, { Time = 1, Value = 0 } }
	local list = {}
	for i, q in way do
		list[i] = NumberSequenceKeypoint.new(q.Time, 1 - (1 - q.Value) * thin ^ 1.25)
	end
	d.emitter.Transparency = NumberSequence.new(list)
end
-- The camera flies on while a cloud hangs in the air (a jump lands right behind it): measured, a new Transparency
-- also counts for particles that are already flying. So every cloud follows the camera until it is gone, softly.
function Easel.settle(d: any)
	local now = d.thin or 1
	local goal = Easel.clear(d.box.Position, d.props)
	if math.abs(goal - now) > 0.04 then
		see(d, d.props, now + math.clamp(goal - now, -0.5, 0.12)) -- clear at once, back softly
	end
end
-- Fires n particles once, at the moment `at` of the move's clock. The box says where they start.
function Easel.burst(e: Easel, key: string, at: number, n: number, cf: CFrame, size: Vector3?, props: any)
	if e.t < at or e.fired[key] then
		return
	end
	e.fired[key] = true
	if e.t - at > 0.35 then
		return -- joined late: this moment is over
	end
	local thin = Easel.clear(cf.Position, props)
	local d = dust(e, key, props)
	see(d, props, thin)
	d.flew, d.life = e.t, d.emitter.Lifetime.Max
	d.box.Size, d.box.CFrame = size or V3(0.1, 0.1, 0.1), cf
	d.emitter:Emit(math.max(1, math.floor(n * (0.4 + 0.6 * thin) * Easel.detail + 0.5)))
end
-- Particles for as long as it is asked for (every frame).
function Easel.stream(e: Easel, key: string, rate: number, cf: CFrame, size: Vector3?, props: any)
	local d = dust(e, key, props)
	d.asked = e.t
	d.box.Size, d.box.CFrame = size or V3(0.1, 0.1, 0.1), cf
	local thin = Easel.clear(cf.Position, d.props)
	if thin ~= (d.thin or 1) and math.abs(thin - (d.thin or 1)) > 0.08 then
		see(d, d.props, thin)
	end
	d.emitter.Rate = rate * Easel.detail
	if not d.live then
		d.live = true
		d.emitter.Enabled = true
	end
end
function Easel.longest(e: Easel): number -- how long the last particles may still fly
	local far = 0
	for _, d in e.dust do
		far = math.max(far, d.emitter.Lifetime.Max)
	end
	return far
end
return Easel
