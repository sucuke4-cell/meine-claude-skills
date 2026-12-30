--!strict
-- Marvels: four effects in which the user himself becomes the effect (movement: MarvelMoves.luau).
--   mirror = one hand draws a mirror out of the floor. Whoever runs into it meets his own picture: it stops, winds up again and comes through the glass
--   swarm  = the user falls apart into ravens. The flock dives through the target three times and lets him out again, fist first
--   tide   = a wave is pulled up behind the target's back and breaks over him: back, wall, falling lip, white water that runs out and drains
--   shade  = the shadow of the user gets up. It is three times as big and does everything he does, a blink later
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: 9 studs in front).
-- ctx.character and ctx.targetCharacter (R15 or R6) are only READ: their limbs are copied for the giant and for the picture in the mirror.
-- Only `swarm` touches the user: he is invisible for others between VANISH and BACK (LocalTransparencyModifier, given back in every case).
-- What the game does itself: play the movement, move both people, damage. The times to do it at are in Marvels.TIMES.
local Workspace = game:GetService("Workspace")
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local FLAT, UPRIGHT, ALONG = Enum.ParticleOrientation.VelocityPerpendicular, Enum.ParticleOrientation.FacingCameraWorldUp, Enum.ParticleOrientation.VelocityParallel
local seg, smooth, shoot, plane, fling = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.shoot, Wonders.tools.plane, Wonders.tools.fling

local Marvels = {}
Marvels.LIFE = { mirror = 4.3, swarm = 4.6, tide = 4.7, shade = 4.5 }
-- moments for the game: when somebody is hit, when the user is gone, when the target is thrown
Marvels.TIMES = {
	mirror = { stop = 1.00, hit = 1.64, breaks = 2.52 },
	swarm = { vanish = 0.62, hits = { 1.22, 1.62, 2.02 }, back = 2.35, hit = 2.72 },
	tide = { hit = 1.24, crash = 1.42, ashore = 2.45 },
	shade = { stands = 0.95, hold = 1.45, slam = 2.63 },
}

type Frame = (number, number, number) -> Vector3 -- ahead, up, to the right (studs, counted from the feet of the user)
type Limb = { name: string, size: Vector3, at: () -> CFrame }
type Stage = { k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random, me: { Limb }, foe: { Limb }, ctx: any }

------------------------------------------------------------------------------------------------ tools
-- One flat or bent strip with free ends. Each end has a middle, a way the strip leaves it and a full width vector: two strips that share
-- these vectors share an edge, so walls of water, wings and splinters (four free corners) can be put together out of beams.
type Strip = (Vector3, Vector3, Vector3, Vector3, Vector3, Vector3, number, number, Color3, NumberSequence | number) -> ()
local function strip(home: BasePart, name: string, emission: number, z: number, more: { [string]: any }?): (Strip, Beam)
	local a, b = Build.attachment(home), Build.attachment(home)
	local props: { [string]: any } = { TextureName = name, TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 1, LightEmission = emission, ZOffset = z, Enabled = false }
	if more then
		for key, value in more do
			props[key] = value
		end
	end
	local beam = Build.beam(home, a, b, props)
	local function frame(p: Vector3, way: Vector3, wide: Vector3): CFrame
		local y = wide.Unit
		local x = way - y * way:Dot(y)
		if x.Magnitude < 1e-4 then
			x = y:Cross(if math.abs(y.Y) > 0.9 then Vector3.xAxis else UP)
		end
		x = x.Unit
		return CFrame.fromMatrix(p, x, y, x:Cross(y))
	end
	return function(p0, x0, w0, p1, x1, w1, c0, c1, color, transparency)
		local clear = type(transparency) == "number" and transparency >= 0.985
		beam.Enabled = not clear and w0.Magnitude > 0.004 and w1.Magnitude > 0.004 and (p1 - p0).Magnitude > 0.02
		if beam.Enabled then
			local o = home.CFrame.Position -- homes never turn, so a move is enough
			a.CFrame, b.CFrame = frame(p0 - o, x0, w0), frame(p1 - o, x1, w1)
			beam.Width0, beam.Width1 = w0.Magnitude, w1.Magnitude
			beam.CurveSize0, beam.CurveSize1 = c0, c1
			beam.Color = ColorSequence.new(color)
			beam.Transparency = if type(transparency) == "number" then NumberSequence.new(math.clamp(transparency, 0, 1)) else transparency
		end
	end, beam
end

-- a soft streak that follows a way: way(u) with u 0 = newest, 1 = oldest
local function streak(job: Job, home: BasePart, name: string, emission: number, parts: number): ((number) -> Vector3, number, Color3, number) -> ()
	local pieces = {}
	for i = 1, parts do
		local a, b = Build.attachment(home), Build.attachment(home)
		pieces[i] = { a = a, b = b, beam = Build.beam(home, a, b, { TextureName = name, TextureMode = Enum.TextureMode.Stretch, TextureLength = parts, TextureSpeed = 0, FaceCamera = true, Segments = 8, LightEmission = emission, Enabled = false }) }
	end
	return function(way: (number) -> Vector3, wide: number, color: Color3, clear: number)
		local o = home.CFrame.Position
		for i, s in pieces do
			local u0, u1 = (i - 1) / parts, i / parts
			local p0, p1 = way(u0), way(u1)
			local d0, d1 = (way(u0 + 0.02) - way(math.max(0, u0 - 0.02))) / (0.02 + math.min(0.02, u0)), (way(u1 + 0.02) - way(u1 - 0.02)) / 0.04
			local on = clear < 0.98 and (p1 - p0).Magnitude > 0.03 and d0.Magnitude > 0.05 and d1.Magnitude > 0.05
			s.beam.Enabled = on
			if on then
				local function frame(p: Vector3, d: Vector3): CFrame
					local x = d.Unit
					local z = x:Cross(if math.abs(x.Y) > 0.9 then Vector3.xAxis else UP).Unit
					return CFrame.fromMatrix(p - o, x, z:Cross(x), z)
				end
				s.a.CFrame, s.b.CFrame = frame(p0, d0), frame(p1, d1)
				s.beam.CurveSize0, s.beam.CurveSize1 = d0.Magnitude / parts / 3, d1.Magnitude / parts / 3
				s.beam.Width0, s.beam.Width1 = wide * (1 - u0 * 0.85), wide * (1 - u1 * 0.85)
				s.beam.Color = ColorSequence.new(color)
				s.beam.Transparency = Build.ns(math.min(1, clear + (1 - clear) * u0), math.min(1, clear + (1 - clear) * u1))
			end
		end
	end
end

-- a smooth way through points { time, ahead, up, right } (Catmull-Rom with real times: fast where the points lie far apart)
local function through(at: Frame, keys: { { number } }): (number) -> Vector3
	local points: { Vector3 } = {}
	for i, key in keys do
		points[i] = at(key[2], key[3], key[4])
	end
	local function speed(i: number): Vector3
		local a, b = math.max(1, i - 1), math.min(#keys, i + 1)
		return (points[b] - points[a]) / math.max(1e-3, keys[b][1] - keys[a][1])
	end
	return function(t: number): Vector3
		if t <= keys[1][1] then
			return points[1]
		end
		for i = 2, #keys do
			if t < keys[i][1] then
				local h = keys[i][1] - keys[i - 1][1]
				local u = (t - keys[i - 1][1]) / h
				local u2, u3 = u * u, u * u * u
				return points[i - 1] * (2 * u3 - 3 * u2 + 1) + speed(i - 1) * (h * (u3 - 2 * u2 + u)) + points[i] * (3 * u2 - 2 * u3) + speed(i) * (h * (u3 - u2))
			end
		end
		return points[#keys]
	end
end

local STANDING = { -- a plain standing figure for everybody without a character: name, middle, size
	{ "LowerTorso", 0, 2.55, 1.5, 0.8, 0.9 }, { "UpperTorso", 0, 3.6, 1.7, 1.4, 0.95 }, { "Head", 0, 4.95, 1.2, 1.2, 1.15 },
	{ "RightUpperArm", 1.15, 3.75, 0.66, 1, 0.7 }, { "RightLowerArm", 1.2, 2.85, 0.6, 0.95, 0.64 }, { "RightHand", 1.2, 2.2, 0.5, 0.46, 0.56 },
	{ "LeftUpperArm", -1.15, 3.75, 0.66, 1, 0.7 }, { "LeftLowerArm", -1.2, 2.85, 0.6, 0.95, 0.64 }, { "LeftHand", -1.2, 2.2, 0.5, 0.46, 0.56 },
	{ "RightUpperLeg", 0.42, 1.85, 0.74, 1.02, 0.8 }, { "RightLowerLeg", 0.42, 0.95, 0.7, 1.05, 0.76 }, { "RightFoot", 0.42, 0.2, 0.72, 0.4, 1.14 },
	{ "LeftUpperLeg", -0.42, 1.85, 0.74, 1.02, 0.8 }, { "LeftLowerLeg", -0.42, 0.95, 0.7, 1.05, 0.76 }, { "LeftFoot", -0.42, 0.2, 0.72, 0.4, 1.14 },
}
local function limbs(character: Model?, feet: CFrame, k: number): { Limb }
	local out: { Limb } = {}
	if character then
		for _, p in character:GetChildren() do
			if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 1 then
				local part: BasePart = p
				table.insert(out, { name = part.Name, size = part.Size, at = function(): CFrame
					return part.CFrame
				end })
			end
		end
	end
	if #out < 6 then
		out = {}
		for _, s in STANDING do
			local cf = feet * CFrame.new(v3(s[2] :: number, s[3] :: number, 0) * k)
			table.insert(out, { name = s[1] :: string, size = v3(s[4] :: number, s[5] :: number, s[6] :: number) * k, at = function(): CFrame
				return cf
			end })
		end
	end
	return out
end
local function other(name: string): string -- right <-> left
	if string.sub(name, 1, 5) == "Right" then
		return "Left" .. string.sub(name, 6)
	elseif string.sub(name, 1, 4) == "Left" then
		return "Right" .. string.sub(name, 5)
	end
	return name
end

local function burst(job: Job, home: Instance, at: number, n: number, name: string, props: { [string]: any })
	props.TextureName = name
	shoot(job, Build.emitter(home, props), at, n)
end
local function star(job: Job, p: Vector3, at: number, size: number, color: Color3, turn: number)
	burst(job, Build.anchor(job.model, CFrame.new(p)), at, 1, "flip_starburst_4x4", { Name = "Star", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Rotation = NumberRange.new(turn), Color = Build.cs(color), LightEmission = 0.95, Size = Build.ns(size * 0.9, size), Transparency = Build.ns(0, 0.4), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 1.6 })
end
local function ring(job: Job, p: Vector3, at: number, name: string, a: number, b: number, life: number, color: Color3, emission: number, clear: number)
	burst(job, Build.anchor(job.model, CFrame.new(p)), at, 1, name, { Name = "Ring", Lifetime = NumberRange.new(life), Speed = NumberRange.new(0.01), Orientation = FLAT, Color = Build.cs(color), LightEmission = emission, Size = Build.ns({ 0, a / 2 }, { 0.35, a / 2 + (b - a) * 0.36 }, { 1, b / 2 }), Transparency = Build.ns({ 0, clear }, { 0.4, clear + 0.1 }, { 1, 1 }) })
end

Marvels.tools = { strip = strip, streak = streak, burst = burst, star = star, ring = ring, limbs = limbs, through = through } -- also used by Cuts.luau, Bolts.luau and Veils.luau

------------------------------------------------------------------------------------------------ mirror
-- The picture in the glass. A ViewportFrame lies on the pane; its camera stands where the viewer stands and looks at right angles at the pane, so the
-- pane is a plain cut-out of its picture. Behind the pane stand mirrored copies of the limbs. (Studio has to show how sharp and how fast this is.)
local function reflection(job: Job, pane: BasePart, wide: number, tall: number, set: (Instance) -> ())
	local gui = Instance.new("SurfaceGui")
	gui.Name = "Picture"
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 60
	gui.LightInfluence = 0
	gui.ClipsDescendants = true
	gui.Parent = pane
	local view = Instance.new("ViewportFrame")
	view.BackgroundColor3 = rgb(96, 122, 152)
	view.BackgroundTransparency = 0
	view.BorderSizePixel = 0
	view.Ambient = rgb(176, 190, 214)
	view.LightColor = rgb(226, 236, 255)
	view.ImageColor3 = rgb(214, 230, 250)
	view.Parent = gui
	local eye = Instance.new("Camera")
	eye.Parent = view
	view.CurrentCamera = eye
	set(view)
	return function(tallNow: number)
		local cam = Workspace.CurrentCamera
		if not cam then
			return
		end
		-- the pane looks along -Z of its CFrame. In its own axes the viewer is at (x, y, -far)
		local own = pane.CFrame:PointToObjectSpace(cam.CFrame.Position)
		local far = math.max(0.4, -own.Z)
		local reach = math.max(math.abs(own.X) + wide / 2, math.abs(own.Y) + tall / 2)
		reach = math.min(reach, far * 5.6) -- a camera can open to 160 degrees at most
		eye.FieldOfView = math.deg(2 * math.atan(reach / far))
		local spot = pane.CFrame * CFrame.new(own.X, own.Y, -far)
		eye.CFrame = CFrame.lookAt(spot.Position, spot.Position - pane.CFrame.LookVector, pane.CFrame.UpVector)
		local px = 60
		-- seen from the front the right edge of a Front face lies at -X of the part
		view.Size = UDim2.fromOffset(reach * 2 * px, reach * 2 * px)
		view.Position = UDim2.fromOffset((wide / 2 - own.X - reach) * px, (tall / 2 - own.Y - reach) * px)
		view.Visible = tallNow > 0.2 and own.Z < 0
	end
end

local function mirror(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local HIT, BACK, BREAKS = Marvels.TIMES.mirror.stop, Marvels.TIMES.mirror.hit, Marvels.TIMES.mirror.breaks
	local WIDE, TALL = 6.6 * k, 8 * k
	local ice = rgb(206, 230, 255)
	local foot = at(2.6, 0, 0)
	local plate = foot:Dot(dir) -- the plane of the glass
	local home = Build.anchor(job.model, CFrame.new(foot))
	local function on(z: number, y: number, out: number): Vector3 -- a point of the glass, `out` = in front of it (towards the target)
		return foot + side * z + UP * y + dir * out
	end
	local function high(t: number): number
		return TALL * (Motion.outCubic(seg(t, 0.04, 0.42)) + 0.05 * math.sin(math.pi * seg(t, 0.34, 0.56)))
	end
	-- 1. liquid silver: a pool, a wall that is pulled up, its edge hangs and drips
	local puddle, rim = plane(job, "disc_glow", 0, 0.01), plane(job, "ring_wave", 0.5, 0.03)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local open, gone = Motion.outCubic(seg(t, -0.05, 0.22)), smooth(seg(t, 0.5, 1.0))
		local base = CFrame.fromMatrix(foot + UP * 0.05 * k, side, UP, -dir)
		puddle(base, 11.5 * k * open, 4.6 * k * open, rgb(120, 146, 178), 0.12 + 0.88 * gone)
		rim(base * CFrame.new(0, 0.01, 0), 12 * k * open, 5 * k * open, ice, 0.15 + 0.85 * gone)
		return t > 1.05
	end)
	local drops = Build.anchor(job.model, CFrame.new(foot))
	drops.Size = v3(math.abs(side.X) * WIDE + 0.3, 0.2, math.abs(side.Z) * WIDE + 0.3)
	local drop = Build.emitter(drops, { Name = "Silver", TextureName = "drop_long", Orientation = ALONG, Rotation = NumberRange.new(-90), Lifetime = NumberRange.new(0.3, 0.6), Speed = NumberRange.new(2 * k, 8 * k), SpreadAngle = Vector2.new(24, 24), Acceleration = Vector3.new(0, -34 * k, 0), Color = Build.cs(rgb(220, 236, 255)), LightEmission = 0.35, Size = Build.ns(0.28 * k, 0.12 * k), Transparency = Build.ns(0, 0.2) })
	local lip = strip(home, "silver_lip", 0.12, 0.6)
	local sheen = strip(home, "mirror_sheen", 0.10, 0.1)
	local pane = Build.part(job.model, CFrame.lookAt(foot, foot + dir), v3(WIDE, 0.2, 0.06), { Name = "Pane", Material = Enum.Material.SmoothPlastic, Color = Color3.fromRGB(112, 136, 164), Reflectance = 0.25, Transparency = 1 })
	pane:SetAttribute("Film", true) -- the film draws its own picture here
	-- a thin frame of silver: without it the eye takes a good mirror for a hole in the air
	local frames: { Part } = {}
	for i = 1, 3 do
		frames[i] = Build.part(job.model, CFrame.new(foot), v3(0.1, 0.1, 0.1), { Name = "Edge", Material = Enum.Material.Metal, Color = Color3.fromRGB(214, 226, 244), Reflectance = 0.35, Transparency = 1 })
	end
	local gleam: { Strip } = {}
	for i = 1, 3 do
		gleam[i] = (strip(home, "soft_band", 0.9, 0.7))
	end
	local function edges(h: number, seen: boolean)
		local w = WIDE / 2 + 0.06 * k
		for i, f in frames do
			f.Transparency = if seen then 0 else 1
			local m = ({ -1, 1, 0 })[i]
			f.Size = if m == 0 then v3(WIDE + 0.4 * k, 0.2 * k, 0.22 * k) else v3(0.2 * k, h, 0.22 * k)
			f.CFrame = CFrame.fromMatrix(if m == 0 then on(0, h, 0) else on(m * w, h / 2, 0), side, UP, -dir)
			local g = gleam[i]
			local a, b = if m == 0 then on(-w, h, 0.14 * k) else on(m * w, 0, 0.14 * k), if m == 0 then on(w, h, 0.14 * k) else on(m * w, h, 0.14 * k)
			local wide = (if m == 0 then UP else side) * 0.5 * k
			g(a, b - a, wide, b, b - a, wide, 0, 0, ice, if seen then 0.45 else 1)
		end
	end
	-- copies of the limbs behind the glass, right and left changed
	local copies: { { part: Part, of: Limb } } = {}
	local look = reflection(job, pane, WIDE, TALL, function(view: Instance)
		for _, who in { s.foe, s.me } do
			local tone: Color3 = if who == s.foe then rgb(150, 164, 186) else rgb(112, 126, 156)
			for _, limb in who do
				local p = Build.part(view, limb.at(), limb.size, { Name = limb.name, Material = Enum.Material.SmoothPlastic, Color = tone })
				table.insert(copies, { part = p, of = limb })
			end
		end
	end)
	local function mirrored(cf: CFrame): CFrame
		local function flip(v: Vector3): Vector3
			return v - dir * (2 * v:Dot(dir))
		end
		-- a block looks the same when its own X is turned round, so the mirrored axes stay a proper turn
		return CFrame.fromMatrix(cf.Position + dir * 2 * (plate - cf.Position:Dot(dir)), -flip(cf.XVector), flip(cf.YVector), flip(cf.ZVector))
	end
	-- 2. what the target did is written down: his picture will do it again
	local past: { { t: number, at: { CFrame } } } = {}
	local function was(t: number, i: number): CFrame
		for n = 2, #past do
			if past[n].t >= t then
				local a, b = past[n - 1], past[n]
				return a.at[i]:Lerp(b.at[i], math.clamp((t - a.t) / math.max(1e-3, b.t - a.t), 0, 1))
			end
		end
		return past[#past].at[i]
	end
	local function film(t: number): number -- the picture stays in the blow, runs backwards, holds its breath, strikes again
		if t < 1.16 then
			return math.min(t, HIT)
		elseif t < 1.46 then
			return HIT + (0.70 - HIT) * smooth(seg(t, 1.16, 1.46))
		elseif t < 1.54 then
			return 0.70
		end
		return 0.70 + (HIT - 0.70) * smooth(seg(t, 1.54, BACK))
	end
	-- 3. it comes through as a man of silver
	local double = Instance.new("Model")
	double.Name = "Double"
	double:SetAttribute("Film", true)
	double.Parent = job.model
	local body: { Part } = {}
	for i, limb in s.foe do
		body[i] = Build.part(double, limb.at(), limb.size, { Name = other(limb.name), Material = Enum.Material.Glass, Color = Color3.fromRGB(196, 218, 240), Reflectance = 0.45, Transparency = 1 })
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t <= HIT + 0.001 or #past == 0 then
			local now: { CFrame } = {}
			for i, limb in s.foe do
				now[i] = limb.at()
			end
			table.insert(past, { t = t, at = now })
		end
		local h = math.min(high(t), TALL * 1.05)
		local there2 = t < BACK
		if there2 then
			pane.Transparency = if h > 0.3 then 0.05 else 1
			pane.Size = v3(WIDE, math.max(0.1, h), 0.06)
			pane.CFrame = CFrame.lookAt(foot + UP * h / 2, foot + UP * h / 2 + dir)
			look(h)
			edges(h, h > 0.3)
			sheen(on(0, h, 0.06 * k), -UP, side * WIDE, on(0, 0, 0.06 * k), -UP, side * WIDE, 0, 0, WHITE, if h > 0.3 then 0 else 1)
			local wet = 1 - smooth(seg(t, 0.40, 0.62))
			lip(on(0, h + 1.05 * k * wet, 0.12 * k), -UP, side * WIDE * 1.03, on(0, h - 1.6 * k * wet, 0.12 * k), -UP, side * WIDE * 1.03, 0, 0, WHITE, 1 - wet)
			if t > 0.06 and t < 0.5 then
				drops.CFrame = CFrame.new(foot + UP * h)
				drop:Emit(if phone then 1 else 2)
			end
			for i, c in copies do
				c.part.CFrame = mirrored(if i <= #s.foe and t > HIT then was(film(t), i) else c.of.at())
			end
		elseif pane.Transparency < 1 then
			pane.Transparency = 1
			look(0)
			edges(0.1, false)
			sheen(foot, UP, side, foot, UP, side, 0, 0, WHITE, 1)
		end
		local out = smooth(seg(t, 1.50, BACK))
		local seen = t >= 1.58 and t < BREAKS
		for i, p in body do
			p.Transparency = if seen then 0.12 else 1
			if seen then
				p.CFrame = mirrored(was(film(t), i)) + dir * 4.4 * k * out + UP * 0.35 * k * math.sin(math.pi * out)
			end
		end
		return t > BREAKS + 0.05
	end)
	-- 4. the glass breaks as glass does: first cracks that run straight out of the point, then the round ones between them, then slowly the small ones
	local z0, y0 = 0.1 * k, 4.6 * k
	local RAYS, RINGS = if phone then 9 else 15, if phone then { 0, 0.16, 0.5, 1 } else { 0, 0.09, 0.24, 0.48, 0.74, 1 }
	local angles: { number } = {}
	for _, c in { { 1, 1 }, { -1, 1 }, { -1, -1 }, { 1, -1 } } do -- the corners of the pane get a crack each, so the net needs no cutting
		table.insert(angles, math.atan2((if c[2] > 0 then TALL else 0) - y0, c[1] * WIDE / 2 - z0) % (2 * math.pi))
	end
	for i = 5, RAYS do
		local best, room = 0, 0 -- the next crack goes into the widest gap
		table.sort(angles)
		for n, a in angles do
			local gap = (angles[n % #angles + 1] - a) % (2 * math.pi)
			if gap > room then
				best, room = a + gap * rng:NextNumber(0.36, 0.64), gap
			end
		end
		table.insert(angles, best % (2 * math.pi))
	end
	table.sort(angles)
	local net: { { Vector3 } } = {}
	for i, a in angles do
		local c, n = math.cos(a), math.sin(a)
		local far = math.min(if c > 0 then (WIDE / 2 - z0) / c elseif c < 0 then (-WIDE / 2 - z0) / c else math.huge, if n > 0 then (TALL - y0) / n elseif n < 0 then -y0 / n else math.huge)
		net[i] = {}
		for r, f in RINGS do
			local g = if f == 0 or f == 1 then f else f * rng:NextNumber(0.82, 1.18)
			net[i][r] = v3(z0 + c * far * g, y0 + n * far * g, 0) -- z, y on the pane
		end
		-- the crack itself: a bright line that shoots out
		local line = strip(home, "spark_streak", 0.9, 0.5)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < HIT then
				return false
			end
			local p = net[i][1]:Lerp(net[i][#RINGS], Motion.outCubic(seg(t, HIT, HIT + 0.07)))
			local o, e = on(net[i][1].X, net[i][1].Y, 0.10 * k), on(p.X, p.Y, 0.10 * k)
			local d = e - o
			local wide = (0.24 - 0.08 * smooth(seg(t, HIT + 0.06, HIT + 0.3))) * k
			line(o, d, d.Unit:Cross(dir) * wide, e, d, d.Unit:Cross(dir) * wide * 0.5, 0, 0, WHITE, if t < BACK then 0.05 else 1)
			return t > BACK
		end)
	end
	for i = 1, #angles do
		local n = i % #angles + 1
		for r = 1, #RINGS - 1 do
			local c = { net[i][r], net[n][r], net[n][r + 1], net[i][r + 1] }
			local mid = (c[1] + c[2] + c[3] + c[4]) / 4
			local far = (mid - v3(z0, y0, 0)).Magnitude / k
			local shown = HIT + 0.05 + 0.028 * far + (if r >= #RINGS - 1 then rng:NextNumber(0.05, 0.45) else rng:NextNumber(0, 0.05))
			local set = strip(home, "mirror_shard", 0.08, 0.3)
			if not phone or r % 2 == 1 then -- the round crack behind this piece
				local arc = strip(home, "spark_streak", 0.9, 0.5)
				Runner.every(job, function(j: Job): boolean?
					local t = j.t
					if t < shown then
						return false
					end
					local o = on(c[4].X, c[4].Y, 0.10 * k)
					local e = o:Lerp(on(c[3].X, c[3].Y, 0.10 * k), smooth(seg(t, shown, shown + 0.05)))
					local d = e - o
					if d.Magnitude > 0.05 then
						local wide = d.Unit:Cross(dir) * 0.16 * k
						arc(o, d, wide, e, d, wide, 0, 0, WHITE, if t < BACK and r < #RINGS - 1 then 0.12 else 1)
					end
					return t > BACK
				end)
			end
			local lean = v3(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), 0) * 0.055 -- every piece sits a little crooked, so its picture jumps
			local speed = dir * rng:NextNumber(7, 19) * k * (1.25 - 0.09 * far) + side * (mid.X - z0) * rng:NextNumber(1.2, 2.6) + UP * ((mid.Y - y0) * rng:NextNumber(0.8, 1.8) + rng:NextNumber(0.5, 6) * k)
			local axis = v3(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)).Unit
			local spin = rng:NextNumber(5, 15) * (if rng:NextNumber() > 0.5 then 1 else -1)
			local G = 46 * k
			local ground = there.Y + rng:NextNumber(0.05, 0.12) * k
			local start = on(mid.X, mid.Y, 0.04 * k)
			local fall = (speed.Y + math.sqrt(speed.Y ^ 2 + 2 * G * math.max(0, start.Y - ground))) / G
			local lay = CFrame.fromMatrix(Vector3.zero, side, -dir, UP) * CFrame.Angles(0, rng:NextNumber(0, 6), 0) -- flat on the floor
			local gone = rng:NextNumber(2.7, 3.5)
			Runner.every(job, function(j: Job): boolean?
				local t = j.t
				if t < shown then
					return false
				end
				local u = t - BACK
				local turn: CFrame
				local p: Vector3
				if u < 0 then
					local give = smooth(seg(t, shown, shown + 0.10))
					local wake = 1 + 1.6 * smooth(seg(t, 1.50, BACK)) -- the pane bulges before it bursts
					turn = CFrame.fromAxisAngle(UP, lean.X * give * wake) * CFrame.fromAxisAngle(side, lean.Y * give * wake)
					p = start + dir * 0.55 * k * smooth(seg(t, 1.50, BACK)) * math.exp(-(far / 2.4) ^ 2)
				else
					local x = math.min(u, fall)
					local free = CFrame.fromAxisAngle(axis, spin * x) * CFrame.fromAxisAngle(UP, lean.X)
					local down = smooth(seg(u, fall - 0.07, fall + 0.05))
					turn = if down > 0 then free:Lerp(lay, down) else free
					p = start + speed * v3(1, 0, 1) * (x + (if u > fall then 0.10 * (1 - math.exp(-7 * (u - fall))) else 0))
					p = v3(p.X, if u > fall then ground + 0.5 * k * math.max(0, math.sin(math.pi * seg(u, fall, fall + 0.16))) else start.Y + speed.Y * u - G / 2 * u * u, p.Z)
				end
				local shrink = 1 - smooth(seg(t, gone + 0.35, gone + 0.75))
				local function corner(q: Vector3): Vector3
					return p + turn:VectorToWorldSpace(side * (q.X - mid.X) + UP * (q.Y - mid.Y)) * shrink
				end
				local a, b, e, f = corner(c[1]), corner(c[2]), corner(c[3]), corner(c[4])
				local wa, wb = a - b, f - e
				if wa.Magnitude < 0.02 then
					wa = wb.Unit * 0.02
				end
				set((a + b) / 2, e - b, wa, (e + f) / 2, e - b, wb, 0, 0, WHITE, smooth(seg(t, gone, gone + 0.7)))
				return t > gone + 0.75
			end)
		end
	end
	-- 5. the blow against the glass, the blow out of the glass
	local spot = on(z0, y0, 0.3 * k)
	star(job, spot, HIT - 0.01, 2.6 * k, ice, 20)
	local spray = Build.anchor(job.model, CFrame.lookAt(spot, spot + dir))
	burst(job, spray, HIT, if phone then 8 else 20, "shard", { Name = "Chips", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.3, 0.7), Speed = NumberRange.new(5 * k, 15 * k), SpreadAngle = Vector2.new(60, 60), Acceleration = v3(0, -40 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-400, 400), Color = Build.cs(WHITE, ice), LightEmission = 0.5, Size = Build.ns(0.16 * k, 0.07 * k), Transparency = Build.ns(0, 0.3) })
	Screen.kick(job, HIT, 0.55, 0.28, spot, 60 * k)
	burst(job, spray, BACK, if phone then 22 else 64, "shard", { Name = "Splinters", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.45, 1.0), Speed = NumberRange.new(9 * k, 34 * k), SpreadAngle = Vector2.new(46, 46), Drag = 1.4, Acceleration = v3(0, -36 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-500, 500), Color = Build.cs(WHITE, ice), LightEmission = 0.45, Size = Build.ns(0.30 * k, 0.10 * k), Transparency = Build.ns({ 0, 0 }, { 0.75, 0.1 }, { 1, 1 }) })
	burst(job, spray, BACK, if phone then 5 else 12, "flip_mist_4x4", { Name = "GlassDust", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(4 * k, 15 * k), SpreadAngle = Vector2.new(50, 50), Drag = 3, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(214, 232, 255)), LightEmission = 0.4, Size = Build.ns(0.8 * k, 2.4 * k), Transparency = Build.ns(0.55, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	local chest = there * v3(1, 0, 1) + UP * (there.Y + 3.7 * k) - dir * 1.4 * k
	star(job, chest, BACK, 6.4 * k, WHITE, 0)
	star(job, chest, BACK + 0.03, 4.4 * k, rgb(150, 206, 255), 40)
	for i = 0, 1 do
		burst(job, Build.anchor(job.model, CFrame.lookAt(chest, chest + dir) * CFrame.Angles(-math.pi / 2, 0, 0)), BACK + 0.02 + 0.05 * i, 1, "ring_wind", { Name = "Push", Lifetime = NumberRange.new(0.34 + 0.08 * i), Speed = NumberRange.new(9 * k), Orientation = FLAT, Color = Build.cs(ice), LightEmission = 0.7, Size = Build.ns(0.5 * k, (3.4 + 1.2 * i) * k), Transparency = Build.ns(0.05, 1) })
	end
	local lamp = Build.light(Build.anchor(job.model, CFrame.new(on(0, 4 * k, 2 * k))), ice, 0, 18 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		lamp.Brightness = 0.7 * smooth(seg(t, 0.1, 0.4)) * (1 - seg(t, 1.6, 1.7)) + (if t > HIT then 1.4 * math.exp(-9 * (t - HIT)) else 0) + (if t > BACK then 3 * math.exp(-7 * (t - BACK)) else 0)
		return t > 2.6
	end)
	Screen.kick(job, BACK, 1.15, 0.45, chest, 60 * k)
	Screen.pulse(job, BACK, 0.22, rgb(226, 240, 255), 0.02, 0.14, -0.35)
	ring(job, there + UP * 0.12 * k, BACK + 0.06, "dust_ring", 2 * k, 13 * k, 0.6, rgb(206, 216, 230), 0.1, 0.35)
	-- 6. the silver man has done his work: cracks run over him, then he is only splinters
	for i, limb in s.foe do
		local size = limb.size
		if not phone or i % 2 == 1 or i <= 3 then
			Runner.at(job, BREAKS, function()
				local cf = body[i].CFrame
				for n = 1, if phone then 1 else 3 do
					local piece = Instance.new("WedgePart")
					piece.Anchored, piece.CanCollide, piece.CanQuery, piece.CanTouch, piece.CastShadow, piece.Massless = true, false, false, false, false, true
					piece.Material = Enum.Material.Glass
					piece.Reflectance = 0.4
					piece.Color = if n == 2 then rgb(232, 244, 255) else rgb(164, 194, 226)
					piece.Size = v3(size.X * 0.36, size.Y * rng:NextNumber(0.3, 0.5), size.Z * 0.4)
					piece.CFrame = cf
					piece.Parent = job.model
					local from = (cf * CFrame.new(0, size.Y * (n - 2) * 0.3, 0)).Position
					fling(job, BREAKS, piece, from, (dir * rng:NextNumber(-3, 5) + side * rng:NextNumber(-5, 5) + UP * rng:NextNumber(0, 8)) * k, there.Y + 0.1 * k, v3(rng:NextNumber(-9, 9), rng:NextNumber(-9, 9), rng:NextNumber(-9, 9)), rng:NextNumber(0.95, 1.5))
				end
				local host = Build.anchor(job.model, cf)
				host.Size = size
				Build.emitter(host, { Name = "Fall", TextureName = "shard", Lifetime = NumberRange.new(0.4, 0.9), Speed = NumberRange.new(1 * k, 6 * k), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -34 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-400, 400), Color = Build.cs(WHITE, ice), LightEmission = 0.5, Size = Build.ns(0.22 * k, 0.08 * k), Transparency = Build.ns(0, 0.4) }):Emit(if phone then 2 else 6)
			end)
		end
	end
	local heart = Build.anchor(job.model, CFrame.new(there + UP * 3.2 * k))
	Runner.at(job, BREAKS - 0.24, function()
		for i, limb in s.foe do
			if limb.name == "UpperTorso" or limb.name == "Torso" then
				heart.CFrame = CFrame.new(body[i].CFrame.Position)
			end
		end
	end)
	burst(job, heart, BREAKS - 0.2, 1, "crack_web", { Name = "Cracks", Lifetime = NumberRange.new(0.24), Speed = NumberRange.new(0), Color = Build.cs(WHITE), LightEmission = 0.9, Size = Build.ns(0.4 * k, 1.9 * k, 2.1 * k), Transparency = Build.ns(0, 0.1), ZOffset = 1.4 })
	burst(job, heart, BREAKS, 1, "glint_star4", { Name = "Glint", Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Color = Build.cs(ice), LightEmission = 1, Size = Build.ns(1.8 * k, 0.2 * k), Transparency = Build.ns(0), ZOffset = 2 })
	burst(job, heart, BREAKS, if phone then 3 else 7, "flip_mist_4x4", { Name = "Dust", Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(1 * k, 4 * k), SpreadAngle = Vector2.new(180, 180), Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(214, 232, 255)), LightEmission = 0.4, Size = Build.ns(0.7 * k, 1.9 * k), Transparency = Build.ns(0.6, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
end

------------------------------------------------------------------------------------------------ ravens
-- one bird: a body out of two crossed pictures and two bent wings. set(place, looks along -Z, length, arm, hand, folded, transparency). arm and hand = angle of the wing at the shoulder and of its outer half
type Bird = (CFrame, number, number, number, number, number) -> ()
local function raven(home: BasePart, small: boolean): Bird
	local top = strip(home, "raven_top", 0, 0, { LightInfluence = 0.5 })
	local flank: Strip? = if small then nil else (strip(home, "raven_side", 0, 0.02, { LightInfluence = 0.5 }))
	local wings = { (strip(home, "raven_wing", 0, 0.03, { LightInfluence = 0.5, Segments = 6 })), (strip(home, "raven_wing", 0, 0.03, { LightInfluence = 0.5, Segments = 6 })) }
	return function(cf: CFrame, long: number, arm: number, hand: number, folded: number, clear: number)
		local p, x, y, z = cf.Position, cf.XVector, cf.YVector, cf.ZVector
		local half = long / 2
		local color = WHITE
		top(p - z * half, z, -x * long, p + z * half, z, -x * long, 0, 0, color, clear)
		if flank then
			flank(p + y * half, -y, -z * long, p - y * half, -y, -z * long, 0, 0, color, clear)
		end
		for i, m in { 1, -1 } do
			local span, chord = long * 1.02 * (1 - 0.35 * folded), long * (0.86 - 0.30 * folded)
			local back = z * (0.25 + 1.5 * folded)
			local d0 = (x * m * math.cos(arm) + y * math.sin(arm) + back * 0.5).Unit
			local d1 = (x * m * math.cos(arm + hand) + y * math.sin(arm + hand) + back).Unit
			local a = p + x * m * long * 0.06 + y * long * 0.05 + z * long * 0.02
			local b = a + (d0 + d1) * span / 2
			local w0, w1 = -(z - d0 * z:Dot(d0)).Unit * chord, -(z - d1 * z:Dot(d1)).Unit * chord
			wings[i](a, d0, w0, b, d1, w1, span * 0.34, span * 0.34, color, clear)
		end
	end
end

local function swarm(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local T = Marvels.TIMES.swarm
	local HITS, BACK, DOWN = T.hits, T.back, T.hit
	local ink, dusk, violet = rgb(18, 20, 34), rgb(66, 74, 118), rgb(150, 120, 255)
	local far = (there - at(0, 0, 0)):Dot(dir) / k
	local heart = there + UP * 3.2 * k
	local land = at(6, 0, 0)
	local home = Build.anchor(job.model, CFrame.new(at(4.5, 4, 0)))
	-- the way of the flock: up in a turn, through the target from three sides, up again, straight down
	local way = through(at, { { 0.10, 0.2, 2.6, 0 }, { 0.42, -0.8, 5.2, 1.6 }, { 0.66, 0.4, 8.2, -1.6 }, { 0.90, 4.2, 8.8, -2.2 }, { 1.06, far - 3.4, 5.8, -1.0 }, { HITS[1], far, 3.1, 0 }, { 1.36, far + 3.6, 3.6, 1.2 }, { 1.48, far + 2.6, 5.8, 3.6 }, { HITS[2], far, 3.3, 0.3 }, { 1.76, far - 3.4, 3.2, -2.2 }, { 1.88, far - 2.6, 6.2, -3.2 }, { HITS[3], far + 0.1, 3.4, 0 }, { 2.16, far + 1.6, 7.0, 2.2 }, { 2.34, 7.4, 11.2, 0.8 }, { 2.50, 6.2, 9.2, 0 }, { DOWN, 6, 1.2, 0 } })
	local function tight(t: number): number -- a wide cloud in the turns, a spear when it dives
		local w = 1.0
		for _, h in HITS do
			w -= 0.70 * math.exp(-((t - h) / 0.085) ^ 2)
		end
		return w * (1 - 0.45 * smooth(seg(t, 2.3, 2.6)))
	end
	local COUNT = if phone then 17 else 30
	local perch = COUNT -- the last one sits down on his shoulder
	local shoulder: Limb = s.me[1]
	for _, limb in s.me do
		if limb.name == "UpperTorso" or limb.name == "Torso" then
			shoulder = limb
		end
	end
	local feathers = Build.anchor(job.model, CFrame.new(at(0, 3, 0)))
	local feather = Build.emitter(feathers, { Name = "Feather", TextureName = "raven_feather", Lifetime = NumberRange.new(0.9, 1.9), Speed = NumberRange.new(2 * k, 9 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3.2, Acceleration = Vector3.new(0, -4.5 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-170, 170), Color = Build.cs(WHITE), LightEmission = 0, LightInfluence = 0.4, Size = Build.ns(0.42 * k, 0.36 * k), Transparency = Build.ns({ 0, 0 }, { 0.75, 0 }, { 1, 1 }) })
	local cloud = Build.emitter(feathers, { Name = "Ink", TextureName = "smoke_curl_a", Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(1 * k, 4 * k), SpreadAngle = Vector2.new(180, 180), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60), Color = Build.cs(ink), LightEmission = 0, Size = Build.ns(0.6 * k, 1.5 * k), Transparency = Build.ns(0.15, 0.6), FlipbookLayout = GRID, FlipbookMode = ONCE })
	for i = 1, COUNT do
		local set = raven(home, phone and i % 2 == 0)
		local limb = s.me[(i * 7) % #s.me + 1]
		local born = 0.24 + 0.40 * (i / COUNT) + rng:NextNumber(-0.03, 0.03)
		local lag = 0.03 + 0.24 * ((i * 0.618) % 1)
		local around, rise = rng:NextNumber(0, 6.28), rng:NextNumber(-0.7, 0.9)
		local wide = 1.0 + 2.7 * ((i * 0.381) % 1)
		local long = rng:NextNumber(1.15, 1.6) * k
		local beat = rng:NextNumber(5.2, 7.4) -- every bird has its own beat
		local phase = rng:NextNumber(0, 6.28)
		local from: Vector3 = way(born)
		local out = false
		local exit = rng:NextNumber(0, 6.28) + i
		local fast = rng:NextNumber(9, 15)
		local ends = rng:NextNumber(3.55, 4.05)
		local layer, climb = rng:NextNumber(0.2, 4.6), rng:NextNumber(0.55, 1.5)
		local function place(t: number): Vector3
			if t < DOWN then
				local tt = math.min(DOWN, t - lag * (1 - 0.6 * smooth(seg(t, 2.4, DOWN))))
				local open = tight(tt) * wide * k
				local a = around + tt * 5.5
				local p = way(tt) + (dir * math.cos(a) + side * math.sin(a)) * open + UP * (rise + 0.35 * math.sin(tt * 7 + phase)) * open * 0.8
				if p.Y < there.Y + 0.7 * k then
					p = v3(p.X, there.Y + 0.7 * k, p.Z)
				end
				return from:Lerp(p, smooth(seg(t, born, born + 0.26)))
			end
			-- it hits the floor, they burst apart and climb
			local u = t - DOWN
			local open = (1.0 + fast * (1 - math.exp(-1.7 * u)) * 0.85) * k
			local a = exit + 0.9 * u
			return land + v3(math.cos(a), 0, math.sin(a)) * open + UP * (1.0 + layer * (1 - math.exp(-5 * u)) + 5.0 * u * u * climb) * k
		end
		local sit = if i ~= perch then nil else through(at, { { DOWN - 0.05, 6, 1.4, 0 }, { 2.96, 8.8, 5.6, 2.4 }, { 3.24, 9.4, 8.2, -0.6 }, { 3.48, 7.4, 7.2, -1.2 }, { 3.72, 6.0, 5.9, -0.8 } })
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < born then
				return false
			end
			if not out then
				out = true
				from = limb.at().Position
				feathers.CFrame = CFrame.new(from)
				feather:Emit(if phone then 1 else 2)
				if i % 2 == 0 and from.Y > there.Y + 1.7 * k then
					cloud:Emit(1)
				end
			end
			local size = long * smooth(seg(t, born, born + 0.14))
			if sit and t > DOWN then
				local down = smooth(seg(t, 3.60, 3.78))
				local cf = shoulder.at()
				local seat = (cf * CFrame.new(shoulder.size.X * 0.52, shoulder.size.Y / 2 + 0.52 * k, 0)).Position
				local p = sit(t):Lerp(seat, down)
				local v = sit(t + 0.02) - sit(t - 0.02)
				local ahead = if v.Magnitude > 0.01 and down < 0.9 then v.Unit else dir
				ahead = (ahead * (1 - down) + (dir * 0.8 + side * 0.35 + UP * 0.35) * down).Unit
				local flap = math.sin(t * 6.2 * 6.28) * (1 - down) + math.sin(t * 30) * 0.35 * math.max(0, 1 - math.abs(t - 3.86) / 0.12)
				set(CFrame.lookAt(p, p + ahead), size * 1.12, 0.5 + 0.7 * flap - 1.9 * smooth(seg(t, 3.74, 3.96)), 0.3 * flap, smooth(seg(t, 3.74, 3.94)), smooth(seg(t, 4.35, 4.55)))
				return false
			end
			if t > ends + 0.3 then
				set(home.CFrame, 0, 0, 0, 0, 1)
				feathers.CFrame = CFrame.new(place(t))
				feather:Emit(1)
				return true
			end
			local p, q, o = place(t), place(t + 0.03), place(t - 0.03)
			local v = (q - o) / 0.06
			local bend = (q + o - p * 2) / 0.0009
			local ahead = if v.Magnitude > 0.1 then v.Unit else dir
			-- it leans into the turn like everything that flies
			local up = (UP * 60 + bend - ahead * bend:Dot(ahead)).Unit
			local dive = smooth(seg(-ahead.Y, 0.25, 0.75))
			local glide = math.max(dive, smooth(seg(math.sin(t * 2.3 + phase), 0.55, 0.85)) * 0.8)
			local w = t * beat * 6.28 + phase
			local f = 1 - glide
			set(CFrame.lookAt(p, p + ahead, up), size, 0.12 + 0.72 * math.cos(w) * f - 0.10 * dive, 0.10 + 0.70 * math.cos(w - 1.15) * f, 0.62 * dive + 0.24 * math.max(0, math.sin(w)) * f, smooth(seg(t, ends, ends + 0.3)))
			return false
		end)
	end
	-- birds far behind: pictures only
	local sky = Build.anchor(job.model, CFrame.new(at(3, 7, 0)))
	sky.Size = v3(8, 4, 8) * k
	burst(job, sky, 0.62, if phone then 5 else 10, "raven_fly", { Name = "Far", Lifetime = NumberRange.new(0.7, 1.1), Speed = NumberRange.new(5 * k, 9 * k), SpreadAngle = Vector2.new(50, 50), Color = Build.cs(rgb(150, 156, 190)), LightEmission = 0, Size = Build.ns(0.55 * k, 0.4 * k), Transparency = Build.ns({ 0, 1 }, { 0.15, 0.1 }, { 0.75, 0.1 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE })
	-- the flock drags dark streaks behind it
	for i = 1, if phone then 1 else 3 do
		local draw = streak(job, home, "soft_band", 0, 4)
		local a0 = i * 2.1
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local clear = 1 - 0.8 * smooth(seg(t, 0.5, 0.75)) * (1 - smooth(seg(t, DOWN - 0.02, DOWN + 0.16)))
			draw(function(u: number): Vector3
				local x = math.min(t, DOWN) - 0.02 * i - u * 0.24
				local a = a0 + x * 5.5
				return way(x) + (dir * math.cos(a) + side * math.sin(a) + UP * 0.6 * math.sin(a * 1.3)) * 0.9 * k * tight(x)
			end, (2.4 - 0.4 * i) * k, if i == 2 then violet:Lerp(dusk, 0.5) else ink, clear)
			return t > DOWN + 0.2
		end)
	end
	-- the user is not there any more. What is not in the character's own model is not touched
	local character: Model? = s.ctx.character
	if character then
		local parts: { BasePart } = {}
		for _, p in character:GetDescendants() do
			if p:IsA("BasePart") then
				table.insert(parts, p)
			end
		end
		local function show(v: number)
			for _, p in parts do
				p.LocalTransparencyModifier = v
			end
		end
		Runner.onCleanup(job, function()
			show(0)
		end)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			show(if t < T.vanish then smooth(seg(t, 0.40, T.vanish)) elseif t < BACK then 1 else 1 - smooth(seg(t, BACK, BACK + 0.12)))
			return t > BACK + 0.2
		end)
	end
	-- three times through the target
	for i, h in HITS do
		local from = at(({ -4, 4, -4 })[i] + far, 5, ({ -1, 3, -3 })[i])
		local d = (heart - from).Unit
		local p = heart + v3(0, ({ 0, 0.5, -0.2 })[i] * k, 0)
		star(job, p, h, ({ 3.4, 3.8, 4.6 })[i] * k, rgb(226, 220, 255), 35 * i)
		local cut = plane(job, "slash_crescent", 0.55, 1.2)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t - h
			if t < -0.02 then
				return false
			end
			local u = seg(t, -0.02, 0.24)
			local n = d:Cross(if i % 2 == 0 then side else UP).Unit
			cut(CFrame.fromMatrix(p + d * (2.6 * u - 0.6) * k, d, n:Cross(d) * -1 * (if i == 2 then -1 else 1), d:Cross(n:Cross(d) * -1 * (if i == 2 then -1 else 1))), (3.6 + 2.2 * u) * k, (3.8 + 2.4 * u) * k, violet:Lerp(WHITE, 0.35 * (1 - u)), 0.05 + 0.95 * smooth(seg(u, 0.3, 1)))
			return u >= 1
		end)
		Runner.at(job, h, function()
			feathers.CFrame = CFrame.new(p)
			feather:Emit(if phone then 7 else 11)
			cloud:Emit(if phone then 1 else 3)
		end)
		Screen.kick(job, h, 0.22 + 0.08 * i, 0.2, p, 60 * k)
	end
	-- 3. he falls out of the flock
	ring(job, land + UP * 0.1 * k, DOWN, "ring_wind", 1.5 * k, 19 * k, 0.5, rgb(200, 196, 255), 0.6, 0.05)
	ring(job, land + UP * 0.14 * k, DOWN + 0.03, "dust_ring", 2 * k, 17 * k, 0.7, rgb(170, 168, 190), 0.05, 0.25)
	local crack = plane(job, "crack_floor", 0, 0.02)
	local glowing = plane(job, "crack_web", 0.8, 0.03)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < DOWN then
			return false
		end
		local open, gone = Motion.outCubic(seg(t, DOWN, DOWN + 0.12)), smooth(seg(t, 3.9, 4.5))
		local base = CFrame.new(land + UP * 0.05 * k) * CFrame.Angles(0, 0.7, 0)
		crack(base, 8 * k * open, 8 * k * open, WHITE, gone)
		glowing(base * CFrame.new(0, 0.01, 0), 7 * k * open, 7 * k * open, violet, 0.1 + 0.9 * smooth(seg(t, DOWN + 0.05, DOWN + 0.7)))
		return gone >= 1
	end)
	star(job, land + UP * 0.9 * k, DOWN - 0.01, 7 * k, WHITE, 10)
	local burstAt = Build.anchor(job.model, CFrame.new(land + UP * 0.5 * k))
	burst(job, burstAt, DOWN, if phone then 14 else 40, "raven_feather", { Name = "Blast", Lifetime = NumberRange.new(0.8, 1.7), Speed = NumberRange.new(12 * k, 32 * k), SpreadAngle = Vector2.new(74, 74), Drag = 3.6, Acceleration = v3(0, -7 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-220, 220), Color = Build.cs(WHITE), LightEmission = 0, LightInfluence = 0.4, Size = Build.ns(0.5 * k, 0.4 * k), Transparency = Build.ns({ 0, 0 }, { 0.75, 0 }, { 1, 1 }) })
	burst(job, burstAt, DOWN, if phone then 6 else 14, "flip_puff_4x4", { Name = "Dust", Lifetime = NumberRange.new(0.5, 0.95), Speed = NumberRange.new(8 * k, 20 * k), SpreadAngle = Vector2.new(82, 82), Drag = 3.6, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(146, 144, 170)), LightEmission = 0, Size = Build.ns(0.6 * k, 1.9 * k), Transparency = Build.ns(0.3, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	for i = 1, if phone then 6 else 16 do
		local size = v3(rng:NextNumber(0.2, 0.55), rng:NextNumber(0.15, 0.35), rng:NextNumber(0.2, 0.5)) * k
		local a = i * 2.4
		local tone: Color3 = rgb(108, 104, 122):Lerp(rgb(66, 64, 82), rng:NextNumber())
		local stone = Build.part(job.model, CFrame.new(land), size, { Material = Enum.Material.Slate, Color = tone, Transparency = 1 })
		fling(job, DOWN, stone, land + v3(math.cos(a), 0.2, math.sin(a)) * k, (v3(math.cos(a), 0, math.sin(a)) * rng:NextNumber(3, 11) + UP * rng:NextNumber(9, 19)) * k, land.Y + size.Y / 2, v3(rng:NextNumber(-9, 9), 3, rng:NextNumber(-9, 9)), rng:NextNumber(1.1, 1.6))
	end
	local lamp = Build.light(burstAt, violet, 0, 18 * k)
	Runner.every(job, function(j: Job): boolean?
		lamp.Brightness = if j.t > DOWN then 2.6 * math.exp(-6 * (j.t - DOWN)) else 0
		return j.t > DOWN + 1
	end)
	Screen.kick(job, DOWN, 1.25, 0.5, land, 60 * k)
	Screen.pulse(job, DOWN, 0.24, rgb(222, 214, 255), 0.02, 0.14, -0.4)
end

------------------------------------------------------------------------------------------------ wave
local function tide(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local HIT, CRASH = Marvels.TIMES.tide.hit, Marvels.TIMES.tide.crash
	local far = (there - at(0, 0, 0)):Dot(dir) / k
	local WIDE, TALL = 15, 8.6
	local foam = rgb(240, 255, 255)
	local blown, rain, push, spray = v3(-dir.X * 16, 3, -dir.Z * 16) * k, v3(-dir.X * 8, -30, -dir.Z * 8) * k, v3(dir.X * 9, 0, dir.Z * 9) * k, v3(dir.X * 10, -46, dir.Z * 10) * k
	local home = Build.anchor(job.model, CFrame.new(at(far - 3, 3, 0)))
	-- the cut through the wave at the place z (studs to the side): points in studs ahead and up.
	-- crest = highest point, foot = where the wall meets the floor, tail = where the back begins, tip = the edge that falls
	type Cut = { crest: Vector2, foot: Vector2, tail: Vector2, tip: Vector2, steep: number, over: number, lip: number }
	local function cut(t0: number, z: number): Cut
		local q = math.clamp(math.abs(z) / (WIDE / 2), 0, 1)
		local t = t0 - 0.10 * q * q -- the middle is ahead, the shoulders come later
		local tall = TALL * (1 - 0.62 * q ^ 2.6) * (1 + 0.05 * math.sin(z * 1.7 + 1) + 0.03 * math.sin(z * 4.1))
		local up = smooth(seg(t, 0.30, 0.96)) ^ 1.15
		local down = smooth(seg(t, CRASH - 0.04, 1.95))
		local x = far - 5.7 + 1.6 * smooth(seg(t, 0.35, 0.95)) + 5.2 * math.max(0, t - 0.92) ^ 1.05 * (if t > 0.92 then 1 else 0)
		local h = tall * up * (1 - 0.94 * down)
		local steep = smooth(seg(t, 0.62, 1.06)) -- 0 = a hill, 1 = the wall hangs over
		local fall = math.max(0, t - 0.86)
		local drop = math.min(h, 34 * fall * fall)
		return {
			crest = Vector2.new(x, h),
			foot = Vector2.new(x + 2.7 - 0.9 * steep + 0.5 * down, 0),
			tail = Vector2.new(x - 3.0 - 0.6 * up, 0),
			tip = Vector2.new(x + 0.25 + 8.6 * fall ^ 0.92, h + 1.5 * math.sin(math.pi * math.min(1, fall / 0.30)) * 0.35 - drop),
			steep = steep,
			over = fall,
			lip = smooth(seg(t, 0.84, 0.94)) * (1 - smooth(seg(t, CRASH + 0.02, CRASH + 0.20))),
		}
	end
	local function world(p: Vector2, z: number): Vector3
		return at(p.X, p.Y, z)
	end
	local ROWS = if phone then 6 else 11
	local seams: { number } = {}
	for i = 0, ROWS do
		seams[i + 1] = (i / ROWS - 0.5) * WIDE
	end
	local rows = {}
	for i = 1, ROWS do
		rows[i] = {
			back = (strip(home, "wave_face", 0, -0.6, { Segments = 10, LightInfluence = 0.35 })),
			face = (strip(home, "wave_face", 0.04, 0, { Segments = 14, LightInfluence = 0.35 })),
			run = (strip(home, "wave_streak", 0.25, 0.2, { Segments = 14, TextureSpeed = -1.5, LightInfluence = 0.3 })),
			lip = (strip(home, "wave_lip", 0.05, 0.6, { Segments = 14, LightInfluence = 0.3 })),
		}
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local cuts: { Cut } = {}
		for i, z in seams do
			cuts[i] = cut(t, z)
		end
		local clear = smooth(seg(t, 1.56, 2.0))
		for i, r in rows do
			local a, b = cuts[i], cuts[i + 1]
			local za, zb = seams[i], seams[i + 1]
			local steep = (a.steep + b.steep) / 2
			local over = 1.5 -- the pictures are soft at the sides and lie over each other
			local function mid(u: Vector2, v: Vector2): (Vector3, Vector3)
				local p, q = world(u, za), world(v, zb)
				return (p + q) / 2, (p - q) * over
			end
			local c, wc = mid(a.crest, b.crest)
			local f, wf = mid(a.foot, b.foot)
			local g, wg = mid(a.tail, b.tail)
			local e, we = mid(a.tip, b.tip)
			local h = (a.crest.Y + b.crest.Y) / 2
			local shown = h > 0.35 and clear < 0.98
			local tint: Color3 = WHITE:Lerp(rgb(186, 214, 224), 0.5 * math.abs((za + zb) / WIDE))
			-- the back: rises slowly, arrives level
			local L = (c - g).Magnitude
			r.back(c, -(dir * (1 - 0.2 * steep) + UP * 0.10), wc * 1.35, g, -(dir + UP * 0.02), wg * 1.5, L * 0.36, L * 0.46, rgb(120, 168, 184), if shown then clear else 1)
			-- the wall: from a slope to a hollow
			L = (c - f).Magnitude
			local d0 = (dir * (0.75 - 1.75 * steep) - UP * (0.55 + 0.45 * steep)).Unit
			local d1 = (dir * 0.96 - UP * 0.22).Unit
			r.face(c, d0, wc, f, d1, wf, L * (0.35 + 0.18 * steep), L * (0.32 + 0.16 * steep), tint, if shown then clear else 1)
			local pull = smooth(seg(t, 0.40, 0.60)) * (1 - clear)
			r.run(c + dir * 0.06 * k, d0, wc, f + dir * 0.06 * k, d1, wf, L * (0.35 + 0.18 * steep), L * (0.32 + 0.16 * steep), foam, if shown then 1 - 0.85 * pull else 1)
			-- the lip: shoots forward, falls in an arch
			local lip = (a.lip + b.lip) / 2
			local fall = (a.over + b.over) / 2
			if lip > 0.02 and fall > 0.03 then
				L = (e - c).Magnitude
				local out = (dir * 8.6 - UP * 68 * fall * math.min(1, 1.2 * fall + 0.4)).Unit
				r.lip(c - dir * 0.1 * k, (dir + UP * 0.34).Unit, wc, e, out, we, L * 0.52, L * 0.40, tint, 1 - lip)
			else
				r.lip(c, dir, wc, e, dir, we, 0, 0, tint, 1)
			end
		end
		return t > 2.05
	end)
	-- the water on the floor: first it is drawn away from the target, later it runs over everything and drains
	local wet, lace, lace2 = plane(job, "water_sheet", 0.05, -0.3), plane(job, "foam_sheet", 0.1, 0.02), plane(job, "foam_sheet", 0.1, 0.03)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local floor = at(0, 0.05, 0)
		local base = CFrame.fromMatrix(floor, side, UP, -dir)
		local out = Motion.outCubic(seg(t, CRASH, 2.35))
		local drain = smooth(seg(t, 2.5, 4.3))
		wet(base * CFrame.new(0, -0.01, -(far - 2.0 + 5.4 * out) * k), (18 + 5 * out) * k, (13 + 9 * out) * k, WHITE, 1 - (0.35 * smooth(seg(t, 0.0, 0.5)) * (1 - smooth(seg(t, 0.8, 1.2))) + 0.85 * smooth(seg(t, CRASH, CRASH + 0.15))) * (1 - drain))
		-- drawn back: a net of foam slides from behind the target into the wave
		local back = smooth(seg(t, 0.02, 0.80))
		lace(base * CFrame.new(0, 0, -(far + 5 - 8.5 * back) * k), 17 * k, (12 - 4 * back) * k, foam, 0.15 + 0.85 * math.max(1 - smooth(seg(t, 0.0, 0.18)), smooth(seg(t, 0.62, 0.86))))
		lace2(base * CFrame.new(0, 0.01, -(far - 2.0 + 5.4 * out) * k), (17.8 + 5 * out - 1.5 * drain) * k, (12.8 + 9 * out - 1.5 * drain) * k, foam, 0.06 + 0.94 * math.max(1 - smooth(seg(t, CRASH, CRASH + 0.08)), smooth(seg(t, 2.35, 4.2))))
		return t > 4.4
	end)
	-- fingers of water that crawl back along the floor
	for i = 1, if phone then 3 else 7 do
		local draw = streak(job, home, "wave_streak", 0.2, 2)
		local z = (i - (if phone then 2 else 4)) * (if phone then 3.6 else 1.9) + rng:NextNumber(-0.4, 0.4)
		local late = rng:NextNumber(0, 0.18)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t - late
			local x = far + 5.5 - 11 * Motion.inCubic(seg(t, -0.05, 0.62)) ^ 0.8
			draw(function(u: number): Vector3
				return at(x + u * 5.2, 0.14, z + 0.35 * math.sin((x + u * 5) * 0.9 + i))
			end, 1.5 * k, foam, 1 - 0.8 * smooth(seg(t, 0, 0.12)) * (1 - smooth(seg(t, 0.55, 0.72))))
			return t > 0.75
		end)
	end
	-- the wind takes spray off the crest
	local crest = Build.anchor(job.model, CFrame.new(at(3, 4, 0)))
	crest.Size = v3(math.abs(side.X) * WIDE * 0.72 * k + 0.4, 0.3, math.abs(side.Z) * WIDE * 0.72 * k + 0.4)
	local mist = Build.emitter(crest, { Name = "Veil", TextureName = "flip_mist_4x4", Lifetime = NumberRange.new(0.4, 0.75), Speed = NumberRange.new(1 * k, 4 * k), SpreadAngle = Vector2.new(30, 30), Acceleration = blown, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(226, 248, 252)), LightEmission = 0.25, Size = Build.ns(0.6 * k, 1.7 * k), Transparency = Build.ns(0.5, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	local beads = Build.emitter(crest, { Name = "Beads", TextureName = "glow_soft", Lifetime = NumberRange.new(0.35, 0.7), Speed = NumberRange.new(3 * k, 9 * k), SpreadAngle = Vector2.new(40, 40), Acceleration = rain, Color = Build.cs(foam), LightEmission = 0.35, Size = Build.ns(0.13 * k, 0.07 * k), Transparency = Build.ns(0, 0.4) })
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t > 0.45 and t < CRASH then
			local c = cut(t, 0)
			crest.CFrame = CFrame.new(world(c.crest + Vector2.new(0, -0.35), 0))
			if math.floor(t * 60) % 2 == 0 then
				mist:Emit(1)
			end
			beads:Emit(if phone then 1 else 3)
		end
		return t > CRASH
	end)
	-- it strikes: a row of white water goes up, then a second one further out where the thrown water comes down again
	local N = if phone then 5 else 9
	for wave = 1, 3 do
		for i = 1, N do
			local z = ((i - 0.5) / N - 0.5) * WIDE * ({ 0.92, 1.0, 0.95 })[wave] + rng:NextNumber(-0.4, 0.4)
			local q = math.abs(z) / (WIDE / 2)
			local when = ({ CRASH - 0.02, CRASH + 0.20, CRASH + 0.42 })[wave] + 0.09 * q * q + rng:NextNumber(0, 0.03)
			local x = far + ({ 0.4, 3.8, 7.2 })[wave] + rng:NextNumber(-0.5, 0.5)
			local size = ({ 5.4, 4.2, 2.9 })[wave] * (1 - 0.35 * q) * rng:NextNumber(0.85, 1.15) * k
			local spot = Build.anchor(job.model, CFrame.new(at(x, 0, z) + UP * size * 0.92))
			burst(job, spot, when, 1, "foam_burst", { Name = "Burst", Lifetime = NumberRange.new(0.72, 0.95), Speed = NumberRange.new(0.01), Orientation = UPRIGHT, Acceleration = push, Color = Build.cs(WHITE), LightEmission = 0.12, LightInfluence = 0.3, Size = Build.ns(size), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.3 * wave })
		end
	end
	local front = Build.anchor(job.model, CFrame.new(at(far, 0.6, 0)))
	front.Size = v3(math.abs(side.X) * WIDE * 0.9 * k + 0.4, 0.4, math.abs(side.Z) * WIDE * 0.9 * k + 0.4)
	local roll = Build.emitter(front, { Name = "Roller", TextureName = "foam_burst", Orientation = UPRIGHT, Lifetime = NumberRange.new(0.38, 0.6), Speed = NumberRange.new(0.5 * k, 2 * k), SpreadAngle = Vector2.new(20, 20), Acceleration = push, Color = Build.cs(WHITE), LightEmission = 0.12, LightInfluence = 0.3, Size = Build.ns(1.1 * k, 1.7 * k), Transparency = Build.ns(0, 0.2), FlipbookLayout = GRID, FlipbookMode = ONCE })
	local drops = Build.emitter(front, { Name = "Drops", TextureName = "drop_long", Orientation = ALONG, Rotation = NumberRange.new(-90), Lifetime = NumberRange.new(0.5, 1.0), Speed = NumberRange.new(8 * k, 24 * k), SpreadAngle = Vector2.new(48, 48), Acceleration = spray, Color = Build.cs(foam), LightEmission = 0.3, Size = Build.ns(0.34 * k, 0.16 * k), Transparency = Build.ns(0, 0.3) })
	Runner.at(job, CRASH, function()
		drops:Emit(if phone then 16 else 46)
	end)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t > CRASH and t < 2.25 then
			local u = seg(t, CRASH, 2.25)
			front.CFrame = CFrame.new(at(far + 0.8 + 8.0 * (1 - (1 - u) ^ 1.7), 1.15 - 0.3 * u, 0))
			roll:Emit(if phone then 1 elseif u < 0.6 then 3 else 2)
			if u < 0.7 then
				drops:Emit(if phone then 1 else 2)
			end
		end
		return t > 2.3
	end)
	local fogAt = Build.anchor(job.model, CFrame.new(at(far + 2, 2.4, 0)))
	fogAt.Size = v3(9, 2, 9) * k
	burst(job, fogAt, CRASH + 0.05, if phone then 5 else 12, "flip_mist_4x4", { Name = "Fog", Lifetime = NumberRange.new(0.9, 1.5), Speed = NumberRange.new(1 * k, 5 * k), SpreadAngle = Vector2.new(60, 60), Drag = 1.5, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(222, 244, 250)), LightEmission = 0.2, Size = Build.ns(1.6 * k, 3.4 * k), Transparency = Build.ns({ 0, 0.72 }, { 0.5, 0.8 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE })
	burst(job, fogAt, 2.35, if phone then 8 else 22, "glow_soft", { Name = "Sparkle", Lifetime = NumberRange.new(0.6, 1.4), Speed = NumberRange.new(0.2, 1), SpreadAngle = Vector2.new(180, 180), Acceleration = v3(0, -3 * k, 0), Color = Build.cs(foam), LightEmission = 0.8, Size = Build.ns(0.09 * k, 0), Transparency = Build.ns(0.1, 0.6) })
	-- drips on the wet floor
	for i = 1, if phone then 4 else 11 do
		ring(job, at(far + rng:NextNumber(-3, 8), 0.10, rng:NextNumber(-5, 5)), 2.15 + 0.13 * i, "ring_thin", 0.1 * k, rng:NextNumber(1.2, 2.2) * k, 0.5, foam, 0.35, 0.35)
	end
	Screen.kick(job, HIT, 0.4, 0.2, there, 60 * k)
	Screen.kick(job, CRASH, 1.5, 0.6, there, 70 * k)
	Screen.pulse(job, CRASH, 0.3, rgb(224, 250, 255), 0.02, 0.10, 0.1)
end

------------------------------------------------------------------------------------------------ shadow
local function shade(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local BIG, BEHIND, LATE = 3.3, -2.7, 0.07
	local HOLD, SLAM = Marvels.TIMES.shade.hold, Marvels.TIMES.shade.slam
	local night, violet, pale = rgb(7, 8, 26), rgb(142, 84, 255), rgb(222, 196, 255)
	local feet = at(0, 0, 0)
	local base = at(BEHIND, 0, 0)
	local GONE = 3.1
	-- 1. the shadow of the user gets long, dark and turns into a hole
	local long, pool, pool2, rim = plane(job, "glow_soft", 0, -0.2), plane(job, "shade_pool", 0, 0.02), plane(job, "shade_pool", 0, 0.01), plane(job, "ring_wave", 0.6, 0.03)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local floor = CFrame.fromMatrix(feet + UP * 0.05 * k, side, UP, -dir)
		local open = Motion.outBack(seg(t, -0.05, 0.42)) * (1 - smooth(seg(t, GONE + 0.55, GONE + 1.05)))
		local pulse = 1 + 0.03 * math.sin(t * 7)
		long(floor * CFrame.new(0, 0, 2.0 * k), 6 * k, 13 * k * Motion.outCubic(seg(t, -0.2, 0.25)), rgb(4, 3, 10), 0.25 + 0.75 * smooth(seg(t, GONE + 0.3, GONE + 0.9)))
		pool(CFrame.new(base + UP * 0.07 * k) * CFrame.Angles(0, t * 0.35, 0), 15 * k * open * pulse, 15 * k * open * pulse, WHITE, 0.02)
		pool2(CFrame.new(base + UP * 0.06 * k) * CFrame.Angles(0, 2 - t * 0.5, 0), 18 * k * open, 18 * k * open, rgb(150, 140, 190), 0.25)
		rim(CFrame.new(base + UP * 0.08 * k), 20 * k * open, 20 * k * open, violet, 1 - 0.7 * math.exp(-4 * math.max(0, t - 0.1)))
		return t > GONE + 1.1
	end)
	local lipHome = Build.anchor(job.model, CFrame.new(base + UP * 6 * k))
	-- 2. the giant. Every limb of the user, three times as big, LATE seconds later. It climbs out of the hole and sinks back into it
	local giant = Instance.new("Model")
	giant.Name = "Giant"
	giant.Parent = job.model
	type Piece = { part: BasePart, of: Limb, offset: CFrame }
	local pieces: { Piece } = {}
	local function piece(of: Limb, offset: CFrame, size: Vector3, color: Color3, neon: boolean, wedge: boolean)
		local p: BasePart
		if wedge then
			local w = Instance.new("WedgePart")
			w.Anchored, w.CanCollide, w.CanQuery, w.CanTouch, w.CastShadow, w.Massless = true, false, false, false, false, true
			w.Material = Enum.Material.Slate
			w.Color = color
			w.Size = size
			w.Parent = giant
			p = w
		else
			p = Build.part(giant, CFrame.identity, size, { Material = if neon then Enum.Material.Neon else Enum.Material.Slate, Color = color })
		end
		p.Transparency = 1
		local made: Piece = { part = p :: BasePart, of = of, offset = offset }
		table.insert(pieces, made)
	end
	local head: Limb, chest: Limb, hip: Limb = s.me[1], s.me[1], s.me[1]
	local shell: Color3 = rgb(15, 15, 46)
	local hands: { Limb } = {}
	for _, limb in s.me do
		local name, size = limb.name, limb.size * BIG
		local arm, leg, low2 = string.find(name, "Arm") ~= nil, string.find(name, "Leg") ~= nil, string.find(name, "Lower") ~= nil
		local thick = if name == "UpperTorso" or name == "Torso" then 1.1 elseif name == "LowerTorso" then 0.8 elseif arm and low2 then 1.18 elseif arm then 0.88 elseif leg and low2 then 1.04 else 0.94
		piece(limb, CFrame.identity, v3(size.X * thick, size.Y * 1.06, size.Z * thick), night, false, false)
		if arm or leg then -- plates that lie over each other, a glowing vein on the outer side, thorns behind
			local out = if string.sub(name, 1, 1) == "R" then 1 else -1
			piece(limb, CFrame.new(0, 0.18 * size.Y, -0.04 * size.Z) * CFrame.Angles(-0.10, 0, 0), v3(size.X * thick * 1.12, size.Y * 0.42, size.Z * thick * 1.1), shell, false, false)
			for n = -1, 1 do
				if not phone then -- phone: only the veins you see from the front
					piece(limb, CFrame.new(out * 0.505 * size.X * thick, 0.24 * n * size.Y, 0.10 * n * size.Z) * CFrame.Angles(0.5 * (n % 2 * 2 - 1), 0, 0), v3(0.07, 0.32 * size.Y, 0.075 * size.Z), violet, true, false)
				end
				if not (phone and n == 0) then
					piece(limb, CFrame.new(0.16 * n * size.X, 0.24 * n * size.Y, -0.53 * size.Z * thick) * CFrame.Angles(0, 0, 0.5 * (n % 2 * 2 - 1)), v3(0.075 * size.X, 0.32 * size.Y, 0.07), violet, true, false)
				end
			end
			if low2 then
				for n = 0, if phone then 1 else 2 do
					piece(limb, CFrame.new(out * 0.1 * size.X, (0.34 - 0.30 * n) * size.Y, (0.62 + 0.04 * n) * size.Z) * CFrame.Angles(math.rad(62), 0, 0), v3(0.20 * size.X, (0.62 - 0.12 * n) * size.Z, 0.36 * size.Z), night, false, true)
				end
			end
		end
		if name == "Head" then
			head = limb
			for m = -1, 1, 2 do -- slanted eyes, horns that lean back
				piece(limb, CFrame.new(m * 0.25 * size.X, 0.06 * size.Y, -0.505 * size.Z) * CFrame.Angles(0, 0, m * 0.42), v3(0.34 * size.X, 0.12 * size.Y, 0.08), violet:Lerp(WHITE, 0.25), true, false)
				piece(limb, CFrame.new(m * 0.40 * size.X, 0.72 * size.Y, 0.02 * size.Z) * CFrame.Angles(-0.45, 0, -m * 0.34), v3(0.20 * size.X, 0.72 * size.Y, 0.34 * size.Z), night, false, true)
				piece(limb, CFrame.new(m * 0.505 * size.X, 1.10 * size.Y, 0.24 * size.Z) * CFrame.Angles(-0.75, 0, -m * 0.10), v3(0.14 * size.X, 0.60 * size.Y, 0.24 * size.Z), night:Lerp(violet, 0.18), false, true)
			end
			for n = -3, 3 do -- a mouth like a tear in cloth: teeth of light that point up and down
				piece(limb, CFrame.new(n * 0.105 * size.X, (-0.27 + 0.010 * n * n) * size.Y, -0.505 * size.Z) * CFrame.Angles(0, 0, if n % 2 == 0 then 0.75 else -0.75), v3(0.15 * size.X, 0.045 * size.Y, 0.05), violet, true, false)
			end
		elseif name == "UpperTorso" or name == "Torso" then
			chest = limb
			for n = 0, 3 do -- ribs and a crack of light down the middle
				for m = -1, if phone then -2 else 1, 2 do -- black on black, a phone does without
					piece(limb, CFrame.new(m * 0.29 * size.X, (0.28 - 0.20 * n) * size.Y, -0.56 * size.Z) * CFrame.Angles(0, 0, m * 0.32), v3(0.46 * size.X, 0.10 * size.Y, 0.12 * size.Z), shell, false, false)
				end
				piece(limb, CFrame.new((n % 2 * 2 - 1) * 0.035 * size.X, (0.30 - 0.20 * n) * size.Y, -0.60 * size.Z) * CFrame.Angles(0, 0, (n % 2 * 2 - 1) * 0.42), v3(0.07 * size.X, 0.23 * size.Y, 0.06), violet, true, false)
				piece(limb, CFrame.new(0, (0.42 - 0.26 * n) * size.Y, 0.62 * size.Z) * CFrame.Angles(math.rad(70), 0, 0), v3(0.18 * size.X, (0.95 - 0.10 * n) * size.Z, 0.42 * size.Z), night, false, true) -- comb on the back
			end
			for m = -1, 1, 2 do
				for n = 1, if phone then 2 else 3 do -- spikes on the shoulders
					piece(limb, CFrame.new(m * (0.34 + 0.13 * n) * size.X, (0.62 - 0.10 * n) * size.Y, 0.06 * size.Z) * CFrame.Angles(0.2 - 0.2 * n, 0, -m * (0.35 + 0.28 * n)), v3(0.16 * size.X, (0.62 - 0.08 * n) * size.Y, 0.36 * size.Z), night, false, true)
				end
			end
		elseif string.find(name, "Hand") or string.find(name, "Arm") and not string.find(name, "Upper") and not string.find(name, "Lower") then
			table.insert(hands, limb)
			local low = -limb.size.Y / 2 * BIG
			local w = math.min(limb.size.X, 0.7 * k) * BIG
			for n = -1.5, 1.5 do -- four claws and a thumb
				piece(limb, CFrame.new(n * 0.27 * w, low - 0.34 * w, -0.10 * w) * CFrame.Angles(0.18 + 0.05 * math.abs(n), 0, n * 0.10), v3(0.22 * w, 0.95 * w, 0.26 * w), night, false, true)
			end
			piece(limb, CFrame.new((if string.sub(name, 1, 1) == "R" then -1 else 1) * 0.62 * w, low + 0.02 * w, -0.24 * w) * CFrame.Angles(0.35, 0, (if string.sub(name, 1, 1) == "R" then -1 else 1) * 0.7), v3(0.22 * w, 0.72 * w, 0.24 * w), night, false, true)
		end
	end
	for _, limb in s.me do
		if limb.name == "LowerTorso" or limb.name == "Torso" then
			hip = limb
		end
	end
	-- the last blinks of every limb, so that the giant can be late
	local past: { { t: number, at: { [Limb]: CFrame } } } = {}
	local function was(t: number, limb: Limb): CFrame
		for n = #past, 2, -1 do
			if past[n - 1].t <= t then
				local a, b = past[n - 1], past[n]
				return a.at[limb]:Lerp(b.at[limb], math.clamp((t - a.t) / math.max(1e-3, b.t - a.t), 0, 1))
			end
		end
		return past[1].at[limb]
	end
	local function low(t: number): number -- how far it still is below the floor
		local u = seg(t, 0.10, 0.98)
		local up = u * u * (3 - 2 * u) + 0.05 * math.sin(math.pi * u) * u -- heavy: slowly out, a little too far, back
		return (-19 * (1 - up) - 20 * smooth(seg(t, GONE, GONE + 0.85)) ^ 1.3) * k
	end
	local function big(t: number, limb: Limb): CFrame
		local cf = was(t - LATE, limb)
		local slim = 1 - 0.3 * (1 - smooth(seg(t, 0.12, 0.9))) + 0.25 * smooth(seg(t, GONE, GONE + 0.8)) -- it gets wide when it melts
		local d = (cf.Position - feet) * BIG
		return CFrame.new(base + v3(d.X * slim, d.Y + low(t), d.Z * slim)) * cf.Rotation
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local now: { [Limb]: CFrame } = {}
		for _, limb in s.me do
			now[limb] = limb.at()
		end
		table.insert(past, { t = t, at = now })
		if #past > 14 then
			table.remove(past, 1)
		end
		local shown = t > 0.12 and t < GONE + 0.85
		local wake = smooth(seg(t, 0.55, 0.75))
		for _, p in pieces do
			local neon = p.part.Material == Enum.Material.Neon
			p.part.Transparency = if not shown then 1 elseif neon then 1 - wake else 0.02
			if shown then
				p.part.CFrame = big(t, p.of) * p.offset
			end
		end
		return not shown and t > 1
	end)
	-- a torn cloak: strips that hang from the shoulders and the hips and are always late
	for i = 1, if phone then 5 else 11 do
		local top = i <= (if phone then 3 else 7)
		local limb = if top then chest else hip
		local n = if top then i - (if phone then 2 else 4) else i - (if phone then 4.5 else 9.5)
		local set = strip(lipHome, "shade_rag", 0, -0.3, { Segments = 8 })
		local wide = (if top then 3.0 else 2.6) * k * (if phone then 1.6 else 1)
		local hang = (if top then 8.6 - 0.35 * math.abs(n) else 5.2) * k
		local lag, sway = 0.10 + 0.03 * (i % 3), i * 1.7
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < 0.2 then
				return false
			end
			local cf, old = big(t, limb), big(t - lag, limb)
			local place = if top then v3(n * 0.27 * (if phone then 1.6 else 1) * limb.size.X * BIG / 1.7, 0.42 * limb.size.Y * BIG, 0.56 * limb.size.Z * BIG) else v3(n * 0.36 * limb.size.X * BIG, 0, (if i % 2 == 0 then 0.5 else -0.5) * limb.size.Z * BIG)
			local a = cf * place
			local flow = (old * place - a) * 3.2 + side * 0.5 * k * math.sin(t * 3.4 + sway) - dir * (0.5 + 0.35 * math.sin(t * 2.7 + sway)) * k
			if flow.Magnitude > 6 * k then
				flow = flow.Unit * 6 * k
			end
			local e = a - UP * hang + flow - dir * (if top then 1.3 * k else 0)
			local floor = base.Y + 0.12 * k
			if e.Y < floor then
				e = v3(e.X, floor, e.Z) - dir * (floor - e.Y) * 0.3
			end
			local w = cf.RightVector * wide
			set(a, -UP - dir * 0.25, w, e, e - a + flow, w * 0.9, hang * 0.34, hang * 0.3, WHITE, if a.Y < floor then 1 else 0.02 + 0.98 * smooth(seg(t, GONE + 0.4, GONE + 0.8)))
			return t > GONE + 0.85
		end)
	end
	-- 3. smoke runs off it: shoulders, head, arms, the edge of the hole
	local function smoke(size: number): { [string]: any }
		return { Name = "Smoke", TextureName = "shade_smoke", Lifetime = NumberRange.new(0.42, 0.72), Speed = NumberRange.new(0.8 * k, 3 * k), SpreadAngle = Vector2.new(20, 20), Acceleration = v3(0, 4 * k, 0), Rotation = NumberRange.new(-24, 24), RotSpeed = NumberRange.new(-26, 26), Color = Build.cs(WHITE), LightEmission = 0.04, Size = Build.ns(size * 1.0, size * 1.5), Transparency = Build.ns(0.02), FlipbookLayout = GRID, FlipbookMode = ONCE }
	end
	for i, limb in s.me do
		if not phone or i % 3 == 1 then
			local host = Build.anchor(job.model, CFrame.new(base))
			host.Size = limb.size * BIG * 0.8
			local size = math.clamp(limb.size.Y * BIG * 0.7, 1.5 * k, 3.0 * k)
			local e = Build.emitter(host, smoke(size))
			local every = (if limb == chest or limb == head then 3 else 6) + (if phone then 6 else 0)
			Runner.every(job, function(j: Job): boolean?
				local t = j.t
				if t > 0.2 and t < GONE + 0.75 then
					local cf = big(t, limb)
					host.CFrame = CFrame.new(cf.Position)
					if (math.floor(t * 60) + i * 4) % every == 0 and cf.Position.Y > there.Y - 0.5 * k then
						e:Emit(1)
					end
				end
				return t > GONE + 0.8
			end)
		end
	end
	local lip = Build.anchor(job.model, CFrame.new(base + UP * 0.8 * k))
	lip.Size = v3(7, 0.3, 7) * k
	local steam = Build.emitter(lip, smoke(1.9 * k))
	Runner.every(job, function(j: Job): boolean?
		if j.t > 0.05 and j.t < GONE + 0.9 and math.floor(j.t * 60) % (if phone then 10 else 4) == 0 then
			steam:Emit(1)
		end
		return j.t > GONE + 1
	end)
	-- eyes light up, their light runs behind them
	for m = -1, 1, 2 do
		local draw = streak(job, lip, "soft_band", 0.9, 2)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local function eye(u: number): Vector3
				return (big(t - u * 0.11 + 0.0, head) * CFrame.new(m * 0.25 * head.size.X * BIG, 0.06 * head.size.Y * BIG, -0.53 * head.size.Z * BIG)).Position
			end
			draw(eye, 0.95 * k, violet, 1 - 0.9 * smooth(seg(t, 0.6, 0.72)) * (1 - smooth(seg(t, GONE + 0.1, GONE + 0.4))))
			return t > GONE + 0.5
		end)
	end
	local gaze = Build.anchor(job.model, CFrame.new(base))
	for i = 0, 1 do
		burst(job, gaze, 0.66 + 0.02 * i, 1, if i == 0 then "glint_star4" else "ring_thin", { Name = "Wake", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), Color = Build.cs(if i == 0 then pale else violet), LightEmission = 1, Size = if i == 0 then Build.ns({ 0, 0.4 * k }, { 0.3, 3.4 * k }, { 1, 0 }) else Build.ns(0.5 * k, 5 * k), Transparency = Build.ns(0.05, if i == 0 then 0.2 else 1), ZOffset = 2.5 })
	end
	local lamp = Build.light(gaze, violet, 0, 24 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		gaze.CFrame = CFrame.new((big(t, head) * CFrame.new(0, 0.06 * head.size.Y * BIG, -0.7 * head.size.Z * BIG)).Position)
		lamp.Brightness = 1.1 * smooth(seg(t, 0.55, 0.75)) * (1 - smooth(seg(t, GONE, GONE + 0.5))) + (if t > SLAM then 2.4 * math.exp(-6 * (t - SLAM)) else 0)
		return t > GONE + 0.6
	end)
	ring(job, base + UP * 0.12 * k, 0.16, "ring_wind", 3 * k, 24 * k, 0.6, rgb(176, 150, 230), 0.4, 0.15)
	Screen.kick(job, 0.20, 0.45, 0.4, base, 60 * k)
	-- 4. the fist closes around the target: arms out of the floor hold him first
	local right: Limb = hands[1] or chest
	for _, h in hands do
		if string.sub(h.name, 1, 1) == "R" then
			right = h
		end
	end
	for i = 1, if phone then 1 else 3 do
		local p = there + (dir * ({ 0.2, -1.1, 1.3 })[i] + side * ({ 1.2, -0.9, -0.6 })[i]) * k
		local size = ({ 3.1, 2.7, 2.4 })[i] * k
		burst(job, Build.anchor(job.model, CFrame.new(p + UP * size * 0.86)), 0.92 + 0.05 * i, 1, "shade_arms", { Name = "Arms", Lifetime = NumberRange.new(0.62), Speed = NumberRange.new(0.01), Orientation = UPRIGHT, Color = Build.cs(WHITE), LightEmission = 0.05, Size = Build.ns(size), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = ({ 1.2, -0.5, 0.6 })[i] })
	end
	local trap = plane(job, "shade_pool", 0, 0.02)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < 0.85 then
			return false
		end
		trap(CFrame.new(there + UP * 0.07 * k) * CFrame.Angles(0, 1 + t, 0), 6.5 * k * Motion.outBack(seg(t, 0.85, 1.1)), 6.5 * k * Motion.outBack(seg(t, 0.85, 1.1)), WHITE, 0.05 + 0.95 * smooth(seg(t, HOLD, HOLD + 0.3)))
		return t > HOLD + 0.35
	end)
	local fist = Build.anchor(job.model, CFrame.new(there))
	Runner.every(job, function(j: Job): boolean?
		fist.CFrame = CFrame.new((big(j.t, right) * CFrame.new(0, -right.size.Y / 2 * BIG - 0.4 * k, -0.3 * k)).Position)
		return j.t > GONE
	end)
	burst(job, fist, HOLD, 1, "flip_starburst_4x4", { Name = "Clutch", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Color = Build.cs(pale), LightEmission = 0.9, Size = Build.ns(3.2 * k, 3.8 * k), Transparency = Build.ns(0, 0.4), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 2.5 })
	burst(job, fist, HOLD + 0.02, if phone then 3 else 8, "shade_smoke", { Name = "Squeeze", Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(5 * k, 11 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Rotation = NumberRange.new(0, 360), Color = Build.cs(WHITE), LightEmission = 0.05, Size = Build.ns(0.7 * k, 1.5 * k), Transparency = Build.ns(0.05, 0.6), FlipbookLayout = GRID, FlipbookMode = ONCE })
	Screen.kick(job, HOLD, 0.5, 0.25, there, 60 * k)
	-- the way of the fist through the air
	for i = 1, if phone then 1 else 3 do
		local draw = streak(job, lip, "soft_band", if i == 2 then 0.8 else 0, 4)
		local trail: { Vector3 } = {}
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			table.insert(trail, 1, fist.CFrame.Position + side * ({ 0, 0.7, -0.7 })[i] * k)
			if #trail > 14 then
				table.remove(trail)
			end
			local fast = if #trail > 3 then (trail[1] - trail[3]).Magnitude / (2 / 60) else 0
			draw(function(u: number): Vector3
				local x = math.clamp(u, 0, 1) * (#trail - 1) + 1
				local n = math.min(#trail - 1, math.floor(x))
				return if n < 1 then trail[1] else trail[n]:Lerp(trail[n + 1], x - n)
			end, ({ 3.0, 0.8, 1.6 })[i] * k, ({ night, violet, night })[i], 1 - ({ 0.75, 0.8, 0.7 })[i] * smooth(seg(fast, 14 * k, 45 * k)) * (if t > 1.0 then 1 else 0))
			return t > SLAM + 0.25
		end)
	end
	-- 5. down
	local ground = there
	Runner.at(job, SLAM - 1 / 60, function()
		local p = fist.CFrame.Position
		ground = v3(p.X, there.Y, p.Z)
	end)
	local spot = Build.anchor(job.model, CFrame.new(there + UP * 0.3 * k))
	Runner.at(job, SLAM - 0.008, function()
		spot.CFrame = CFrame.new(ground + UP * 0.3 * k)
	end)
	local crack, glowing = plane(job, "crack_floor", 0, 0.03), plane(job, "crack_web", 0.85, 0.04)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < SLAM then
			return false
		end
		local open, gone = Motion.outCubic(seg(t, SLAM, SLAM + 0.13)), smooth(seg(t, 3.75, 4.4))
		local cf = CFrame.new(ground + UP * 0.06 * k) * CFrame.Angles(0, 2.2, 0)
		crack(cf, 13 * k * open, 13 * k * open, WHITE, gone)
		glowing(cf * CFrame.new(0, 0.01, 0), 12 * k * open, 12 * k * open, violet, 0.05 + 0.95 * smooth(seg(t, SLAM + 0.15, SLAM + 1.1)))
		return gone >= 1
	end)
	shoot(job, Build.emitter(spot, { Name = "Slam", TextureName = "flip_starburst_4x4", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), Color = Build.cs(pale), LightEmission = 0.95, Size = Build.ns(6.6 * k, 7.4 * k), Transparency = Build.ns(0, 0.4), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 3 }), SLAM, 1)
	for i = 0, 2 do
		shoot(job, Build.emitter(spot, { Name = "Wave", TextureName = ({ "ring_wind", "dust_ring", "ring_wave" })[i + 1], Lifetime = NumberRange.new(0.55 + 0.12 * i), Speed = NumberRange.new(0.01), Orientation = FLAT, Color = Build.cs(({ pale, rgb(128, 118, 152), violet })[i + 1]), LightEmission = ({ 0.6, 0, 0.8 })[i + 1], Size = Build.ns({ 0, 1.2 * k }, { 0.35, (8 + i) * k }, { 1, (11 + 2 * i) * k }), Transparency = Build.ns({ 0, 0.1 }, { 0.4, 0.25 }, { 1, 1 }) }), SLAM + 0.03 * i, 1)
	end
	shoot(job, Build.emitter(spot, { Name = "Splash", TextureName = "shade_smoke", Lifetime = NumberRange.new(0.5, 1.0), Speed = NumberRange.new(9 * k, 26 * k), SpreadAngle = Vector2.new(70, 70), Drag = 3.4, Rotation = NumberRange.new(-60, 60), Color = Build.cs(WHITE), LightEmission = 0.05, Size = Build.ns(1.0 * k, 2.6 * k), Transparency = Build.ns(0.05, 0.6), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.5 }), SLAM, if phone then 8 else 22)
	shoot(job, Build.emitter(spot, { Name = "Dust", TextureName = "flip_puff_4x4", Lifetime = NumberRange.new(0.6, 1.1), Speed = NumberRange.new(10 * k, 26 * k), SpreadAngle = Vector2.new(84, 84), Drag = 3.6, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(124, 114, 146)), LightEmission = 0, Size = Build.ns(0.8 * k, 2.5 * k), Transparency = Build.ns(0.25, 1), FlipbookLayout = GRID, FlipbookMode = ONCE }), SLAM, if phone then 7 else 18)
	for i = 1, if phone then 8 else 22 do
		local size = v3(rng:NextNumber(0.3, 0.9), rng:NextNumber(0.2, 0.5), rng:NextNumber(0.3, 0.8)) * k
		local a = i * 2.4
		local tone: Color3 = rgb(92, 84, 112):Lerp(rgb(48, 44, 64), rng:NextNumber())
		local stone = Build.part(job.model, CFrame.new(there), size, { Material = Enum.Material.Slate, Color = tone, Transparency = 1 })
		local v = (v3(math.cos(a), 0, math.sin(a)) * rng:NextNumber(4, 15) + UP * rng:NextNumber(12, 27)) * k
		local turn = v3(rng:NextNumber(-8, 8), rng:NextNumber(-5, 5), rng:NextNumber(-8, 8))
		local stay = rng:NextNumber(1.2, 1.75)
		Runner.at(job, SLAM, function()
			fling(job, SLAM, stone, ground + v3(math.cos(a), 0.2, math.sin(a)) * 1.2 * k, v, there.Y + size.Y / 2, turn, stay)
		end)
	end
	Screen.kick(job, SLAM, 1.8, 0.6, there, 70 * k)
	Screen.pulse(job, SLAM, 0.3, rgb(214, 196, 255), -0.02, 0.20, -0.5)
end

local KINDS: { [string]: (Job, Stage) -> () } = { mirror = mirror, swarm = swarm, tide = tide, shade = shade }

function Marvels.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local fwd = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local here = cf.Position
	local there: Vector3 = ctx.target or here + fwd * 9 * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		fwd = flat.Unit
	end
	there = here + fwd * math.max(flat.Magnitude, 6.5 * k) -- nearer there is no room for a mirror or a wave
	local side = fwd:Cross(UP)
	local function at(x: number, y: number, z: number): Vector3
		return here + (fwd * x + UP * y + side * z) * k
	end
	KINDS[kind](job, { k = k, at = at, there = there, dir = fwd, side = side, phone = not Quality.allows(2), rng = Random.new(ctx.seed or 5), me = limbs(ctx.character, CFrame.lookAt(here, here + fwd), k), foe = limbs(ctx.targetCharacter, CFrame.lookAt(there, here), k), ctx = ctx })
	Sounds.at(job, 0, "marvel_" .. kind, Build.anchor(job.model, CFrame.new(at(4.5, 2, 0))), 1, 160 * k)
end

return Marvels
