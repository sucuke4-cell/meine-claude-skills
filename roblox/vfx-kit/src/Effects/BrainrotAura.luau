--!strict
-- Demo 1 – Rainbow Party Aura (Tier 2, brainrot/simulator style).
-- Activation: sparkle pop + ring grows. Idle: bouncing rainbow sparkles, hue-cycling ground ring, star crown.
-- Movement: sparkle trail at the feet while running. Deactivation: emitters off, ring shrinks.
-- Cost: 3 emitters (~25 particles alive at quality 2), 1 card, 5 small parts. No lights.
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Motion, Runner, Char, Quality = VfxKit.Build, VfxKit.Motion, VfxKit.Runner, VfxKit.Char, VfxKit.Quality
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local RAINBOW = ColorSequence.new({
	ColorSequenceKeypoint.new(0.0, Color3.fromRGB(255, 77, 109)),
	ColorSequenceKeypoint.new(0.2, Color3.fromRGB(255, 168, 58)),
	ColorSequenceKeypoint.new(0.4, Color3.fromRGB(255, 225, 77)),
	ColorSequenceKeypoint.new(0.6, Color3.fromRGB(77, 255, 136)),
	ColorSequenceKeypoint.new(0.8, Color3.fromRGB(77, 201, 255)),
	ColorSequenceKeypoint.new(1.0, Color3.fromRGB(166, 107, 255)),
})

local function build(job: Job, ctx: Ctx)
	local scale = ctx.scale or 1
	local follow = Char.follower(ctx.character, ctx.cf or CFrame.identity)

	-- body volume that emits sparkles (an invisible box around the character)
	local body = Build.part(job.model, follow(), Vector3.new(4.5, 5.5, 4.5) * scale, {
		Transparency = 1, Material = Enum.Material.SmoothPlastic,
	})
	local sparkles = Build.emitter(body, {
		TextureName = "emoji_sparkle",
		Color = RAINBOW,
		LightEmission = 0.2, -- cartoon: mostly normal blend so the dark outline in the texture reads
		Size = Build.ns({ 0, 0 }, { 0.15, 0.55 * scale }, { 0.7, 0.45 * scale }, { 1, 0 }),
		Transparency = Build.ns(0),
		Lifetime = NumberRange.new(0.7, 1.1),
		Speed = NumberRange.new(1, 2.5),
		SpreadAngle = Vector2.new(180, 180),
		Acceleration = Vector3.new(0, 3, 0),
		Drag = 2,
		Rotation = NumberRange.new(-30, 30),
		RotSpeed = NumberRange.new(-90, 90),
		Rate = Quality.count(14),
		ZOffset = 1,
	})
	local pop = Build.emitter(body, {
		TextureName = "emoji_sparkle",
		Color = RAINBOW,
		LightEmission = 0.2,
		Size = Build.ns({ 0, 0.8 * scale }, { 1, 0 }),
		Lifetime = NumberRange.new(0.5, 0.8),
		Speed = NumberRange.new(14, 22),
		SpreadAngle = Vector2.new(180, 180),
		Drag = 6,
		RotSpeed = NumberRange.new(-200, 200),
	})

	-- feet holder: ground ring + trail emitter
	local feetCF = Char.feet(follow(), ctx.character)
	local ring = Build.card(job.model, feetCF + Vector3.new(0, 0.1, 0), Vector2.new(1, 1) * scale, "ring_thin", Color3.new(1, 1, 1), 0)
	local feet = Build.anchor(job.model, feetCF)
	local trail = Build.emitter(feet, {
		TextureName = "emoji_sparkle",
		Color = RAINBOW,
		LightEmission = 0.2,
		Size = Build.ns({ 0, 0.4 * scale }, { 1, 0 }),
		Lifetime = NumberRange.new(0.5, 0.8),
		Speed = NumberRange.new(0.5, 1.5),
		SpreadAngle = Vector2.new(60, 60),
		Acceleration = Vector3.new(0, 4, 0),
		Rate = Quality.count(18),
	})

	-- star crown: 5 small glowing parts circling above the head
	local crown: { BasePart } = {}
	for i = 1, 5 do
		local star = Build.part(job.model, follow(), Vector3.new(0.35, 0.35, 0.35) * scale, {
			Shape = Enum.PartType.Ball, Color = Color3.fromRGB(255, 225, 77),
		})
		crown[i] = star
		Motion.orbit(job, star, follow, 1.1 * scale, 3.3 * scale, 2.2, (i - 1) * (2 * math.pi / 5), 0.12)
	end

	-- activation
	Runner.at(job, 0, function()
		pop:Emit(Quality.count(22, 6))
		sparkles.Enabled = true
	end)
	Motion.growCard(job, ring, 0, 0.35, Vector2.new(1, 1) * scale, Vector2.new(7, 7) * scale, 0, 0.1, Motion.outBack)

	-- idle loop: follow, hue cycle, bounce, movement response
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local cf = follow()
		body.CFrame = cf
		local f = Char.feet(cf, ctx.character)
		feet.CFrame = f
		Build.cardMove(ring, f * CFrame.new(0, 0.1, 0) * CFrame.Angles(0, j.t * 1.5, 0))
		local hue = (j.t * 0.25) % 1
		local bounce = 1 + 0.06 * math.abs(math.sin(j.t * 6))
		if not j.stopping and j.t > 0.35 then
			Build.cardSet(ring, Vector2.new(7, 7) * scale * bounce, Color3.fromHSV(hue, 0.7, 1), nil)
		end
		for i, star in crown do
			star.Color = Color3.fromHSV((hue + i * 0.2) % 1, 0.75, 1)
		end
		trail.Enabled = not j.stopping and Char.speed(ctx.character) > 4
		return false
	end)

	-- deactivation
	table.insert(job.onStop, function(j: Job)
		sparkles.Enabled = false
		trail.Enabled = false
		Motion.growCard(j, ring, j.t, 0.4, Vector2.new(7, 7) * scale, Vector2.new(0.5, 0.5) * scale, 0.1, 1, Motion.inCubic)
		for _, star in crown do
			Motion.animate(j, j.t, 0.3, Motion.inCubic, function(k: number)
				star.Transparency = k
			end)
		end
	end)
end

return {
	kind = "aura",
	fadeOut = 0.8,
	build = build,
}
