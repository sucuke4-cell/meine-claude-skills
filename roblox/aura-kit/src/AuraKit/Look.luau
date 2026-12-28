-- Look: what the aura is made of. One row = one small fire, smoke or spark that burns while the aura is on. Everything is seen as "the body burns", so
-- the rows sit on the limbs and move with every animation. Change numbers here; Wear.luau only switches the rows on and off.
local Parts = require(script.Parent.Parts)
local Pen = Parts.Pen
local C, V3, V2 = Color3.fromRGB, Vector3.new, Vector2.new
local ns, cs, NR = Pen.ns, Pen.cs, NumberRange.new
local WHITE = Color3.new(1, 1, 1)
local VEIL = C(206, 186, 255)
local Look = {}
Look.color = { hot = C(214, 240, 255), blue = C(110, 170, 255), violet = C(142, 104, 255), deep = C(70, 76, 255), dust = C(176, 176, 226) }

-- Strength of the three levels. ball = size of the burst, tall = height of the big fire (body heights / 5.2 studs), flare = seconds until it flares up again,
-- strike = seconds between two bolts into the floor. The transformation, in seconds from the start: rise = the burst, over = the body is his own again, fire = how strong it burns
-- while he gathers, surge = it flares up, eye = how his eyes burn, palm = a flame in his hand, lift = stones leave the floor, storm = first bolts, pull = light is sucked in from .. to. Poses: tools/poses.py, camera: Scene.luau, sound: tools/sounds.py.
Look.levels = {
	{ rise = 2.4, over = 4.4, ball = 9, tall = 10.5, wave = 14, bolts = 4, flare = 1.9, strike = 2.2, eyes = 0.75, floor = 0.5, glow = 0.7,
		fire = { { 0, 0 }, { 1.95, 0 }, { 2.1, 0.45 }, { 2.26, 0.7 }, { 2.33, 0.05 } }, storm = 2.05, pull = { 1.5, 2.3 }, palm = { 1.2, 2.02 }, surge = { 2.1 }, eye = { { 0, 0 }, { 2, 0 }, { 2.16, 1.5 } } },
	{ rise = 3.2, over = 5.4, ball = 13.5, tall = 13, wave = 23, bolts = 5, flare = 1.6, strike = 0.95, eyes = 1, floor = 0.7, glow = 1, stones = 10,
		fire = { { 0, 1 }, { 0.6, 0.6 }, { 1.75, 1.5 }, { 2.3, 1.15 }, { 2.95, 1.7 }, { 3.08, 0.1 } }, lift = 0.7, storm = 1, pull = { 2.35, 3.1 }, surge = { 0.9, 1.4, 1.8 }, eye = { { 0, 1 }, { 0.4, 0.1 }, { 1.95, 0.1 }, { 2.08, 1.6 }, { 3.2, 1.2 } } },
	{ rise = 6, over = 9.6, ball = 19, tall = 16, wave = 34, bolts = 6, flare = 1.35, strike = 0.55, eyes = 1, floor = 0.6, glow = 0.95, stones = 14, add = 0.55, hover = 1.7, galaxy = true,
		fire = { { 0, 1 }, { 0.8, 0.45 }, { 1.8, 0.35 }, { 2.5, 0.6 }, { 4.3, 1.6 }, { 4.7, 1.7 }, { 5.6, 0.5 }, { 5.84, 0.02 } }, lift = 2.6, storm = 2.6, pull = { 4.6, 5.8 }, surge = { 2.6, 3.3, 3.9, 4.5 }, fist = 8.32,
		eye = { { 0, 1 }, { 0.45, 0 }, { 1.2, 0 }, { 1.3, 1.8 }, { 1.9, 1.1 }, { 3.6, 0.8 }, { 4.7, 1 }, { 5.8, 2 }, { 6, 1.5 } } },
}
-- Where small flames sit: part, height of the flame, how far above the middle of the part. R15 and R6.
Look.limbs = {
	{ "Head", 1.6, 1 }, { "UpperTorso", 2.3, 0.9 }, { "RightUpperArm", 1.7, 1 }, { "LeftUpperArm", 1.7, 1 }, { "RightHand", 1.5, 0.75 }, { "LeftHand", 1.5, 0.75 },
	{ "RightUpperLeg", 1.5, 0.2 }, { "LeftUpperLeg", 1.5, 0.2 }, { "RightFoot", 1.3, 0.55 }, { "LeftFoot", 1.3, 0.55 },
	{ "Torso", 2.5, 1 }, { "Right Arm", 1.8, 0.9 }, { "Left Arm", 1.8, 0.9 }, { "Right Leg", 1.6, 0.3 }, { "Left Leg", 1.6, 0.3 },
}

-- Level 3 burns with a galaxy IN the flames (no picture behind him): the same tongues, but of blue gas, pink clouds, dark dust and rising stars. Until that picture
-- is uploaded it is the usual flame.
function Look.flame(l: any): string
	return if l.galaxy and Parts.Pictures.own("sim_starfire_8x8") then "sim_starfire_8x8" else "sim_flame_8x8"
end
local flame = Look.flame
-- One kind of simulated flame. tall = studs. The picture carries the colour, `color` only tints it. day = 0 night .. 1 noon: light added to a bright sky is
-- nothing, so by day the flame covers a little.
function Look.fire(tall: number, life: number, day: number, o: any): any
	local see = (o.see or 0.1) * (1 - 0.45 * day)
	return {
		Texture = o.pic or "sim_flame_8x8", FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = NR(o.fps or 30, (o.fps or 30) * 1.35), FlipbookStartRandom = true,
		Color = cs({ 0, WHITE }, { 0.5, o.color or WHITE }, { 1, o.last or Look.color.violet }), Size = ns({ 0, tall * 0.55, tall * 0.12 }, { 0.3, tall, tall * 0.2 }, { 1, tall * 0.8, tall * 0.2 }),
		Transparency = ns({ 0, 1 }, { 0.16, see }, { 0.6, see + 0.12 }, { 1, 1 }), Lifetime = NR(life * 0.75, life * 1.2), Speed = NR(tall * 0.12, tall * 0.4), SpreadAngle = V2(o.wide or 10, o.wide or 10),
		Rotation = NR(-(o.tilt or 14), o.tilt or 14), RotSpeed = NR(-10, 10), Acceleration = V3(0, o.up or 7, 0), LightEmission = (o.add or 0.8) * (1 - 0.5 * day), Brightness = o.bright or 1.5, ZOffset = o.z or 0,
		VelocityInheritance = o.keep or 0.96, Drag = o.drag or 1.1,
	}
end
-- The rows that follow the whole body. at(random, now) = where the next particle is born (seen from the middle of the body, right / up / towards the camera),
-- rate for the levels 1, 2, 3. tier = still drawn from far away. calm = fades while he runs. needs = stays off until this picture is uploaded (a stand-in would be white fog). when = "run" "stand" "floor": only then.
Look.rows = {
	back = { back = true, tier = 1, wild = 1.3, rate = { 9, 8.5, 8.5 }, at = function(r) return V3(2.3 * r(), -0.35 + 0.8 * r(), -0.5) end, make = function(u, l, day) return Look.fire(l.tall * u, 0.72, day, { see = 0.3, add = l.add, z = -1.7, pic = flame(l), last = l.galaxy and VEIL, bright = 1.12, tilt = 9, fps = 34 }) end },
	-- the pale heart of the fire: close to the body, so that he stands in front of light and his outline is clear
	heart = { back = true, tier = 1, rate = { 7, 7, 5 }, at = function(r) return V3(1.7 * r(), 0.3 + 1.2 * r(), -0.4) end, make = function(u, l, day) return Look.fire((2.2 + l.tall * 0.27) * u, 0.5, day, { see = 0.32, add = l.add, pic = flame(l), z = -1, bright = if l.galaxy then 0.95 else 1.2, tilt = 12, wide = 13, fps = 38, color = C(222, 236, 255), last = Look.color.blue, up = 11 }) end },
	right = { back = true, tier = 2, wild = 2, rate = { 3.5, 6, 5 }, at = function(r) return V3(1.8 + 0.7 * r(), -1.4 + 0.7 * r(), -0.3) end, make = function(u, l, day) return Look.fire(l.tall * 0.66 * u, 0.6, day, { see = 0.45, add = l.add, z = -1.3, pic = flame(l), last = l.galaxy and VEIL, bright = if l.galaxy then 0.72 else 1, tilt = 16 }) end },
	left = { back = true, tier = 2, wild = 2, rate = { 3.5, 6, 5 }, at = function(r) return V3(-1.8 + 0.7 * r(), -1.4 + 0.7 * r(), -0.3) end, make = function(u, l, day) return Look.fire(l.tall * 0.66 * u, 0.6, day, { see = 0.45, add = l.add, z = -1.3, pic = flame(l), last = l.galaxy and VEIL, bright = if l.galaxy then 0.72 else 1, tilt = 16 }) end },
	-- dark smoke behind the light: without it nothing can shine
	smoke = { tier = 2, rate = { 4, 10, 13 }, at = function(r) return V3(4.6 * r(), 0.2 + 3 * r(), -1.6) end, make = function(u, l, day)
		local k = l.tall / 8 * u
		return { Texture = "sim_smoke_8x8", Color = cs({ 0, C(70, 62, 112) }, { 1, C(30, 26, 52) }), Size = ns({ 0, 1.8 * k, 0.4 }, { 0.4, 3.6 * k, 0.9 }, { 1, 5.6 * k, 1.3 }), Squash = ns({ 0, 0.2 }, { 1, 0.75 }), Transparency = ns({ 0, 1 }, { 0.32, 0.5 - 0.1 * day }, { 0.6, 0.62 - 0.08 * day }, { 1, 1 }), Lifetime = NR(1, 1.6), Speed = NR(2, 5), SpreadAngle = V2(24, 24), Rotation = NR(0, 360), RotSpeed = NR(-25, 25), Acceleration = V3(0, 7, 0), LightEmission = 0, Brightness = 1, ZOffset = -3.2, VelocityInheritance = 0.92, Drag = 1.2 }
	end },
	embers = { tier = 2, wild = 1.5, rate = { 14, 24, 24 }, at = function(r) return V3(4.4 * r(), -1.2 + 3.2 * r(), 4.4 * r()) end, make = function(u, l)
		return { Texture = "spark_streak", Color = cs({ 0, WHITE }, { 0.4, Look.color.hot }, { 1, Look.color.violet }), Size = ns({ 0, 0.05 }, { 0.2, 0.2 * u, 0.13 }, { 1, 0.02 }), Transparency = ns({ 0, 0 }, { 0.7, 0.15 }, { 1, 1 }), Lifetime = NR(0.5, 1.2), Speed = NR(4, 13), SpreadAngle = V2(38, 38), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ns({ 0, 0.7 }, { 1, 0.1 }), Acceleration = V3(0, 9, 0), Drag = 1.4, LightEmission = 1, Brightness = 2.6, VelocityInheritance = 0.5 }
	end },
	-- thin threads of light that curl round him, like ink in water
	threads = { tier = 3, rate = { 1.2, 2.6, 3.2 }, at = function(r) return V3(2.6 * r(), 0.2 + 3.4 * r(), 0.4) end, make = function(u, l, day)
		return { Texture = "sim_wisp_8x8", Color = cs({ 0, WHITE }, { 1, Look.color.blue }), Size = ns({ 0, 1.3 * u, 0.3 }, { 0.5, 2.3 * u, 0.5 }, { 1, 2.9 * u, 0.5 }), Transparency = ns({ 0, 1 }, { 0.15, 0.25 }, { 0.7, 0.4 }, { 1, 1 }), Lifetime = NR(0.7, 1.1), Speed = NR(1, 4), SpreadAngle = V2(40, 40), Rotation = NR(0, 360), RotSpeed = NR(-60, 60), Acceleration = V3(0, 5, 0), LightEmission = 1 - 0.4 * day, Brightness = 1.6, ZOffset = 0.3, VelocityInheritance = 0.9, Drag = 1.5 }
	end },
	-- level 3, the galaxy in the fire: pieces of a spiral arm that are born inside the flames, turn, climb with them and go out
	dust = { tier = 2, needs = "sim_stardust_8x8", rate = { 0, 0, 5.5 }, at = function(r) return V3(2.5 * r(), 0.7 + 2.4 * r(), -0.7) end, make = function(u, l, day)
		return { Texture = "sim_stardust_8x8", Color = cs({ 0, WHITE }, { 1, VEIL }), Size = ns({ 0, 3.4 * u, 0.6 }, { 0.5, 6 * u, 1 }, { 1, 7.4 * u, 1 }), Transparency = ns({ 0, 1 }, { 0.15, 0.1 + 0.1 * day }, { 0.7, 0.2 }, { 1, 1 }), Lifetime = NR(1.1, 1.8), Speed = NR(1.5, 4), SpreadAngle = V2(16, 16), Rotation = NR(0, 360), RotSpeed = NR(20, 60), Acceleration = V3(0, 3.5, 0), LightEmission = 0.75 * (1 - 0.6 * day), Brightness = 1.5, ZOffset = -0.9, VelocityInheritance = 0.94, Drag = 0.9 }
	end },
	-- two arms of stars and gas (only while he stands: in the wind they would be loose threads) that wind round him from the floor up into the tips of the flames
	arm1 = { tier = 2, needs = "sim_stardust_8x8", calm = true, rate = { 0, 0, 22 }, at = function(r, now) return Look.arm(r, now, 0) end, make = function(u, l, day) return Look.gas(u, day) end },
	arm2 = { tier = 2, needs = "sim_stardust_8x8", calm = true, rate = { 0, 0, 22 }, at = function(r, now) return Look.arm(r, now, 0.5) end, make = function(u, l, day) return Look.gas(u, day) end },
	-- stars that rise in the fire
	stars = { tier = 2, wild = 1, rate = { 0, 0, 15 }, at = function(r) return V3(3 * r(), -0.8 + 2.6 * r(), 2 * r()) end, make = function(u)
		return { Texture = "glint_star4", Color = cs({ 0, WHITE }, { 1, C(196, 190, 255) }), Size = ns({ 0, 0 }, { 0.2, 0.26 * u, 0.18 }, { 0.5, 0.1 * u, 0.06 }, { 0.75, 0.24 * u, 0.14 }, { 1, 0 }), Transparency = ns({ 0, 0 }, { 1, 0.2 }), Lifetime = NR(0.9, 1.9), Speed = NR(1.5, 5), SpreadAngle = V2(16, 16), Rotation = NR(0, 90), RotSpeed = NR(-40, 40), Acceleration = V3(0, 3, 0), LightEmission = 1, Brightness = 2.2, VelocityInheritance = 0.92 }
	end },
	-- on the floor: a soft wave every second or two, low haze that creeps outwards
	pulse = { tier = 3, when = "floor", rate = { 0, 0.65, 0.65 }, at = function() return V3(0, 0.14, 0) end, make = function(u, l, day)
		local r = l.wave * 0.42 * u
		return { Texture = "sim_ring_8x8", Color = cs({ 0, C(190, 214, 255) }, { 1, C(120, 110, 220) }), Size = ns({ 0, r * 0.3 }, { 0.5, r * 0.8 }, { 1, r }), Transparency = ns({ 0, 0.35 }, { 0.5, 0.55 }, { 1, 1 }), Lifetime = NR(1.1, 1.3), Speed = NR(0.01), Rotation = NR(0, 360), Orientation = Enum.ParticleOrientation.VelocityPerpendicular, LightEmission = 0.5 - 0.4 * day, Brightness = 1, VelocityInheritance = 0 }
	end },
	haze = { tier = 3, when = "floor", rate = { 0, 5, 6 }, at = function(r) return V3(3.4 * r(), 0.5, 3.4 * r()) end, make = function(u)
		return { Texture = "sim_smoke_8x8", Color = cs({ 0, C(120, 118, 190) }, { 1, C(58, 52, 96) }), Size = ns({ 0, 1 * u }, { 0.5, 2.1 * u, 0.4 }, { 1, 3 * u, 0.4 }), Transparency = ns({ 0, 1 }, { 0.25, 0.62 }, { 0.6, 0.74 }, { 1, 1 }), Lifetime = NR(1.1, 1.7), Speed = NR(0.4, 1.6), SpreadAngle = V2(88, 88), Rotation = NR(0, 360), RotSpeed = NR(-20, 20), Squash = ns({ 0, -0.45 }, { 1, -0.45 }), LightEmission = 0.1, ZOffset = -0.6, VelocityInheritance = 0 }
	end },
}
-- Where an arm of the galaxy is now: it starts wide over the floor, winds up round the body and gets narrow in the tips (2.4 s from the floor to the top)
function Look.arm(r: () -> number, now: number, half: number): (Vector3, number)
	local h = (now / 2.4 + half) % 1
	local a, far = -now * 4.2 + half * 2 * math.pi, 3.6 * (1 - h) ^ 0.7 + 0.5
	local x, z = math.cos(a) * far, math.sin(a) * far
	return V3(x + 0.25 * r(), -2.5 + 7.6 * h + 0.3 * r(), z), if z > 0 and math.abs(x) < 2.3 then 0 else 1 -- never across his body
end
function Look.gas(u: number, day: number): any
	return { Texture = "sim_stardust_8x8", Color = cs({ 0, WHITE }, { 1, VEIL }), Size = ns({ 0, 1 * u, 0.2 }, { 0.3, 1.8 * u, 0.3 }, { 1, 2.4 * u, 0.4 }), Transparency = ns({ 0, 0.5 }, { 0.1, 0 }, { 0.6, 0.2 }, { 1, 1 }), Lifetime = NR(1, 1.35), Speed = NR(0.2, 0.8), SpreadAngle = V2(30, 30), Rotation = NR(0, 360), RotSpeed = NR(30, 80), Acceleration = V3(0, 1.2, 0), LightEmission = 0.85 * (1 - 0.6 * day), Brightness = 1.8, VelocityInheritance = 0.94, Drag = 1 }
end
-- Rows that only answer something (Emit): a foot that lands, a jump.
Look.shots = {
	print = function(u, l, day) return Look.fire(1.7 * u, 0.62, day, { see = 0.25, bright = 1.1, wide = 4, up = 1.5, keep = 0 }) end, -- a foot leaves a flame behind
	jet = function(u, l, day) -- the whole fire shoots up once
		local f = Look.fire(l.tall * 1.35 * u, 0.6, day, { see = 0.2, add = l.add, bright = if l.galaxy then 1 else 1.3, pic = flame(l), last = l.galaxy and VEIL, wide = 5, tilt = 7, z = -1.9, fps = 42, up = 14 })
		f.Speed = NR(l.tall * 0.5 * u, l.tall * 0.9 * u)
		return f
	end,
	-- a long flame that licks outwards when it flares up; its top points where it flies. Not brighter: three lie on top of each other, that was a white block with a straight edge in Studio (28.12.2026)
	tongue = function(u, l, day)
		local f = Look.fire(l.tall * 1.1 * u, 0.62, day, { see = 0.3, add = l.add, bright = if l.galaxy then 0.85 else 0.95, pic = flame(l), last = l.galaxy and VEIL, wide = 7, z = -0.4, fps = 40, up = 5, drag = 2.4 })
		f.Speed, f.Orientation, f.RotSpeed, f.Rotation = NR(l.tall * 0.35 * u, l.tall * 0.8 * u), Enum.ParticleOrientation.VelocityParallel, NR(0), NR(-90)
		return f
	end,
	palm = function(u, l, day) return Look.palm(u, day) end,
	blaze = function(u, l, day) -- the wave on the floor when it flares up
		local r = l.wave * 0.62 * u
		return { Texture = "sim_ring_8x8", Color = cs({ 0, WHITE }, { 0.4, C(170, 200, 255) }, { 1, C(120, 110, 220) }), Size = ns({ 0, r * 0.2 }, { 0.3, r * 0.75 }, { 1, r }), Transparency = ns({ 0, 0.05 }, { 0.5, 0.45 }, { 1, 1 }), Lifetime = NR(0.6), Speed = NR(0.01), Rotation = NR(0, 360), Orientation = Enum.ParticleOrientation.VelocityPerpendicular, LightEmission = 0.7 - 0.4 * day, Brightness = 1.4, VelocityInheritance = 0 }
	end,
	kick = function(u) return { Texture = "spark_streak", Color = cs({ 0, WHITE }, { 0.4, Look.color.hot }, { 1, Look.color.violet }), Size = ns({ 0, 0.3 * u, 0.1 }, { 1, 0 }), Transparency = ns({ 0, 0 }, { 0.8, 0.2 }, { 1, 1 }), Lifetime = NR(0.2, 0.5), Speed = NR(6, 20), SpreadAngle = V2(62, 62), Drag = 3, Acceleration = V3(0, -30, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ns({ 0, 1.2 }, { 1, 0.5 }), LightEmission = 1, Brightness = 2.6, VelocityInheritance = 0.25 } end,
	ring = function(u, l, day) return { Texture = "sim_ring_8x8", Color = cs({ 0, WHITE }, { 1, C(150, 146, 255) }), Size = ns({ 0, 0.8 * u }, { 0.4, 2 * u }, { 1, 2.6 * u }), Transparency = ns({ 0, 0.1 }, { 0.6, 0.4 }, { 1, 1 }), Lifetime = NR(0.42), Speed = NR(0.01), Rotation = NR(0, 360), Orientation = Enum.ParticleOrientation.VelocityPerpendicular, LightEmission = 0.6 - 0.4 * day, Brightness = 1.1, VelocityInheritance = 0 } end,
}
-- The small flame on one limb
function Look.limb(tall: number, day: number, add: number?): any
	return Look.fire(tall, 0.46, day, { see = 0.4, add = add, z = -0.55, bright = 1.1, wide = 14, color = C(206, 206, 255), up = 8, drag = 1.6 })
end
-- The flame he holds in his hand
function Look.palm(u: number, day: number): any
	return Look.fire(1.9 * u, 0.42, day, { see = 0.2, bright = 1.2, z = 0.7, wide = 6, fps = 40, up = 6, tilt = 8, keep = 0 })
end
function Look.level(n: number): any
	return Look.levels[math.clamp(math.floor(n + 0.5), 1, #Look.levels)]
end
return Look
