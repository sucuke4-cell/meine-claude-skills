--!strict
-- Demo 5 – Storm Ascension (Tier 5, cinematic transformation). ~3 s, then hands over to the StormAura loop.
--   0.00-1.20 WIND-UP  screen darkens, camera pushes in (FOV 70 -> 58), wind rings implode, dust at the feet
--   1.20-1.60 STRIKE   3 lightning bolts from the sky hit the character, light pillar, white flash, heavy shake
--   1.70      BURST    shockwave ring, rune circle stamps in, dust blast outward, camera eases back
--   2.00      AURA     StormAura starts (ctx.onAura(handle) receives it; stop it with handle:stop() or VfxKit.stopAll())
-- Everything screen-related (FOV, colour) is restored in cleanup, even if the effect errors.
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Motion, Runner, Char, Quality, Screen, Lightning =
	VfxKit.Build, VfxKit.Motion, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Screen, VfxKit.Lightning
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local SKY = Color3.fromRGB(159, 182, 255)
local BOLT = Color3.fromRGB(255, 246, 176)
local GOLD = Color3.fromRGB(255, 205, 70)
local CYAN = Color3.fromRGB(127, 224, 255)

local function build(job: Job, ctx: Ctx, kit: any)
	local s = ctx.scale or 1
	local follow = Char.follower(ctx.character, ctx.cf or CFrame.identity)
	local rng: Random = job.data.rng

	-- WIND-UP -------------------------------------------------------------------------------------------
	Screen.pulse(job, 0, 1.6, Color3.fromRGB(170, 185, 230), -0.12, 0.15, -0.35)
	local zoom = Screen.zoom(job)
	Motion.animate(job, 0, 1.2, Motion.inOutSine, function(k: number)
		zoom(-12 * k)
	end)
	Motion.animate(job, 1.7, 0.8, Motion.outCubic, function(k: number)
		zoom(-12 * (1 - k))
	end)
	local feet = Char.feet(follow(), ctx.character)
	for i = 0, 2 do -- three rings implode one after another
		local ring = Build.card(job.model, feet * CFrame.new(0, 0.1 + i * 0.02, 0), Vector2.new(1, 1), "ring_thin", SKY, 1)
		local at = i * 0.35
		Motion.growCard(job, ring, at, 0.6, Vector2.new(18, 18) * s, Vector2.new(2, 2) * s, 0.9, 0.2, Motion.inCubic)
		Runner.at(job, at + 0.6, function()
			Build.cardSet(ring, nil, nil, 1)
		end)
	end
	local dustHolder = Build.part(job.model, feet, Vector3.new(8, 0.2, 8) * s, { Transparency = 1 })
	local dust = Build.emitter(dustHolder, {
		TextureName = "smoke_puff",
		Color = Build.cs(Color3.fromRGB(150, 150, 165)),
		LightEmission = 0,
		Size = Build.ns({ 0, 1.5 * s }, { 1, 3 * s }),
		Transparency = Build.ns({ 0, 0.55 }, { 1, 1 }),
		Lifetime = NumberRange.new(0.8, 1.2),
		Speed = NumberRange.new(1, 2),
		SpreadAngle = Vector2.new(80, 10),
		RotSpeed = NumberRange.new(-30, 30),
		Rate = Quality.count(10),
	})
	Runner.at(job, 0.1, function()
		dust.Enabled = true
	end)

	-- STRIKE ------------------------------------------------------------------------------------------
	local bolts = {}
	for i = 1, 3 do
		bolts[i] = Lightning.new(job.model, 24, GOLD, 0.45 * s)
	end
	local strikeOn = false
	local nextShape = 0
	Runner.at(job, 1.2, function()
		strikeOn = true
	end)
	Runner.at(job, 1.6, function()
		strikeOn = false
		for _, b in bolts do
			Lightning.show(b, false)
		end
	end)
	Runner.every(job, function(j: Job, _dt: number): boolean?
		if strikeOn and j.t >= nextShape then
			nextShape = j.t + 0.05
			local target = follow().Position
			for i, b in bolts do
				local top = target + Vector3.new((i - 2) * 6 * s + rng:NextNumber(-2, 2), 45 * s, rng:NextNumber(-4, 4))
				Lightning.shape(b, top, target + Vector3.new(0, 1, 0), 1.3 * s, rng)
				Lightning.show(b, rng:NextNumber() < 0.85) -- flicker
			end
		end
		return j.t > 1.65
	end)
	local pillar = Build.part(job.model, CFrame.new(feet.Position + Vector3.new(0, 30 * s, 0)), Vector3.new(0.1, 60 * s, 0.1), {
		Shape = Enum.PartType.Cylinder, Color = BOLT, Transparency = 1,
	})
	pillar.CFrame = CFrame.new(feet.Position + Vector3.new(0, 30 * s, 0)) * CFrame.Angles(0, 0, math.rad(90))
	Motion.animate(job, 1.2, 0.5, Motion.outCubic, function(k: number)
		local w = 2.2 * s * math.sin(k * math.pi) -- slim, so the character stays visible
		pillar.Size = Vector3.new(60 * s, math.max(0.1, w), math.max(0.1, w))
		pillar.Transparency = 0.75 + 0.25 * k
	end)
	local core = Build.anchor(job.model, follow())
	local flash = Build.emitter(core, {
		TextureName = "glint_star4",
		Color = Build.cs(Color3.new(1, 1, 1)),
		Size = Build.ns({ 0, 4 * s }, { 1, 1.5 }),
		Lifetime = NumberRange.new(0.12),
		Speed = NumberRange.new(0),
		ZOffset = 3,
	})
	local light = Build.light(core, BOLT, 0, 30 * s)
	Runner.at(job, 1.22, function()
		core.CFrame = follow()
		flash:Emit(2)
	end)
	Motion.animate(job, 1.2, 0.5, Motion.outCubic, function(k: number)
		light.Brightness = 2 * (1 - k)
	end)
	Screen.pulse(job, 1.22, 0.35, Color3.fromRGB(255, 250, 225), 0.1, 0.12, 0)
	Screen.shake(job, 1.22, 0.8, 0.45)

	-- BURST -------------------------------------------------------------------------------------------
	local shock = Build.card(job.model, feet * CFrame.new(0, 0.12, 0), Vector2.new(1, 1), "ring_thin", CYAN, 1)
	Motion.growCard(job, shock, 1.7, 0.55, Vector2.new(3, 3) * s, Vector2.new(42, 42) * s, 0, 1)
	local stamp = Build.card(job.model, feet * CFrame.new(0, 0.09, 0), Vector2.new(1, 1), "ring_runes", BOLT, 1)
	Motion.growCard(job, stamp, 1.7, 0.25, Vector2.new(14, 14) * s, Vector2.new(9, 9) * s, 0, 0.3, Motion.outBack)
	local blast = Build.emitter(dustHolder, {
		TextureName = "smoke_puff",
		Color = Build.cs(Color3.fromRGB(170, 175, 190)),
		LightEmission = 0,
		Shape = Enum.ParticleEmitterShape.Cylinder,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward,
		Size = Build.ns({ 0, 2 * s }, { 1, 4.5 * s }),
		Transparency = Build.ns({ 0, 0.4 }, { 1, 1 }),
		Lifetime = NumberRange.new(0.7, 1),
		Speed = NumberRange.new(18, 26),
		Drag = 4,
		RotSpeed = NumberRange.new(-40, 40),
	})
	Runner.at(job, 1.7, function()
		dust.Enabled = false
		blast:Emit(Quality.count(24, 8))
	end)

	-- AURA --------------------------------------------------------------------------------------------
	Runner.at(job, 2.0, function(j: Job)
		local aura = kit.play("StormAura", { character = ctx.character, cf = ctx.cf, scale = s })
		j.data.aura = aura
		if ctx.onAura and aura then
			ctx.onAura(aura) -- hand the running aura to the caller, who can stop it later
		end
	end)
end

return {
	kind = "sequence",
	life = 3.0,
	build = build,
}
