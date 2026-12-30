--!strict
-- Cuts: three sword arts, each with its own material, its own idea and its own way to end (movement: CutMoves.luau, way of the sword: CutPaths.luau).
--   water = one flow that never stops: the water follows the blade from low behind, over the head, down through the target, and rolls on with him
--   ink   = iai: one step nobody sees. Three brush strokes hang in the air, the world has no colour, ink runs down. At the click of the sheath the strokes tear open
--   prism = a leap and a blow into the floor: crystals run to the target and close around him. The sword is turned like a key: white light runs in, seven colours come out, everything breaks
-- ctx.cf = feet of the attacker, LookVector = towards the target. ctx.target = feet of the target (default: Cuts.REACH in front).
-- ctx.blade (optional) = function that gives the grip and the tip of the real sword now (two Vector3): then the ribbons follow it instead of CutPaths.
-- What the game does itself: play the movement, move both people, damage. The times to do it at are in Cuts.TIMES.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local CutPaths = require(script.Parent.CutPaths)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID, ONCE, ANY = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot, Enum.ParticleFlipbookMode.Random
local UPRIGHT, ALONG = Enum.ParticleOrientation.FacingCameraWorldUp, Enum.ParticleOrientation.VelocityParallel
local seg, smooth, plane, fling = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane, Wonders.tools.fling
local strip, burst, star, ring = Marvels.tools.strip, Marvels.tools.burst, Marvels.tools.star, Marvels.tools.ring

local Cuts = {}
Cuts.LIFE = { water = 4.0, ink = 4.4, prism = 4.4 }
Cuts.REACH = { water = 7.3, ink = 5.3, prism = 12.8 }
-- moments for the game: when somebody is hit, when he is thrown; ink: the step (from, to, studs) and the click; prism: the blow, when he is caught, when it breaks
Cuts.TIMES = {
	water = { hit = 0.80, ashore = 1.62 },
	ink = { step = { 0.34, 0.44, 11.5 }, cut = 0.41, hit = 1.96 },
	prism = { blow = 0.66, caught = 1.04, turn = 1.82, hit = 2.06 },
}

type Frame = (number, number, number) -> Vector3 -- ahead, up, to the right (studs, counted from the feet of the user)
type Blade = (number) -> (Vector3, Vector3) -- grip and direction of the sword at a time
type Stage = { k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random, blade: Blade }

------------------------------------------------------------------------------------------------ tools
-- the way of the sword: from CutPaths, or live from the real one (remembered while the effect runs)
local function follow(job: Job, at: Frame, dir: Vector3, side: Vector3, kind: string, live: (() -> (Vector3, Vector3))?): Blade
	if live then
		local seen: { { t: number, g: Vector3, d: Vector3 } } = {}
		local function note(t: number)
			local grip: Vector3, tip: Vector3 = live()
			table.insert(seen, { t = t, g = grip, d = (tip - grip).Unit })
		end
		note(0)
		Runner.every(job, function(j: Job): boolean?
			note(j.t)
			return j.t > 2.7
		end)
		return function(t: number): (Vector3, Vector3)
			for i = #seen, 2, -1 do
				local a, b = seen[i - 1], seen[i]
				if a.t <= t then
					local u = math.clamp((t - a.t) / math.max(1e-3, b.t - a.t), 0, 1)
					return a.g:Lerp(b.g, u), (a.d:Lerp(b.d, u)).Unit
				end
			end
			return seen[1].g, seen[1].d
		end
	end
	local path = (CutPaths :: any)[kind]
	local data: { number }, last = path.data, #path.data / 6 - 1
	local function read(i: number): (Vector3, Vector3)
		local o = i * 6
		return at(data[o + 1], data[o + 2], data[o + 3]), dir * data[o + 4] + UP * data[o + 5] + side * data[o + 6]
	end
	return function(t: number): (Vector3, Vector3)
		local x = math.clamp((t - path.from) * path.rate, 0, last - 0.001)
		local i = math.floor(x)
		local g0, d0 = read(i)
		local g1, d1 = read(i + 1)
		return g0:Lerp(g1, x - i), (d0:Lerp(d1, x - i)).Unit
	end
end
-- moments between a and b at which the blade has gone equally far (so every piece of a ribbon gets the same piece of picture)
local function knots(blade: Blade, a: number, b: number, n: number, reach: number): { number }
	local STEPS = 120
	local sum, way = 0, { 0 }
	local g, d = blade(a)
	local old = g + d * reach
	for i = 1, STEPS do
		g, d = blade(a + (b - a) * i / STEPS)
		sum += (g + d * reach - old).Magnitude + 0.004
		old = g + d * reach
		way[i + 1] = sum
	end
	local out, i = { a }, 1
	for q = 1, n - 1 do
		while way[i + 1] < sum * q / n do
			i += 1
		end
		out[q + 1] = a + (b - a) * (i - 1 + (sum * q / n - way[i]) / (way[i + 1] - way[i])) / STEPS
	end
	out[n + 1] = b
	return out
end
-- one picture between two points that turns to the camera. shown = how much of it is there already (0..1), clear = transparency of that part
local function streakCard(job: Job, name: string, emission: number, z: number): (Vector3, Vector3, number, Vector3, number, number, number, Color3) -> ()
	local home = Build.anchor(job.model, CFrame.identity)
	local a, b = Build.attachment(home), Build.attachment(home)
	local beam = Build.beam(home, a, b, { TextureName = name, TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 14, LightEmission = emission, ZOffset = z, Enabled = false })
	return function(p0, p1, wide, bend, from, shown, clear, color)
		beam.Enabled = clear < 0.985 and shown > from + 0.01 and wide > 0.02
		if beam.Enabled then
			home.CFrame = CFrame.new((p0 + p1) / 2)
			local o = home.CFrame.Position
			local x0, x1 = (p1 - p0 + bend * 4).Unit, (p1 - p0 - bend * 4).Unit
			a.CFrame, b.CFrame = CFrame.lookAt(p0 - o, p0 - o + x0) * CFrame.Angles(0, math.pi / 2, 0), CFrame.lookAt(p1 - o, p1 - o + x1) * CFrame.Angles(0, math.pi / 2, 0)
			local third = (p1 - p0 + bend * 4).Magnitude / 3
			beam.CurveSize0, beam.CurveSize1 = third, third
			beam.Width0, beam.Width1 = wide, wide
			beam.Color = ColorSequence.new(color)
			local keys = { NumberSequenceKeypoint.new(0, if from > 0 then 1 else clear) }
			if from > 0.01 then
				table.insert(keys, NumberSequenceKeypoint.new(from, 1))
				table.insert(keys, NumberSequenceKeypoint.new(math.min(0.97, from + 0.02), clear))
			end
			if shown < 0.96 then
				table.insert(keys, NumberSequenceKeypoint.new(math.max(shown, from + 0.03), clear))
				table.insert(keys, NumberSequenceKeypoint.new(math.max(shown, from + 0.03) + 0.02, 1))
			end
			table.insert(keys, NumberSequenceKeypoint.new(1, if shown < 0.96 then 1 else clear))
			beam.Transparency = NumberSequence.new(keys)
		end
	end
end

------------------------------------------------------------------------------------------------ water
local function water(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng, blade = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng, s.blade
	local HIT = Cuts.TIMES.water.hit
	local foam, sea = rgb(240, 252, 255), rgb(150, 216, 238)
	local far = (there - at(0, 0, 0)).Magnitude / k
	local home = Build.anchor(job.model, CFrame.new(at(2, 3, 0)))
	-- 1. the ribbon: pieces between moments of the blade. Every piece is born at the edge, swims outward, sinks, tears and falls apart
	local N = if phone then 9 else 15
	local times = knots(blade, 0.02, 0.92, N, 3.2 * k)
	for i = 1, N do
		local t0, t1 = times[i], times[i + 1]
		local body = strip(home, "river_band", 0.06, 0.1, { Segments = 10, LightInfluence = 0.3 })
		local torn = strip(home, "river_torn", 0.12, 0.2, { Segments = 10, LightInfluence = 0.3 })
		local light = if phone then nil else strip(home, "river_line", 0.6, 0.35, { Segments = 10, TextureSpeed = 1.6 })
		local late = rng:NextNumber(0, 0.06)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < t0 then
				return false
			end
			local head = math.min(t, t1)
			local age0, age1 = t - t0, t - head
			local function edge(u: number, age: number): (Vector3, Vector3, Vector3)
				local g, d = blade(u)
				local g2, d2 = blade(u + 0.012)
				local g1, d1 = blade(u - 0.012)
				local run = ((g2 + d2 * 2.6 * k) - (g1 + d1 * 2.6 * k)) / 0.024 -- how fast the middle of the blade goes here
				local swim = 1 - math.exp(-5 * age)
				local wide = (3.6 + 1.5 * swim) * k
				local mid = g + d * (0.55 * k + wide / 2 + 0.75 * swim * k) + run * 0.028 * swim - UP * (4.2 * age * age) * k
				return mid, run, d * -wide
			end
			local p0, x0, w0 = edge(t0, age0)
			local p1, x1, w1 = edge(math.max(head, t0 + 0.002), age1)
			local third = math.max(0.0005, head - t0) / 3
			local c0, c1 = x0.Magnitude * third, x1.Magnitude * third
			local rip = smooth(seg(age0, 0.22 + late, 0.42 + late))
			local gone = smooth(seg(age0, 0.44 + late, 0.80 + late))
			local function put(set: any, color: Color3, clear: number)
				set(p0, x0, w0, p1, x1, w1, c0, c1, color, clear)
			end
			put(body, WHITE, rip)
			put(torn, WHITE, if rip > 0.02 then gone else 1) -- whole under the body that fades: so nothing shines through
			if light then
				put(light, foam, math.max(0.35, rip))
			end
			return gone >= 1
		end)
		-- drops leave the crest of this piece
		local g, d = blade(t1)
		local g0, d0 = blade(t0)
		local tip = g + d * 3.7 * k
		local run = tip - (g0 + d0 * 3.7 * k)
		if run.Magnitude > 0.2 * k then
			local spot = Build.anchor(job.model, CFrame.lookAt(tip, tip + run.Unit + d * 0.55))
			spot.Size = v3(0.5, 0.5, 1.6) * k
			burst(job, spot, t1, if phone then 3 else 6, "drop_long", { Name = "Drops", EmissionDirection = Enum.NormalId.Front, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(7 * k, 22 * k), SpreadAngle = Vector2.new(24, 24), Acceleration = v3(0, -44 * k, 0), Lifetime = NumberRange.new(0.4, 0.85), Size = Build.ns(0.30 * k, 0.13 * k), Color = Build.cs(foam), LightEmission = 0.3, Transparency = Build.ns(0, 0.3), ZOffset = 0.5 })
			burst(job, spot, t1, if phone then 1 else 2, "flip_mist_4x4", { Name = "Veil", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(2 * k, 6 * k), SpreadAngle = Vector2.new(50, 50), Lifetime = NumberRange.new(0.4, 0.8), Rotation = NumberRange.new(0, 360), Size = Build.ns(0.7 * k, 1.9 * k), Color = Build.cs(rgb(216, 242, 250)), LightEmission = 0.3, Transparency = Build.ns(0.62, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
		end
	end
	-- 2. it strikes: a flash of spray, then the water does not stop: a low crescent rolls on and carries him along
	local heart = at(far - 0.5, 3.0, 0)
	star(job, heart, HIT, 3.4 * k, rgb(220, 246, 255), 24)
	local ROLL, STOP = HIT + 0.02, 1.62
	local function where(t: number): number
		return far - 0.3 + 7.0 * Motion.outCubic(seg(t, ROLL, STOP + 0.25))
	end
	local LAYERS = if phone then 2 else 3
	for layer = 1, LAYERS do
		-- two wings from the middle to the sides: the wave is tall in the middle and runs out to a point
		for wing = -1, 1, 2 do
			local body = strip(home, "river_band", 0.08, 0.2 * layer, { Segments = 10, LightInfluence = 0.3 })
			local torn = strip(home, "river_torn", 0.12, 0.2 * layer + 0.1, { Segments = 10, LightInfluence = 0.3 })
			Runner.every(job, function(j: Job): boolean?
				local t = j.t - 0.05 * (layer - 1)
				if t < ROLL then
					return false
				end
				local rise = Motion.outCubic(seg(t, ROLL, ROLL + 0.14))
				local sink = smooth(seg(t, 1.20, STOP + 0.15))
				local tall = ({ 6.4, 5.0, 3.6 })[layer] * rise * (1 - 0.86 * sink)
				local half = ({ 5.0, 4.2, 3.4 })[layer] * (0.55 + 0.6 * seg(t, ROLL, STOP)) * (if wing > 0 then 1 else 0.86)
				local x = where(t) - 0.9 * (layer - 1)
				local up = (dir * (0.35 + 0.5 * seg(t, ROLL, 1.3)) + UP).Unit
				local wide = up * -tall * 1.15 * k
				local p0 = at(x - 0.6, 0, 0) + up * (tall * 0.42) * k
				local p1 = at(x - 3.3, 0, half * wing) + up * (tall * 0.17) * k
				local rip = smooth(seg(t, 1.12, 1.36))
				local gone = smooth(seg(t, 1.36, STOP + 0.2))
				local way = side * wing
				local bend = half * 0.42 * k
				local function tips(clear: number): any -- the sides dissolve
					return if clear >= 0.985 then 1 else Build.ns({ 0, clear }, { 0.5, clear }, { 1, 1 })
				end
				body(p0, way, wide, p1, (way * 0.7 - dir).Unit, wide * 0.42, bend, bend, WHITE, tips(rip))
				torn(p0, way, wide, p1, (way * 0.7 - dir).Unit, wide * 0.42, bend, bend, WHITE, tips(if rip > 0.02 then gone else 1))
				return gone >= 1
			end)
		end
	end
	local rain, push = v3(dir.X * 6, -44, dir.Z * 6) * k, v3(dir.X * 12, 0, dir.Z * 12) * k
	local BURSTS = if phone then 4 else 8
	for i = 1, BURSTS do
		local u = (i - 1) / (BURSTS - 1)
		local when = HIT + 0.55 * u ^ 1.3
		local size = (3.9 - 2.0 * u) * rng:NextNumber(0.85, 1.15) * k
		local spot = Build.anchor(job.model, CFrame.new(at(where(when) - 0.4, 0, rng:NextNumber(-1.5, 1.5)) + UP * size * 0.90))
		burst(job, spot, when, 1, "foam_burst", { Name = "Burst", Lifetime = NumberRange.new(0.6, 0.85), Speed = NumberRange.new(0.01), Orientation = UPRIGHT, Acceleration = push, Color = Build.cs(WHITE), LightEmission = 0.15, LightInfluence = 0.3, Size = Build.ns(size), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.3 + 0.1 * i })
	end
	local hitAt = Build.anchor(job.model, CFrame.lookAt(heart, heart + dir * 1.4 + UP))
	burst(job, hitAt, HIT, if phone then 14 else 40, "drop_long", { Name = "Splash", EmissionDirection = Enum.NormalId.Front, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(8 * k, 30 * k), SpreadAngle = Vector2.new(62, 62), Acceleration = rain, Lifetime = NumberRange.new(0.5, 1.1), Size = Build.ns(0.38 * k, 0.15 * k), Color = Build.cs(foam), LightEmission = 0.3, Transparency = Build.ns(0, 0.3), ZOffset = 0.6 })
	burst(job, hitAt, HIT, if phone then 3 else 7, "flip_mist_4x4", { Name = "Fog", Lifetime = NumberRange.new(0.7, 1.3), Speed = NumberRange.new(1 * k, 7 * k), SpreadAngle = Vector2.new(70, 70), Drag = 2, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(222, 242, 250)), LightEmission = 0.25, Size = Build.ns(1.3 * k, 3.0 * k), Transparency = Build.ns({ 0, 0.7 }, { 0.5, 0.8 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE })
	-- 3. wet floor: runs out with the wave, foam on it, drains; late drops make rings, the blade drips
	local wet, lace = plane(job, "water_sheet", 0.05, -0.2), plane(job, "foam_sheet", 0.1, 0.02)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local out = Motion.outCubic(seg(t, HIT, 1.8))
		local dry = smooth(seg(t, 2.3, 3.8))
		local base = CFrame.fromMatrix(at(far + 0.4 + 3.6 * out, 0.05, 0), side, UP, -dir)
		local shown = smooth(seg(t, HIT, HIT + 0.12))
		wet(base, (4.5 + 4.0 * out) * k, (5 + 8.5 * out) * k, sea, 1 - 0.80 * shown * (1 - dry))
		lace(base * CFrame.new(0, 0.01, 0), (4.3 + 3.9 * out - dry) * k, (4.8 + 8.3 * out - dry) * k, foam, 1 - 0.9 * shown * (1 - smooth(seg(t, 1.7, 3.1))))
		return t > 3.85
	end)
	ring(job, at(far, 0.09, 0), HIT, "ring_wave", 2 * k, 13 * k, 0.55, foam, 0.4, 0.2)
	for _ = 1, if phone then 5 else 14 do
		ring(job, at(far + rng:NextNumber(-1.5, 7.5), 0.10, rng:NextNumber(-3, 3)), rng:NextNumber(1.35, 2.9), "ring_thin", 0.1 * k, rng:NextNumber(0.9, 1.7) * k, 0.5, foam, 0.35, 0.35)
	end
	for i = 1, if phone then 3 else 7 do
		local when = 1.10 + 0.21 * i + rng:NextNumber(0, 0.05)
		local g, d = blade(when)
		local tip = g + d * 3.3 * k
		burst(job, Build.anchor(job.model, CFrame.new(tip)), when, 1, "drop_long", { Name = "Drip", Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(0.2), Acceleration = v3(0, -30 * k, 0), Lifetime = NumberRange.new(math.sqrt(2 * math.max(0.1, tip.Y - at(0, 0, 0).Y) / (30 * k))), Size = Build.ns(0.13 * k), Color = Build.cs(foam), LightEmission = 0.4, Transparency = Build.ns(0) })
	end
	Screen.kick(job, HIT, 1.0, 0.45, there, 60 * k)
	Screen.pulse(job, HIT, 0.22, rgb(226, 246, 255), 0.03, 0.08, 0.1)
end

------------------------------------------------------------------------------------------------ ink
local function ink(job: Job, s: Stage)
	local k, at, dir, side, phone, rng = s.k, s.at, s.dir, s.side, s.phone, s.rng
	local GO, DONE, FAR = 0.34, 0.44, 11.5 -- = TIMES.ink.step
	local CLICK = Cuts.TIMES.ink.hit
	local black, red, snow = rgb(13, 11, 17), rgb(224, 28, 48), rgb(244, 248, 252)
	local far = (s.there - at(0, 0, 0)).Magnitude / k
	-- 1. the breath: air is drawn to the sheath
	local belt = Build.anchor(job.model, CFrame.new(at(0.3, 2.4, -0.7)))
	burst(job, belt, 0.02, 1, "pull_lines", { Name = "Breath", Lifetime = NumberRange.new(0.32), Speed = NumberRange.new(0.01), Color = Build.cs(black), LightEmission = 0, Size = Build.ns(2.3 * k, 1.5 * k), Transparency = Build.ns({ 0, 1 }, { 0.4, 0.45 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE })
	-- 2. the step nobody sees: one long dry stroke low over the ground, snow that jumps up behind it
	local run = streakCard(job, "brush_b", 0, 0.3)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local shown = Motion.outCubic(seg(t, GO + 0.01, DONE + 0.02))
		local lost = smooth(seg(t, DONE + 0.10, 1.0))
		run(at(-0.4, 2.0, -0.7), at(FAR + 0.6, 2.4, -1.2), 1.5 * k * (1 - 0.55 * lost), UP * 0.1 * k, 0.9 * lost ^ 1.4, shown, 0.10 + 0.9 * smooth(seg(t, 0.75, 1.05)), WHITE)
		return t > 1.1
	end)
	for i = 0, if phone then 3 else 7 do
		local x = FAR * i / (if phone then 3 else 7)
		local spot = Build.anchor(job.model, CFrame.new(at(x, 0.15, -0.9)))
		spot.Size = v3(0.8, 0.2, 0.8) * k
		burst(job, spot, GO + 0.10 * i / 8, if phone then 2 else 3, "flip_puff_4x4", { Name = "Snow", Lifetime = NumberRange.new(0.45, 0.9), Speed = NumberRange.new(2 * k, 7 * k), SpreadAngle = Vector2.new(42, 42), Drag = 2.5, Acceleration = v3(0, -5 * k, 0), Rotation = NumberRange.new(0, 360), Color = Build.cs(snow), LightEmission = 0.1, LightInfluence = 0.6, Size = Build.ns(0.4 * k, 1.25 * k), Transparency = Build.ns(0.15, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	end
	-- 3. three strokes. Nobody saw the blade; they are written one after the other and stay
	local LINES: { { t: number, a: Vector3, b: Vector3, wide: number, bend: Vector3, name: string } } = {
		{ t = 0.44, a = at(far - 3.9, 1.0, -1.1), b = at(far + 4.3, 6.9, -1.1), wide = 1.75, bend = v3(0, 0.30, 0) - dir * 0.30, name = "brush_a" },
		{ t = 0.51, a = at(far - 3.3, 6.5, -0.9), b = at(far + 4.5, 0.9, -0.9), wide = 1.35, bend = v3(0, 0.32, 0) + dir * 0.22, name = "brush_b" },
		{ t = 0.58, a = at(far + 4.1, 3.85, 1.0), b = at(far - 5.2, 3.1, 1.0), wide = 0.95, bend = v3(0, 0.22, 0), name = "brush_a" },
	}
	local drops: { [string]: any } = { Name = "Thrown", EmissionDirection = Enum.NormalId.Front, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(9 * k, 30 * k), SpreadAngle = Vector2.new(20, 20), Drag = 2.6, Acceleration = v3(0, -30 * k, 0), Lifetime = NumberRange.new(0.4, 0.9), Size = Build.ns(0.30 * k, 0.12 * k), Color = Build.cs(black), LightEmission = 0, Transparency = Build.ns(0, 0.2), ZOffset = 0.5 }
	for i, line in LINES do
		local whole = streakCard(job, line.name, 0, if i == 3 then 0.6 else -0.2)
		local upper, lower = streakCard(job, "brush_half", 0, 0.8), streakCard(job, "brush_half", 0, 0.8)
		local fire = streakCard(job, "soft_band", 0.7, 0.9)
		local core = streakCard(job, "soft_band", 1, 1.0)
		local a, b, wide, bend = line.a, line.b, line.wide * k, line.bend * k
		local open = CLICK + 0.045 * (i - 1)
		local long = (b - a).Unit
		local across = (UP - long * UP:Dot(long)).Unit
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local shown = seg(t, line.t, line.t + 0.075)
			local apart = (0.16 * Motion.outCubic(seg(t, open + 0.03, open + 0.12)) + 1.3 * smooth(seg(t, open + 0.10, open + 0.75))) * k
			local fade = smooth(seg(t, open + 0.34, open + 0.76))
			whole(a, b, wide, bend, 0, shown, if t < open + 0.03 then 0 else 1, WHITE)
			-- the line of the blade is only visible now: it runs along the stroke, then both halves slide apart
			local cut = seg(t, open, open + 0.05)
			local glow = smooth(seg(t, open + 0.05, open + 0.24))
			fire(a, b, (0.55 + 0.5 * seg(t, open + 0.03, open + 0.14)) * k * (1 - glow), bend, 0, cut, if t < open then 1 else 0.12, red)
			core(a, b, (0.16 + 0.22 * seg(t, open + 0.03, open + 0.14)) * k * (1 - glow), bend, 0, cut, if t < open then 1 else 0, WHITE)
			if t >= open + 0.03 then
				local slip = long * apart * 0.35
				local swell = 1 + 0.10 * seg(t, open, open + 0.5)
				upper(a + across * apart + slip, b + across * apart + slip, wide * swell, bend, 0, 1, fade, WHITE)
				lower(b - across * apart - slip, a - across * apart - slip, wide * swell, bend, 0, 1, fade, WHITE)
			end
			return t > open + 0.78
		end)
		local spot = Build.anchor(job.model, CFrame.lookAt(a:Lerp(b, 0.85), b + (b - a)))
		spot.Size = v3(1.2, 1.2, 0.4) * k
		burst(job, spot, line.t + 0.05, if phone then 3 else 8, "drop_long", table.clone(drops))
		-- at the click ink sprays out of the wound to both sides
		for q = 1, if phone then 2 else 4 do
			local p = a:Lerp(b, q / (if phone then 3 else 5)) + bend * 0.7
			local spray = Build.anchor(job.model, CFrame.lookAt(p, p + across * (if q % 2 == 0 then -1 else 1) + long * 0.5 + side * rng:NextNumber(-0.6, 0.6)))
			burst(job, spray, open + 0.05, if phone then 4 else 7, "drop_long", table.clone(drops))
			burst(job, spray, open + 0.05, 1, "ink_bloom", { Name = "Bloom", Lifetime = NumberRange.new(0.6, 0.95), Speed = NumberRange.new(1 * k, 4 * k), SpreadAngle = Vector2.new(40, 40), Drag = 3, Rotation = NumberRange.new(0, 360), Color = Build.cs(WHITE), LightEmission = 0, Size = Build.ns(0.9 * k, 2.1 * k), Transparency = Build.ns(0.05, 0.25), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.2 * q })
		end
	end
	-- 4. while the world holds its breath the ink runs down, slower and slower, and drips on the snow
	local hang = strip(Build.anchor(job.model, CFrame.new(at(far, 2, 1))), "brush_drip", 0, 0.62, { Segments = 14 }) -- hangs like a cloth along the stroke, does not turn to the camera
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local shown = 0.05 + 0.80 * (1 - (1 - seg(t, 0.62, 2.1)) ^ 2)
		local lost = smooth(seg(t, CLICK, CLICK + 0.12))
		if t > 0.62 then
			hang(at(far + 0.2, 3.62, 1.0), -UP, dir * 5.6 * k, at(far + 0.2, 0.4, 1.0), -UP, dir * 5.6 * k, 0, 0, WHITE, Build.ns({ 0, lost }, { shown, lost }, { shown + 0.03, 1 }, { 1, 1 }))
		end
		return t > CLICK + 0.15
	end)
	local BLOTS = if phone then 5 else 10
	for i = 1, BLOTS do
		local late = i > BLOTS * 0.4
		local when = if late then CLICK + 0.16 + 0.03 * i else 0.95 + 0.22 * i
		local p = if late then at(far + rng:NextNumber(-4.6, 4.6), 0.05 + 0.004 * i, rng:NextNumber(-3.2, 1.2)) else at(far + rng:NextNumber(-2.4, 2.4), 0.05 + 0.004 * i, 1.0 + rng:NextNumber(-0.2, 0.2))
		local size = (if late then rng:NextNumber(1.6, 3.4) else rng:NextNumber(0.5, 0.9)) * k
		local card = plane(job, "ink_splat", 0, -0.2 + 0.01 * i)
		local turn = CFrame.new(p) * CFrame.Angles(0, rng:NextNumber(0, 6), 0)
		Runner.every(job, function(j: Job): boolean?
			local q = Motion.outCubic(seg(j.t, when, when + 0.12))
			local dry = smooth(seg(j.t, 3.3, 4.2))
			card(turn, size * (0.4 + 0.6 * q), size * (0.4 + 0.6 * q), black, if j.t < when then 1 else dry)
			return dry >= 1
		end)
	end
	-- the flick of the blade throws a thin arc of ink on the snow
	local flick = Build.anchor(job.model, CFrame.lookAt(at(FAR + 1.2, 2.6, 1.6), at(FAR + 2.6, 0.4, 3.4)))
	burst(job, flick, 1.07, if phone then 5 else 12, "drop_long", { Name = "Flick", EmissionDirection = Enum.NormalId.Front, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(14 * k, 24 * k), SpreadAngle = Vector2.new(4, 24), Acceleration = v3(0, -30 * k, 0), Lifetime = NumberRange.new(0.16, 0.24), Size = Build.ns(0.24 * k, 0.12 * k), Color = Build.cs(black), LightEmission = 0, Transparency = Build.ns(0) })
	for i = 1, if phone then 3 else 6 do
		local card = plane(job, "ink_splat", 0, -0.1 + 0.01 * i)
		local turn = CFrame.new(at(FAR + 1.6 + 0.42 * i, 0.05 + 0.003 * i, 3.2 + 0.9 * math.sin(i * 0.5) - 0.06 * i * i)) * CFrame.Angles(0, i * 1.9, 0)
		local size = (0.95 - 0.09 * i) * k
		Runner.every(job, function(j: Job): boolean?
			card(turn, size, size, black, if j.t < 1.20 + 0.012 * i then 1 else smooth(seg(j.t, 3.4, 4.2)))
			return j.t > 4.25
		end)
	end
	-- 5. the click: a spark at the mouth of the sheath, a ring in the snow, all colour comes back
	local click = at(FAR + 0.6, 2.35, -2.1)
	star(job, click, CLICK - 0.01, 1.5 * k, rgb(255, 236, 226), 20)
	burst(job, Build.anchor(job.model, CFrame.new(click)), CLICK - 0.01, 1, "glint_star4", { Name = "Glint", Lifetime = NumberRange.new(0.32), Speed = NumberRange.new(0), Rotation = NumberRange.new(12), RotSpeed = NumberRange.new(60), Color = Build.cs(rgb(255, 214, 200)), LightEmission = 1, Size = Build.ns({ 0, 0.4 * k }, { 0.25, 2.6 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 2 })
	ring(job, at(far, 0.10, 0), CLICK + 0.03, "ring_wind", 2 * k, 15 * k, 0.6, snow, 0.2, 0.15)
	ring(job, at(far, 0.12, 0), CLICK + 0.03, "ring_wave", 1.5 * k, 11 * k, 0.45, black, 0, 0.35)
	local floor = Build.anchor(job.model, CFrame.new(at(far, 0.3, 0)))
	floor.Size = v3(4, 0.2, 4) * k
	burst(job, floor, CLICK + 0.04, if phone then 7 else 16, "flip_puff_4x4", { Name = "Powder", Lifetime = NumberRange.new(0.6, 1.2), Speed = NumberRange.new(8 * k, 16 * k), SpreadAngle = Vector2.new(87, 87), Drag = 3, Acceleration = v3(0, -3 * k, 0), Rotation = NumberRange.new(0, 360), Color = Build.cs(snow), LightEmission = 0.1, LightInfluence = 0.6, Size = Build.ns(0.6 * k, 1.9 * k), Transparency = Build.ns(0.1, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	burst(job, floor, CLICK + 0.10, if phone then 6 else 16, "petal", { Name = "Petals", Lifetime = NumberRange.new(1.2, 2.2), Speed = NumberRange.new(5 * k, 12 * k), SpreadAngle = Vector2.new(50, 50), Drag = 2.2, Acceleration = v3(0, -4 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-260, 260), Color = Build.cs(rgb(232, 60, 84)), LightEmission = 0, LightInfluence = 0.6, Size = Build.ns(0.17 * k), Transparency = Build.ns({ 0, 0 }, { 0.8, 0 }, { 1, 1 }) })
	-- 6. the painter signs
	local sign = plane(job, "seal_red", 0, 0.05)
	Runner.every(job, function(j: Job): boolean?
		local q = Motion.outCubic(seg(j.t, 2.92, 3.02))
		sign(CFrame.fromMatrix(at(far + 1.9, 0.09, 2.9), dir, UP, side), (3.2 - 1.3 * q) * k, (3.2 - 1.3 * q) * k, WHITE, if j.t < 2.92 then 1 else 0.05 + 0.95 * math.max(1 - q * 1.2, smooth(seg(j.t, 3.8, 4.3))))
		return j.t > 4.32
	end)
	burst(job, Build.anchor(job.model, CFrame.new(at(far + 1.9, 0.15, 2.9))), 3.0, if phone then 3 else 7, "flip_puff_4x4", { Name = "Stamp", Lifetime = NumberRange.new(0.3, 0.5), Speed = NumberRange.new(3 * k, 5 * k), SpreadAngle = Vector2.new(85, 85), Drag = 4, Color = Build.cs(snow), LightEmission = 0.1, Size = Build.ns(0.25 * k, 0.7 * k), Transparency = Build.ns(0.3, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	Screen.hold(job, GO + 0.02, CLICK, 0.07, 0, 0.10, -0.92)
	Screen.kick(job, GO + 0.06, 0.3, 0.2, at(far, 3, 0), 50 * k)
	Screen.kick(job, CLICK, 0.9, 0.4, at(far, 3, 0), 60 * k)
end

------------------------------------------------------------------------------------------------ prism
local RAINBOW = { rgb(255, 70, 84), rgb(255, 156, 62), rgb(255, 236, 96), rgb(104, 255, 138), rgb(84, 220, 255), rgb(98, 122, 255), rgb(198, 96, 255) }
local function prism(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng, blade = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng, s.blade
	local BLOW, CAUGHT, TURN, BREAK = Cuts.TIMES.prism.blow, Cuts.TIMES.prism.caught, Cuts.TIMES.prism.turn, Cuts.TIMES.prism.hit
	local pale, dust = rgb(236, 226, 255), rgb(122, 112, 150)
	local far = (there - at(0, 0, 0)).Magnitude / k
	local home = Build.anchor(job.model, CFrame.new(at(4, 4, 0)))
	-- 1. the leap: light gathers on the sword, the blow leaves a spectrum in the air
	local NB = if phone then 3 else 7
	local PIECES = if phone then 3 else 6
	local times = knots(blade, 0.43, BLOW + 0.01, PIECES, 4.2 * k)
	for c = 1, NB do
		local tone = RAINBOW[if phone then ({ 1, 4, 6 })[c] else c]
		local order = (c - 1) / (NB - 1) - 0.5 -- -0.5 = red outside .. 0.5 = violet inside
		local wide = (if phone then 0.8 else 0.5) * k
		for i = 1, PIECES do
			local t0, t1 = times[i], times[i + 1]
			local set = strip(home, "soft_band", 0.9, 0.05 * c, { Segments = 8 })
			Runner.every(job, function(j: Job): boolean?
				local t = j.t
				if t < t0 then
					return false
				end
				local head = math.min(t, t1)
				local g0, d0 = blade(t0)
				local g1, d1 = blade(math.max(head, t0 + 0.003))
				local function speed(u: number, r: number): Vector3
					local a, da = blade(u - 0.01)
					local b, db = blade(u + 0.01)
					return (b + db * r - a - da * r) / 0.02
				end
				-- fresh behind the blade it is one white line; the older a place is, the further its colours have come apart
				local function open(u: number): number
					return (4.0 - order * 2.7 * Motion.outCubic(seg(t - u, 0, 0.42))) * k
				end
				local r0, r1 = open(t0), open(head)
				local x0, x1 = speed(t0, r0), speed(head, r1)
				local third = math.max(0.0005, head - t0) / 3
				local old = seg(t, t1 + 0.10, t1 + 0.46)
				local thin = wide * (1 - 0.7 * old)
				local fresh = 1 - seg(t - t0, 0.02, 0.22)
				set(g0 + d0 * r0, x0, d0 * -thin, g1 + d1 * r1, x1, d1 * -thin, x0.Magnitude * third, x1.Magnitude * third, tone:Lerp(WHITE, 0.6 * fresh), 0.10 + 0.90 * old)
				return old >= 1
			end)
		end
	end
	-- 2. the blow: the floor breaks, dust, stones
	local g, d = blade(BLOW + 0.03)
	local foot = g + d * ((g.Y - at(0, 0, 0).Y) / math.max(0.1, -d.Y))
	local start = (foot - at(0, 0, 0)):Dot(dir) / k
	star(job, foot + UP * 0.4 * k, BLOW, 3.6 * k, WHITE, 10)
	ring(job, foot + UP * 0.1 * k, BLOW, "ring_wave", 2 * k, 14 * k, 0.5, pale, 0.8, 0.1)
	ring(job, foot + UP * 0.12 * k, BLOW, "ring_wind", 2 * k, 11 * k, 0.6, dust, 0.1, 0.3)
	burst(job, Build.anchor(job.model, CFrame.new(foot)), BLOW, if phone then 7 else 16, "flip_puff_4x4", { Name = "Dust", Lifetime = NumberRange.new(0.5, 1.0), Speed = NumberRange.new(5 * k, 14 * k), SpreadAngle = Vector2.new(75, 75), Drag = 4, Rotation = NumberRange.new(0, 360), Color = Build.cs(dust), LightEmission = 0, LightInfluence = 0.8, Size = Build.ns(0.5 * k, 1.8 * k), Transparency = Build.ns(0.2, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	burst(job, Build.anchor(job.model, CFrame.new(foot + UP * 0.2)), BLOW, if phone then 7 else 18, "flip_rock_4x4", { Name = "Stones", Lifetime = NumberRange.new(0.6, 1.0), Speed = NumberRange.new(9 * k, 21 * k), SpreadAngle = Vector2.new(48, 48), Acceleration = v3(0, -58 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-500, 500), Color = Build.cs(rgb(118, 106, 146)), LightEmission = 0, LightInfluence = 0.9, Size = Build.ns(0.24 * k, 0.16 * k), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ANY, FlipbookFramerate = NumberRange.new(1), FlipbookStartRandom = true })
	local crack, crack2, glowFloor = plane(job, "crack_floor", 0.8, 0.01), plane(job, "crack_web", 0.7, 0.0), plane(job, "glow_soft", 0.9, 0.03)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local q = Motion.outCubic(seg(t, BLOW, BLOW + 0.12))
		local hot = math.max(1 - 0.6 * smooth(seg(t, BLOW + 0.1, BLOW + 0.7)), smooth(seg(t, TURN - 0.12, TURN)) * (1 - smooth(seg(t, BREAK + 0.1, BREAK + 0.9))))
		local gone = smooth(seg(t, 3.2, 4.2))
		local clear = if t < BLOW then 1 else 1 - (0.30 + 0.70 * hot) * (1 - gone)
		local base = CFrame.fromMatrix(at(0, 0.06, 0), side, UP, -dir)
		crack(base * CFrame.new(0, 0, -start * k) * CFrame.Angles(0, 0.7, 0), 5.4 * q * k, 5.4 * q * k, rgb(226, 200, 255), clear)
		local grown = seg(t, BLOW + 0.02, CAUGHT)
		crack2(base * CFrame.new(0, 0.01, -(start + (far - start) * 0.5 * grown) * k), 3.0 * k, (far - start + 1.5) * grown * k, rgb(188, 170, 255), clear)
		glowFloor(base * CFrame.new(0, 0.02, -(start + (far - start) * 0.5 * grown) * k), 6 * k, ((far - start) * grown + 5) * k, rgb(172, 132, 255), 1 - 0.42 * hot * (1 - gone) * (if t < BLOW then 0 else 1))
		return t > 4.25
	end)
	-- 3. crystals: a row runs to him, left and right in turn and always higher; the last ones close around him
	local TONES = { rgb(196, 148, 255), rgb(132, 176, 255), rgb(255, 150, 222), rgb(140, 240, 226), rgb(166, 134, 255) }
	local function crystal(i: number, spot: Vector3, way: Vector3, tall: number, wide: number, when: number, lit: number, over: number, z: number)
		local tip = spot + way.Unit * tall
		local name = if i % 2 == 0 then "crystal_a" else "crystal_b"
		local body, inner = streakCard(job, name, 0.12, z), streakCard(job, "crystal_crack", 1, z + 0.1)
		local tone = TONES[(i - 1) % #TONES + 1]
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < when then
				return false
			end
			local up = Motion.outBack(seg(t, when, when + 0.15))
			local down = way.Unit * tall * (1.06 * (1 - up) + 0.03)
			local shake = if t > lit and t < over then side * (0.05 * math.sin(t * 130 + i) * k) else Vector3.zero
			local b, a = spot - down + shake, tip - down + shake
			body(a, b, wide, Vector3.zero, 0, 1, if t < over then 0.06 else 1, tone:Lerp(WHITE, 0.45 * smooth(seg(t, lit, over))))
			-- light creeps up from the foot, white and hot at the end
			local hot = smooth(seg(t, lit, lit + 0.10))
			local breath = 0.10 + 0.07 * math.sin(t * 5 + i)
			inner(a, b, wide, Vector3.zero, math.max(0, 0.85 * (1 - math.max(hot, 0.4 * seg(t, when + 0.1, when + 0.7)))), 1, if t < over then 1 - math.max(breath + 0.12, hot) else 1, tone:Lerp(WHITE, hot))
			return t >= over
		end)
		local middle = spot + way.Unit * tall * 0.45
		local host = Build.anchor(job.model, CFrame.lookAt(middle, middle + dir * 0.9 + (middle - there) * v3(1, 0, 1) * 0.25 + UP * 0.6))
		host.Size = v3(wide * 0.6, tall * 0.7, wide * 0.6)
		burst(job, host, over, if phone then 4 else 8, "crystal_shard", { Name = "Shards", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.6, 1.25), Speed = NumberRange.new(6 * k, 22 * k), SpreadAngle = Vector2.new(55, 55), Acceleration = v3(0, -44 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-420, 420), Color = Build.cs(tone), LightEmission = 0.35, Size = Build.ns(0.30 * wide, 0.16 * wide), Transparency = Build.ns({ 0, 0 }, { 0.8, 0.1 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ANY, FlipbookFramerate = NumberRange.new(1), FlipbookStartRandom = true, ZOffset = 0.4 })
		burst(job, Build.anchor(job.model, CFrame.new(spot + UP * 0.2 * k)), when, if phone then 1 else 2, "flip_puff_4x4", { Name = "Puff", Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(2 * k, 5 * k), SpreadAngle = Vector2.new(70, 70), Drag = 3, Rotation = NumberRange.new(0, 360), Color = Build.cs(dust), LightEmission = 0, LightInfluence = 0.8, Size = Build.ns(0.35 * k, 1.1 * k), Transparency = Build.ns(0.3, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
		if i % 3 == 0 then
			burst(job, Build.anchor(job.model, CFrame.new(tip)), when + 0.16, 1, "glint_star4", { Name = "Glint", Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.26), LightEmission = 1, ZOffset = 1.2, Size = Build.ns({ 0, 0 }, { 0.35, 1.1 * k }, { 1, 0 }), Color = Build.cs(tone), Transparency = Build.ns(0) })
		end
	end
	local ROW = if phone then 6 else 13
	for i = 1, ROW do
		local u = (i - 0.4) / ROW
		-- big and small ones mixed, two or three together: a row of equal ones looks like teeth
		local big = i % 3 == 1
		local z = (if i % 2 == 0 then 1 else -1) * (if big then 0.35 else rng:NextNumber(0.5, 1.15))
		local tall = (if big then 2.5 + 2.2 * u else 1.0 + 1.1 * u) * rng:NextNumber(0.85, 1.2) * k
		crystal(i, at(start + 0.5 + (far - start - 2.0) * u + rng:NextNumber(-0.25, 0.25), 0, z), dir * rng:NextNumber(0.1, 0.9) + UP + side * z * 0.7, tall, tall * rng:NextNumber(0.30, 0.46), BLOW + 0.03 + 0.27 * u, TURN + 0.13 * u, TURN + 0.04 + 0.16 * u, 0.02 * i)
	end
	local CAGE = if phone then 5 else 9
	for i = 1, CAGE do
		local a = (i - 0.5) / CAGE * math.pi * 2 + 0.35
		local x, z = math.cos(a), math.sin(a)
		local front = z > 0.25 -- on the open side they stay low, so his face is seen
		local tall = (if front then rng:NextNumber(1.7, 2.6) else rng:NextNumber(4.4, 6.4)) * k
		crystal(i + 20, at(far + x * 1.25, 0, z * 1.15), dir * x * 0.42 + side * z * 0.45 + UP, tall, tall * (if front then 0.52 else 0.34), CAUGHT - 0.10 + 0.010 * i, TURN + 0.14, BREAK, if front then 0.4 + 0.02 * i else -0.4)
	end
	-- cold sparks hang around him while he is caught
	local air = Build.anchor(job.model, CFrame.new(at(far, 3, 0)))
	air.Size = v3(4.5, 5, 4.5) * k
	for i = 0, 2 do
		burst(job, air, CAUGHT + 0.05 + 0.28 * i, if phone then 3 else 7, "glint_star4", { Name = "Cold", Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(0.1, 0.5), SpreadAngle = Vector2.new(180, 180), Rotation = NumberRange.new(0, 90), Color = Build.cs(pale), LightEmission = 1, Size = Build.ns({ 0, 0 }, { 0.5, 0.34 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	end
	-- 4. the key turns: white goes in on one side ...
	local thread = streakCard(job, "soft_band", 1, 0.9)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local q = seg(t, TURN - 0.02, TURN + 0.17)
		thread(at(start - 0.4, 0.7, 0), at(far, 2.9, 0), (0.55 + 0.5 * q) * k * (1 - smooth(seg(t, BREAK + 0.02, BREAK + 0.22))), UP * -0.15 * k, 0, q, if t < TURN - 0.02 then 1 else 0, WHITE)
		return t > BREAK + 0.25
	end)
	burst(job, Build.anchor(job.model, CFrame.new(foot + UP * 0.8 * k)), TURN - 0.02, 1, "glint_star4", { Name = "Key", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(120), Color = Build.cs(WHITE), LightEmission = 1, Size = Build.ns({ 0, 0.4 * k }, { 0.3, 2.9 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 2 })
	-- ... and comes out as a fan of seven colours on the other
	local heart = at(far + 0.2, 3.0, 0)
	local RAYS = if phone then 5 else 7
	for i = 1, RAYS do
		local c = if phone then ({ 1, 2, 4, 5, 7 })[i] else i
		local ray, soft = streakCard(job, "ray_soft", 0.95, 0.5 + 0.02 * i), if phone then nil else streakCard(job, "ray_soft", 1, 0.4)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < BREAK - 0.05 then
				return false
			end
			local open = Motion.outCubic(seg(t, BREAK - 0.05, BREAK + 0.35))
			local angle = math.rad(62 - (c - 1) * (6 + 9 * open)) + 0.05 * math.sin(t * 3 + c)
			local way = dir * math.cos(angle) + UP * math.sin(angle)
			local long = 15 * Motion.outCubic(seg(t, BREAK - 0.05, BREAK + 0.07)) * k
			local fade = smooth(seg(t, BREAK + 0.28, BREAK + 0.95))
			ray(heart, heart + way * long, (2.9 + 1.2 * open) * (if phone then 1.35 else 1) * k, Vector3.zero, 0, 1, 0.10 + 0.9 * fade, RAINBOW[c])
			if soft then
				soft(heart, heart + way * long * 0.8, (1.0 + 0.5 * open) * k, Vector3.zero, 0, 1, 0.35 + 0.65 * fade, RAINBOW[c]:Lerp(WHITE, 0.6))
			end
			return fade >= 1
		end)
	end
	star(job, heart, BREAK - 0.02, 5.2 * k, WHITE, 18)
	burst(job, Build.anchor(job.model, CFrame.new(heart)), BREAK - 0.02, 1, "glow_soft", { Name = "Flash", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Color = Build.cs(rgb(236, 226, 255)), LightEmission = 1, Size = Build.ns(4.4 * k, 6 * k), Transparency = Build.ns(0.25, 1), ZOffset = 1.4 })
	ring(job, at(far, 0.10, 0), BREAK, "ring_wave", 2 * k, 18 * k, 0.55, pale, 0.8, 0.05)
	-- light on the floor behind him, folded like under water; it wanders and goes out
	local net, net2 = plane(job, "prism_net", 0.95, 0.04), if phone then nil else plane(job, "prism_net", 0.95, 0.05)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local q = Motion.outCubic(seg(t, BREAK, BREAK + 0.4))
		local clear = if t < BREAK then 1 else 0.10 + 0.9 * smooth(seg(t, 2.6, 4.1))
		local base = CFrame.fromMatrix(at(far + 2.5 + 3 * q + 0.35 * (t - BREAK), 0.09, 0), side, UP, -dir)
		net(base * CFrame.Angles(0, 0.10 * t, 0), (4 + 7 * q) * k, (4 + 11 * q) * k, WHITE, clear)
		if net2 then
			net2(base * CFrame.new(0.4 * k, 0.01, -0.6 * k) * CFrame.Angles(0, 2.2 - 0.14 * t, 0), (3.5 + 5.5 * q) * k, (3.5 + 9 * q) * k, WHITE, 0.25 + 0.75 * clear)
		end
		return t > 4.15
	end)
	-- 5. solid pieces that fall, jump once and lie there; each shines in one colour
	for i = 1, if phone then 8 else 22 do
		local size = v3(rng:NextNumber(0.16, 0.30), rng:NextNumber(0.5, 1.1), rng:NextNumber(0.18, 0.34)) * k
		local tone: Color3 = RAINBOW[(i - 1) % 7 + 1]:Lerp(WHITE, 0.55)
		local piece = Build.part(job.model, CFrame.new(heart), size, { Shape = Enum.PartType.Wedge, Material = Enum.Material.Glass, Color = tone, Transparency = 1, Reflectance = 0.15 })
		local near = i % 3 == 0
		local from = if near then at(start + rng:NextNumber(1, far - start), rng:NextNumber(0.6, 1.8), rng:NextNumber(-0.5, 0.5)) else at(far + rng:NextNumber(-1.2, 1.2), rng:NextNumber(1, 5), rng:NextNumber(-1.2, 1.2))
		fling(job, if near then BREAK - 0.08 else BREAK, piece, from, (dir * rng:NextNumber(-2, 13) + side * rng:NextNumber(-8, 8) + UP * rng:NextNumber(5, 17)) * k, there.Y + 0.14 * k, v3(rng:NextNumber(-12, 12), rng:NextNumber(-9, 9), rng:NextNumber(-12, 12)), rng:NextNumber(1.7, 2.15))
	end
	burst(job, air, BREAK + 0.02, if phone then 14 else 44, "glint_star4", { Name = "Glitter", Lifetime = NumberRange.new(0.8, 1.9), Speed = NumberRange.new(2 * k, 11 * k), SpreadAngle = Vector2.new(180, 180), Drag = 2.4, Acceleration = v3(dir.X * 2, -3, dir.Z * 2) * k, Rotation = NumberRange.new(0, 90), Color = Build.cs({ 0, WHITE }, { 0.5, rgb(255, 214, 246) }, { 1, rgb(150, 200, 255) }), LightEmission = 1, Size = Build.ns({ 0, 0.42 * k }, { 0.5, 0.26 * k }, { 1, 0 }), Transparency = Build.ns(0, 0.3) })
	burst(job, air, BREAK, if phone then 4 else 9, "flip_mist_4x4", { Name = "Powder", Lifetime = NumberRange.new(0.7, 1.3), Speed = NumberRange.new(2 * k, 9 * k), SpreadAngle = Vector2.new(180, 180), Drag = 2.5, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(220, 206, 255)), LightEmission = 0.5, Size = Build.ns(1.0 * k, 2.6 * k), Transparency = Build.ns({ 0, 0.62 }, { 0.5, 0.78 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE })
	local light = Build.light(Build.anchor(job.model, CFrame.new(at(far - 1, 3, 1.5))), rgb(214, 190, 255), 0, 22 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		light.Brightness = 0.5 * seg(t, BLOW, CAUGHT) * (1 - smooth(seg(t, BREAK + 0.05, BREAK + 0.9))) + 1.3 * smooth(seg(t, TURN, BREAK)) * (1 - smooth(seg(t, BREAK, BREAK + 0.6)))
		return t > 3.2
	end)
	Screen.kick(job, BLOW, 1.1, 0.4, foot, 60 * k)
	Screen.kick(job, CAUGHT, 0.3, 0.2, there, 50 * k)
	Screen.kick(job, BREAK, 1.1, 0.45, there, 70 * k)
	Screen.pulse(job, BREAK, 0.28, rgb(246, 236, 255), 0.06, 0.10, 0.2)
end

local KINDS: { [string]: (Job, Stage) -> () } = { water = water, ink = ink, prism = prism }
function Cuts.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local fwd = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local here = cf.Position
	local reach: number = Cuts.REACH[kind]
	local there: Vector3 = ctx.target or here + fwd * reach * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		fwd = flat.Unit
	end
	-- a sword reaches only so far: the picture is made for a target near REACH
	there = here + fwd * math.clamp(flat.Magnitude, reach * 0.85 * k, reach * 1.5 * k)
	local side = fwd:Cross(UP)
	local function at(x: number, y: number, z: number): Vector3
		return here + (fwd * x + UP * y + side * z) * k
	end
	KINDS[kind](job, { k = k, at = at, there = there, dir = fwd, side = side, phone = not Quality.allows(2), rng = Random.new(ctx.seed or 5), blade = follow(job, at, fwd, side, kind, ctx.blade) })
	Sounds.at(job, 0, "cut_" .. kind, Build.anchor(job.model, CFrame.new(at(4, 3, 0))), 1, 130 * k)
end

Cuts.tools = { streakCard = streakCard } -- also used by Bolts.luau

return Cuts
