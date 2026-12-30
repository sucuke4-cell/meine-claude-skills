--!strict
-- Arts: three more KINDS of effects. Each one has its own material, its own rhythm and its own way to end.
--   sand    = real grains: three waves rear up one after the other, bend over, let go at the tip and pour down
--   gravity = stones rise and circle, everything falls in, nothing at all for a moment, then it comes back
--   light   = seal, shafts from above one after the other, feathers. Stays under white, so its edges can be read
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: 9 studs in front). (smoke, wind and cloth moved to Veils.luau.)
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Sounds = require(script.Parent.Sounds)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local ACROSS = Enum.ParticleOrientation.VelocityPerpendicular

local Arts = {}
Arts.LIFE = { sand = 2.3, gravity = 2.9, light = 3.4 }

local function seg(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function smooth(x: number): number
	return x * x * (3 - 2 * x)
end

-- a glowing or plain picture that lies in the XZ plane of a CFrame and can be moved every frame (top edge = -Z)
local function disc(job: Job, name: string, emission: number, z: number): (CFrame, number, Color3, number) -> ()
	local holder = Build.anchor(job.model, CFrame.identity)
	local a, b = Build.attachment(holder), Build.attachment(holder)
	local beam = Build.beam(holder, a, b, { TextureName = name, TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 1, LightEmission = emission, ZOffset = z, Enabled = false })
	local flat = CFrame.fromMatrix(Vector3.zero, Vector3.zAxis, Vector3.xAxis, Vector3.yAxis)
	return function(cf: CFrame, size: number, color: Color3, transparency: number)
		beam.Enabled = transparency < 0.985 and size > 0.02
		if beam.Enabled then
			holder.CFrame = cf
			a.CFrame, b.CFrame = CFrame.new(0, 0, -size / 2) * flat, CFrame.new(0, 0, size / 2) * flat
			beam.Width0, beam.Width1 = size, size
			beam.Color = ColorSequence.new(color)
			beam.Transparency = NumberSequence.new(math.clamp(transparency, 0, 1))
		end
	end
end

local function shoot(job: Job, e: ParticleEmitter, at: number, n: number)
	if at <= 0 then
		e:Emit(n)
		return
	end
	Runner.at(job, at, function()
		e:Emit(n)
	end)
end

local function sand(job: Job, k: number, here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local bright, warm, deep = rgb(255, 222, 158), rgb(236, 184, 112), rgb(168, 112, 66)
	local fwd = (there - here).Unit
	local side = fwd:Cross(UP)
	local far = (there - here).Magnitude / k
	-- the picture stands in the plane that contains the way of the wave, so it leans forward from both sides
	local function wave(at: number, p: Vector3, size: number, life: number, name: string, tint: Color3, yaw: number, z: number)
		local n = (CFrame.fromAxisAngle(UP, yaw) * side).Unit
		local x = UP:Cross(n).Unit
		local holder = Build.part(job.model, CFrame.fromMatrix(p + UP * 0.895 * size * k, x, n), Vector3.one * 0.1, { Transparency = 1 })
		shoot(job, Build.emitter(holder, { Name = "Wave", TextureName = name, Orientation = ACROSS, Speed = NumberRange.new(0.02), Lifetime = NumberRange.new(life), Rotation = NumberRange.new(Arts.SAND_TURN), Size = Build.ns(size * k), Color = Build.cs({ 0, tint:Lerp(bright, 0.3) }, { 1, tint }),
			LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.93, 0 }, { 1, 0.6 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = z }), at, 1)
	end
	local W = { { 0.27, 1.6, 0 }, { 0.54, 2.6, 0.13 }, { 1.0, 4.7, 0.27 } } -- place on the way, half size, start
	for i, w in W do
		local p = here + fwd * (far * w[1] - 0.25 * w[2]) * k
		local life = 0.95 + 0.14 * i
		wave(w[3], p - side * 0.55 * k, w[2] * 1.08, life * 1.04, if i % 2 == 0 then "sand_wave_a" else "sand_wave_b", deep, -0.2, 0)
		wave(w[3] + 0.02, p, w[2], life, if i % 2 == 0 then "sand_wave_b" else "sand_wave_a", warm, 0.08, 0.8)
		if not phone then
			wave(w[3] + 0.05, p + side * 0.85 * k + fwd * 0.5 * k, w[2] * 0.62, life * 0.92, if i % 2 == 0 then "sand_wave_a" else "sand_wave_b", warm:Lerp(bright, 0.35), 0.28, 1.8)
		end
		-- grains thrown up at the foot, and low dust that stays a moment longer
		local low = Build.part(job.model, CFrame.lookAt(p + UP * 0.2 * k, p + UP * 1.6 * k + fwd), v3(1, 0.4, 0.4) * w[2] * k, { Transparency = 1 })
		shoot(job, Build.emitter(low, { Name = "Grains", TextureName = "pixel", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(8 * k, (11 + 5 * w[2]) * k), SpreadAngle = Vector2.new(34, 34), Acceleration = Vector3.new(0, -46 * k, 0), Lifetime = NumberRange.new(0.4, 0.85), Size = Build.ns({ 0, 0.05 * k, 0.02 * k }, { 1, 0.04 * k }), Color = Build.cs(bright), LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.8, 0 }, { 1, 1 }), RotSpeed = NumberRange.new(-300, 300), ZOffset = 1 }), w[3] + 0.02, Quality.count(26, 10))
		for q = 1, if phone then 1 else 3 do
			local out = (fwd * rng:NextNumber(-0.4, 1) + side * rng:NextNumber(-1, 1)).Unit
			local h = Build.part(job.model, CFrame.lookAt(p + UP * 0.4 * k, p + UP * 0.5 * k + out), Vector3.one * 0.1, { Transparency = 1 })
			shoot(job, Build.emitter(h, { Name = "Dust", TextureName = if q == 2 then "smoke_curl_a" else "smoke_curl_b", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(6 * k), Drag = 2.6, Lifetime = NumberRange.new(0.8 + 0.1 * i), Rotation = NumberRange.new(rng:NextNumber(0, 90)), Size = Build.ns(w[2] * 0.36 * k), Color = Build.cs(warm:Lerp(bright, 0.5)),
				LightEmission = 0, Transparency = Build.ns(0.25), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 1.8 }), w[3] + 0.06 + 0.05 * q, 1)
		end
		-- what lies there afterwards
		local patch = Build.card(job.model, CFrame.new(p + fwd * 0.5 * k + UP * (0.05 + 0.012 * i) * k) * CFrame.Angles(0, rng:NextNumber(-0.5, 0.5), 0), Vector2.one, "sand_patch", warm:Lerp(deep, 0.12), 1)
		Motion.animate(job, w[3], 0.5, Motion.outCubic, function(x: number)
			Build.cardSet(patch, Vector2.one * w[2] * (1 + 1.35 * x) * k, nil, 0)
		end)
		Motion.animate(job, job.life - 0.5, 0.45, Motion.linear, function(x: number)
			Build.cardSet(patch, nil, nil, x)
		end)
	end
	-- the last wave has gone over the target: sand runs off its head and arms in thin streams
	local top = Build.part(job.model, CFrame.new(there + UP * 3.3 * k), v3(3.4, 1.8, 2) * k, { Transparency = 1 })
	local run = Build.emitter(top, { Name = "RunOff", TextureName = "pixel", EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(0.5 * k, 2 * k), Acceleration = Vector3.new(0, -26 * k, 0), Lifetime = NumberRange.new(0.35, 0.5), Size = Build.ns(0.05 * k), Color = Build.cs(bright), LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.85, 0 }, { 1, 1 }), ZOffset = 1.2 })
	for i = 0, 6 do
		shoot(job, run, 1.15 + 0.07 * i, Quality.count(16 - 2 * i, 5))
	end
end
Arts.SAND_TURN = 0 -- turn of a picture that stands across its way so that its top is up

local function gravity(job: Job, k: number, _here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local amber, hot, cold = rgb(255, 158, 72), rgb(255, 226, 176), rgb(112, 150, 230)
	local PULL, EMPTY, BACK = 1.05, 1.5, 1.68 -- everything falls in | nothing | it comes back
	local c = there + UP * 3.9 * k
	local tilt = CFrame.new(c) * CFrame.Angles(0.30, 0, -0.24)
	local night: Color3 = rgb(2, 2, 6)
	local ball = Build.part(job.model, CFrame.new(c), Vector3.one * 0.05, { Shape = Enum.PartType.Ball, Material = Enum.Material.Neon, Color = night, Transparency = 1 })
	local function radius(t: number): number
		if t < PULL then
			return 1.28 * Motion.outBack(seg(t, 0.12, 0.6)) * (1 + 0.02 * math.sin(t * 30)) * k
		end
		local x = seg(t, PULL, EMPTY)
		return 1.28 * (1 + 0.28 * math.sin(math.pi * math.min(1, x * 1.35)) * (if x < 0.74 then 1 else 0)) * (1 - Motion.inCubic(seg(t, EMPTY - 0.2, EMPTY))) * k
	end
	local wide, near = disc(job, "accretion", 0.55, 0.05), disc(job, "accretion", 0.55, 0.1)
	local floorDark = Build.card(job.model, CFrame.new(there + UP * 0.06 * k), Vector2.one, "glow_soft", rgb(4, 4, 14), 1)
	-- the bent light always looks at the camera
	local eye = Build.part(job.model, CFrame.new(c), Vector3.one * 0.1, { Transparency = 1 })
	local lamp = Build.light(eye, amber, 0, 22 * k)
	local rim = {} -- the ring of light sits on the ball at every moment: its size is read from the same function (the ring in the picture has the radius 0.485 of the half side)
	for i = 0, 18 do
		table.insert(rim, { i / 18, radius(0.12 + (EMPTY - 0.12) * i / 18) / 0.475 })
	end
	shoot(job, Build.emitter(eye, { Name = "Lens", TextureName = "lens_ring", Speed = NumberRange.new(0), Lifetime = NumberRange.new(EMPTY - 0.12), Color = Build.cs(hot), LightEmission = 0.7, ZOffset = 2, Size = Build.ns(table.unpack(rim)), Transparency = Build.ns(0.05) }), 0.12, 1)
	shoot(job, Build.emitter(eye, { Name = "Lines", TextureName = "pull_lines", Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.62), Size = Build.ns(5.4 * k), Color = Build.cs(cold:Lerp(hot, 0.4)), LightEmission = 0.5, Transparency = Build.ns(0.25), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.2 }), 0.3, 1)
	shoot(job, Build.emitter(eye, { Name = "Lines2", TextureName = "pull_lines", Speed = NumberRange.new(0), Rotation = NumberRange.new(70), Lifetime = NumberRange.new(0.5), Size = Build.ns(6.6 * k), Color = Build.cs(hot), LightEmission = 0.5, Transparency = Build.ns(0.1), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.2 }), PULL - 0.06, 1)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local r = radius(t)
		local seen = smooth(seg(t, 0.2, 0.6)) * (1 - seg(t, EMPTY - 0.12, EMPTY - 0.02))
		ball.Size, ball.Transparency = Vector3.one * math.max(0.05, 2 * r), if t > 0.12 and t < EMPTY then 0 else 1
		local s = t * 3 + 9 * Motion.inCubic(seg(t, PULL - 0.1, EMPTY))
		local close = 1 - 0.75 * Motion.inCubic(seg(t, PULL + 0.05, EMPTY))
		wide(tilt * CFrame.Angles(0, -s * 0.7, 0), 9.4 * k * smooth(seg(t, 0.2, 0.7)) * close, amber, 1 - 0.75 * seen)
		near(tilt * CFrame.new(0, 0.03, 0) * CFrame.Angles(0, -s * 1.25 + 2, 0), 6.3 * k * smooth(seg(t, 0.2, 0.6)) * close, hot, 1 - 0.85 * seen)
		Build.cardSet(floorDark, Vector2.one * (6 + 9 * smooth(seg(t, 0, 0.6))) * k, nil, 1 - 0.75 * smooth(seg(t, 0, 0.5)) * (1 - seg(t, BACK, BACK + 0.1)))
		lamp.Brightness = 1.1 * seen + 2.4 * math.exp(-7 * math.max(0, t - BACK)) * (if t > BACK then 1 else 0)
		return false
	end)
	-- stones: tremble, rise, circle in the plane of the disc, get long when they fall in, come back in the other direction
	for i = 1, if phone then 12 else 24 do
		local a0 = i * 2.399
		local r0 = rng:NextNumber(3.0, 5.6)
		local big = (if i % 4 == 0 then rng:NextNumber(0.75, 1.05) else rng:NextNumber(0.25, 0.55)) * k
		local shape = v3(rng:NextNumber(0.8, 1.2), rng:NextNumber(0.6, 1), rng:NextNumber(0.8, 1.2)) * big
		local grey: Color3 = rgb(96, 100, 122):Lerp(rgb(58, 60, 82), rng:NextNumber())
		local stone = Build.part(job.model, CFrame.new(there), shape, { Material = Enum.Material.Slate, Color = grey, Transparency = 1 })
		local from = there + v3(math.cos(a0) * r0 * 0.95, 0.16, math.sin(a0) * r0 * 0.75) * k
		local late, tumble = rng:NextNumber(0, 0.28), v3(rng:NextNumber(-3, 3), rng:NextNumber(-3, 3), rng:NextNumber(-3, 3))
		local back = v3(math.cos(a0 * 1.7), rng:NextNumber(-0.05, 0.8), math.sin(a0 * 1.7)).Unit * rng:NextNumber(17, 34) * k
		local ground = there.Y + big * 0.36
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < PULL + 0.42 then
				local up = Motion.outCubic(seg(t, 0.1 + late, 0.85 + late))
				local q = seg(t, PULL + late * 0.5, PULL + 0.24 + late * 0.6)
				local a = a0 + 1.15 * math.max(0, t - 0.1 - late) + 2.6 * q ^ 2
				local r = r0 * k * (1 - q ^ 1.8)
				local h = (0.35 * math.sin(a0 * 5) * (1 - q)) * k
				local p = from:Lerp(tilt * v3(math.cos(a) * r, h, math.sin(a) * r), up)
				local long = 1 + 2.4 * q ^ 2
				local pulled = CFrame.lookAt(p, c)
				local turning = CFrame.new(p) * CFrame.Angles(tumble.X * up * t, tumble.Y * up * t + a0, tumble.Z * up * t)
				stone.CFrame = if q > 0 then turning:Lerp(pulled, math.min(1, q * 2)) else turning * CFrame.new(math.sin(t * 60 + i) * 0.03 * k * (1 - up), 0, 0)
				stone.Size = v3(shape.X / math.sqrt(long), shape.Y / math.sqrt(long), shape.Z * long) * (1 - 0.6 * q ^ 3)
				stone.Transparency = if q >= 1 then 1 else 1 - math.min(1, t / 0.1)
			elseif t < BACK then
				stone.Transparency = 1
			else
				local s = t - BACK
				local way = back * (1 - math.exp(-1.6 * s)) / 1.6
				local y = math.max(ground, c.Y + way.Y - 30 * k * s * s)
				local lying = seg(s, 0.45, 0.6)
				stone.Size = shape
				stone.CFrame = CFrame.new(c.X + way.X, y, c.Z + way.Z) * CFrame.Angles(tumble.X * 2.5 * s * (1 - lying * 0.9), tumble.Y * s, tumble.Z * 2.5 * s * (1 - lying * 0.9))
				stone.Transparency = seg(t, j.life - 0.3, j.life - 0.02)
			end
			return false
		end)
	end
	-- back: a point, one flat ring in the plane of the disc, one on the floor, dust, and the floor is broken
	shoot(job, Build.emitter(eye, { Name = "Point", TextureName = "glint_star4", Speed = NumberRange.new(0), Lifetime = NumberRange.new(BACK - EMPTY + 0.12), Size = Build.ns({ 0, 0 }, { 0.3, 0.7 * k }, { 0.6, 0.35 * k }, { 0.75, 3.2 * k }, { 1, 0 }), Color = Build.cs(hot), LightEmission = 0.8, Transparency = Build.ns(0), ZOffset = 1 }), EMPTY, 1)
	local ring, low, crack = disc(job, "ring_wave", 0.5, 0.2), disc(job, "ring_wind", 0.4, 0.2), Build.card(job.model, CFrame.new(there + UP * 0.08 * k) * CFrame.Angles(0, 1, 0), Vector2.one, "crack_web", rgb(20, 18, 34), 1)
	Motion.animate(job, BACK, 0.55, Motion.outCubic, function(x: number)
		local tr = if x >= 1 then 1 else 0.05 + 0.95 * x ^ 2
		ring(tilt, (2 + 15 * x) * k, amber:Lerp(hot, 1 - x), tr)
		low(CFrame.new(there + UP * 0.1 * k) * CFrame.Angles(0, x, 0), (3 + 13 * x) * k, hot, tr)
		Build.cardSet(crack, Vector2.one * (5 + 5 * x) * k, nil, 0.1)
	end)
	Motion.animate(job, job.life - 0.4, 0.38, Motion.linear, function(x: number)
		Build.cardSet(crack, nil, nil, 0.1 + 0.9 * x)
	end)
	-- light that was swallowed comes out again, and the dust of the floor rolls away in a closed ring
	shoot(job, Build.emitter(eye, { Name = "Sparks", TextureName = "spark_streak", Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(-90), Speed = NumberRange.new(24 * k, 62 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4.5, Lifetime = NumberRange.new(0.25, 0.6), Size = Build.ns({ 0, 1.5 * k, 0.6 * k }, { 1, 0.2 * k }), Color = Build.cs({ 0, hot }, { 1, amber }), LightEmission = 0.6, Transparency = Build.ns(0), ZOffset = 0.6 }), BACK, Quality.count(34, 14))
	local M = if phone then 7 else 15
	for i = 1, M do
		local a = i / M * 6.283
		local out = v3(math.cos(a), 0.05, math.sin(a))
		local size = rng:NextNumber(1.3, 2)
		local at = there + (out * 1.4 + UP * (0.35 * size + 0.1)) * k
		local h = Build.part(job.model, CFrame.lookAt(at, at + out), Vector3.one * 0.1, { Transparency = 1 })
		shoot(job, Build.emitter(h, { Name = "Dust", TextureName = if i % 2 == 0 then "smoke_curl_a" else "smoke_curl_b", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(rng:NextNumber(17, 23) * k), Drag = 3.4, Lifetime = NumberRange.new(rng:NextNumber(0.7, 1)), Rotation = NumberRange.new(a * 57), Size = Build.ns({ 0, size * 1.3 * k }, { 0.25, size * k }, { 1, size * k }), Color = Build.cs({ 0, rgb(236, 196, 160) }, { 0.3, rgb(140, 138, 168) }, { 1, rgb(104, 110, 148) }), LightEmission = 0,
			Transparency = Build.ns({ 0, 0.05 }, { 0.5, 0.05 }, { 0.76, 1 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.3 }), BACK + 0.01 * (i % 3), 1)
	end
end

local function light(job: Job, k: number, _here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local cream, gold, sky = rgb(255, 240, 206), rgb(255, 200, 104), rgb(176, 206, 255)
	local GO = 0.62 -- the big shaft arrives
	local END = job.life - 0.75
	-- the seal is drawn first: outer ring, then it grows bright when the light arrives
	local seal, runes = disc(job, "seal_dawn", 0.45, 0.05), disc(job, "ring_runes", 0.45, 0.06)
	local pool = Build.card(job.model, CFrame.new(there + UP * 0.05 * k), Vector2.one, "glow_soft", gold, 1)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local on = smooth(seg(t, 0, 0.35)) * (1 - seg(t, END + 0.25, END + 0.7))
		local lit = 0.42 + 0.5 * smooth(seg(t, GO - 0.05, GO + 0.1))
		seal(CFrame.new(there + UP * 0.08 * k) * CFrame.Angles(0, 0.9 - 0.9 * Motion.outCubic(seg(t, 0, 0.7)) + 0.12 * t, 0), 9.4 * k * (0.55 + 0.45 * Motion.outCubic(seg(t, 0, 0.45))), gold:Lerp(cream, 0.35 * lit), 1 - on * lit)
		if not phone then
			runes(CFrame.new(there + UP * 0.1 * k) * CFrame.Angles(0, -0.35 * t, 0), 12.2 * k * (0.6 + 0.4 * Motion.outCubic(seg(t, 0.1, 0.6))), gold, 1 - 0.55 * on * lit)
		end
		Build.cardSet(pool, Vector2.one * 13 * k, nil, 1 - 0.42 * on * smooth(seg(t, GO - 0.05, GO + 0.15)))
		return false
	end)
	-- shafts: thin ones first, around, then the big one. Each one is a picture with clear edges, laid over the scene instead of added to it: it keeps its colour
	local eye = Build.anchor(job.model, CFrame.identity)
	local S: { { number } } = { { -2.7, 1.1, 1.7, 0.30 }, { 2.4, -1.4, 1.5, 0.38 }, { -1.1, -2.2, 1.9, 0.46 }, { 3.6, 1.6, 1.2, 0.54 }, { 0, 0, 4.7, GO }, { -4.3, -1.2, 1.0, 0.72 }, { 4.9, 2.4, 1.1, 0.8 } }
	for i, s in S do
		if phone and i > 5 then
			break
		end
		local foot = there + v3(s[1], 0.1, s[2]) * k
		local top = foot + v3(-4.4, 17, -1.6) * k
		local a, b = Build.attachment(eye, CFrame.new(top)), Build.attachment(eye, CFrame.new(foot))
		local main = i == 5
		local beam = Build.beam(eye, a, b, { TextureName = "shaft", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, Segments = 1, LightEmission = if main then 0.6 else 0.5, Color = Build.cs(gold:Lerp(cream, if main then 0.6 else 0.35)), ZOffset = if main then -2.2 elseif s[2] > 0 then 1.5 else -0.2 * i, Enabled = false })
		Runner.every(job, function(j: Job): boolean?
			local t = j.t - s[4]
			local off = seg(j.t, END - 0.1 + 0.05 * i, END + 0.3 + 0.05 * i)
			local w = s[3] * (0.12 + 0.88 * Motion.outBack(seg(t, 0, 0.16))) * (1 - 0.85 * smooth(off)) * (1 + 0.035 * math.sin(j.t * 4 + i))
			beam.Enabled = t > 0 and off < 1
			beam.Width0, beam.Width1 = w * 0.9 * k, w * 1.15 * k
			beam.Transparency = NumberSequence.new(math.clamp((if main then 0.02 else 0.22) + 0.06 * math.sin(j.t * 3.1 + i * 2) + smooth(off), 0, 1))
			-- the light comes down (the big one stands behind the figure, otherwise it cuts through it): the lower end runs to the floor in a tenth of a second
			b.CFrame = CFrame.new(top:Lerp(foot, Motion.outCubic(seg(t, 0, 0.11))) + v3(0.12 * math.sin(j.t * 0.9 + i), 0, 0) * k)
			return false
		end)
		if not main and not phone then -- a small ring where a thin shaft meets the floor
			local r = disc(job, "ring_wave", 0.4, 0.1)
			Motion.animate(job, s[4] + 0.1, 0.4, Motion.outCubic, function(x: number)
				r(CFrame.new(foot), (0.5 + 3 * x) * k, gold, if x >= 1 then 1 else 0.3 + 0.7 * x)
			end)
		end
	end
	local ring, soft = disc(job, "ring_wave", 0.45, 0.12), disc(job, "ring_wind", 0.3, 0.13)
	Motion.animate(job, GO + 0.09, 0.8, Motion.outCubic, function(x: number)
		local tr = if x >= 1 then 1 else 0.1 + 0.9 * x ^ 1.6
		ring(CFrame.new(there + UP * 0.12 * k), (3 + 14 * x) * k, cream, tr)
		soft(CFrame.new(there + UP * 0.14 * k) * CFrame.Angles(0, 0.6 * x, 0), (2 + 10 * x) * k, sky, tr)
	end)
	local lampHolder = Build.anchor(job.model, CFrame.new(there + UP * 4 * k))
	local lamp = Build.light(lampHolder, gold, 0, 20 * k)
	Motion.animate(job, GO, job.life - GO - 0.1, Motion.linear, function(x: number)
		lamp.Brightness = 1.5 * math.min(1, x * 12) * (1 - smooth(seg(x, 0.62, 1)))
	end)
	-- motes rise slowly inside the light
	local low = Build.part(job.model, CFrame.new(there + UP * 1.2 * k), v3(6, 2, 5) * k, { Transparency = 1 })
	local motes = Build.emitter(low, { Name = "Motes", TextureName = "disc_glow", Speed = NumberRange.new(0.8 * k, 2.4 * k), SpreadAngle = Vector2.new(20, 20), Lifetime = NumberRange.new(0.9, 1.7), Size = Build.ns({ 0, 0 }, { 0.2, 0.17 * k, 0.07 * k }, { 1, 0 }), Color = Build.cs(cream), LightEmission = 0.6, Transparency = Build.ns({ 0, 1 }, { 0.2, 0.1 }, { 1, 1 }), ZOffset = 0.8 })
	for i = 0, 5 do
		shoot(job, motes, GO + 0.1 + 0.2 * i, Quality.count(8, 3))
	end
	-- feathers: they do not fall, they swing. Slow in the turn, fast through the middle, always the broad side to the air
	for i = 1, if phone then 6 else 13 do
		local size = rng:NextNumber(1.3, 2.1) * k
		local card = Build.card(job.model, CFrame.new(there), Vector2.new(size, size), "feather", if i % 4 == 0 then rgb(255, 232, 188) else rgb(250, 248, 255), 1)
		local a = i * 2.399
		local p0 = there + v3(math.cos(a) * (1.1 + 0.27 * i), rng:NextNumber(6.5, 10.5), math.sin(a) * (0.8 + 0.2 * i)) * k
		local born, slow = GO + rng:NextNumber(-0.05, 0.4), rng:NextNumber(3.3, 4.6)
		local ph, big, face = rng:NextNumber(0, 6.28), rng:NextNumber(0.6, 1.2), rng:NextNumber(0, 6.28)
		Runner.every(job, function(j: Job): boolean?
			local t = math.max(0, j.t - born)
			local s = t * 3.1 + ph
			local y = p0.Y - slow * k * t - 0.28 * k * math.cos(2 * s)
			local floor = there.Y + 0.09 * k
			local lies = y <= floor
			local sw = if lies then 0 else 1
			local at = CFrame.new(p0.X + big * k * math.sin(s), math.max(y, floor), p0.Z + 0.4 * big * k * math.cos(s * 0.7))
			Build.cardMove(card, at * CFrame.Angles(0, face, 0) * CFrame.Angles(0.95 * sw, 0, 0.75 * math.cos(s) * sw))
			Build.cardSet(card, nil, nil, math.max(1 - math.min(1, t / 0.25), seg(j.t, j.life - 0.45, j.life - 0.03)))
			return false
		end)
	end
end

local KINDS: { [string]: (Job, number, Vector3, Vector3, boolean, Random) -> () } = { sand = sand, gravity = gravity, light = light }

function Arts.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local fwd = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local here = cf.Position
	local there: Vector3 = ctx.target or here + fwd * 9 * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude < 3 * k then -- too close: keep the direction, otherwise the way has no length
		there = here + (if flat.Magnitude > 0.1 then flat.Unit else fwd) * 3 * k
	end
	KINDS[kind](job, k, here, v3(there.X, here.Y, there.Z), not Quality.allows(2), Random.new(ctx.seed or 5))
	Sounds.at(job, 0, "art_" .. kind, Build.anchor(job.model, CFrame.new(there + UP * 2 * k)), 1, 160 * k)
end

return Arts
