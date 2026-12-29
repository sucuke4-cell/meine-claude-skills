--!strict
-- Blast: explosions in three sizes, built the way anime does it (measured 2026-12-29, skills/vfx-meister/references/anime-explosionen.md).
--   Blast.build(job, ctx, "small" | "fire" | "giant")
-- TWO LOOKS with the same clock and the same sounds: ctx.look = "own" (default, BlastOwn.luau: our glowing style, any colour with ctx.element) for our games,
-- ctx.look = "real" (this file: simulated fire and soot, photo-like) only for games that look realistic (user, 2026-12-29).
-- Order in time: spiky flash (2 pictures) -> fire that starts big -> second burst from another place -> soot grows out of the fire -> smoke stays.
-- Fire and soot are ONE simulated flipbook (tools/blast3d.py): `body` = everything, normal blending; `heat` = only what glows, additive, laid exactly on it
-- (same place, Size, Rotation, Lifetime, Speed 0, emitted in the same frame). So the fire dies inside its own smoke instead of fading out.
-- ctx.cf = place on the ground, ctx.scale = size, ctx.color = colour of the dust. Phones (quality 0-1) get about half the pieces and no heat layer twice.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local BlastOwn = require(script.Parent.BlastOwn)
type Job = Runner.Job

local Blast = {}
Blast.LIFE = { small = 1.3, fire = 3.6, giant = 7 }

local WHITE = Color3.fromRGB(255, 244, 214)
local HOT = Color3.fromRGB(255, 201, 135)
local DEEP = Color3.fromRGB(255, 111, 0)
local SMOKE_A = Color3.fromRGB(122, 98, 86) -- warm near the fire
local SMOKE_B = Color3.fromRGB(58, 50, 50)
local STONE = Color3.fromRGB(74, 64, 60)

type Fire = { t: number, at: Vector3, size: number, life: number, sheet: number, min: number }
type Smoke = { t: number, n: number, few: number, box: Vector3, at: Vector3, from: number, to: number, life: number, up: number }
type Plan = {
	flash: number, -- when
	star: number, -- half side of the flash
	fires: { Fire },
	back: Smoke,
	skirt: { t: number, n: number, few: number, size: number, life: number, speed: number, r: number }?,
	earth: { size: number, life: number }?,
	ring: number,
	sparks: number,
	sparkSpeed: number,
	stones: number,
	stoneSize: number,
	stoneSpeed: number,
	light: number,
	lightTime: number,
	kick: number,
	kickTime: number,
	reach: number, -- how far away the shake is felt
	crack: number,
}
local PLAN: { [string]: Plan } = {
	small = {
		flash = 0, star = 3.2, ring = 5, sparks = 10, sparkSpeed = 34, stones = 3, stoneSize = 0.28, stoneSpeed = 16, light = 14, lightTime = 0.12, kick = 0.35, kickTime = 0.2, reach = 40, crack = 0,
		fires = { { t = 0.02, at = Vector3.new(0, 2.6, 0), size = 3.9, life = 0.62, sheet = 2, min = 0 } },
		back = { t = 0.06, n = 2, few = 1, box = Vector3.new(1.4, 0.8, 1), at = Vector3.new(0, 3, 0.5), from = 2, to = 3.8, life = 1.0, up = 2 },
	},
	fire = {
		flash = 0, star = 9, ring = 13, sparks = 20, sparkSpeed = 58, stones = 8, stoneSize = 0.6, stoneSpeed = 34, light = 44, lightTime = 0.22, kick = 1.4, kickTime = 0.4, reach = 110, crack = 6.5,
		fires = {
			{ t = 0.03, at = Vector3.new(0, 8.2, 0), size = 11.5, life = 1.3, sheet = 1, min = 0 },
			{ t = 0.24, at = Vector3.new(5, 10.4, -0.8), size = 8, life = 1.15, sheet = 3, min = 0 },
			{ t = 0.46, at = Vector3.new(-5.6, 5.2, -0.6), size = 6.6, life = 1.05, sheet = 2, min = 2 },
		},
		back = { t = 0.08, n = 4, few = 2, box = Vector3.new(9, 4, 2), at = Vector3.new(0, 8.5, 1.5), from = 6, to = 12, life = 3.3, up = 3 },
		skirt = { t = 0.08, n = 8, few = 4, size = 3.2, life = 2.4, speed = 22, r = 2 },
		earth = { size = 6.5, life = 0.95 },
	},
	giant = {
		flash = 0.60, star = 26, ring = 46, sparks = 34, sparkSpeed = 110, stones = 14, stoneSize = 1.3, stoneSpeed = 66, light = 60, lightTime = 0.4, kick = 2.4, kickTime = 0.9, reach = 320, crack = 20,
		fires = {
			{ t = 0.63, at = Vector3.new(0, 23, 0), size = 35, life = 2.4, sheet = 1, min = 0 },
			{ t = 0.82, at = Vector3.new(14, 27, -2), size = 22, life = 2.3, sheet = 3, min = 0 },
			{ t = 1.05, at = Vector3.new(-16, 16, -2), size = 19, life = 2.2, sheet = 2, min = 2 },
			{ t = 1.42, at = Vector3.new(1, 39, -2), size = 21, life = 2.5, sheet = 1, min = 2 },
		},
		back = { t = 0.72, n = 6, few = 3, box = Vector3.new(24, 30, 4), at = Vector3.new(0, 22, 5), from = 17, to = 33, life = 5.4, up = 4 },
		skirt = { t = 0.70, n = 14, few = 6, size = 9.5, life = 4.6, speed = 56, r = 6 },
		earth = { size = 19, life = 1.5 },
	},
}

local function name(sheet: number, kind: string): string
	return "blast_" .. kind .. sheet
end

function Blast.build(job: Job, ctx: any, kind: string)
	local plan = PLAN[kind] or PLAN.fire
	if ctx.look ~= "real" then
		BlastOwn.build(job, ctx, kind, plan)
		return
	end
	local k: number = ctx.scale or 1
	local dust: Color3 = ctx.color or Color3.fromRGB(150, 128, 104)
	local place: CFrame = ctx.cf or CFrame.identity
	local ground = place.Position
	local phone = not Quality.allows(2)
	local rng = Random.new(ctx.seed or 7)
	local only: number = ctx.layers or 99 -- for the lesson film: show the first n layers only

	local function spot(at: Vector3, size: Vector3?): Part
		return Build.part(job.model, CFrame.new(ground + at * k), (size or Vector3.one * 0.1) * k, { Transparency = 1 })
	end
	local function shoot(e: ParticleEmitter, at: number, n: number)
		Runner.at(job, at, function()
			e:Emit(n)
		end)
	end

	-- the giant one: light shrinks to a point, then everything is still for a moment. The wait makes it big
	if kind == "giant" and only >= 1 then
		local a = spot(Vector3.new(0, 14, 0))
		shoot(Build.emitter(a, { Name = "Gather", TextureName = "rays_burst", Lifetime = NumberRange.new(0.42), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(160), LightEmission = 1, ZOffset = 1,
			Size = Build.ns({ 0, 17 * k }, { 0.6, 8 * k }, { 1, 0.4 * k }), Color = Build.cs({ 0, DEEP }, { 1, WHITE }), Transparency = Build.ns({ 0, 1 }, { 0.3, 0.35 }, { 1, 0 }) }), 0, 1)
		shoot(Build.emitter(a, { Name = "GatherGlow", TextureName = "glow_soft", Lifetime = NumberRange.new(0.46), Speed = NumberRange.new(0), LightEmission = 1, ZOffset = 1.1,
			Size = Build.ns({ 0, 12 * k }, { 1, 1.2 * k }), Color = Build.cs(HOT), Transparency = Build.ns({ 0, 1 }, { 0.5, 0.5 }, { 1, 0 }) }), 0, 1)
	end

	-- 1 flash: a spiky star for two pictures, never a round white screen; the light on the street carries the rest
	if only >= 1 then
		local first = plan.fires[1].at
		local a = spot(first)
		shoot(Build.emitter(a, { Name = "Rays", TextureName = "rays_burst", Lifetime = NumberRange.new(0.12), Speed = NumberRange.new(0), Rotation = NumberRange.new(0, 360), LightEmission = 1, Brightness = 2.2, ZOffset = 3 * k,
			Size = Build.ns({ 0, plan.star * 0.9 * k }, { 0.4, plan.star * 1.5 * k }, { 1, plan.star * 1.7 * k }), Color = Build.cs({ 0, WHITE }, { 1, HOT }), Transparency = Build.ns({ 0, 0 }, { 0.4, 0.1 }, { 1, 1 }) }), plan.flash, 2)
		shoot(Build.emitter(a, { Name = "Flash", TextureName = "glow_soft", Lifetime = NumberRange.new(0.1), Speed = NumberRange.new(0), LightEmission = 1, Brightness = 2.4, ZOffset = 2.8 * k,
			Size = Build.ns({ 0, plan.star * 0.7 * k }, { 0.3, plan.star * 0.95 * k }, { 1, plan.star * 0.6 * k }), Color = Build.cs({ 0, WHITE }, { 1, HOT }), Transparency = Build.ns({ 0, 0 }, { 0.6, 0.2 }, { 1, 1 }) }), plan.flash, 1)
		shoot(Build.emitter(a, { Name = "Halo", TextureName = "glow_soft", Lifetime = NumberRange.new(plan.fires[1].life * 0.55), Speed = NumberRange.new(0), LightEmission = 1, ZOffset = -1.5 * k, -- warm air around the fire, never white
			Size = Build.ns({ 0, plan.fires[1].size * 1.5 * k }, { 1, plan.fires[1].size * 1.9 * k }), Color = Build.cs({ 0, HOT }, { 0.4, DEEP }, { 1, DEEP }), Transparency = Build.ns({ 0, 0.45 }, { 0.4, 0.7 }, { 1, 1 }) }), plan.flash + 0.03, 1)
		local light = Build.light(a, Color3.fromRGB(255, 196, 120), 0, math.min(60, plan.light * k))
		Motion.animate(job, plan.flash, plan.lightTime, Motion.linear, function(x: number)
			light.Brightness = 3.2 * (1 - x) + 1.1 * x
		end)
		Motion.animate(job, plan.flash + plan.lightTime, plan.fires[1].life * 0.55, Motion.linear, function(x: number)
			light.Brightness = 1.1 * (1 - x) ^ 2
		end)
	end

	-- 2 fire that turns to soot, 3 the bursts that follow from another place
	for i, f in plan.fires do
		if Quality.level >= f.min and only >= (if i == 1 then 2 else 3) then
			local a = spot(f.at)
			local span = NumberRange.new(f.life)
			local size = Build.ns({ 0, f.size * 0.86 * k }, { 0.2, f.size * 0.97 * k }, { 1, f.size * 1.1 * k })
			local z = 0.4 * (i - 1) * k
			local function sheet(kind2: string, le: number, order: number, fade: NumberSequence): ParticleEmitter
				return Build.emitter(a, { Name = kind2 .. i, TextureName = name(f.sheet, kind2), Lifetime = span, Speed = NumberRange.new(0), Rotation = NumberRange.new(0), Size = size, Color = Build.cs(Color3.new(1, 1, 1)), LightEmission = le, ZOffset = z + order,
					Transparency = fade, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot })
			end
			shoot(sheet("body", 0, 0, Build.ns({ 0, 0 }, { 0.8, 0 }, { 1, 1 })), f.t, 1)
			shoot(sheet("heat", 1, 0.1, Build.ns({ 0, 0 }, { 0.12, 0.1 }, { 0.35, 0.55 }, { 0.7, 1 }, { 1, 1 })), f.t, 1) -- the glow goes first: bright part 80 % > 30 % in about half a second
		end
	end

	-- 4 dark smoke behind the light, there almost from the start: it makes the fire bright, and it is what stays
	if only >= 4 then
		local b = plan.back
		local a = spot(b.at, b.box)
		for i = 1, 2 do
			shoot(Build.emitter(a, { Name = "Smoke" .. i, TextureName = "blast_smoke" .. i, Lifetime = NumberRange.new(b.life * 0.8, b.life), Speed = NumberRange.new(0.5 * k, 2 * k), SpreadAngle = Vector2.new(80, 80), Drag = 2, Acceleration = Vector3.new(0, b.up * k * 0.5, 0),
				Rotation = NumberRange.new(-14, 14), RotSpeed = NumberRange.new(-5, 5), Size = Build.ns({ 0, b.from * k }, { 0.2, b.to * 0.86 * k }, { 1, b.to * k }), Color = Build.cs({ 0, SMOKE_A }, { 0.3, SMOKE_B }, { 1, SMOKE_B }), LightEmission = 0, LightInfluence = 0.4, ZOffset = -2 * k,
				Transparency = Build.ns({ 0, 0.25 }, { 0.08, 0.05 }, { 0.7, 0.2 }, { 1, 1 }), FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot }), b.t + 0.04 * (i - 1), math.ceil((if phone then b.few else b.n) / 2))
		end
	end

	-- 5 matter: earth thrown up, stones and sparks that fly far and then hang
	if only >= 5 then
		local e = plan.earth
		if e then
			shoot(Build.emitter(spot(Vector3.new(0, e.size * 0.5, -1)), { Name = "Earth", TextureName = "flip_blast_4x4", Lifetime = NumberRange.new(e.life), Speed = NumberRange.new(0), Size = Build.ns({ 0, e.size * 0.8 * k }, { 0.3, e.size * k }, { 1, e.size * 1.05 * k }), Color = Build.cs(dust:Lerp(STONE, 0.65)), LightEmission = 0, ZOffset = 0.8 * k,
				Transparency = Build.ns({ 0, 0 }, { 0.6, 0.1 }, { 1, 1 }), FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot }), plan.flash + 0.03, 1)
		end
		local low = spot(Vector3.new(0, plan.fires[1].at.Y * 0.45, 0), Vector3.one * plan.stoneSize * 2)
		shoot(Build.emitter(low, { Name = "Stones", TextureName = "flip_rock_4x4", Lifetime = NumberRange.new(0.7, 1.5), Speed = NumberRange.new(plan.stoneSpeed * 0.5 * k, plan.stoneSpeed * k), SpreadAngle = Vector2.new(48, 48), Drag = 0.6, Acceleration = Vector3.new(0, -70 * math.sqrt(k), 0),
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-260, 260), Size = Build.ns({ 0, plan.stoneSize * k, plan.stoneSize * 0.45 * k }, { 1, plan.stoneSize * k, plan.stoneSize * 0.45 * k }), Color = Build.cs(STONE), LightEmission = 0, ZOffset = 2 * k,
			Transparency = Build.ns({ 0, 0 }, { 0.85, 0 }, { 1, 1 }), FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = NumberRange.new(14, 24) }), plan.flash + 0.03, Quality.count(plan.stones, 2))
		shoot(Build.emitter(low, { Name = "Sparks", TextureName = "spark_streak", Lifetime = NumberRange.new(0.35, 0.95), Speed = NumberRange.new(plan.sparkSpeed * 0.35 * k, plan.sparkSpeed * k), SpreadAngle = Vector2.new(75, 75), Drag = 4, Acceleration = Vector3.new(0, -26, 0),
			Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(-90), Size = Build.ns({ 0, plan.star * 0.13 * k }, { 0.5, plan.star * 0.07 * k }, { 1, 0 }), Color = Build.cs({ 0, WHITE }, { 0.3, HOT }, { 1, DEEP }), LightEmission = 1, Brightness = 2.4, ZOffset = 2.5 * k, Transparency = Build.ns(0) }), plan.flash + 0.03, Quality.count(plan.sparks, 4))
	end

	-- 6 floor: thin pressure ring (already wide in its first picture), dust that is pushed out and then stands, cracks
	if only >= 6 then
		local ring = Build.card(job.model, CFrame.new(ground + Vector3.new(0, 0.12, 0)), Vector2.one, "ring_wave", HOT, 1)
		Motion.growCard(job, ring, plan.flash + 0.03, 0.32 + plan.ring * 0.006, Vector2.one * plan.ring * 0.75 * k, Vector2.one * plan.ring * 2 * k, 0.25, 1)
		if plan.crack > 0 then
			local crack = Build.card(job.model, CFrame.new(ground + Vector3.new(0, 0.07, 0)) * CFrame.Angles(0, rng:NextNumber(0, 6), 0), Vector2.one * plan.crack * 2 * k, "crack_floor", Color3.fromRGB(24, 18, 18), 1)
			Runner.at(job, plan.flash + 0.04, function()
				Build.cardSet(crack, nil, nil, 0.1)
			end)
			Motion.animate(job, job.life - 1, 0.9, Motion.linear, function(x: number)
				Build.cardSet(crack, nil, nil, 0.1 + 0.9 * x)
			end)
		end
		local s = plan.skirt
		if s then
			local n = if phone then s.few else s.n
			for i = 1, n do -- one emitter per direction: the dust stands on a circle and slows down
				local turn = (i + rng:NextNumber(-0.25, 0.25)) / n * 2 * math.pi
				local out = Vector3.new(math.cos(turn), 0, math.sin(turn))
				local a = Build.part(job.model, CFrame.lookAt(ground + (out * s.r + Vector3.new(0, s.size * 0.5, 0)) * k, ground + (out * s.r * 3 + Vector3.new(0, s.size * 0.62, 0)) * k), Vector3.one * 0.1, { Transparency = 1 })
				local big = s.size * rng:NextNumber(0.75, 1.2) * k
				shoot(Build.emitter(a, { Name = "Dust", TextureName = "blast_smoke" .. (i % 2 + 1), EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(s.life * 0.7, s.life), Speed = NumberRange.new(s.speed * 0.75 * k, s.speed * k), SpreadAngle = Vector2.new(4, 4), Drag = 3.4, Acceleration = Vector3.new(0, 1.2 * k, 0),
					Rotation = NumberRange.new(-12, 12), Size = Build.ns({ 0, big * 0.5 }, { 0.25, big * 0.95 }, { 1, big * 1.2 }), Color = Build.cs({ 0, dust:Lerp(HOT, 0.25) }, { 0.25, dust }, { 1, dust:Lerp(SMOKE_B, 0.35) }), LightEmission = 0, LightInfluence = 0.4, ZOffset = 0.6,
					Transparency = Build.ns({ 0, 0.2 }, { 0.5, 0.35 }, { 1, 1 }), FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.OneShot }), s.t + rng:NextNumber(0, 0.05), 1)
			end
		end
	end

	-- feel: the picture jumps up and down and halves every 6 pictures; a small second jump with the second burst. Sound comes later when it is far away
	Screen.kick(job, plan.flash + 0.03, plan.kick, plan.kickTime, ground, plan.reach * k)
	Sounds.at(job, plan.flash, "blast_" .. kind, spot(plan.fires[1].at), 1, plan.reach * 2 * k)
end

return Blast
