--!strict
-- Bolts: three kinds of lightning, each with its own idea, its own material and its own way to end (movement: BoltMoves.luau, pictures: tools/bolt_textures.py).
--   sky   = he throws a spear, on purpose past the man: it stands in the ground as a lightning rod. A feeler comes down in steps, the strike runs up the same way, twice
--           more it lights up weaker, then the channel falls into beads. In the grass stays a burnt fern
--   arc   = he borrows the light of the street: lamp after lamp goes out, the current jumps into his hand, is pressed into a ball and leaves through the palm. Later the lamps come back
--   black = palm on the floor: black lightning runs along the ground and stands up as thorns that lift the attacker. They stand still like a held breath, then the fist closes
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Bolts.REACH in front).
-- sky: ctx.rod (optional) = upper end of the spear that stands in the ground (Vector3). arc: ctx.points (optional) = the lamps, in the order in which they go out,
--      ctx.hand (optional) = function that gives the place of the palm now. The spear itself and the lamps belong to the game.
-- What the game does itself: play the movement, move both people, damage. The times to do it at are in Bolts.TIMES.
-- Never more than 3 bright jumps in one second.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Lightning = require(script.Parent.Lightning)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local Cuts = require(script.Parent.Cuts)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID, ONCE, LOOP = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot, Enum.ParticleFlipbookMode.Loop
local ALONG = Enum.ParticleOrientation.VelocityParallel
local FRONT = Enum.NormalId.Front
local seg, smooth, plane, fling = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane, Wonders.tools.fling
local burst, ring = Marvels.tools.burst, Marvels.tools.ring
local streakCard = Cuts.tools.streakCard

local Bolts = {}
Bolts.LIFE = { sky = 4.7, arc = 3.9, black = 4.5 }
Bolts.REACH = { sky = 8, arc = 8.4, black = 8.4 }
-- moments for the game. sky: the spear leaves the hand, stands, the strike, when he is thrown. arc: the first lamp goes out, the light is in the hand, the palm hits, he is thrown, the lamps come back
-- black: the palm hits the floor, he is caught (and lifted 2.5 studs), the fist closes
Bolts.TIMES = {
	sky = { throw = 0.36, stuck = 0.52, hit = 1.72, thrown = 2.0 },
	arc = { first = 0.04, taken = 0.56, hit = 1.30, thrown = 1.84, back = 2.50 },
	black = { plunge = 0.40, hit = 0.86, crush = 2.36 },
}

type Frame = (number, number, number) -> Vector3 -- ahead, up, to the right (studs, counted from the feet of the user)
type Stage = { k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random, ctx: any }

------------------------------------------------------------------------------------------------ tools
-- a bolt out of short beams that gets a new shape some times a second, from .. to are asked again every time
local function crackle(job: Job, from: number, stop: number, rate: number, parts: number, tint: Color3, hot: Color3, wide: number, tip: number, bend: number, teeth: number, rng: Random, floor: number?, ends: (number) -> (Vector3?, Vector3))
	local bolt = Lightning.new(job.model, parts, tint, wide, tip, hot, true)
	local last = -1
	Runner.every(job, function(j: Job): boolean?
		if j.t < from then
			return false
		end
		if j.t >= stop then
			Lightning.show(bolt, false)
			return true
		end
		local step = math.floor((j.t - from) * rate)
		if step ~= last then
			last = step
			local a, b = ends(j.t)
			if a then
				Lightning.strike(bolt, a, b, bend, teeth, rng, floor)
			end
			Lightning.show(bolt, a ~= nil)
		end
		return false
	end)
end
-- a point of light with long thin rays: hot in the middle, coloured around it (no comic star)
local function star(job: Job, p: Vector3, at: number, size: number, color: Color3, turn: number)
	local home = Build.anchor(job.model, CFrame.new(p))
	burst(job, home, at, 1, "glow_soft", { Name = "Halo", Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Color = Build.cs(color), LightEmission = 0.95, Size = Build.ns(size * 0.62, size * 0.30), Transparency = Build.ns(0.1, 1), ZOffset = 1.5 })
	for i = 0, 1 do
		burst(job, home, at, 1, "glint_star4", { Name = "Rays", Lifetime = NumberRange.new(0.20 - 0.06 * i), Speed = NumberRange.new(0), Rotation = NumberRange.new(turn + 41 * i), Color = Build.cs(color:Lerp(WHITE, 0.5)), LightEmission = 1, Brightness = 1.6, Size = Build.ns({ 0, size * (0.9 - 0.3 * i) }, { 0.3, size * (1.05 - 0.35 * i) }, { 1, size * 0.4 }), Transparency = Build.ns(0, 0.3), ZOffset = 1.7 })
	end
end
local function smoke(k: number, tone: Color3, life: number, size: number, clear: number): { [string]: any }
	return { Name = "Smoke", Lifetime = NumberRange.new(life * 0.6, life), Speed = NumberRange.new(1.5 * k, 5 * k), SpreadAngle = Vector2.new(60, 60), Drag = 2, Acceleration = v3(0, 3 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-30, 30), Color = Build.cs(tone), LightEmission = 0, LightInfluence = 0.6, Size = Build.ns(size * 0.4 * k, size * k), Transparency = Build.ns({ 0, clear }, { 0.5, clear + 0.15 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE }
end
local function sparks(k: number, tone: Color3, hot: Color3, speed: number, spread: number, size: number, life: number): { [string]: any }
	return { Name = "Sparks", Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(speed * 0.35 * k, speed * k), SpreadAngle = Vector2.new(spread, spread), Drag = 1.4, Acceleration = v3(0, -46 * k, 0), Lifetime = NumberRange.new(life * 0.4, life), Size = Build.ns({ 0, size * 3 * k }, { 1, 0.05 * k }), Color = Build.cs({ 0, hot }, { 0.4, tone }, { 1, tone }), LightEmission = 0.8, Brightness = 1.5, Transparency = Build.ns(0), ZOffset = 0.5 }
end

------------------------------------------------------------------------------------------------ sky
local function sky(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local THROW, STUCK, HIT = Bolts.TIMES.sky.throw, Bolts.TIMES.sky.stuck, Bolts.TIMES.sky.hit
	local gold, amber, violet, pale = rgb(255, 196, 60), rgb(255, 128, 26), rgb(150, 104, 255), rgb(255, 246, 214)
	local foot = there + dir * 5.0 * k - side * 2.25 * k -- here the point of the spear is in the ground
	local top: Vector3 = s.ctx.rod or foot + (dir * -0.60 + UP * 0.80 + side * 0.06) * 4.75 * k
	local heart = there + UP * 2.7 * k
	-- 1. the throw: a clean line in the air, earth jumps where the point goes in, the metal hums
	local hand = at(3.9, 3.9, 0.4)
	local line = streakCard(job, "soft_band", 0.55, 0.1)
	Runner.every(job, function(j: Job): boolean?
		local q = seg(j.t, THROW, STUCK)
		if q > 0 then
			local old = seg(j.t, STUCK, STUCK + 0.22)
			local head = hand:Lerp(foot + UP * 0.8 * k, q)
			line(hand:Lerp(head, 0.15 + 0.5 * old), head, (0.42 - 0.3 * old) * k, Vector3.zero, 0, 1, 0.35 + 0.65 * old, pale)
			return old >= 1
		end
		return false
	end)
	local ground = Build.anchor(job.model, CFrame.lookAt(foot + UP * 0.15 * k, foot + UP * 0.15 * k - dir * 0.6 + UP))
	burst(job, ground, STUCK, if phone then 4 else 10, "flip_rock_4x4", { Name = "Clods", EmissionDirection = FRONT, Speed = NumberRange.new(7 * k, 16 * k), SpreadAngle = Vector2.new(34, 34), Acceleration = v3(0, -52 * k, 0), Lifetime = NumberRange.new(0.35, 0.6), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-300, 300), Size = Build.ns(0.16 * k, 0.12 * k), Color = Build.cs(rgb(92, 78, 60)), LightEmission = 0, LightInfluence = 0.7, Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = LOOP, FlipbookStartRandom = true, FlipbookFramerate = NumberRange.new(0) })
	burst(job, ground, STUCK, if phone then 2 else 4, "flip_puff_4x4", smoke(k, rgb(150, 142, 120), 0.7, 1.1, 0.35))
	ring(job, foot + UP * 0.1 * k, STUCK, "ring_wind", 0.6 * k, 5 * k, 0.35, rgb(216, 220, 208), 0.1, 0.4)
	-- 2. the air is charged: small blue brushes stand on the upper end of the spear, dust and grass rise (St. Elmo's fire)
	for i = 1, if phone then 2 else 4 do
		local reach = rng:NextNumber(0.5, 1.0) * k
		crackle(job, 1.02 + 0.07 * i, HIT, 16, 4, violet, rgb(236, 228, 255), 0.05 * k, 0.012 * k, 0.12 * k, 0.07 * k, rng, nil, function(t: number): (Vector3?, Vector3)
			if rng:NextNumber() > 0.35 + 0.55 * seg(t, 1.0, HIT) then
				return nil, top
			end
			local grow = reach * (0.5 + 1.3 * seg(t, 1.1, HIT))
			return top, top + (UP + dir * rng:NextNumber(-0.8, 0.8) + side * rng:NextNumber(-0.8, 0.8)).Unit * grow
		end)
	end
	local field = Build.anchor(job.model, CFrame.new(there + dir * 2.2 * k + UP * 0.1 * k))
	field.Size = v3(9, 0.2, 7) * k
	for i = 0, if phone then 1 else 4 do
		burst(job, field, 1.0 + 0.14 * i, if phone then 3 else 5, "dust_ring", { Name = "Rising", Speed = NumberRange.new(1.2 * k, 3 * k), SpreadAngle = Vector2.new(10, 10), Acceleration = v3(0, 7 * k, 0), Lifetime = NumberRange.new(0.5, 0.9), Rotation = NumberRange.new(0, 360), Size = Build.ns({ 0, 0 }, { 0.2, 0.05 * k }, { 1, 0.03 * k }), Color = Build.cs(rgb(206, 186, 255)), LightEmission = 0.7, Transparency = Build.ns(0.1, 0.5) })
	end
	Screen.hold(job, 0.98, HIT - 0.04, 0.45, -0.07, 0.08, -0.25)
	-- 3. one flash in its true order. All its pictures show the same way through the air
	local base, mid, cloud = top, top + UP * 16 * k, top + UP * 48 * k
	local function layer(name: string, z: number, emission: number): ((number, Color3, number) -> (), (number, Color3, number) -> ())
		local low = streakCard(job, name .. "_lo", emission, z)
		local high = if name == "sky_leader" or name == "sky_main" then streakCard(job, name .. "_up", emission, z) else nil
		return function(clear: number, tone: Color3, shown: number)
			low(mid, base, 16 * k, Vector3.zero, 0, math.clamp((shown - 2 / 3) * 3, 0, 1), if shown > 0.68 then clear else 1, tone)
		end, function(clear: number, tone: Color3, shown: number)
			if high then
				high(cloud, mid, 32 * k, Vector3.zero, 0, math.clamp(shown * 1.5, 0, 1), clear, tone)
			end
		end
	end
	local leadLow, leadHigh = layer("sky_leader", 0.2, 0.6)
	local mainLow, mainHigh = layer("sky_main", 0.6, 0.35)
	local againLow = layer("sky_again", 0.6, 0.6)
	local beads = layer("sky_beads", 0.7, 0.5)
	local STEPS = { { 1.22, 0.60 }, { 1.31, 0.80 }, { 1.39, 0.845 }, { 1.47, 0.89 }, { 1.54, 0.93 }, { 1.61, 0.965 } } -- the feeler: a jump, a short rest, the next jump
	local AGAIN, LAST = HIT + 0.21, HIT + 0.47
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < STEPS[1][1] then
			return false
		end
		local shown, fresh = 0, 0
		for _, step in STEPS do
			if t >= step[1] then
				shown, fresh = step[2], step[1]
			end
		end
		local lead = if t < HIT then 0.12 + 0.42 * seg(t, fresh, fresh + 0.06) else 1
		leadLow(lead, WHITE, shown)
		leadHigh(lead, WHITE, shown)
		local main = if t < HIT then 1 elseif t < HIT + 0.09 then 0 else 0.25 + 0.75 * seg(t, HIT + 0.09, HIT + 0.17)
		mainLow(main, WHITE, 1)
		mainHigh(main, WHITE, 1)
		local again = 1
		if t >= AGAIN then
			again = 0.02 + 0.98 * seg(t, AGAIN + 0.04, AGAIN + 0.15)
		end
		if t >= LAST then
			again = 0.34 + 0.66 * seg(t, LAST + 0.02, LAST + 0.13)
		end
		againLow(again, WHITE, 1)
		beads(if t < HIT + 0.12 then 1 else math.max(0.05, smooth(seg(t, LAST + 0.10, LAST + 0.62))), WHITE, 1)
		return t > LAST + 0.7
	end)
	-- a spark climbs from the spear to meet the feeler
	crackle(job, 1.56, HIT, 24, 7, violet, WHITE, 0.10 * k, 0.03 * k, 0.5 * k, 0.16 * k, rng, nil, function(t: number): (Vector3?, Vector3)
		return top, top + UP * (0.6 + 4.2 * seg(t, 1.56, HIT)) * k
	end)
	-- the light: on the place, on the clouds
	local lamp = Build.light(Build.anchor(job.model, CFrame.new(top)), rgb(255, 226, 160), 0, 46 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		lamp.Brightness = if t < HIT then 0 else 9 * math.max(1 - seg(t, HIT + 0.05, HIT + 0.2), if t >= AGAIN then 0.55 * (1 - seg(t, AGAIN + 0.03, AGAIN + 0.2)) else 0, 0.05 * (1 - seg(t, HIT, HIT + 1.0)))
		return t > HIT + 1.3
	end)
	star(job, top, HIT, 6.4 * k, rgb(255, 238, 190), 12)
	star(job, foot + UP * 0.6 * k, HIT + 0.02, 4.4 * k, rgb(255, 214, 120), 38)
	for i, spot in { top, foot + UP * 0.4 * k } do
		burst(job, Build.anchor(job.model, CFrame.new(spot)), HIT, 1, "glow_soft", { Name = "Glare", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), Color = Build.cs(rgb(255, 208, 120)), LightEmission = 0.9, Size = Build.ns(6.5 * k, 4 * k), Transparency = Build.ns(0.25, 1), ZOffset = 0.2 * i })
	end
	-- 4. the ground: a fern is burnt into the grass while the current runs out, first white-hot, then black
	local burnt, glow, under = plane(job, "fern_scorch", 0, 0.01), plane(job, "fern_scorch", 1, 0.02), plane(job, "glow_soft", 0.9, 0.0)
	local bed = CFrame.new(foot + UP * 0.05 * k) * CFrame.Angles(0, 0.5, 0)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < HIT then
			return false
		end
		local size = (3 + 12 * Motion.outCubic(seg(t, HIT, HIT + 0.16))) * k
		local cold = seg(t, HIT + 0.06, HIT + 1.7)
		burnt(bed, size, size, rgb(26, 20, 22), 0.10 + 0.90 * smooth(seg(t, 3.9, 4.6)))
		glow(bed * CFrame.new(0, 0.01, 0), size, size, if cold < 0.2 then pale:Lerp(gold, cold * 5) else gold:Lerp(rgb(220, 50, 14), seg(cold, 0.2, 0.7)), math.clamp(cold ^ 0.8, 0, 1))
		under(bed * CFrame.new(0, 0.02, 0), size * 1.15, size * 1.15, gold:Lerp(amber, cold), 0.30 + 0.70 * seg(t, HIT, HIT + 0.9))
		return t > 4.65
	end)
	for i = 1, if phone then 3 else 7 do -- current runs over the grass
		local turn = 6.283 * (i + rng:NextNumber(-0.3, 0.3)) / (if phone then 3 else 7)
		local far = rng:NextNumber(3.4, 6.2) * k
		crackle(job, HIT + 0.01, HIT + 0.20 + 0.07 * (i % 4), 22, 7, gold, WHITE, 0.17 * k, 0.03 * k, 0.6 * k, 0.24 * k, rng, foot.Y + 0.1 * k, function(t: number): (Vector3?, Vector3)
			local way = dir * math.cos(turn) + side * math.sin(turn)
			local go = math.min(1, 0.4 + seg(t, HIT, HIT + 0.12))
			return foot + UP * 0.15 * k + way * 0.4 * k, foot + UP * 0.12 * k + way * far * go
		end)
	end
	-- 5. he stands too near: it jumps over to him
	for i = 1, if phone then 1 else 3 do
		crackle(job, HIT + 0.015 * i, HIT + 0.30, 24, 7, if i == 2 then violet else gold, WHITE, 0.24 * k / i ^ 0.5, 0.10 * k, 0.55 * k, 0.22 * k, rng, nil, function(): (Vector3?, Vector3)
			return top:Lerp(foot, 0.10 + 0.22 * i), heart + v3(0, rng:NextNumber(-1.2, 0.9), 0) * k + side * rng:NextNumber(-0.5, 0.6) * k
		end)
	end
	local body = Build.anchor(job.model, CFrame.new(heart))
	body.Size = v3(1.8, 3.6, 1.2) * k
	for i = 0, 3 do
		burst(job, body, HIT + 0.02 + 0.07 * i, if phone then 2 else 3, "flip_arcs_4x4", { Name = "Crawl", Lifetime = NumberRange.new(0.10, 0.18), Speed = NumberRange.new(0), Rotation = NumberRange.new(0, 360), Size = Build.ns(1.1 * k, 1.5 * k), Color = Build.cs(rgb(255, 226, 150)), LightEmission = 0.9, Brightness = 1.6, Transparency = Build.ns(0, 0.2), ZOffset = 1.4, FlipbookLayout = GRID, FlipbookMode = ONCE })
	end
	-- 6. what flies: hot stones, clods, sparks, steam out of wet earth
	for i = 1, if phone then 4 else 11 do
		local size = rng:NextNumber(0.18, 0.46) * k
		local a = rng:NextNumber(0, 6.283)
		local way = dir * math.cos(a) + side * math.sin(a)
		local stone = Build.part(job.model, CFrame.new(foot), v3(size, size * 0.7, size * 0.9), { Color = Color3.fromRGB(74, 66, 62), Material = Enum.Material.Slate, Transparency = 1 })
		fling(job, HIT + 0.01, stone, foot + way * 0.5 * k, way * rng:NextNumber(4, 11) * k + UP * rng:NextNumber(13, 25) * k, foot.Y + size * 0.3, v3(rng:NextNumber(-9, 9), rng:NextNumber(-9, 9), 0), 4.0, function(part: BasePart, age: number)
			part.Transparency = if age < 0 then 1 else 0
			part.Color = rgb(255, 176, 70):Lerp(rgb(74, 66, 62), math.clamp(age * 2.2, 0, 1))
		end)
	end
	burst(job, ground, HIT, if phone then 12 else 34, "spark_streak", sparks(k, amber, pale, 36, 58, 0.24, 0.9))
	burst(job, Build.anchor(job.model, CFrame.new(top)), HIT + 0.01, if phone then 6 else 16, "spark_streak", sparks(k, gold, WHITE, 24, 180, 0.18, 0.7))
	burst(job, ground, HIT + 0.05, if phone then 5 else 12, "flip_puff_4x4", smoke(k, rgb(206, 198, 196), 1.7, 2.5, 0.25))
	burst(job, ground, HIT + 0.45, if phone then 3 else 7, "flip_smoke_4x4", smoke(k, rgb(120, 112, 122), 2.2, 1.9, 0.45))
	ring(job, foot + UP * 0.12 * k, HIT + 0.01, "ring_wave", 2 * k, 21 * k, 0.5, rgb(255, 232, 188), 0.5, 0.25)
	ring(job, foot + UP * 0.16 * k, HIT + 0.05, "ring_wind", 2 * k, 26 * k, 0.8, rgb(214, 216, 208), 0.1, 0.45)
	for i = 0, if phone then 1 else 3 do -- glowing crumbs stay in the air
		burst(job, field, HIT + 0.25 + 0.22 * i, if phone then 3 else 6, "disc_glow", { Name = "Embers", Speed = NumberRange.new(1.5 * k, 5 * k), SpreadAngle = Vector2.new(35, 35), Drag = 1, Acceleration = v3(-2 * k, 2 * k, 0), Lifetime = NumberRange.new(0.8, 1.7), Size = Build.ns({ 0, 0.09 * k }, { 1, 0 }), Color = Build.cs({ 0, pale }, { 0.3, amber }, { 1, rgb(200, 40, 16) }), LightEmission = 0.9, Transparency = Build.ns(0) })
	end
	Screen.pulse(job, HIT, 0.32, rgb(255, 236, 206), 0.16, 0.10, 0)
	Screen.kick(job, HIT + 0.02, 1.5, 0.55, foot, 80 * k)
	Screen.kick(job, AGAIN + 0.02, 0.4, 0.2, foot, 60 * k)
end

------------------------------------------------------------------------------------------------ arc
local CORDS = { "arc_a", "arc_b", "arc_c", "arc_d" }
-- the painted current between two moving points: a new one of four pictures, turned and bent anew, some 20 times a second
local function cord(job: Job, from: number, stop: number, wide: number, sag: number, rng: Random, z: number, ends: (number) -> (Vector3, Vector3, number)): ()
	local cards = {}
	for i, name in CORDS do
		cards[i] = streakCard(job, name, 0.55, z)
	end
	local last, use, bend, flip = -1, 1, Vector3.zero, false
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < from then
			return false
		end
		local step = math.floor((t - from) * 20)
		if step ~= last then
			last = step
			cards[use](Vector3.zero, UP, 0, Vector3.zero, 0, 0, 1, WHITE)
			use = (use + rng:NextInteger(1, 3) - 1) % 4 + 1
			bend = v3(rng:NextNumber(-1, 1), rng:NextNumber(-0.7, 1.2), rng:NextNumber(-1, 1)) * sag
			flip = rng:NextNumber() < 0.5
		end
		local a, b, clear = ends(t)
		if t >= stop then
			clear = 1
		end
		if flip then
			a, b = b, a
		end
		cards[use](a, b, wide, bend, 0, 1, clear, WHITE)
		return t >= stop
	end)
end
local function arc(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local T = Bolts.TIMES.arc
	local TAKEN, HIT, THROWN, BACK = T.taken, T.hit, T.thrown, T.back
	local cyan, deep, pale = rgb(70, 226, 246), rgb(40, 120, 255), rgb(226, 255, 252)
	local lamps: { Vector3 } = s.ctx.points or { at(19.5, 7.1, -5.4), at(12.5, 7.1, -5.4), at(5.5, 7.1, -5.4), at(-1.5, 7.1, -5.4) }
	local HAND = { { 0, 0.4, 2.0, 1.05 }, { 0.3, 0.65, 5.3, 0.8 }, { 0.56, 0.05, 5.75, 0.7 }, { 0.66, 0, 5.6, 0.8 }, { 0.8, -0.45, 3.7, 1.35 }, { 1.0, -0.8, 2.3, 1.4 }, { 1.16, -0.9, 2.2, 1.35 }, { 1.22, 0.6, 2.4, 1.0 }, { 1.26, 2.7, 2.75, 0.6 }, { HIT, 4.45, 3.0, 0.2 }, { 2.3, 4.3, 2.9, 0.25 }, { 2.9, 3.0, 2.6, 0.7 }, { 3.3, 2.7, 2.85, 0.75 }, { 9, 2.7, 2.8, 0.75 } }
	local live: (() -> Vector3)? = s.ctx.hand
	local function palm(t: number): Vector3
		if live then
			return live()
		end
		for i = 2, #HAND do
			local a, b = HAND[i - 1], HAND[i]
			if t <= b[1] then
				local q = math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
				return at(a[2], a[3], a[4]):Lerp(at(b[2], b[3], b[4]), q)
			end
		end
		return at(2.7, 2.8, 0.75)
	end
	local heart = there + UP * 2.8 * k
	-- 1. lamp after lamp gives its light away: it jumps to the next one and the next one, the last one gives it to the hand
	local n = #lamps
	local HOP = (TAKEN - T.first) / n
	for i, lamp in lamps do
		local go = T.first + HOP * (i - 1)
		local to: Vector3? = lamps[i + 1]
		local stay = go + (if to then HOP + 0.07 else 0.30)
		local function ends(t: number): (Vector3, Vector3, number)
			return lamp, to or palm(t), 0.6 * seg(t, stay - 0.08, stay)
		end
		cord(job, go, stay, (2.2 + 0.45 * i) * k, 0.10 * k, rng, 0.4, ends)
		if not phone then
			cord(job, go + 0.02, stay - 0.03, 1.2 * k, 0.32 * k, rng, 0.3, ends)
		end
		star(job, lamp, go, (2.2 + 0.2 * i) * k, pale, 17 * i)
		local spot = Build.anchor(job.model, CFrame.new(lamp))
		burst(job, spot, go, if phone then 4 else 9, "spark_streak", sparks(k, cyan, WHITE, 11, 120, 0.16, 0.9))
		-- the light itself on its way: one bright spot that runs along the current
		local run = Build.glowCard(job.model, CFrame.new(lamp), "glow_soft", cyan, 0.5)
		Runner.every(job, function(j: Job): boolean?
			local q = seg(j.t, go, go + HOP)
			-- empty glass keeps a dull rest that dies away
			run(2.6 * k, if j.t < go or q >= 1 then 1 else 0.35 + 0.4 * q)
			return q >= 1
		end)
	end
	-- 2. in his hand: a ball of current. While the hand goes to the hip it is pressed smaller and brighter
	local core, shell = Build.anchor(job.model, CFrame.new(palm(0))), Build.anchor(job.model, CFrame.new(palm(0)))
	local lampHand = Build.light(core, rgb(176, 240, 250), 0, 13 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local p = palm(t)
		core.CFrame, shell.CFrame = CFrame.new(p), CFrame.new(p)
		lampHand.Brightness = if t < TAKEN then 2 * seg(t, 0.3, TAKEN) elseif t < HIT then 1.8 + 1.0 * seg(t, 0.8, 1.2) + 0.1 * math.sin(t * 41) elseif t < THROWN then 2.6 + 0.6 * (1 - seg(t, HIT, HIT + 0.3)) + 0.12 * math.sin(t * 57) else 2.6 * (1 - seg(t, THROWN, THROWN + 0.4))
		return t > THROWN + 0.45
	end)
	local BORN, GONE = TAKEN - 0.10, HIT + 0.02
	local life = GONE - BORN
	burst(job, shell, BORN, 1, "plasma_4x4", { Name = "Ball", LockedToPart = true, Lifetime = NumberRange.new(life), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(70), Color = Build.cs(WHITE), LightEmission = 0.55, Brightness = 1.3, Size = Build.ns({ 0, 0.3 * k }, { 0.16, 1.35 * k }, { 0.42, 1.2 * k }, { 0.80, 0.62 * k }, { 1, 0.7 * k }), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = LOOP, FlipbookFramerate = NumberRange.new(20), ZOffset = 1.0 })
	burst(job, core, BORN, 1, "glow_soft", { Name = "Halo", LockedToPart = true, Lifetime = NumberRange.new(life), Speed = NumberRange.new(0), Color = Build.cs(cyan), LightEmission = 0.9, Size = Build.ns({ 0, 0.6 * k }, { 0.16, 3.0 * k }, { 0.8, 2.0 * k }, { 1, 2.8 * k }), Transparency = Build.ns(0.45, 0.25), ZOffset = 0.6 })
	for i = 0, if phone then 2 else 5 do -- lines are pulled in
		burst(job, core, 0.74 + 0.075 * i, 1, "pull_lines", { Name = "Pull", LockedToPart = true, Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Rotation = NumberRange.new(61 * i), Color = Build.cs(if i % 2 == 0 then cyan else pale), LightEmission = 0.8, Size = Build.ns((2.4 - 0.2 * i) * k, (1.7 - 0.2 * i) * k), Transparency = Build.ns(0.25, 0.4), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 1.2 })
	end
	for i = 1, if phone then 1 else 3 do -- it bites at his arm and at the wet floor
		crackle(job, TAKEN + 0.04 + 0.05 * i, HIT - 0.04, 18, 6, cyan, WHITE, 0.07 * k, 0.02 * k, 0.28 * k, 0.13 * k, rng, at(0, 0.08, 0).Y, function(t: number): (Vector3?, Vector3)
			if rng:NextNumber() > 0.62 then
				return nil, heart
			end
			local p = palm(t)
			return p, if i == 1 then v3(p.X, at(0, 0.1, 0).Y, p.Z) + (dir * rng:NextNumber(-1.2, 1.2) + side * rng:NextNumber(0, 1.4)) * k else p + v3(rng:NextNumber(-1, 1), rng:NextNumber(-1.2, 1), rng:NextNumber(-1, 1)) * 1.3 * k
		end)
	end
	Screen.hold(job, 0.30, HIT - 0.05, 0.25, -0.05, 0.08, -0.05)
	-- 3. the palm: everything at once. The current holds him, he cannot let go
	local function beam(t: number): (Vector3, Vector3, number)
		return palm(t) + dir * 0.35 * k, heart - dir * 0.5 * k, 0.8 * seg(t, THROWN - 0.05, THROWN + 0.04)
	end
	cord(job, HIT, THROWN + 0.04, 3.8 * k, 0.05 * k, rng, 0.8, beam)
	cord(job, HIT + 0.02, THROWN, 3.0 * k, 0.40 * k, rng, 0.7, beam)
	if not phone then
		cord(job, HIT + 0.05, THROWN - 0.06, 1.7 * k, 0.55 * k, rng, 0.6, beam)
	end
	-- the hot middle of it: one steady bar of light that trembles, the current plays around it
	local bar, aura = streakCard(job, "soft_band", 0.6, 0.9), streakCard(job, "soft_band", 0.95, 0.5)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < HIT then
			return false
		end
		local a, b, gone = beam(t)
		local wide = (0.34 + 0.10 * math.sin(t * 83)) * k * (1 - 0.7 * gone)
		bar(a, b, wide, Vector3.zero, 0, 1, if t > THROWN then 1 else 0.05, pale)
		aura(a - dir * 0.4 * k, b + dir * 0.3 * k, wide * 4.2, Vector3.zero, 0, 1, if t > THROWN then 1 else 0.35, cyan)
		return t > THROWN + 0.05
	end)
	star(job, at(4.75, 3.0, 0.2), HIT - 0.01, 3.6 * k, pale, 10)
	star(job, heart - dir * 0.6 * k, HIT + 0.02, 4.0 * k, rgb(214, 255, 250), 33)
	burst(job, Build.anchor(job.model, CFrame.new(heart - dir * 0.6 * k)), HIT + 0.02, 1, "glow_soft", { Name = "Glare", Lifetime = NumberRange.new(THROWN - HIT), Speed = NumberRange.new(0), Color = Build.cs(cyan), LightEmission = 0.9, Size = Build.ns({ 0, 4.6 * k }, { 0.2, 3.2 * k }, { 1, 2.6 * k }), Transparency = Build.ns({ 0, 0.15 }, { 0.2, 0.45 }, { 1, 0.6 }), ZOffset = 0.3 })
	-- a ring stands upright around the way of the palm
	local hoop = plane(job, "ring_wave", 0.9, 0.3)
	Runner.every(job, function(j: Job): boolean?
		local q = seg(j.t, HIT, HIT + 0.26)
		local size = (1 + 6.4 * Motion.outCubic(q)) * k
		hoop(CFrame.fromMatrix(at(4.9, 3.0, 0.2) + dir * 0.8 * q * k, (side - dir * 0.45).Unit, (dir + side * 0.45).Unit), size, size, pale, if q <= 0 then 1 else 0.2 + 0.8 * q)
		return q >= 1
	end)
	local body = Build.anchor(job.model, CFrame.new(heart - UP * 0.2 * k))
	body.Size = v3(1.8, 4, 1.4) * k
	for i = 0, 6 do
		burst(job, body, HIT + 0.03 + 0.075 * i, if phone then 2 else 4, if i % 2 == 0 then "flip_arcs_4x4" else "web_electric", { Name = "Crawl", Lifetime = NumberRange.new(0.08, 0.15), Speed = NumberRange.new(0), Rotation = NumberRange.new(0, 360), Size = Build.ns(0.9 * k, 1.4 * k), Color = Build.cs(if i % 3 == 0 then pale else cyan), LightEmission = 0.9, Brightness = 1.5, Transparency = Build.ns(0, 0.25), ZOffset = 1.4, FlipbookLayout = if i % 2 == 0 then GRID else Enum.ParticleFlipbookLayout.None, FlipbookMode = ONCE })
	end
	for i = 1, if phone then 3 else 6 do -- it leaves through his feet and runs over the wet street
		local turn = 6.283 * (i + rng:NextNumber(-0.3, 0.3)) / (if phone then 3 else 6)
		local far = rng:NextNumber(2.4, 5.4) * k
		crackle(job, HIT + 0.05 + 0.03 * i, THROWN + 0.02 * i, 18, 7, if i % 2 == 0 then cyan else deep, WHITE, 0.13 * k, 0.03 * k, 0.5 * k, 0.2 * k, rng, there.Y + 0.08 * k, function(): (Vector3?, Vector3)
			if rng:NextNumber() > 0.75 then
				return nil, heart
			end
			local way = dir * math.cos(turn) + side * math.sin(turn)
			return there + UP * 0.5 * k + way * 0.5 * k, there + UP * 0.1 * k + way * far * rng:NextNumber(0.6, 1)
		end)
	end
	local wet, spill = plane(job, "glow_soft", 0.9, 0.0), plane(job, "glow_soft", 0.9, 0.01)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local on = seg(t, HIT, HIT + 0.05) * (1 - seg(t, THROWN, THROWN + 0.35))
		wet(CFrame.new(there + UP * 0.05 * k), 13 * k, 13 * k, cyan, 1 - on * (0.36 + 0.06 * math.sin(t * 61)))
		local p = palm(t)
		local ball = seg(t, 0.4, TAKEN) * (1 - seg(t, HIT, HIT + 0.1))
		spill(CFrame.new(v3(p.X, there.Y + 0.06 * k, p.Z)), 8 * k, 8 * k, cyan, 1 - 0.30 * ball)
		return t > THROWN + 0.4
	end)
	for i = 0, 2 do
		burst(job, body, HIT + 0.02 + 0.17 * i, if phone then 5 else 12, "spark_streak", sparks(k, cyan, WHITE, 26, 180, 0.2, 0.7))
	end
	-- 4. he is torn loose
	star(job, heart - dir * 0.3 * k, THROWN, 4.0 * k, pale, 50)
	ring(job, there + UP * 0.1 * k, THROWN, "ring_wave", 1.5 * k, 15 * k, 0.45, cyan, 0.8, 0.2)
	burst(job, body, THROWN, if phone then 12 else 30, "spark_streak", sparks(k, cyan, WHITE, 38, 180, 0.24, 0.9))
	burst(job, body, THROWN + 0.03, if phone then 3 else 8, "flip_mist_4x4", smoke(k, rgb(190, 226, 236), 0.9, 2.4, 0.45))
	-- 5. the hand smokes, a last thread jumps between the fingers; the lamps come back one by one
	for i = 0, if phone then 2 else 6 do
		burst(job, core, THROWN + 0.02 + 0.06 * i, 1, "flip_smoke_4x4", smoke(k, rgb(170, 196, 206), 1.0, 0.7, 0.5))
	end
	local rest = Build.anchor(job.model, CFrame.new(at(2.9, 3.0, 0.75)))
	for i = 0, if phone then 3 else 9 do
		burst(job, rest, 2.55 + 0.10 * i, 1, "flip_smoke_4x4", { Name = "Wisp", Lifetime = NumberRange.new(0.7, 1.1), Speed = NumberRange.new(1.4 * k, 2.4 * k), SpreadAngle = Vector2.new(8, 8), Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(196, 216, 224)), LightEmission = 0.1, Size = Build.ns(0.10 * k, 0.55 * k), Transparency = Build.ns(0.45, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	end
	crackle(job, 2.62, 3.30, 14, 4, cyan, WHITE, 0.05 * k, 0.02 * k, 0.10 * k, 0.06 * k, rng, nil, function(t: number): (Vector3?, Vector3)
		if rng:NextNumber() > 0.4 then
			return nil, heart
		end
		local p = palm(t)
		return p + side * 0.2 * k, p - side * 0.25 * k + UP * rng:NextNumber(-0.2, 0.3) * k
	end)
	for i = 1, n do
		local lamp = lamps[n + 1 - i]
		local on = BACK + 0.16 * (i - 1)
		burst(job, Build.anchor(job.model, CFrame.new(lamp)), on, if phone then 2 else 5, "spark_streak", sparks(k, cyan, WHITE, 7, 120, 0.13, 0.6))
		star(job, lamp, on, 1.3 * k, pale, 40 * i)
	end
	Screen.pulse(job, HIT, 0.25, rgb(214, 246, 255), 0.10, 0.12, 0)
	Screen.kick(job, HIT + 0.02, 1.0, 0.4, heart, 70 * k)
	Screen.kick(job, THROWN + 0.02, 0.8, 0.35, heart, 70 * k)
end

------------------------------------------------------------------------------------------------ black
local THORNS = { "a", "b", "c" }
local function black(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local PLUNGE, CAUGHT, CRUSH = Bolts.TIMES.black.plunge, Bolts.TIMES.black.hit, Bolts.TIMES.black.crush
	local red, hot, night = rgb(255, 34, 48), rgb(255, 214, 200), rgb(14, 10, 22)
	local far = (there - at(0, 0, 0)).Magnitude / k
	local palm = at(1.5, 0.05, 0.5)
	local over = there + UP * 4.4 * k -- the middle of the man while he hangs there
	-- 1. the palm: a dark ring, dust, small black sparks
	ring(job, palm + UP * 0.08 * k, PLUNGE, "ring_wave", 0.8 * k, 8 * k, 0.4, night, 0, 0.1)
	ring(job, palm + UP * 0.10 * k, PLUNGE + 0.02, "ring_wind", 0.8 * k, 11 * k, 0.6, rgb(240, 232, 214), 0.1, 0.35)
	local floor = Build.anchor(job.model, CFrame.new(palm + UP * 0.2 * k))
	burst(job, floor, PLUNGE, if phone then 5 else 12, "flip_puff_4x4", { Name = "Dust", Lifetime = NumberRange.new(0.5, 1.0), Speed = NumberRange.new(6 * k, 13 * k), SpreadAngle = Vector2.new(86, 86), Drag = 3, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(236, 226, 204)), LightEmission = 0.05, LightInfluence = 0.7, Size = Build.ns(0.5 * k, 1.7 * k), Transparency = Build.ns(0.15, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	star(job, palm + UP * 0.5 * k, PLUNGE, 2.6 * k, red, 15)
	-- 2. black lightning runs along the ground; light beats in its cracks as in a heart
	local BEATS = { 1.24, 1.42, 1.80, 1.98 }
	local function beat(t: number): number
		local b = 0
		for i, when in BEATS do
			if t >= when then
				b = math.max(b, (if i % 2 == 1 then 1 else 0.7) * math.exp(-(t - when) * 9))
			end
		end
		return math.max(b, smooth(seg(t, CRUSH - 0.16, CRUSH)))
	end
	local START, STOP = PLUNGE + 0.01, CAUGHT - 0.12
	local LONG = far + 1.4
	local rift, vein, shade = plane(job, "rift_floor", 0, 0.02), plane(job, "rift_vein", 1, 0.03), plane(job, "glow_soft", 0, 0.0)
	local MID = CFrame.fromMatrix(at(1.4 + LONG / 2, 0.06, 0.25), side, UP, -dir)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < START then
			return false
		end
		-- the picture is uncovered from the palm on: the plane grows with the front (it is drawn so that every part of it looks like a whole)
		local grown = LONG * (1 - (1 - seg(t, START, STOP)) ^ 2)
		local close = smooth(seg(t, CRUSH + 0.05, CRUSH + 0.9))
		local cf = MID * CFrame.new(0, 0, (LONG - grown) / 2 * k)
		rift(cf, (0.8 + 4.4 * seg(t, START, STOP)) * k * (1 - 0.6 * close), grown * k, WHITE, close)
		vein(cf * CFrame.new(0, 0.01, 0), (0.8 + 4.4 * seg(t, START, STOP)) * k * (1 - 0.6 * close), grown * k, red:Lerp(hot, 0.6 * beat(t)), math.max(1 - math.max(1 - seg(t, STOP, STOP + 0.4), 0.18 + 0.82 * beat(t)), smooth(seg(t, CRUSH + 0.02, CRUSH + 0.4))))
		shade(cf * CFrame.new(0, -0.01, 0), 6.5 * k, (grown + 4) * k, rgb(60, 10, 26), 0.55 + 0.45 * close)
		return close >= 1
	end)
	-- 3. thorns. Each one jumps up in four pictures (three shapes flicker like real lightning), then it stands like iron
	local all: { { foot: Vector3, tip: Vector3, wide: number } } = {}
	local function thorn(foot: Vector3, tip: Vector3, when: number, pick: number, z: number)
		local tall = (tip - foot).Magnitude
		local wide = tall / 3 * 1.05
		table.insert(all, { foot = foot, tip = tip, wide = wide })
		local shapes = {}
		for i, l in THORNS do
			shapes[i] = streakCard(job, "thorn_" .. l, 0, z)
		end
		local light = streakCard(job, "thorn_vein_" .. THORNS[pick], 1, z + 0.05)
		local late = rng:NextNumber(0, 0.05)
		local lean = (dir * rng:NextNumber(-1, 1) + side * rng:NextNumber(-1, 1)) * tall * 0.05
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < when then
				return false
			end
			local step = math.floor((t - when) * 28)
			local up = if step >= 5 then 1 else ({ 0.35, 0.8, 1.16, 0.96, 1.03 })[step + 1]
			local use = if step < 4 then (pick + step) % 3 + 1 else pick
			local gone = seg(t, CRUSH + late, CRUSH + late + 0.07)
			local shake = if t > CRUSH - 0.16 and t < CRUSH + late then (dir * math.sin(t * 190 + z * 40) + side * math.cos(t * 170 + z * 30)) * 0.05 * k else Vector3.zero
			local head = foot + (tip - foot) * up + shake
			for i, card in shapes do
				card(head, foot, wide * (if step < 4 then 1.15 else 1), lean, 0, 1, if i == use and gone < 1 then gone else 1, WHITE)
			end
			local glow = math.max(if step < 6 then 0.9 - 0.12 * step else 0, beat(t - 0.02 * (pick - 1)), 0.10)
			light(head, foot, wide, lean, 0, 1, if gone >= 1 or step < 4 then 1 else 1 - (if t > CRUSH - 0.16 then 0.62 else 0.85) * glow, red:Lerp(hot, 0.25 * glow))
			return gone >= 1
		end)
		-- its foot breaks the floor
		local spot = Build.anchor(job.model, CFrame.new(foot + UP * 0.15 * k))
		burst(job, spot, when, if phone then 2 else 4, "flip_puff_4x4", smoke(k, rgb(236, 226, 206), 0.7, 1.2, 0.25))
		burst(job, spot, when, if phone then 2 else 5, "flip_rock_4x4", { Name = "Chips", Speed = NumberRange.new(8 * k, 18 * k), SpreadAngle = Vector2.new(40, 40), Acceleration = v3(0, -56 * k, 0), Lifetime = NumberRange.new(0.35, 0.6), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-300, 300), Size = Build.ns(0.17 * k, 0.12 * k), Color = Build.cs(rgb(214, 200, 172)), LightEmission = 0, LightInfluence = 0.7, Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = LOOP, FlipbookStartRandom = true, FlipbookFramerate = NumberRange.new(0) })
	end
	-- the row, left and right of the crack in turn, always higher
	local ROW = if phone then 5 else 9
	for i = 1, ROW do
		local q = (i - 0.5) / ROW
		local x = 2.6 + (far - 4.4) * q
		local way = if i % 2 == 0 then 1 else -1
		local foot = at(x, -0.1, 0.25 + way * rng:NextNumber(0.25, 0.7))
		local tall = 1.5 + 2.1 * q + rng:NextNumber(-0.25, 0.35)
		thorn(foot, foot + (UP * tall + dir * (0.30 + 0.35 * q) + side * way * rng:NextNumber(0.3, 0.8)) * k, START + (STOP - START) * q + 0.02, i % 3 + 1, 0.05 * i)
	end
	-- the last ones cross under him and close around him: tall behind, low in front, so that he stays in sight
	local CAGE = if phone then { { -2.6, 5.6, 0.9, 1 }, { -0.7, 7.6, 0.2, 2 }, { 1.5, 6.6, -0.9, 3 }, { 2.7, 3.9, -1.5, 1 }, { 4.2, 3.6, 1.3, 2 } }
		else { { -2.7, 5.4, 1.2, 1 }, { -1.6, 7.6, 1.0, 3 }, { -0.4, 8.6, -1.6, 2 }, { 0.6, 7.6, -1.5, 1 }, { 1.7, 5.4, -1.8, 3 }, { 2.5, 5.2, -2.6, 2 }, { 3.7, 3.7, 1.6, 1 }, { 4.5, 4.4, 2.2, 3 } }
	for i, c in CAGE do -- angle around him (-pi/2 = behind, seen from the right), height, how far the tip leans along, picture
		local a, tall, lean, pick = c[1], c[2], c[3], c[4]
		local out = dir * -math.cos(a + 1.57) * 2.3 + side * math.sin(a - 0.2) * 1.9
		local foot = there + (out - UP * 0.1) * k
		thorn(foot, foot + (UP * tall + dir * lean - side * math.sin(a - 0.2) * 1.5) * k, CAUGHT - 0.12 + 0.018 * i, pick, if math.sin(a - 0.2) > 0 then 0.6 + 0.05 * i else -0.4 - 0.05 * i)
	end
	star(job, over - UP * 1.2 * k, CAUGHT, 4.4 * k, red, 22)
	star(job, over - UP * 1.2 * k, CAUGHT + 0.03, 1.6 * k, hot, 48)
	-- 4. he hangs there: thin black threads jump from tip to tip and around him, nothing else moves
	for i = 1, if phone then 2 else 5 do
		crackle(job, CAUGHT + 0.03 * i, CRUSH, 11, 7, red, night, 0.16 * k, 0.05 * k, 0.55 * k, 0.2 * k, rng, nil, function(t: number): (Vector3?, Vector3)
			if rng:NextNumber() > 0.30 + 0.5 * beat(t) + 0.5 * (1 - seg(t, CAUGHT, CAUGHT + 0.3)) then
				return nil, over
			end
			local a, b = all[rng:NextInteger(ROW - 1, #all)], all[rng:NextInteger(ROW + 1, #all)]
			return a.foot:Lerp(a.tip, rng:NextNumber(0.5, 0.9)), if i % 2 == 0 and a ~= b then b.foot:Lerp(b.tip, rng:NextNumber(0.5, 0.95)) else over + v3(rng:NextNumber(-1, 1), rng:NextNumber(-1.2, 1), 0.7) * k
		end)
	end
	local cloud = Build.anchor(job.model, CFrame.new(there + UP * 2.4 * k))
	cloud.Size = v3(5, 4, 4) * k
	for i = 0, if phone then 3 else 8 do -- black crumbs rise, slowly
		burst(job, cloud, CAUGHT + 0.05 + 0.16 * i, if phone then 2 else 4, "thorn_bits", { Name = "Rise", Lifetime = NumberRange.new(0.8, 1.3), Speed = NumberRange.new(0.6 * k, 1.8 * k), SpreadAngle = Vector2.new(20, 20), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60), Size = Build.ns({ 0, 0 }, { 0.2, 0.22 * k }, { 1, 0.10 * k }), Color = Build.cs(WHITE), LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.8, 0 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = LOOP, FlipbookStartRandom = true, FlipbookFramerate = NumberRange.new(0) })
	end
	-- 5. the fist closes: every thorn breaks along its whole length, splinters, black ash that the wind takes
	for _, th in all do
		for q = 1, if phone then 1 else 2 do
			local p = th.foot:Lerp(th.tip, if phone then 0.45 else 0.25 + 0.4 * (q - 1))
			local spot = Build.anchor(job.model, CFrame.lookAt(p, p + (p - over) * v3(1, 0.2, 1) + v3(0.01, 0, 0) + UP * 0.8))
			spot.Size = v3(0.5, th.wide * 0.9, 0.5)
			burst(job, spot, CRUSH + rng:NextNumber(0, 0.05), if phone then 5 else 6, "thorn_bits", { Name = "Splinters", EmissionDirection = FRONT, Lifetime = NumberRange.new(0.5, 1.1), Speed = NumberRange.new(5 * k, 19 * k), SpreadAngle = Vector2.new(70, 70), Acceleration = v3(0, -40 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-500, 500), Size = Build.ns({ 0, th.wide * 0.42 }, { 0.7, th.wide * 0.30 }, { 1, 0 }), Color = Build.cs(WHITE), LightEmission = 0, Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = LOOP, FlipbookStartRandom = true, FlipbookFramerate = NumberRange.new(0) })
			burst(job, spot, CRUSH + 0.03, if phone then 1 else 2, "flip_smoke_4x4", { Name = "Ash", Lifetime = NumberRange.new(0.8, 1.5), Speed = NumberRange.new(1 * k, 4 * k), SpreadAngle = Vector2.new(60, 60), Drag = 2, Acceleration = v3(-3 * k, 2.5 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40), Size = Build.ns(th.wide * 0.35, th.wide * 0.9), Color = Build.cs(rgb(48, 34, 46)), LightEmission = 0, LightInfluence = 0, Transparency = Build.ns({ 0, 0.35 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE })
		end
	end
	star(job, there + UP * 3.2 * k, CRUSH, 5.4 * k, red, 5)
	star(job, there + UP * 3.2 * k, CRUSH + 0.02, 1.8 * k, hot, 40)
	ring(job, there + UP * 0.12 * k, CRUSH + 0.01, "ring_wave", 2 * k, 18 * k, 0.5, night, 0, 0.2)
	ring(job, there + UP * 0.14 * k, CRUSH + 0.04, "ring_wind", 2 * k, 23 * k, 0.8, rgb(240, 232, 214), 0.1, 0.35)
	burst(job, Build.anchor(job.model, CFrame.new(there + UP * 0.3 * k)), CRUSH + 0.36, if phone then 5 else 12, "flip_puff_4x4", { Name = "Dust", Lifetime = NumberRange.new(0.6, 1.2), Speed = NumberRange.new(6 * k, 13 * k), SpreadAngle = Vector2.new(86, 86), Drag = 3, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(236, 226, 204)), LightEmission = 0.05, LightInfluence = 0.7, Size = Build.ns(0.5 * k, 1.8 * k), Transparency = Build.ns(0.2, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	local drift = Build.anchor(job.model, CFrame.new(there + UP * 3 * k))
	drift.Size = v3(8, 5, 5) * k
	for i = 0, if phone then 2 else 5 do
		burst(job, drift, CRUSH + 0.15 + 0.16 * i, if phone then 4 else 9, "pixel", { Name = "Flakes", Lifetime = NumberRange.new(0.9, 1.8), Speed = NumberRange.new(0.5 * k, 2 * k), SpreadAngle = Vector2.new(180, 180), Acceleration = v3(-2.4 * k, -1.2 * k, 0.6 * k), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-160, 160), Size = Build.ns({ 0, 0.075 * k }, { 1, 0.03 * k }), Color = Build.cs({ 0, rgb(120, 14, 26) }, { 0.2, night }, { 1, night }), LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.8, 0.1 }, { 1, 1 }) })
	end
	Screen.hold(job, CAUGHT, CRUSH - 0.02, 0.10, -0.06, 0.12, -0.22)
	Screen.kick(job, PLUNGE + 0.02, 0.7, 0.3, palm, 60 * k)
	Screen.kick(job, CAUGHT, 1.0, 0.35, there, 70 * k)
	Screen.kick(job, CRUSH + 0.02, 1.1, 0.4, there, 70 * k)
end

------------------------------------------------------------------------------------------------
local KINDS: { [string]: (Job, Stage) -> () } = { sky = sky, arc = arc, black = black }
function Bolts.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local fwd = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local here = cf.Position
	local reach: number = Bolts.REACH[kind]
	local there: Vector3 = ctx.target or here + fwd * reach * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		fwd = flat.Unit
	end
	-- lightning reaches further than a sword: up to twice as far as in the film (the rows and arcs are measured from the place of the target)
	there = here + fwd * math.clamp(flat.Magnitude, reach * 0.8 * k, reach * 2 * k)
	local side = fwd:Cross(UP)
	local function at(x: number, y: number, z: number): Vector3
		return here + (fwd * x + UP * y + side * z) * k
	end
	KINDS[kind](job, { k = k, at = at, there = there, dir = fwd, side = side, phone = not Quality.allows(2), rng = Random.new(ctx.seed or 5), ctx = ctx })
	Sounds.at(job, 0, "bolt_" .. kind, Build.anchor(job.model, CFrame.new(at(reach * 0.6, 3, 0))), 1, 160 * k)
end

return Bolts
