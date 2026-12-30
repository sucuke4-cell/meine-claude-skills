--!strict
-- Speed: lightning that follows somebody who is much too fast (movement: SpeedMoves.luau, pictures: tools/speed_textures.py).
--   run = it wakes in her shoes, the time of everybody else nearly stands still. She runs up to him and once round him, hits him from five sides and is already standing again.
--         Only then the lightning arrives: it runs along the whole way she took and all five blows happen at once
-- What shows the speed is what does NOT move: sparks, stones and pictures of her stay hanging in the air until the lightning is there.
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Speed.REACH in front). ctx.character / ctx.targetCharacter = both people:
-- the lightning is made of the places where her hands, feet and head really were, so it fits ANY way the game lets her run.
-- What the game does itself: play the movement, move her along her way, hold the target from TIMES.slow to TIMES.boom, damage at TIMES.boom, throw him.
-- Never more than 3 bright jumps in one second (the five late blows are small, only the last one is big).
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local Veils = require(script.Parent.Veils)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local ALONG = Enum.ParticleOrientation.VelocityParallel
local FRONT = Enum.NormalId.Front
local seg, smooth, plane, fling = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane, Wonders.tools.fling
local burst, ring, limbs = Marvels.tools.burst, Marvels.tools.ring, Marvels.tools.limbs
local setFloor, cloud = Veils.tools.setFloor, Veils.tools.cloud

local Speed = {}
Speed.LIFE = 6.7
Speed.REACH = 15
-- moments for the game: the world gets slow, she starts, five blows, she runs out of it, she stands, the lightning comes, the big bang throws him, he lies
Speed.TIMES = { slow = 0.32, go = 0.72, blows = { 2.24, 2.42, 2.60, 2.78, 2.98 }, exit = 3.06, stop = 3.72, late = 4.22, boom = 4.60, lands = 5.66 }

local MAGENTA, VIOLET, ICE, PALE, DEEP = rgb(255, 63, 208), rgb(149, 96, 255), rgb(98, 228, 255), rgb(255, 224, 250), rgb(120, 60, 255)
local PIECES = { { "volt_m1", "volt_m2", "volt_m3" }, { "volt_v1", "volt_v2" }, { "volt_c1", "volt_v1" } }

type Limb = { name: string, size: Vector3, at: () -> CFrame }
type Piece = (Vector3, Vector3, number, number) -> ()
type Way = { { t: number, p: Vector3 } }

------------------------------------------------------------------------------------------------ tools
local function find(list: { Limb }, ...: string): Limb
	for _, name in { ... } do
		for _, limb in list do
			if limb.name == name then
				return limb
			end
		end
	end
	return list[1]
end
-- one piece of lightning between two points: one beam, all its teeth and forks are in the picture
local function piece(home: Instance, name: string, z: number): Piece
	local a, b = Build.attachment(home), Build.attachment(home)
	local beam = Build.beam(home, a, b, { TextureName = name, TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 1, LightEmission = 0.75, Brightness = 1.7, ZOffset = z, Enabled = false, Color = ColorSequence.new(WHITE) })
	return function(p: Vector3, q: Vector3, wide: number, clear: number)
		beam.Enabled = clear < 0.98 and wide > 0.02
		if beam.Enabled then
			local way = q - p
			if way.Magnitude < 0.02 then
				beam.Enabled = false
				return
			end
			local turn = CFrame.lookAt(Vector3.zero, way) * CFrame.Angles(0, math.pi / 2, 0)
			a.CFrame, b.CFrame = turn + p, turn + q
			beam.Width0, beam.Width1 = wide, wide
			beam.Transparency = NumberSequence.new(math.clamp(clear, 0, 1))
		end
	end
end
-- a bolt out of pieces along points that are asked again `rate` times a second
local function jump(job: Job, from: number, stop: number, rate: number, parts: number, kind: number, wide: number, z: number, rng: Random, clear: number, points: (number, number) -> Vector3)
	local home = Build.anchor(job.model, CFrame.identity)
	local set: { { Piece } } = {}
	for i = 1, parts do
		set[i] = {}
		for n, name in PIECES[kind] do
			set[i][n] = piece(home, name, z)
		end
	end
	local last = -1
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < from then
			return false
		end
		local over = t >= stop
		local step = math.floor((t - from) * rate)
		if step ~= last or over then
			last = step
			local p = points(0, t)
			for i, row in set do
				local q = points(i / parts, t)
				local pick = rng:NextInteger(1, #row)
				local turn = rng:NextNumber() < 0.5
				for n, draw in row do
					draw(if turn then q else p, if turn then p else q, wide * (1.15 - 0.35 * i / parts), if n == pick and not over then clear else 1)
				end
				p = q
			end
		end
		return over
	end)
end
-- light that hangs on a moving point: it draws the way of that point as lightning. The corners stay where they were in the air, only the front end moves with her
local function strand(job: Job, from: number, stop: number, rate: number, keep: number, kind: number, wide: number, jag: number, z: number, rng: Random, read: () -> Vector3)
	local home = Build.anchor(job.model, CFrame.identity)
	local ring_: { { draw: Piece, a: Vector3, b: Vector3, born: number, thick: number } } = {}
	for i = 1, keep do
		ring_[i] = { draw = piece(home, PIECES[kind][(i - 1) % #PIECES[kind] + 1], z), a = Vector3.zero, b = Vector3.zero, born = -9, thick = 1 }
	end
	local slot, last, corner = 0, -9, Vector3.zero
	local long = keep / rate
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < from then
			return false
		end
		local now = read()
		if last < -1 then
			corner, last = now, t
			slot = 1
			ring_[1].a, ring_[1].born = now, t
		end
		local live = ring_[slot]
		if t < stop then
			live.b = now
			if t - last >= 1 / rate then -- the corner is set down in the air, a little beside her way
				last = t
				local far = math.min(1, (now - corner).Magnitude / 0.8)
				corner = now + v3(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)) * jag * far
				live.b = corner
				slot = slot % keep + 1
				ring_[slot].a, ring_[slot].b, ring_[slot].born, ring_[slot].thick = corner, corner, t, rng:NextNumber(0.75, 1.25)
			end
		end
		for _, one in ring_ do
			local old = (t - one.born) / long
			if one.born > -1 and old < 1 then
				local flick = if rng:NextNumber() < 0.10 then 0.5 else 0
				one.draw(one.a, one.b, wide * one.thick * (1 - 0.55 * old), math.clamp(old ^ 1.6 + flick * old, 0, 1))
			else
				one.draw(one.a, one.b, 0, 1)
			end
		end
		return t > stop + long
	end)
end
-- soft band of colour behind her, a smooth curve through the places where the point was
local function band(job: Job, from: number, stop: number, long: number, parts: number, wide: number, clear: number, a: Color3, b: Color3, read: () -> Vector3)
	local home = Build.anchor(job.model, CFrame.identity)
	local log: Way = {}
	local cards: { { a: Attachment, b: Attachment, beam: Beam } } = {}
	for i = 1, parts do
		local p, q = Build.attachment(home), Build.attachment(home)
		local tone0, tone1 = a:Lerp(b, (i - 1) / parts), a:Lerp(b, i / parts)
		cards[i] = { a = p, b = q, beam = Build.beam(home, p, q, { TextureName = "soft_band", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 6, LightEmission = 0.9, ZOffset = 0.1, Enabled = false, Color = Build.cs(tone0, tone1), Transparency = Build.ns(clear + (1 - clear) * ((i - 1) / parts) ^ 1.2, clear + (1 - clear) * (i / parts) ^ 1.2) }) }
	end
	local function was(age: number, t: number): Vector3
		local want = t - age
		for i = 2, #log do
			if log[i].t <= want then
				local x, y = log[i - 1], log[i]
				return y.p:Lerp(x.p, (want - y.t) / math.max(1e-4, x.t - y.t))
			end
		end
		return log[#log].p
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < from then
			return false
		end
		if t < stop then
			table.insert(log, 1, { t = t, p = read() })
		end
		while #log > 2 and t - log[#log - 1].t > long do
			table.remove(log)
		end
		local e = long / parts
		for i, card in cards do
			local p0, p1 = was(e * (i - 1), t), was(e * i, t)
			local d0, d1 = (was(e * (i - 1.4), t) - was(e * (i - 0.6), t)) / 0.8, (was(e * (i - 0.4), t) - was(e * (i + 0.4), t)) / 0.8
			local far = (p1 - p0).Magnitude
			card.beam.Enabled = far > 0.12 and t < stop + long
			if card.beam.Enabled then
				d0, d1 = if d0.Magnitude > 0.05 then -d0 else p1 - p0, if d1.Magnitude > 0.05 then -d1 else p1 - p0
				card.a.CFrame = CFrame.lookAt(p0, p0 + d0) * CFrame.Angles(0, math.pi / 2, 0)
				card.b.CFrame = CFrame.lookAt(p1, p1 + d1) * CFrame.Angles(0, math.pi / 2, 0)
				card.beam.CurveSize0, card.beam.CurveSize1 = far / 3, far / 3
				card.beam.Width0 = wide * (1 - 0.6 * (i - 1) / parts)
				card.beam.Width1 = wide * (1 - 0.6 * i / parts)
			end
		end
		return t > stop + long
	end)
end
-- a picture of her made of light: stays where she was. It swells a little and goes when `stop` comes
local function shadow(job: Job, me: { Limb }, at: number, stop: number, fade: number, tone: Color3, clear: number)
	Runner.at(job, at, function()
		local home = Instance.new("Model")
		home.Name = "Shadow"
		home:SetAttribute("Film", true) -- the film draws it in full dress
		home.Parent = job.model
		local copy: { { part: Part, size: Vector3 } } = {}
		for i, limb in me do
			copy[i] = { part = Build.part(home, limb.at(), limb.size, { Color = tone, Transparency = clear }), size = limb.size }
		end
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local gone = seg(t, stop, stop + fade)
			for _, one in copy do
				one.part.Transparency = clear + (1 - clear) * gone + 0.05 * math.sin(t * 50 + one.size.X * 9) * (1 - gone)
				one.part.Size = one.size * (1 + 0.12 * gone)
			end
			if gone >= 1 then
				home:Destroy()
				return true
			end
			return false
		end)
	end)
end
-- a blow or a start: splinters of light, a halo, a thin ring that stands upright
local function hit(job: Job, p: Vector3, at: number, size: number, tone: Color3, life: number, turn: number, deep: number?)
	local home = Build.anchor(job.model, CFrame.new(p))
	burst(job, home, at, 1, "volt_hit", { Name = "Hit", Lifetime = NumberRange.new(life), Speed = NumberRange.new(0), Rotation = NumberRange.new(turn), RotSpeed = NumberRange.new(6), Color = Build.cs(WHITE), LightEmission = 0.8, Brightness = 1.6, Size = Build.ns({ 0, size * 0.25 }, { math.min(0.5, 0.05 / life), size * 0.5 }, { 1, size * 0.56 }), Transparency = Build.ns({ 0, 0 }, { 0.6, 0.15 }, { 1, 1 }), ZOffset = deep or 1.8 })
	burst(job, home, at, 1, "glow_soft", { Name = "Halo", Lifetime = NumberRange.new(life), Speed = NumberRange.new(0), Color = Build.cs(tone), LightEmission = 0.95, Size = Build.ns({ 0, size * 0.55 }, { 0.3, size * 0.42 }, { 1, size * 0.3 }), Transparency = Build.ns({ 0, 0.25 }, { 0.4, 0.55 }, { 1, 1 }), ZOffset = deep or 1.2 })
end
local function sparks(k: number, speed: number, spread: number, size: number, life: number, fall: number): { [string]: any }
	return { Name = "Sparks", EmissionDirection = FRONT, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(speed * 0.3 * k, speed * k), SpreadAngle = Vector2.new(spread, spread), Drag = 1.6, Acceleration = v3(0, -fall * k, 0), Lifetime = NumberRange.new(life * 0.4, life), Size = Build.ns({ 0, size * 3 * k }, { 1, 0.04 * k }), Color = Build.cs({ 0, WHITE }, { 0.25, PALE }, { 0.6, MAGENTA }, { 1, DEEP }), LightEmission = 0.85, Brightness = 1.6, Transparency = Build.ns(0), ZOffset = 0.6 }
end

------------------------------------------------------------------------------------------------ run
function Speed.build(job: Job, ctx: any)
	local k: number = ctx.scale or 1
	local phone = not Quality.allows(2)
	local rng = Random.new(ctx.seed or 5)
	local cf: CFrame = ctx.cf or CFrame.identity
	local here = cf.Position
	local dir = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local there: Vector3 = ctx.target or here + dir * Speed.REACH * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		dir = flat.Unit
	end
	local side = dir:Cross(UP)
	setFloor(job, there.Y)
	local floor = there.Y
	local me, foe = limbs(ctx.character, CFrame.lookAt(here, here + dir), k), limbs(ctx.targetCharacter, CFrame.lookAt(there, here), k)
	local T = Speed.TIMES
	local SLOW, GO, EXIT, STOP, LATE, BOOM, LANDS = T.slow, T.go, T.exit, T.stop, T.late, T.boom, T.lands
	local rh, lh = find(me, "RightHand", "RightLowerArm", "Right Arm"), find(me, "LeftHand", "LeftLowerArm", "Left Arm")
	local rf, lf = find(me, "RightFoot", "RightLowerLeg", "Right Leg"), find(me, "LeftFoot", "LeftLowerLeg", "Left Leg")
	local chest, head = find(me, "UpperTorso", "Torso"), find(me, "Head")
	local his = find(foe, "UpperTorso", "Torso")
	local function on(limb: Limb, x: number, y: number, z: number): () -> Vector3
		return function(): Vector3
			return limb.at() * v3(limb.size.X * x, limb.size.Y * y, limb.size.Z * z)
		end
	end
	local soleR, soleL = on(rf, 0, -0.5, 0), on(lf, 0, -0.5, 0)
	local function low(p: Vector3, y: number): Vector3
		return v3(p.X, floor + y * k, p.Z)
	end

	-- 1. it wakes up in her shoes: little arcs climb the legs, fingers of light feel their way over the ground, the nearer the start the more
	for i = 1, if phone then 2 else 6 do
		local foot = if i % 2 == 0 then rf else lf
		local turn, wind = rng:NextNumber(0, 6.283), 2.2 + 0.5 * (i % 3)
		local born = 0.06 + 0.07 * i
		jump(job, born, GO + 0.03, 20, if phone then 4 else 7, 1 + (i % 2), 0.55 * k, 0.5, rng, 0.05, function(x: number, t: number): Vector3
			local from, to = foot.at().Position - UP * 0.2 * k, chest.at().Position
			local high = x * (0.35 + 0.65 * seg(t, born, GO))
			local p = from:Lerp(to, high)
			local a = turn + x * wind * 2.4 + t * 5
			local r = (0.62 + 0.10 * math.sin(x * 11 + turn)) * k
			return p + v3(math.cos(a) * r + rng:NextNumber(-0.08, 0.08), 0, math.sin(a) * r)
		end)
	end
	for i = 1, if phone then 3 else 9 do
		local turn, far = 6.283 * i / 9 + rng:NextNumber(-0.3, 0.3), rng:NextNumber(1.6, 3.8) * k
		local born = 0.24 + 0.045 * i
		local foot = if i % 2 == 0 then soleR else soleL
		jump(job, born, GO + 0.10, 15, 2, if i % 3 == 0 then 2 else 1, 0.75 * k, 0.1, rng, 0.05, function(x: number, t: number): Vector3
			local go = far * x * seg(t, born, born + 0.2) * (0.6 + 0.4 * rng:NextNumber())
			return low(foot(), 0.12) + v3(math.cos(turn + 0.4 * x * math.sin(t * 9 + i)) * go, 0, math.sin(turn + 0.4 * x * math.sin(t * 9 + i)) * go)
		end)
	end
	local web, scorch, pool = plane(job, "volt_web", 0.8, 0.03), plane(job, "volt_scorch", 0, 0.01), plane(job, "glow_soft", 0.9, 0.0)
	local start: Vector3? = nil
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < GO then
			start = low((soleR() + soleL()) / 2, 0.05)
		end
		local p = start or here
		local lie = CFrame.new(p) * CFrame.Angles(0, 0.7, 0)
		local wake = seg(t, 0.28, GO)
		local size = (1.2 + 3.6 * wake + 5.4 * Motion.outCubic(seg(t, GO, GO + 0.14))) * k
		web(lie * CFrame.new(0, 0.02, 0), size, size, WHITE, if t < 0.28 then 1 elseif t < GO then 0.75 - 0.6 * wake + 0.2 * math.sin(t * 44) * math.sin(t * 17) else seg(t, GO + 0.06, GO + 0.9))
		scorch(lie, size, size, WHITE, if t < GO then 1 else 0.05 + 0.95 * smooth(seg(t, LATE + 0.6, Speed.LIFE - 0.3)))
		pool(lie * CFrame.new(0, 0.03, 0), size * 1.5, size * 1.5, MAGENTA, 1 - 0.34 * wake * (1 - seg(t, GO + 0.05, GO + 0.6)))
		return t > Speed.LIFE - 0.25
	end)
	for i = 0, if phone then 2 else 6 do -- grit is lifted off the ground and stays there
		local field = Build.anchor(job.model, CFrame.new(here + UP * 0.1 * k))
		field.Size = v3(5, 0.2, 4) * k
		burst(job, field, 0.14 + 0.08 * i, if phone then 3 else 6, "disc_glow", { Name = "Rising", EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(2 * k, 9 * k), SpreadAngle = Vector2.new(14, 14), Drag = 5, Lifetime = NumberRange.new(1.0, 2.2), Size = Build.ns({ 0, 0 }, { 0.1, 0.10 * k, 0.05 * k }, { 0.8, 0.07 * k }, { 1, 0 }), Color = Build.cs(if i % 3 == 0 then ICE elseif i % 3 == 1 then MAGENTA else VIOLET), LightEmission = 0.9, Transparency = Build.ns({ 0, 0 }, { 0.8, 0.1 }, { 1, 1 }) })
	end
	-- the time of the others: colours go back a little, she and the lightning keep theirs
	Screen.hold(job, SLOW, LATE - 0.04, 0.28, -0.05, 0.10, -0.42)

	-- 2. off she goes
	local from = low(here, 0.2)
	hit(job, from + UP * 0.3 * k, GO, 6.5 * k, MAGENTA, 0.26, 20)
	ring(job, from, GO, "ring_wave", 0.8 * k, 12 * k, 0.42, PALE, 0.7, 0.2)
	ring(job, from + UP * 0.05 * k, GO + 0.02, "ring_wind", 0.8 * k, 16 * k, 0.75, rgb(214, 196, 236), 0.2, 0.35)
	local kickOff = Build.anchor(job.model, CFrame.lookAt(from, from - dir * 4 + UP * 1.6))
	burst(job, kickOff, GO, if phone then 10 else 34, "spark_streak", sparks(k, 40, 24, 0.24, 0.6, 30))
	for i = 1, if phone then 2 else 5 do
		cloud(job, from + side * rng:NextNumber(-0.8, 0.8) * k, GO + 0.01 * i, 1, rng:NextNumber(1.2, 2.0) * k, 0.9, (-dir * rng:NextNumber(6, 13) + UP * 2 + side * rng:NextNumber(-3, 3)) * k, { Color = Build.cs(rgb(216, 196, 236)), Transparency = Build.ns({ 0, 0.35 }, { 1, 1 }) })
	end
	for i = 0, 1 do -- two rings of pressed air stand in her way
		local hoop = plane(job, "ring_thin", 0.9, 0.4)
		local born = GO + 0.07 + 0.09 * i
		local place: CFrame? = nil
		Runner.every(job, function(j: Job): boolean?
			local q = seg(j.t, born, born + 0.42)
			if q > 0 and not place then
				local p = chest.at().Position
				place = CFrame.fromMatrix(p, side, UP) -- the picture lies in XZ of this frame: upright, across her way
			end
			if place then
				local size = (1.6 + 5.4 * Motion.outCubic(q)) * k
				hoop(place * CFrame.Angles(math.pi / 2, 0, 0), size, size, if i == 0 then PALE else VIOLET, 0.15 + 0.85 * q)
			end
			return q >= 1
		end)
	end
	Screen.kick(job, GO, 0.9, 0.3, here, 70 * k)

	-- 3. the run: every hand, every foot and the head draw their own lightning, they swing on the way like she did
	local AWAY = EXIT + 0.34
	local marks: { { () -> Vector3 } } = { { on(rh, 0, -0.3, 0), on(rh, 0, -0.5, 0.4) }, { on(lh, 0, -0.3, 0), on(lh, 0, -0.5, 0.4) }, { soleR, on(rf, 0, 0, 0.5) }, { soleL, on(lf, 0, 0, 0.5) } }
	for i, mark in marks do
		strand(job, GO + 0.02 * i, AWAY, 15, if phone then 5 else 8, if i % 2 == 0 then 2 else 1, (if i > 2 then 1.5 else 1.35) * k, 0.20 * k, 0.6, rng, mark[1])
		if not phone then
			strand(job, GO + 0.02 * i, AWAY, 19, 8, 1 + i % 3, 0.75 * k, 0.55 * k, 0.4, rng, mark[2])
		end
	end
	if not phone then
		strand(job, GO + 0.03, AWAY, 13, 8, 1, 1.5 * k, 0.24 * k, 0.5, rng, on(chest, 0, 0.1, 0.4))
		strand(job, GO + 0.05, AWAY, 16, 7, 3, 0.9 * k, 0.35 * k, 0.5, rng, on(head, 0, 0.4, 0.4))
	end
	band(job, GO, AWAY + 0.1, 0.62, if phone then 5 else 9, 3.4 * k, 0.42, MAGENTA, DEEP, on(chest, 0, 0, 0.3))
	band(job, GO, AWAY + 0.1, 0.42, if phone then 4 else 7, 1.5 * k, 0.30, rgb(255, 120, 226), VIOLET, function(): Vector3
		return (soleR() + soleL()) / 2 + UP * 0.6 * k
	end)
	local around = Build.light(Build.anchor(job.model, CFrame.new(here)), rgb(255, 110, 224), 0, 13 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t;
		(around.Parent :: Part).CFrame = CFrame.new(chest.at().Position + UP * 0.6 * k)
		around.Brightness = (0.9 * seg(t, 0.1, GO) + 0.9 * seg(t, GO, GO + 0.1)) * (1 - seg(t, STOP, STOP + 0.6)) * (0.88 + 0.12 * math.sin(t * 61)) + 0.35 * seg(t, STOP, STOP + 0.4) * (1 - seg(t, 5.6, 6.5))
		return t > 6.5
	end)
	-- her feet throw up dust and sparks at every step
	local wasLow = { false, false }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < GO + 0.12 then
			return false
		end
		if t < EXIT then
			for i, sole in { soleR, soleL } do
				local p = sole()
				local down = p.Y - floor < 0.55 * k
				if down and not wasLow[i] then
					local ground = low(p, 0.1)
					ring(job, ground, t, "ring_thin", 0.5 * k, 3.4 * k, 0.5, if i == 1 then MAGENTA else VIOLET, 0.9, 0.2)
					burst(job, Build.anchor(job.model, CFrame.lookAt(ground, ground + UP * 2 + v3(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1)))), t, if phone then 3 else 8, "spark_streak", sparks(k, 13, 60, 0.13, 0.5, 14))
					burst(job, Build.anchor(job.model, CFrame.new(ground + UP * 0.3 * k)), t, 1, "volt_skin", { Name = "Step", Color = Build.cs(WHITE), Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Rotation = NumberRange.new(0, 360), Size = Build.ns(1.1 * k, 1.6 * k), LightEmission = 0.9, Brightness = 1.6, Transparency = Build.ns(0, 0.6), ZOffset = 0.8, FlipbookLayout = GRID, FlipbookMode = ONCE })
				end
				wasLow[i] = down
			end
		end
		return t >= EXIT
	end)
	for i, at in { GO + 0.22, GO + 0.44, GO + 0.68, GO + 0.94, GO + 1.2 } do
		if not phone or i % 2 == 1 then
			shadow(job, me, at, at + 0.10, 0.42, MAGENTA:Lerp(DEEP, (i - 1) / 5), 0.55)
		end
	end

	-- the way she took: one long dim bolt that stays in the air. Later it is the lightning that comes too late
	local way: Way = {}
	local home = Build.anchor(job.model, CFrame.identity)
	local MANY = if phone then 22 else 44
	local long: { { draw: Piece, hot: Piece? } } = {}
	for i = 1, MANY do
		local kind = PIECES[if i % 4 == 0 then 2 else 1]
		long[i] = { draw = piece(home, kind[i % #kind + 1], 0.3), hot = if phone then nil else piece(home, PIECES[if i % 5 == 0 then 3 else 2][i % 2 + 1], 0.2) }
	end
	local step = 98 / MANY * k
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < GO then
			return false
		end
		if t < STOP then
			local p = chest.at().Position + UP * 0.2 * k
			local n = #way
			if n == 0 or ((p - way[n].p).Magnitude > step and n <= MANY) then
				table.insert(way, { t = t, p = p + v3(rng:NextNumber(-0.4, 0.4), rng:NextNumber(-0.7, 0.7), rng:NextNumber(-0.4, 0.4)) * k })
			end
		end
		local n = #way - 1
		local front = seg(t, LATE, LATE + 0.26) * (n + 6) -- so far the lightning has come
		for i = 1, math.min(n, MANY) do
			local one = long[i]
			local age = t - way[i + 1].t
			local clear, wide = 1, 0.8
			if t < LATE then
				clear = 0.45 + 0.35 * seg(age, 0.1, 0.8) + (if rng:NextNumber() < 0.04 then -0.35 else 0) -- it glimmers, now and then a piece lights up
			else
				local behind = front - i
				if behind < 0 then
					clear = 0.72
				else
					clear = math.clamp(0.0 + (behind / 15) ^ 1.5, 0, 1)
					clear = math.max(clear, seg(t, BOOM + 0.04, BOOM + 0.3))
					wide = 2.1 - 0.05 * math.min(20, behind)
				end
			end
			one.draw(way[i].p, way[i + 1].p, wide * k, clear)
			if one.hot then
				one.hot(way[i + 1].p, way[i].p, wide * 1.7 * k, if t >= LATE and front > i then math.clamp(clear + 0.1, 0, 1) else 1)
			end
		end
		return t > BOOM + 0.35
	end)

	-- 4. five blows. Everything they knock loose stops in the air
	local tones = { rgb(90, 144, 255), rgb(138, 108, 255), rgb(190, 96, 255), rgb(226, 88, 236), rgb(255, 79, 214) }
	local limb5 = { rf, rh, lh, rf, rh }
	local spots: { Vector3 } = {}
	for i, at in T.blows do
		shadow(job, me, at + 0.02, LATE + 0.02 + 0.075 * (i - 1), 0.14, tones[i], 0.42)
		Runner.at(job, at, function()
			local fist = limb5[i].at().Position
			local mid = his.at().Position + UP * (if i == 5 then 1.3 elseif i == 1 then -0.4 else 0.2) * k
			local p = fist:Lerp(mid, 0.45)
			spots[i] = p
			local out = (mid - fist)
			out = if out.Magnitude > 0.1 then out.Unit else dir
			hit(job, p, 0, (3.4 + 0.3 * i) * k, tones[i], 0.34, 47 * i)
			local back = Build.anchor(job.model, CFrame.lookAt(p, p + out))
			-- fast for a moment, then the air holds them: long life, very much drag
			burst(job, back, 0, if phone then 5 else 14, "spark_streak", { Name = "Held", EmissionDirection = FRONT, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(14 * k, 46 * k), SpreadAngle = Vector2.new(46, 46), Drag = 11, Lifetime = NumberRange.new(LATE - at + 0.02, LATE - at + 0.35), Size = Build.ns({ 0, 0.62 * k, 0.2 * k }, { 0.12, 0.34 * k, 0.12 * k }, { 0.9, 0.26 * k, 0.08 * k }, { 1, 0 }), Color = Build.cs({ 0, WHITE }, { 0.1, PALE }, { 1, tones[i] }), LightEmission = 0.8, Brightness = 1.5, Transparency = Build.ns(0, 0.1), ZOffset = 0.6 })
			local hoop = plane(job, "ring_thin", 0.9, 0.5)
			local right = out:Cross(UP)
			local stand = CFrame.fromMatrix(p + out * 0.4 * k, right.Unit, out) -- lies across the blow
			Runner.every(job, function(j: Job): boolean?
				local q = seg(j.t, at, at + 0.30)
				local size = (0.8 + (2.8 + 0.3 * i) * Motion.outCubic(q)) * k
				local gone = seg(j.t, LATE, LATE + 0.15)
				hoop(stand, size, size, tones[i]:Lerp(WHITE, 0.4 * (1 - q)), 0.1 + 0.42 * q + 0.48 * gone)
				return gone >= 1
			end)
		end)
		Screen.kick(job, at, 0.22 + 0.06 * i, 0.12, there, 50 * k)
	end
	ring(job, low(there, 0.12), T.blows[1], "ring_wind", 3 * k, 15 * k, 1.1, rgb(220, 190, 255), 0.4, 0.3)
	local gale = plane(job, "ring_wind", 0.6, 0.02) -- the wind of her lap lies round him on the floor and hardly moves any more
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local q = seg(t, GO + 0.75, T.blows[1])
		gale(CFrame.new(low(there, 0.09)) * CFrame.Angles(0, -t * (2.4 - 2.2 * seg(t, 2.2, 3.1)), 0), 9.6 * k, 9.6 * k, rgb(255, 150, 236), 1 - 0.5 * q * (1 - seg(t, LATE, LATE + 0.4)))
		return t > LATE + 0.45
	end)

	-- 5. on the brakes: two glowing tracks, sparks out of the soles, smoke
	for i, sole in { soleR, soleL } do
		local cards: { (CFrame, number, number, Color3, number) -> () } = {}
		local log: Way = {}
		local many = if phone then 5 else 11
		for n = 1, many do
			cards[n] = plane(job, "volt_track", 0.75, 0.04 + 0.002 * n)
		end
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < EXIT + 0.08 then
				return false
			end
			if t < STOP and #log <= many then
				local p = low(sole(), 0.07 + 0.006 * i)
				if #log == 0 or (p - log[#log].p).Magnitude > 7.4 / many * k then
					table.insert(log, { t = t, p = p })
				end
			end
			local tip = low(sole(), 0.07 + 0.006 * i)
			for n = 1, #log do
				local a = log[n].p
				local b = if n < #log then log[n + 1].p elseif t < STOP then tip else log[n].p
				local far = (b - a).Magnitude
				if n <= many and far > 0.05 then
					local cold = seg(t, log[n].t + 0.15, log[n].t + 2.6)
					cards[n](CFrame.lookAt((a + b) / 2, b), 0.95 * k, far * 1.06, WHITE:Lerp(rgb(150, 90, 230), cold), (if n == 1 then 0.35 else 0.05) + 0.95 * cold ^ 1.4)
				end
			end
			return t > EXIT + 3.4
		end)
		for n = 0, if phone then 4 else 13 do
			Runner.at(job, EXIT + 0.10 + 0.036 * n, function(j: Job)
				local p = low(sole(), 0.15)
				local fade = 1 - n / 16
				burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + dir * 3 + UP * 1.5 + side * rng:NextNumber(-1.4, 1.4))), 0, math.ceil((if phone then 2 else 5) * fade), "spark_streak", sparks(k, 34 * fade + 8, 16, 0.17, 0.5, 40))
				if n % 3 == i % 3 then
					cloud(job, p, 0, 1, rng:NextNumber(1.0, 1.7) * k, 1.1, (dir * 4 * fade + UP * 1.6 + side * rng:NextNumber(-2, 2)) * k, { Color = Build.cs(rgb(206, 178, 232)), Transparency = Build.ns({ 0, 0.4 }, { 1, 1 }) })
				end
			end)
		end
	end
	for i = 1, if phone then 1 else 3 do -- a rest of it plays round her until the end
		jump(job, STOP - 0.3 + 0.2 * i, 5.9 - 0.2 * i, 13, 4, 1 + i % 2, 0.42 * k, 0.5, rng, 0.25, function(x: number, t: number): Vector3
			if math.noise(t * 4.1, i * 7) < 0.02 then
				return low(here, -4)
			end
			local p = chest.at().Position:Lerp((if i % 2 == 0 then soleR() else soleL()), x)
			local a = x * 7 + i * 2.1 + t * 3
			return p + v3(math.cos(a), 0, math.sin(a)) * 0.8 * k
		end)
	end

	-- 6. the lightning is late: along her whole way, then blow after blow, then all of it
	local function heart(): Vector3
		return his.at().Position + UP * 0.3 * k
	end
	for i = 1, 5 do
		local at = LATE + 0.02 + 0.075 * (i - 1)
		local a, b = rng:NextNumber(-0.7, 0.7), rng:NextNumber(-0.7, 0.7)
		jump(job, at, at + 0.13, 24, 3, if i % 2 == 0 then 2 else 1, 1.9 * k, 0.9, rng, 0, function(x: number): Vector3
			local goal = heart()
			local begin = (spots[i] or goal) + ((spots[i] or goal) - goal).Unit * 2.6 * k
			return begin:Lerp(goal, x) + v3(a, b, a) * (x * (1 - x) * 4) * 0.8 * k
		end)
		Runner.at(job, at, function()
			hit(job, (spots[i] or heart()):Lerp(heart(), 0.4), 0, (2.6 + 0.3 * i) * k, tones[i], 0.14, 31 * i)
			burst(job, Build.anchor(job.model, CFrame.lookAt(heart(), heart() + (heart() - (spots[i] or here)))), 0, if phone then 3 else 9, "spark_streak", sparks(k, 34, 40, 0.2, 0.5, 34))
		end)
	end
	Runner.at(job, BOOM, function()
		local c = heart()
		local ground = low(c, 0.12)
		hit(job, c, 0, 14 * k, MAGENTA, 0.34, 16, -2.2 * k) -- behind him: he stands dark in front of his own light
		hit(job, c, 0, 5 * k, PALE, 0.12, 60)
		burst(job, Build.anchor(job.model, CFrame.new(c)), 0, 1, "rays_burst", { Name = "Rays", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Rotation = NumberRange.new(40), Color = Build.cs(rgb(208, 112, 255)), LightEmission = 0.9, Size = Build.ns(4 * k, 8 * k), Transparency = Build.ns(0.45, 1), ZOffset = -2.4 * k })
		for i = 1, if phone then 5 else 9 do -- the whole charge leaves him on all sides, some of it runs into the ground
			local a = 6.283 * (i + rng:NextNumber(-0.3, 0.3)) / (if phone then 5 else 9)
			local d = (dir * math.cos(a) + side * math.sin(a) * 0.8 + UP * (0.15 + 0.9 * math.abs(math.sin(a * 1.3)))).Unit
			local far = rng:NextNumber(6, 12) * k
			local bend = v3(rng:NextNumber(-1, 1), rng:NextNumber(-0.6, 1), rng:NextNumber(-1, 1)) * 1.3 * k
			jump(job, BOOM + 0.012 * (i % 3), BOOM + 0.20 + 0.05 * (i % 4), 20, 4, 1 + i % 3, (if i % 3 == 1 then 3.4 else 2.2) * k, 0.8, rng, 0, function(x: number, t: number): Vector3
				local p = c + d * far * x * (0.55 + 0.45 * seg(t, BOOM, BOOM + 0.06)) + bend * math.sin(x * 5 + i)
				return if p.Y < floor + 0.15 then low(p, 0.15) else p
			end)
		end
		for i = 1, if phone then 4 else 10 do
			local a = 6.283 * i / (if phone then 4 else 10) + rng:NextNumber(-0.25, 0.25)
			local far = rng:NextNumber(4, 9) * k
			jump(job, BOOM + 0.03, BOOM + 0.26 + 0.05 * (i % 3), 18, 3, 1 + i % 2, 1.5 * k, 0.2, rng, 0.05, function(x: number, t: number): Vector3
				local b = a + 0.35 * math.sin(x * 6 + i)
				return ground + (dir * math.cos(b) + side * math.sin(b)) * far * x * (0.4 + 0.6 * seg(t, BOOM + 0.03, BOOM + 0.14))
			end)
		end
		ring(job, ground, 0, "ring_wave", 2 * k, 22 * k, 0.5, PALE, 0.7, 0.1)
		ring(job, ground + UP * 0.04 * k, 0, "ring_wind", 2 * k, 28 * k, 0.9, rgb(226, 190, 255), 0.3, 0.3)
		local mark, glow, light = plane(job, "volt_scorch", 0, 0.012), plane(job, "volt_web", 0.8, 0.03), plane(job, "glow_soft", 0.9, 0)
		local lie = CFrame.new(low(c, 0.06)) * CFrame.Angles(0, 2.1, 0)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local size = (4 + 10 * Motion.outCubic(seg(t, BOOM, BOOM + 0.12))) * k
			mark(lie, size, size, WHITE, 0.05 + 0.95 * smooth(seg(t, 5.7, 6.5)))
			glow(lie * CFrame.new(0, 0.02, 0), size, size, WHITE, seg(t, BOOM + 0.08, BOOM + 1.3))
			light(lie * CFrame.new(0, 0.03, 0), size * 1.3, size * 1.3, MAGENTA, 0.35 + 0.65 * seg(t, BOOM, BOOM + 0.8))
			return t > 6.55
		end)
		local lamp = Build.light(Build.anchor(job.model, CFrame.new(c + UP * 1.2 * k)), rgb(255, 150, 236), 0, 34 * k)
		Runner.every(job, function(j: Job): boolean?
			local q = seg(j.t, BOOM, BOOM + 0.55)
			lamp.Brightness = 4.2 * (1 - q) ^ 2
			return q >= 1
		end)
		burst(job, Build.anchor(job.model, CFrame.lookAt(c, c + UP)), 0, if phone then 16 else 52, "spark_streak", sparks(k, 58, 130, 0.30, 0.95, 40))
		for i = 1, if phone then 5 else 14 do
			local size = rng:NextNumber(0.18, 0.5) * k
			local a = rng:NextNumber(0, 6.283)
			local out = dir * math.cos(a) + side * math.sin(a)
			local stone = Build.part(job.model, CFrame.new(ground), v3(size, size * 0.65, size * 0.9), { Color = Color3.fromRGB(94, 88, 132), Material = Enum.Material.Slate, Transparency = 1 })
			fling(job, BOOM + 0.01, stone, ground + out * rng:NextNumber(0.4, 1.4) * k, (out * rng:NextNumber(5, 13) + UP * rng:NextNumber(12, 27)) * k, floor + size * 0.3, v3(rng:NextNumber(-10, 10), rng:NextNumber(-10, 10), 0), 1.95, function(part: BasePart, age: number)
				part.Transparency = if age < 0 then 1 else 0
				part.Color = rgb(255, 130, 230):Lerp(rgb(94, 88, 132), math.clamp(age * 2.4, 0, 1))
			end)
		end
		for i = 1, if phone then 4 else 11 do
			local a = 6.283 * i / 11 + rng:NextNumber(-0.2, 0.2)
			cloud(job, ground + (dir * math.cos(a) + side * math.sin(a)) * 0.8 * k + UP * 0.6 * k, 0.02, 1, rng:NextNumber(1.6, 2.7) * k, 1.3, ((dir * math.cos(a) + side * math.sin(a)) * rng:NextNumber(8, 15) + UP * rng:NextNumber(1, 5)) * k, { Color = Build.cs({ 0, rgb(236, 190, 244) }, { 0.4, rgb(176, 150, 204) }, { 1, rgb(120, 108, 156) }), Transparency = Build.ns({ 0, 0.2 }, { 1, 1 }) })
		end
	end)
	for i = 0, if phone then 5 else 13 do -- it still crawls over him while he flies and lies there
		Runner.at(job, BOOM + 0.05 + 0.10 * i, function()
			local p = foe[(i * 5) % #foe + 1].at().Position
			burst(job, Build.anchor(job.model, CFrame.new(p)), 0, 1, "volt_skin", { Name = "Crawl", Color = Build.cs(WHITE), Lifetime = NumberRange.new(0.12, 0.22), Speed = NumberRange.new(0), Rotation = NumberRange.new(0, 360), Size = Build.ns(1.2 * k, 1.7 * k), LightEmission = 0.9, Brightness = 1.7, Transparency = Build.ns(0, 0.3), ZOffset = 1.2, FlipbookLayout = GRID, FlipbookMode = ONCE })
		end)
	end
	for i = 0, if phone then 2 else 6 do -- glowing dust sinks down
		local air = Build.anchor(job.model, CFrame.new(there + UP * 5 * k))
		air.Size = v3(10, 5, 7) * k
		burst(job, air, BOOM + 0.06 + 0.10 * i, if phone then 4 else 9, "disc_glow", { Name = "Dust", EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(1 * k, 4 * k), SpreadAngle = Vector2.new(60, 60), Drag = 1, Lifetime = NumberRange.new(0.8, 1.5), Size = Build.ns({ 0, 0 }, { 0.15, 0.13 * k, 0.06 * k }, { 1, 0 }), Color = Build.cs({ 0, PALE }, { 0.4, if i % 2 == 0 then MAGENTA else VIOLET }, { 1, DEEP }), LightEmission = 0.9, Transparency = Build.ns(0, 0.3) })
	end
	Runner.at(job, LANDS, function()
		local p = low(his.at().Position, 0.12)
		ring(job, p, 0, "ring_wind", 1 * k, 9 * k, 0.6, rgb(206, 190, 226), 0.1, 0.35)
		for i = 1, if phone then 2 else 5 do
			cloud(job, p, 0, 1, rng:NextNumber(1.1, 1.8) * k, 0.9, (dir * math.cos(i * 1.3) * 6 + side * math.sin(i * 1.3) * 5 + UP * 1.6) * k, { Color = Build.cs(rgb(172, 158, 196)), Transparency = Build.ns({ 0, 0.4 }, { 1, 1 }) })
		end
	end)
	Screen.pulse(job, BOOM, 0.32, rgb(255, 224, 250), 0.12, 0.14, 0.1)
	Screen.kick(job, BOOM + 0.01, 1.7, 0.6, there, 90 * k)
	Screen.kick(job, LANDS, 0.4, 0.2, there, 50 * k)
	Sounds.at(job, 0, "speed_run", Build.anchor(job.model, CFrame.new(there + UP * 3 * k)), 1, 170 * k)
end

return Speed
