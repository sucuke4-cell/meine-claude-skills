--!strict
-- Demo 3 – Tide Cutter sword combo (Tier 3-4, battlegrounds style). 3 hits: slash R->L, slash L->R, finisher.
-- Each slash = 3 tones in the slash plane, always IN FRONT of the character:
--   dark ink card (Decal, normal blend) + teal body + thin white core (Build.glowCard, additive).
-- All three share one plane, so the crescent always bulges forward, whatever the heading, tilt or camera.
-- Finisher: bigger arc, hit flash, ground ring, shake, hit-stop.
-- Play it on the frames where the blade is in front (animation markers), e.g. VfxKit.play("SwordCombo", {character = c}).
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Motion, Runner, Char, Quality, Screen =
	VfxKit.Build, VfxKit.Motion, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Screen
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local TEAL = Color3.fromRGB(47, 214, 200)
local INK = Color3.fromRGB(4, 24, 38)
local WHITE = Color3.fromRGB(240, 255, 252)

-- One slash. `tilt` rolls the slash plane around the forward axis (degrees), `size` in studs.
local function slash(job: Job, at: number, base: CFrame, tilt: number, size: number, heavy: boolean)
	local plane = base * CFrame.new(0, 0.4, -3.4) * CFrame.Angles(0, 0, math.rad(tilt))
	local function layer(color: Color3, sizeK: number, z: number, life: number)
		local set = Build.glowCard(job.model, plane, "slash_crescent", color, z)
		Motion.animate(job, at, life, Motion.linear, function(k: number)
			local grow = 0.75 + 0.33 * Motion.outCubic(math.min(1, k * 4)) -- fast in, then holds its size
			local fade = math.clamp((k - 0.45) / 0.55, 0, 1)
			set(size * sizeK * grow, fade)
		end)
	end
	layer(TEAL, 1.0, 1, if heavy then 0.38 else 0.28)
	layer(WHITE, 0.92, 2, if heavy then 0.22 else 0.16)
	-- dark ink just below the glow (normal blend so it really darkens); half a turn because the top edge of a
	-- card's texture points to +Z
	local ink = Build.card(job.model, plane * CFrame.new(0, -0.05, 0.3) * CFrame.Angles(0, math.pi, 0), Vector2.new(0.1, 0.1), "slash_crescent", INK, 1)

	-- contact point: sparks fly forward, away from the body
	local hit = Build.anchor(job.model, base * CFrame.new(0, 0.6, -5.2))
	local sparks = Build.emitter(hit, {
		TextureName = "spark_streak",
		Color = Build.cs({ 0, WHITE }, { 1, TEAL }),
		Orientation = Enum.ParticleOrientation.VelocityParallel,
		EmissionDirection = Enum.NormalId.Front,
		SpreadAngle = Vector2.new(55, 35),
		Speed = NumberRange.new(28, 45),
		Drag = 9,
		Squash = Build.ns(2),
		Size = Build.ns({ 0, 0.25 }, { 1, 0 }),
		Lifetime = NumberRange.new(0.18, 0.32),
	})

	Runner.at(job, at, function()
		sparks:Emit(Quality.count(if heavy then 22 else 12, 4))
	end)
	Motion.growCard(job, ink, at, 0.08, Vector2.new(size * 0.8, size * 0.8), Vector2.new(size * 1.12, size * 1.12), 0.6, 0.15)
	Motion.animate(job, at + 0.12, 0.3, Motion.inCubic, function(k: number)
		Build.cardSet(ink, nil, nil, 0.15 + 0.85 * k)
	end)
end

local function build(job: Job, ctx: Ctx)
	local base = VfxKit.rootCF(ctx.character) or ctx.cf or CFrame.identity
	local s = ctx.scale or 1

	slash(job, 0.00, base, 18, 9 * s, false) -- right to left
	slash(job, 0.42, base, -20, 9 * s, false) -- left to right
	slash(job, 0.90, base, 4, 13 * s, true) -- finisher

	-- finisher extras: hit flash (1-2 frames, small, ahead of the body), ground ring, shake, hit-stop
	local front = Build.anchor(job.model, base * CFrame.new(0, 0.6, -5.4))
	local flash = Build.emitter(front, {
		TextureName = "glint_star4",
		Color = Build.cs(WHITE),
		Size = Build.ns({ 0, 3.5 * s }, { 1, 1 }),
		Lifetime = NumberRange.new(0.08),
		Speed = NumberRange.new(0),
		Rotation = NumberRange.new(-10, 10),
		ZOffset = 3,
	})
	Runner.at(job, 0.92, function()
		flash:Emit(2)
	end)
	local ring = Build.card(job.model, Char.feet(base, ctx.character) * CFrame.new(0, 0.1, -4.5), Vector2.new(1, 1), "ring_thin", TEAL, 0)
	Build.cardSet(ring, nil, nil, 1)
	Motion.growCard(job, ring, 0.92, 0.45, Vector2.new(2, 2) * s, Vector2.new(16, 16) * s, 0, 1)
	Screen.shake(job, 0.92, 0.45, 0.25)
	Char.hitStop(job, 0.92, ctx.character, 0.07)
end

return {
	kind = "burst",
	life = 1.6,
	build = build,
}
