--!strict
-- "The Star That Looked Back": the whole film as a Roblox cutscene, 51 s, 24 shots, made for its own sound track (same times as the film).
--    0.0  a gap on the star chart, a red circle        2.5  he walks to the telescope      5.3  eye to the eyepiece
--    6.9  through the telescope: the gap opens - an eye   11.0  he jumps back, the hole pulls him in (scenes of StarPull)
--   15.6  the fall through the stars                  20.6  glass over the eye, it breaks at 24.95
--   27.0  dark water, one light                        28.9  the whale of stars               36.4  it goes out, bursts at 38.2
--   40.3  the wave turns his room into a drawing of light   43.7  a star lands on his hand   48.2  the telescope turns round - and looks at you
-- Needs both models in ReplicatedStorage.VfxAssets: StarPull (room, boy) and StarEye (sky, eye, fall, glass, whale, burst, lines), see
-- tools/ImportStarPull.luau. Without them, or on phones, the short StarPullLite plays.
-- Still water = everything drawn a second time upside down under a dark see-through plate. No strobing: two soft white covers.
local VfxKit = require(script.Parent.Parent.VfxKit)
local Lite = require(script.Parent.StarPullLite)
local StarPull = require(script.Parent.StarPull)
local Char, Runner, Quality, Swarm, Cutscene, Props = VfxKit.Char, VfxKit.Runner, VfxKit.Quality, VfxKit.Swarm, VfxKit.Cutscene, VfxKit.Props
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx
type Piece = { part: BasePart, rest: CFrame, size: Vector3 }

local LIFE = 51
local CUTS = { 0, 2.5, 5.3, 6.9, 11, 15.6, 17.4, 19, 20.6, 22.1, 23.6, 24.25, 25.7, 27, 28.9, 31, 34.6, 36.4, 38.2, 40.35, 43.7, 46.3, 48.2 }

local v3, cfn, ang = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, max, min, exp, abs = math.sin, math.cos, math.pi, math.max, math.min, math.exp, math.abs
local rgb = Color3.fromRGB
local TAU = pi * 2
local BLACK, WHITE, ICE, GOLD = rgb(0, 0, 0), rgb(255, 255, 255), rgb(127, 180, 255), rgb(255, 184, 96)
local PALE = rgb(223, 234, 255)
local COOL, BLUE, WARM, VIOLET = rgb(212, 228, 255), rgb(112, 168, 255), rgb(255, 196, 112), rgb(186, 136, 255)
local RED = rgb(214, 34, 22)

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
local function mix3(a: Vector3, b: Vector3, k: number): Vector3
	return a:Lerp(b, k)
end
local function hash(i: number, k: number): number
	local x = sin(i * 127.1 + k * 311.7 + 1.3) * 43758.5453
	return x - math.floor(x)
end
local function steps(t: number, list: { { number } }): number -- { time, value } pairs, smooth in between
	local v = list[1][2]
	for i, s in list do
		if t >= s[1] then
			local n = list[i + 1]
			v = if n then mix(s[2], n[2], io(t, s[1], n[1])) else s[2]
		end
	end
	return v
end
local function dim(c: Color3, k: number): Color3
	return BLACK:Lerp(c, math.clamp(k, 0, 1))
end

-- places of the film set
local PIVOT, TILT = v3(0, 7.7, -1), 0.66
local AIM = v3(0, sin(TILT), -cos(TILT))
local DESK = cfn(-6.6, 0, 4.6) * ang(0, 0.75, 0)
local CHART = cfn(DESK * v3(-0.3, 3.145, 0.15)) * ang(-pi / 2, 0, 0) * ang(0, 0, 0.75) -- X, Y on the paper, Z up
local GAP = v3(0.554, 0.343, 0.012) -- the empty place on the chart
local LYING = ang(-pi / 2, 0, 0) -- turns a picture so that it lies on the floor and looks up
local OPEN = { 0.06, 0.16, 0.28, 0.41, 0.55, 0.69, 0.82, 0.95 } -- the eight steps in eye_open and eye_lids
local RINGS = { 6, 9.5, 12.5, 15.5, 19.5, 30 } -- the room is cut into rings around (0, 0, 4)
local SLICES, LONG = 18, 42 -- whale

local function build(job: Job, ctx: Ctx, kit: any)
	local a1, a2 = Props.find("StarPull"), Props.find("StarEye")
	local place = cfn(Char.feet(if ctx.cf then ctx.cf else CFrame.identity, ctx.character).Position + v3(0, 5000, 0))
	local room = if a1 and a2 and Quality.allows(2) then Props.open(a1, job.model, place) else nil
	local set = if room and a2 then Props.open(a2, job.model, place) else nil
	if not room or not set then
		job.life = 9.6
		Lite.build(job, ctx, kit)
		return
	end
	local W: CFrame = room.world
	local rich = Quality.allows(3)
	local cut = Cutscene.begin(job, ctx.character)
	local sw = Swarm.new(job.model, 420)
	job.data.cut, job.data.swarm, job.data.set = cut, sw, set
	local film = StarPull.scene(job, room, cut, sw)
	local boy: any = film.boy
	local twin = Props.figure(room, true)
	local key, rim, moon, desk = film.key, film.rim, film.moon, film.desk
	local lens = Vector3.zero

	-- colours of everything that glows
	for prefix, c in { StarIrisGold = WARM, StarIrisBlue = BLUE, StarPushA = COOL, StarPushB = WARM,
		StarFallCool = COOL, StarFallBlue = BLUE, StarFallWarm = WARM, StarFallViolet = VIOLET, StarFallLine = BLUE, StarFigBlue = BLUE, StarFigGold = GOLD, StarFigDot = WHITE, StarCrack = PALE,
		StarTrailA = BLUE, StarTrailB = WARM, StarBurstBlue = BLUE, StarBurstGold = WARM, StarBurstViolet = VIOLET, StarRayBlue = ICE, StarRayGold = GOLD, StarRayWide = COOL } :: { [string]: Color3 } do
		set:paint(prefix, c)
	end

	------------------------------------------------------------------ small helpers
	local function shot(p: Vector3, at: Vector3, fov: number, roll: number?, shake: number?) -- fov and roll (radians) of the film; the black bars take 22 % of the height
		lens = p
		cut:shot(W * p, W * at, math.deg(2 * math.atan(math.tan(math.rad(fov) / 2) * 1.28)), math.deg(roll or 0), shake)
	end
	local function grade(bloom: number, threshold: number?, focus: number?)
		cut:grade({ bloom = bloom, threshold = threshold or 1.1, contrast = 0.12, saturation = 0.1, focus = focus, blur = if focus then 0.15 else nil })
	end
	local function mood(ambient: Color3, void: Color3?)
		cut:mood({ void = void, ambient = ambient, brightness = 0, clock = 0, exposure = 0, specular = 0.7 }, "film")
	end
	local function dark()
		moon(Vector3.zero, Vector3.zAxis, WHITE, 0, 1)
		desk(Vector3.zero, Vector3.zAxis, WHITE, 0, 1)
	end
	local function facing(cf: CFrame): CFrame -- pictures are seen from their front only: turn them to the lens
		return if cf.ZVector:Dot(lens - cf.Position) < 0 then cf * ang(0, pi, 0) else cf
	end
	local function look(t: number, name: string): string
		return if name ~= "shock" and name ~= "peek" and t % 2.7 > 2.58 then "blink" else name
	end

	------------------------------------------------------------------ sky: six pictures around the lens, 13 000 stars, one of them now and then with a cross of light
	local SIDES: { { any } } = {
		{ "sky_px", v3(1, 0, 0), Vector3.yAxis }, { "sky_nx", v3(-1, 0, 0), Vector3.yAxis }, { "sky_pz", v3(0, 0, 1), Vector3.yAxis }, { "sky_nz", v3(0, 0, -1), Vector3.yAxis },
		{ "sky_py", v3(0, 1, 0), Vector3.zAxis }, { "sky_ny", v3(0, -1, 0), Vector3.zAxis },
	}
	local FAR = 1000
	local starsDim = -1
	local function sky(bright: number, stars: number, water: number?) -- water: how bright the picture in the water is (then the lower half is the upper one, upside down)
		local grey = dim(WHITE, bright ^ 0.6)
		for _, s in SIDES do
			local n: Vector3, up: Vector3 = s[2], s[3]
			local cf = W * cfn(lens) * CFrame.fromMatrix(n * FAR, up:Cross(-n), up, -n)
			if not water then
				sw:picture(cf, 2 * FAR + 6, 2 * FAR + 6, grey, 0, s[1])
			elseif n.Y == 0 then
				sw:picture(cf * cfn(0, FAR / 2, 0), 2 * FAR + 6, FAR, grey, 0, s[1], 1, { 0, 0, 1024, 512 })
				sw:picture(cf * cfn(0, -FAR / 2, 0), 2 * FAR + 6, FAR, dim(grey, water), 0, s[1], 1, { 0, 512, 1024, -512 })
			elseif n.Y > 0 then
				sw:picture(cf, 2 * FAR + 6, 2 * FAR + 6, grey, 0, s[1])
			else
				sw:picture(cf, 2 * FAR + 6, 2 * FAR + 6, dim(grey, water), 0, "sky_py", 1, { 1024, 0, -1024, 1024 })
			end
		end
		if abs(stars - starsDim) > 0.01 then
			starsDim = stars
			for prefix, c in { StarSkyCool = COOL, StarSkyBlue = BLUE, StarSkyWarm = WARM, StarSkyViolet = VIOLET } :: { [string]: Color3 } do
				set:paint(prefix, dim(c, stars))
			end
		end
	end
	local function glints(t: number, n: number, k: number, water: boolean?) -- the brightest stars: soft round lights, a few with a cross; water: their picture below
		for i = 1, if rich then 110 else 50 do
			local d = v3(hash(i, 91) - 0.5, hash(i, 92) - 0.5, hash(i, 93) - 0.5).Unit
			local h = hash(i, 94) ^ 3
			local tr = 1 - k * (0.6 + 0.4 * h) * (0.8 + 0.2 * sin(t * (0.8 + 2 * hash(i, 95)) + i))
			local c = if i % 5 == 0 then rgb(255, 222, 170) elseif i % 7 == 0 then rgb(214, 190, 255) else rgb(220, 233, 255)
			if water then
				d = v3(d.X, abs(d.Y), d.Z)
				sw:glow(W * (lens + v3(d.X, -d.Y, d.Z) * 900), 12 + 14 * h, c, 1 - (1 - tr) * 0.3, "glow_soft", 0, 2)
			end
			sw:glow(W * (lens + d * 900), 12 + 16 * h, c, tr, "glow_soft", 0, 2.6)
		end
		for i = 1, n do
			local a, h = hash(i, 21) * TAU, hash(i, 22) * 0.9 + 0.05
			local d = v3(cos(a) * cos(h), sin(h), sin(a) * cos(h))
			sw:glow(W * (lens + d * 900), 16 + 26 * hash(i, 23) ^ 3, if i % 4 == 0 then WARM else COOL, 1 - k * (0.55 + 0.35 * sin(t * (1 + hash(i, 24) * 2) + i)), "glint_star4", 0, 1.6)
		end
	end

	------------------------------------------------------------------ still water
	local function sea(t: number, k: number, rings: number)
		for i = 0, 3 do -- four quarters, so that they count as far away and everything on the water lies over them
			local x, z = i % 2, math.floor(i / 2)
			sw:picture(W * cfn(lens.X + (x - 0.5) * 1020, 0, lens.Z + (z - 0.5) * 1020) * LYING, 1020, 1020, WHITE, 0, "water_dark", 1, { x * 512, z * 512, 512, 512 })
		end
		local near = 46
		for layer = 1, 2 do
			local s = near * layer
			local dx, dz = (t * 0.5 * (if layer == 1 then 1 else -0.7)) % s, (t * 0.22) % s
			for i = -2, 1 do
				for j = -2, 1 do
					local x, z = (math.floor(lens.X / s) + i + 0.5) * s + dx, (math.floor(lens.Z / s) + j + 0.5) * s + dz
					sw:picture(W * cfn(x, 0.01 * layer, z) * LYING, s, s, COOL, 1 - 0.95 * k * (0.75 + 0.25 * sin(t * 1.3 + i * 2 + j + layer)), "water_glint", 1)
				end
			end
		end
		for i = 0, 2 do -- rings around his feet
			local q = (t * 0.3 + i / 3) % 1
			sw:picture(W * cfn(0, 0.03, 0) * LYING, 1.5 + 9 * q, 1.5 + 9 * q, ICE, 1 - 0.75 * rings * (1 - q) * seg(q, 0, 0.1), "ring_fine", 1.5)
		end
	end
	local function stand(t: number, p: VfxKit.PropsPose, wind: Vector3, water: boolean?)
		p.face = look(t, p.face or "calm")
		boy:pose(p)
		film.scarf(t, wind, p.size or 1, water)
		if water then
			twin:mirror(boy, 0, p.face)
		end
	end

	------------------------------------------------------------------ the eye. cf = middle, its front (+Z) looks at the lens; s = studs per unit (the eye is 3.1 units wide)
	local function lid(op: number): (number, { number }, number) -- step, its cell, how flat it is pressed
		for i, o in OPEN do
			if o >= op or i == #OPEN then
				return i, { ((i - 1) % 2) * 512, math.floor((i - 1) / 2) * 256, 512, 256 }, op / o
			end
		end
		return 1, { 0, 0, 512, 256 }, 1
	end
	local function glint(cf0: CFrame, s: number, k: number)
		local cf = cf0 * cfn(0, 0, 0.04 * s)
		sw:picture(cf * cfn(-0.222 * s, 0.25 * s, 0), 0.16 * s, 0.12 * s, WHITE, 1 - k, "glow_soft", 1.4, { 112, 112, 32, 32 }, true)
		sw:picture(cf * cfn(0.192 * s, -0.222 * s, 0), 0.055 * s, 0.055 * s, COOL, 1 - k, "glow_soft", 1.2, { 112, 112, 32, 32 }, true)
	end
	local function iris(cf: CFrame, s: number, t: number, on: boolean)
		for i, name in { "StarIrisGold", "StarIrisBlue" } do
			local p = set.pieces[name]
			p.part.Size = p.size * s
			p.part.CFrame = if on then W * cf * ang(0, 0, t * (if i == 1 then 0.32 else 0.16)) * cfn(p.rest.Position * s) * p.rest.Rotation else cfn(0, 60000, 0)
		end
	end
	local function pupil(cf: CFrame, s: number, pu: number, top: number?, low: number?) -- top, low: how much of it the lids leave free
		if pu > 0.285 then
			local d = 2 * 0.74 * pu / 0.72 * s
			if top and low then
				local a, b = min(1, 2 * top * s / d), min(1, 2 * low * s / d)
				sw:picture(cf * cfn(0, (a - b) * d / 4, 0.025 * s), d, (a + b) * d / 2, WHITE, 0, "eye_pupil", 1, { 0, 256 * (1 - a), 512, 256 * (a + b) })
				return
			end
			sw:picture(cf * cfn(0, 0, 0.025 * s), d, d, WHITE, 0, "eye_pupil", 1)
		end
	end
	local function gapEye(at: CFrame, s: number, op: number, pu: number, lx: number, ly: number, t: number) -- in the sky: the lids are the dark itself
		local cf = W * at
		sw:picture(cf * cfn(0, 0, -0.03 * s), 3.9 * s, 2.35 * s, WHITE, 0, "dark_soft", 1)
		if op > 0.02 then
			local _, cell, flat = lid(op)
			sw:picture(cf * cfn(0, 0, -0.015 * s), 3.3 * s, 1.9 * op * s, rgb(12, 34, 92), 0.15, "glow_soft", 1)
			local top, low = min(0.8, op * 0.8 + 0.03 - ly), min(0.8, op * 0.68 + 0.03 + ly) -- only the part between the lids
			sw:picture(cf * cfn(lx * s, (ly + (top - low) / 2) * s, 0), 1.6 * s, (top + low) * s, WHITE, 0, "eye_iris", 1.15, { 0, 512 * (1 - top / 0.8), 1024, 512 * (top + low) / 0.8 })
			pupil(cf * cfn(lx * s, ly * s, 0), s, pu, top, low)
			if op > 0.45 then
				glint(cf * cfn(lx * s, ly * s, 0), s, seg(op, 0.45, 0.6))
			end
			sw:picture(cf * cfn(0, 0, 0.1 * s), 4 * s, 2 * flat * s, WHITE, 0, "eye_lids", 1, cell)
		end
		iris(at * cfn(lx * s, ly * s, 0), s, t, op > 0.8 and pu < 0.35)
	end
	local function wideEye(at: CFrame, s: number, op: number, pu: number, amp: number, t: number, sparks: boolean?) -- under the glass, on the whale: only the eye itself
		if op < 0.01 then
			iris(at, s, t, false)
			return
		end
		local cf = W * at
		local tr = 1 - amp
		local _, cell, flat = lid(op)
		if op < 0.93 then
			sw:picture(cf, 4 * s, 2 * flat * s, WHITE, tr, "eye_open", 1.1, cell)
		else
			sw:picture(cf, 4 * s, 2 * s, WHITE, tr, "eye_whole", 1.1)
			pupil(cf, s, pu)
		end
		if op > 0.45 then
			glint(cf, s, amp * seg(op, 0.45, 0.6))
		end
		if sparks then
			iris(at, s, t, op > 0.8)
		end
	end

	------------------------------------------------------------------ the fall
	local function tube(names: { string }, n: number)
		return (set:copies(names, n * #names, true)), #names
	end
	local FALL = { "StarFallCool", "StarFallBlue", "StarFallWarm", "StarFallViolet", "StarFallLine", "StarFigBlue", "StarFigGold", "StarFigDot" }
	local fallPut, fallN = tube(FALL, 4)
	local paper = room:copies({ "Loose_Paper1", "Loose_Paper1", "Loose_Paper2" }, 34)
	local book = room:copies({ "Loose_Book1", "Loose_Book2", "Loose_Book3", "Loose_Book4" }, 16)
	local function falling(t: number, wall: number)
		local v = 46
		local rise = (t * v) % 160
		for c = 1, 4 do
			for k = 1, fallN do
				fallPut((c - 1) * fallN + k, cfn(0, -390 + (c - 1) * 160 + rise, 0) * ang(0, c * 0, 0), 1, if k == 5 then (if t < 17.4 or t > 19 then 0.25 else 0.5) else 0)
			end
		end
		local H = 245
		local up = (t * 34) % H
		for i = 0, 7 do -- the wall: streaks of colour, eight sides, each side three pictures high
			local a = (i + 0.5) / 8 * TAU
			for n = 0, 2 do
				local c = v3(cos(a) * 78, -390 + n * H + up + H / 2, sin(a) * 78)
				local f = CFrame.lookAt(c, c + v3(cos(a), 0, sin(a)))
				sw:picture(W * f, 65.5, H + 0.4, dim(WHITE, wall), 0, if i < 4 then "fall_wall_a" else "fall_wall_b", 1, { (i % 4) * 256, 0, 256, 512 })
			end
		end
		for i = 0, 12 do
			local y = (i / 13 * 320 + t * v) % 320 - 230
			local r = 9 + (i * 5 % 4) * 4.6
			local f = facing(cfn(sin(i * 2.2) * 3, y, cos(i * 1.7) * 3) * ang(-pi / 2 + 0.3 * sin(i * 3), 0.3 * cos(i * 5), 0) * ang(0, 0, t * (if i % 2 == 1 then 0.35 else -0.5) + i))
			if abs(y - lens.Y) > 2 then
				sw:picture(W * f, r * 2, r * 2, if i % 3 == 0 then rgb(255, 190, 92) else rgb(96, 168, 255), 0.12, "star_ring", 1.5)
			end
		end
		for i = 1, if rich then 150 else 60 do -- soft round stars, near ones pass fast
			local a, r = hash(i, 96) * TAU, 7 + 50 * hash(i, 97) ^ 1.3
			local y = (hash(i, 98) * 170 + t * v) % 170 - 95
			local h = hash(i, 99) ^ 3
			local p = v3(cos(a) * r, y, sin(a) * r)
			local near = (p - lens).Magnitude
			sw:glow(W * p, 0.3 + r * 0.01 + 0.8 * h, if i % 4 == 0 then WARM elseif i % 7 == 0 then rgb(224, 176, 255) else rgb(214, 230, 255), 1 - (0.75 + 0.25 * h) * seg(y, -95, -80) * (1 - seg(y, 60, 75)) * seg(near, 9, 22), "glow_soft", 0, 2.2)
		end
		for i = 1, 50 do
			local a, rad = hash(i, 31) * TAU, 3.2 + hash(i, 32) * 7
			local p = v3(cos(a) * rad, (hash(i, 33) * 60 + t * (9 + hash(i, 34) * 16)) % 60 - 36, sin(a) * rad)
			local cf: CFrame? = cfn(p) * ang(t * (1 + hash(i, 35) * 3) + i, t * (0.6 + hash(i, 36) * 2) + i * 2, t * hash(i, 37))
			local d = (boy.at.Torso.Position - lens)
			local k = math.clamp((p - lens):Dot(d) / d:Dot(d), 0, 1)
			if (p - lens).Magnitude < 3 or (lens + d * k - p).Magnitude < 1.7 then
				cf = nil
			end
			if i <= 34 then
				paper(i, cf, 1.1)
			else
				book(i - 34, cf, 1.1)
			end
		end
	end
	local function tumble(t: number): VfxKit.PropsPose
		return {
			pos = v3(0, -2.5, 0), rot = v3(if t < 17.4 then -0.5 + 0.35 * sin(t * 1.3) else -0.3 + 0.3 * sin(t * 1.7), t * 0.8, 0.4 * sin(t * 1.1)),
			armR = v3(-2.3 + 0.35 * sin(t * 5), 0, 0.75 + 0.2 * sin(t * 4.1)), armL = v3(-2 + 0.35 * sin(t * 4.6 + 1), 0, -0.8 + 0.2 * sin(t * 3.7)),
			legR = v3(-0.55 + 0.3 * sin(t * 4.3), 0, 0.22), legL = v3(0.35 + 0.3 * sin(t * 4.9 + 2), 0, -0.24),
			head = v3(0.25 + 0.1 * sin(t * 3), 0.15 * sin(t * 2), 0), face = if t < 19 then "shock" else "sad",
		}
	end

	------------------------------------------------------------------ glass
	local SHARDS = if rich then 120 else 72
	local shard = set:copies({ "Shard1", "Shard2", "Shard3", "Shard4", "Shard5", "Shard6", "Shard7", "Shard8" }, SHARDS)
	local edge = set:copies({ "StarEdge1", "StarEdge2", "StarEdge3", "StarEdge4", "StarEdge5", "StarEdge6", "StarEdge7", "StarEdge8" }, SHARDS)
	set:paint("StarEdge", ICE)
	for _, p in set.loose do
		if string.sub(p.Name, 1, 5) == "Shard" then
			p.Material, p.Transparency = Enum.Material.Glass, 0.62
		elseif string.sub(p.Name, 1, 8) == "StarEdge" then
			p.Color = ICE
		end
	end
	local spray = set:copies({ "StarBurstViolet", "StarBurstGold" }, 2, true)
	local function glass(t: number)
		local broken = seg(t, 24.95, 25.7) * 0.9
		if broken == 0 then
			sw:picture(W * cfn(0, -0.02, 0) * LYING, 320, 320, rgb(150, 190, 255), 0.45, "water_dark", 1)
			local rip = max(0, t - 21.05) -- one ring runs out when he lands
			for i = 0, 2 do
				local r = rip * 15 - i * 2.2
				if r > 0.2 then
					sw:picture(W * cfn(0, 0.02 + i * 0.01, 0) * LYING, r * 2, r * 2, rgb(150, 200, 255), 1 - 1.3 * exp(-rip * 0.75) * (1 - 0.28 * i), "ring_fine", 2)
				end
			end
			if t > 24.25 then
				local k = steps(t, { { 24.25, 0 }, { 24.4, 0.16 }, { 24.6, 0.2 }, { 24.72, 0.5 }, { 24.86, 0.55 }, { 24.97, 1.7 } })
				local T = { 0, 0.1, 0.2, 0.34, 0.5, 0.66, 0.9, 1.2 }
				for i = 1, 8 do
					if k > T[i] then
						local p = set.pieces["StarCrack" .. i]
						p.part.CFrame = W * cfn(0, 0.03, 0) * p.rest
						p.part.Color = ICE:Lerp(WARM, 0.8 * (1 - seg(k, T[i], T[i] + 0.25)))
					end
				end
			end
			return
		end
		set:move("StarCrack", cfn(0, 60000, 0))
		local tt = broken * 1.35
		for i = 1, SHARDS do
			local a, r = i * 2.39996, 0.62 * (i - 0.5) ^ 0.62
			local mine = max(0, tt - r * 0.035)
			local h1, h2, h3 = hash(i, 41), hash(i, 42), hash(i, 43)
			local p = v3(cos(a) * r * (1 + mine * 0.16), -mine * mine * 13 * (0.6 + h3 * 0.8) + mine * 1.4 * h1, sin(a) * r * (1 + mine * 0.16))
			local cf = cfn(p) * ang(mine * (2 + 6 * h1), i, mine * (1 + 5 * h2))
			local s = 0.75 + 0.075 * r
			shard(i, cf, s, 0.62)
			edge(i, cf, s, 0)
		end
		for i = 1, 2 do
			spray(i, cfn(0, -3 * tt, 0) * ang(i, tt * 2, 0), 4 + 12 * tt, 1 - 0.8 * exp(-tt * 1.4))
		end
	end

	------------------------------------------------------------------ the whale
	type Slice = { piece: Piece, s: number, fin: number, step: number, kind: string, x: number, y: number, z: number }
	local FINROOT = 0.3
	local function slicesOf(copy: boolean): { Slice }
		local list: { Slice } = {}
		for name, p in set.pieces do
			local kind, side, n = string.match(name, "^(%a+)_([SF][RL]?)(%d+)$")
			if not kind or not (string.sub(kind, 1, 9) == "StarWhale" or kind == "WhaleSkin") or (copy and (kind == "StarWhaleViolet" or kind == "WhaleSkin" or kind == "StarWhaleLine" or kind == "StarWhaleGold")) then
				continue
			end
			local piece: Piece = p
			if copy then
				local c = p.part:Clone()
				c.Parent = set.model
				table.insert(set.loose, c)
				piece = { part = c, rest = p.rest, size = p.size }
			end
			local step = tonumber(n) or 1
			local fin = if side == "FR" then 1 elseif side == "FL" then -1 else 0
			local c = p.rest.Position
			table.insert(list, { piece = piece, s = if fin == 0 then (step - 0.5) / SLICES else FINROOT, fin = fin, step = step, kind = kind, x = c.X, y = c.Y, z = c.Z })
		end
		return list
	end
	local WHALE: { [string]: Color3 } = { StarWhaleCool = rgb(236, 243, 255), StarWhaleBlue = rgb(164, 202, 255), StarWhaleViolet = rgb(214, 180, 255), StarWhaleWarm = rgb(255, 214, 150), StarWhaleGold = GOLD, StarWhaleLine = rgb(126, 176, 255) }
	local whaleA, whaleB = slicesOf(false), slicesOf(true)
	local skins: { { shell: BasePart, slice: Slice } } = {}
	for _, l in { whaleA, whaleB } do
		for _, s in l do
			local p = s.piece.part
			p.CastShadow = false
			if s.kind == "WhaleSkin" then -- inside: nearly black space; outside: a second skin that only shines at the rim
				local surface = p:FindFirstChildOfClass("SurfaceAppearance")
				if surface then
					surface:Destroy()
				end
				p.Material, p.Color = Enum.Material.Neon, rgb(3, 6, 18)
				if l == whaleA then
					local shell = p:Clone()
					shell.Material, shell.Color = Enum.Material.ForceField, rgb(130, 178, 255)
					shell.Parent = set.model
					table.insert(set.loose, shell)
					table.insert(skins, { shell = shell, slice = s })
				end
			else
				p.Color = WHALE[s.kind]
			end
		end
	end
	local body: { Slice } = {}
	for _, s in whaleA do
		if s.kind == "WhaleSkin" and s.fin == 0 then
			table.insert(body, s)
		end
	end
	local shellOf: { [Slice]: BasePart } = {}
	for _, s in skins do
		shellOf[s.slice] = s.shell
	end
	local function swim(s: number, t: number): (number, number) -- how far the body is moved sideways and up at s = 0 head .. 1 tail
		return sin(t * 0.6 - s * 2) * 0.5 * s, sin(t * 1.25 - s * 3.4) * (0.2 + 2.6 * s * s)
	end
	local function spine(s: number, t: number): CFrame
		local x0, y0 = swim(s - 0.03, t)
		local x1, y1 = swim(s + 0.03, t)
		local z = (s - 0.42) * LONG
		return cfn((x0 + x1) / 2, (y0 + y1) / 2, z) * ang(-math.atan2(y1 - y0, 0.06 * LONG), math.atan2(x1 - x0, 0.06 * LONG), 0) * cfn(0, 0, -z)
	end
	type WhaleLook = {
		at: CFrame, s: number, k: number?, amp: number?, lines: number?, trail: number?, body: number?, eye: number?, pu: number?, eyeAmp: number?, side: number?, drain: number?, ghost: boolean?, water: number?,
	}
	local HEART = v3(0, -0.4, -6)
	local trail = set:copies({ "StarTrailA", "StarTrailB" }, 2, true)
	local function eyePlace(o: WhaleLook, t: number): CFrame
		local side = o.side or 1
		local x, y = swim(0.155, t)
		return o.at * cfn(v3(3.05 * side + x, -0.06 + y, -11.13) * o.s) * ang(0, side * (pi / 2 + 0.3), 0)
	end
	local function whale(t: number, o: WhaleLook)
		local S, K, amp, drain = o.s, o.k or 1.2, o.amp or 1, o.drain or 0
		local flap = sin(t * 1.25)
		local bones: { CFrame } = {}
		for i = 1, SLICES + 2 do
			bones[i] = spine((i - 0.5) / SLICES, t)
		end
		local root = spine(FINROOT, t)
		local fins: { [number]: { CFrame } } = { [1] = {}, [-1] = {} }
		for side, list in fins do
			for i = 1, 4 do
				local f = (i - 0.5) / 4
				local x, y = side * (3 + f * 12.5), -2.3 - f * 2.4
				local lift = (sin(t * 1.25 + 0.9) * 3.2 - 1.2) * f * f + flap * 1.2 * f
				local slope = (2 * f * (sin(t * 1.25 + 0.9) * 3.2 - 1.2) + flap * 1.2) / 12.5
				list[i] = root * cfn(x, y + lift, 0) * ang(0, 0, side * math.atan(slope)) * cfn(-x, -y, 0)
			end
		end
		for n, list in { whaleA, whaleB } do
			local water = n == 2
			if water and not o.water then
				continue
			end
			local light = if water then o.water or 0 else 1
			for _, s in list do
				local born = min(1, s.s + (if s.fin == 0 then 0 else s.step * 0.06)) * 0.8 + 0.05
				local on = seg(K, born - 0.02, born + 0.05)
				local d = 0
				if drain > 0 then
					d = ease(seg((drain * 1.32 - (1 - s.s)) * 3, 0, 1))
				end
				local skin = s.kind == "WhaleSkin"
				local part = s.piece.part
				local shell = if skin then shellOf[s] else nil
				local tr
				if skin then
					tr = if o.ghost then 1 else 1 - on * (o.body or 1)
				else
					tr = 1 - on * min(1, amp * light * (if s.kind == "StarWhaleLine" or s.kind == "StarWhaleGold" then (o.lines or 0.55) else 1)) * (1 - 0.97 * d)
				end
				if tr >= 0.97 then
					part.CFrame = cfn(0, 60000, 0)
					if shell then
						shell.CFrame = part.CFrame
					end
					continue
				end
				local bone = if s.fin == 0 then bones[min(s.step, SLICES + 2)] else fins[if water then -s.fin else s.fin][s.step]
				local c = s.piece.rest.Position
				local size = S
				if not skin and d > 0 then -- the light runs into the heart, turning
					local to = v3(c.X, c.Y, c.Z) - HEART
					local spun = ang(0, 0, d * d * 5) * to
					bone = cfn(bone.Position:Lerp(Vector3.zero, d)) * bone.Rotation:Lerp(CFrame.identity, d) * cfn(HEART + spun * (1 - 0.97 * d) - c)
					size = S * (1 - 0.85 * d)
				end
				local at = o.at * cfn(bone.Position * S) * bone.Rotation
				local cf
				if water then
					cf = Props.mirror(at, 0) * cfn(c * S) * s.piece.rest.Rotation
				else
					cf = at * cfn(c * S) * s.piece.rest.Rotation
				end
				local want = s.piece.size * size
				if part.Size ~= want then
					part.Size = want
				end
				part.Transparency = tr
				if not skin then
					part.Color = WHALE[s.kind]:Lerp(WHITE, if K < 1.1 then 0.8 * (1 - seg(K, born, born + 0.18)) else 0)
				end
				part.CFrame = W * cf
				if shell then
					local glow = on * (o.body or 1) * (1 - 0.92 * seg(drain, 0.8 * (1 - s.s), 0.8 * (1 - s.s) + 0.25))
					shell.Size = want * 1.012
					shell.Transparency = 1 - 0.8 * glow
					shell.CFrame = part.CFrame
				end
			end
		end
		if not o.ghost or amp > 0.05 then -- the shine around it, and the brightest of its stars
			local live = amp * (if o.ghost then 0.8 else 1)
			for i = 1, 7 do
				local s = (i - 0.5) / 7 * 0.92
				local k = seg(K, s * 0.8 + 0.05, s * 0.8 + 0.2) * (1 - ease(seg((drain * 1.32 - (1 - s)) * 3, 0, 1)))
				sw:glow(W * (o.at * (spine(s, t) * v3(0, 0, (s - 0.42) * LONG) * S)), (12 - 9 * abs(s - 0.35)) * 1.5 * S, rgb(150, 190, 255), 1 - 0.42 * live * k, "glow_soft", -7 * S, 1.3)
			end
			for i, s in body do
				local k = seg(K, s.s * 0.8 + 0.05, s.s * 0.8 + 0.12) * (1 - ease(seg((drain * 1.32 - (1 - s.s)) * 3, 0, 1)))
				for j = 1, if rich then 3 else 1 do
					local n = i * 7 + j
					local a = hash(n, 71) * TAU
					local c = s.piece.rest.Position + v3(cos(a) * s.piece.size.X * 0.5, sin(a) * s.piece.size.Y * 0.5, (hash(n, 72) - 0.5) * s.piece.size.Z)
					sw:glow(W * (o.at * (spine(s.s, t) * c * S)), (0.55 + 1.5 * hash(n, 73) ^ 3) * S, if n % 5 == 0 then WARM else rgb(226, 238, 255), 1 - live * k * (0.65 + 0.35 * sin(t * (1.5 + 2 * hash(n, 74)) + n)), "glint_star4", 0.1, 2)
				end
			end
		end
		local tailLight = (o.trail or 1) * (1 - drain) * 0.7
		for i = 1, 2 do
			trail(i, o.at * cfn(0, select(2, swim(1, t)) * S, 0) * cfn(0, 0, 14 * S) * ang(0, 0, t * 0.15), S, 1 - tailLight)
		end
		if (o.eye or 0.8) > 0.02 and K > 0.3 and not o.ghost then
			wideEye(eyePlace(o, t), 0.62 * S, o.eye or 0.8, o.pu or 0.38, min(1, (o.eyeAmp or 1) * (1 - drain)), t)
		end
	end

	------------------------------------------------------------------ the burst
	local shells = set:copies({ "StarBurstBlue_1", "StarBurstBlue_2", "StarBurstGold", "StarBurstViolet", "StarRayBlue", "StarRayGold", "StarRayWide" }, 7, true)
	local PUFF = { rgb(80, 150, 255), rgb(230, 110, 220), rgb(255, 180, 90) }
	local function burst(c: Vector3, e: number)
		local k = 1 - exp(-e * 1.5)
		local R = 46 * k
		for i = 1, 2 do
			shells(i, cfn(c) * ang(0, e * 0.1, 0), R * 0.86, 1 - 0.95 * exp(-e * 0.35))
		end
		shells(3, cfn(c) * ang(0, -e * 0.15, 0.4), R * 0.86, 1 - 0.95 * exp(-e * 0.35))
		shells(4, cfn(c) * ang(e * 0.1, 0, 0), R * 0.86, 1 - 0.9 * exp(-e * 0.35))
		local rays = exp(-e * 1.1)
		shells(5, cfn(c) * ang(0, e * 0.05, e * 0.08), 95 * (0.25 + k), 1 - 0.85 * rays)
		shells(6, cfn(c) * ang(0, e * 0.05, e * 0.08), 95 * (0.25 + k), 1 - 0.85 * rays)
		shells(7, cfn(c) * ang(0, e * 0.05, e * 0.08), 80 * (0.25 + k), 1 - 0.3 * rays)
		for i = 1, if rich then 22 else 12 do
			local a, b = hash(i, 51) * TAU, math.asin(hash(i, 52) * 2 - 1)
			local rr = 0.35 + hash(i, 53) * 0.6
			sw:glow(W * (c + v3(cos(a) * cos(b), sin(b), sin(a) * cos(b)) * R * rr * 0.6), (4 + R * 0.42 * (0.6 + rr)) * 1.9, PUFF[i % 3 + 1], 1 - 0.4 * exp(-e * 0.7) * seg(e, 0, 0.1), "nebula", 0, 1.2)
		end
		local turn = { v3(-1.35, 0.2, e), v3(0.5, 0.4, e), v3(1.2, -0.5, e) }
		for i = 1, 3 do
			local r = R * ({ 1.5, 0.95, 1.15 })[i] + 0.1
			sw:flat(W * cfn(c) * ang(turn[i].X, turn[i].Y, turn[i].Z), 2.15 * r, if i == 2 then GOLD else ICE, 1 - 0.95 * exp(-e * 1.4), "ring_thin", 2)
		end
		local fl = exp(-e * 5)
		sw:glow(W * c, 34 + 14 * fl, rgb(255, 246, 250), 1 - min(1, 0.9 * fl + 0.95 * exp(-e * 0.3)), "glow_soft", 4, 2.4)
		sw:glow(W * c, 64, rgb(255, 205, 225), 1 - 0.8 * exp(-e * 0.7), "glow_soft", 2, 1.4)
		sw:glow(W * c, 130, ICE, 1 - 0.4 * exp(-e * 1.1), "glow_soft", 0, 1.2)
		local ring: number = 118 * (1 - exp(-max(0, e - 0.12) * 1.6))
		sw:picture(W * cfn(c.X, 0.05, c.Z) * LYING, 2 * ring, 2 * ring, ICE, 1 - 0.9 * exp(-e * 0.5) * seg(e, 0.1, 0.2), "ring_fine", 2)
		sw:picture(W * cfn(c.X, 0.06, c.Z) * LYING, 1.9 * ring, 1.9 * ring, GOLD, 1 - 0.6 * exp(-e * 0.8) * seg(e, 0.1, 0.2), "ring_fine", 1.5)
	end

	------------------------------------------------------------------ his room becomes a drawing of light: a wave runs out from (0, 0, 4)
	local wave = set:copies({ "StarBurstBlue_1", "StarBurstBlue_2", "StarBurstViolet" }, 3, true)
	local LINES: { [string]: Color3 } = { StarRoomBlue = rgb(150, 192, 255), StarRoomGold = rgb(255, 214, 160), StarRoomDots = COOL, StarRoomWarm = WARM, StarTeleBlue = rgb(170, 204, 255), StarTeleGold = rgb(255, 214, 160), StarTeleDots = COOL, StarTeleWarm = COOL }
	local drawn: { { piece: Piece, solid: boolean, ring: number, color: Color3?, tele: boolean, stays: boolean } } = {}
	for name, p in room.pieces do
		if string.sub(name, 1, 4) == "Room" or string.sub(name, 1, 4) == "Tele" then
			local ring = tonumber(string.match(name, "_b(%d)")) or (if string.find(name, "Lamp") then 3 else 2)
			table.insert(drawn, { piece = p, solid = true, ring = ring, tele = string.sub(name, 1, 4) == "Tele", stays = string.find(name, "Wood") ~= nil or string.find(name, "Globe") ~= nil })
		end
	end
	for name, p in set.pieces do
		local c = LINES[string.match(name, "^(%a+)") or ""]
		if c then
			table.insert(drawn, { piece = p, solid = false, ring = tonumber(string.match(name, "_b(%d)")) or 2, color = c, tele = string.sub(name, 1, 8) == "StarTele", stays = false })
		end
	end
	local function solidAgain() -- the room of the first half
		for _, d in drawn do
			if d.solid then
				d.piece.part.Transparency = 0
			end
		end
	end
	local function drawing(t: number, turn: CFrame?)
		local R = 36 * seg(t, 40.55, 44) ^ 1.25
		for _, d in drawn do
			local lo, hi = if d.ring == 1 then 0 else RINGS[d.ring - 1], RINGS[d.ring]
			if d.tele then
				lo, hi = 5, 13
			end
			local k = seg(R, lo, hi)
			local part = d.piece.part
			local tr
			if d.solid then
				tr = if d.tele then 0.3 * k elseif d.stays then 0.42 * k else k
				if part.Name == "RoomFloor" then
					tr = if R < 21 then 0 else 1
				end
			else
				tr = 1 - k * (if string.find(part.Name, "Blue") or string.find(part.Name, "Gold") then 0.4 else 0.95)
				part.Color = (d.color :: Color3):Lerp(WHITE, 0.7 * sin(pi * k))
			end
			if tr > 0.97 then
				part.CFrame = cfn(0, 60000, 0)
				continue
			end
			part.Transparency = tr
			part.CastShadow = d.solid and tr < 0.3
			part.CFrame = W * (if d.tele and turn then turn * d.piece.rest else d.piece.rest)
		end
		local c = v3(0, 0, 4)
		if R < 21 and R > 0.3 then -- the floor opens like a window
			sw:picture(W * cfn(0, 0.03, 4) * LYING, 2 * R, 2 * R, rgb(74, 80, 104), 0, "sky_py", 1, { 312, 312, 400, 400 }, true)
			sw:picture(W * cfn(0, 0.06, 4) * LYING, 2 * R, 2 * R, rgb(170, 210, 255), 0.1, "ring_fine", 2)
		end
		local front = seg(R, 0.5, 4) * (1 - seg(R, 24, 36))
		for i = 1, 2 do
			wave(i, cfn(c) * ang(0, t * 0.2, 0), max(R, 0.1), 1 - front * (1 - exp(-(((R - 13) / 8) ^ 2)))) -- not when it passes the lens
		end
		for i = 1, if rich then 130 else 50 do -- the front of the wave sparkles
			local a = hash(i, 81) * TAU
			local h = hash(i, 82) ^ 1.5 * min(R, 13)
			local r = math.sqrt(max(R * R - h * h, 0)) * (0.93 + 0.1 * hash(i, 83))
			local p = v3(cos(a) * r, h + 0.1, 4 + sin(a) * r)
			if r < 24 and (p - lens).Magnitude > 7 then
				sw:glow(W * p, 0.22 + 0.9 * hash(i, 84) ^ 2, if i % 4 == 0 then WARM else rgb(200, 222, 255), 1 - front * (0.5 + 0.5 * sin(t * 9 + i * 2)), if i % 3 == 0 then "glow_soft" else "glint_star4", 0, 2)
			end
		end
		for i = 1, if rich then 60 else 30 do -- stars hang in the air
			local a = hash(i, 85) * TAU + t * 0.03
			local r = 3 + 15 * hash(i, 86)
			local p = v3(cos(a) * r, 1 + 14 * hash(i, 87), sin(a) * r)
			sw:glow(W * p, 0.12 + 0.3 * hash(i, 88) ^ 3, if i % 4 == 0 then WARM else COOL, 1 - 0.9 * seg(R, r, r + 6) * (0.7 + 0.3 * sin(t * 2 + i)) * seg((p - lens).Magnitude, 5, 9), "glow_soft", 0, 2)
		end
		return R
	end
	local function lightRoom(k: number, t: number)
		moon(v3(0, 30, -24), Vector3.zero, rgb(150, 184, 255), 2.6 * k, 60)
		desk(v3(-8.6, 4.4, 5.8), v3(-8.6, 0, 5.8), rgb(255, 168, 88), 1.7 * k, 20)
	end
	local function starRoom(t: number, turn: CFrame?): number -- shots 20 to 23
		local gone = io(t, 40.6, 42.6)
		mood(rgb(17, 20, 38):Lerp(rgb(20, 26, 52), gone), nil)
		lightRoom(1 - 0.94 * gone, t)
		sky(mix(0.35, 0.5, gone), 0.95, 0.85)
		glints(t, 10, 0.95, true)
		local R = drawing(t, turn)
		if R > 21 then
			sea(t, 0.5 * seg(R, 21, 26), 0.4)
		end
		return R
	end
	local function starLight(at: Vector3, size: number, k: number, t: number) -- the one star
		sw:glow(W * at, size * 3.4, rgb(255, 214, 150), 1 - 0.55 * k, "glow_soft", 0.1, 1.4)
		sw:glow(W * at, size * (2.6 + 0.3 * sin(t * 5)), WHITE, 1 - k, "glint_star4", 0.12, 2.4)
		sw:glow(W * at, size * 0.8, WHITE, 1 - k, "glow_soft", 0.14, 2.6)
	end

	------------------------------------------------------------------ the shots
	local A0, A1 = DESK * v3(-1.15, 0, 2.15), v3(0, 0, 4.5)
	local SHOTS: { (t: number) -> () } = {}

	local function redAt(k: number): Vector3 -- the red circle, drawn nearly twice round
		local a = -1.1 + k * TAU * 1.94
		local r = 0.255 + 0.012 * sin(a * 2.3) + k * 0.016
		return v3(cos(a) * r, sin(a) * r, 0)
	end
	local function redMarks(k: number, question: number)
		local n = 110
		local last = CHART * (GAP + redAt(0))
		for i = 1, math.floor(k * n) do
			local p = CHART * (GAP + redAt(i / n) + v3(0, 0, 0.0001 * i))
			sw:bar(W * CFrame.lookAt((p + last) / 2, p), v3(0.024 + 0.006 * sin(i * 1.1), 0.004, (p - last).Magnitude * 1.25), RED, 0)
			last = p
		end
		if question > 0 then
			local s = 0.36 * (0.8 + 0.2 * question)
			sw:picture(W * CHART * cfn(GAP), s, s, rgb(255, 52, 34), 0, "question", 1.2)
		end
	end

	SHOTS[1] = function(t) -- the chart: one place is empty
		mood(rgb(16, 15, 22), rgb(2, 3, 9))
		lightRoom(1, t)
		local k = io(t, 0.15, 1.75)
		redMarks(k, if t > 2.02 then out(seg(t, 2.02, 2.2)) else 0)
		local r = redAt(min(k, 0.999))
		local lift = 0.3 * io(t, 1.8, 1.98) * (1 - io(t, 1.98, 2.06)) + 0.5 * io(t, 2.24, 2.5)
		local over = io(t, 1.8, 2)
		local tip = CHART * v3(0.554 + mix(r.X, 0, over), 0.343 + mix(r.Y, -0.12, over), 0.02 + lift)
		local p: VfxKit.PropsPose = { pos = A0, rot = v3(0, 0.75, 0), hip = v3(-0.32, 0, 0), head = v3(-0.5, -0.1, 0), armL = v3(0.5, 0, -0.1), face = "peek" }
		boy:pose(p)
		p.armR = boy:reach(true, tip + v3(0.4, 0.78, 0.6))
		boy:pose(p)
		room:move("Boy_Head", cfn(0, 60000, 0)) -- the lens is where his head is
		room:move("Boy_Torso", cfn(0, 60000, 0))
		boy.face.CFrame = cfn(0, 60000, 0)
		local hand = boy:hand(true)
		local along = CFrame.lookAt(tip, hand) * ang(0, -pi / 2, 0) -- X from the hand to the tip
		local len = 0.66
		sw:bar(W * along * cfn(-len / 2 - 0.13, 0, 0), v3(len, 0.09, 0.09), rgb(200, 52, 40), 0, true, Enum.PartType.Cylinder)
		sw:bar(W * along * cfn(-0.09, 0, 0), v3(0.09, 0.066, 0.066), rgb(232, 199, 154), 0, true, Enum.PartType.Cylinder)
		sw:bar(W * along * cfn(-0.025, 0, 0), v3(0.06, 0.03, 0.03), RED, 0, true, Enum.PartType.Cylinder)
		local q = io(t, 0, 2.5)
		local c = CHART * v3(mix(0.2, 0.5, q), 0.3, 0)
		shot(c + v3(mix(-1.5, -0.75, q), mix(3.1, 2.15, q), -mix(0.9, 0.5, q)), c, 42, 0.12)
		key(c + v3(-2.5, 3, 0), c, rgb(255, 176, 104), 2.1, 12)
		rim(c + v3(1.5, 2.5, 2.5), c, rgb(255, 176, 100), 0.9, 9)
		grade(1.2, 0.8)
	end

	SHOTS[2] = function(t) -- he walks to the telescope
		mood(rgb(17, 20, 38), rgb(2, 3, 9))
		lightRoom(1, t)
		film.air(t, 1)
		film.stars((t - 2.5) * 0.9)
		film.gears(t * 0.3)
		redMarks(1, 1)
		local k = io(t, 2.45, 5.1)
		local d = (A1 - A0).Magnitude * k
		local ph = pi * d / 2.2
		local s = sin(ph) * 0.58 * (1 - io(t, 4.75, 5.1))
		local yaw = math.atan2(-(A1.X - A0.X), -(A1.Z - A0.Z))
		stand(t, {
			pos = mix3(A0, A1, k), rot = v3(0, mix(yaw, 0, io(t, 4.5, 5.15)), 0), legR = v3(s, 0, 0), legL = v3(-s, 0, 0), armR = v3(-s * 0.9, 0, 0.04), armL = v3(s * 0.9, 0, -0.04),
			drop = -0.13 * abs(sin(ph)) * (1 - io(t, 4.75, 5.1)), head = v3(-0.1 + 0.45 * io(t, 4.2, 5), 0, 0), face = "calm",
		}, v3(0, 0.1, 0.25))
		local q = seg(t, 2.5, 5.3)
		shot(v3(mix(8.2, 6.6, q), mix(5.2, 6.3, q), mix(12.4, 11.6, q)), v3(mix(-1.6, -0.9, q), mix(5.4, 6.4, q), 0), 63)
		key(v3(1, 6.5, 9), v3(0, 4, 4), rgb(180, 202, 255), 0.55, 18)
		rim(v3(0, 0, 0), Vector3.zAxis, WHITE, 0, 1)
		grade(0.9, 1.1)
	end

	SHOTS[3] = function(t: number) -- eye to the eyepiece
		film.frame((t - 5.3) * 1.06)
	end

	SHOTS[4] = function(t) -- through the telescope
		mood(rgb(0, 0, 0), nil)
		dark()
		key(Vector3.zero, Vector3.zAxis, WHITE, 0, 1)
		rim(Vector3.zero, Vector3.zAxis, WHITE, 0, 1)
		local E0 = v3(-300, 150, -640)
		local a, b, z = io(t, 6.9, 7.9), io(t, 7.95, 8.5), io(t, 8.2, 10.8)
		local jit = (1 - b) * 0.012
		local at = mix3(mix3(v3(150, 330, -640), v3(-120, 40, -640), a), E0, b) + v3(sin(t * 9) * 700, sin(t * 7.3) * 600, 0) * jit
		shot(Vector3.zero, at, mix(31, 25, z))
		sky(0.95, 1)
		glints(t, 5, 0.9 * (1 - 0.75 * io(t, 8.6, 9.3)))
		local op = io(t, 8.75, 9.35) * 0.9 - 0.16 * io(t, 9.35, 9.55) + 0.26 * io(t, 9.6, 9.9)
		local pu = mix(0.62, 0.3, io(t, 9.95, 10.12)) + 0.05 * sin(t * 5) * seg(t, 10.2, 10.6) + 0.16 * io(t, 10.45, 11)
		local back = io(t, 9.75, 9.95)
		local plane = CFrame.lookAt(E0, E0 * 2)
		gapEye(plane, 100, op, pu, mix(-0.35, 0, back), mix(0.12, 0, back), t)
		local grow = 100 * mix(0.66, 1, io(t, 8.5, 9.5)) -- the stars make room
		for name, p in set.pieces do
			if string.sub(name, 1, 8) == "StarPush" then
				p.part.Size = p.size * grow
				p.part.CFrame = W * plane * ang(0, 0, t * 0.01) * cfn(p.rest.Position * grow) * p.rest.Rotation
			end
		end
		-- the tube of the telescope around the picture
		local f = cut.camera.CFrame * cfn(0, 0, -1)
		local high = 2 * math.tan(math.rad(cut.camera.FieldOfView) / 2)
		local s = high * 0.765
		sw:picture(f, s, s, WHITE, 0, "scope_view", 1)
		for _, side in { v3(1, 0, 0), v3(-1, 0, 0), v3(0, 1, 0), v3(0, -1, 0) } do
			sw:bar(f * cfn(side * (s * 0.497 + 1)), v3(if side.X ~= 0 then 2 else 4, if side.X ~= 0 then 4 else 2, 0.01), BLACK, 0)
		end
		grade(0.6, 1.3)
	end

	SHOTS[5] = function(t: number) -- jump back, the hole, he is pulled in
		film.frame(if t < 13.3 then 1.7 + (t - 11) else mix(3.9, 6.98, (t - 13.3) / 2.3))
	end

	local function fallShot(t: number)
		mood(rgb(24, 30, 62), rgb(3, 5, 18))
		dark()
		stand(t, tumble(t), v3(0, 1.9, 0))
	end
	SHOTS[6] = function(t)
		fallShot(t)
		local q = seg(t, 15.6, 17.4)
		shot(v3(mix(1.5, -1.2, q), mix(13, 10, q), mix(1.8, 2.2, q)), v3(mix(0.6, -0.2, q), -8, 0), 74, q * 0.7)
		falling(t, 0.7)
		sw:glow(W * v3(0, -150, 0), 70, rgb(255, 226, 170), 0.1, "glow_soft", 0, 2.2)
		sw:glow(W * v3(0, -150, 0), 210, ICE, 0.55, "glow_soft", 0, 1.4)
		key(v3(2, -6, 2), v3(0, 0, 0), rgb(255, 192, 112), 1.3, 18)
		rim(v3(-4, 5, -3), v3(0, 0, 0), rgb(95, 155, 255), 1.5, 18)
		grade(0.9, 1.1)
	end
	SHOTS[7] = function(t)
		fallShot(t)
		local q = seg(t, 17.4, 19)
		shot(v3(mix(25, 23, q), mix(-3, 2, q), mix(9, 13, q)), v3(0, mix(-2, 0, q), 0), 58, 0.07)
		falling(t, 0.6)
		sw:glow(W * Vector3.zero, 16, ICE, 0.5, "glow_soft", -3, 1.2)
		key(v3(5, 3, 5), v3(0, 0, 0), rgb(159, 196, 255), 1.7, 20)
		rim(v3(-4, -5, -3), v3(0, 0, 0), rgb(255, 180, 90), 1.5, 18)
		grade(0.9, 1.1)
	end
	SHOTS[8] = function(t)
		fallShot(t)
		local q = seg(t, 19, 20.6)
		local spin = ang(0, t * 0.8 + 2.9, 0)
		shot(spin * v3(mix(2.9, 2.2, q), mix(-5.6, -4.6, q), mix(3.8, 3.2, q)), v3(0, 0.4, 0), 60, -0.15)
		falling(t, 0.42)
		sw:glow(W * v3(0, 60, 0), 90, ICE, 0.4, "glow_soft", 0, 1.4)
		key(spin * v3(3, -5, 3), v3(0, 0, 0), rgb(255, 201, 131), 1.1, 16)
		rim(v3(0, 7, 0), v3(0, 0, 0), rgb(95, 155, 255), 1.6, 18)
		grade(0.9, 1.1)
	end

	local function glassShot(t: number, op: number)
		mood(rgb(18, 24, 48):Lerp(rgb(34, 28, 34), op), nil)
		dark()
		local broken = seg(t, 24.95, 25.7) * 0.9
		local land, crouch = seg(t, 20.6, 21.05), io(t, 20.98, 21.15) * (1 - io(t, 21.35, 21.95))
		local y = if land < 1 then 9 * (1 - land) ^ 1.2 else 0
		local fy = if broken > 0 then -((broken * 1.35) ^ 2) * 11 else 0
		local down = io(t, 22, 22.5)
		local b = if broken > 0 then 1 else 0
		stand(t, {
			pos = v3(0, y + fy, 0), drop = -0.75 * crouch, hip = v3(-0.55 * crouch - 0.16 * down, 0, 0), rot = v3(broken * 0.5, 0.5, 0),
			legR = v3(0.75 * crouch + 0.5 * b, 0, 0), legL = v3(-0.45 * crouch, 0, 0),
			armR = if b == 1 then v3(-2.4, 0, 0.8) else v3(0.7 * crouch - 0.2 * down, 0, 0.55 * crouch + 0.16 * down),
			armL = if b == 1 then v3(-2.2, 0, -0.8) else v3(0.7 * crouch - 0.2 * down, 0, -0.55 * crouch - 0.16 * down),
			head = v3(-0.5 * down + 0.5 * b, 0, 0), face = if t < 22.5 then "awe" else "shock",
		}, v3(0, 1.6 * (1 - land) + broken * 2, 0), broken == 0)
	end
	local function under(t: number)
		local op = io(t, 22.35, 23) * 0.95
		local pu = mix(0.5, 0.27, io(t, 23.15, 23.4)) + 0.5 * io(t, 24.6, 25.6)
		wideEye(cfn(0, -46, 0) * LYING, 38, op, pu, 1, t, true)
		return op
	end
	SHOTS[9] = function(t)
		glassShot(t, 0)
		local q = seg(t, 20.6, 22.1)
		shot(v3(mix(-6.8, -5.4, q), mix(1, 1.5, q), mix(-9.5, -7.6, q)), v3(0, mix(3.4, 2.7, q), 0), 44)
		sky(0.42, 0.9, 0.85)
		glints(t, 6, 0.9, true)
		glass(t)
		key(v3(-5, 7, -5), v3(0, 3, 0), rgb(188, 212, 255), 1.15, 22)
		rim(v3(4, 5, 6), v3(0, 3, 0), rgb(79, 141, 255), 1.5, 20)
		grade(0.9, 1.1)
	end
	SHOTS[10] = function(t)
		glassShot(t, io(t, 22.35, 23))
		local q = io(t, 22.1, 23.6)
		shot(v3(mix(2, 0, q), mix(17, 40, q), mix(5, 0.8, q)), v3(0, 0, 0), 56)
		sky(0.3, 0.7)
		glints(t, 0, 0.7)
		local op = under(t)
		glass(t)
		key(v3(-3, 9, -3), v3(0, 3, 0), rgb(159, 192, 255), 1.2, 22)
		rim(v3(0, -4, 0), v3(0, 3, 0), rgb(255, 190, 96), 1.5 * op, 18)
		grade(0.8, 1.15)
	end
	SHOTS[11] = function(t)
		glassShot(t, 1)
		local q = seg(t, 23.6, 24.25)
		shot(v3(mix(-2, -1.7, q), mix(3, 3.2, q), mix(-4.4, -3.8, q)), v3(-0.1, 4.35, -0.2), 40)
		sky(0.42, 0.8)
		glints(t, 5, 0.9)
		glass(t)
		key(v3(-1.5, 0.6, -3), v3(0, 4, 0), rgb(255, 230, 192), 1, 12)
		rim(v3(3, 7, 3), v3(0, 4, 0), rgb(95, 155, 255), 1.5, 16)
		grade(0.9, 1.1, 5)
	end
	SHOTS[12] = function(t)
		glassShot(t, 1)
		local q, d = seg(t, 24.25, 25.7), ease(seg(t, 24.9, 25.7))
		shot(v3(0, mix(mix(15, 12.5, q), -38, d ^ 1.5), mix(3, 0.3, d)), v3(0, mix(0, -60, d), 0), mix(52, 64, d), 0, 0.12 * seg(t, 24.7, 25))
		sky(0.3, 0.7)
		glints(t, 0, 0.7)
		under(t)
		glass(t)
		key(v3(-3, 9, -3), v3(0, 3, 0), rgb(188, 212, 255), 1.4, 22)
		rim(v3(0, -4, 0), v3(0, 3, 0), rgb(255, 190, 96), 1.5, 18)
		grade(0.8, 1.15)
	end
	SHOTS[13] = function(_t) -- silence
		mood(BLACK, BLACK)
		dark()
		key(Vector3.zero, Vector3.zAxis, WHITE, 0, 1)
		rim(Vector3.zero, Vector3.zAxis, WHITE, 0, 1)
		shot(Vector3.zero, Vector3.zAxis, 40)
		grade(0)
	end

	SHOTS[14] = function(t) -- dark water, one light
		local q = seg(t, 27, 28.9)
		mood(rgb(10, 14, 30), nil)
		dark()
		local s = v3(mix(-1.5, -0.42, ease(q)), mix(7.4, 4.75, out(q)) + 0.1 * sin(t * 2.4), mix(-3.2, -2, q))
		shot(v3(mix(-2.6, -2.2, q), mix(4.5, 4.7, q), mix(-5.6, -4.8, q)), v3(-0.25, 4.6, -0.3), 38)
		sky(0.24 * seg(t, 27.6, 28.9), 0.9 * seg(t, 27.8, 28.9), 0.85)
		stand(t, { pos = Vector3.zero, head = v3(mix(0.45, 0.05, q), mix(0.25, 0.1, q), 0), face = "awe", armR = v3(0.1, 0, 0.06), armL = v3(0.9 * io(t, 28, 28.8), 0, -0.1) }, v3(0.1, 0, 0.1), true)
		glints(t, 4, seg(t, 27.8, 28.9), true)
		sea(t, seg(t, 27.4, 28.6), 0.6)
		starLight(s, 0.24, seg(t, 27, 27.25), t)
		starLight(v3(1, -1, 1) * s, 0.16, 0.4 * seg(t, 27.3, 28), t)
		key(s, v3(0, 4.5, 0), rgb(207, 224, 255), 0.95 * seg(t, 27, 27.4), 13)
		rim(v3(3, 7, 4), v3(0, 4, 0), rgb(79, 127, 224), 0.8 * q, 16)
		grade(0.9, 1.1, 5)
	end
	SHOTS[15] = function(t) -- a line of stars, a whale swims past the lens
		local q = seg(t, 28.9, 31)
		mood(rgb(10, 14, 30), nil)
		dark()
		local z = mix(-24, 12, ease(q) * 0.8 + q * 0.2)
		shot(v3(mix(-11, -13.5, q), mix(9.5, 12, q), z + 3), v3(0, 14.5, z - 7), 54, mix(0.12, -0.05, q))
		sky(0.3, 0.95, 0.85)
		glints(t, 10, 0.9, true)
		whale(t, { at = cfn(0, 15, -6), s = 1, k = mix(-0.02, 0.98, q ^ 0.85), eye = 0, trail = 0, body = seg(t, 29.3, 30.4), lines = 0.95, water = 0.3 })
		sea(t, 0.8, 0)
		grade(1.35, 0.85)
	end
	SHOTS[16] = function(t) -- he and the whale
		local q = seg(t, 31, 34.6)
		mood(rgb(13, 18, 38), nil)
		dark()
		shot(v3(mix(3.6, 2.4, q), mix(1.5, 1.9, q), mix(17, 14.5, q)), v3(mix(1.5, 0.2, q), mix(10.5, 9.5, q), -20), 60)
		sky(0.42, 1, 0.85)
		glints(t, 12, 1, true)
		whale(t, { at = cfn(mix(24, -5, q), mix(17.5, 16, q), mix(-21, -17, q)) * CFrame.fromEulerAnglesYXZ(0.06, mix(1, 1.32, q), -0.12), s = 1.45, eye = 0.8, lines = 0.6, side = -1 })
		stand(t, { pos = Vector3.zero, head = v3(0.38, mix(-0.25, 0.3, q), 0), armR = v3(0, 0, 0.1), armL = v3(0, 0, -0.1), face = "awe" }, v3(-0.25, 0.05, 0.35), true)
		sea(t, 1, 1)
		key(v3(4.5, 8, 6), v3(0, 3, 0), rgb(143, 184, 255), 1.1, 20)
		rim(v3(-4.5, 6, 3), v3(0, 3, 0), rgb(255, 176, 96), 0.7, 14)
		grade(1.35, 0.85)
	end
	SHOTS[17] = function(t) -- eye to eye
		local q = seg(t, 34.6, 36.4)
		mood(rgb(15, 20, 40), nil)
		dark()
		local turn = CFrame.fromEulerAnglesYXZ(0, -0.72, 0)
		local o: WhaleLook = { at = turn, s = 1, eye = mix(0.62, 0.9, io(t, 34.6, 35.4)), pu = mix(0.5, 0.36, io(t, 35.1, 35.5)), side = -1, lines = 0.5, amp = 0.9, water = 0.2 }
		o.at = cfn(v3(2, 5.2, -9) - eyePlace(o, t).Position) * turn
		local e = v3(2, 5.2, -9)
		local at = v3(e.X - 3.9, 0, e.Z - 0.6)
		shot(v3(at.X + mix(2.6, 3.4, q), mix(4.6, 4.8, q), e.Z - mix(8.6, 7.4, q)), v3(at.X + mix(2.5, 2.4, q), 4.6, e.Z), 48)
		sky(0.38, 1, 0.85)
		glints(t, 6, 0.9, true)
		whale(t, o)
		local r = io(t, 35, 35.9)
		local p: VfxKit.PropsPose = { pos = at, rot = v3(0, -pi / 2, 0), head = v3(0.08, 0, 0), armL = v3(0, 0, -0.08), face = if q < 0.55 then "awe" else "smile" }
		boy:pose(p)
		p.armR = boy:reach(true, mix3(v3(e.X - 3.6, 1.4, e.Z + 1.5), v3(e.X, 4.6, e.Z + 0.1), r))
		stand(t, p, v3(-0.2, 0, 0.1), true)
		sea(t, 1, 0)
		key(v3(e.X - 1.6, 5.6, e.Z - 3.2), v3(at.X, 4, at.Z), rgb(255, 226, 176), 0.95, 14)
		rim(at + v3(-3, 5, 2), at + v3(0, 4, 0), rgb(95, 155, 255), 0.95, 14)
		grade(1, 1, 8)
	end
	local LAST: WhaleLook = { at = cfn(-1, 17, -24) * CFrame.fromEulerAnglesYXZ(0, 1.35, 0), s = 1.45, side = -1 }
	local CORE = LAST.at * (HEART * 1.45)
	SHOTS[18] = function(t) -- the light runs into its heart
		local q, d = seg(t, 36.4, 38.2), ease(seg(t, 36.55, 37.95))
		mood(rgb(13, 18, 38):Lerp(rgb(6, 8, 16), d), nil)
		dark()
		shot(v3(mix(2.4, 1.6, q), 1.7, mix(15.5, 14, q)), v3(0, 10, -20), 58)
		sky(mix(0.42, 0.05, d), 1 - d * 0.9, 0.85)
		glints(t, 6, 1 - 0.9 * d, true)
		LAST.drain, LAST.eye, LAST.water, LAST.lines = d, 0.8 * (1 - seg(d, 0, 0.3)), nil, 0.6
		whale(t, LAST)
		local shut = seg(t, 37.9, 38.15)
		for i = 1, if rich then 80 else 24 do -- sparks of light into the heart
			local u = (t * 0.9 + hash(i, 61)) % 1
			local s: number = 0.1 + 0.95 * hash(i, 62)
			local from = LAST.at * (v3((hash(i, 63) - 0.5) * 6, (hash(i, 64) - 0.5) * 5, (s - 0.42) * LONG) * 1.45)
			sw:glow(W * mix3(from, CORE, u ^ 1.6), 0.35 + 0.5 * hash(i, 65), if i % 3 == 0 then GOLD else COOL, 1 - sin(pi * u) * d * (1 - shut), "glow_soft", 8, 2.4)
		end
		sw:glow(W * CORE, 4 + 14 * d - 13 * shut, rgb(255, 214, 150), 1 - 0.75 * d, "glow_soft", 9, 2)
		sw:glow(W * CORE, 2 + 5 * d - 5 * shut, WHITE, 1 - d, "glow_soft", 9.2, 2.6)
		stand(t, { pos = Vector3.zero, head = v3(0.35, 0, 0), armR = v3(0.2 * d, 0, 0.1), armL = v3(0.2 * d, 0, -0.1), face = "awe" }, v3(0, 0.05, -0.6 * d), true)
		sea(t, 1 - 0.8 * d, 1 - d)
		key(v3(4.5, 8, 6), v3(0, 3, 0), rgb(143, 176, 255), mix(1.1, 0.25, d), 20)
		rim(v3(0, 9, -6), v3(0, 3, 0), rgb(255, 217, 160), 1.3 * d * (1 - shut), 20)
		grade(1.35, 0.85)
	end
	SHOTS[19] = function(t) -- burst
		local e = t - 38.2
		mood(rgb(5, 7, 15), nil)
		dark()
		shot(v3(1.6, 1.7, 14 + e * 0.7), v3(0, 9.5, -20), 62, 0, 0.4 * exp(-e * 2))
		sky(0.28 + 0.3 * exp(-e * 5), 0.8, 0.9)
		glints(t, 0, 0.8, true)
		burst(CORE, e)
		local push = io(t, 38.45, 39.2)
		stand(t, {
			pos = v3(0, 0, 0.8 * push), hip = v3(0.25 * push, 0, 0), head = v3(0.1, 0, 0), armR = v3(1.75 * push, 0, 0.1 + 0.75 * push), armL = v3(-0.5 * push, 0, -0.1 - 0.6 * push),
			legL = v3(0.45 * push, 0, 0), legR = v3(-0.35 * push, 0, 0), drop = -0.12 * push, face = "shock",
		}, v3(0, 0.3, 1.8 * seg(e, 0.1, 0.4)))
		sea(t, 1, 0)
		local light = 1 - 0.75 * exp(-e * 0.5)
		for i = 1, 14 do -- the water is stirred up: his reflection breaks into dark strips, the light into bright ones
			local h = (i - 0.6) * 0.42
			local f = lens.Y / (lens.Y + h) -- where the lens sees this height in the water
			local at = lens + (v3(0.16 * math.sqrt(h) * sin(h * 5 - e * 7), -h, 0.8 * push) - lens) * f
			local wide = if h > 4.2 then 1.5 elseif h > 2.2 then 2.6 else 2.2
			sw:picture(W * cfn(at.X, 0.04 + i * 0.002, at.Z) * LYING, wide * f * (1.4 + 0.3 * sin(i * 2.4 + e * 5)), (2.1 + 0.8 * hash(i, 74)) * f, rgb(12, 10, 26), 0.12 + 0.03 * i, "dark_soft", 1)
		end
		for i = 1, 40 do
			local z = 13 - 60 * hash(i, 71) ^ 2
			local far = (lens.Z - z) / 14
			local x = 1.6 * (1 - far) - 1.5 * far + (hash(i, 72) - 0.5) * 9 * far + 0.3 * sin(e * 4 + i)
			sw:picture(W * cfn(x, 0.03, z) * LYING, (0.8 + 2.4 * hash(i, 73)) * far, 0.35 * far, if i % 3 == 0 then WARM else WHITE, light + (1 - light) * (0.5 + 0.5 * sin(e * 6 + i * 1.7)), "glow_soft", 2)
		end
		sw:glow(W * (v3(1, -1, 1) * CORE), 80, rgb(255, 230, 235), 1 - 0.9 * exp(-e * 0.6), "glow_soft", 0, 1.4)
		key(v3(0, 12, -10), v3(0, 3, 0), rgb(255, 240, 216), 3 * exp(-e * 1.1), 40)
		rim(v3(6, 6, -4), v3(0, 3, 0), rgb(111, 168, 255), 1.8 * exp(-e * 0.8), 20)
		grade(1, 1.1)
	end
	SHOTS[20] = function(t) -- the wave runs through his room
		local q, up = seg(t, 40.35, 43.7), io(t, 41.7, 43)
		shot(v3(mix(8.4, 7.2, q), mix(8.6, 6.4, q), mix(10.8, 11.6, q)), v3(-1.2, mix(4, 6.2, q), 0), 66)
		starRoom(t)
		whale(t, { at = cfn(mix(16, -4, q), 27, -22) * ang(0, 1.3, 0), s = 0.8, ghost = true, amp = 1 * seg(t, 42.2, 43.6), lines = 0.6 })
		stand(t, {
			pos = v3(0, 0, 4), rot = v3(0, mix(0, -0.5, up), 0), drop = mix(-1.05, 0, up), hip = v3(mix(-0.75, 0, up), 0, 0), legR = v3(mix(1.35, 0, up), 0, 0), legL = v3(mix(-0.85, 0, up), 0, 0),
			armR = v3(mix(0.9, 0, up), 0, 0.1), armL = v3(mix(0.7, 0, up), 0, -0.1), head = v3(mix(-0.2, 0.3, up), 0, 0), face = if up > 0.5 then "awe" else "calm",
		}, v3(0, 0.05, 0.5 * (1 - up)))
		key(v3(2, 7, 9), v3(0, 3, 4), rgb(169, 198, 255), 0.6, 16)
		rim(v3(-3, 6, 1), v3(0, 3, 4), rgb(111, 157, 255), 0.9 * seg(t, 41.5, 43), 14)
		grade(1.35, 0.85)
	end
	SHOTS[21] = function(t) -- a star lands on his hand
		local q, r = seg(t, 43.7, 46.3), io(t, 43.9, 44.7)
		shot(v3(mix(-0.2, 0.5, q), mix(4.5, 4.75, q), mix(11.4, 10.2, q)), v3(-0.1, mix(4.3, 4.5, q), 4), 46)
		starRoom(t)
		whale(t, { at = cfn(mix(4, -14, q), 19.5, -34) * ang(0, 1.45, 0), s = 0.8, ghost = true, amp = 0.95, lines = 0.5 })
		stand(t, {
			pos = v3(0, 0, 4), rot = v3(0, pi - 0.35, 0), head = v3(mix(0.35, -0.12, io(t, 44.4, 45)), -0.12, 0), armR = v3(1.32 * r, 0, -0.18 * r), armL = v3(0.05, 0, -0.08), face = if t < 45.15 then "awe" else "smile",
		}, v3(0.15, 0.05, -0.2))
		local s = boy:hand(true) + v3(0, 0.62, 0) + v3(-1.2, 3.4, 0.6) * (1 - io(t, 43.7, 45)) + v3(0, 0.05 * sin(t * 3), 0)
		starLight(s, 0.24 + 0.12 * (if t > 45 then exp(-(t - 45) * 3) else 0), 1, t)
		key(s, v3(0, 4.5, 4), rgb(255, 217, 160), 0.75, 7)
		rim(v3(-3, 6, 2), v3(0, 4, 4), rgb(111, 157, 255), 0.9, 14)
		moon(v3(3, 7, 14), v3(0, 3, 4), rgb(150, 176, 255), 0.5, 30)
		grade(1, 1, 7)
	end
	SHOTS[22] = function(t) -- the whole picture
		local q = seg(t, 46.3, 48.2)
		shot(v3(mix(4.2, 3.2, q), mix(1.3, 1.6, q), mix(13.4, 13, q)), v3(mix(-0.4, 0, q), mix(9.2, 9.8, q), -3), 74)
		starRoom(t)
		whale(t, { at = cfn(mix(7, -3, q), 19.5, -9) * ang(0, 1.25, 0), s = 0.62, ghost = true, amp = 0.95, lines = 0.9 })
		stand(t, { pos = v3(0, 0, 4), rot = v3(0, 0.15, 0), head = v3(0.6, 0, 0), armR = v3(0.25, 0, 0.15), armL = v3(0.1, 0, -0.1), face = "awe" }, v3(0.2, 0.05, 0.2))
		key(v3(3, 7, 9), v3(0, 3, 4), rgb(169, 198, 255), 0.6, 16)
		rim(v3(-3, 6, 1), v3(0, 3, 4), rgb(255, 192, 112), 0.7, 14)
		grade(1.35, 0.85)
	end
	local function tube2(v: Vector3): CFrame -- shortest turn from "up" to v
		return CFrame.fromAxisAngle(Vector3.yAxis:Cross(v), math.acos(v.Y))
	end
	SHOTS[23] = function(t) -- the telescope turns round
		local q, z = io(t, 48.3, 49.5), io(t, 49.2, 50.4)
		local cp = v3(8.4, 8.4, 9.4)
		local td = (cp - PIVOT).Unit
		local a = mix(math.atan2(AIM.X, -AIM.Z), math.atan2(td.X, -td.Z), q)
		local e = mix(math.asin(AIM.Y), math.asin(td.Y), q)
		local d = v3(sin(a) * cos(e), sin(e), -cos(a) * cos(e))
		local turn = cfn(PIVOT) * tube2(d) * tube2(AIM):Inverse() * cfn(-PIVOT)
		local tip = PIVOT + d * 10.2
		shot(mix3(cp + v3(0.4, 0.3, 0.5), cp, z), mix3(v3(0, 7.6, 0), tip, z), mix(66, 44, z))
		starRoom(t, turn)
		whale(t, { at = cfn(-20, 26, -26) * ang(0, 1.3, 0), s = 0.8, ghost = true, amp = 0.95 })
		local op = steps(t, { { 49.85, 0 }, { 50.05, 0.55 }, { 50.15, 0.4 }, { 50.3, 1.15 } })
		local plane = W * CFrame.lookAt(tip + d * 0.16, tip - d)
		if d:Dot(lens - tip) > 0 then
			sw:picture(plane, 2.04, 2.04, rgb(4, 9, 28), 0, "glow_soft", 1, { 112, 112, 32, 32 }, true)
			if op > 0.02 then
				local i, cell, flat = lid(min(op, 0.95))
				if op < 0.93 then
					sw:picture(plane * cfn(0, 0, 0.02), 1.96, 1.96 * flat, WHITE, 0, "eye_open", 1.2, { cell[1] + 128, cell[2], 256, 256 })
				else
					local h = 0.95
					sw:picture(plane * cfn(0, 0, 0.02), 1.96, 1.96, WHITE, 0, "eye_whole", 1.2, { 512 - 256 * h, 256 - 256 * h, 512 * h, 512 * h }, true)
				end
				pupil(plane * cfn(0, 0, 0.03), 0.98, mix(0.5, 0.28, io(t, 50.35, 50.45)) * (if i > 5 then 1 else 0))
				glint(plane * cfn(0, 0, 0.04), 0.98, seg(op, 0.45, 0.6))
			end
		end
		key(cp + v3(1, 1.5, 0), tip, rgb(169, 198, 255), 0.7, 16)
		rim(tip + d * 1.4, tip, rgb(255, 192, 96), 0.7 * min(1, op), 8)
		grade(0.9, 1.1)
	end

	------------------------------------------------------------------ the film
	local now = 0
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local t = j.t
		local n = 1
		for i, at in CUTS do
			if t >= at then
				n = i
			end
		end
		if n ~= now then -- cut: put everything away, then what this place needs
			now = n
			room:clear()
			set:clear()
			if n <= 3 or n == 5 then
				solidAgain()
				film.enter()
			elseif n ~= 13 and (n < 6 or n > 8) then
				set:show("StarSky")
			end
			starsDim = -1
		end
		cut:bars(1)
		SHOTS[n](t)
		sw:flush()
		local black = max(1 - seg(t, 0, 0.35), seg(t, 6.72, 6.9) * (1 - seg(t, 6.9, 7.1)), if t < 6.9 then 0 else 1 - seg(t, 6.9, 7.1))
		if t > 7.2 then
			black = max(if t < 15.6 then seg(t, 15.42, 15.6) else 1 - seg(t, 15.6, 15.75), if t < 25.7 then seg(t, 25.5, 25.68) else 1 - seg(t, 27, 27.05), if t >= 50.62 then 1 else 0)
		end
		local white = if t > 38.2 and t < 40.35 then min(1, 0.5 * exp(-(t - 38.2) * 16) + ease(seg(t, 39.75, 40.35))) elseif t >= 40.35 and t < 41 then (1 - seg(t, 40.35, 40.9)) ^ 2 else 0
		if white > 0 then
			cut:cover(PALE, white)
		else
			cut:cover(BLACK, black)
		end
		return false
	end)
end

return { kind = "burst", life = LIFE, build = build }
