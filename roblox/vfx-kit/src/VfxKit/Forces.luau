--!strict
-- Forces: three powers that do something TO somebody (movement: ForceMoves.luau, pictures: tools/force_textures.py).
--   sand    = he runs and gets nowhere: a ridge races through the floor, the ground opens as a turning funnel, swallows him (the last thing is his hand), lies still for
--             half a second and spits him out in a pillar
--   gravity = her hand is the dial. Up: he and the stones weigh nothing, his legs still run. Down: ten times as heavy, the floor breaks in steps. Together: a black hole (light
--             bent as in nature), everything falls round it, nothing at all, and back
--   light   = she kneels, wings of real feathers close and take the blows, open and throw him back; the sky opens, spears fence him in, the light takes the dark out of him
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Forces.REACH in front). ctx.character / ctx.targetCharacter = both people:
-- wings, dust and light follow them. Without them a standing figure is used.
-- What the game does itself: play the movement, move both people (sand: TIMES.sand.under to .out he is below the floor), damage.
local Build = require(script.Parent.Build)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local Cuts = require(script.Parent.Cuts)
local Veils = require(script.Parent.Veils)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local ALONG = Enum.ParticleOrientation.VelocityParallel
local FRONT = Enum.NormalId.Front
local TAU = math.pi * 2
local seg, smooth, plane = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane
local strip, streak, burst, ring, limbs = Marvels.tools.strip, Marvels.tools.streak, Marvels.tools.burst, Marvels.tools.ring, Marvels.tools.limbs
local streakCard = Cuts.tools.streakCard
local setFloor, afloat = Veils.tools.setFloor, Veils.tools.afloat
local limb, place, cloud, gusts, memory = Veils.tools.limb, Veils.tools.place, Veils.tools.cloud, Veils.tools.gusts, Veils.tools.memory

local Forces = {}
Forces.LIFE = { sand = 5.2, gravity = 5.3, light = 5.5 }
Forces.REACH = { sand = 7, gravity = 6.4, light = 8.6 }
-- moments for the game. sand: her foot, the ridge is there, he is gone, he comes out, he lies. gravity: he floats, he is heavy, the hole opens, nothing, everything comes back, he lies.
-- light: wings closed, two blows on them, they open, the sky opens, five spears, the big light, he is free (sinks on his knees), she stands again
Forces.TIMES = {
	sand = { stamp = 0.30, reached = 0.80, under = 2.18, out = 2.66, lands = 3.62, claps = { 4.12, 4.42, 4.72 } },
	gravity = { light = 0.34, heavy = 1.44, hole = 2.14, nothing = 3.02, back = 3.26, lands = 3.98 },
	light = { shut = 0.36, blows = { 0.62, 0.98 }, open = 1.26, gate = 1.86, spears = { 2.16, 2.28, 2.40, 2.52, 2.64 }, beam = 2.98, free = 3.72, stands = 4.48 },
}

type Frame = (number, number, number) -> Vector3 -- ahead, up, to the right (studs, counted from the feet of the user)
type Limb = { name: string, size: Vector3, at: () -> CFrame }
type Stage = { k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random, me: { Limb }, foe: { Limb }, ctx: any }

------------------------------------------------------------------------------------------------ tools
-- a soft way through { time, value } pairs
local function keys(t: number, list: { { number } }): number
	if t <= list[1][1] then
		return list[1][2]
	end
	for i = 2, #list do
		if t < list[i][1] then
			return list[i - 1][2] + (list[i][2] - list[i - 1][2]) * smooth((t - list[i - 1][1]) / (list[i][1] - list[i - 1][1]))
		end
	end
	return list[#list][2]
end
-- the smoke balls of Veils in another material
local function ball(job: Job, pic: string, p: Vector3, at: number, size: number, life: number, speed: Vector3, more: { [string]: any }?)
	local quick = speed.Magnitude
	local props: { [string]: any } = { Name = "Ball", EmissionDirection = FRONT, Lifetime = NumberRange.new(life), Speed = NumberRange.new(quick), SpreadAngle = Vector2.new(6, 6), Drag = 1.8, Acceleration = v3(0, -9, 0), Rotation = NumberRange.new(-24, 24), RotSpeed = NumberRange.new(-14, 14), Color = Build.cs(WHITE), LightEmission = 0, LightInfluence = 0, Size = Build.ns({ 0, size * 0.36 }, { 0.2, size * 0.52 }, { 1, size * 0.66 }), Transparency = Build.ns({ 0, 0 }, { 0.6, 0.06 }, { 1, 0.6 }), FlipbookLayout = GRID, FlipbookMode = ONCE }
	if more then
		for key, value in more do
			props[key] = value
		end
	end
	p = afloat(job, p, speed, size, life, props)
	local home = Build.anchor(job.model, if quick > 0.01 then CFrame.lookAt(p, p + speed) else CFrame.new(p))
	burst(job, home, at, 1, pic .. (if (math.floor(p.X * 7 + p.Z * 13 + at * 31) % 2) == 0 then "_a" else "_b"), props)
end
local GRAIN = Build.cs({ 0, rgb(255, 232, 178) }, { 1, rgb(214, 156, 88) })
local function grains(job: Job, p: Vector3, box: Vector3, way: Vector3, at: number, n: number, spread: number, life: number, k: number)
	local home = Build.anchor(job.model, CFrame.lookAt(p, p + way, if math.abs(way.Unit.Y) > 0.98 then Vector3.xAxis else UP))
	home.Size = box
	burst(job, home, at, n, "pixel", { Name = "Grains", EmissionDirection = FRONT, Orientation = ALONG, Speed = NumberRange.new(way.Magnitude * 0.45, way.Magnitude * 1.1), SpreadAngle = Vector2.new(spread, spread), Drag = 0.6, Acceleration = v3(0, -44 * k, 0), Lifetime = NumberRange.new(life * 0.6, life), Size = Build.ns({ 0, 0.075 * k }, { 1, 0.045 * k }), Color = GRAIN, LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.85, 0 }, { 1, 1 }) })
end

------------------------------------------------------------------------------------------------ sand
local function sand(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local T = Forces.TIMES.sand
	local STAMP, REACHED, UNDER, OUT, LANDS = T.stamp, T.reached, T.under, T.out, T.lands
	local END = job.life
	local floor = there.Y
	local body, hand = place(limb(s.foe, "LowerTorso")), place(limb(s.foe, "RightHand"))
	local footR, footL = place(limb(s.foe, "RightFoot")), place(limb(s.foe, "LeftFoot"))
	local palmR, palmL = place(limb(s.me, "RightHand")), place(limb(s.me, "LeftHand"))
	local home = Build.anchor(job.model, CFrame.new(there + UP * 2 * k))
	local sun = (UP * 0.9 - dir * 0.55 + side * 0.25).Unit
	local shade, lit = rgb(176, 138, 120), rgb(255, 252, 246)
	local function light(normal: Vector3): Color3
		return shade:Lerp(lit, math.clamp(0.42 + 0.75 * normal.Unit:Dot(sun), 0, 1))
	end
	-- 1. her foot and her hand hit the floor
	local spot = at(1.7, 0.3, 0.6)
	for i = 0, if phone then 4 else 10 do
		local a = i * 2.4
		ball(job, "dune_puff", spot + (dir * math.cos(a) + side * math.sin(a)) * 0.5 * k, STAMP + 0.004 * i, rng:NextNumber(1.1, 2.0) * k, rng:NextNumber(0.5, 0.8), (dir * (6 + 7 * math.cos(a)) + side * math.sin(a) * 8 + UP * rng:NextNumber(2, 6)) * k)
	end
	grains(job, spot, v3(1, 1, 1) * 0.6 * k, (UP * 15 + dir * 7) * k, STAMP, if phone then 14 else 36, 42, 0.6, k)
	ring(job, at(1.7, 0.1, 0.5), STAMP, "ring_wind", 1 * k, 7 * k, 0.4, rgb(255, 224, 170), 0, 0.35)
	-- 2. the ridge: something runs under the sand. Its crest is one line, both slopes hang on it, behind it the sand sinks slowly
	local CELLS = if phone then 8 else 15
	local FROM = 1.9 * k
	local LONG = (there - at(0, 0, 0)).Magnitude - FROM - 1.2 * k
	local slopes = {}
	for i = 1, CELLS do
		slopes[i] = { (strip(home, "dune_flow", 0, 0, { Segments = 4 })), (strip(home, "dune_flow", 0, 0, { Segments = 4 })) }
	end
	local function head(t: number): number
		return LONG * seg(t, STAMP + 0.02, REACHED) ^ 0.85
	end
	local function hump(x: number, t: number): number
		local h = head(t) - x
		local front = if h < 0 then math.exp(-(h / (0.75 * k)) ^ 2) else math.max(math.exp(-(h / (1.7 * k)) ^ 2), 0.42 * math.exp(-h / (5 * k)))
		return (1.35 * front + 0.10 * math.sin(x * 3.1 / k) * front) * k * seg(t, STAMP, STAMP + 0.08) * (1 - smooth(seg(t, REACHED + 0.1, REACHED + 0.9)))
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < STAMP then
			return false
		end
		local over = t > REACHED + 0.92
		local a0 = at(0, 0, 0) + dir * FROM
		for i, pair in slopes do
			local x0, x1 = (i - 1) / CELLS * (LONG + 1.4 * k), i / CELLS * (LONG + 1.4 * k)
			local h0, h1 = hump(x0, t), hump(x1, t)
			for q = 1, 2 do
				local m = if q == 1 then 1 else -1
				local function wave(x: number): Vector3
					return a0 + dir * x + side * 0.22 * math.sin(x * 0.9 / k) * k
				end
				local c0, c1 = wave(x0) + UP * h0, wave(x1) + UP * h1
				local f0, f1 = wave(x0) + side * m * (0.5 * k + 1.15 * h0), wave(x1) + side * m * (0.5 * k + 1.15 * h1)
				local top, foot = (c0 + c1) / 2, (f0 + f1) / 2
				local fall = foot - top
				local soft: any = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.6, 0), NumberSequenceKeypoint.new(1, 1) })
				local clear: any = if over or h0 + h1 < 0.05 * k then 1 else soft
				pair[q](top, (side * m * 0.7 - UP * 0.5), c1 - c0, foot, (side * m * 0.95 - UP * 0.16), f1 - f0, fall.Magnitude * 0.35, fall.Magnitude * 0.35, light(side * m * 0.8 + UP - dir * (h1 - h0) / (x1 - x0) * 1.4), clear)
			end
		end
		return over
	end)
	for i = 0, if phone then 5 else 12 do
		local t = STAMP + 0.06 + 0.036 * i
		local p = at(0, 0, 0) + dir * (FROM + head(t)) + UP * 0.9 * k
		ball(job, "dune_puff", p, t, rng:NextNumber(1.3, 2.1) * k, 0.6, (UP * 7 - dir * 5 + side * rng:NextNumber(-5, 5)) * k)
		grains(job, p, v3(1, 0.4, 0.4) * k, (UP * 13 + dir * 9) * k, t, if phone then 3 else 8, 30, 0.5, k)
	end
	-- 3. the funnel: a ring of sand rises, inside everything runs down and round. Closed it is a calm place, before it opens again it bulges
	local SECT = if phone then 10 else 18
	local inner, outer = {}, {}
	for i = 1, SECT do
		inner[i] = (strip(home, "dune_flow", 0, 0, { TextureSpeed = 1.1, Segments = 6 }))
		outer[i] = (strip(home, "dune_flow", 0, 0, { TextureSpeed = 0.18, Segments = 8 }))
	end
	local rimR = { { REACHED - 0.06, 0.4 }, { 1.12, 3.5 }, { UNDER - 0.16, 3.7 }, { UNDER + 0.05, 1.0 }, { OUT - 0.2, 0.7 }, { OUT + 0.10, 2.4 }, { END, 2.6 } }
	local rimH = { { REACHED - 0.06, 0 }, { REACHED + 0.12, 1.0 }, { 1.2, 1.25 }, { UNDER - 0.16, 1.2 }, { UNDER + 0.06, 0.20 }, { OUT - 0.26, 0.18 }, { OUT - 0.02, 1.7 }, { OUT + 0.12, 1.3 }, { 3.9, 0.7 }, { END - 0.5, 0.62 }, { END - 0.02, 0 } }
	local foot = { { REACHED - 0.06, 1.0 }, { 1.12, 5.2 }, { UNDER - 0.16, 5.5 }, { UNDER + 0.05, 4.8 }, { OUT - 0.2, 3.6 }, { OUT + 0.10, 5.0 }, { END, 5.6 } }
	local deep = { { REACHED, 0.2 }, { 1.2, 0.03 }, { UNDER - 0.05, 0.03 }, { UNDER + 0.06, 0.14 }, { OUT - 0.02, 1.7 }, { OUT + 0.10, 0.3 }, { END - 0.5, 0.25 }, { END, 0 } } -- height in the middle
	local swirl, calm = plane(job, "dune_pit", 0, 0), plane(job, "dune_still", 0, 0)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < REACHED - 0.05 then
			return false
		end
		local R, H, F, D = keys(t, rimR) * k, keys(t, rimH) * k, keys(t, foot) * k, keys(t, deep) * k
		local turn = 2.2 * math.max(0, math.min(t, UNDER) - REACHED) ^ 1.35
		local gone = seg(t, END - 0.35, END - 0.02)
		local shake = if t > OUT - 0.26 and t < OUT then 0.06 * k * math.sin(t * 110) else 0
		local function p(a: number, r: number, y: number): Vector3
			return there + dir * math.cos(a) * r + side * math.sin(a) * r + UP * y
		end
		local function high(a: number): number
			return H * (1 + 0.16 * math.sin(a * 3 + 1.1) + 0.09 * math.sin(a * 7 - turn))
		end
		for i = 1, SECT do
			local a0, a1 = TAU * (i - 1) / SECT, TAU * i / SECT
			local mid = (a0 + a1) / 2
			local out = dir * math.cos(mid) + side * math.sin(mid)
			local r0, r1 = p(a0, R, high(a0) + shake), p(a1, R, high(a1) + shake)
			local g0, g1 = p(a0, F, 0.01), p(a1, F, 0.01)
			-- inside the sand does not fall straight, it is dragged round
			local tw = 0.95 * seg(t, 0.95, 1.5) * (1 - seg(t, UNDER - 0.1, UNDER))
			local c0, c1 = p(a0 + tw, 0.30 * k, D), p(a1 + tw, 0.30 * k, D)
			local top, low, mitt = (r0 + r1) / 2, (g0 + g1) / 2, (c0 + c1) / 2
			local len, wall = (low - top).Magnitude, (mitt - top).Magnitude
			local steep = H / math.max(0.3 * k, F - R)
			outer[i](top, out * 0.9 - UP * 0.42, r1 - r0, low, out - UP * 0.10, g1 - g0, len * 0.34, len * 0.34, light(out * steep + UP), if gone > 0.98 then 1 else NumberSequence.new({ NumberSequenceKeypoint.new(0, gone), NumberSequenceKeypoint.new(0.5, gone), NumberSequenceKeypoint.new(1, 1) }))
			local lean = (H - D) / math.max(0.3 * k, R)
			inner[i](top, -out * 0.55 - UP * 0.7 * math.sign(H - D + 0.001), r1 - r0, mitt, -out - UP * 0.02, c1 - c0, wall * 0.30, wall * 0.42, light(-out * lean + UP):Lerp(rgb(150, 104, 78), 0.34 * seg(t, 1.0, 1.5) * (1 - seg(t, UNDER - 0.1, UNDER))), gone)
		end
		swirl(CFrame.new(there + UP * 0.05 * k) * CFrame.Angles(0, turn * 1.6, 0), 2.1 * R, 2.1 * R, rgb(214, 186, 164), if t < UNDER then 0.05 + 0.95 * (1 - seg(t, REACHED, 1.1)) else 1)
		calm(CFrame.new(there + UP * 0.035 * k), 17 * k, 17 * k, WHITE, 0.06 + 0.94 * math.max(1 - seg(t, UNDER - 0.05, UNDER + 0.14), smooth(seg(t, END - 0.6, END - 0.05))))
		return false
	end)
	for i = 0, if phone then 5 else 13 do -- the ring breaks up
		local a = i * 2.4
		local out = dir * math.cos(a) + side * math.sin(a)
		ball(job, "dune_puff", there + (out * 1.6 + UP * 0.6) * k, REACHED + 0.012 * i, rng:NextNumber(1.6, 2.7) * k, 0.75, (out * rng:NextNumber(8, 13) + UP * rng:NextNumber(4, 9)) * k)
	end
	-- his feet throw sand behind him as long as they are on top, then only his hand is there
	for i = 0, if phone then 6 else 15 do
		local t = REACHED + 0.05 + 0.055 * i
		Runner.at(job, t, function()
			local p = if i % 2 == 0 then footR() else footL()
			p = v3(p.X, floor + 0.3 * k, p.Z)
			ball(job, "dune_puff", p + dir * 0.3 * k, 0, rng:NextNumber(0.8, 1.5) * k, 0.5, (dir * 9 + UP * 6 + side * rng:NextNumber(-3, 3)) * k)
			grains(job, p, v3(0.5, 0.3, 0.5) * k, (dir * 12 + UP * 9) * k, 0, if phone then 3 else 7, 24, 0.5, k)
		end)
	end
	for i = 0, if phone then 2 else 5 do
		Runner.at(job, 1.86 + 0.06 * i, function()
			local p = hand()
			grains(job, v3(p.X, floor + 0.2 * k, p.Z), v3(0.7, 0.2, 0.7) * k, UP * 8 * k, 0, if phone then 4 else 9, 40, 0.4, k)
		end)
	end
	-- closed: one soft breath of dust, rings run out over the calm sand, single grains jump before it breaks open
	for i = 0, if phone then 4 else 9 do
		local a = i * 2.4
		local out = dir * math.cos(a) + side * math.sin(a)
		ball(job, "dune_puff", there + (out * 1.2 + UP * 0.4) * k, UNDER - 0.03 + 0.008 * i, rng:NextNumber(1.2, 2.0) * k, 0.6, (out * rng:NextNumber(5, 9) + UP * 2) * k, { Transparency = Build.ns({ 0, 0.15 }, { 1, 0.9 }) })
	end
	ring(job, there + UP * 0.3 * k, UNDER + 0.02, "ring_wind", 1.5 * k, 12 * k, 0.55, rgb(255, 236, 196), 0, 0.4)
	for i = 0, 4 do
		grains(job, there + UP * 0.35 * k, v3(3.5, 0.2, 3.5) * k, UP * (4 + 2.2 * i) * k, OUT - 0.26 + 0.05 * i, if phone then 5 else 12, 12, 0.35, k)
	end
	-- 4. the pillar: a full core of running sand, a torn skin around it, a crown on top. It stands for a moment and pours down
	local TALL = 10.5 * k
	local RISE, FALLS = OUT + 0.26, 3.12
	local SEC2, STOREYS = if phone then 6 else 9, if phone then 3 else 4
	type Wall = { draw: any, beam: Beam, i: number, j: number, skin: boolean }
	local walls: { Wall } = {}
	for layer = 1, 2 do
		for i = 1, SEC2 do
			for q = 1, STOREYS do
				local draw, beam = strip(home, if layer == 1 then "dune_flow" else "dune_veil", 0, if layer == 1 then 0 else 0.1, { TextureSpeed = if layer == 1 then 2.4 else 1.7, Segments = 4 })
				table.insert(walls, { draw = draw, beam = beam, i = i, j = q, skin = layer == 2 })
			end
		end
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < OUT - 0.01 then
			return false
		end
		local up = 1 - (1 - seg(t, OUT - 0.01, RISE)) ^ 2.6
		local down = seg(t, FALLS, 3.86)
		local top = TALL * up * (1 - down ^ 1.8)
		local over = down >= 1
		for _, w in walls do
			local h0, h1 = (w.j - 1) / STOREYS, w.j / STOREYS
			local function p(a: number, h: number): Vector3
				local flare = 1.75 - 1.25 * math.sin(math.clamp(h * 1.25, 0, 1) * math.pi * 0.62) + 1.9 * math.max(0, h - 0.55) ^ 1.5 * (0.5 + 1.1 * up)
				local r = (flare + 0.17 * math.sin(a * 3 + h * 9 - t * 13) + 0.10 * math.sin(a * 5 - h * 17 + t * 9)) * (if w.skin then 1.30 + 0.55 * down else 1 - 0.35 * down) * k
				return there + dir * (math.cos(a) * r + 0.4 * math.sin(h * 4 + t * 5) * h * k) + side * math.sin(a) * r + UP * h * top
			end
			local spin = if w.skin then -1.6 * t else 0.7 * t
			local a0, a1 = TAU * (w.i - 1) / SEC2 + spin, TAU * w.i / SEC2 + spin
			local e0, e1, f0, f1 = p(a0, h0), p(a1, h0), p(a0, h1), p(a1, h1)
			local mid = (a0 + a1) / 2
			local c0, c1 = (e0 + e1) / 2, (f0 + f1) / 2
			local len = (c1 - c0).Magnitude
			w.beam.TextureSpeed = if t < FALLS then (if w.skin then 1.7 else 2.4) else -1.6
			w.draw(c0, UP, e1 - e0, c1, UP, f1 - f0, len * 0.33, len * 0.33, light(dir * math.cos(mid) + side * math.sin(mid) + UP * 0.35), if over then 1 elseif w.skin then 0.04 + 0.8 * down ^ 2 else math.clamp(2.6 * down - 1.4, 0, 1))
		end
		return over
	end)
	for i = 0, if phone then 8 else 20 do -- crown and foot
		local a = i * 2.4
		local out = dir * math.cos(a) + side * math.sin(a)
		ball(job, "dune_puff", there + (out * 0.6 + UP * (1 + 0.25 * i)) * k, OUT + 0.008 * (i % 6), rng:NextNumber(1.5, 2.9) * k, rng:NextNumber(0.6, 1.0), (out * rng:NextNumber(4, 11) + UP * rng:NextNumber(20, 40)) * k, { Drag = 1.2, Acceleration = v3(0, -42 * k, 0), Transparency = Build.ns({ 0, 0.05 }, { 0.5, 0.2 }, { 1, 0.9 }) })
		if i % 3 ~= 2 then
			ball(job, "dune_puff", there + (out * 1.8 + UP * 0.6) * k, OUT + 0.02 + 0.004 * i, rng:NextNumber(1.8, 3.1) * k, rng:NextNumber(0.7, 1.0), (out * rng:NextNumber(14, 24) + UP * rng:NextNumber(2, 7)) * k, { Drag = 2.8 })
		end
	end
	grains(job, there + UP * k, v3(2, 2, 2) * k, UP * 44 * k, OUT, if phone then 40 else 110, 22, 1.2, k)
	for i = 0, if phone then 3 else 8 do -- it rains sand afterwards
		grains(job, there + UP * 9 * k, v3(7, 5, 2) * k, -UP * 4 * k, FALLS - 0.05 + 0.09 * i, if phone then 7 else 16, 10, 0.75, k)
	end
	for i = 0, if phone then 4 else 11 do -- and pours down on the floor
		local a = i * 2.4
		local out = dir * math.cos(a) + side * math.sin(a)
		ball(job, "dune_puff", there + (out * 2.0 + UP * 0.7) * k, 3.36 + 0.035 * i, rng:NextNumber(1.8, 3.0) * k, 0.85, (out * rng:NextNumber(6, 12) + UP * 2) * k, { Transparency = Build.ns({ 0, 0.05 }, { 1, 0.8 }) })
	end
	for i = 1, if phone then 4 else 9 do -- old stones that lay down there
		local a = i * 2.4
		local tint: any = rgb(196, 150, 100):Lerp(rgb(150, 104, 70), rng:NextNumber())
		local stone = Build.part(job.model, CFrame.new(there), v3(rng:NextNumber(0.4, 0.95), rng:NextNumber(0.3, 0.6), rng:NextNumber(0.4, 0.8)) * k, { Material = Enum.Material.Sandstone, Color = tint, Transparency = 1 })
		Wonders.tools.fling(job, OUT + 0.02, stone, there + UP * k, (dir * math.cos(a) * 9 + side * math.sin(a) * 7 + UP * rng:NextNumber(24, 38)) * k, floor + 0.2 * k, v3(rng:NextNumber(-9, 9), rng:NextNumber(-9, 9), rng:NextNumber(-9, 9)), END - OUT - 0.1)
	end
	-- 5. sand runs off him while he flies, and flies up where he lands
	for i = 0, if phone then 6 else 16 do
		Runner.at(job, OUT + 0.08 + 0.05 * i, function()
			ball(job, "dune_puff", body(), 0, rng:NextNumber(1.0, 1.9) * k * (1 - 0.025 * i), 0.6, (UP * rng:NextNumber(-3, 2) - dir * 2) * k, { Transparency = Build.ns({ 0, 0.05 }, { 1, 0.85 }) })
			grains(job, body(), v3(1, 1, 1) * k, -UP * 3 * k, 0, if phone then 2 else 6, 40, 0.6, k)
		end)
	end
	for i = 0, if phone then 4 else 11 do
		local a = i * 2.4
		Runner.at(job, LANDS + 0.006 * i, function()
			local p = body()
			ball(job, "dune_puff", v3(p.X, floor + 0.4 * k, p.Z), 0, rng:NextNumber(1.4, 2.4) * k, 0.8, (dir * (3 + 7 * math.cos(a)) + side * math.sin(a) * 8 + UP * rng:NextNumber(2, 6)) * k)
		end)
	end
	-- 6. she claps the dust from her hands
	for i, t in T.claps do
		Runner.at(job, t, function()
			local p = (palmR() + palmL()) / 2 + dir * 0.25 * k
			for q = 0, if phone then 1 else 3 do
				ball(job, "dune_puff", p, 0, (0.85 - 0.12 * i) * k, 0.6, (UP * 1.6 + dir * (2 - q) + side * (q - 1.5) * 1.4) * k, { Acceleration = v3(0, -1.5, 0), ZOffset = 0.8, Transparency = Build.ns({ 0, 0.15 }, { 1, 0.9 }) })
			end
		end)
	end
	Screen.kick(job, STAMP, 0.6, 0.25, spot, 60 * k)
	Screen.kick(job, REACHED, 0.5, 0.4, there, 60 * k)
	Screen.kick(job, OUT, 1.6, 0.5, there, 80 * k)
	Screen.kick(job, LANDS, 0.5, 0.25, there, 60 * k)
end

------------------------------------------------------------------------------------------------ gravity
local function gravity(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local T = Forces.TIMES.gravity
	local LIGHT, HEAVY, HOLE, NOTHING, BACK, LANDS = T.light, T.heavy, T.hole, T.nothing, T.back, T.lands
	local END = job.life
	local floor = there.Y
	local amber, hot, cold = rgb(255, 146, 66), rgb(255, 226, 176), rgb(150, 186, 255)
	local C = there + UP * 4.7 * k
	local body = place(limb(s.foe, "LowerTorso"))
	local palmR, palmL = place(limb(s.me, "RightHand")), place(limb(s.me, "LeftHand"))
	-- 1. no weight: dust and stones come up, slow, each one turns in its own way
	ring(job, there + UP * 0.12 * k, LIGHT - 0.02, "ring_wind", 1 * k, 15 * k, 0.8, cold, 0.2, 0.35)
	for i = 0, if phone then 4 else 10 do
		local box = Build.anchor(job.model, CFrame.new(at(3.4, 0.5, 0)))
		box.Size = v3(14, 0.6, 9) * k
		burst(job, box, LIGHT + 0.09 * i, if phone then 5 else 12, "pixel", { Name = "Motes", EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(1.5 * k, 5 * k), SpreadAngle = Vector2.new(12, 12), Drag = 0.4, Lifetime = NumberRange.new(math.max(0.12, HEAVY - LIGHT - 0.09 * i - 0.02)), Size = Build.ns({ 0, 0.05 * k, 0.02 * k }, { 1, 0.06 * k }), RotSpeed = NumberRange.new(-90, 90), Color = Build.cs(rgb(206, 216, 240)), LightEmission = 0.25, Transparency = Build.ns({ 0, 1 }, { 0.15, 0.1 }, { 1, 0.1 }) })
	end
	gusts(job, there + UP * 0.8 * k, LIGHT, if phone then 2 else 5, UP * 9 * k, 10, 1.5 * k, 0.6, 0.7)
	local N = if phone then 14 else 30
	for i = 1, N do
		local a0 = i * 2.399
		local slab = i <= (if phone then 4 else 8)
		local r0 = (if slab then rng:NextNumber(1.9, 4.6) else rng:NextNumber(1.2, 6.4)) * k
		local shape = if slab then v3(rng:NextNumber(1.0, 1.6), rng:NextNumber(0.24, 0.36), rng:NextNumber(0.9, 1.3)) * k else v3(rng:NextNumber(0.8, 1.2), rng:NextNumber(0.6, 1), rng:NextNumber(0.8, 1.2)) * rng:NextNumber(0.22, 0.62) * k
		local tint: any = rgb(136, 142, 168):Lerp(rgb(78, 82, 110), rng:NextNumber())
		local stone = Build.part(job.model, CFrame.new(there), shape, { Material = Enum.Material.Slate, Color = tint, Transparency = 1 })
		local from = v3(there.X, floor + shape.Y * 0.5, there.Z) + dir * math.cos(a0) * r0 + side * math.sin(a0) * r0 * 0.72
		local high = (if slab then rng:NextNumber(0.9, 2.7) else rng:NextNumber(1.2, 6.2)) * k
		local late = 0.05 * r0 / k + rng:NextNumber(0, 0.10)
		local tumble = v3(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)) * (if slab then 0.35 else 1.5)
		local out = (dir * math.cos(a0 * 1.7) + side * math.sin(a0 * 1.7) + UP * rng:NextNumber(0, 0.9)).Unit * rng:NextNumber(17, 34) * k
		local yaw = CFrame.Angles(0, a0 * 3, 0)
		local fallsIn = HOLE + 0.10 + 0.56 * (i % 11) / 11
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local drift = from + (dir * math.sin(a0 * 5) + side * math.cos(a0 * 3)) * 0.4 * k
			local function float(x: number): CFrame
				local u = 1 - (1 - seg(x, LIGHT + late, HEAVY + 0.5)) ^ 2
				local age = math.max(0, x - LIGHT - late)
				return CFrame.new(from:Lerp(drift, u) + UP * high * u) * yaw * CFrame.Angles(tumble.X * age, tumble.Y * age, tumble.Z * age)
			end
			stone.Size = shape
			if t < LIGHT + late then
				stone.CFrame = CFrame.new(from - UP * shape.Y * 0.9 * (1 - seg(t, 0.05, LIGHT)) + v3(1, 0, 0) * 0.03 * k * math.sin(t * 70 + i)) * yaw
				stone.Transparency = if t > 0.05 then 0 else 1
			elseif t < HEAVY - 0.06 then
				stone.CFrame = float(t)
			elseif t < fallsIn then
				local top = float(HEAVY - 0.06)
				local q = seg(t, HEAVY - 0.06, HEAVY + 0.02)
				local p = top.Position
				local lies = CFrame.new(v3(p.X, from.Y, p.Z)) * yaw
				stone.CFrame = top:Lerp(lies, q * q) * CFrame.new(0, 0.05 * k * math.abs(math.sin(t * 60 + i)) * (1 - seg(t, HEAVY, HEAVY + 0.35)), 0)
			elseif t < BACK then
				-- it runs round the hole, closer and faster, and is pulled long like a thread
				local q = seg(t, fallsIn, math.min(NOTHING - 0.04, fallsIn + 0.52))
				local start = v3(float(HEAVY - 0.06).Position.X, from.Y, float(HEAVY - 0.06).Position.Z)
				local r = ((start - C).Magnitude) * (1 - q) ^ 0.75 + 0.2 * k
				local a = a0 + 7.5 * q ^ 2
				local inPlane = C + (dir * math.cos(a) + side * math.sin(a)) * r - UP * (0.24 * math.cos(a) + 0.1) * r
				local p = start:Lerp(inPlane, smooth(math.min(1, q * 2.2)))
				local long = 1 + 3.8 * q ^ 2
				local way = (dir * -math.sin(a) + side * math.cos(a)) - (p - C).Unit * 0.7
				stone.CFrame = (CFrame.new(p) * yaw):Lerp(CFrame.lookAt(p, p + way), math.min(1, q * 3))
				stone.Size = v3(shape.X / math.sqrt(long), shape.Y / math.sqrt(long), shape.Z * long) * (1 - 0.75 * q ^ 2.5)
				stone.Color = rgb(110, 114, 144):Lerp(amber, q ^ 2)
				stone.Transparency = if q >= 1 then 1 else 0
			else
				local x = t - BACK
				local way = out * (1 - math.exp(-1.6 * x)) / 1.6
				local y = C.Y + way.Y - 32 * k * x * x
				local ground = floor + shape.Y * 0.5
				local lying = seg(x, 0.42, 0.56)
				stone.Color = amber:Lerp(rgb(100, 104, 132), seg(x, 0.05, 0.6))
				stone.CFrame = CFrame.new(C.X + way.X, math.max(ground, y), C.Z + way.Z) * CFrame.Angles(tumble.X * 9 * x * (1 - lying), a0, tumble.Z * 9 * x * (1 - lying))
				stone.Transparency = seg(t, END - 0.35, END - 0.02)
			end
			return false
		end)
	end
	-- 2. weight: the air itself comes down, the floor breaks in steps, dust is pressed out flat
	local dent = plane(job, "press_floor", 0, 0.02)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local a, b = 1 - (1 - seg(t, HEAVY, HEAVY + 0.12)) ^ 3, 1 - (1 - seg(t, HEAVY + 0.52, HEAVY + 0.62)) ^ 3
		local wide = (9.5 * a + 3.2 * b) * k
		dent(CFrame.new(there + UP * 0.07 * k) * CFrame.Angles(0, 0.4, 0), wide, wide, WHITE, if t < HEAVY then 1 else math.max(0, seg(t, END - 0.5, END - 0.05)))
		return false
	end)
	for i = 0, if phone then 7 else 17 do
		local t = HEAVY - 0.05 + 0.04 * i
		local a = i * 2.4
		local r = 0.6 + 2.6 * ((i * 0.618) % 1)
		gusts(job, there + (dir * math.cos(a) * r + side * math.sin(a) * r + UP * 8.5) * k, t, if i < 4 then 2 else 1, -UP * (62 - i) * k, 1, 2.6 * k, 0.17, 0.62)
	end
	for q = 0, 1 do
		local when = HEAVY + 0.54 * q
		for i = 0, (if phone then 7 else 17) - 6 * q do
			local a = i * 2.4
			local out = dir * math.cos(a) + side * math.sin(a)
			cloud(job, there + (out * 1.5 + UP * 0.45) * k, when + 0.003 * i, 1, rng:NextNumber(1.3, 2.3) * k, rng:NextNumber(0.55, 0.85), out * rng:NextNumber(20, 36) * (1 - 0.35 * q) * k, { Drag = 4.2, Acceleration = v3(0, -1, 0), SpreadAngle = Vector2.new(3, 3), Color = Build.cs(rgb(196, 204, 232)) })
		end
		ring(job, there + UP * 0.2 * k, when, "ring_wind", 2 * k, (17 - 6 * q) * k, 0.45, rgb(220, 228, 255), 0.1, 0.1)
		Screen.kick(job, when, 1.7 - 0.9 * q, 0.4, there, 80 * k)
	end
	-- 3. the hole. The picture is one card that looks at the viewer; the clumps in the disc run as a film over it
	local core, dusk, warm = streakCard(job, "hole_core", 0, 0), plane(job, "glow_soft", 0, 0.04), plane(job, "glow_soft", 0.6, 0.05)
	local small, seed = streakCard(job, "hole_core", 0, 0.4), Build.part(job.model, CFrame.new(C), Vector3.one * 0.1, { Transparency = 1 })
	local lamp = Build.light(Build.anchor(job.model, CFrame.new(C)), amber, 0, 26 * k)
	local WIDE = 11.5 * k
	local function open(t: number): number
		local u = seg(t, HOLE, HOLE + 0.30)
		local x = seg(t, NOTHING - 0.24, NOTHING)
		return (1 + 2.7 * (u - 1) ^ 3 + 1.7 * (u - 1) ^ 2) * (1 + 0.16 * math.sin(math.pi * math.min(1, x * 1.6)) - x ^ 3 * 1.0)
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local on = t > HOLE and t < NOTHING
		local w = math.max(0, open(t)) * WIDE
		local up = UP * w / 2
		core(C + up, C - up, w, Vector3.zero, 0, 1, if on then 0 else 1, WHITE)
		local g = if on then w / WIDE else 0
		dusk(CFrame.new(there + UP * 0.09 * k), 20 * k, 17 * k, rgb(6, 5, 18), 1 - 0.62 * g)
		warm(CFrame.new(there + UP * 0.10 * k), 9 * k, 6 * k, amber, 1 - 0.30 * g)
		lamp.Brightness = 1.6 * g + 3 * math.exp(-7 * math.max(0, t - BACK)) * (if t > BACK then 1 else 0)
		-- she holds a small one between her hands
		local p = (palmR() + palmL()) / 2 + dir * 0.15 * k
		local v = (1.5 + 0.08 * math.sin(t * 40)) * k * g
		seed.CFrame = CFrame.new(p)
		small(p + UP * v / 2, p - UP * v / 2, v, Vector3.zero, 0, 1, if on then 0 else 1, WHITE)
		return t > BACK + 1
	end)
	local eye = Build.anchor(job.model, CFrame.new(C))
	burst(job, eye, HOLE + 0.26, 1, "hole_swirl", { Name = "Swirl", Lifetime = NumberRange.new(0.52), Speed = NumberRange.new(0), Color = Build.cs(WHITE), LightEmission = 0.75, Size = Build.ns(WIDE / 2), Transparency = Build.ns({ 0, 1 }, { 0.12, 0.15 }, { 0.9, 0.15 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.1 })
	-- light and dust run in on long arms
	local arms = Build.anchor(job.model, CFrame.new(C))
	for i = 1, if phone then 4 else 9 do
		local a0, r0 = i * 2.4, rng:NextNumber(4.4, 7.2) * k
		local from, last = HOLE + 0.04 + 0.055 * i, 0.46
		local line = streak(job, arms, "gust_band", 0.55, if phone then 4 else 6)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t - from
			local u = seg(t, 0, last)
			line(function(x: number): Vector3
				local q = math.clamp((t - x * 0.17) / last, 0, 1)
				local r = r0 * (1 - q) ^ 0.8 + 0.9 * k
				local a = a0 + 5.4 * q ^ 1.7
				return C + (dir * math.cos(a) + side * math.sin(a)) * r - UP * (0.24 * math.cos(a) + 0.10 * math.sin(a * 2)) * r
			end, (0.30 + 0.12 * (i % 3)) * k, amber:Lerp(hot, 0.3 * (i % 3)), if u <= 0 or u >= 1 then 1 else 0.15 + 0.85 * (1 - math.sin(math.pi * u)) ^ 2)
			return u >= 1
		end)
	end
	-- 4. nothing. One point of light, no colour, no sound
	Screen.hold(job, NOTHING - 0.02, BACK, 0.04, -0.02, 0.12, -0.75)
	burst(job, eye, NOTHING - 0.05, 1, "glint_star4", { Name = "Point", Lifetime = NumberRange.new(BACK - NOTHING + 0.05), Speed = NumberRange.new(0), Color = Build.cs(WHITE), LightEmission = 0.9, Size = Build.ns({ 0, 1.1 * k }, { 0.25, 0.26 * k }, { 0.85, 0.20 * k }, { 1, 0.9 * k }), Transparency = Build.ns(0), ZOffset = 1 })
	-- 5. and everything comes back
	burst(job, eye, BACK, 1, "flip_starburst_4x4", { Name = "Star", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), Color = Build.cs(hot), LightEmission = 0.8, Size = Build.ns(3.4 * k, 4.6 * k), Transparency = Build.ns(0.05, 0.5), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 1.4 })
	burst(job, eye, BACK, if phone then 18 else 46, "spark_streak", { Name = "Sparks", Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(24 * k, 66 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4.2, Lifetime = NumberRange.new(0.25, 0.65), Size = Build.ns({ 0, 1.5 * k, 0.6 * k }, { 1, 0.2 * k }), Color = Build.cs({ 0, hot }, { 1, amber }), LightEmission = 0.6, Transparency = Build.ns(0), ZOffset = 0.6 })
	local rings = { plane(job, "ring_wave", 0.5, 0.3), plane(job, "ring_wind", 0.35, 0.3), plane(job, "ring_wind", 0.2, 0.1) }
	local tilt = CFrame.fromMatrix(Vector3.zero, (dir - UP * 0.24).Unit, (UP + dir * 0.24 - side * 0.12).Unit)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		for i, r in rings do
			local u = seg(t, BACK + 0.025 * (i - 1), BACK + 0.55 + 0.08 * i)
			local e = 1 - (1 - u) ^ 3
			local wide = (1.5 + ({ 17, 12, 19 })[i] * e) * k
			r(if i == 3 then CFrame.new(there + UP * 0.2 * k) else CFrame.new(C) * tilt * CFrame.Angles(0, t * 2, 0), wide, wide, if i == 3 then rgb(255, 222, 190) else hot:Lerp(amber, e), if u <= 0 or u >= 1 then 1 else 0.04 + 0.96 * u ^ 1.7)
		end
		return t > BACK + 1
	end)
	for i = 0, if phone then 9 else 22 do
		local a = i * 2.4
		local out = dir * math.cos(a) + side * math.sin(a)
		cloud(job, there + (out * 1.6 + UP * 0.6) * k, BACK + 0.03 + 0.003 * i, 1, rng:NextNumber(1.7, 3.0) * k, rng:NextNumber(0.7, 1.05), (out * rng:NextNumber(18, 32) + UP * rng:NextNumber(0, 6)) * k, { Drag = 3.2, Color = Build.cs({ 0, rgb(255, 206, 160) }, { 0.35, rgb(196, 190, 214) }, { 1, rgb(160, 164, 200) }) })
	end
	local trail = memory(job, BACK, LANDS + 0.2, 0.30, body)
	local tail = streak(job, arms, "gust_band", 0.4, if phone then 3 else 6)
	Runner.every(job, function(j: Job): boolean?
		local u = seg(j.t, BACK + 0.02, LANDS + 0.05)
		tail(trail, 1.5 * k, amber:Lerp(hot, 0.3), if u <= 0 then 1 else 0.12 + 0.88 * u)
		return u >= 1
	end)
	for i = 0, if phone then 3 else 9 do
		local a = i * 2.4
		Runner.at(job, LANDS + 0.006 * i, function()
			local p = body()
			cloud(job, v3(p.X, floor + 0.4 * k, p.Z), 0, 1, rng:NextNumber(1.2, 2.1) * k, 0.8, (dir * (3 + 6 * math.cos(a)) + side * math.sin(a) * 8 + UP * 2) * k, { Color = Build.cs(rgb(196, 204, 232)) })
		end)
	end
	Screen.kick(job, BACK, 1.9, 0.5, C, 90 * k)
	Screen.kick(job, LANDS, 0.6, 0.25, there, 60 * k)
end

------------------------------------------------------------------------------------------------ light
-- A wing: three bones and rows of feathers that hang on them. Each state gives the ways of the bones and of the first and last feather (outward, up, ahead) and how long they are.
type WingState = { bones: { Vector3 }, long: { number }, first: Vector3, last: Vector3, reach: number }
local WING: { [string]: WingState } = {
	shut = { bones = { v3(0.95, 0.50, 0.10), v3(0.16, 0.40, 1), v3(-0.72, -0.05, 0.62) }, long = { 1.35, 1.75, 1.3 }, first = v3(0.10, -1, -0.10), last = v3(-0.34, -1, 0.26), reach = 0.86 },
	spread = { bones = { v3(0.72, 0.62, -0.55), v3(0.74, 0.40, -0.62), v3(0.80, 0.16, -0.60) }, long = { 1.4, 2.0, 1.7 }, first = v3(0.10, -1, -0.12), last = v3(0.76, 0.30, -0.62), reach = 1 },
	high = { bones = { v3(0.50, 0.78, -0.50), v3(0.50, 0.76, -0.55), v3(0.40, 0.82, -0.50) }, long = { 1.4, 2.0, 1.7 }, first = v3(0.42, -0.78, -0.50), last = v3(0.34, 0.86, -0.48), reach = 1 },
	low = { bones = { v3(0.80, 0.42, -0.40), v3(0.86, -0.05, -0.45), v3(0.74, -0.48, -0.40) }, long = { 1.4, 2.0, 1.7 }, first = v3(-0.02, -1, -0.10), last = v3(0.55, -0.72, -0.42), reach = 0.96 },
}
local BEATS = { { 0.06, "high" }, { 0.36, "shut" }, { 1.12, "shut" }, { 1.36, "spread" }, { 1.46, "low" }, { 1.70, "high" }, { 1.90, "low" }, { 2.14, "high" }, { 2.42, "spread" }, { 2.72, "low" }, { 3.05, "high" }, { 3.45, "spread" }, { 3.80, "low" }, { 4.12, "high" }, { 4.46, "low" }, { 4.80, "spread" } }
local function light(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local T = Forces.TIMES.light
	local SHUT, OPEN, GATE, BEAM, FREE, STANDS = T.shut, T.open, T.gate, T.beam, T.free, T.stands
	local END = job.life
	local floor = there.Y
	local cream, gold, sky = rgb(255, 244, 216), rgb(255, 202, 110), rgb(186, 214, 255)
	local chest, him, face = limb(s.me, "UpperTorso"), limb(s.foe, "UpperTorso"), limb(s.foe, "Head")
	-- 1. the light of a church window lies on the floor around her, later around him
	local rose, rose2 = plane(job, "dawn_rose", 0.35, 0.02), plane(job, "dawn_rose", 0.35, 0.03)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local wide = (8 + 10 * smooth(seg(t, OPEN, OPEN + 0.4))) * k
		rose(CFrame.new(at(0, 0.07, 0)), wide, wide, cream, 1 - 0.62 * smooth(seg(t, 0, SHUT)) * (1 - smooth(seg(t, END - 0.9, END - 0.1))) * (1 + 0.3 * math.exp(-8 * math.abs(t - OPEN))))
		rose2(CFrame.new(there + UP * 0.08 * k) * CFrame.Angles(0, 0.35 * (1 - smooth(seg(t, GATE, BEAM))), 0), 11.5 * k, 11.5 * k, WHITE, 1 - 0.85 * smooth(seg(t, GATE + 0.2, BEAM + 0.05)) * (1 - smooth(seg(t, FREE + 0.3, END - 0.2))))
		return false
	end)
	-- 2. the wings
	local function state(t: number): (WingState, WingState, number)
		if t <= BEATS[1][1] :: number then
			local w = WING[BEATS[1][2] :: string]
			return w, w, 0
		end
		for i = 2, #BEATS do
			if t < BEATS[i][1] :: number then
				local a, b = BEATS[i - 1][1] :: number, BEATS[i][1] :: number
				return WING[BEATS[i - 1][2] :: string], WING[BEATS[i][2] :: string], smooth((t - a) / (b - a))
			end
		end
		local w = WING[BEATS[#BEATS][2] :: string]
		return w, w, 0
	end
	type Feather = { draw: any, u: number, row: number, m: number, seed: number }
	local feathers: { Feather } = {}
	local ROWS = if phone then { { 12, "dawn_plume" }, { 6, "dawn_covert" } } else { { 21, "dawn_plume" }, { 13, "dawn_covert" }, { 9, "dawn_covert" } }
	for m = -1, 1, 2 do
		for row, r in ROWS do
			for i = 1, r[1] :: number do
				table.insert(feathers, { draw = streakCard(job, r[2] :: string, 0.04, 0.04 * row + 0.01 * i), u = (i - 0.5) / (r[1] :: number), row = row, m = m, seed = rng:NextNumber() })
			end
		end
	end
	local function shaken(t: number): number -- a blow runs through the feathers
		local x = 0
		for _, h in T.blows do
			if t > h then
				x += math.exp(-9 * (t - h)) * math.sin(34 * (t - h))
			end
		end
		return x
	end
	local function wing(t: number, m: number, u: number, row: number): (Vector3, Vector3, number)
		local a, b, w = state(t - 0.055 * u) -- the tip comes later
		local cf = chest.at()
		local f = cf.LookVector * v3(1, 0, 1)
		f = if f.Magnitude > 0.1 then f.Unit else dir
		local r = f:Cross(UP) * m
		local function way(v: Vector3): Vector3
			return (r * v.X + UP * v.Y + f * v.Z).Unit
		end
		local p = cf.Position + (r * 0.42 + UP * 0.38 - f * 0.52) * k
		local rest = u * 3
		for i = 1, 3 do
			local d = way(a.bones[i]:Lerp(b.bones[i], w))
			local long = (a.long[i] + (b.long[i] - a.long[i]) * w) * k
			p += d * long * math.clamp(rest - (i - 1), 0, 1)
		end
		local turn = smooth(u) ^ 1.15
		local d = way(a.first:Lerp(b.first, w):Lerp(a.last:Lerp(b.last, w), turn) + v3(0, 0, 0.10 * shaken(t) * u))
		local reach = a.reach + (b.reach - a.reach) * w
		local long = (if row == 1 then 2.5 + 2.3 * math.sin(math.min(1, u * 1.12) * math.pi * 0.56) elseif row == 2 then 1.7 + 0.5 * u else 1.0 + 0.2 * u) * reach * k
		return p - d * 0.12 * k, p + d * long, long
	end
	local BORN, GONE = 0.06, 4.78
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < BORN then
			return false
		end
		for _, q in feathers do
			local grown = 1 - (1 - seg(t, BORN + 0.10 * q.u, BORN + 0.20 + 0.10 * q.u)) ^ 3
			local off = seg(t, GONE + 0.34 * q.seed, GONE + 0.34 + 0.34 * q.seed)
			local p0, p1, long = wing(t, q.m, q.u, q.row)
			local lift = (UP * 1.6 * off ^ 1.5 + dir * (q.seed - 0.5) * off) * k
			local tone = if q.row == 1 then rgb(255, 246, 228) elseif q.row == 2 then rgb(255, 250, 238) else WHITE
			q.draw(p0 + lift, p0:Lerp(p1, math.max(0.05, grown)) + lift, long * (if q.row == 1 then 0.33 else 0.50), (p1 - p0).Unit:Cross(dir) * 0.03 * long * q.m, 0, 1, math.clamp(0.04 + (1 - grown) * 0.8 + off, 0, 1), tone:Lerp(gold, 0.10 * (1 - q.u)))
		end
		return t > GONE + 0.7
	end)
	-- the blows: light runs over the feathers, nothing gets through
	for i, h in T.blows do
		local p = at(1.75, 3.1, 0)
		local face1 = CFrame.fromMatrix(p, side, dir, side:Cross(dir))
		local wave = plane(job, "ring_wave", 0.5, 0.6)
		Runner.every(job, function(j: Job): boolean?
			local u = seg(j.t, h, h + 0.34)
			local wide = (0.8 + (5 + i) * (1 - (1 - u) ^ 3)) * k
			wave(face1, wide, wide, cream, if j.t < h or u >= 1 then 1 else 0.05 + 0.95 * u ^ 1.5)
			return u >= 1
		end)
		burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + dir + UP * 0.4)), h, if phone then 8 else 20, "spark_streak", { Name = "Sparks", EmissionDirection = FRONT, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(12 * k, 34 * k), SpreadAngle = Vector2.new(62, 62), Drag = 3.4, Lifetime = NumberRange.new(0.2, 0.45), Size = Build.ns({ 0, 0.9 * k, 0.3 * k }, { 1, 0.1 * k }), Color = Build.cs({ 0, cream }, { 1, gold }), LightEmission = 0.6, Transparency = Build.ns(0), ZOffset = 1 })
		burst(job, Build.anchor(job.model, CFrame.new(p)), h, 1, "glint_star4", { Name = "Glint", Lifetime = NumberRange.new(0.14), Speed = NumberRange.new(0), Rotation = NumberRange.new(20 * i), Color = Build.cs(cream), LightEmission = 0.8, Size = Build.ns(1.9 * k, 0.8 * k), Transparency = Build.ns(0.05, 0.6), ZOffset = 1.4 })
		Screen.kick(job, h, 0.6, 0.2, p, 60 * k)
	end
	-- loose feathers: they do not fall, they swing
	local function loose(p0: Vector3, from: number, throw: Vector3, size: number)
		local card = Build.card(job.model, CFrame.new(p0), Vector2.new(size * 0.46, size), "dawn_covert", cream, 1)
		local ph, big, yaw, slow = rng:NextNumber(0, 6.28), rng:NextNumber(0.6, 1.2), rng:NextNumber(0, 6.28), rng:NextNumber(2.2, 3.4)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t - from
			if t < 0 then
				return false
			end
			local q = t * 3.1 + ph
			local fly = throw * (1 - math.exp(-3.2 * t)) / 3.2
			local y = p0.Y + fly.Y - (slow * t + 0.28 * math.cos(2 * q)) * k * seg(t, 0, 0.5)
			local ground = floor + 0.1 * k
			local sw = if y <= ground then 0 else 1
			Build.cardMove(card, CFrame.new(p0.X + fly.X + big * k * math.sin(q) * seg(t, 0.2, 0.7) * sw, math.max(y, ground), p0.Z + fly.Z) * CFrame.Angles(0, yaw + 0.5 * math.min(t, 1.6), 0) * CFrame.Angles(0.30 * math.sin(q * 0.7) * sw, 0, 0.80 * math.cos(q) * sw))
			Build.cardSet(card, nil, nil, math.max(1 - math.min(1, t / 0.08), smooth(seg(j.t, END - 0.6, END - 0.05))))
			return false
		end)
	end
	-- 3. they open: a push of light, he is blown back on his feet
	local heart = at(0.8, 3, 0)
	local walls = { plane(job, "ring_wave", 0.5, 0.4), plane(job, "ring_wind", 0.3, 0.4) }
	Runner.every(job, function(j: Job): boolean?
		for i, r in walls do
			local u = seg(j.t, OPEN + 0.03 * i, OPEN + 0.42 + 0.08 * i)
			local e = 1 - (1 - u) ^ 3
			local wide = (2 + (11 - 2 * i) * e) * k
			r(CFrame.fromMatrix(heart + dir * (1 + 4.5 * e) * k, side, dir, side:Cross(dir)), wide, wide, if i == 1 then cream else WHITE, if u <= 0 or u >= 1 then 1 else 0.06 + 0.94 * u ^ 1.5)
		end
		return j.t > OPEN + 0.8
	end)
	gusts(job, heart, OPEN + 0.02, if phone then 5 else 14, dir * 48 * k, 24, 4.4 * k, 0.34, 0.1)
	ring(job, at(0.6, 0.14, 0), OPEN + 0.03, "ring_wind", 2 * k, 19 * k, 0.6, cream, 0.2, 0.2)
	for i = 0, if phone then 6 else 14 do
		local a = i * 2.4
		local out = dir * (0.4 + math.cos(a)) + side * math.sin(a)
		cloud(job, at(0.6, 0.5, 0) + out * k, OPEN + 0.02 + 0.004 * i, 1, rng:NextNumber(1.4, 2.4) * k, 0.8, (out * rng:NextNumber(14, 25) + UP * 2) * k, { Drag = 3.2, Color = Build.cs(rgb(255, 238, 210)), Transparency = Build.ns({ 0, 0.2 }, { 1, 0.9 }) })
		if i % 2 == 0 then
			loose(at(0.6, 3.2 + 0.1 * i, 1.6 * math.sin(a)), OPEN + 0.02, (dir * rng:NextNumber(4, 18) + side * math.sin(a) * 9 + UP * rng:NextNumber(5, 13)) * k, rng:NextNumber(1.1, 1.7) * k)
		end
	end
	for i = 0, if phone then 5 else 12 do -- his heels plough through the dust
		Runner.at(job, OPEN + 0.06 + 0.032 * i, function()
			local p = limb(s.foe, if i % 2 == 0 then "RightFoot" else "LeftFoot").at().Position
			cloud(job, v3(p.X, floor + 0.35 * k, p.Z), 0, 1, rng:NextNumber(0.8, 1.5) * k, 0.65, (UP * 3 - dir * 3 + side * rng:NextNumber(-4, 4)) * k, { Color = Build.cs(rgb(244, 226, 200)), Transparency = Build.ns({ 0, 0.15 }, { 1, 0.9 }) })
		end)
	end
	-- wind of the wing beats on the floor
	for i, t in { 1.46, 1.90, 2.72 } do
		ring(job, at(0, 0.13, 0), t - 0.03, "ring_wind", 2 * k, (11 - i) * k, 0.5, WHITE, 0.1, 0.45)
		for q = 0, if phone then 2 else 5 do
			loose(at(-0.4, 4.6, (if q % 2 == 0 then 2.4 else -2.4)), t, (side * rng:NextNumber(-3, 3) - UP * 3 + dir * rng:NextNumber(-3, 4)) * k, rng:NextNumber(0.9, 1.5) * k)
			if i == 3 then
				break
			end
		end
	end
	-- 4. the clouds open above him, shafts come down one after the other
	local covers = { plane(job, "dawn_gate", 0.05, 0), plane(job, "dawn_gate", 0.05, 0) }
	local HIGH = 21 * k
	local far = there + UP * HIGH - side * 2.5 * k
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local e = 1 - (1 - seg(t, GATE - 0.15, GATE + 0.75)) ^ 3
		local gone = smooth(seg(t, FREE + 0.3, END - 0.3))
		for i, cover in covers do
			local wide = (if i == 1 then 34 + 34 * e else 26 + 18 * e) * k
			local turn = if i == 1 then 0.10 * t else 2.1 - 0.16 * t
			cover(CFrame.new(far + UP * (if i == 1 then 3 else 0) * k) * CFrame.Angles(0.05, turn, 0), wide, wide, if i == 1 then WHITE else rgb(255, 244, 226), if e <= 0 then 1 else math.clamp(1 - e * (if i == 1 then 0.96 else 0.72) + gone, 0, 1))
		end
		return false
	end)
	local eye = Build.anchor(job.model, CFrame.identity)
	for i, q in { { -2.4, 1.0, 1.5, 0.12 }, { 2.7, -1.6, 1.8, 0.20 }, { -1.0, -2.4, 1.6, 0.30 }, { 3.9, 1.4, 1.1, 0.42 }, { 0, -2.0, 6.0, BEAM - GATE }, { 0.2, 1.2, 4.2, BEAM - GATE + 0.03 } } do
		if not phone or i > 2 then
			local main = i > 4
			local foot = there + (dir * q[1] + side * q[2] + UP * 0.1) * k
			local top = foot + UP * HIGH * 0.98 - dir * (if main then 1.4 else 2.6) * k - side * 1.4 * k
			local a, b = Build.attachment(eye, CFrame.new(top)), Build.attachment(eye, CFrame.new(foot))
			local beam = Build.beam(eye, a, b, { TextureName = "shaft", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, Segments = 1, LightEmission = 0.5, Color = Build.cs(gold:Lerp(cream, if main then 0.65 else 0.4)), ZOffset = if i == 5 then -3.2 elseif i == 6 then 2.0 else -0.2 * i, Enabled = false })
			local from = GATE + q[4]
			Runner.every(job, function(j: Job): boolean?
				local t = j.t - from
				local off = smooth(seg(j.t, FREE - 0.1 + 0.06 * i, FREE + 0.5 + 0.06 * i))
				local w = q[3] * (0.10 + 0.90 * smooth(seg(t, 0, 0.16))) * (1 - 0.85 * off) * (1 + 0.03 * math.sin(j.t * 4 + i))
				beam.Enabled = t > 0 and off < 1
				beam.Width0, beam.Width1 = w * 0.75 * k, w * 1.15 * k
				beam.Transparency = NumberSequence.new(math.clamp((if i == 6 then 0.80 elseif main then 0.04 else 0.34) + 0.05 * math.sin(j.t * 3.1 + i * 2) + off, 0, 1))
				b.CFrame = CFrame.new(top:Lerp(foot, 1 - (1 - seg(t, 0, 0.12)) ^ 3))
				return off >= 1
			end)
		end
	end
	-- 5. five spears: they stand in the sky, turn their points to him, and fence him in. None of them hits him
	for i, h in T.spears do
		local a = -0.6 + i * TAU / 5
		local out = dir * math.cos(a) + side * math.sin(a)
		local ground = there + out * 2.5 * k
		local wait = there + (dir * (i - 3) * 2.1 - side * 1.6 + UP * (10.4 + 0.7 * math.cos((i - 3) * 1.1))) * k
		local lean = (UP * 1 + out * 0.22 - dir * 0.05).Unit
		local L, W = 5.4 * k, 1.35 * k
		local spear, tail = streakCard(job, "dawn_lance", 0.25, 0.1), streakCard(job, "gust_band", 0.5, 0)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local born = GATE + 0.05 * i
			if t < born then
				return false
			end
			local grown, fly, off = smooth(seg(t, born, born + 0.18)), seg(t, h - 0.10, h), smooth(seg(t, FREE + 0.05 * i, FREE + 0.55 + 0.05 * i))
			local aim = (ground - wait).Unit
			local hover = wait + UP * (0.15 * math.sin(t * 5 + i) + 0.7 * seg(t, h - 0.24, h - 0.10)) * k
			local tip = (hover + aim * L * 0.5):Lerp(ground - UP * 0.45 * k, fly * fly) + UP * 2.6 * off * k
			local axis = (-(aim)):Lerp(lean, fly)
			local shake = if t > h then 0.10 * math.exp(-7 * (t - h)) * math.sin(70 * (t - h)) * k else 0
			spear(tip + axis.Unit * L + dir * shake, tip, W * (0.3 + 0.7 * grown), Vector3.zero, 1 - grown, 1, math.clamp(0.02 + off, 0, 1), WHITE)
			local back = seg(t, h, h + 0.16)
			tail(tip:Lerp(wait, 1 - back * 0.9), tip + axis.Unit * L * 0.5, 0.7 * k, Vector3.zero, 0, 1, if t > h - 0.06 and back < 1 then 0.3 + 0.7 * back else 1, gold)
			return off >= 1
		end)
		ring(job, ground + UP * 0.12 * k, h, "ring_wave", 0.4 * k, 4.6 * k, 0.38, gold, 0.4, 0.15)
		burst(job, Build.anchor(job.model, CFrame.lookAt(ground + UP * 0.2 * k, ground + UP * 3 * k + out)), h, if phone then 5 else 13, "spark_streak", { Name = "Sparks", EmissionDirection = FRONT, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(10 * k, 26 * k), SpreadAngle = Vector2.new(48, 48), Drag = 2.5, Acceleration = v3(0, -40 * k, 0), Lifetime = NumberRange.new(0.2, 0.5), Size = Build.ns({ 0, 0.7 * k, 0.2 * k }, { 1, 0.08 * k }), Color = Build.cs({ 0, cream }, { 1, gold }), LightEmission = 0.6, Transparency = Build.ns(0) })
		cloud(job, ground + UP * 0.4 * k, h, if phone then 1 else 3, 1.4 * k, 0.6, (out * 5 + UP * 3) * k, { Color = Build.cs(rgb(244, 226, 200)), SpreadAngle = Vector2.new(70, 70), Transparency = Build.ns({ 0, 0.2 }, { 1, 0.9 }) })
		Screen.kick(job, h, 0.35, 0.14, ground, 50 * k)
	end
	-- 6. the big light: something dark is pulled out of him, looks round once and burns up
	local dark, deep = rgb(58, 40, 84), rgb(30, 20, 50)
	for i = 0, if phone then 7 else 19 do
		Runner.at(job, BEAM + 0.10 + 0.034 * i, function()
			local p = him.at().Position
			local a = i * 2.4
			cloud(job, p + (dir * math.cos(a) * 0.6 + side * math.sin(a) * 0.5 + UP * rng:NextNumber(-1, 0.8)) * k, 0, 1, rng:NextNumber(1.0, 1.9) * k, 0.62, (UP * rng:NextNumber(5, 10) + dir * math.cos(a) * 3.5) * k, { Color = Build.cs({ 0, deep }, { 0.55, dark }, { 1, rgb(255, 196, 120) }), Drag = 1.4, Acceleration = v3(0, 6, 0), ZOffset = 0.5 })
		end)
	end
	local ghost, eyes, neck = streakCard(job, "veil_head", 0, 0.9), streakCard(job, "veil_eyes", 0.3, 1.7), streakCard(job, "veil_thread", 0, 0.7)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local u = seg(t, BEAM + 0.24, FREE + 0.04)
		local on = u > 0 and u < 1
		local p = face.at().Position
		local up = p + (UP * (0.4 + 3.3 * u ^ 0.8) + dir * (0.5 * math.sin(t * 9) * u + 0.6 * u)) * k
		local size = (0.9 + 0.9 * u) * k
		local burn = smooth(seg(u, 0.62, 1))
		local color = deep:Lerp(rgb(255, 190, 110), burn)
		ghost(up + UP * size, up - UP * size, size * 1.35, dir * 0.12 * math.sin(t * 13) * k, 0, 1, if on then math.clamp(0.05 + (1 - seg(u, 0, 0.15)) + burn, 0, 1) else 1, color)
		eyes(up + (UP * 0.34 + dir * 0.1) * k, up + (dir * 0.1 - UP * 0.28) * k, 1.3 * k, Vector3.zero, 0, 1, if on then math.clamp(1 - seg(u, 0.12, 0.3) + seg(u, 0.6, 0.8), 0, 1) else 1, WHITE)
		neck(up, p + UP * 0.2 * k, 1.5 * k, dir * 0.4 * math.sin(t * 11) * k, 0, 1, if on then math.clamp(0.1 + burn, 0, 1) else 1, color)
		return u >= 1
	end)
	ring(job, there + UP * 0.15 * k, BEAM + 0.06, "ring_wave", 2 * k, 17 * k, 0.65, cream, 0.4, 0.12)
	ring(job, there + UP * 0.17 * k, BEAM + 0.10, "ring_wind", 1.5 * k, 12 * k, 0.75, sky, 0.3, 0.2)
	local box = Build.anchor(job.model, CFrame.new(there + UP * 1.4 * k))
	box.Size = v3(5, 2.4, 4) * k
	for i = 0, 6 do
		burst(job, box, BEAM + 0.1 + 0.2 * i, if phone then 3 else 8, "disc_glow", { Name = "Motes", EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(1.2 * k, 3.6 * k), SpreadAngle = Vector2.new(20, 20), Lifetime = NumberRange.new(0.8, 1.5), Size = Build.ns({ 0, 0 }, { 0.2, 0.15 * k, 0.06 * k }, { 1, 0 }), Color = Build.cs(cream), LightEmission = 0.6, Transparency = Build.ns({ 0, 1 }, { 0.2, 0.1 }, { 1, 1 }), ZOffset = 0.8 })
	end
	local lampA, lampB = Build.light(Build.anchor(job.model, CFrame.new(there + UP * 5 * k)), gold, 0, 22 * k), Build.light(Build.anchor(job.model, CFrame.new(at(0, 4, 0))), cream, 0, 14 * k)
	Runner.every(job, function(j: Job): boolean?
		lampA.Brightness = 1.5 * smooth(seg(j.t, BEAM, BEAM + 0.12)) * (1 - smooth(seg(j.t, FREE, FREE + 0.8)))
		lampB.Brightness = 0.9 * smooth(seg(j.t, 0.1, SHUT)) * (1 - smooth(seg(j.t, GONE, END - 0.1)))
		return false
	end)
	ring(job, at(0, 0.13, 0), STANDS - 0.02, "ring_wind", 0.8 * k, 7 * k, 0.55, cream, 0.2, 0.35)
	for i = 0, if phone then 4 else 9 do -- the wings go as feathers
		loose(at(-0.3, rng:NextNumber(3.6, 7), rng:NextNumber(-4.5, 4.5)), GONE - 0.1 + 0.04 * i, (UP * rng:NextNumber(0, 4) + dir * rng:NextNumber(-3, 3)) * k, rng:NextNumber(0.9, 1.5) * k)
	end
	Screen.kick(job, OPEN, 1.2, 0.35, heart, 70 * k)
	Screen.kick(job, BEAM, 0.9, 0.5, there, 80 * k)
end

local KINDS: { [string]: (Job, Stage) -> () } = { sand = sand, gravity = gravity, light = light }

function Forces.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local fwd = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local here = cf.Position
	local reach: number = Forces.REACH[kind]
	local there: Vector3 = ctx.target or here + fwd * reach * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		fwd = flat.Unit
	end
	there = here + fwd * math.clamp(flat.Magnitude, reach * 0.8 * k, reach * 1.6 * k)
	local side = fwd:Cross(UP)
	local function at(x: number, y: number, z: number): Vector3
		return here + (fwd * x + UP * y + side * z) * k
	end
	setFloor(job, there.Y)
	KINDS[kind](job, { k = k, at = at, there = there, dir = fwd, side = side, phone = not Quality.allows(2), rng = Random.new(ctx.seed or 5), me = limbs(ctx.character, CFrame.lookAt(here, here + fwd), k), foe = limbs(ctx.targetCharacter, CFrame.lookAt(there, here), k), ctx = ctx })
	Sounds.at(job, 0, "force_" .. kind, Build.anchor(job.model, CFrame.new(at(reach * 0.6, 3, 0))), 1, 160 * k)
end

return Forces
