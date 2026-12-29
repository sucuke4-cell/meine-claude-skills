--!strict
-- BlastOwn: the three explosions of Blast.luau in OUR OWN effect style: clear glowing shapes, white core, one strong colour, dark twin behind, solid low-poly stone.
-- Same clock and same sounds as the realistic look. Called by Blast.build; ctx.element = fire (default), water, storm, void, ice, nature.
-- Layers (ctx.layers shows the first n): 1 flash star  2 fire = ink + body + core, ring of teeth  3 bursts from other places  4 smoke  5 stones, splinters, sparks  6 dome, floor ring, glowing cracks, slabs, dust.
-- The three fire sheets are the same pictures: same place, Size, Rotation, Lifetime, emitted in the same step.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
type Job = Runner.Job
type Look = { core: Color3, hot: Color3, main: Color3, deep: Color3, ink: Color3, smoke: Color3 }

local rgb = Color3.fromRGB
local BlastOwn = {}
BlastOwn.LOOK = {
	fire = { core = rgb(255, 243, 208), hot = rgb(255, 196, 84), main = rgb(255, 122, 26), deep = rgb(226, 58, 24), ink = rgb(84, 46, 58), smoke = rgb(108, 86, 98) },
	water = { core = rgb(232, 250, 255), hot = rgb(140, 222, 255), main = rgb(46, 156, 255), deep = rgb(28, 88, 224), ink = rgb(30, 50, 120), smoke = rgb(150, 190, 226) },
	storm = { core = rgb(255, 252, 224), hot = rgb(255, 232, 110), main = rgb(255, 204, 40), deep = rgb(110, 92, 255), ink = rgb(52, 44, 112), smoke = rgb(92, 92, 140) },
	void = { core = rgb(250, 232, 255), hot = rgb(222, 150, 255), main = rgb(164, 70, 255), deep = rgb(96, 28, 206), ink = rgb(46, 22, 86), smoke = rgb(84, 62, 122) },
	ice = { core = rgb(244, 255, 255), hot = rgb(186, 244, 255), main = rgb(104, 212, 255), deep = rgb(52, 128, 232), ink = rgb(52, 84, 148), smoke = rgb(196, 222, 240) },
	nature = { core = rgb(248, 255, 220), hot = rgb(200, 255, 120), main = rgb(92, 220, 70), deep = rgb(26, 140, 78), ink = rgb(24, 74, 62), smoke = rgb(96, 128, 104) },
} :: { [string]: Look }
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local STILL = NumberRange.new(0)

function BlastOwn.build(job: Job, ctx: any, kind: string, plan: any)
	local look: Look = BlastOwn.LOOK[ctx.element or "fire"] or BlastOwn.LOOK.fire
	local k: number = ctx.scale or 1
	local stone: Color3 = ctx.stone or rgb(92, 88, 112) -- colour of the ground that breaks up
	local dust: Color3 = ctx.color or rgb(176, 154, 142)
	local ground = (ctx.cf or CFrame.identity).Position
	local phone = not Quality.allows(2)
	local rng = Random.new(ctx.seed or 7)
	local only: number = ctx.layers or 99
	local first = plan.fires[1]
	local T: number = plan.flash
	local deepness: number = first.size / 11.5 -- layers of a big blast need bigger steps towards the camera

	local function spot(at: Vector3, size: Vector3?): Part
		return Build.part(job.model, CFrame.new(ground + at * k), (size or Vector3.one * 0.1) * k, { Transparency = 1 })
	end
	local function shoot(e: ParticleEmitter, at: number, n: number)
		Runner.at(job, at, function()
			e:Emit(n)
		end)
	end
	-- the hit star: dark twin a little larger, colour, white heart
	local function star(a: Part, at: number, size: number, life: number, z: number)
		local turn = NumberRange.new(rng:NextNumber(-60, 60))
		local function one(name: string, tint: Color3, grow: number, le: number, order: number, bright: number)
			shoot(Build.emitter(a, { Name = name, TextureName = "flip_starburst_4x4", Lifetime = NumberRange.new(life), Speed = STILL, Rotation = turn, LightEmission = le, Brightness = bright, ZOffset = (z + order) * deepness * k,
				Size = Build.ns(size * grow * k), Color = Build.cs(tint), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE }), at, 1)
		end
		one("StarInk", look.ink, 1.14, 0, 0, 1)
		one("StarColour", look.hot, 1, 1, 0.1, 2)
		one("StarHeart", look.core, 0.74, 1, 0.2, 2)
	end

	-- the giant one: light and splinters are sucked into a ball, the ball shrinks, then nothing moves
	if kind == "giant" and only >= 1 then
		local mid = Vector3.new(0, 20, 0)
		local a = spot(mid)
		shoot(Build.emitter(a, { Name = "Gather", TextureName = "ring_spikes", Lifetime = NumberRange.new(0.4), Speed = STILL, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(150), LightEmission = 1, Brightness = 2, ZOffset = 1,
			Size = Build.ns({ 0, 26 * k }, { 0.6, 11 * k }, { 1, 1.5 * k }), Color = Build.cs({ 0, look.deep }, { 0.6, look.main }, { 1, look.core }), Transparency = Build.ns({ 0, 1 }, { 0.25, 0.25 }, { 1, 0 }) }), 0, 2)
		shoot(Build.emitter(a, { Name = "GatherGlow", TextureName = "glow_soft", Lifetime = NumberRange.new(0.5), Speed = STILL, LightEmission = 1, Brightness = 1.6, ZOffset = 8 * k,
			Size = Build.ns({ 0, 20 * k }, { 1, 6 * k }), Color = Build.cs({ 0, look.deep }, { 1, look.hot }), Transparency = Build.ns({ 0, 1 }, { 0.4, 0.45 }, { 1, 0.1 }) }), 0, 1)
		local ball = Build.part(job.model, CFrame.new(ground + mid * k), Vector3.one * 0.1, { Shape = Enum.PartType.Ball, Color = look.core, Transparency = 1 })
		Motion.animate(job, 0.04, 0.42, Motion.linear, function(x: number)
			ball.Transparency = 0
			ball.Size = Vector3.one * k * (if x < 0.4 then 6 * x / 0.4 else 6 - 4.6 * ((x - 0.4) / 0.6) ^ 0.7)
		end)
		Runner.at(job, T, function()
			ball.Transparency = 1
		end)
	end

	-- 1 flash: star, a thin flare across, warm light on everything near
	if only >= 1 then
		local a = spot(first.at)
		star(a, T, plan.star * (if kind == "small" then 1.3 else 1.7), 0.2, 3)
		shoot(Build.emitter(a, { Name = "Heart", TextureName = "glow_soft", Lifetime = NumberRange.new(0.1), Speed = STILL, LightEmission = 1, Brightness = 1, ZOffset = 3.5 * deepness * k,
			Size = Build.ns({ 0, plan.star * 0.8 * k }, { 1, plan.star * 0.5 * k }), Color = Build.cs({ 0, look.core }, { 1, look.hot }), Transparency = Build.ns({ 0, 0.5 }, { 0.5, 0.4 }, { 1, 1 }) }), T, 1)
		shoot(Build.emitter(a, { Name = "Halo", TextureName = "glow_soft", Lifetime = NumberRange.new(first.life * 0.6), Speed = STILL, LightEmission = 1, ZOffset = -1.5 * k,
			Size = Build.ns({ 0, first.size * 1.5 * k }, { 1, first.size * 1.8 * k }), Color = Build.cs({ 0, look.main }, { 1, look.deep }), Transparency = Build.ns({ 0, 0.5 }, { 0.4, 0.72 }, { 1, 1 }) }), T + 0.02, 1)
		local light = Build.light(a, look.hot, 0, math.min(60, plan.light * k))
		Motion.animate(job, T, plan.lightTime, Motion.linear, function(x: number)
			light.Brightness = 3.2 - 2 * x
		end)
		Motion.animate(job, T + plan.lightTime, first.life * 0.6, Motion.linear, function(x: number)
			light.Brightness = 1.2 * (1 - x) ^ 2
		end)
	end

	-- 2 the fire, 3 the ones that follow; each is torn open by a ring of teeth
	for i, f in plan.fires do
		if Quality.level >= f.min and only >= (if i == 1 then 2 else 3) then
			local a = spot(f.at)
			local size = Build.ns({ 0, f.size * 0.92 * k }, { 0.18, f.size * 1.06 * k }, { 1, f.size * 1.2 * k })
			local turn = NumberRange.new(if i == 1 then 0 else rng:NextNumber(-25, 25))
			local function sheet(name: string, tint: ColorSequence, le: number, order: number, bright: number)
				shoot(Build.emitter(a, { Name = name .. i, TextureName = "nova_" .. name .. f.sheet, Lifetime = NumberRange.new(f.life), Speed = STILL, Rotation = turn, Size = size, Color = tint, LightEmission = le, Brightness = bright,
					ZOffset = (0.8 * (i - 1) + order) * deepness * k, Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE }), f.t, 1)
			end
			sheet("ink", Build.cs({ 0, look.ink }, { 0.5, look.ink }, { 1, look.ink:Lerp(look.smoke, 0.6) }), 0, 0, 1)
			sheet("body", Build.cs({ 0, look.hot }, { 0.07, look.main }, { 0.45, look.main }, { 0.75, look.deep }, { 1, look.deep }), 0.4, 0.2, 1.5)
			sheet("core", Build.cs({ 0, look.core }, { 0.1, look.core }, { 0.3, look.hot }, { 1, look.main }), 0.8, 0.3, 1.2)
			shoot(Build.emitter(a, { Name = "Teeth" .. i, TextureName = "flip_ringburst_4x4", Lifetime = NumberRange.new(0.3 + f.size * 0.008), Speed = STILL, Rotation = NumberRange.new(0, 360), Size = Build.ns({ 0, f.size * 0.9 * k }, { 1, f.size * 1.55 * k }),
				Color = Build.cs({ 0, look.core }, { 0.4, look.hot }, { 1, look.deep }), LightEmission = 1, Brightness = 1.8, ZOffset = (0.8 * i - 0.2) * deepness * k, Transparency = Build.ns({ 0, 0.1 }, { 1, 0.3 }), FlipbookLayout = GRID, FlipbookMode = ONCE }), f.t, 1)
			if i > 1 then
				star(a, f.t, f.size * 1.05, 0.17, 0.8 * i)
			end
		end
	end

	-- 4 smoke in clear tones, darker than the fire and behind it; torn away in pieces
	if only >= 4 then
		local b = plan.back
		local a = spot(b.at, b.box)
		for i = 1, 2 do
			shoot(Build.emitter(a, { Name = "Smoke" .. i, TextureName = "nova_cloud" .. i, Lifetime = NumberRange.new(b.life * 0.65, b.life * 0.95), Speed = NumberRange.new(0.5 * k, 2 * k), SpreadAngle = Vector2.new(80, 80), Drag = 2, Acceleration = Vector3.new(0, b.up * k * 0.45, 0),
				Rotation = NumberRange.new(-14, 14), RotSpeed = NumberRange.new(-5, 5), Size = Build.ns({ 0, b.from * k }, { 0.2, b.to * 0.84 * k }, { 1, b.to * 0.98 * k }), Color = Build.cs({ 0, look.deep:Lerp(look.smoke, 0.4) }, { 0.2, look.smoke }, { 1, look.smoke }), LightEmission = 0, LightInfluence = 0.25,
				ZOffset = -2 * k, Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE }), b.t + 0.04 * (i - 1), math.ceil((if phone then b.few else b.n) / 2))
		end
	end

	-- 5 matter: solid stones that fly, land, stay a moment and sink; splinters of light; sparks
	if only >= 5 then
		for i = 1, (if phone then math.ceil(plan.stones / 2) else plan.stones) do
			local turn, size = rng:NextNumber(0, 2 * math.pi), plan.stoneSize * rng:NextNumber(0.9, 2.2) * k
			local v = Vector3.new(math.cos(turn) * rng:NextNumber(0.35, 0.8), rng:NextNumber(0.6, 1.05), math.sin(turn) * rng:NextNumber(0.35, 0.8)) * plan.stoneSpeed * k
			local g = 78 * math.sqrt(k) * (if kind == "giant" then 1.15 else 1)
			local axis = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1) + 0.01).Unit
			local spin, tilt = rng:NextNumber(5, 12), rng:NextNumber(0, 6)
			local from = ground + Vector3.new(math.cos(turn), 0.6, math.sin(turn)) * first.size * 0.18 * k
			local land = (v.Y + math.sqrt(v.Y * v.Y + 2 * g * math.max(0.01, from.Y - ground.Y - size * 0.3))) / g
			local shade = stone:Lerp(look.ink, rng:NextNumber(0, 0.4))
			local dims = Vector3.new(size, size * rng:NextNumber(0.6, 0.85), size * rng:NextNumber(0.7, 0.95))
			local warm: Color3 = shade:Lerp(look.main, 0.1)
			local a = Build.part(job.model, CFrame.new(from), dims, { Material = Enum.Material.SmoothPlastic, Color = shade, Transparency = 1 })
			local b = Build.part(job.model, CFrame.new(from), dims * 0.86, { Material = Enum.Material.SmoothPlastic, Color = warm, Transparency = 1 }) -- a second block turned inside the first: a broken stone, not a dice
			local stay: number = math.max(0.5, job.life - T - 0.6 - land * 1.2)
			Motion.animate(job, T + 0.03, land + stay, Motion.linear, function(x: number)
				local t = math.min(x * (land + stay), land)
				local rest = math.clamp((x * (land + stay) - land - stay + 0.4) / 0.4, 0, 1) -- sinks into the ground at the end
				local cf = CFrame.new(from + v * t - Vector3.new(0, 0.5 * g * t * t + rest * size, 0)) * CFrame.fromAxisAngle(axis, tilt + spin * t)
				a.CFrame, b.CFrame = cf, cf * CFrame.Angles(0.7, 0.75, 0.3)
				local seen = if x >= 1 then 1 else 0
				a.Transparency, b.Transparency = seen, seen
			end)
		end
		local mid = spot(first.at)
		local wide = math.min(first.size * 1.75, first.at.Y * 1.6) * k -- never through the floor
		shoot(Build.emitter(mid, { Name = "Splinters", TextureName = "burst_shards", Lifetime = NumberRange.new(0.34 + first.size * 0.006), Speed = STILL, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-20, 20), LightEmission = 1, Brightness = 1.8, ZOffset = 2.6 * k,
			Size = Build.ns({ 0, wide * 0.4 }, { 0.35, wide * 0.78 }, { 1, wide }), Color = Build.cs({ 0, look.core }, { 0.5, look.hot }, { 1, look.deep }), Transparency = Build.ns({ 0, 0 }, { 0.6, 0.15 }, { 1, 1 }) }), T + 0.04, if kind == "small" then 1 else 2)
		shoot(Build.emitter(mid, { Name = "Sparks", TextureName = "spark_streak", Lifetime = NumberRange.new(0.35, 0.95), Speed = NumberRange.new(plan.sparkSpeed * 0.4 * k, plan.sparkSpeed * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Acceleration = Vector3.new(0, -24, 0),
			Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(-90), Size = Build.ns({ 0, plan.star * 0.2 * k }, { 0.5, plan.star * 0.11 * k }, { 1, 0 }), Color = Build.cs({ 0, look.core }, { 0.3, look.hot }, { 1, look.main }), LightEmission = 1, Brightness = 2.4, ZOffset = 2.5 * k,
			Transparency = Build.ns(0) }), T + 0.03, Quality.count(plan.sparks, 5))
	end

	-- 6 pressure: a shell of light, rings on the floor, cracks that glow and cool, slabs that tip up round the crater, dust that is pushed out
	if only >= 6 then
		local flat = CFrame.new(ground + Vector3.new(0, 0.12, 0))
		local R: number = plan.ring * k
		shoot(Build.emitter(spot(first.at), { Name = "Shell", TextureName = "ring_spikes", Lifetime = NumberRange.new(0.24 + plan.ring * 0.004), Speed = STILL, Rotation = NumberRange.new(0, 360), LightEmission = 1, Brightness = 1.6, ZOffset = -1 * k,
			Size = Build.ns({ 0, first.size * 0.9 * k }, { 0.4, first.size * 1.9 * k }, { 1, first.size * 2.4 * k }), Color = Build.cs({ 0, look.core }, { 0.4, look.hot }, { 1, look.deep }), Transparency = Build.ns({ 0, 0.1 }, { 0.4, 0.45 }, { 1, 1 }) }), T + 0.02, 1)
		local wave = Build.glowCard(job.model, flat, "ring_wave", look.hot, 0.1)
		local wind = Build.glowCard(job.model, flat * CFrame.new(0, 0.1, 0) * CFrame.Angles(0, 1.3, 0), "ring_wind", look.main, 0.2)
		local span = 0.36 + plan.ring * 0.008
		Motion.animate(job, T + 0.03, span, Motion.outCubic, function(x: number)
			wave(R * (1 + 1.6 * x), if x >= 1 then 1 else 0.05 + 0.95 * x ^ 1.6)
		end)
		Motion.animate(job, T + 0.08, span * (if kind == "small" then 1.1 else 1.5), Motion.outCubic, function(x: number)
			wind(R * (0.8 + 1.5 * x), if x >= 1 then 1 else 0.25 + 0.75 * x ^ 2)
		end)
		if plan.crack > 0 then
			local c = plan.crack * 4.4 * k
			local under = flat * CFrame.Angles(0, rng:NextNumber(0, 6), 0)
			local dark = Build.card(job.model, under * CFrame.new(0, -0.05, 0), Vector2.one * c, "crack_floor", look.ink:Lerp(rgb(0, 0, 0), 0.45), 1)
			local glow = Build.glowCard(job.model, under * CFrame.new(0, 0.02, 0), "crack_floor", look.main, 0.05)
			local cool = job.life - T - 1.1
			Motion.animate(job, T + 0.03, cool, Motion.linear, function(x: number)
				Build.cardSet(dark, nil, nil, 0.05)
				glow(c, math.min(1, 0.02 + 0.98 * x ^ 0.8))
			end)
			Motion.animate(job, job.life - 0.9, 0.8, Motion.linear, function(x: number)
				Build.cardSet(dark, nil, nil, 0.05 + 0.95 * x)
			end)
			local n = if phone then 8 else 14
			for i = 1, n do
				local turn = (i + rng:NextNumber(-0.3, 0.3)) / n * 2 * math.pi
				local big = plan.crack * (if i % 3 == 0 then rng:NextNumber(0.42, 0.54) else rng:NextNumber(0.18, 0.34)) * k
				local out = plan.crack * (if i % 3 == 0 then rng:NextNumber(0.84, 0.95) else rng:NextNumber(0.92, 1.3)) * k
				local base = CFrame.new(ground) * CFrame.Angles(0, turn, 0) * CFrame.new(0, 0, -out) * CFrame.Angles(0, rng:NextNumber(-0.45, 0.45), 0)
				local lean = math.rad(rng:NextNumber(20, 56))
				local roll = rng:NextNumber(-0.22, 0.22)
				local shade = stone:Lerp(look.ink, rng:NextNumber(0, 0.3))
				local slab = Build.part(job.model, base, Vector3.new(big * rng:NextNumber(0.8, 1.2), big * 0.34, big * 1.25), { Material = Enum.Material.SmoothPlastic, Color = shade, Transparency = 1 })
				local hot = Build.part(job.model, base, slab.Size * Vector3.new(0.8, 0.5, 0.8), { Color = look.deep, Transparency = 1 }) -- the broken underside still glows
				local wait = T + 0.05 + rng:NextNumber(0, 0.05)
				local function pose(up: number, sink: number)
					local cf = base * CFrame.new(0, (up - 0.7 - sink * 1.4) * big * 0.55, 0) * CFrame.Angles(lean * up, 0, roll * up)
					slab.CFrame = cf
					hot.CFrame = cf * CFrame.new(0, -big * 0.1, 0)
				end
				Motion.animate(job, wait, 0.22, Motion.outBack, function(x: number)
					slab.Transparency, hot.Transparency = 0, 0
					pose(x, 0)
				end)
				Motion.animate(job, wait + 0.22, cool * 0.4, Motion.linear, function(x: number)
					hot.Color = look.deep:Lerp(shade, x)
				end)
				Motion.animate(job, job.life - 0.8, 0.7, Motion.inCubic, function(x: number)
					pose(1, x)
				end)
			end
		end
		local s = plan.skirt
		if s then
			local n = if phone then s.few else s.n
			for i = 1, n do
				local turn = (i + rng:NextNumber(-0.25, 0.25)) / n * 2 * math.pi
				local out = Vector3.new(math.cos(turn), 0, math.sin(turn))
				local a = Build.part(job.model, CFrame.lookAt(ground + (out * s.r + Vector3.new(0, s.size * 0.55, 0)) * k, ground + (out * s.r * 3 + Vector3.new(0, s.size * 0.67, 0)) * k), Vector3.one * 0.1, { Transparency = 1 })
				local big = s.size * rng:NextNumber(0.75, 1.15) * k
				shoot(Build.emitter(a, { Name = "Dust", TextureName = "nova_cloud" .. (i % 2 + 1), EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(s.life * 0.55, s.life * 0.85), Speed = NumberRange.new(s.speed * 0.75 * k, s.speed * k), SpreadAngle = Vector2.new(4, 4), Drag = 3.4, Acceleration = Vector3.new(0, 1.2 * k, 0),
					Rotation = NumberRange.new(-12, 12), Size = Build.ns({ 0, big * 0.5 }, { 0.25, big * 0.95 }, { 1, big * 1.15 }), Color = Build.cs({ 0, dust:Lerp(look.hot, 0.45) }, { 0.3, dust }, { 1, dust:Lerp(look.smoke, 0.4) }), LightEmission = 0, LightInfluence = 0.25, ZOffset = 0.6,
					Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE }), s.t + rng:NextNumber(0, 0.05), 1)
			end
		end
	end

	Screen.kick(job, T + 0.03, plan.kick, plan.kickTime, ground, plan.reach * k)
	Sounds.at(job, T, "blast_" .. kind, spot(first.at), 1, plan.reach * 2 * k)
end

return BlastOwn
