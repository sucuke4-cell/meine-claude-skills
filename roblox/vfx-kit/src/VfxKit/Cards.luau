--!strict
-- Cards: a deck that can do everything (movement: StageMoves.luau `cards`, pictures of the cards: tools/preview/cards_ideas.py).
--   he shuffles, the deck flies round him. FLAME: a stream of fire. FROST: ice runs over the floor and holds the feet. BOLT: lightning. The target tears a lump of ice loose and throws it, SHIELD stops it.
--   TWIN: the fifth card is he himself. Both run through the target crosswise. The last card stays face down: it nearly turns round, and goes back into the sleeve. Nobody knows.
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Cards.REACH in front). ctx.character / ctx.targetCharacter = both people.
-- What the game does itself: play both movements (his run at TIMES.cross ends 4.6 studs BEHIND the target: move the root there), hold the target, damage at the five TIMES.
-- The way of the user is not in StageMoves: at TIMES.cross the game moves him PAST the target, 1.85 studs to the side of the camera, never through him.
local Build = require(script.Parent.Build)
local Lightning = require(script.Parent.Lightning)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local Shapes = require(script.Parent.Shapes)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID = Enum.ParticleFlipbookLayout.Grid4x4
local ONCE = Enum.ParticleFlipbookMode.OneShot
local seg, smooth, plane, fling = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane, Wonders.tools.fling
local burst, limbs, star, streak = Marvels.tools.burst, Marvels.tools.limbs, Marvels.tools.star, Marvels.tools.streak

local Cards = {}
Cards.LIFE = 6.3
Cards.REACH = 10.4
-- moments for the game: the fire reaches him, the ice holds him, the lightning, he throws, the shield stops it, two of them, both run through him, he sits, the last card
Cards.TIMES = { flame = 1.14, frost = 1.76, bolt = 2.17, throw = 2.70, stop = 2.95, twin = 3.30, cross = 4.00, sit = 4.42, last = 4.90 }
local GOLD, RED, VIOLET, ICE, LEAF = rgb(255, 206, 96), rgb(226, 44, 66), rgb(188, 96, 255), rgb(120, 212, 255), rgb(70, 240, 176)

type Card = { set: (Vector3, Vector3, Vector3, number) -> (), hide: () -> () }
-- one card: a thin gold block with a picture on both sides. set(place, where its face looks, its top, width)
local function card(job: Job, face: string, tint: Color3): Card
	local block = Shapes.plain("Block", tint, false)
	block.Parent = job.model
	local front, back = plane(job, face, 0, 0), plane(job, "card_back", 0, 0)
	local shown = true
	return {
		set = function(p: Vector3, normal: Vector3, top: Vector3, w: number)
			shown = true
			local right = top:Cross(normal).Unit
			local up = normal:Cross(right).Unit
			block.CFrame = CFrame.fromMatrix(p, right, up, normal)
			block.Size = v3(w * 0.95, w * 1.38, w * 0.035)
			block.Transparency = 0
			local gap = normal * (w * 0.0175 + 0.03)
			front(CFrame.fromMatrix(p + gap, right, normal, -up), w, w * 1.4375, WHITE, 0)
			back(CFrame.fromMatrix(p - gap, -right, -normal, -up), w, w * 1.4375, WHITE, 0)
		end,
		hide = function()
			if shown then
				shown = false
				block.Transparency = 1
				front(CFrame.identity, 0, 0, WHITE, 1)
				back(CFrame.identity, 0, 0, WHITE, 1)
			end
		end,
	}
end

function Cards.build(job: Job, ctx: any)
	local k: number = ctx.scale or 1
	local rng = Random.new(ctx.seed or 5)
	local phone = not Quality.allows(2)
	local base: CFrame = ctx.cf or CFrame.identity
	local here = base.Position
	local dir = v3(base.LookVector.X, 0, base.LookVector.Z)
	dir = if dir.Magnitude > 0.05 then dir.Unit else -Vector3.zAxis
	local there: Vector3 = ctx.target or here + dir * Cards.REACH * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		dir = flat.Unit
	end
	local side = dir:Cross(UP)
	local floor = here.Y
	there = v3(there.X, floor, there.Z)
	local slip = (there - v3(here.X, floor, here.Z)).Magnitude - Cards.REACH * k
	local camera = workspace.CurrentCamera
	local s = if camera and side:Dot(camera.CFrame.Position - here - dir * 5 * k) < 0 then -1 else 1
	local view = side * s -- to the viewer
	local function at(x: number, y: number, z: number): Vector3 -- from the feet of the user: ahead, up, to the viewer
		return v3(here.X, floor, here.Z) + dir * (x * k + slip * math.clamp(x / Cards.REACH, 0, 1)) + UP * (y * k) + view * (z * k)
	end
	local T = Cards.TIMES
	local function n(count: number): number
		return if phone then math.ceil(count * 0.5) else count
	end
	local function eye(p: Vector3): Vector3
		local c = workspace.CurrentCamera
		local d = if c then c.CFrame.Position - p else side
		return if d.Magnitude > 0.1 then d.Unit else side
	end
	Sounds.at(job, 0, "wild_deck", Build.anchor(job.model, CFrame.new(at(5.2, 3, 0))), 1, 160)
	local foot = CFrame.lookAt(there, there - dir)
	local me, foe = limbs(ctx.character, CFrame.lookAt(here, here + dir), k), limbs(ctx.targetCharacter, foot, k)
	local function find(list: any, names: { string }): any
		for _, limb in list do
			if table.find(names, limb.name) then
				return limb
			end
		end
		return list[1]
	end
	local function place(limb: any, down: number): () -> Vector3
		return function(): Vector3
			local h = limb.at()
			return h.Position - h.UpVector * down * k
		end
	end
	local right, left = place(find(me, { "RightHand", "Right Arm" }), 0.35), place(find(me, { "LeftHand", "Left Arm" }), 0.35)
	local hip = place(find(me, { "LowerTorso", "Torso" }), 0)
	local his, chest = place(find(foe, { "RightHand", "Right Arm" }), 0.4), place(find(foe, { "UpperTorso", "Torso" }), 0)

	-- ---- the deck: from hand to hand, then round him, at the end back into the left hand
	local SMALL = if phone then 9 else 20
	local deck = {}
	for i = 1, SMALL do
		deck[i] = card(job, if i % 3 == 0 then "card_n" .. (i // 3) % 4 else "card_back", rgb(244, 226, 184))
	end
	local HOME, GONE = 4.50, 5.00
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local h, l, r = hip(), left(), right()
		local fast = 1 + 2.5 * math.exp(-((t - 0.95) / 0.25) ^ 2) + 3 * math.exp(-((t - 4.0) / 0.2) ^ 2)
		for i, q in deck do
			local lag = (i - 1) / SMALL
			local u = seg(t, 0.08 + 0.26 * lag, 0.36 + 0.26 * lag) -- the spring: out of the left hand in a high arc into the right one
			local a = lag * math.pi * 2 - t * 2.1 - 0.4 * fast
			local out = dir * math.cos(a) + view * math.sin(a) * 0.92
			local ringAt = h + (out * 2.75 + UP * (0.75 + 1.25 * math.sin(a + 0.9))) * k
			local p, normal, top, w
			if t < 0.74 then
				p = l:Lerp(r, smooth(u)) + (UP * 2.5 * math.sin(u * math.pi) + dir * 0.35 * math.sin(u * math.pi)) * k + UP * 0.02 * i * k
				local flip = u * math.pi * 2
				normal = (view * math.cos(flip) + UP * math.sin(flip)).Unit
				top = (UP * math.cos(flip) - view * math.sin(flip)).Unit
				w = 0.52
			else
				local o = Motion.outCubic(seg(t, 0.74 + 0.10 * lag, 1.06 + 0.10 * lag))
				local back = smooth(seg(t, HOME + 0.30 * lag, HOME + 0.20 + 0.30 * lag))
				p = r:Lerp(ringAt, o):Lerp(l, back) + UP * 0.8 * math.sin(back * math.pi) * k
				normal = (out + UP * 0.25).Unit
				top = (UP + dir:Cross(out) * 0.35 * math.sin(i * 2.4)).Unit
				w = 0.56 * (1 - 0.8 * back)
			end
			if t >= GONE - 0.30 * (1 - lag) and t > HOME + 0.20 + 0.30 * lag then
				q.hide()
			else
				q.set(p, normal, top, w * k)
			end
		end
		return t > GONE + 0.1
	end)
	local path = streak(job, Build.anchor(job.model, CFrame.new(at(0, 3, 0))), "soft_band", 0.8, if phone then 8 else 14)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local h = hip()
		path(function(u: number): Vector3
			local a = u * math.pi * 2 - t * 2.1
			return h + (dir * math.cos(a) * 2.75 + view * math.sin(a) * 2.53 + UP * (0.75 + 1.25 * math.sin(a + 0.9))) * k
		end, 0.30 * k, GOLD, 1 - 0.45 * smooth(seg(t, 0.95, 1.25)) * (1 - smooth(seg(t, HOME, HOME + 0.3))))
		return t > HOME + 0.35
	end)

	-- ---- the big cards. Each one comes out of his hand, turns round in the air (now you can read it), works, and goes to its place behind him
	type Big = { name: string, when: number, spot: Vector3, color: Color3, wide: number }
	local BIG: { Big } = {
		{ name = "card_flame", when = 0.92, spot = v3(3.9, 6.6, 0.4), color = rgb(255, 138, 48), wide = 2.3 },
		{ name = "card_frost", when = 1.52, spot = v3(3.9, 3.5, 1.2), color = ICE, wide = 2.2 },
		{ name = "card_bolt", when = 2.10, spot = v3(6.2, 7.9, 0.2), color = rgb(255, 230, 96), wide = 2.3 },
		{ name = "card_shield", when = 2.80, spot = v3(1.9, 7.4, 0.6), color = LEAF, wide = 2.2 },
		{ name = "card_twin", when = 3.32, spot = v3(4.4, 6.4, 0.4), color = VIOLET, wide = 2.5 },
	}
	for i, q in BIG do
		local c = card(job, q.name, rgb(244, 218, 156))
		local h = Build.anchor(job.model, CFrame.new(at(q.spot.X, q.spot.Y, q.spot.Z)))
		local halo = Build.emitter(h, { Name = "Halo", TextureName = "glow_soft", Lifetime = NumberRange.new(0.12), Speed = NumberRange.new(0), LockedToPart = true, Color = Build.cs(q.color), LightEmission = 1, Size = Build.ns(q.wide * 1.25 * k), Transparency = Build.ns(0.45), ZOffset = -1.5 })
		local seen = 0
		local START = q.when - 0.28
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < START then
				return false
			end
			local hold = if i == 5 then 0.40 else 0.36
			local up = Motion.outCubic(seg(t, START, q.when - 0.02))
			local away = smooth(seg(t, q.when + hold, q.when + hold + 0.26))
			local spot = at(q.spot.X, q.spot.Y, q.spot.Z)
			local a = math.rad(196 - 27 * i)
			local seat = hip() + (dir * math.cos(a) * 3.0 + UP * (1.2 + 2.7 * math.sin(a)) - view * 0.5) * k
			local home = smooth(seg(t, HOME + 0.04 * i, HOME + 0.24 + 0.04 * i))
			local p = right():Lerp(spot, up):Lerp(seat, away):Lerp(left(), home) + UP * 0.08 * math.sin(t * 5 + i) * k
			local e = eye(p)
			local x = UP:Cross(e).Unit
			local spin = (1 - up) * math.pi * 3
			local lean = math.rad(({ -8, 7, 9, -6, 5 })[i]) + 0.05 * math.sin(t * 3 + i)
			local top = (UP * math.cos(lean) + x * math.sin(lean)).Unit
			local kick = 1 + 0.16 * math.exp(-math.max(0, t - q.when) * 14) * (if t > q.when then 1 else 0)
			local w = q.wide * (0.25 + 0.75 * up) * (1 - 0.62 * away) * (1 - 0.8 * home) * kick
			c.set(p, (e * math.cos(spin) + x * math.sin(spin)).Unit, top, w * k)
			h.CFrame = CFrame.new(p)
			if t > q.when - 0.06 and t < q.when + hold and t > seen then
				seen = t + 0.05
				halo:Emit(1)
			end
			if home >= 1 then
				c.hide()
			end
			return home >= 1
		end)
		burst(job, h, q.when, n(14), "glint_star4", { Name = "Pop", Lifetime = NumberRange.new(0.3, 0.6), Speed = NumberRange.new(5 * k, 13 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Color = Build.cs(q.color, WHITE), Size = Build.ns({ 0, 0.5 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1 })
	end

	-- ---- FLAME: a stream from the card to his chest
	local aim = there + UP * 3.4 * k - dir * 0.4 * k
	local mouth = at(4.7, 6.4, 0.5)
	local function stream(u: number): Vector3
		return mouth:Lerp(aim, u) + UP * 0.9 * math.sin(u * math.pi) * k
	end
	local STEPS = if phone then 7 else 13
	for i = 0, STEPS do
		local u = i / STEPS
		local h = Build.anchor(job.model, CFrame.new(stream(u)))
		for q = 0, if phone then 1 else 2 do
			burst(job, h, 0.96 + 0.17 * u + 0.09 * q, 2, "flip_fireball_4x4", { Name = "Fire", Lifetime = NumberRange.new(0.38, 0.60), Speed = NumberRange.new(2 * k, 6 * k), SpreadAngle = Vector2.new(180, 180), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120), Color = Build.cs(rgb(255, 190, 84), rgb(255, 78, 24)), LightEmission = 0.55, FlipbookLayout = GRID, FlipbookMode = ONCE, Size = Build.ns((0.75 + 0.8 * u) * k, (1.2 + 1.3 * u) * k), Transparency = Build.ns({ 0, 0.05 }, { 0.7, 0.3 }, { 1, 1 }), ZOffset = 0.6 })
		end
	end
	local tongues = { streak(job, Build.anchor(job.model, CFrame.new(mouth)), "soft_band", 1, 8), streak(job, Build.anchor(job.model, CFrame.new(mouth)), "soft_band", 1, 8) }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < 0.94 then
			return false
		end
		local head, tail = seg(t, 0.94, 1.12), seg(t, 1.24, 1.42)
		for i, draw in tongues do
			draw(function(u: number): Vector3
				local w = tail + (head - tail) * (1 - math.clamp(u, 0, 1))
				local a = w * 9 + i * math.pi - t * 26
				return stream(w) + (UP * math.cos(a) + view * math.sin(a)) * 0.34 * w * k
			end, 1.3 * k, if i == 1 then rgb(255, 176, 70) else rgb(255, 92, 36), if tail >= 1 then 1 else 0.25)
		end
		return tail >= 1
	end)
	local heart = Build.anchor(job.model, CFrame.new(aim))
	star(job, aim + view * 0.4 * k, T.flame, 5 * k, rgb(255, 170, 70), 10)
	burst(job, heart, T.flame, n(12), "flip_fireball_4x4", { Name = "Fire", Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(5 * k, 12 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(255, 206, 110), rgb(240, 70, 30)), LightEmission = 0.7, FlipbookLayout = GRID, FlipbookMode = ONCE, Size = Build.ns(0.9 * k, 1.7 * k), Transparency = Build.ns({ 0, 0 }, { 0.6, 0.3 }, { 1, 1 }) })
	burst(job, heart, T.flame, n(30), "spark_streak", { Name = "Ember", Lifetime = NumberRange.new(0.4, 0.9), Speed = NumberRange.new(9 * k, 24 * k), SpreadAngle = Vector2.new(180, 180), Drag = 2.5, Orientation = Enum.ParticleOrientation.VelocityParallel, Acceleration = Vector3.new(0, -14 * k, 0), Color = Build.cs(rgb(255, 210, 110), rgb(255, 90, 30)), Size = Build.ns(0.5 * k, 0.1 * k), Transparency = Build.ns(0, 1) })
	burst(job, heart, T.flame + 0.22, n(7), "smoke_puff", { Name = "Smoke", Lifetime = NumberRange.new(0.6, 1.0), Speed = NumberRange.new(2 * k, 4 * k), EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(40, 40), Acceleration = -dir * 16 * k, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(96, 84, 78)), LightEmission = 0, Size = Build.ns(0.6 * k, 1.7 * k), Transparency = Build.ns({ 0, 0.4 }, { 1, 1 }) })
	Screen.kick(job, T.flame, 0.8, 0.22, there, 70)

	-- ---- FROST: crystals run over the floor and close round his feet. They stay until he breaks out
	local BREAK = 2.60
	type Spike = { a: BasePart, b: BasePart, cf: CFrame, h: number, w: number, t0: number, crown: boolean }
	local spikes: { Spike } = {}
	local function spike(p: Vector3, tilt: CFrame, h: number, w: number, t0: number, crown: boolean)
		local l = rng:NextNumber()
		local a, b = Shapes.plain("Wedge", rgb(92, 176, 240):Lerp(rgb(206, 240, 255), l), true), Shapes.plain("Wedge", rgb(40, 120, 214):Lerp(rgb(110, 190, 246), l), true)
		a.Parent, b.Parent = job.model, job.model
		table.insert(spikes, { a = a, b = b, cf = CFrame.new(p) * tilt * CFrame.Angles(0, rng:NextNumber(-0.6, 0.6) + (if s > 0 then 0 else math.pi), 0), h = h * k, w = w * k, t0 = t0, crown = crown })
	end
	local face = CFrame.fromMatrix(Vector3.zero, view, UP, view:Cross(UP)) -- the broad side of a crystal looks at the viewer
	for i = 1, if phone then 8 else 20 do
		local u = i / (if phone then 8 else 20)
		local p = at(4.4 + 5.0 * u, -0.05, 0.9 * (1 - u) + rng:NextNumber(-0.9, 0.9) * (0.4 + 0.6 * u))
		spike(p, face * CFrame.Angles(rng:NextNumber(-0.35, 0.35), 0, rng:NextNumber(-0.3, 0.3)), (0.5 + 1.1 * u) * rng:NextNumber(0.6, 1.3), 0.34 + 0.24 * u, 1.54 + 0.20 * u, false)
	end
	for i = 1, if phone then 8 else 16 do
		local a = i / (if phone then 8 else 16) * math.pi * 2 + rng:NextNumber(-0.12, 0.12)
		local d = dir * math.cos(a) * 1.35 + view * math.sin(a) * 1.05
		local lean = CFrame.fromAxisAngle(UP:Cross(d).Unit, 0.36)
		local low = if math.sin(a) > 0.3 then 0.62 else 1
		spike(there + dir * 0.3 * k + d * k - UP * 0.05 * k, lean * face, rng:NextNumber(1.5, 2.6) * low, rng:NextNumber(0.5, 0.72), 1.73 + rng:NextNumber(0, 0.06), true)
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < 1.5 then
			return false
		end
		for _, q in spikes do
			local u = seg(t, q.t0, q.t0 + 0.12)
			local grow = if u <= 0 then 0 else 1 + 1.7 * (u - 1) ^ 3 + 0.7 * (u - 1) ^ 2
			local melt = if q.crown then 0 else smooth(seg(t, BREAK + 0.05, BREAK + 0.45))
			local gone = u <= 0 or melt >= 1 or (q.crown and t >= BREAK)
			if not (q.crown and t >= BREAK) then
				local h = math.max(0.05, q.h * grow * (1 - melt))
				q.a.Size, q.b.Size = v3(q.w * 0.8, h, q.w * 0.5), v3(q.w * 0.8, h, q.w * 0.5)
				q.a.CFrame, q.b.CFrame = q.cf * CFrame.new(0, h / 2, -q.w * 0.25), q.cf * CFrame.new(0, h / 2, q.w * 0.25) * CFrame.Angles(0, math.pi, 0)
				q.a.Transparency, q.b.Transparency = if gone then 1 else 0.06, if gone then 1 else 0.06
			end
		end
		return t > BREAK + 0.5
	end)
	Runner.at(job, BREAK, function()
		for i, q in spikes do
			if q.crown then
				for m, part in { q.a, q.b } do
					part.Size *= 0.72
					if m == 1 or not phone then
						local d = (q.cf.Position - there)
						local away = v3(d.X, 0, d.Z).Unit
						fling(job, BREAK, part, part.Position, (away * rng:NextNumber(5, 13) + UP * rng:NextNumber(9, 20)) * k, floor + 0.12 * k, v3(rng:NextNumber(-9, 9), rng:NextNumber(-5, 5), rng:NextNumber(-9, 9)), 0.8 + 0.02 * i)
					else
						part.Transparency = 1
					end
				end
			end
		end
	end)
	local sheet = plane(job, "frost_floor", 0.5, 0.2)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local a = Motion.outCubic(seg(t, 1.70, 2.0))
		sheet(CFrame.new(there + dir * 0.2 * k + UP * 0.06), 6.4 * a * k, 6.4 * a * k, rgb(224, 246, 255), if a > 0 then 0.1 + 0.9 * smooth(seg(t, 3.0, 3.6)) else 1)
		return t > 3.6
	end)
	for i = 0, if phone then 3 else 6 do
		local u = i / (if phone then 3 else 6)
		burst(job, Build.anchor(job.model, CFrame.new(at(4.4 + 6 * u, 0.4, 0.8 - 0.5 * u))), 1.55 + 0.20 * u, n(4), "smoke_puff", { Name = "Cold", Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(2 * k, 5 * k), SpreadAngle = Vector2.new(80, 80), EmissionDirection = Enum.NormalId.Top, Drag = 3, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(212, 242, 255)), LightEmission = 0.4, Size = Build.ns(0.5 * k, 1.5 * k), Transparency = Build.ns({ 0, 0.5 }, { 1, 1 }) })
	end
	burst(job, Build.anchor(job.model, CFrame.new(there + UP * 0.9 * k)), T.frost, n(20), "glint_star4", { Name = "Rime", Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(4 * k, 12 * k), SpreadAngle = Vector2.new(75, 75), EmissionDirection = Enum.NormalId.Top, Drag = 3, Color = Build.cs(rgb(232, 250, 255)), Size = Build.ns({ 0, 0.4 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	Screen.kick(job, T.frost, 0.5, 0.18, there, 70)

	-- ---- BOLT: out of the card into the man, side branches into the ice
	local wires = Build.anchor(job.model, CFrame.identity)
	local bolts = {}
	for i = 1, if phone then 2 else 5 do
		bolts[i] = Lightning.new(wires, if i == 1 then 16 else 9, if i % 2 == 1 then rgb(255, 222, 70) else VIOLET, (if i == 1 then 0.34 else 0.16) * k, 0.05 * k, nil, true)
		Lightning.show(bolts[i], false)
	end
	local drawn = -1
	Runner.every(job, function(j: Job): boolean?
		local t = j.t - T.bolt
		if t < 0 then
			return false
		end
		local pic = math.floor(t * 22)
		local on = t < 0.36
		if on and pic ~= drawn then
			drawn = pic
			local from, to = at(6.6, 7.0, 0.4), chest() + UP * 1.7 * k
			local points = Lightning.strike(bolts[1], from, to, 0.95 * k, 0.22 * k, rng)
			for i = 2, #bolts do
				local a = points[rng:NextInteger(3, #points - 2)]
				local d = (dir * rng:NextNumber(-0.8, 1) + UP * rng:NextNumber(-1, 0.6) + view * rng:NextNumber(-0.4, 0.5)).Unit
				Lightning.strike(bolts[i], if i == 5 then to else a, if i == 5 then there + (dir * rng:NextNumber(-2, 2) + view * rng:NextNumber(0, 1)) * k else a + d * rng:NextNumber(1.4, 3) * k, 0.5 * k, 0.2 * k, rng, floor + 0.1)
			end
		end
		for i, b in bolts do
			Lightning.show(b, on and (i == 1 or (pic + i) % 3 ~= 0))
		end
		return not on
	end)
	star(job, there + UP * 5.2 * k + view * 0.4 * k, T.bolt, 6 * k, rgb(255, 236, 130), 30)
	burst(job, Build.anchor(job.model, CFrame.new(there + UP * 3.2 * k)), T.bolt, n(24), "spark_streak", { Name = "Sparks", Lifetime = NumberRange.new(0.25, 0.6), Speed = NumberRange.new(12 * k, 30 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Orientation = Enum.ParticleOrientation.VelocityParallel, Color = Build.cs(rgb(255, 244, 170), rgb(200, 120, 255)), Size = Build.ns(0.6 * k, 0.1 * k), Transparency = Build.ns(0, 1), ZOffset = 1 })
	Screen.kick(job, T.bolt, 1.0, 0.25, there, 70)

	-- ---- he throws a lump of ice, SHIELD: a wall of panes stands up out of nothing
	local lump = Shapes.rig(job.model, "Lump")
	for i = 1, 4 do
		lump.add("Block", CFrame.new(rng:NextNumber(-0.25, 0.25), rng:NextNumber(-0.25, 0.25), rng:NextNumber(-0.25, 0.25)) * CFrame.Angles(i, i * 2, i * 3), v3(1.0, 0.8, 0.7), rgb(80 + 34 * i, 170 + 20 * i, 240), { Neon = true })
	end
	local wallAt = at(2.75, 3.4, 0.1)
	local thrown = Vector3.zero
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < 2.50 then
			return false
		end
		if t < T.throw - 0.02 then
			thrown = his()
			lump.set(CFrame.new(thrown) * CFrame.Angles(0.4, 1, 0.2), k * (0.4 + 0.6 * seg(t, 2.50, 2.60)))
		elseif t < T.stop then
			local u = seg(t, T.throw - 0.02, T.stop)
			lump.set(CFrame.new(thrown:Lerp(wallAt + dir * 0.6 * k, u) + UP * 0.9 * math.sin(u * math.pi) * k) * CFrame.Angles(0, 0, u * 9), k)
		else
			lump.hide()
		end
		return t >= T.stop
	end)
	for i = 1, n(12) do
		local p = Shapes.plain(if i % 2 == 0 then "Wedge" else "Block", rgb(110, 196, 250):Lerp(WHITE, rng:NextNumber(0, 0.6)), true)
		p.Size = Vector3.one * rng:NextNumber(0.16, 0.5) * k
		p.Parent = job.model
		fling(job, T.stop, p, wallAt + dir * 0.4 * k, (dir * rng:NextNumber(3, 14) + UP * rng:NextNumber(2, 15) + view * rng:NextNumber(-5, 7)) * k, floor + 0.1 * k, v3(rng:NextNumber(-9, 9), rng:NextNumber(-9, 9), 5), 0.7 + 0.03 * i)
	end
	local panes: { { part: BasePart, cf: CFrame, far: number, size: Vector3, color: Color3 } } = {}
	local middle = at(-0.6, 3.3, 0)
	for row = -1, 1 do
		for col = -2, 2 do
			local yaw, tilt = col * 0.36, row * 0.34
			local d = ((dir * math.cos(yaw) + view * math.sin(yaw)) * math.cos(tilt) + UP * math.sin(tilt)).Unit
			local p = Shapes.plain("Block", LEAF, true)
			p.Parent = job.model
			table.insert(panes, { part = p, cf = CFrame.lookAt(middle + d * 3.5 * k, middle + d * 9 * k), color = LEAF:Lerp(if (row + col) % 2 == 0 then rgb(16, 150, 116) else rgb(170, 255, 220), 0.45), far = math.sqrt(row * row + col * col), size = v3(1.10, 1.04, 0.12) * k })
		end
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < 2.74 then
			return false
		end
		for _, q in panes do
			local u = Motion.outBack(seg(t, 2.76 + 0.03 * q.far, 2.88 + 0.03 * q.far))
			local hit = math.exp(-((t - T.stop - 0.045 * q.far) / 0.05) ^ 2)
			local off = seg(t, 3.16 + 0.03 * q.far, 3.34 + 0.03 * q.far)
			q.part.CFrame = q.cf * CFrame.new(0, 0, 0.35 * hit * k)
			q.part.Size = q.size * math.max(0.02, u * (1 - off))
			q.part.Transparency = if u <= 0 or off >= 1 then 1 else 0.52 - 0.40 * hit
			q.part.Color = q.color:Lerp(WHITE, 0.6 * hit)
		end
		return t > 3.6
	end)
	star(job, wallAt + (dir * 0.5 + view * 0.6) * k, T.stop, 4.4 * k, rgb(190, 255, 226), 12)
	burst(job, Build.anchor(job.model, CFrame.new(wallAt + dir * 0.5 * k)), T.stop, n(16), "glint_star4", { Name = "Chips", Lifetime = NumberRange.new(0.3, 0.6), Speed = NumberRange.new(6 * k, 16 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Color = Build.cs(rgb(214, 255, 238)), Size = Build.ns({ 0, 0.45 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	Screen.kick(job, T.stop, 0.8, 0.22, wallAt, 70)

	-- ---- TWIN: he himself out of violet light, behind the target. Whatever he does, the other one does too, from the other side
	local twin = Shapes.twin(job, ctx.character, base, k)
	local lastRoot = there
	local function mirror(cf: CFrame): CFrame
		local root = v3(hip().X, floor, hip().Z)
		local o = (root - there):Dot(dir) / k
		local where = there - dir * (if o < 0 then o * 0.36 else o * 0.90) * k - view * (root - there):Dot(view)
		lastRoot = where
		return CFrame.new(where) * CFrame.Angles(0, math.pi, 0) * CFrame.new(-root) * cf
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < 3.44 then
			return false
		end
		local come, go = smooth(seg(t, 3.44, 3.62)), smooth(seg(t, 4.62, 4.86))
		if go >= 1 then
			twin.hide()
		else
			twin.set(mirror, 1, VIOLET, 0.62, 1 - come * (1 - go))
		end
		return go >= 1
	end)
	local from, behind = at(4.4, 6.4, 0.4), there + dir * 3.8 * k
	for i = 1, if phone then 2 else 4 do
		local draw = streak(job, Build.anchor(job.model, CFrame.new(from)), "soft_band", 0.9, 8)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < 3.30 then
				return false
			end
			local head, tail = smooth(seg(t, 3.30, 3.50)), smooth(seg(t, 3.42, 3.64))
			draw(function(u: number): Vector3
				local w = tail + (head - tail) * (1 - math.clamp(u, 0, 1))
				local to = behind + UP * (0.6 + 1.1 * i) * k
				return from:Lerp(to, w) + (UP * (1.8 - 0.5 * i) - view * 2.6) * math.sin(w * math.pi) * k
			end, 0.7 * k, if i % 2 == 0 then rgb(255, 160, 240) else VIOLET, if tail >= 1 then 1 else 0.2)
			return tail >= 1
		end)
	end
	burst(job, Build.anchor(job.model, CFrame.new(behind + UP * 2.6 * k)), 3.50, n(20), "glint_star4", { Name = "Twin", Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(4 * k, 12 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Color = Build.cs(rgb(236, 180, 255)), Size = Build.ns({ 0, 0.5 * k }, { 1, 0 }), Transparency = Build.ns(0) })

	-- ---- both run: two bands that cross in him
	local CROSS = T.cross
	local lines = {
		{ a = at(4.6, 6.6, 2.2), b = at(16.2, 0.9, 2.2), t = CROSS - 0.02, c = RED, w = GOLD },
		{ a = at(16.0, 6.8, 2.0), b = at(4.8, 0.8, 2.0), t = CROSS + 0.03, c = VIOLET, w = rgb(255, 214, 255) },
	}
	for _, q in lines do
		local wide = streak(job, Build.anchor(job.model, CFrame.new(q.a)), "soft_band", 0.7, 6)
		local thin = streak(job, Build.anchor(job.model, CFrame.new(q.a)), "soft_band", 1, 6)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < q.t then
				return false
			end
			local head, tail = seg(t, q.t, q.t + 0.06), smooth(seg(t, q.t + 0.24, q.t + 0.52))
			local function way(u: number): Vector3
				local w = tail + (head - tail) * (1 - math.clamp(u, 0, 1))
				return q.a:Lerp(q.b, w) + UP * 0.5 * math.sin(w * math.pi) * k
			end
			wide(way, 3.4 * (1 - 0.6 * tail) * k, q.c, if tail >= 1 then 1 else 0.05)
			thin(way, 1.0 * (1 - 0.6 * tail) * k, q.w, if tail >= 1 then 1 else 0)
			return tail >= 1
		end)
	end
	local core = there + UP * 3.2 * k
	star(job, core - view * 1.2 * k, CROSS + 0.02, 15 * k, GOLD, 18)
	star(job, core - view * 1.6 * k, CROSS + 0.06, 11 * k, rgb(255, 120, 150), 52)
	Marvels.tools.ring(job, there + UP * 0.12 * k, CROSS + 0.03, "ring_thin", 1.5 * k, 11 * k, 0.45, GOLD, 0.8, 0.1)
	burst(job, Build.anchor(job.model, CFrame.new(core)), CROSS + 0.02, n(30), "spark_streak", { Name = "Sparks", Lifetime = NumberRange.new(0.3, 0.7), Speed = NumberRange.new(16 * k, 40 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Orientation = Enum.ParticleOrientation.VelocityParallel, Color = Build.cs(rgb(255, 232, 160), rgb(255, 80, 110)), Size = Build.ns(0.8 * k, 0.15 * k), Transparency = Build.ns(0, 1), ZOffset = 1 })
	burst(job, Build.anchor(job.model, CFrame.new(there + UP * 0.4 * k)), CROSS + 0.04, n(10), "smoke_puff", { Name = "Dust", Lifetime = NumberRange.new(0.6, 1.0), Speed = NumberRange.new(5 * k, 12 * k), SpreadAngle = Vector2.new(85, 85), EmissionDirection = Enum.NormalId.Top, Drag = 3, Acceleration = -dir * 12 * k, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(236, 214, 184)), LightEmission = 0.1, Size = Build.ns(0.8 * k, 2 * k), Transparency = Build.ns({ 0, 0.4 }, { 1, 1 }), ZOffset = -1 })
	-- cards rain and are carried away by the wind
	for i, name in { "card_back", "card_n0", "card_n1", "card_n2", "card_n3" } do
		burst(job, Build.anchor(job.model, CFrame.new(core)), CROSS + 0.04, if phone then 2 else 4, name, { Name = "Rain", Lifetime = NumberRange.new(1.0, 1.7), Speed = NumberRange.new(9 * k, 19 * k), SpreadAngle = Vector2.new(75, 75), EmissionDirection = Enum.NormalId.Top, Drag = 1.6, Acceleration = -dir * 6 * k - UP * 15 * k, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-420, 420), Color = Build.cs(WHITE), LightEmission = 0, Size = Build.ns(0.34 * k), Transparency = Build.ns({ 0, 0 }, { 0.85, 0 }, { 1, 1 }), ZOffset = 0.1 * i })
	end
	Screen.kick(job, CROSS, 1.7, 0.4, there, 80)
	Screen.pulse(job, CROSS, 0.2, rgb(255, 236, 200), 0.05, 0.12, 0.1)
	Runner.at(job, 4.62, function() -- the other one was only a card after all
		local h = Build.anchor(job.model, CFrame.new(lastRoot + UP * 2.8 * k))
		burst(job, h, 0, n(12), "card_back", { Name = "Rest", Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(4 * k, 10 * k), SpreadAngle = Vector2.new(180, 180), Drag = 2, Acceleration = -dir * 14 * k, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-400, 400), Color = Build.cs(rgb(226, 170, 255)), LightEmission = 0.2, Size = Build.ns(0.32 * k, 0.1 * k), Transparency = Build.ns({ 0, 0 }, { 0.8, 0.2 }, { 1, 1 }) })
		burst(job, h, 0, n(16), "glint_star4", { Name = "Rest", Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(3 * k, 9 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Color = Build.cs(rgb(230, 170, 255)), Size = Build.ns({ 0, 0.45 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	end)

	-- ---- the last card. It shows its back, starts to turn, thinks better of it
	local last = card(job, "card_back", rgb(250, 214, 120))
	local glowAt = Build.anchor(job.model, CFrame.new(at(15, 5, 1)))
	local rays = Build.emitter(glowAt, { Name = "Rays", TextureName = "rays_burst", Lifetime = NumberRange.new(0.14), Speed = NumberRange.new(0), LockedToPart = true, Color = Build.cs(GOLD), LightEmission = 0.9, Size = Build.ns(2.2 * k), Transparency = Build.ns(0.15), ZOffset = -1.5 })
	local nextRay = 0
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < T.last - 0.16 then
			return false
		end
		local up, down = Motion.outCubic(seg(t, T.last - 0.16, T.last + 0.12)), smooth(seg(t, 5.74, 5.90))
		local hand = right()
		local p = hand + (UP * 1.35 + view * 0.35 + dir * 0.15) * up * (1 - down) * k
		local e = eye(p)
		local x = UP:Cross(e).Unit
		local turn = math.rad(74) * smooth(seg(t, 5.22, 5.44)) * (1 - Motion.outBack(seg(t, 5.50, 5.64))) + 0.12 * math.sin(t * 4)
		local w = 1.5 * (0.2 + 0.8 * up) * (1 - 0.85 * down) * k
		if down >= 1 then
			last.hide()
		else
			last.set(p, (e * math.cos(turn) + x * math.sin(turn)).Unit, (UP + x * 0.12 * math.sin(t * 2.6)).Unit, w)
		end
		glowAt.CFrame = CFrame.new(p)
		if t > nextRay and up > 0.6 and down < 0.3 then
			nextRay = t + 0.06
			rays:Emit(1)
		end
		return down >= 1
	end)
	Runner.at(job, T.last, function()
		burst(job, glowAt, 0, n(12), "glint_star4", { Name = "Gold", Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(3 * k, 8 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Color = Build.cs(rgb(255, 236, 170)), Size = Build.ns({ 0, 0.4 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1 })
	end)
	Runner.at(job, 5.88, function()
		burst(job, glowAt, 0, 1, "emoji_sparkle", { Name = "Wink", Lifetime = NumberRange.new(0.32), Speed = NumberRange.new(0), Color = Build.cs(GOLD), Size = Build.ns({ 0, 0.2 * k }, { 0.3, 0.9 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1.5 })
	end)
	local lamp = Build.light(Build.anchor(job.model, CFrame.new(there + (UP * 4 + view * 2) * k)), rgb(255, 176, 90), 0, 18 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local function flash(when: number, f: number): number
			return if t > when then math.exp(-(t - when) * f) else 0
		end
		local a, b, c, d = flash(T.flame - 0.1, 5), flash(T.frost, 5), flash(T.bolt, 9), flash(CROSS, 6)
		lamp.Color = if t < 1.6 then rgb(255, 150, 70) elseif t < 2.1 then ICE elseif t < 3.2 then rgb(255, 238, 150) else rgb(255, 170, 200)
		lamp.Brightness = 2.0 * math.max(a, 0.7 * b, c, d)
		return t > 4.8
	end)
end

return Cards
