--!strict
-- Breath: a breath attack out of a mouth or a hand, in three materials that MOVE differently (our own, 2026-12-28).
--   fire   rolls and swells: starts white-yellow and narrow, cools to dark red, leaves smoke and embers
--   frost  pours like cold air: sinks, carries ice, leaves a frost flower on the ground
--   storm  does not travel: it is there at once, strikes new ways 18 times a second, forks and crawls over the floor
-- Story (seconds): 0.00 CHARGE air and sparks are pulled in, a small light grows | 0.70 BLAST | 2.10 it runs dry from the mouth on | 3.40 gone
-- The mouth: an Attachment called "Mouth" anywhere in the character; without it the front of the head. It is followed every frame.
-- job.data.open = 0..1 tells how wide the jaw should be. The server decides damage; this only draws. Phones: half the pieces, no side strands.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Lightning = require(script.Parent.Lightning)
type Job = Runner.Job

local Breath = {}
Breath.LIFE = 3.4
local BLAST, DRY, GRID, ONCE = 0.7, 2.1, Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local WHITE = Color3.new(1, 1, 1)
local LOOK: { [string]: { main: Color3, hot: Color3, deep: Color3, dark: Color3 } } = {
	fire = { main = Color3.fromRGB(255, 118, 26), hot = Color3.fromRGB(255, 226, 120), deep = Color3.fromRGB(196, 34, 8), dark = Color3.fromRGB(44, 26, 24) },
	frost = { main = Color3.fromRGB(96, 196, 255), hot = Color3.fromRGB(222, 246, 255), deep = Color3.fromRGB(36, 98, 196), dark = Color3.fromRGB(24, 52, 110) },
	storm = { main = Color3.fromRGB(255, 194, 30), hot = Color3.fromRGB(255, 244, 196), deep = Color3.fromRGB(255, 132, 0), dark = Color3.fromRGB(70, 36, 0) },
}

function Breath.build(job: Job, ctx: any, style: string)
	local s: number = ctx.scale or 1
	local rng: Random = job.data.rng
	local look = LOOK[style]
	local main: Color3 = ctx.color or look.main
	local own = ctx.color ~= nil -- another colour: make its bright and dark steps from it
	local hot: Color3 = if own then main:Lerp(WHITE, 0.65) else look.hot
	local deep: Color3 = ctx.accent or (if own then main:Lerp(Color3.new(), 0.45) else look.deep)
	local dark: Color3 = if own then main:Lerp(Color3.new(), 0.8) else look.dark
	local character: Model? = ctx.character
	local base: CFrame = ctx.cf or CFrame.identity
	local found = character and character:FindFirstChild("Mouth", true)
	local head = character and character:FindFirstChild("Head")
	local function mouth(): Vector3
		if found and found:IsA("Attachment") then
			return found.WorldPosition
		elseif head and head:IsA("BasePart") then
			return (head.CFrame * CFrame.new(0, -0.15, -0.75)).Position
		end
		return (base * CFrame.new(0, 1.5, -1)).Position
	end
	local floor = base.Position.Y - 3
	local target: Vector3 = ctx.target or (base * CFrame.new(0, -3, -24 * s)).Position
	local reach = (target - mouth()).Magnitude
	local high = Quality.allows(2)

	-- everything that comes out of the mouth sits on this part; it looks at the target
	local muzzle = Build.anchor(job.model, CFrame.lookAt(mouth(), target))
	local landing = Build.anchor(job.model, CFrame.new(target))
	local glow = Build.light(muzzle, main, 0, 14 * s)
	local spill = Build.light(landing, main, 0, 22 * s)
	local ns, cs = Build.ns, Build.cs
	local function stream(host: Instance, props: { [string]: any }): ParticleEmitter
		props.LightInfluence = 0
		props.Rate = Quality.count(props.Rate)
		return Build.emitter(host, props)
	end

	-- CHARGE: pulled in from a ball around the mouth (negative speed), a small light grows
	local ball = Build.part(job.model, muzzle.CFrame, Vector3.one * 5 * s, { Transparency = 1, Material = Enum.Material.SmoothPlastic })
	local pull = stream(ball, {
		TextureName = if style == "frost" then "shard" else "spark_streak", Color = cs({ 0, main }, { 1, hot }),
		Size = ns({ 0, 0 }, { 0.3, 0.3 * s }, { 1, 0.08 * s }), Transparency = ns({ 0, 1 }, { 0.3, 0 }, { 1, 0 }), Brightness = 2.4,
		Lifetime = NumberRange.new(0.3, 0.45), Speed = NumberRange.new(-6 * s, -5 * s), Rate = 42, Shape = Enum.ParticleEmitterShape.Sphere,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(-90),
	})
	local core = stream(muzzle, {
		TextureName = "glow_soft", Color = cs({ 0, hot }, { 1, main }), Size = ns({ 0, 0.3 * s }, { 1, 0.6 * s }), Transparency = ns({ 0, 0.35 }, { 1, 1 }),
		Brightness = 2, LightEmission = 0.8, Lifetime = NumberRange.new(0.14, 0.2), Speed = NumberRange.new(0), Rate = 34, LockedToPart = true, ZOffset = 0.4,
	})
	pull.Enabled, core.Enabled = true, true

	local out: { ParticleEmitter } = {} -- runs during the blast
	local function blast(host: Instance, props: { [string]: any })
		table.insert(out, stream(host, props))
	end
	local AHEAD = Enum.NormalId.Front
	local flight = 0.62 -- seconds from the mouth to the target
	local speed = reach / flight

	if style == "fire" then
		-- three waves of the same picture: dark outside, colour, hot heart. Big and cool at the end, small and hot at the mouth
		for i, w in {
			{ { 0, deep }, { 0.55, deep }, { 1, dark }, rate = 44, wide = 9, from = 1.2, to = 5.2, emit = 0.05, br = 1.0, tr = 0.12, z = -0.6 },
			{ { 0, hot }, { 0.28, main }, { 1, deep }, rate = 64, wide = 6, from = 1.25, to = 3.8, emit = 0.3, br = 1.25, tr = 0.08, z = 0 },
			{ { 0, WHITE }, { 0.35, hot }, { 1, main }, rate = 64, wide = 3, from = 1.2, to = 1.9, emit = 0.45, br = 1.35, tr = 0.1, z = 0.6 },
		} :: { any } do
			blast(muzzle, {
				TextureName = "flip_puff_4x4", FlipbookLayout = GRID, FlipbookMode = ONCE, Color = cs(w[1], w[2], w[3]), EmissionDirection = AHEAD, SpreadAngle = Vector2.new(w.wide, w.wide),
				Size = ns({ 0, w.from * s * 0.6 }, { 0.35, w.to * s * 0.55 }, { 1, w.to * s }), Transparency = ns({ 0, 0.3 }, { 0.1, w.tr }, { 0.7, w.tr + 0.1 }, { 1, 1 }), LightEmission = w.emit,
				Brightness = w.br, Lifetime = NumberRange.new(flight * (1.2 - i * 0.08), flight * (1.5 - i * 0.12)), Speed = NumberRange.new(speed * 0.95, speed * 1.2), Drag = 0.9, Rate = w.rate,
				Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-90, 90), Acceleration = Vector3.new(0, 3, 0), ZOffset = w.z,
			})
		end
		blast(landing, { -- it splashes where it hits
			TextureName = "flip_puff_4x4", FlipbookLayout = GRID, FlipbookMode = ONCE, Color = cs({ 0, hot }, { 0.3, main }, { 1, deep }), SpreadAngle = Vector2.new(80, 80), Size = ns({ 0, 1.2 * s }, { 0.5, 3.4 * s }, { 1, 3.8 * s }),
			Transparency = ns({ 0, 0.4 }, { 0.15, 0.1 }, { 0.7, 0.3 }, { 1, 1 }), LightEmission = 0.25, Brightness = 1.2, Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(5 * s, 11 * s), Drag = 2.2, Rate = 26,
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60), Acceleration = Vector3.new(0, 6, 0),
		})
		blast(landing, {
			TextureName = "flip_billow_4x4", FlipbookLayout = GRID, FlipbookMode = ONCE, Color = cs({ 0, dark:Lerp(deep, 0.35) }, { 1, dark }), SpreadAngle = Vector2.new(50, 50), Size = ns({ 0, 1.5 * s }, { 1, 5 * s }),
			Transparency = ns({ 0, 1 }, { 0.2, 0.35 }, { 1, 1 }), LightEmission = 0, Lifetime = NumberRange.new(0.9, 1.4), Speed = NumberRange.new(3 * s, 8 * s), Drag = 1, Rate = 12, Rotation = NumberRange.new(-25, 25),
			Acceleration = Vector3.new(0, 6, 0), ZOffset = -1.5,
		})
	elseif style == "frost" then
		blast(muzzle, {
			TextureName = "flip_puff_4x4", FlipbookLayout = GRID, FlipbookMode = ONCE, Color = cs({ 0, main }, { 1, deep }), EmissionDirection = AHEAD, SpreadAngle = Vector2.new(8, 6), Size = ns({ 0, 0.5 * s }, { 0.4, 2.4 * s }, { 1, 4 * s }),
			Transparency = ns({ 0, 0.4 }, { 0.4, 0.35 }, { 1, 1 }), LightEmission = 0.05, Lifetime = NumberRange.new(flight * 1.2, flight * 1.5), Speed = NumberRange.new(speed * 0.9, speed * 1.15), Drag = 0.9, Rate = 34,
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-50, 50), Acceleration = Vector3.new(0, -7, 0), ZOffset = -0.6,
		})
		blast(muzzle, {
			TextureName = "flip_mist_4x4", FlipbookLayout = GRID, FlipbookMode = ONCE, Color = cs({ 0, WHITE }, { 0.35, hot }, { 1, main }), EmissionDirection = AHEAD, SpreadAngle = Vector2.new(6, 5), Size = ns({ 0, 0.6 * s }, { 0.4, 2.8 * s }, { 1, 5 * s }),
			Transparency = ns({ 0, 0.2 }, { 0.6, 0.1 }, { 1, 1 }), LightEmission = 0.4, Brightness = 1.4, Lifetime = NumberRange.new(flight * 1.1, flight * 1.5), Speed = NumberRange.new(speed * 0.95, speed * 1.2), Drag = 0.9, Rate = 74,
			Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40), Acceleration = Vector3.new(0, -7, 0),
		})
		blast(muzzle, {
			TextureName = "shard", Color = cs({ 0, WHITE }, { 1, main }), EmissionDirection = AHEAD, SpreadAngle = Vector2.new(7, 7), Size = ns({ 0, 0.18 * s }, { 0.8, 0.34 * s }, { 1, 0 }), Brightness = 2, LightEmission = 0.4,
			Lifetime = NumberRange.new(flight, flight * 1.25), Speed = NumberRange.new(speed * 1.1, speed * 1.35), Drag = 0.4, Rate = 40, Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(-90), Acceleration = Vector3.new(0, -9, 0), ZOffset = 0.5,
		})
		blast(landing, { -- cold air runs along the ground
			TextureName = "flip_mist_4x4", FlipbookLayout = GRID, FlipbookMode = ONCE, Color = cs({ 0, hot }, { 1, main }), SpreadAngle = Vector2.new(88, 88), Size = ns({ 0, 1.5 * s }, { 1, 4.6 * s }), Transparency = ns({ 0, 0.5 }, { 0.3, 0.2 }, { 1, 1 }),
			LightEmission = 0.25, Brightness = 1.2, Lifetime = NumberRange.new(0.8, 1.2), Speed = NumberRange.new(8 * s, 14 * s), Drag = 3, Rate = 24, Rotation = NumberRange.new(0, 360), Acceleration = Vector3.new(0, -3, 0),
		})
		local flower = Build.card(job.model, CFrame.new(target.X, floor + 0.06, target.Z), Vector2.one * 0.1, "frost_floor", hot, 1)
		Motion.growCard(job, flower, BLAST + flight * 0.7, 1.1, Vector2.one * 3 * s, Vector2.one * 15 * s, 0.15, 0.1)
		Motion.animate(job, DRY + 0.6, 0.6, Motion.linear, function(k: number)
			if k > 0 then
				Build.cardSet(flower, nil, nil, 0.1 + 0.9 * k)
			end
		end)
	else
		-- STORM: no flying pieces. Beams that take a new way 18 times a second, thin at the mouth, spread at the target
		type Arc = { bolt: Lightning.Bolt, kind: string }
		local arcs: { Arc } = {}
		local function add(kind: string, count: number, segments: number, width: number, tip: number, colour: Color3, heart: Color3)
			for _ = 1, count do
				table.insert(arcs, { bolt = Lightning.new(job.model, segments, colour, width * s, tip * s, heart, true), kind = kind })
			end
		end
		add("trunk", 1, if high then 26 else 16, 0.62, 0.95, main, hot)
		add("strand", if high then 4 else 1, if high then 20 else 13, 0.3, 0.26, main, hot)
		add("fork", if high then 6 else 2, if high then 6 else 4, 0.26, 0.05, deep, main)
		add("floor", if high then 6 else 2, if high then 7 else 5, 0.28, 0.06, main, hot)
		blast(landing, {
			TextureName = "flip_arcs_4x4", FlipbookLayout = GRID, FlipbookMode = ONCE, Color = cs({ 0, hot }, { 1, main }), Size = ns({ 0, 3.2 * s }, { 1, 4 * s }), LightEmission = 1, Brightness = 2, Lifetime = NumberRange.new(0.12, 0.25),
			Speed = NumberRange.new(0), Rate = 16, Rotation = NumberRange.new(0, 360), ZOffset = 0.5,
		})
		blast(landing, {
			TextureName = "spark_streak", Color = cs({ 0, hot }, { 1, deep }), Size = ns({ 0, 0.55 * s }, { 1, 0 }), Brightness = 3, Lifetime = NumberRange.new(0.35, 0.7), Speed = NumberRange.new(10 * s, 24 * s), SpreadAngle = Vector2.new(75, 75),
			Rate = 60, Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(-90), Acceleration = Vector3.new(0, -50, 0), Drag = 0.5,
		})
		blast(landing, {
			TextureName = "flip_smoke_4x4", FlipbookLayout = GRID, FlipbookMode = ONCE, Color = cs({ 0, dark:Lerp(main, 0.25) }, { 1, dark }), Size = ns({ 0, 1.4 * s }, { 1, 4.2 * s }), Transparency = ns({ 0, 1 }, { 0.2, 0.4 }, { 1, 1 }), LightEmission = 0,
			Lifetime = NumberRange.new(0.8, 1.3), Speed = NumberRange.new(2 * s, 6 * s), SpreadAngle = Vector2.new(70, 70), Rate = 12, Drag = 1.5, Rotation = NumberRange.new(0, 360), ZOffset = -1,
		})
		local nextStrike = BLAST
		Runner.every(job, function(j: Job, _dt: number): boolean?
			if j.t < nextStrike then
				return false
			end
			nextStrike = j.t + 1 / 18
			if j.t > DRY + 0.55 then
				for _, a in arcs do
					Lightning.show(a.bolt, false)
				end
				return true
			end
			local from = mouth()
			local dying = math.clamp((j.t - DRY) / 0.55, 0, 1)
			local trunk: { Vector3 } = {}
			for _, a in arcs do
				-- it runs dry in order: trunk first, floor last. While it burns the number of arcs stays even, so nothing strobes
				local on = if a.kind == "trunk" then dying < 0.15 elseif a.kind == "floor" then rng:NextNumber() > dying * 0.8 else rng:NextNumber() > 0.12 + dying * 1.3
				Lightning.show(a.bolt, on)
				if a.kind == "trunk" then
					trunk = Lightning.strike(a.bolt, from, target, 1.3 * s, 0.5 * s, rng, floor + 0.15)
				elseif a.kind == "strand" then
					local ang = rng:NextNumber(0, math.pi * 2)
					local r = rng:NextNumber(1.5, 5) * s
					Lightning.strike(a.bolt, from, Vector3.new(target.X + math.cos(ang) * r, floor + 0.15, target.Z + math.sin(ang) * r), 2.3 * s, 0.5 * s, rng, floor + 0.15)
				elseif a.kind == "fork" then
					local p = trunk[rng:NextInteger(5, #trunk - 3)]
					local away = (target - from).Unit * rng:NextNumber(2, 5) * s + Vector3.new(rng:NextNumber(-1, 1) * 4, rng:NextNumber(-0.3, 1) * 4, rng:NextNumber(-1, 1) * 4) * s
					Lightning.strike(a.bolt, p, p + away, 0.7 * s, 0.35 * s, rng, floor + 0.15)
				else
					local ang = rng:NextNumber(0, math.pi * 2)
					local r = rng:NextNumber(3, 8) * s
					local p = Vector3.new(target.X, floor + 0.15, target.Z)
					Lightning.strike(a.bolt, p, p + Vector3.new(math.cos(ang) * r, 0, math.sin(ang) * r), 0.8 * s, 0.4 * s, rng, floor + 0.15)
				end
			end
			return false
		end)
	end

	Runner.at(job, BLAST - 0.12, function()
		pull.Enabled = false -- a very short quiet moment before it breaks out
	end)
	Runner.at(job, BLAST, function()
		for _, e in out do
			e.Enabled = e.Parent == muzzle or style == "storm"
		end
	end)
	Runner.at(job, BLAST + (if style == "storm" then 0.01 else flight * 0.75), function()
		for _, e in out do
			e.Enabled = true -- the ground answers when the stream arrives, not before
		end
	end)
	Runner.at(job, DRY, function()
		core.Enabled = false
		for _, e in out do
			if e.Parent == muzzle then
				e.Enabled = false
			end
		end
	end)
	Runner.at(job, DRY + (if style == "storm" then 0.25 else flight), function()
		for _, e in out do
			e.Enabled = false
		end
	end)
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local at = mouth()
		muzzle.CFrame = CFrame.lookAt(at, target)
		ball.CFrame = muzzle.CFrame
		local charge = math.clamp(j.t / BLAST, 0, 1)
		local gone = math.clamp((j.t - DRY) / 0.5, 0, 1)
		local calm = 0.88 + 0.12 * math.noise(j.t * 9, 3.7) -- a slow breath of light, no strobe
		glow.Brightness = (if j.t < BLAST then charge * charge * 1.2 else 2.4 * (1 - gone)) * calm
		local arrive = BLAST + (if style == "storm" then 0 else flight * 0.8)
		spill.Brightness = math.clamp((j.t - arrive) / 0.12, 0, 1) * math.clamp(1 - (j.t - DRY - (arrive - BLAST)) / 0.5, 0, 1) * 3 * calm
		job.data.open = if j.t < BLAST then charge * 0.35 else 1 - gone
		return false
	end)
end

return Breath
