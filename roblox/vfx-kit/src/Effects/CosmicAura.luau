--!strict
-- Demo 2 – Celestial Orrery Aura (Tier 4, collectible RNG-aura style, original design).
-- Activation (0-0.9 s): stars implode into the chest, white flash, rune circle unfolds.
-- Idle: rotating rune ground circle + outer ring, rune halo behind the head (counter-spin),
--       3 planets with tilted rings orbit at different heights/speeds, star column rises, soft violet light.
-- Movement: planets trail a little behind (lag), column thins while running.
-- Deactivation: planets spiral in and shrink, circles shrink, last stars rise.
-- Cost: 3 emitters (~60 alive at quality 2), 3 cards, 6 parts, 1 light.
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Motion, Runner, Char, Quality, Screen =
	VfxKit.Build, VfxKit.Motion, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Screen
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local GOLD = Color3.fromRGB(255, 210, 122)
local VIOLET = Color3.fromRGB(143, 107, 255)
local DEEP = Color3.fromRGB(70, 40, 160)
local PLANETS = {
	{ color = Color3.fromRGB(255, 154, 92), size = 1.0, radius = 4.2, height = 1.2, speed = 0.9, tilt = 18 },
	{ color = Color3.fromRGB(107, 214, 255), size = 0.8, radius = 5.0, height = 2.6, speed = -0.6, tilt = -24 },
	{ color = Color3.fromRGB(231, 182, 255), size = 0.6, radius = 3.6, height = 3.8, speed = 1.3, tilt = 30 },
}

local function build(job: Job, ctx: Ctx)
	local s = ctx.scale or 1
	local follow = Char.follower(ctx.character, ctx.cf or CFrame.identity)
	local rng: Random = job.data.rng
	local grow = 0 -- 0..1 formation progress, also used to shrink on deactivation
	local lagged = follow().Position

	-- activation: stars converge from a sphere around the character
	local implode = Build.part(job.model, follow(), Vector3.new(16, 16, 16) * s, { Transparency = 1, Shape = Enum.PartType.Ball })
	local inward = Build.emitter(implode, {
		TextureName = "glow_soft",
		Color = Build.cs(Color3.fromRGB(216, 200, 255)),
		Shape = Enum.ParticleEmitterShape.Sphere,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
		Size = Build.ns({ 0, 0.3 * s }, { 1, 0.05 }),
		Lifetime = NumberRange.new(0.6, 0.7),
		Speed = NumberRange.new(12 * s, 13 * s),
	})
	local core = Build.anchor(job.model, follow())
	local flash = Build.emitter(core, {
		TextureName = "glint_star4",
		Color = Build.cs(Color3.fromRGB(255, 242, 200)),
		Size = Build.ns({ 0, 2 * s }, { 0.3, 9 * s }, { 1, 0 }),
		Lifetime = NumberRange.new(0.25),
		Speed = NumberRange.new(0),
		ZOffset = 2,
	})
	Runner.at(job, 0, function()
		inward:Emit(Quality.count(40, 10))
	end)
	Runner.at(job, 0.62, function()
		flash:Emit(1)
	end)
	Screen.pulse(job, 0.62, 0.5, Color3.fromRGB(230, 220, 255), 0.15, 0.1, 0.1)
	Motion.animate(job, 0.6, 0.6, Motion.outBack, function(k: number)
		grow = k
	end)

	-- ground: rune circle + outer ring, halo behind the head
	local runes = Build.card(job.model, follow(), Vector2.new(0.1, 0.1), "ring_runes", GOLD, 0)
	local outer = Build.card(job.model, follow(), Vector2.new(0.1, 0.1), "ring_thin", VIOLET, 0.2)
	local halo = Build.card(job.model, follow(), Vector2.new(0.1, 0.1), "ring_runes", GOLD, 0.15)

	-- planets with tilted rings
	local planets: { { ball: BasePart, ring: BasePart, cfg: typeof(PLANETS[1]), phase: number, glow: ParticleEmitter } } = {}
	for i, cfg in PLANETS do
		local ball = Build.part(job.model, follow(), Vector3.one * 0.01, {
			Shape = Enum.PartType.Ball, Color = cfg.color, Material = Enum.Material.Neon,
		})
		local ring = Build.card(job.model, follow(), Vector2.new(0.1, 0.1), "ring_thin", Color3.new(1, 1, 1), 0.2)
		local glow = Build.emitter(ball, {
			TextureName = "glow_soft",
			Color = Build.cs(cfg.color),
			Size = Build.ns(cfg.size * 2.6 * s),
			Transparency = Build.ns({ 0, 0.55 }, { 1, 1 }),
			Lifetime = NumberRange.new(0.3),
			Speed = NumberRange.new(0),
			Rate = 12,
			LockedToPart = true,
			ZOffset = -1,
		})
		planets[i] = { ball = ball, ring = ring, cfg = cfg, phase = rng:NextNumber() * math.pi * 2, glow = glow }
	end

	-- star column: tall invisible box emitting tiny rising stars
	local column = Build.part(job.model, follow(), Vector3.new(3.5, 1, 3.5) * s, { Transparency = 1 })
	local stars = Build.emitter(column, {
		TextureName = "glint_star4",
		Color = Build.cs({ 0, Color3.fromRGB(255, 242, 200) }, { 1, VIOLET }),
		Size = Build.ns({ 0, 0 }, { 0.2, 0.35 * s }, { 1, 0 }),
		Lifetime = NumberRange.new(1.5, 2.5),
		Speed = NumberRange.new(2, 4),
		EmissionDirection = Enum.NormalId.Top,
		SpreadAngle = Vector2.new(8, 8),
		Rate = Quality.count(16),
	})
	local light = Build.light(column, DEEP, 1.2, 14 * s)
	Runner.at(job, 0.62, function()
		stars.Enabled = true
	end)

	Runner.every(job, function(j: Job, dt: number): boolean?
		local cf = follow()
		local feet = Char.feet(cf, ctx.character)
		lagged = lagged:Lerp(cf.Position, math.clamp(dt * 6, 0, 1))
		local g = grow
		Build.cardSet(runes, Vector2.new(11, 11) * s * g, nil, nil)
		Build.cardMove(runes, feet * CFrame.new(0, 0.08, 0) * CFrame.Angles(0, j.t * 0.35, 0))
		Build.cardSet(outer, Vector2.new(13, 13) * s * g * (1 + 0.03 * math.sin(j.t * 2)), nil, nil)
		Build.cardMove(outer, feet * CFrame.new(0, 0.06, 0))
		Build.cardSet(halo, Vector2.new(3.4, 3.4) * s * g, nil, nil)
		Build.cardMove(halo, cf * CFrame.new(0, 2.6 * s, 0.9 * s) * CFrame.Angles(math.rad(90), 0, 0) * CFrame.Angles(0, -j.t * 0.8, 0))
		local center = CFrame.new(lagged) * (cf - cf.Position)
		for _, p in planets do
			local c = p.cfg
			local a = j.t * c.speed + p.phase
			local r = c.radius * s * g
			local pos = (center * CFrame.new(math.cos(a) * r, (c.height - 3) * s + 0.25 * math.sin(j.t * 1.7 + p.phase), math.sin(a) * r)).Position
			p.ball.Size = Vector3.one * c.size * s * g
			p.ball.CFrame = CFrame.new(pos)
			Build.cardSet(p.ring, Vector2.new(2.6, 2.6) * c.size * s * g, nil, nil)
			Build.cardMove(p.ring, CFrame.new(pos) * CFrame.Angles(math.rad(c.tilt), j.t * 0.5, math.rad(c.tilt * 0.5)))
		end
		column.CFrame = feet
		stars.Rate = if Char.speed(ctx.character) > 4 then Quality.count(6) else Quality.count(16)
		implode.CFrame = cf
		core.CFrame = cf
		return false
	end)

	table.insert(job.onStop, function(j: Job)
		stars.Enabled = false
		for _, p in planets do
			p.glow.Enabled = false
		end
		local g0 = grow
		Motion.animate(j, j.t, 0.7, Motion.inCubic, function(k: number)
			grow = g0 * (1 - k)
			light.Brightness = 1.2 * (1 - k)
		end)
	end)
end

return {
	kind = "aura",
	fadeOut = 0.8,
	build = build,
}
