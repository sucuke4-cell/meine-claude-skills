--!strict
-- Demo 4 – Frost Uppercut (Tier 4, elemental special). Timeline:
--   0.00-0.55 CHARGE   frost streaks converge into the right fist, fist glow grows, ground ring tightens
--   0.55      RELEASE  flash above the fist, small cold colour pulse, shake
--   0.60-1.05 IMPACT   6 ice spikes erupt one after another in a line in front (geometry, not particles),
--                      each with a frost ring and a puff of mist
--   1.70      SHATTER  spikes burst into shards, glitter, low cold mist drifts
--   2.60      CLEANUP  everything is gone (job end destroys the model)
-- The server decides damage; this only draws.
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Motion, Runner, Char, Quality, Screen =
	VfxKit.Build, VfxKit.Motion, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Screen
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local ICE = Color3.fromRGB(127, 224, 255)
local PALE = Color3.fromRGB(223, 249, 255)
local DEEP = Color3.fromRGB(11, 53, 80)

local function build(job: Job, ctx: Ctx)
	local s = ctx.scale or 1
	local base = VfxKit.rootCF(ctx.character) or ctx.cf or CFrame.identity
	local rng: Random = job.data.rng
	local hand = Char.rightHand(ctx.character)
	local function fist(): CFrame
		if hand and hand.Parent then
			return hand.CFrame
		end
		return base * CFrame.new(1.5, 0, -1)
	end

	-- CHARGE ------------------------------------------------------------------------------------------
	local gather = Build.part(job.model, fist(), Vector3.new(9, 9, 9) * s, { Transparency = 1, Shape = Enum.PartType.Ball })
	local inward = Build.emitter(gather, {
		TextureName = "spark_streak",
		Color = Build.cs({ 0, PALE }, { 1, ICE }),
		Shape = Enum.ParticleEmitterShape.Sphere,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Squash = Build.ns(1.5),
		Size = Build.ns({ 0, 0.25 }, { 1, 0.05 }),
		Lifetime = NumberRange.new(0.3, 0.35),
		Speed = NumberRange.new(14 * s),
		Rate = Quality.count(60),
	})
	local core = Build.anchor(job.model, fist())
	local fistGlow = Build.emitter(core, {
		TextureName = "glow_soft",
		Color = Build.cs(ICE),
		Size = Build.ns(1.5 * s),
		Transparency = Build.ns({ 0, 0.3 }, { 1, 1 }),
		Lifetime = NumberRange.new(0.15),
		Speed = NumberRange.new(0),
		Rate = 30,
		LockedToPart = true,
	})
	local light = Build.light(core, ICE, 0, 10 * s)
	Runner.at(job, 0, function()
		inward.Enabled = true
		fistGlow.Enabled = true
	end)
	Motion.animate(job, 0, 0.55, Motion.inCubic, function(k: number)
		fistGlow.Size = Build.ns((1.2 + 2.3 * k) * s)
		light.Brightness = 2 * k
	end)
	local chargeRing = Build.card(job.model, Char.feet(base, ctx.character) * CFrame.new(0, 0.1, 0), Vector2.new(1, 1), "ring_thin", ICE, 0.3)
	Motion.growCard(job, chargeRing, 0, 0.55, Vector2.new(10, 10) * s, Vector2.new(4, 4) * s, 0.6, 0.1, Motion.inCubic)
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local f = fist()
		gather.CFrame = f
		core.CFrame = f
		return j.t > 0.7
	end)

	-- RELEASE -----------------------------------------------------------------------------------------
	local flash = Build.emitter(core, {
		TextureName = "glint_star4",
		Color = Build.cs(PALE),
		Size = Build.ns({ 0, 5 * s }, { 1, 1 }),
		Lifetime = NumberRange.new(0.1),
		Speed = NumberRange.new(0),
		ZOffset = 3,
	})
	Runner.at(job, 0.55, function()
		inward.Enabled = false
		fistGlow.Enabled = false
		flash:Emit(2)
		Build.cardSet(chargeRing, nil, nil, 1)
	end)
	Screen.pulse(job, 0.55, 0.45, Color3.fromRGB(210, 240, 255), 0.08, 0.12, -0.2)
	Screen.shake(job, 0.58, 0.35, 0.3)
	Motion.animate(job, 0.55, 0.4, Motion.outCubic, function(k: number)
		light.Brightness = 3 * (1 - k)
	end)

	-- IMPACT: spikes in a line ------------------------------------------------------------------------
	local feet = Char.feet(base, ctx.character)
	local spikes: { { outer: BasePart, inner: BasePart, cf: CFrame, h: number } } = {}
	local count = if Quality.allows(2) then 6 else 4
	local mistPuff = Build.anchor(job.model, feet)
	local mist = Build.emitter(mistPuff, {
		TextureName = "smoke_puff",
		Color = Build.cs(PALE),
		LightEmission = 0.3,
		Size = Build.ns({ 0, 2 * s }, { 1, 5 * s }),
		Transparency = Build.ns({ 0, 0.5 }, { 1, 1 }),
		Lifetime = NumberRange.new(0.9, 1.4),
		Speed = NumberRange.new(1, 3),
		SpreadAngle = Vector2.new(70, 20),
		Acceleration = Vector3.new(0, 0.6, 0),
		Drag = 1.5,
		RotSpeed = NumberRange.new(-20, 20),
	})
	for i = 1, count do
		local dist = (2.5 + i * 2.6) * s
		local h = (7.5 - i * 0.8) * s
		local lean = CFrame.Angles(math.rad(rng:NextNumber(-12, 12)), 0, math.rad(rng:NextNumber(-14, 14)))
		local cf = feet * CFrame.new(rng:NextNumber(-0.6, 0.6), 0, -dist) * lean
		local outer = Build.part(job.model, cf, Vector3.new(1, 0.01, 1), {
			Material = Enum.Material.Glass, Color = ICE, Transparency = 0.25, Reflectance = 0.1,
		})
		local inner = Build.part(job.model, cf, Vector3.new(0.5, 0.01, 0.5), {
			Material = Enum.Material.Neon, Color = PALE, Transparency = 0.2,
		})
		spikes[i] = { outer = outer, inner = inner, cf = cf, h = h }
		local at = 0.6 + (i - 1) * 0.07
		local w = (1.5 - i * 0.12) * s
		Motion.animate(job, at, 0.16, Motion.outBack, function(k: number)
			local hh = math.max(0.01, h * k)
			outer.Size = Vector3.new(w, hh, w)
			outer.CFrame = cf * CFrame.new(0, hh / 2, 0) * CFrame.Angles(0, math.rad(45), 0)
			inner.Size = Vector3.new(w * 0.45, hh * 0.92, w * 0.45)
			inner.CFrame = outer.CFrame
		end)
		local frost = Build.card(job.model, cf * CFrame.new(0, 0.08, 0), Vector2.new(1, 1), "ring_thin", ICE, 1)
		Motion.growCard(job, frost, at, 0.35, Vector2.new(1, 1) * s, Vector2.new(5, 5) * s, 0.1, 1)
		Runner.at(job, at, function()
			mistPuff.CFrame = cf
			mist:Emit(Quality.count(3, 1))
		end)
	end

	-- SHATTER -----------------------------------------------------------------------------------------
	local shardHolder = Build.anchor(job.model, feet)
	local shards = Build.emitter(shardHolder, {
		TextureName = "shard",
		Color = Build.cs({ 0, PALE }, { 1, ICE }),
		LightEmission = 0.6,
		Size = Build.ns({ 0, 0.6 * s }, { 1, 0.2 * s }),
		Lifetime = NumberRange.new(0.6, 0.9),
		Speed = NumberRange.new(10, 18),
		SpreadAngle = Vector2.new(70, 70),
		Acceleration = Vector3.new(0, -40, 0),
		Drag = 2,
		Rotation = NumberRange.new(0, 360),
		RotSpeed = NumberRange.new(-400, 400),
	})
	local glitter = Build.emitter(shardHolder, {
		TextureName = "glint_star4",
		Color = Build.cs(PALE),
		Size = Build.ns({ 0, 0 }, { 0.3, 0.3 }, { 1, 0 }),
		Lifetime = NumberRange.new(0.5, 0.9),
		Speed = NumberRange.new(1, 3),
		SpreadAngle = Vector2.new(180, 180),
	})
	Runner.at(job, 1.7, function()
		for _, sp in spikes do
			shardHolder.CFrame = sp.cf * CFrame.new(0, sp.h * 0.5, 0)
			shards:Emit(Quality.count(8, 3))
			glitter:Emit(Quality.count(5, 2))
			mistPuff.CFrame = sp.cf
			mist:Emit(Quality.count(2, 1))
			sp.outer.Transparency = 1
			sp.inner.Transparency = 1
		end
	end)
	-- dark ink on the floor along the spike line (reads on bright ground), fades during the residual
	local scar = Build.card(job.model, feet * CFrame.new(0, 0.05, -(3 + count * 1.3) * s), Vector2.new(3 * s, count * 2.8 * s), "smoke_puff", DEEP, 1)
	Motion.growCard(job, scar, 0.6, 0.4, Vector2.new(2 * s, 2 * s), Vector2.new(3 * s, count * 2.8 * s), 0.7, 0.45)
	Motion.animate(job, 1.8, 0.8, Motion.inCubic, function(k: number)
		Build.cardSet(scar, nil, nil, 0.45 + 0.55 * k)
	end)
end

return {
	kind = "burst",
	life = 2.6,
	build = build,
}
