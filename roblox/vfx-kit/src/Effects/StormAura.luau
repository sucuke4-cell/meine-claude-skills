--!strict
-- Storm aura (loop that Demo 5 switches into; also usable alone).
-- Pooled lightning arcs jump around the body (never across the face), a slowly turning rune circle on the floor,
-- rising sparks, a flickering cold light. Arcs are re-shaped every 0.08 s from a small pool (no new instances).
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Motion, Runner, Char, Quality, Lightning =
	VfxKit.Build, VfxKit.Motion, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Lightning
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local CYAN = Color3.fromRGB(159, 232, 255)
local GOLD = Color3.fromRGB(255, 230, 128)

local function build(job: Job, ctx: Ctx)
	local s = ctx.scale or 1
	local follow = Char.follower(ctx.character, ctx.cf or CFrame.identity)
	local rng: Random = job.data.rng
	local poolSize = if Quality.allows(2) then 4 else 2
	local bolts = {}
	for i = 1, poolSize do
		bolts[i] = Lightning.new(job.model, 5, CYAN, 0.35 * s)
	end
	local runes = Build.card(job.model, Char.feet(follow(), ctx.character), Vector2.new(0.1, 0.1), "ring_runes", GOLD, 0.25)
	local body = Build.part(job.model, follow(), Vector3.new(4, 5.5, 4) * s, { Transparency = 1 })
	local sparks = Build.emitter(body, {
		TextureName = "spark_streak",
		Color = Build.cs({ 0, Color3.new(1, 1, 1) }, { 1, CYAN }),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		Size = Build.ns({ 0, 0.18 }, { 1, 0 }),
		Lifetime = NumberRange.new(0.3, 0.5),
		Speed = NumberRange.new(4, 8),
		EmissionDirection = Enum.NormalId.Top,
		SpreadAngle = Vector2.new(25, 25),
		Rate = Quality.count(20),
	})
	sparks.Enabled = true
	local light = Build.light(body, CYAN, 1, 12 * s)
	local grow = 0
	Motion.animate(job, 0, 0.4, Motion.outBack, function(k: number)
		grow = k
	end)

	local nextArc = 0
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local cf = follow()
		body.CFrame = cf
		Build.cardSet(runes, Vector2.new(9, 9) * s * grow, nil, nil)
		Build.cardMove(runes, Char.feet(cf, ctx.character) * CFrame.new(0, 0.08, 0) * CFrame.Angles(0, -j.t * 0.6, 0))
		light.Brightness = (0.6 + rng:NextNumber() * 0.9) * grow
		if j.t >= nextArc and not j.stopping then
			nextArc = j.t + 0.08
			for _, bolt in bolts do
				if rng:NextNumber() < 0.55 then
					-- arcs live on a cylinder around the body: from one side, up/down along the outline
					local a = rng:NextNumber() * math.pi * 2
					if math.abs(math.cos(a)) < 0.35 and math.sin(a) < 0 then
						a += math.pi -- skip the front-centre band so the face stays clean
					end
					local r = 2.3 * s
					local y0 = rng:NextNumber(-2.5, 2.5) * s
					local p0 = (cf * CFrame.new(math.cos(a) * r, y0, math.sin(a) * r)).Position
					local a1 = a + rng:NextNumber(-0.6, 0.6)
					local p1 = (cf * CFrame.new(math.cos(a1) * r * 1.15, y0 + rng:NextNumber(1.2, 2.6) * s, math.sin(a1) * r * 1.15)).Position
					Lightning.shape(bolt, p0, p1, 0.45 * s, rng)
					Lightning.show(bolt, true)
				else
					Lightning.show(bolt, false)
				end
			end
		end
		return false
	end)

	table.insert(job.onStop, function(j: Job)
		sparks.Enabled = false
		for _, bolt in bolts do
			Lightning.show(bolt, false)
		end
		Motion.animate(j, j.t, 0.4, Motion.inCubic, function(k: number)
			grow = 1 - k
		end)
	end)
end

return {
	kind = "aura",
	fadeOut = 0.5,
	build = build,
}
