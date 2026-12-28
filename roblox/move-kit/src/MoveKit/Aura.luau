-- Aura: energy that looks real. Flames, bursts and smoke come from a fluid simulation (vfx-kit/tools/sim_textures.py), nothing has an outline.
-- Built like the good ones: the same few emitters on EVERY limb, a big fire behind the body, dark smoke behind that, lightning, light on the floor.
-- One family of colours: dark violet smoke, blue flames, white core. All functions draw one picture and take the pen of the beat.
local Num = require(script.Parent.Num)
local Pen = require(script.Parent.Pen)
local Ground = require(script.Parent.Ground)
local Aura = {}
local V3, CF, A, C, R = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local WHITE = Color3.new(1, 1, 1)
local ns, cs, NR = Pen.ns, Pen.cs, NumberRange.new
Aura.color = { hot = C(214, 240, 255), blue = C(110, 170, 255), violet = C(142, 104, 255), smoke = C(120, 112, 170) }
local LOOP = Enum.ParticleFlipbookMode.Loop

-- One kind of simulated flame. tall = studs. The picture carries the colour, `color` only tints it.
local function fire(tall: number, life: number, o: any): any
	return {
		Texture = "sim_flame_8x8", FlipbookMode = LOOP, FlipbookFramerate = NR(o.fps or 30, (o.fps or 30) * 1.35), FlipbookStartRandom = true,
		Color = cs({ 0, WHITE }, { 0.5, o.color or WHITE }, { 1, o.last or Aura.color.violet }), Size = ns({ 0, tall * 0.55, tall * 0.12 }, { 0.3, tall, tall * 0.2 }, { 1, tall * 0.8, tall * 0.2 }),
		Transparency = ns({ 0, 1 }, { 0.16, o.see or 0.1 }, { 0.6, (o.see or 0.1) + 0.12 }, { 1, 1 }), Lifetime = NR(life * 0.75, life * 1.2), Speed = NR(tall * 0.12, tall * 0.4), SpreadAngle = Vector2.new(o.wide or 10, o.wide or 10),
		Rotation = NR(-(o.tilt or 14), o.tilt or 14), RotSpeed = NR(-10, 10), Acceleration = o.acc or V3(0, tall * 0.3, 0), LightEmission = 1, Brightness = o.bright or 1.5, ZOffset = o.z or 0,
	}
end
local LIMBS = { { "Head", 1.5, 0.5 }, { "UpperTorso", 2.4, 0 }, { "RightUpperArm", 1.5, 0.2 }, { "LeftUpperArm", 1.5, 0.2 }, { "RightHand", 1.5, 0.1 }, { "LeftHand", 1.5, 0.1 }, { "RightUpperLeg", 1.6, 0 }, { "LeftUpperLeg", 1.6, 0 }, { "RightFoot", 1.4, 0 }, { "LeftFoot", 1.4, 0 } }

-- The fire on somebody. k = 0..1 strength, view = direction from him to the camera (the big flames stay behind him), drag = wind that pulls it (studs/s^2)
function Aura.body(p: any, model: any, k: number, view: Vector3, o: any?)
	local root = model:FindFirstChild("HumanoidRootPart")
	if not root or k <= 0.02 then
		return
	end
	local e = p.e
	local at = root.Position
	local foot = at - V3(0, 3, 0)
	local size = o and o.size or 1
	local acc = o and o.drag or V3(0, 7, 0)
	local key = o and o.key or ""
	for i, l in LIMBS do -- small flames that sit on the body and fly with it
		local b = model:FindFirstChild(l[1])
		if b then
			p:stream(key .. "limb" .. i, 6 * k, CF(b.Position + V3(0, l[2] * 0.22 + l[3], 0) - view * 0.62), V3(b.Size.X * 0.8, b.Size.Y * 0.5, 0.3), function()
				return fire(l[2] * size, 0.46, { see = 0.5, z = -0.5, bright = 1, acc = acc, wide = 16, color = C(200, 190, 255) })
			end)
		end
	end
	-- the big fire behind him: wide at the floor, together above the head
	p:stream(key .. "back", 7.5 * k, CF(foot + V3(0, 3.1, 0) - view * 1.3), V3(2.4, 0.8, 0.8), function()
		return fire(8.2 * size, 0.72, { see = 0.42, z = -1.6, bright = 0.95, acc = acc, tilt = 9, fps = 34 })
	end)
	for s = -1, 1, 2 do
		local side = Vector3.yAxis:Cross(view) * s
		p:stream(key .. "side" .. s, 5.5 * k, CF(foot + V3(0, 1.7, 0) - view * 0.8 + side * 1.75), V3(0.8, 0.8, 0.8), function()
			return fire(5.4 * size, 0.6, { see = 0.42, z = -1.2, bright = 0.95, acc = acc, tilt = 16 })
		end)
	end
	-- dark smoke behind the light: without it nothing can shine
	p:stream(key .. "smoke", 9 * k, CF(foot + V3(0, 3.4, 0) - view * 2.6), V3(4, 3, 1), function()
		return { Texture = "sim_smoke_8x8", Color = cs({ 0, C(70, 62, 112) }, { 1, C(30, 26, 52) }), Size = ns({ 0, 3.2 * size }, { 0.4, 6 * size, 1 }, { 1, 9 * size, 1.5 }), Transparency = ns({ 0, 1 }, { 0.2, 0.25 }, { 0.6, 0.45 }, { 1, 1 }), Lifetime = NR(1, 1.6), Speed = NR(2, 5), SpreadAngle = Vector2.new(24, 24), Rotation = NR(0, 360), RotSpeed = NR(-25, 25), Acceleration = acc, LightEmission = 0, Brightness = 1, ZOffset = -3 }
	end)
	p:stream(key .. "embers", 26 * k, CF(foot + V3(0, 2, 0)), V3(4.6, 3.4, 4.6), function()
		return { Texture = "spark_streak", Color = cs({ 0, WHITE }, { 0.4, Aura.color.hot }, { 1, Aura.color.violet }), Size = ns({ 0, 0.1 }, { 0.2, 0.42, 0.2 }, { 1, 0.04 }), Transparency = ns({ 0, 0 }, { 0.7, 0.15 }, { 1, 1 }), Lifetime = NR(0.5, 1.2), Speed = NR(4, 13), SpreadAngle = Vector2.new(16, 16), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ns({ 0, 1.2 }, { 1, 0.6 }), Acceleration = acc * 0.8, Drag = 0.7, LightEmission = 1, Brightness = 2.6 }
	end)
	-- a soft light in the air behind him and on the floor
	local pulse = 0.93 + 0.07 * math.sin(p.t * 23) * math.sin(p.t * 7.1)
	local look = CFrame.lookAt(at + V3(0, 1, 0) - view * 2.4, at + V3(0, 1, 0) + view * 9) * A(R(90), 0, 0)
	e:flat("glow_soft", look, 13 * size * pulse, C(70, 76, 255), 1 - 0.2 * k, { glow = 1, z = -4 })
	e:flat("glow_soft", look, 6.6 * size * pulse, C(120, 180, 255), 1 - 0.12 * k, { glow = 1, z = -3 })
	local floor = Ground.under(at, 1)
	if floor.hit then
		p:floorlight(floor, 7.5 * size, C(88, 110, 255), 0.6 * k * math.clamp(1 - (foot.Y - floor.p.Y) / 10, 0, 1))
	end
	e:lamp(at + V3(0, 2.2, 0) + view * 6.5, C(170, 192, 255), 0.55 * k * pulse, 18)
	e:lamp(at + V3(0, 1, 0) - view * 3, C(110, 120, 255), 1.5 * k * pulse, 24)
end

-- Burning eyes: a small light on each eye, a long thin ray to the side, a trail that stays when the head moves. head = the head part
-- spot = where the right eye sits in the head (X mirrored for the left one), nil = our own figures
function Aura.eyes(p: any, head: any, k: number, view: Vector3, color: Color3?, spot: Vector3?)
	if not head or k <= 0.02 or head.CFrame.LookVector:Dot(view) < 0.15 then return end
	local e, c = p.e, color or Aura.color.blue
	local eye, u = spot or V3(0.235, -0.02, -0.72), if spot then math.max(0.3, spot.X / 0.235) else 1
	local live = k * (0.85 + 0.15 * math.sin(p.t * 47) * math.sin(p.t * 19))
	for s = -1, 1, 2 do
		local at = head.CFrame * V3(eye.X * s, eye.Y, eye.Z)
		local look = CFrame.lookAt(at, at + view) * A(R(90), 0, 0)
		e:flat("glow_soft", look, 0.7 * u, c, 1 - 0.3 * live, { glow = 1, bright = 1.2, z = 0.2 })
		local side = head.CFrame.RightVector * s
		e:band("band_blade", { at - side * 0.06 * u, at + (side * (1.1 + 0.5 * live) + V3(0, 0.2, 0)) * u }, 0.62 * u, c, 1 - 0.75 * live, { glow = 1, bright = 1.2, z = 0.25 })
	end
end

-- Lightning that jumps round him: every tenth of a second somewhere else, three sizes.
function Aura.crackle(p: any, mid: Vector3, r: number, k: number, view: Vector3, o: any?)
	local n, thick = o and o.n or 4, o and o.wide or 1
	for i = 1, n do
		local rate = 7 + 3 * Num.hash(i, 3)
		local x = p.t * rate + i * 0.37
		local beat, u = math.floor(x), x % 1
		if Num.hash(beat, i + 40) < 0.62 * k then
			local a, b = Num.hash(beat, i) * 6.283, Num.hash(beat, i + 9)
			local side = Vector3.yAxis:Cross(view)
			local d0 = (side * math.cos(a) + V3(0, math.sin(a), 0) + view * (b - 0.6)).Unit
			local a1 = a + (0.5 + 0.9 * b) * (if b > 0.5 then 1 else -1)
			local d1 = (side * math.cos(a1) + V3(0, math.sin(a1) * 1.1, 0) + view * (0.5 - b)).Unit
			local big = ({ 0.2, 0.12, 0.08 })[1 + i % 3] * thick
			local q = Pen.new(p.e, p.key .. "z" .. i, i * 31 + beat)
			q.t = u / rate
			q:bolt(0, 1 / rate, mid + d0 * r * (0.55 + 0.3 * b), mid + d1 * r * (0.9 + 0.5 * b), big, if i % 3 == 0 then Aura.color.violet else Aura.color.blue, { wild = 0.12, step = 0.7, forks = 2 })
		end
	end
end

-- The moment the power breaks loose. size = studs, view as above. Everything once, at `at` of the pen's clock.
function Aura.burst(p: any, at: number, mid: Vector3, size: number, view: Vector3, o: any?)
	local spot = Ground.under(mid, 1)
	Aura.ball(p, at, mid, size, view, o)
	if spot.hit then Aura.wave(p, "w", at, spot, size * 1.7) end
end
-- The same without the floor. o.back = how far behind him (2.4), o.core = false: without the white light in the first moment
function Aura.ball(p: any, at: number, mid: Vector3, size: number, view: Vector3, o: any?)
	local back = if o and o.back then o.back else 2.4
	for i, l in { { 1, 0, 0.95, 0.0 }, { 0.72, 70, 0.8, 0.05 }, { 0.8, 200, 1.15, 0.1 } } do -- the ball that tears open
		p:burst("ball" .. i, at + l[4], 1, CF(mid - view * back * (0.6 + i * 0.5)), nil, function()
			return { Texture = "sim_burst_8x8", Color = cs({ 0, C(206, 228, 255) }, { 0.3, C(160, 196, 255) }, { 1, C(176, 160, 255) }), Size = ns({ 0, size * 0.75 * l[1] }, { 0.25, size * 1.25 * l[1] }, { 1, size * 1.55 * l[1] }), Transparency = ns({ 0, 0 }, { 0.6, 0.1 }, { 1, 1 }), Lifetime = NR(l[3]), Speed = NR(0.5), Rotation = NR(l[2]), RotSpeed = NR(-14, 14), LightEmission = 0.3, Brightness = 1.05, ZOffset = -back }
		end)
	end
	if not o or o.core ~= false then p:burst("core", at, 1, CF(mid - view * back), nil, function()
		return { Texture = "glow_soft", Color = ColorSequence.new(C(196, 222, 255)), Size = ns({ 0, size * 1.1 }, { 1, size * 2 }), Transparency = ns({ 0, 0.5 }, { 0.3, 0.84 }, { 1, 1 }), Lifetime = NR(0.3), Speed = NR(0), LightEmission = 1, Brightness = 1.2, ZOffset = -back - 1 }
	end) end
	p:burst("shards", at, 90, CF(mid), V3(2, 2, 2), function() -- long needles of light in all directions
		return { Texture = "spark_streak", Color = cs({ 0, WHITE }, { 0.35, Aura.color.hot }, { 1, Aura.color.violet }), Size = ns({ 0, size * 0.09, size * 0.04 }, { 0.5, size * 0.06, size * 0.02 }, { 1, 0 }), Transparency = ns({ 0, 0 }, { 0.7, 0.1 }, { 1, 1 }), Lifetime = NR(0.35, 1.1), Speed = NR(size * 1.2, size * 5), Shape = Enum.ParticleEmitterShape.Sphere, SpreadAngle = Vector2.new(0, 0), Drag = 3.4, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ns({ 0, 2.4 }, { 1, 0.6 }), LightEmission = 1, Brightness = 3 }
	end)
	p:lamp(at, mid - V3(0, 8, 0) + view * 3, C(170, 196, 255), 0.9, 50, 0.6)
end
-- Pressure wave over the floor: a bright torn front, a ring of light, dust that rolls out behind it. o.few = a small one with less dust
function Aura.wave(p: any, name: string, at: number, spot: any, r: number, o: any?)
	local n = if o and o.few then 11 else 20
	local flat = Ground.frame(spot, Vector3.zAxis, 0.35)
	for i, l in { { 1, 0.75, 0 }, { 0.7, 0.95, 0.07 } } do
		p:burst(name .. "ring" .. i, at + l[3], 1, flat * A(0, i * 2, 0), nil, function()
			return { Texture = "sim_ring_8x8", Color = cs({ 0, WHITE }, { 1, C(168, 160, 255) }), Size = ns({ 0, r * 0.7 * l[1] }, { 0.35, r * 2 * l[1] }, { 1, r * 2.7 * l[1] }), Transparency = ns({ 0, 0 }, { 0.6, 0.15 }, { 1, 1 }), Lifetime = NR(l[2]), Speed = NR(0.01), EmissionDirection = Enum.NormalId.Top, Orientation = Enum.ParticleOrientation.VelocityPerpendicular, LightEmission = 0.35, Brightness = 0.95 }
		end)
	end
	p:burst(name .. "thin", at, 1, flat, nil, function()
		return { Texture = "ring_wave", Color = cs({ 0, WHITE }, { 1, Aura.color.blue }), Size = ns({ 0, 1 }, { 0.5, r * 2.2 }, { 1, r * 2.9 }), Transparency = ns({ 0, 0.1 }, { 0.5, 0.45 }, { 1, 1 }), Lifetime = NR(0.5), Speed = NR(0.01), EmissionDirection = Enum.NormalId.Top, Orientation = Enum.ParticleOrientation.VelocityPerpendicular, LightEmission = 1, Brightness = 1.8 }
	end)
	for i = 1, n do
		local d = Num.dir(Num.ring(i, n, p.seed + 3, 0.7))
		local h = Num.hash(i, p.seed)
		p:burst(name .. "roll" .. i, at + 0.04 * h, 1, CFrame.lookAt(spot.p + d * r * 0.16 + V3(0, r * 0.05, 0), spot.p + d * r * 3 + V3(0, r * 0.16, 0)), nil, function()
			local s = r * (0.1 + 0.07 * h)
			return { Texture = "sim_smoke_8x8", Color = cs({ 0, C(206, 212, 255) }, { 0.4, C(176, 176, 226) }, { 1, C(110, 104, 150) }), Size = ns({ 0, s * 0.8 }, { 0.4, s * 1.8 }, { 1, s * 2.6 }), Transparency = ns({ 0, 1 }, { 0.1, 0.9 }, { 0.24, 0.35 }, { 0.55, 0.5 }, { 1, 1 }), Lifetime = NR(0.9 + 0.7 * h), Speed = NR(r * (1.1 + 0.7 * h)), Drag = 3.6, EmissionDirection = Enum.NormalId.Front, Rotation = NR(0, 360), RotSpeed = NR(-20, 20), Squash = ns({ 0, -0.3 }, { 1, -0.2 }), LightEmission = 0.08 }
		end)
	end
end

-- A weapon made of the same fire: flames along the line from a to b, a white core, small bolts.
function Aura.blade(p: any, a: Vector3, b: Vector3, k: number, view: Vector3)
	if k <= 0.02 then return end
	local e, long = p.e, (b - a).Magnitude
	local mid, dir = (a + b) / 2, (b - a).Unit
	local tip = a + dir * long * k
	e:band("glow_soft", { a - dir * 0.6, tip + dir * 0.8 }, 2.6, C(86, 96, 255), 0.35, { glow = 1, bright = 1.3 })
	local live = 1 + 0.12 * math.sin(p.t * 61) * math.sin(p.t * 37)
	e:band("band_blade", { a - dir * 0.5, tip + dir * 0.9 }, 3.6 * live, C(150, 180, 255), 0, { glow = 1, bright = 1.7 })
	local along = CFrame.lookAt(mid, mid + dir) * A(R(90), 0, 0) -- Y runs along the blade
	p:stream("blade", 34 * k, along, V3(0.2, long * 0.9, 0.2), function()
		return fire(2.3, 0.36, { see = 0.15, bright = 1.4, wide = 26, tilt = 40, acc = V3(0, 9, 0) })
	end)
	Aura.crackle(p, mid, long * 0.34, 0.9 * k, view, { n = 3 })
	e:lamp(mid, C(140, 186, 255), 0.35 * k, 14)
end
-- What a fast blade leaves in the air: one picture in the plane of the blow, sharp edge first, then it tears into threads (four stages of one simulation).
-- pivot = shoulder, from / over = direction of the blade at the start and in the middle, now = direction now (the front of the picture sticks to the blade), size = 2.5 x the distance pivot-point.
local STAGE = { { 0, 0.09 }, { 0.09, 0.18 }, { 0.18, 0.31 }, { 0.31, 0.56 } }
local FRONT = { 2.4, 3.3, 3.3, 3.3 }
function Aura.slash(p: any, at: number, pivot: Vector3, from: Vector3, over: Vector3, now: Vector3, size: number)
	local t = p.t - at
	if t < 0 or t > 0.56 then return end
	local x = -from.Unit
	local top = (over - x * over:Dot(x)).Unit
	local cf = CFrame.fromMatrix(pivot, -top, x:Cross(-top), x) -- a beam shows its picture lying: left end at the first point, top edge at -X (seen in the film, still to look at in Studio)
	local flat = now - cf.YVector * now:Dot(cf.YVector)
	local turn = math.atan2(flat:Dot(top), -flat:Dot(x)) -- 0 = start, pi/2 = over the top
	if turn < -0.8 then turn += 2 * math.pi end
	for i, s in STAGE do
		local seen = math.clamp((t - s[1]) / 0.035 + (if i == 1 then 1 else 0), 0, 1) * (1 - math.clamp((t - s[2]) / (if i == 4 then 0.01 else 0.05), 0, 1))
		if i == 4 then seen *= 1 - ((t - s[1]) / (s[2] - s[1])) ^ 1.6 end
		if seen > 0.03 then
			local grow = size * (1 + 0.16 * t)
			local spot = cf * A(0, turn - FRONT[i], 0)
			p.e:flat("sim_slash" .. i, spot, grow, C(206, 216, 255), 1 - 0.9 * seen, { glow = 1, bright = 1.45 })
			p.e:flat("sim_slash" .. i, spot * CF(0, 0.12, 0), grow * 0.985, C(90, 90, 255), 1 - 0.4 * seen, { glow = 1, bright = 1.1 })
		end
	end
	if t < 0.12 then p.e:lamp(pivot + over.Unit * size * 0.3, C(150, 180, 255), 0.4, 22) end
end

-- A spiral of stars and gas, soft like a photograph: drawn pictures in five layers, one behind the other. cf: its flat side looks along Y.
function Aura.galaxy(p: any, cf: CFrame, size: number, spin: number, k: number)
	if k <= 0.02 then return end
	local e = p.e
	local s = size * (0.4 + 0.6 * k)
	for _, l in { { "sim_galaxy", 1, 0, WHITE, 0, 1.5 }, { "sim_galaxy", 1.04, 0.05, C(120, 150, 255), 0.62, 1.3 }, { "glow_soft", 1.5, 0, C(64, 60, 255), 0.93, 1 }, { "glow_soft", 0.3, 0, C(255, 226, 190), 0.65, 1.2 } } do
		e:flat(l[1], cf * CF(0, l[3] * size, 0) * A(0, spin - 2 * (1 - k), 0), s * l[2], l[4], 1 - (1 - l[5]) * k, { glow = 1, bright = l[6], z = -2 })
	end
end
return Aura
