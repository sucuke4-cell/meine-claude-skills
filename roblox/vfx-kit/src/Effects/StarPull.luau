--!strict
-- Star Pull (cinematic, 9.6 s, own idea; a scene of our film "The Star That Looked Back"). A boy looks into an old telescope - something looks back.
--    0.0  LOOK     quiet observatory at night, he bends to the eyepiece         warm lamp, dust
--    1.9  START    the eyepiece lights up, he jumps back
--    2.6  OPEN     a hole of stars opens at the eyepiece, papers and books lift  over the shoulder
--    4.1  PULL     his feet leave the floor, the whole room flies into the hole  from the side, then low behind him
--    6.1  INSIDE   seen from inside the hole: his face comes closer
--    6.9  GONE     he is drawn out long and thin and swallowed; the hole snaps shut
--    7.7  SILENCE  papers sink, the gears run out, only his scarf is left
-- One room, one clock: every picture is a pure function of the time (Swarm), so any moment can be shown with tools/preview/record_cutscene.py.
-- Built from parts and uploaded textures only (glow_soft, ring_thin, slash_crescent, star_field, glint_star4). No strobing: one soft flash.
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Runner, Char, Quality, Swarm, Actor, Cutscene =
	VfxKit.Build, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Swarm, VfxKit.Actor, VfxKit.Cutscene
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local LIFE = 9.6
local T = { glint = 1.1, start = 1.9, open = 2.6, wide = 3.9, side = 4.1, low = 5.35, inside = 6.1, out = 6.9, gone = 7.35, shut = 7.5, silence = 7.75 }

local v3, cfn, ang, rgb = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB
local sin, cos, pi, rad, floor, min, max = math.sin, math.cos, math.pi, math.rad, math.floor, math.min, math.max
local TAU = pi * 2
local BRASS, IRON, CREAM = rgb(196, 138, 58), rgb(50, 58, 74), rgb(214, 204, 182)
local WOOD, WOOD2 = rgb(96, 62, 42), rgb(64, 42, 32)
local WHITE, GOLD, BLUE, ICE, VIOLET = rgb(255, 244, 222), rgb(255, 190, 96), rgb(74, 128, 255), rgb(168, 208, 255), rgb(196, 118, 255)
local RED, PAPER, INK = rgb(178, 30, 36), rgb(226, 210, 170), rgb(66, 66, 84)
local BLACK = Color3.new(0, 0, 0)
local STAR = { ICE, WHITE, BLUE, ICE, GOLD, WHITE, VIOLET }
local BOOK = { rgb(98, 32, 28), rgb(28, 48, 78), rgb(46, 62, 40), rgb(128, 94, 44), rgb(58, 38, 66), rgb(28, 62, 64), rgb(150, 134, 104) }
local BALL, CYL = Enum.PartType.Ball, Enum.PartType.Cylinder
local UP = ang(0, 0, pi / 2) -- a cylinder's axis is X; UP stands it on the floor

local TILT = 0.66 -- how steep the telescope points to the sky
local PIVOT = v3(0, 7.7, -1)
local AIM = v3(0, sin(TILT), -cos(TILT)) -- along the tube, to the sky
local EYE = PIVOT - AIM * 5.05 -- the eyepiece = the middle of the hole
local OUT = -AIM -- out of the eyepiece, towards him
local HOLE = CFrame.lookAt(EYE, EYE - OUT) -- +Z looks at him, XY = the disc

local function hash(i: number, s: number): number
	local x = sin(i * 127.1 + s * 311.7 + 1.3) * 43758.5453
	return x - floor(x)
end
local function sg(i: number, s: number): number
	return hash(i, s) * 2 - 1
end
local function seg(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function ease(k: number): number
	return k * k * (3 - 2 * k)
end
local function io(t: number, a: number, b: number): number
	return ease(seg(t, a, b))
end
local function out(k: number): number
	return 1 - (1 - k) ^ 3
end
local function mix(a: number, b: number, k: number): number
	return a + (b - a) * k
end

local function build(job: Job, ctx: Ctx, _kit: any)
	local character = ctx.character
	local here = if ctx.cf then ctx.cf else CFrame.identity
	local V = Char.feet(here, character).Position + v3(0, 5000, 0) -- the observatory: far above the map, inside Cutscene's black walls
	local W = cfn(V)
	local q = Quality.level
	local density = if q <= 1 then 0.45 elseif q == 2 then 0.78 else 1.1
	local function N(n: number): number
		return floor(n * density + 0.5)
	end

	local cut = Cutscene.begin(job, character)
	local actor = if character then Actor.new(character, job.model) else nil
	local H = Char.rootHeight(character)
	local sw = Swarm.new(job.model, if q <= 1 then 460 elseif q == 2 then 680 else 930)
	job.data.cut, job.data.swarm, job.data.actor = cut, sw, actor

	local lampPart = Build.anchor(job.model, W)
	local lamp = Instance.new("PointLight")
	lamp.Shadows = false
	lamp.Parent = lampPart
	local function light(at: Vector3, color: Color3, power: number, range: number)
		lampPart.CFrame = W * cfn(at)
		lamp.Color, lamp.Brightness, lamp.Range = color, power, min(range, 60)
	end

	------------------------------------------------------------------ the observatory (stands still, made once)
	local M = { plain = Enum.Material.SmoothPlastic, brick = Enum.Material.Brick, planks = Enum.Material.WoodPlanks, wood = Enum.Material.Wood, metal = Enum.Material.Metal, neon = Enum.Material.Neon }
	local function put(cf: CFrame, size: Vector3, color: Color3, material: Enum.Material?, shape: Enum.PartType?): Part
		local p = Build.part(job.model, W * cf, size, { Material = material or M.plain, Color = color })
		if shape then
			p.Shape = shape
		end
		return p
	end
	local R, WALL, SIDES = 15, 9, if q <= 1 then 14 elseif q == 2 then 20 else 24
	local wide = 2 * R * math.tan(pi / SIDES) + 0.15
	put(cfn(0, -0.5, 0), v3(32, 1, 32), rgb(80, 54, 38), M.planks)
	for i, r in { 5.9, 5.6, 4.5, 4.4 } do -- brass inlay in the floor
		put(cfn(0, 0.012 * i, 3) * UP, v3(0.05, r * 2, r * 2), if i % 2 == 1 then BRASS else rgb(84, 56, 40), if i % 2 == 1 then M.metal else M.wood, CYL)
	end
	for i = 1, 12 do
		put(cfn(0, 0.07, 3) * ang(0, i / 12 * TAU, 0) * cfn(0, 0, -5), v3(if i % 3 == 0 then 0.22 else 0.1, 0.05, if i % 3 == 0 then 1.6 else 0.9), BRASS, M.metal)
	end
	for i = 0, SIDES - 1 do
		local a = cfn(0, 0, 0) * ang(0, (i + 0.5) / SIDES * TAU, 0) -- looks at the wall: -Z
		local tone = 0.9 + hash(i, 1) * 0.2
		put(a * cfn(0, 6, -R - 0.4), v3(wide, 6.1, 0.8), Color3.new(0.20 * tone, 0.22 * tone, 0.28 * tone), M.brick)
		put(a * cfn(0, 1.5, -R - 0.25), v3(wide, 3, 0.8), WOOD2, M.wood)
		put(a * cfn(0, 3.05, -R + 0.05), v3(wide, 0.2, 0.5), WOOD, M.wood)
		put(a * cfn(0, 9.05, -R + 0.1), v3(wide, 0.45, 0.6), IRON, M.metal)
		put(a * cfn(0, 8.6, -R + 0.2), v3(wide, 0.1, 0.2), BRASS, M.metal)
		if q >= 2 then
			put(a * cfn(0, 1.6, -R + 0.2), v3(1.9, 1.8, 0.1), WOOD, M.wood)
			if i % 2 == 0 then -- single stones stand out of the wall
				for k = 1, 3 do
					local g = 0.17 + hash(i * 3 + k, 2) * 0.09
					put(a * cfn(sg(i * 3 + k, 3) * 1.4, 3.6 + hash(i * 3 + k, 4) * 4.4, -R + 0.05), v3(0.95, 0.44, 0.2), Color3.new(g, g * 1.04, g * 1.2))
				end
			end
		end
		local slit = i == 0 or i == SIDES - 1 -- the dome is open where the telescope looks out
		if not slit then
			for tier = 1, 2 do
				local b = if tier == 1 then 0.36 else 0.98
				local s = R * 0.66
				put(a * cfn(0, WALL + sin(b) * R, -cos(b) * R) * ang(b, 0, 0), v3(wide * cos(b - 0.3) + 0.1, s, 0.3), rgb(52, 60, 78), M.metal)
				if q <= 1 then
					continue
				end
				put(a * cfn(wide / 2 * cos(b), WALL + sin(b) * R, -cos(b) * R + 0.3) * ang(b, 0, 0), v3(0.2, s, 0.3), rgb(34, 40, 54), M.metal)
			end
		end
	end
	for i = 1, if q <= 1 then 18 else 40 do -- the real night behind the slit
		local s = 0.12 + hash(i, 5) ^ 4 * 0.4
		put(cfn(sg(i, 6) * 16, 11 + hash(i, 7) * 26, -34), v3(s, s, s), STAR[i % 7 + 1], M.neon)
	end

	-- telescope (its own axes: +Y along the tube to the sky)
	local TUBE = cfn(PIVOT) * ang(-(pi / 2 - TILT), 0, 0)
	local function tube(y: number, length: number, d: number, color: Color3, material: Enum.Material?)
		put(TUBE * cfn(0, y, 0) * UP, v3(length, d, d), color, material, CYL)
	end
	tube(-0.5, 5, 1.24, CREAM)
	tube(5.6, 6.6, 1.6, CREAM)
	for _, r in { { -3, 0.35, 1.44 }, { -1.2, 0.16, 1.38 }, { 1.9, 0.24, 1.46 }, { 2.5, 0.3, 1.8 }, { 5.2, 0.16, 1.74 }, { 8.4, 0.4, 1.86 }, { 9.4, 1.5, 2.06 }, { 10.1, 0.18, 2.24 } } do
		tube(r[1], r[2], r[3], BRASS, M.metal)
	end
	for _, r in { { -3.35, 0.8, 1.02 }, { -4.0, 0.9, 0.72 }, { -4.55, 0.3, 0.86 }, { -4.8, 0.3, 0.44 } } do
		tube(r[1], r[2], r[3], BRASS, M.metal)
	end
	tube(-4.98, 0.16, 0.7, rgb(22, 20, 24))
	for i = 1, 14 do -- grip on the eyepiece
		put(TUBE * ang(0, i / 14 * TAU, 0) * cfn(0, -4.0, 0.37), v3(0.05, 0.6, 0.06), rgb(236, 190, 110), M.metal)
	end
	put(TUBE * cfn(0, -0.4, 1.02) * UP, v3(3.4, 0.34, 0.34), BRASS, M.metal, CYL)
	put(TUBE * cfn(0, 1.4, 1.02) * UP, v3(0.5, 0.48, 0.48), BRASS, M.metal, CYL)
	for _, y in { -1.4, 0.8 } do
		put(TUBE * cfn(0, y, 0.75), v3(0.12, 0.14, 0.7), IRON, M.metal)
	end
	for _, s in { -1, 1 } do
		put(TUBE * cfn(s * 0.72, -3.7, 0), v3(0.16, 0.42, 0.42), BRASS, M.metal, CYL)
	end
	-- pier
	for _, r in { { 0.14, 0.28, 3.8 }, { 0.42, 0.3, 2.9 }, { 0.8, 0.5, 2.1 }, { 3, 4.6, 1.3 }, { 5.45, 0.4, 1.7 } } do
		put(cfn(0, r[1], -1) * UP, v3(r[2], r[3], r[3]), IRON, M.metal, CYL)
	end
	for i = 1, 8 do
		put(cfn(0, 0.34, -1) * ang(0, i / 8 * TAU, 0) * cfn(0, 0, -1.65) * UP, v3(0.14, 0.24, 0.24), BRASS, M.metal, CYL)
	end
	for _, s in { -1, 1 } do
		put(cfn(s * 1.12, 6.75, -1), v3(0.34, 2.8, 1.1), IRON, M.metal)
		put(cfn(s * 1.35, 7.7, -1), v3(0.3, 0.84, 0.84), BRASS, M.metal, CYL)
	end

	-- desk with lamp
	local DESK = cfn(-7, 0, 4.4) * ang(0, 0.75, 0)
	put(DESK * cfn(0, 3, 0), v3(6, 0.24, 3), rgb(122, 82, 56), M.wood)
	put(DESK * cfn(0, 2.65, 0), v3(5.7, 0.5, 2.7), WOOD2, M.wood)
	for _, x in { -2.1, 2.1 } do
		put(DESK * cfn(x, 1.3, 0), v3(1.5, 2.5, 2.6), WOOD2, M.wood)
		for i = 0, 2 do
			put(DESK * cfn(x, 0.55 + i * 0.78, 1.33), v3(1.3, 0.68, 0.1), WOOD, M.wood)
			put(DESK * cfn(x, 0.55 + i * 0.78, 1.42), v3(0.16, 0.16, 0.16), BRASS, M.metal, BALL)
		end
	end
	put(DESK * cfn(-0.3, 3.14, 0.15), v3(2.7, 0.03, 2.5), rgb(20, 42, 82))
	for _, r in { 1.1, 0.75, 0.4 } do
		put(DESK * cfn(-0.3, 3.17 - r * 0.012, 0.15) * UP, v3(0.02, r * 2.05, r * 2.05), rgb(196, 188, 158), M.plain, CYL)
		put(DESK * cfn(-0.3, 3.172 - r * 0.012, 0.15) * UP, v3(0.02, r * 2, r * 2), rgb(20, 42, 82), M.plain, CYL)
	end
	put(DESK * cfn(-2.3, 3.17, -0.7) * UP, v3(0.1, 0.95, 0.95), BRASS, M.metal, CYL)
	put(DESK * cfn(-2.3, 3.9, -0.7) * UP, v3(1.5, 0.1, 0.1), BRASS, M.metal, CYL)
	put(DESK * cfn(-2.3, 4.75, -0.5) * UP, v3(0.4, 1, 1), rgb(18, 96, 64), M.plain, CYL)
	put(DESK * cfn(-2.3, 4.53, -0.5) * UP, v3(0.06, 0.86, 0.86), rgb(255, 214, 140), M.neon, CYL)
	-- shelves on the wall; some books sit loose (they fly later)
	for k, a0 in { 0.62, 1.25, 2.6, -2.4 } do
		if q >= 2 or k == 2 or k == 4 then
			local S = ang(0, a0, 0) * cfn(0, 0, -13.9)
			for _, s in { -1, 1 } do
				put(S * cfn(s * 2.4, 3.7, 0), v3(0.2, 7.4, 1.3), WOOD2, M.wood)
			end
			put(S * cfn(0, 3.7, -0.55), v3(4.8, 7.4, 0.1), rgb(38, 26, 22), M.wood)
			for f = 0, 4 do
				put(S * cfn(0, 0.2 + f * 1.8, 0), v3(4.8, 0.14, 1.2), WOOD, M.wood)
				if f < 4 then
					local x = -2.2
					local n = k * 40 + f * 11
					while x < 2 do
						n += 1
						local w = (0.22 + hash(n, 11) * 0.3) * (if q >= 3 then 1 elseif q == 2 then 1.3 else 2)
						local h = 0.95 + hash(n, 12) * 0.5
						if hash(n, 14) > 0.16 then
							put(S * cfn(x + w / 2, 0.28 + f * 1.8 + h / 2, 0.05) * ang(0, 0, if hash(n, 15) > 0.86 then 0.14 else 0), v3(w * 0.92, h, 0.85), BOOK[n % 7 + 1])
						end
						x += w
					end
				end
			end
		end
	end
	-- globe of the stars
	put(cfn(7.6, 0.2, 1.4) * UP, v3(0.4, 2, 2), WOOD, M.wood, CYL)
	put(cfn(7.6, 1.1, 1.4) * UP, v3(1.6, 0.4, 0.4), WOOD, M.wood, CYL)
	put(cfn(7.6, 3.4, 1.4), v3(2.7, 2.7, 2.7), rgb(20, 44, 92), M.plain, BALL)
	for i = 1, 22 do
		put(cfn(7.6, 3.4, 1.4) * ang(0, i / 22 * TAU, 0) * cfn(0, 0, -1.6), v3(0.47, 0.12, 0.14), BRASS, M.metal)
	end
	for i = 1, if q <= 1 then 0 else 20 do
		local d = v3(sg(i, 21), sg(i, 22), sg(i, 23)).Unit
		put(cfn(v3(7.6, 3.4, 1.4) + d * 1.34), v3(0.09, 0.09, 0.09), GOLD, M.neon)
	end

	------------------------------------------------------------------ helpers that draw one moment
	local function P(cf: CFrame, size: Vector3, color: Color3, tr: number?, lit: boolean?, shape: Enum.PartType?)
		sw:bar(W * cf, size, color, tr or 0, lit, shape)
	end
	local function near(p: Vector3): number -- distance to the camera (things right in front of the lens are left out)
		return (V + p - cut.state.pos).Magnitude
	end
	local heroAt = v3(0, 4, 5)
	local function hides(p: Vector3, room: number): boolean -- between the lens and him?
		local from = cut.state.pos - V
		local line = heroAt - from
		local k = (p - from):Dot(line) / line:Dot(line)
		return k > 0 and k < 0.98 and (from + line * k - p).Magnitude < room
	end
	local function opened(t: number): number -- how far the hole is open, 0..1
		return io(t, T.open, T.wide) * (1 - seg(t, T.gone, T.shut) ^ 2)
	end

	-- two big gears on the pier: they run faster while the hole is open
	local function gears(t: number)
		local turn = t * 0.25 + max(0, min(t, T.shut) - T.open) ^ 2 * 0.35 + (if t > T.shut then (1 - math.exp(-(t - T.shut) * 1.6)) * 2.1 else 0)
		for g = 1, 2 do
			local r, n = if g == 1 then 1.5 else 0.55, if g == 1 then 30 else 12
			local at = cfn(1.75, if g == 1 then 7.7 else 5.5, if g == 1 then -1 else -0.75) * ang(if g == 1 then turn else -turn * r * 5, 0, 0)
			for i = 1, n do
				local a = at * ang(i / n * TAU, 0, 0)
				P(a * cfn(0, r, 0), v3(0.24, 0.2, TAU * r / n * 1.08), BRASS, 0, true)
				P(a * cfn(0, r + 0.16, 0), v3(0.24, 0.18, TAU * r / n * 0.5), rgb(226, 170, 84), 0, true)
			end
			for i = 1, 3 do
				P(at * ang(i / 3 * pi, 0, 0), v3(0.12, r * 2, 0.13), BRASS, 0, true)
			end
		end
	end

	-- the hole: black disc, white-gold rim, blue arms that turn; everything lies tilted in space
	local function hole(t: number, k: number)
		if k <= 0.004 then
			return
		end
		local r = 0.16 + 1.02 * k + 0.12 * k * seg(t, T.side, T.out) -- radius of the black
		local spin = -t * 2.6
		P(HOLE * cfn(0, 0, 0.03) * ang(0, pi / 2, 0), v3(0.05, r * 2, r * 2), BLACK, 0, false, CYL)
		sw:flat(W * HOLE * cfn(0, 0, -0.10), r * 9.5, BLUE, 0.6, "glow_soft", 1.1)
		sw:flat(W * HOLE * cfn(0, 0, -0.06), r * 5.2, ICE, 0.3, "glow_soft", 1.2)
		sw:flat(W * HOLE * cfn(0, 0, -0.03), r * 3.5, GOLD, 0.05, "glow_soft", 1.7)
		sw:flat(W * HOLE * cfn(0, 0, 0.05), r * 2.42, WHITE, 0.05, "ring_thin", 1.8)
		sw:flat(W * HOLE * cfn(0, 0, 0.06), r * 2.75, GOLD, 0.25, "ring_thin", 1.3)
		for layer = 1, 3 do -- arms: crescents, each one a little turned inwards
			local n = 4 + layer
			local rr = r * ({ 1.35, 1.95, 2.7 })[layer]
			for i = 1, n do
				local a = HOLE * ang(0, 0, spin * (1.25 - layer * 0.25) + i / n * TAU + layer) * cfn(0, rr * 0.62, 0.02 * layer - 0.04) * ang(0, 0, 0.42)
				sw:flat(W * a, rr * 2.3, if layer == 1 then WHITE:Lerp(GOLD, 0.45) elseif layer == 2 then ICE else BLUE, ({ 0.45, 0.6, 0.62 })[layer], "slash_crescent", 1)
			end
		end
		-- fine strokes along log spirals: they carry the eye round
		local arms, long = 7, N(15)
		for a = 1, arms do
			for j = 1, long do
				local f = (j + hash(a * 31 + j, 31)) / long
				local rr = r * (1.06 + f ^ 1.5 * 3.1)
				local th = spin * (1.3 - f * 0.5) + a / arms * TAU - math.log(rr / r) * 2.1
				local tone = if f < 0.25 then WHITE elseif f < 0.5 then ICE else BLUE
				P(HOLE * ang(0, 0, th) * cfn(0, rr, f * f * 0.9 * k) * ang(0, 0, -0.42), v3(rr * 0.34, 0.012 + 0.02 * (1 - f), 0.012), tone, 0.15 + f * 0.5)
			end
		end
	end

	-- way of a star or thing into the hole: u = 0 far out .. 1 swallowed
	local function way(u: number, a: number, z: number, k: number): Vector3
		local rr = (0.25 + 9 * (1 - u) ^ 1.7) * k
		local an = a * TAU + 3.2 * u * u
		return (HOLE * cfn(cos(an) * rr, sin(an) * rr, (0.1 + 9 * (1 - u) ^ 1.3 * (0.3 + z)) * k)).Position
	end
	local function stars(t: number, k: number, much: number)
		if k <= 0.01 then
			return
		end
		local n = N(150 * much)
		for i = 1, n do
			local z = hash(i, 43)
			local u = (hash(i, 41) + t * (0.34 + 0.3 * z)) % 1
			local p = way(u, hash(i, 42), z, k)
			local d = near(p)
			if p.Y > 0.05 and d > 1.6 then
				local s = (0.016 + hash(i, 44) ^ 6 * 0.075) * (0.45 + d * 0.065)
				P(cfn(p) * ang(i, i * 2, 0), v3(s, s, s), STAR[i % 7 + 1], max(1 - u * 9, (u - 0.72) * 3.6, 0))
			end
		end
		for i = 1, N(215 * much) do -- the fast ones are lines
			local z = hash(i, 53)
			local u = (hash(i, 51) + t * (0.42 + 0.4 * z)) % 1
			local p1, p2 = way(u, hash(i, 52), z, k), way(min(u + 0.03 + 0.05 * hash(i, 54), 1), hash(i, 52), z, k)
			local d = near(p1)
			if p1.Y > 0.05 and d > 2.2 then
				sw:line(V + p1, V + p2, 0.006 + d * 0.0011, STAR[i % 7 + 1], max(1 - u * 5, 0.2 + 0.35 * z, (u - 0.72) * 3.4))
			end
		end
		for i = 1, if q <= 1 then 6 else 16 do -- clouds of tiny stars: one picture each
			local u = (i / 16 + t * 0.4) % 1
			local p = way(u, hash(i, 62), 0.4 + 0.5 * hash(i, 63), k)
			local far = seg(near(p), 4, 8) -- never a blurred spot in front of the lens
			sw:glow(V + p, (1.2 + 7 * (1 - u)) * k, if i % 3 == 0 then WHITE else ICE, 1 - 0.8 * far + 0.7 * max(1 - u * 5, (u - 0.8) * 5, 0), "star_field", 0, 2)
		end
	end

	-- loose things: lie still, lift, circle into the hole; what is still outside when it shuts sinks to the floor
	type Path = (t: number) -> (CFrame?, number)
	local function loose(i: number, home: CFrame, start: number, travel: number): Path
		local a0 = hash(i, 71)
		local from = home.Position
		local rel = HOLE:PointToObjectSpace(from)
		local r0, th0, z0 = math.sqrt(rel.X ^ 2 + rel.Y ^ 2), math.atan2(rel.Y, rel.X), rel.Z
		local function fly(t: number): (Vector3, CFrame, number)
			local u = seg(t, start, start + travel)
			local e = u * u * (1.6 - 0.6 * u)
			local rr, th = r0 * (1 - e) ^ 1.15, th0 + e * (3 + a0 * 2.4)
			local p = (HOLE * cfn(cos(th) * rr, sin(th) * rr, z0 * (1 - e) ^ 0.9)).Position + v3(0, sin(min(u * 2.4, 1) * pi) * 0.9, 0)
			return v3(p.X, max(p.Y, 0.06), p.Z), ang(u * u * 7 * sg(i, 72), u * 5 * sg(i, 73), u * u * 8 * sg(i, 74)), u
		end
		return function(t: number): (CFrame?, number)
			if t <= start then
				local tremble = 0.03 * seg(t, start - 0.7, start)
				return home * ang(math.noise(t * 16, i) * tremble * 3, 0, math.noise(t * 16, i + 9) * tremble * 3) * cfn(0, tremble, 0), 1
			end
			local p, turn, u = fly(min(t, T.gone))
			if u >= 1 then
				return nil, 0
			end
			if t > T.gone then
				local s = t - T.gone
				local high = p.Y - 0.05 - hash(i, 75) * 0.05
				local fall = min(1, (s * (1.1 + a0) * 1.7) ^ 1.2 / max(high, 0.2)) -- paper sinks, swinging
				local swing = sin(s * 4 + i) * (1 - fall)
				return cfn(p.X + swing * 0.5, mix(p.Y, p.Y - high, fall), p.Z + swing * 0.3) * (turn * home.Rotation):Lerp(ang(0, i * 1.7, 0), ease(fall)) * ang(swing * 0.4, 0, swing * 0.5), 1
			end
			return cfn(p) * turn * home.Rotation, if u > 0.75 then 1 - (u - 0.75) * 3.2 else 1
		end
	end
	local papers: { Path }, books: { Path } = {}, {}
	for i = 1, N(34) do
		local home: CFrame
		if i <= 9 then
			home = DESK * cfn(sg(i, 81) * 2.3, 3.17 + i * 0.012, sg(i, 82) * 1.1) * ang(0, i * 1.3, 0)
		else
			local a, r = hash(i, 83) * TAU, 2.4 + hash(i, 84) * 5.5
			home = cfn(cos(a) * r, 0.1 + (i % 6) * 0.01, 4.5 + sin(a) * r * 0.8) * ang(0, i * 1.7, 0)
		end
		papers[i] = loose(i, home, 2.75 + hash(i, 85) * 3.6, 1.15 + hash(i, 86) * 0.9)
	end
	for i = 1, N(13) do
		local home = if i <= 5 then DESK * cfn(2.1, 3.12 + i * 0.24 - 0.1, -0.7) * ang(0, sg(i, 87) * 0.25, 0) else cfn(({ -4.4, 4.8, -3.6, 5.6, 3.4, -5.4, 4.2, -2.8 })[i - 5], 0.15 + (i % 2) * 0.26, ({ 8.4, 6.2, 8.9, 6.9, 9.2, 7.6, 6.4, 9.6 })[i - 5]) * ang(0, i * 2.1, 0)
		books[i] = loose(i + 50, home, 3.3 + (if i <= 5 then (5 - i) * 0.33 else hash(i, 88) * 2.4), 1.35 + hash(i, 89) * 0.6)
	end
	local function things(t: number)
		for i, path in papers do
			local cf, s = path(t)
			if cf and near(cf.Position) > 3.4 and not hides(cf.Position, 1.5) then
				P(cf, v3(0.84, 0.025, 1.1) * s, if i % 4 == 0 then rgb(204, 214, 228) else PAPER, 0, true)
				if s > 0.6 then -- a drawing: ring and lines
					P(cf * cfn(0.1, 0.016, -0.22) * UP, v3(0.01, 0.42, 0.42), INK, 0, true, CYL)
					P(cf * cfn(0.1, 0.018, -0.22) * UP, v3(0.012, 0.36, 0.36), PAPER, 0, true, CYL)
					P(cf * cfn(0, 0.016, 0.28), v3(0.6, 0.01, 0.04), INK, 0, true)
					P(cf * cfn(-0.08, 0.016, 0.4), v3(0.44, 0.01, 0.04), INK, 0, true)
				end
			end
		end
		for i, path in books do
			local cf, s = path(t)
			if cf and near(cf.Position) > 4 and not hides(cf.Position, 2) then
				local open = if t > T.open + 0.8 and s < 1 then 0.4 else 0
				P(cf * cfn(0, 0.1, 0) * ang(0, 0, open), v3(1.05, 0.05, 1.4) * s, BOOK[i % 7 + 1], 0, true)
				P(cf * cfn(0, -0.1, 0), v3(1.05, 0.05, 1.4) * s, BOOK[i % 7 + 1], 0, true)
				P(cf, v3(0.98, 0.16, 1.32) * s, rgb(232, 222, 196), 0, true)
			end
		end
	end
	local function dust(t: number) -- quiet air: a few motes in the lamp light
		for i = 1, N(46) do
			local p = v3(sg(i, 91) * 7, (hash(i, 92) * 8 + t * 0.12 * sg(i, 95)) % 8 + 0.3, 1 + hash(i, 93) * 8)
			P(cfn(p + v3(sin(t * 0.5 + i), 0, cos(t * 0.4 + i)) * 0.3), v3(0.03, 0.03, 0.03), GOLD, 0.35 + 0.3 * sin(t + i))
		end
	end

	------------------------------------------------------------------ he
	local hero, big = CFrame.identity, Vector3.one
	local function pose(root: CFrame, turns: { [string]: CFrame }, scale: Vector3?)
		hero, big = root, scale or Vector3.one
		heroAt = root * v3(0, 0.9 * big.Y, 0)
		if actor then
			actor:pose(W * root, turns, scale)
		end
	end
	local function rx(d: number): CFrame
		return ang(rad(d), 0, 0)
	end
	local STAND = 5.35 -- where he lands after the jump
	local function him(t: number)
		if t < T.open then -- bends to the eyepiece, then jumps back
			local lean = io(t, 0.15, 0.95)
			local j = out(seg(t, T.start, T.start + 0.42))
			local hop = sin(seg(t, T.start, T.start + 0.4) * pi) * 0.42
			pose(cfn(0, H + hop, mix(4.55, STAND, j)) * rx(mix(-7 * lean, 11, j)), {
				Neck = rx(mix(-6 * lean, -8, j)),
				RightShoulder = ang(rad(mix(68 * lean, 104, j)), 0, rad(mix(-14 * lean, 34, j))), LeftShoulder = ang(rad(mix(60 * lean, 92, j)), 0, rad(mix(12 * lean, -38, j))),
				RightHip = rx(mix(7 * lean, 22, j)), LeftHip = rx(mix(7 * lean, -30, j)),
			})
		elseif t < T.side then -- stands against the pull: leans back, feet stay where they are
			local k = io(t, T.open, T.side)
			local shake = sin(t * 21) * 2.5 * k
			local tip = mix(11, 24, sin(k * pi * 0.62))
			-- turn about the heels, so nothing slides
			local feet = cfn(0, 0, STAND)
			pose(feet * rx(tip) * cfn(0, H, 0), {
				Neck = rx(-8 - 6 * k), RightShoulder = ang(rad(104 + 14 * k + shake), 0, rad(34 - 16 * k)), LeftShoulder = ang(rad(92 + 22 * k - shake), 0, rad(-38 + 14 * k)),
				RightHip = rx(22 - 30 * k), LeftHip = rx(-30 + 34 * k),
			})
		else
			local lift = io(t, T.side, 5.0)
			local th = mix(rad(-24), rad(74), lift) -- from leaning back to flying head first
			local near2 = seg(t, 5.2, T.out) ^ 1.6
			local gone = seg(t, T.out, T.gone)
			local s = 1 - 0.95 * ease(seg(gone, 0.25, 1))
			local long = 1 + 0.10 * near2 + 0.95 * ease(seg(gone, 0, 0.6))
			local wob = sin(t * 13) * (0.35 + 0.65 * lift)
			local dir = v3(0, cos(th), -sin(th)) -- feet -> head
			local mouth = EYE + OUT * 0.1
			local headAt = v3(0.12 * sin(t * 5), mix(4.25, 4.75, lift) + 0.14 * sin(t * 7) * lift, mix(7.1, 6.5, lift)):Lerp(EYE + v3(0, -0.35, 3.1), near2):Lerp(mouth, ease(gone))
			local root = headAt - dir * 1.6 * s * long
			if t >= T.gone then
				pose(cfn(0, 60000, 0), {})
				return
			end
			pose(cfn(root) * ang(-th, 0, 0) * ang(0, 0.16 * sin(t * 3.1), 0), {
				Neck = ang(rad(mix(-8, 40, lift) + 28 * io(t, 5.8, 6.2)), rad(7 * sin(t * 4)), 0),
				RightShoulder = ang(rad(mix(118, 158, lift) + wob * 9), 0, rad(mix(18, 24, lift))), -- one hand to the front ...
				LeftShoulder = ang(rad(mix(114, 36, io(t, 4.7, 5.5)) - wob * 14), 0, rad(-30 - 26 * lift)), -- ... one reaches back for the desk
				RightHip = ang(rad(-8 - 14 * lift + wob * 13), 0, rad(8)), LeftHip = ang(rad(4 - 18 * lift - wob * 13), 0, rad(-8)),
			}, v3(s, s * long, s))
		end
	end
	-- red scarf: the wind shows in it first, and it is all that stays
	local function scarf(t: number)
		local n = 9
		if t >= T.gone then
			local s = t - T.gone
			local fall = min(1, (s * 0.62) ^ 1.3)
			local at = v3(0.35 + sin(s * 3) * 0.5 * (1 - fall), mix(EYE.Y - 0.5, 0.18, fall), 4.2 - 1.1 * fall)
			local last = at
			for i = 1, n * 2 do
				local x = i * 0.27
				local wave = sin(i * 0.8 + s * 5 * (1 - fall))
				local p = at + v3(x * 0.72 - 1.6, mix(-math.abs(x - 2.4) * 0.5 + wave * 0.18, 0.05 + 0.05 * wave, fall), wave * mix(0.25, 0.42, fall) + 0.16 * x)
				p = v3(p.X, max(p.Y, 0.16), p.Z)
				if i > 1 then
					sw:bar(CFrame.lookAt(V + (p + last) / 2, V + p), v3(0.46, 0.13, (p - last).Magnitude * 1.12), RED, 0, true)
				end
				last = p
			end
			return
		end
		local chest = hero * cfn(0, 1.02 * big.Y, 0)
		P(chest, v3(1.5 * big.X, 0.42 * big.X, 1.36 * big.Z), RED, 0, true)
		P(chest * cfn(0, 0.2 * big.X, 0), v3(1.34 * big.X, 0.3 * big.X, 1.24 * big.Z), rgb(206, 44, 46), 0, true)
		local pull = max(io(t, T.start, T.start + 0.3) * 0.25, io(t, T.open, 3.6))
		for side = 1, 2 do
			local last = (chest * cfn((if side == 1 then 0.42 else 0.12) * big.X, -0.05, (if t < T.open then 0.7 else -0.72) * big.Z)).Position
			local down = v3(0, -1, 0.12)
			for i = 1, if side == 1 then n else n - 3 do
				local suck = (EYE - last)
				local dir = (down * (1 - pull) + (if suck.Magnitude > 0.3 then suck.Unit else OUT) * pull * 1.4 + v3(sin(t * 11 - i * 0.9 + side) * 0.34, cos(t * 9 - i * 0.8) * 0.3, 0) * pull).Unit
				local p = last + dir * 0.3 * big.X * (1 + 0.4 * pull)
				if (EYE - p).Magnitude > 0.5 then
					sw:bar(CFrame.lookAt(V + (p + last) / 2, V + p), v3(0.44 * big.X, 0.12 * big.X, (p - last).Magnitude * 1.12), if i % 3 == 0 then rgb(226, 214, 186) else RED, 0, true)
				end
				last = p
			end
		end
	end

	------------------------------------------------------------------ light and camera
	local function world(t: number)
		local k = opened(t)
		local dark = seg(t, T.gone, T.silence)
		local cold = rgb(20, 24, 40):Lerp(rgb(13, 18, 38), k):Lerp(rgb(13, 18, 34), dark)
		cut:mood({ void = rgb(3, 4, 10), ambient = cold, brightness = mix(0.55, 0.22, k), clock = 0.5 }, "observatory")
		if t < T.start then
			local g = seg(t, T.glint, T.start)
			light((DESK * v3(-1.2, 5.2, 0.4)):Lerp(v3(2.4, 5.4, 4.6), 0.55), rgb(255, 188, 110), 2.1 - 0.5 * g, 26)
		elseif t < T.open then
			light(EYE + OUT * 0.5 + v3(0.5, 0.3, 0), GOLD, 1.7, 17)
		elseif t >= T.inside and t < T.out then
			light(EYE + v3(1.6, 1.4, 1.2), ICE:Lerp(WHITE, 0.4), 1.7, 18)
		elseif t < T.gone then
			light(EYE + OUT * 2.2 + v3(0.6, 1.2, 0), ICE:Lerp(WHITE, 0.35), mix(1.9, 2.5, k), 26)
		else
			light(EYE + OUT * 2.4 + v3(1.5, 1.6, 0), rgb(150, 184, 255), mix(3, 1.35, dark), 26)
		end
	end
	local function camera(t: number)
		local function shot(p: Vector3, at: Vector3, fov: number, roll: number?, shake: number?)
			cut:shot(V + p, V + at, fov, roll, shake)
		end
		if t < T.start then
			local k = ease(seg(t, 0, T.start))
			shot(v3(mix(5.2, 3.5, k), mix(4.6, 5.0, k), mix(3.6, 2.6, k)), v3(0, mix(4.5, 4.75, k), 3.75), mix(44, 36, k), -1)
		elseif t < T.open then
			local k = out(seg(t, T.start, T.open))
			shot(v3(2.0, 5.2, mix(1.5, 1.9, k)), v3(0.1, 4.75, 5), mix(40, 46, k), 2, 0.03)
		elseif t < T.side then
			local k = seg(t, T.open, T.side)
			shot(v3(mix(-3.3, -2.7, k), mix(6.4, 6.0, k), mix(10.2, 9.4, k)), v3(0.35, 4.35, 2.6), 50, mix(0, -3, k), 0.05 * k)
		elseif t < T.low then
			local k = seg(t, T.side, T.low)
			shot(v3(mix(9.4, 8.2, k), mix(3.4, 4.0, k), mix(8.8, 7.8, k)), v3(0, 4.35, mix(5.0, 4.5, k)), mix(54, 50, k), mix(2, 5, k), 0.05)
		elseif t < T.inside then
			local k = seg(t, T.low, T.inside)
			shot(v3(mix(5.4, 4.9, k), mix(1.3, 1.7, k), mix(13.6, 12.8, k)), v3(0.4, 4.3, 4.4), 50, mix(-4, -9, k), 0.05)
		elseif t < T.out then
			local k = seg(t, T.inside, T.out)
			shot(EYE + v3(0, 0.05, 0.75), (EYE + v3(0, -0.3, 4.6)):Lerp(heroAt + v3(0, 0.55, 0), 0.6 * k), mix(60, 66, k), mix(-6, 8, k), 0.03)
		elseif t < T.silence then
			local k = seg(t, T.out, T.silence)
			shot(v3(mix(8.6, 8.0, k), mix(5.0, 4.8, k), mix(8.6, 8.0, k)), v3(0, 4.3, mix(4.9, 4.3, k)), mix(50, 46, k), 4 * (1 - k), 0.06 * (1 - k))
		else
			local k = ease(seg(t, T.silence, LIFE))
			shot(v3(mix(4.6, 3.6, k), mix(3.4, 2.9, k), mix(13, 11.4, k)), v3(0, mix(2.9, 2.35, k), 2.8), 50, 1)
		end
	end
	local function inside(t: number) -- the edge of the hole around the lens
		local k = seg(t, T.inside, T.out)
		for ring = 1, 3 do
			local rr = ({ 1.12, 1.2, 1.36 })[ring]
			for i = 1, 56 do
				local a = cfn(EYE + v3(0, -0.07, 2.1)) * ang(0, 0, i / 56 * TAU + t * ({ 1.6, -1.1, 0.7 })[ring])
				local w = 0.008 + 0.014 * (0.5 + 0.5 * sin(i * 1.9 + ring))
				P(a * cfn(0, rr + 0.02 * sin(i * 3 + t * 9), 0), v3(TAU * rr / 56 * 1.05, w, 0.02), ({ WHITE, GOLD, BLUE })[ring], 0.05 + 0.2 * (ring - 1))
			end
		end
		for i = 1, N(120) do -- strokes that rush past the lens
			local u = (hash(i, 101) + t * (0.9 + hash(i, 102))) % 1
			local a, rr = hash(i, 103) * TAU, 0.95 + 2.8 * hash(i, 104)
			local z = mix(11, 1.5, u)
			local p = EYE + v3(cos(a) * rr, sin(a) * rr, z)
			if p.Y > 0.1 then
				sw:line(V + p, V + p + v3(0, 0, 0.5 + 1.4 * u), 0.006 + 0.009 * hash(i, 105), STAR[i % 7 + 1], max(1 - u * 6, 0.1))
			end
		end
		sw:flat(W * cfn(EYE + v3(0, -0.07, 2.15)), 2.95 + 0.1 * k, GOLD, 0.2, "ring_thin", 1.1)
	end

	------------------------------------------------------------------ the film
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local t = j.t
		if t < 2 then
			sw:warm(if q <= 1 then 5 else 9)
		end
		cut:bars(1)
		camera(t)
		world(t)
		gears(t)
		him(t)
		scarf(t)
		things(t)
		local k = opened(t)
		local view = t >= T.inside and t < T.out
		if view then
			inside(t)
			stars(t, 1, 0.55)
		else
			hole(t, k)
			stars(t, k, 1)
			if t > T.glint and t < T.open + 0.4 then -- first a spark in the glass
				local g = io(t, T.glint, T.start + 0.1) * (1 - seg(t, T.open, T.open + 0.4))
				sw:glow(V + EYE + OUT * 0.05, 0.4 + 1.9 * g, GOLD, 1 - 0.6 * g, nil, 0.4, 2)
				sw:glow(V + EYE + OUT * 0.05, 0.3 + 1.5 * g, WHITE, 1 - 0.75 * g, "glint_star4", 0.5, 2)
			end
		end
		if t < T.open + 0.6 or t > T.silence then
			dust(t)
		end
		if t > T.gone - 0.1 and t < T.gone + 0.7 then -- it snaps shut: one ring runs through the room
			local s = seg(t, T.gone, T.gone + 0.7)
			sw:flat(W * HOLE, 1.5 + out(s) * 17, ICE, 0.25 + s * 0.75, "ring_thin", 1.6)
			sw:glow(V + EYE + OUT * 0.2, 5.5 * (1 - s), WHITE, s * 0.9, "glint_star4", 0.5, 2)
			sw:glow(V + EYE + OUT * 0.2, 6 * (1 - s) + 1, GOLD, 0.1 + s * 0.9, nil, 0.4, 2)
		end
		if t > 8.9 then -- the star looks back once more
			local g = sin(seg(t, 8.9, LIFE - 0.1) * pi)
			sw:glow(V + EYE + OUT * 0.05, 1.5 * g, ICE, 1 - 0.95 * g, "glint_star4", 0.4, 2)
		end
		cut:cover(BLACK, max(1 - io(t, 0, 0.5), seg(t, LIFE - 0.25, LIFE - 0.05)))
		sw:flush()
		return false
	end)
end

return { kind = "burst", life = LIFE, build = build }
