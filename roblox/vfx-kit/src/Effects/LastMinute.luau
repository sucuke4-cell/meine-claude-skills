--!strict
-- The Last Minute (cinematic, 37 s, own idea). One minute to midnight a boy holds back the hand of the town clock - and time breaks.
--    0.0  STREET   he walks through the rain to the clock                 ordinary, slow
--    4.2  HAND     he grabs the minute hand and pushes it back            detail, tension
--    7.4  BREAK    numerals fly off, gears unfold, the clock swallows him flat face becomes deep
--   11.0  SHAFT    he falls through turning gears                         radial / side / from below
--   15.6  GLASS    everything stops; he touches the watch glass; it cracks
--   18.2  NOTHING  black and silent
--   19.6  CLOCK    one stroke of light after the other: he stands on a giant dial under the clock of the world
--   25.0  STOP     rings line up, the lights go out, one point - burst
--   27.2  FROZEN   a wave runs over the street: rain hangs in the air, only he can move
--   35.5  TICK     the hand moves by itself: it is not over
-- Every scene is a pure function of the time (Swarm), so any moment can be shown with tools/preview/record_cutscene.py.
-- Built from parts and two uploaded textures only. No strobing: one soft flash. The clock scene brings its own little street (Kit "set").
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Runner, Char, Quality, Swarm, Actor, Cutscene =
	VfxKit.Build, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Swarm, VfxKit.Actor, VfxKit.Cutscene
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local LIFE = 37
local T = { hand = 4.2, push = 5.9, wild = 7.4, pull = 9.5, shaft = 11, glass = 15.6, touch = 16.5, smash = 17.6, black = 17.98, dial = 19.6, wide = 22, stop = 25, burst = 26.7, frozen = 27.3, walk = 29.8, drop = 32, last = 34, tick = 35.5 }

local v3, cfn, ang, rgb = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB
local sin, cos, pi, rad, floor, abs, min, max = math.sin, math.cos, math.pi, math.rad, math.floor, math.abs, math.min, math.max
local TAU = pi * 2
local BRASS, DARK, STEEL = rgb(204, 146, 66), rgb(74, 50, 28), rgb(52, 62, 92)
local HOT, GOLD, AMBER, COLD = rgb(255, 236, 190), rgb(255, 184, 72), rgb(214, 112, 26), rgb(104, 164, 255)
local BLACK = Color3.new(0, 0, 0)
local ROMAN = { "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII" }
local C = v3(0, 3.7, 0) -- middle of the clock face
local R = 3 -- its radius
local FACE = 0.62 -- how far the face is in front of the middle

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
local function out(k: number): number
	return 1 - (1 - k) ^ 3
end
local function mix(a: number, b: number, k: number): number
	return a + (b - a) * k
end

local function build(job: Job, ctx: Ctx, _kit: any)
	local character = ctx.character
	local here = if ctx.cf then ctx.cf else CFrame.identity
	local base = Char.feet(here, character).Position
	local VOID = base + v3(0, 5000, 0) -- the other world: far away from the map, inside Cutscene's black walls
	local q = Quality.level
	local density = if q <= 1 then 0.55 elseif q == 2 then 0.8 else 1
	local function N(n: number): number
		return floor(n * density + 0.5)
	end

	local cut = Cutscene.begin(job, character)
	local actor = if character then Actor.new(character, job.model) else nil
	local H = Char.rootHeight(character)
	local sw = Swarm.new(job.model, if q <= 1 then 700 elseif q == 2 then 1050 else 1400)
	job.data.cut, job.data.swarm, job.data.actor = cut, sw, actor

	-- one light that travels with the scene
	local lampPart = Build.anchor(job.model, cfn(base))
	local lamp = Instance.new("PointLight")
	lamp.Shadows = false
	lamp.Parent = lampPart
	local function light(at: Vector3, color: Color3, power: number, range: number)
		lampPart.CFrame = cfn(at)
		lamp.Color, lamp.Brightness, lamp.Range = color, power, min(range, 60)
	end

	------------------------------------------------------------------ the street
	type Piece = { part: Part, day: Color3, sepia: Color3, dist: number, lined: boolean, glow: boolean }
	local set: { Piece } = {}
	local function piece(at: Vector3, size: Vector3, color: Color3, lined: boolean?, glow: boolean?, turn: CFrame?, shape: Enum.PartType?): Part
		local p = Build.part(job.model, cfn(base + at) * (turn or CFrame.identity), size, { Material = if glow then Enum.Material.Neon else Enum.Material.SmoothPlastic })
		p.Color = color
		if shape then
			p.Shape = shape
		end
		local grey = color.R * 0.3 + color.G * 0.55 + color.B * 0.15
		table.insert(set, {
			part = p, day = color, sepia = if glow then rgb(255, 214, 140) else Color3.new(grey * 0.55 + 0.03, grey * 0.4 + 0.018, grey * 0.24 + 0.01),
			dist = v3(at.X, 0, at.Z).Magnitude, lined = lined == true, glow = glow == true,
		})
		return p
	end
	local up90 = ang(0, 0, pi / 2)
	piece(v3(0, -1, 0), v3(260, 2, 260), rgb(44, 50, 70))
	for ring = 1, 3 do -- paving: thin round steps around the clock
		piece(v3(0, 0.02 + 0.05 * (3 - ring), 0), v3(0.12, ring * 11, ring * 11), ({ rgb(92, 96, 122), rgb(60, 67, 92), rgb(76, 82, 108) })[ring], false, false, up90, Enum.PartType.Cylinder)
	end
	local walls = { rgb(118, 78, 82), rgb(72, 92, 124), rgb(134, 112, 82), rgb(84, 104, 96), rgb(108, 84, 116) }
	for i = 0, 10 do
		local a = rad(-90 + (i - 5) * 25) -- a half circle of houses behind the clock and beside it
		local w, h, d = 12.5 + hash(i, 1) * 3, 10.5 + hash(i, 2) * 9, 10
		local at = v3(cos(a) * 36, 0, sin(a) * 36 + 6)
		local turn = ang(0, pi / 2 - a, 0)
		local wall = walls[i % 5 + 1]
		piece(at + v3(0, h / 2, 0), v3(w, h, d), wall, true, false, turn)
		piece(at + v3(0, h + 0.4, 0), v3(w + 1, 0.8, d + 1), rgb(40, 42, 58), false, false, turn)
		for side = -1, 1, 2 do -- pitched roof from two slabs
			piece(at + turn * v3(0, h + 2.9, side * 2.9), v3(w + 1.2, 0.7, 7.4), rgb(58, 52, 70), false, false, turn * ang(side * rad(38), 0, 0))
		end
		for floorNo = 0, floor((h - 5) / 5) do
			for k = -1, 1 do
				local lit = hash(i * 7 + k, floorNo + 3) > 0.45
				piece(at + turn * v3(k * w * 0.29, 5 + floorNo * 5, -d / 2 - 0.05), v3(1.9, 2.5, 0.2), if lit then rgb(236, 158, 70) else rgb(30, 36, 56), false, lit, turn)
				piece(at + turn * v3(k * w * 0.29, 3.55 + floorNo * 5, -d / 2 - 0.2), v3(2.5, 0.3, 0.5), rgb(150, 146, 160), false, false, turn)
			end
		end
	end
	for i = 0, 3 do -- street lamps
		local at = v3(if i % 2 == 0 then -9.5 else 9.5, 0, if i < 2 then 9 else 21)
		piece(at + v3(0, 4.5, 0), v3(0.45, 9, 0.45), rgb(34, 38, 54), true)
		piece(at + v3(0, 0.4, 0), v3(1.3, 0.8, 1.3), rgb(34, 38, 54))
		piece(at + v3(0, 9.4, 0), v3(1, 1.2, 1), rgb(255, 208, 130), false, true)
		piece(at + v3(0, 10.2, 0), v3(1.5, 0.4, 1.5), rgb(34, 38, 54))
	end
	local xz = ang(0, pi / 2, 0) -- cylinder axis X -> Z
	local caseBack = piece(C, v3(1, R * 2 + 1, R * 2 + 1), rgb(120, 80, 40), false, false, xz, Enum.PartType.Cylinder) -- case
	local caseRim = piece(C + v3(0, 0, 0.1), v3(1, R * 2 + 0.45, R * 2 + 0.45), BRASS, false, false, xz, Enum.PartType.Cylinder)
	local dialPlate = piece(C + v3(0, 0, 0.18), v3(0.96, R * 2, R * 2), rgb(255, 238, 200), false, false, xz, Enum.PartType.Cylinder)
	piece(v3(0, 0.35, 0), v3(5, 0.7, 2.6), rgb(78, 70, 74), true)
	piece(v3(0, R * 2 + 1.35, 0), v3(1.5, 0.9, 1), BRASS)
	local function openCase(open: boolean) -- lets one shot look out of the clock
		for _, p in { caseBack, caseRim, dialPlate } do
			local tr = if open then 1 else 0
			if p.Transparency ~= tr then
				p.Transparency = tr
			end
		end
	end
	local wet = -1
	local function paint(front: number) -- everything nearer than `front` belongs to the stopped world
		if front == wet then
			return
		end
		wet = front
		for _, s in set do
			local k = seg(front, s.dist - 2, s.dist + 7)
			local c = s.day:Lerp(s.sepia, k)
			if s.part.Color ~= c then
				s.part.Color = c
			end
		end
	end
	paint(0)

	------------------------------------------------------------------ drawing words
	local function line(a: Vector3, b: Vector3, w: number, color: Color3, tr: number)
		sw:line(a, b, w, color, tr)
	end
	-- gear in the XY plane of cf; glowing = share of the inner line that is lit
	local function gear(cf: CFrame, r: number, n: number, w: number, color: Color3, glowing: number, glowColor: Color3?, spokes: number?)
		local len = TAU * r / n * 1.05
		local lit = floor(n * glowing + 0.5)
		for i = 1, n do
			local a = cf * ang(0, 0, -i / n * TAU)
			sw:bar(a * cfn(0, r, 0), v3(len, w, w * 0.7), color, 0, true)
			sw:bar(a * cfn(0, r + w * 0.85, 0), v3(len * 0.5, w * 0.8, w * 0.6), color, 0, true)
			if i <= lit then
				sw:bar(a * cfn(0, r - w * 0.62, 0), v3(len, w * 0.14, w * 0.78), glowColor or GOLD, 0)
			end
		end
		for i = 1, spokes or 0 do
			sw:bar(cf * ang(0, 0, i / (spokes or 1) * TAU) * cfn(0, r * 0.5, 0), v3(w * 0.7, r, w * 0.4), color, 0, true)
		end
	end
	local function numeral(cf: CFrame, h: number, text: string, color: Color3, tr: number, solid: boolean?)
		local widths: { [string]: number } = { I = 0.32, V = 0.72, X = 0.72 }
		local total = 0
		for i = 1, #text do
			total += widths[string.sub(text, i, i)]
		end
		local x, w = -total / 2, h * 0.13
		for i = 1, #text do
			local ch = string.sub(text, i, i)
			local half = widths[ch] / 2
			local mid = cf * cfn((x + half) * h, 0, 0)
			if ch == "I" then
				sw:bar(mid, v3(w, h, w), color, tr, solid)
			elseif ch == "V" then
				sw:bar(mid * cfn(-0.15 * h, 0, 0) * ang(0, 0, rad(17)), v3(w, h, w), color, tr, solid)
				sw:bar(mid * cfn(0.15 * h, 0, 0) * ang(0, 0, rad(-17)), v3(w, h, w), color, tr, solid)
			else
				sw:bar(mid * ang(0, 0, rad(30)), v3(w, h * 1.08, w), color, tr, solid)
				sw:bar(mid * ang(0, 0, rad(-30)), v3(w, h * 1.08, w), color, tr, solid)
			end
			x += widths[ch]
		end
	end
	-- point on the clock face: a = clockwise from the top
	local function onFace(a: number, r: number, z: number): Vector3
		return base + C + v3(sin(a) * r, cos(a) * r, FACE + z)
	end
	local function hands(minute: number, hour: number, color: Color3)
		for i, a in { minute, hour } do
			local len, w = if i == 1 then 2.55 else 1.6, if i == 1 then 0.2 else 0.28
			local cf = cfn(onFace(0, 0, if i == 1 then 0.42 else 0.28)) * ang(0, 0, -a)
			sw:bar(cf * cfn(0, len / 2 - 0.25, 0), v3(w, len + 0.5, 0.1), color, 0, true)
			sw:bar(cf * cfn(0, len * 0.72, 0) * ang(0, 0, pi / 4), v3(w * 2, w * 2, 0.1), color, 0, true)
		end
	end
	local function face(k: number) -- numerals and strokes; k = how far they have come off
		for i = 1, 60 do
			local big = i % 5 == 0
			if big or density > 0.6 then
				local a = i / 60 * TAU
				local go = ease(seg(k, hash(i, 5) * 0.4, 1))
				if go < 0.97 then
					local p = onFace(a - go * 2.2, mix(2.86, 0.3, go) + sin(go * pi) * 2, 0.06 + sin(go * pi) * 2.6)
					sw:bar(cfn(p) * ang(go * 5, go * 4, -a), v3(if big then 0.12 else 0.05, if big then 0.26 else 0.16, 0.05), if k > 0 then GOLD else rgb(30, 30, 40), 0, k == 0)
				end
			end
		end
		for i = 1, 12 do
			local a = i / 12 * TAU
			local go = ease(seg(k, hash(i, 6) * 0.35, 1))
			if go < 0.97 then
				local p = onFace(a + go * 3, mix(2.25, 0.2, go) + sin(go * pi) * 3.4, 0.08 + sin(go * pi) * (3 + hash(i, 8) * 2))
				numeral(cfn(p) * ang(go * sg(i, 3) * 4, go * sg(i, 4) * 4, 0), 0.62 * (1 + go), ROMAN[i], if k > 0 then rgb(60, 36, 20):Lerp(HOT, min(k * 3, 1)) else rgb(30, 30, 40), 0, k < 0.1)
			end
		end
	end
	-- rain: its own clock can slow down, bend towards the face, or stop drop by drop
	local function rain(clock: (dist: number) -> number, bend: number, look: Vector3, spread: number)
		for i = 1, N(190) do
			local x, z = sg(i, 1) * spread, sg(i, 2) * spread
			local dist = v3(look.X + x, 0, look.Z + z).Magnitude
			local rc = clock(dist)
			local moving = clock(dist + 0.35) ~= rc or bend > 0 or rc < 0
			local h = 19 + hash(i, 4) * 3
			local y = (hash(i, 3) * h - math.abs(rc) * 34) % h
			local p = base + v3(look.X + x, y, look.Z + z)
			if rc < 0 then -- stopped: a round drop with a bright rim, the front passed
				sw:bar(cfn(p), v3(0.15, 0.21, 0.15), rgb(190, 222, 255), 0.05, false, Enum.PartType.Ball)
			elseif bend > 0 then
				local k = ease(seg(bend, hash(i, 7) * 0.6, 1))
				local goal = base + C + v3(0, 0, FACE)
				local ahead = min(k + 0.05, 1)
				local function at(m: number): Vector3
					local r = (p - goal) * (1 - m)
					local a = m * 2.4
					return goal + v3(r.X * cos(a) - r.Y * sin(a), r.X * sin(a) + r.Y * cos(a), r.Z)
				end
				if k < 0.96 then
					line(at(k), at(ahead) - v3(0, 0.9 * (1 - k), 0), 0.05, COLD:Lerp(HOT, k), 0.35)
				end
			else
				sw:bar(cfn(p), v3(0.035, 1.5, 0.035), rgb(150, 178, 224), if moving then 0.55 else 0.4)
			end
		end
	end
	-- soft light behind a point, as seen from the camera: a dark hero always gets one
	local function behind(at: Vector3, size: number, color: Color3, tr: number, back: number)
		local dir = (at - cut.state.pos).Unit
		sw:glow(at + dir * back, size, color, tr)
	end

	------------------------------------------------------------------ poses (turns in body axes, +X = to the front)
	local function rx(d: number): CFrame
		return ang(rad(d), 0, 0)
	end
	local STEP = 0.9 -- half a step
	-- legs that never slide: the standing foot moves back exactly as fast as the body moves on
	local function stride(way: number): ({ [string]: CFrame }, number)
		local p = way / (2 * STEP) + 0.5
		local u = p - floor(p)
		local a, b = math.asin((STEP - 2 * STEP * u) / 2), math.asin((-STEP + 2 * STEP * ease(u)) / 2)
		local left = floor(p) % 2 == 0
		local legL, legR = if left then a else b, if left then b else a
		return {
			LeftHip = ang(legL, 0, 0), RightHip = ang(legR, 0, 0), LeftShoulder = ang(legR * 0.8, 0, 0), RightShoulder = ang(legL * 0.8, 0, 0),
			RootJoint = ang(rad(-3), -(legL - legR) * 0.08, 0), Neck = rx(4),
		}, 2 * cos(a) - 2
	end
	-- turn that lets an arm point at a place
	local function reach(root: CFrame, side: number, at: Vector3): CFrame
		local shoulder = root * v3(1.5 * side, 0.5, 0)
		local d = root:VectorToObjectSpace(at - shoulder).Unit
		local down = v3(0, -1, 0)
		local axis = down:Cross(d)
		if axis.Magnitude < 1e-3 then
			return CFrame.identity
		end
		return CFrame.fromAxisAngle(axis.Unit, math.acos(math.clamp(down:Dot(d), -1, 1)))
	end
	local function floating(t: number, wild: number): { [string]: CFrame }
		return {
			RightShoulder = ang(rad(120 + sin(t * 5.1) * 26 * wild), 0, rad(38 + sin(t * 4.3) * 18 * wild)),
			LeftShoulder = ang(rad(118 + sin(t * 4.6 + 2) * 26 * wild), 0, rad(-40 + sin(t * 5.3) * 18 * wild)),
			RightHip = ang(rad(-14 + sin(t * 4.1 + 1) * 24 * wild), 0, rad(9)), LeftHip = ang(rad(24 + sin(t * 4.4 + 4) * 24 * wild), 0, rad(-9)),
			Neck = ang(rad(-14 + sin(t * 3) * 6 * wild), rad(sin(t * 2.3) * 12 * wild), 0),
		}
	end
	local hero = CFrame.identity -- root of the figure in this frame
	local function pose(cf: CFrame, turns: { [string]: CFrame })
		hero = cf
		if actor then
			actor:pose(cf, turns)
		end
	end
	local HX, HZ = -1.35, 2.15 -- where he stands at the clock
	local START = 7 * 2 * STEP -- seven steps
	local function away()
		if actor then
			actor:hide()
		end
	end

	local STREET: VfxKit.Mood = { ambient = rgb(58, 70, 108), brightness = 1.1, clock = 0.5, fog = rgb(16, 22, 44), fogEnd = 210 }
	local SEPIA: VfxKit.Mood = { ambient = rgb(104, 82, 58), brightness = 1.4, clock = 0.5, fog = rgb(34, 22, 12), fogEnd = 210 }
	local SPACE: VfxKit.Mood = { void = rgb(3, 3, 8), ambient = rgb(56, 50, 66), brightness = 1.6 }
	local NOTHING: VfxKit.Mood = { void = BLACK, ambient = BLACK, brightness = 0 }

	------------------------------------------------------------------ scenes
	local ONE = TAU / 60 -- one minute on the dial
	local START_MINUTE = -ONE * 1 -- 11:59
	local function street(t: number)
		cut:mood(STREET, "street")
		paint(0)
		light(base + v3(0, 4.4, 3.4), rgb(255, 208, 134), 1.6, 26)
		local way = START * ease(seg(t, 0.2, T.hand - 0.25)) ^ 0.92
		way = min(way, START)
		local turns, bob = stride(way)
		pose(cfn(base + v3(HX, H + bob, HZ + START - way)), turns)
		face(0)
		hands(START_MINUTE, -ONE * 1 / 12, rgb(30, 28, 36))
		rain(function() return t end, 0, v3(0, 0, 10), 20)
		sw:glow(base + C + v3(0, 0, 0.4), 15, rgb(255, 190, 104), 0.72)
		if t < 2.1 then
			local k = t / 2.1
			cut:shot(base + v3(mix(-5.6, -4.8, k), mix(8, 5.4, k), mix(26, 23.5, k)), base + v3(0, 5.4, 0), 52, -1.5)
		else
			local k = seg(t, 2.1, T.hand)
			local z = hero.Position.Z - base.Z
			cut:shot(base + v3(mix(-4.2, -4.7, k), mix(3.4, 5.5, k), max(z - 5.6, 0)), hero.Position + v3(0.2, mix(0.8, 1.3, k), 0), mix(46, 40, k), 2)
		end
	end

	-- the hand: 11:59 -> pushed back to 11:52, trembling; then it breaks loose
	local function minuteAt(t: number): number
		local a = START_MINUTE + ONE * 0.85 * out(seg(t, 4.75, 4.85)) -- one last tick towards twelve ...
		a -= ease(seg(t, 5.55, 7.1)) * ONE * 9 -- ... and he pushes it back
		if t > 5.5 and t < T.wild then
			a += math.noise(t * 14, 3) * 0.03
		end
		return a - max(0, t - T.wild) ^ 2.2 * 5
	end
	local function atClock(t: number)
		local a = minuteAt(t)
		local grab = onFace(a, 1.45, 0.5)
		local lean = ease(seg(t, 5.4, 6.4))
		local root = cfn(base + v3(HX - 0.1 * lean, H - 0.1 * lean, HZ)) * ang(0, rad(-10), rad(5 * lean)) * rx(-7 * lean)
		local up = ease(seg(t, 4.85, 5.35))
		local arm = CFrame.identity:Lerp(reach(root, 1, grab), 1)
		if up < 1 then
			arm = reach(root, 1, (root * v3(1.5, -1.5, 0)):Lerp(grab, up) + root.LookVector * sin(up * pi) * 1.2)
		end
		pose(root, {
			RightShoulder = arm, LeftShoulder = ang(rad(-34 * lean), 0, rad(-12 * lean)),
			RightHip = rx(-12 * lean), LeftHip = rx(16 * lean), Neck = ang(rad(14), rad(-8), 0),
		})
		return a
	end
	local function handScene(t: number)
		cut:mood(STREET, "street")
		local a = atClock(t)
		openCase(t >= 5.85)
		local strain = ease(seg(t, 5.6, T.wild))
		light(base + v3(-0.4, 4.2, 3.6), rgb(255, 208, 134):Lerp(rgb(255, 150, 60), strain), 1.6 + strain, 22)
		face(0)
		hands(a, -ONE / 12 - strain * 0.05, rgb(30, 28, 36):Lerp(rgb(255, 120, 40), strain * 0.6))
		rain(function() return t - strain * (t - 5.6) * 0.45 end, 0, v3(0, 0, 10), 20)
		if t < 5.85 then
			sw:glow(base + C + v3(0, 0, 0.3), 12, rgb(255, 170, 80), 0.75)
		end
		for i = 1, floor(strain * 26) do -- hairline light leaves the hub: first sign that something breaks
			local d, l = hash(i, floor(t * 12)) * TAU, 0.3 + hash(i, 9) * 1.6 * strain
			line(onFace(d, 0.25, 0.2), onFace(d + 0.05, 0.25 + l, 0.25), 0.025, HOT, 0.2)
		end
		if t < 5.85 then
			local k = seg(t, T.hand, 5.85)
			cut:shot(base + v3(mix(2.7, 1.9, k), mix(4.9, 5.2, k), mix(4.7, 4.1, k)), base + v3(-0.15, 5.1, 0.6), 44, 3)
		else -- out of the clock: strokes and hands dark in front of his face
			local k = seg(t, 5.85, T.wild)
			cut:shot(base + v3(mix(1.5, 0.9, k), mix(3.5, 3.8, k), mix(-3.6, -3, k)), hero.Position + v3(0.35, 1.25, 0), mix(46, 40, k), 3 + 3 * k, 0.02 + 0.05 * k)
		end
	end

	-- gears unfold out of the face, one behind the other, towards the hero
	local function mouth(t: number, k: number)
		for i = 1, 5 do
			local g = out(seg(k, i * 0.09, i * 0.09 + 0.5))
			if g > 0 then
				local r = mix(0.4, 1.5 + i * 0.85, g)
				gear(cfn(base + C + v3(0, 0, FACE - 0.2 + g * (6 - i) * 0.55)) * ang(0, 0, t * (if i % 2 == 0 then 1.7 else -1.4) * (1 + k * 2)), r, 10 + i * 2, 0.34, if i % 2 == 0 then DARK else BRASS, 1, if i % 2 == 0 then AMBER else GOLD)
			end
		end
	end
	local function wild(t: number)
		cut:mood(STREET, "street")
		local k = seg(t, T.wild, T.shaft - 0.4)
		local pull = ease(seg(t, T.pull, T.shaft - 0.1))
		openCase(false)
		dialPlate.Color = rgb(255, 238, 200):Lerp(rgb(8, 5, 6), ease(seg(k, 0.12, 0.4)))
		light(base + v3(0, 4, 3.5), GOLD, 2.6, 30)
		face(seg(k, 0, 0.62))
		if k < 0.5 then
			hands(minuteAt(t), minuteAt(t) / 5, GOLD)
		end
		mouth(t, k)
		rain(function() return min(t, T.wild + 0.6) end, seg(t, 8, T.shaft + 0.2), v3(0, 0, 10), 20)
		-- thrown back, digs in his heels, then his feet leave the ground
		local back = out(seg(t, T.wild, T.wild + 0.5))
		local start = v3(HX, H, HZ)
		local held = start:Lerp(v3(0.4, H - 0.15, 7.2), back) - v3(0, 0, ease(seg(t, 8.5, T.pull)) * 1.1)
		local goal = C + v3(0, 0, 1)
		local at = held:Lerp(goal, pull ^ 1.6) + v3(0, sin(pull * pi) * 1.5, 0)
		local turns: { [string]: CFrame }
		if t < T.pull then
			local brace = ease(seg(t, 7.8, 8.4))
			turns = {
				RightShoulder = ang(rad(mix(70, 96, brace)), 0, rad(14)), LeftShoulder = ang(rad(mix(60, 104, brace)), 0, rad(-14)),
				RightHip = rx(30 * brace + 8), LeftHip = rx(-22 * brace), Neck = rx(8 * brace),
			}
		else
			turns = floating(t * 1.4, 0.8)
		end
		local shrink = pull ^ 1.6
		pose(cfn(base + at) * ang(rad(mix(14 * back, -84, ease(seg(pull, 0, 0.55)))), pull * pull * 2.4, 0), turns)
		sw:glow(base + C + v3(0, 0, FACE), 10 + k * 14, AMBER, 0.55, nil, 0)
		sw:glow(base + C + v3(0, 0, FACE - 0.1), 3 + k * 3, HOT, 0.25)
		if t < 8.6 then -- from the clock's side: the parts come at us, he flies back
			local s = seg(t, T.wild, 8.6)
			cut:shot(base + v3(mix(5.6, 7.2, s), mix(3.4, 2.8, s), mix(7.5, 8.6, s)), base + v3(-0.6, 3.9, 2.2), 58, 5 - 3 * s, 0.12)
		elseif t < T.pull + 0.1 then -- side view: the pull becomes visible
			local s = seg(t, 8.6, T.pull + 0.1)
			cut:shot(base + v3(-13 + s, 3, 6.5 - s), base + v3(0, 4, 3.6), 50, -3, 0.06)
		else -- behind him: he against the light
			local s = seg(t, T.pull + 0.1, T.shaft)
			cut:shot(base + v3(mix(1.8, 0.3, s), mix(2.2, 3.4, s), mix(13.5, 9.5, ease(s))), base + C, mix(54, 40, s), s * s * 24, 0.1)
		end
		return shrink
	end

	-- iris of twelve blades right in front of the camera: closes over the street, opens in the shaft
	local function iris(open: number)
		if open >= 1 then
			return
		end
		local cam = cut.camera.CFrame
		local r = 2.6 * open
		for i = 1, 12 do
			local cf = cam * cfn(0, 0, -1.6 - i * 0.004) * ang(0, 0, i / 12 * TAU + open * 1.2)
			sw:bar(cf * cfn(0.5, r + 1.5, 0), v3(2.4, 3, 0.002), rgb(16, 11, 8), 0, true)
			sw:bar(cf * cfn(0.5, r + 0.012, 0.003), v3(2.4, 0.024, 0.002), GOLD, 0)
		end
	end

	local function shaft(t: number)
		cut:mood(SPACE, "shaft")
		local tt = t - T.shaft
		local fall = tt * 62
		local at = VOID + v3(sin(t * 1.3) * 1.6, -fall, cos(t * 1.1) * 1.6)
		local spin = tt * 0.9
		pose(cfn(at) * ang(rad(-74 + sin(t * 1.9) * 16), spin, rad(sin(t * 1.5) * 20)), floating(t, 1))
		local shot = if t < 12.7 then 1 elseif t < 14.2 then 2 else 3
		if shot == 1 then
			local k = seg(t, T.shaft, 12.7)
			cut:shot(at + v3(3.2 - k * 5, 15 - k * 3, 4 - k * 3), at + v3(0, -20, 0) + v3(0.1, 0, 0), 68, t * 26, 0.05)
		elseif shot == 2 then
			cut:shot(at + v3(31, 5, 13 - (t - 12.7) * 7), at + v3(0, -1, 0), 58, -8, 0)
		else
			local k = seg(t, 14.2, T.glass)
			cut:shot(at + v3(1.6, -9 + k * 2.4, 2.4), at + v3(0, 1, 0), 62, -t * 20, 0.04)
		end
		light(at + (cut.state.pos - at).Unit * 6 + v3(0, -5, 0), GOLD, 2, 34)
		local gap = 25
		local first = floor(-(fall + 95) / gap)
		for j = first, floor((55 - fall) / gap) do
			local y = j * gap
			local r = 17 + hash(j, 1) * 7
			local turn = t * (if j % 2 == 0 then 0.7 else -0.55) + j
			local near = 1 - seg(abs(y + fall), 40, 150) * 0.6
			gear(cfn(VOID + v3(0, y, 0)) * ang(pi / 2, 0, 0) * ang(0, 0, turn), r, N(20), 2.4, BRASS:Lerp(DARK, hash(j, 2)):Lerp(BLACK, 1 - near), 1, GOLD:Lerp(AMBER, hash(j, 3)))
			-- a smaller wheel bites into it from the side
			local d = hash(j, 4) * TAU
			gear(cfn(VOID + v3(cos(d) * (r + 8), y + 1, sin(d) * (r + 8))) * ang(pi / 2, 0, 0) * ang(0, 0, -turn * 2), 6.4, N(12), 1.5, STEEL, 1, COLD, 3)
		end
		for i = 1, 12 do -- lost numerals fall with him, some slower, some faster
			local rel = (hash(i, 1) * 150 + tt * sg(i, 2) * 26) % 150 - 90
			local a = hash(i, 3) * TAU + t * 0.2
			local d = 6 + hash(i, 4) * 7
			numeral(cfn(at + v3(cos(a) * d, rel, sin(a) * d)) * ang(t * sg(i, 5) * 2, t * sg(i, 6) * 2, i), 2.2, ROMAN[i], HOT, 0.1)
		end
		for i = 1, N(46) do -- air rushing past
			local rel = (hash(i, 7) * 160 + tt * 90) % 160 - 100
			local a, d = hash(i, 8) * TAU, 4 + hash(i, 9) * 11
			sw:bar(cfn(at + v3(cos(a) * d, rel, sin(a) * d)), v3(0.05, 7, 0.05), if i % 3 == 0 then COLD else HOT, 0.55)
		end
		local deep = VOID + v3(0, -fall - 190, 0)
		sw:glow(deep, 150, AMBER, 0.35)
		sw:glow(deep + v3(0, 8, 0), 60, HOT, 0.1)
		if shot == 2 then
			behind(at, 24, AMBER, 0.35, 8)
		elseif shot == 3 then
			sw:glow(at + v3(0, 60, 0), 74, GOLD, 0.25)
			sw:glow(at + v3(0, 58, 0), 26, HOT, 0.15)
		end
	end

	-- everything stands still, even the spray; he hangs in front of an invisible watch glass
	local GL = VOID + v3(0, 0, -400)
	local RAYS, LEVELS = 13, 6
	local function shard(i: number, l: number, grow: number): Vector3
		local a = (i + sg(i % RAYS, 11) * 0.34) / RAYS * TAU + sg((i % RAYS) * 7 + l, 12) * 0.24
		local r = (l / LEVELS) ^ 1.45 * 9.5 * (1 + sg((i % RAYS) + l * 31, 13) * 0.14) * grow
		return GL + v3(cos(a) * r, sin(a) * r, 0)
	end
	local function glass(t: number)
		cut:mood(SPACE, "glass")
		local smash = seg(t, T.smash, T.black)
		local hand = out(seg(t, 16, T.touch))
		local root = cfn(GL + v3(-1.35, -1.6, 2.75 - 0.25 * hand + smash * 1.5)) * ang(rad(4 * hand), rad(-8), 0)
		pose(root, {
			RightShoulder = if hand > 0 then reach(root, 1, (root * v3(1.7, -1.4, -0.4)):Lerp(GL + v3(0.05, -0.05, 0), hand)) else ang(rad(20), 0, rad(24)),
			LeftShoulder = ang(rad(16), 0, rad(-34)), RightHip = rx(-10), LeftHip = rx(18), Neck = ang(rad(8), rad(-6), 0),
		})
		light(GL + v3(0.5, 0.5, -3.5), HOT, 1.2 + 2.5 * seg(t, T.touch, T.smash), 24)
		for i = 1, 5 do -- the gears stand
			gear(cfn(GL + v3(cos(i * 1.26 - 1.2) * 42, sg(i, 22) * 11 + 3, sin(i * 1.26 - 1.2) * 42)) * ang(rad(sg(i, 23) * 40), rad(sg(i, 24) * 50), i), 9 + hash(i, 25) * 8, N(18), 2, DARK, 0.6, AMBER, 4)
		end
		for i = 1, N(60) do
			local p = GL + v3(sg(i, 26) * 16, sg(i, 27) * 9, 6 - hash(i, 28) * 30)
			sw:bar(cfn(p) * ang(i, i * 2, 0), v3(0.09, 0.09, 0.09), if i % 3 == 0 then COLD else GOLD, 0.2)
		end
		-- the crack: rays from the finger, jagged rings between them, bright at the point of touch
		local g = seg(t, T.touch, T.smash)
		local stage = if g < 0.45 then out(g / 0.45) * 2.4 else 2.4 + ease((g - 0.45) / 0.55) * (LEVELS - 2.4)
		if smash == 0 and g > 0 then
			for i = 1, RAYS do
				for l = 1, LEVELS do
					local k = math.clamp(stage - l + 1, 0, 1)
					if k > 0 then
						local a, b = shard(i, l - 1, 1), shard(i, l, 1)
						local w = 0.055 * (1 - l / (LEVELS + 2))
						line(a, a:Lerp(b, k), w, HOT, 0)
						if stage > l + 0.4 and hash(i * 5 + l, 14) > 0.25 then
							line(b, shard(i + 1, l, 1), w * 0.55, GOLD, 0.15)
						end
					end
				end
			end
			sw:glow(GL + v3(0, 0, -0.4), 1 + g * 4, HOT, 0.55 - g * 0.2)
		elseif smash > 0 then -- the panes come out of their frame towards us
			for i = 1, RAYS do
				for l = 1, LEVELS do
					local a, b, c, d = shard(i, l - 1, 1), shard(i, l, 1), shard(i + 1, l, 1), shard(i + 1, l - 1, 1)
					local mid = (a + b + c + d) / 4
					local dirOut = (mid - GL) / 9
					local fly = smash * 0.55
					local p = mid + dirOut * fly * 14 + v3(0, -9 * fly * fly, fly * (13 + hash(i * 3 + l, 15) * 22))
					local size = v3((c - b).Magnitude * 0.92, (b - a).Magnitude * 0.92, 0.05)
					local cf = cfn(p) * ang(sg(i + l * 9, 16) * fly * 6, sg(i + l * 9, 17) * fly * 6, math.atan2(mid.Y - GL.Y, mid.X - GL.X) - pi / 2)
					sw:bar(cf, size, rgb(28, 30, 46), 0.1, true)
					sw:bar(cf * cfn(0, size.Y / 2, 0), v3(size.X, 0.05, 0.07), HOT, 0)
				end
			end
		end
		if t < 16.35 then
			local k = seg(t, T.glass, 16.35)
			cut:shot(GL + v3(mix(-8.6, -7.4, k), 0.7, mix(-3.6, -3, k)), GL + v3(-0.8, -0.7, 1.3), 44, 0)
		elseif t < 17.25 then -- through the glass into his face
			local k = seg(t, 16.35, 17.25)
			cut:shot(GL + v3(-3.1, 0.7, mix(-5.4, -4.7, k)), GL + v3(-0.85, -0.05, 1.2), 46, 3)
		else
			local k = seg(t, 17.25, T.black)
			cut:shot(GL + v3(1.4 - k, 1.1, mix(8.2, 9, k)), GL, 56, -3, 0.03 + smash * 0.25)
		end
	end

	------------------------------------------------------------------ the clock of the world
	local W = VOID + v3(0, 0, 900)
	local CORE = v3(0, 60, -138)
	local DZ = -60 -- he stands on the twelve
	local DEEP: VfxKit.Mood = { void = rgb(3, 3, 8), ambient = rgb(34, 32, 48), brightness = 0.7 }
	-- three rings of strokes around a heart of gears. calm 0 = every ring on its own axis, 1 = all in one plane. dark = lights that are already out
	local function worldClock(at: Vector3, size: number, t: number, grow: number, calm: number, dark: number)
		for r = 1, 3 do
			local g = out(seg(grow, (r - 1) * 0.16, (r - 1) * 0.16 + 0.55))
			if g > 0 then
				local radius = size * (1.18 - r * 0.24)
				local wobble = ang(rad(({ 68, -52, 24 })[r]), rad(({ 12, 40, -62 })[r]), 0) * ang(0, t * ({ 0.22, -0.3, 0.42 })[r], 0)
				local cf = cfn(at) * wobble:Lerp(CFrame.identity, calm) * ang(0, 0, t * ({ 0.12, -0.2, 0.3 })[r] * (1 - calm))
				local n = N(({ 60, 48, 36 })[r])
				for i = 1, floor(n * g) do
					local a = cf * ang(0, 0, -i / n * TAU)
					local big = i % (n // 12) == 0
					local off = seg(dark * 3.4 - (r - 1) - i / n, 0, 0.12)
					sw:bar(a * cfn(0, radius, 0), v3(TAU * radius / n * 1.04, size * 0.022, size * 0.06), BRASS:Lerp(DARK, r * 0.25), 0, true)
					if off < 1 then
						local l = size * (if big then 0.12 else 0.06)
						sw:bar(a * cfn(0, radius - l * 0.5 - size * 0.015, 0), v3(size * (if big then 0.02 else 0.009), l, size * 0.02), (if big then HOT else GOLD):Lerp(BLACK, off), off)
					end
				end
			end
		end
		local heart = out(seg(grow, 0.45, 0.9))
		if heart > 0 then
			for i = 1, 3 do
				local lit = 1 - seg(dark * 3.4 - 2.4, 0, 0.7)
				gear(cfn(at) * ang(rad(20 * i) * (1 - calm), rad(50 * i) * (1 - calm), t * (if i == 2 then -1 else 0.8) * (1 - calm)), size * (0.1 + 0.075 * i) * heart, N(12 + i * 2), size * 0.035, if i == 2 then STEEL else BRASS, lit, if i == 2 then COLD else GOLD, if i == 1 then 4 else 0)
			end
		end
	end
	local function dialFloor(t: number, lit: number, dark: number)
		sw:bar(cfn(W + v3(0, -0.6, 0)) * up90, v3(1, 150, 150), rgb(9, 9, 15), 0, true, Enum.PartType.Cylinder)
		local show = seg(lit, 5, 14) * (1 - seg(dark, 0, 0.3))
		if show > 0 then -- both giant hands point at him
			for i, len in { 49, 31 } do
				local w = if i == 1 then 1.5 else 2.6
				local cf = cfn(W + v3(0, 0.15 * i, 0)) * ang(0, if i == 1 then 0.035 else -0.03, 0)
				sw:bar(cf * cfn(0, 0, -len / 2 * show), v3(w, 0.2, len * show), BRASS, 0, true)
				sw:bar(cf * cfn(0, 0.08, -len / 2 * show), v3(w * 0.25, 0.2, len * show * 0.96), GOLD, 0.1)
			end
			for k = 1, 2 do
				local rr, n = 17 * k + 6, N(24 * k)
				for i = 1, floor(n * show) do
					sw:bar(cfn(W) * ang(0, -i / n * TAU, 0) * cfn(0, 0.03, -rr), v3(TAU * rr / n * 0.62, 0.1, 0.35), AMBER, 0.2)
				end
			end
		end
		for i = 0, 59 do
			local on = seg(lit, i, i + 0.6)
			local off = seg(dark * 1.5 - i / 60 * 0.5, 0, 0.1)
			if on > 0 and off < 1 then
				local big = i % 5 == 0
				local a = cfn(W) * ang(0, -i / 60 * TAU, 0)
				local l = if big then 13 else 5
				sw:bar(a * cfn(0, 0.02, -68 + l / 2), v3(if big then 1.5 else 0.6, 0.12, l * out(on)), (if big then HOT else GOLD):Lerp(BLACK, off * 0.9), 0.05)
			end
		end
	end
	local function atDial(t: number, turns: { [string]: CFrame })
		pose(cfn(W + v3(0, H, DZ)) , turns)
	end
	local function dial(t: number)
		cut:mood(DEEP, "dial")
		local dark = seg(t, 25.3, 26.25)
		-- 12 strokes come slowly, the rest races round the dial
		local lit = if t < 21.2 then seg(t, T.dial, 21.2) ^ 1.6 * 5 else 5 + ease(seg(t, 21.2, 23)) * 55
		local grow = seg(t, 22.5, 24.3)
		local calm = ease(seg(t, 24.3, 25.2))
		local look = ease(seg(t, 21.3, 22.4))
		local shield = out(seg(t, 26.45, 26.75))
		atDial(t, {
			Neck = ang(rad(mix(-16, 24, look)), 0, 0),
			RightShoulder = ang(rad(mix(4, 112, shield)), 0, rad(mix(3, -28, shield))), LeftShoulder = ang(rad(mix(-4, 104, shield)), 0, rad(mix(-3, 28, shield))),
			RightHip = rx(-14 * shield), LeftHip = rx(18 * shield), RootJoint = rx(-6 * shield),
		})
		dialFloor(t, lit, dark)
		if grow > 0 then
			worldClock(W + CORE, 62, t, grow, calm, dark)
			sw:glow(W + CORE + v3(0, 0, -30), 130 * grow, AMBER, mix(0.62, 1, dark))
			sw:glow(W + CORE, 30 * grow * (1 - dark * 0.8), HOT, mix(0.2, 0.05, dark))
		end
		if dark >= 1 then -- one last point
			local k = seg(t, 26.25, T.burst)
			sw:glow(W + CORE, mix(7, 2.4, ease(k)), HOT, 0, nil, 4, 2)
			for i = 1, 2 do
				local k2 = seg(t, 26.05 + i * 0.12, T.burst)
				local r = mix(58, 0.5, k2 ^ 2)
				for j = 1, 48 do
					local a = cfn(W + CORE) * ang(0, 0, j / 48 * TAU)
					sw:bar(a * cfn(0, r, 0), v3(TAU * r / 48, 0.16, 0.16), GOLD, 0.25)
				end
			end
		end
		light(W + v3(0, mix(0.6, 13, grow), DZ - 7), GOLD:Lerp(HOT, 0.4), mix(2.2, 0.15, dark), 34)
		if t < 21.3 then -- low at the ground: the stroke under his feet, then its neighbours
			local k = seg(t, T.dial, 21.3)
			cut:shot(W + v3(mix(-10, -7, k), 1.1, mix(DZ + 9, DZ + 7.5, k)), W + v3(1.6, 2.7, DZ - 2), 52, 0)
			sw:glow(W + v3(0, 0.3, DZ - 1), 26, AMBER, mix(1, 0.62, ease(seg(t, T.dial, 20.1))), nil, -3)
		elseif t < 22.75 then -- from high above: the light races round the dial, he is the smallest thing on it
			local k = seg(t, 21.3, 22.75)
			cut:shot(W + v3(mix(16, 4, k), mix(84, 96, k), mix(40, 46, k)), W + v3(0, 0, -8), 66, mix(-9, 4, k))
		elseif t < 24.4 then -- low and far: something wakes up above him
			local k = ease(seg(t, 22.75, 24.4))
			cut:shot(W + v3(mix(24, 17, k), 5, mix(DZ + 70, DZ + 62, k)), W + v3(0, mix(33, 36, k), DZ - 10), 64, -2)
		else -- close behind him, he looks up at it
			local k = seg(t, 24.4, T.burst)
			cut:shot(W + v3(mix(4.6, 3.6, k), 1.5, mix(DZ + 14, DZ + 11, k)), W + v3(0.6, mix(8.4, 8.8, k), DZ - 8), mix(66, 60, k), 1)
		end
	end
	local function burst(t: number)
		cut:mood(DEEP, "dial")
		local k = seg(t, T.burst, T.frozen + 0.1)
		local e = out(k)
		atDial(t, {
			RightShoulder = ang(rad(128), 0, rad(-28)), LeftShoulder = ang(rad(118), 0, rad(28)), RightHip = rx(-18), LeftHip = rx(24), RootJoint = rx(-10), Neck = rx(-10),
		})
		sw:bar(cfn(W + v3(0, -0.6, 0)) * up90, v3(1, 150, 150), rgb(9, 9, 15), 0, true, Enum.PartType.Cylinder)
		local p = W + CORE
		for i = 1, 22 do -- a few thick rays, more thin ones
			local thick = i <= 7
			local d = v3(sg(i, 31), sg(i, 32) * 0.8 - 0.1, sg(i, 33) * 0.7 + 0.25).Unit
			local len = (if thick then 210 else 130 + hash(i, 34) * 120) * e
			line(p + d * len * k * 0.45, p + d * len, (if thick then 2.2 else 0.7) * (1 - k * 0.8), if thick then HOT else GOLD, k * 0.7)
		end
		for i = 1, 6 do -- whole gears fly out
			local d = v3(sg(i, 35), sg(i, 36), hash(i, 37) * 0.9 + 0.2).Unit
			gear(cfn(p + d * e * (60 + hash(i, 38) * 40)) * ang(t * 5 + i, t * 4, i), 5 + hash(i, 39) * 5, 10, 1.8, BRASS, 1, HOT)
		end
		for i = 1, N(190) do
			local d = v3(sg(i, 41), sg(i, 42), sg(i, 43) + 0.2).Unit
			local s = 0.5 + hash(i, 44) ^ 3 * 4
			sw:bar(cfn(p + d * e * (30 + hash(i, 45) * 110)) * ang(i + t * 6 * sg(i, 46), i * 2, t * 7 * sg(i, 47)), v3(s, s * 0.35, s * 0.6), if i % 4 == 0 then HOT elseif i % 4 == 1 then GOLD else DARK, 0, i % 4 > 1)
		end
		for r = 1, 2 do
			local radius = e * (if r == 1 then 105 else 64)
			for j = 1, 40 do
				local a = cfn(p) * ang(rad(r * 64 - 60), rad(r * 22), 0) * ang(0, 0, j / 40 * TAU)
				sw:bar(a * cfn(0, radius, 0), v3(TAU * radius / 40, 1.6 * (1 - k), 0.5), if r == 1 then HOT else COLD, k * 0.8)
			end
		end
		sw:glow(p + v3(0, 0, -20), 90 + e * 260, AMBER, 0.1 + k * 0.35)
		sw:glow(p, 26 + e * 80, HOT, k * 0.4, nil, 0, 2)
		light(W + v3(0, 9, DZ - 9), HOT, 5, 40)
		cut:shot(W + v3(3.6, 1.5 + k, DZ + 11 + k * 5), W + v3(0.6, 8.8, DZ - 8), mix(62, 74, e), 1 - 4 * k, 0.6 * (1 - k))
		cut:cover(HOT, seg(t, T.burst + 0.3, T.frozen + 0.02) ^ 2) -- the only flash: it is the way back into the street
	end

	------------------------------------------------------------------ the street without time
	local SPEED = 21
	local function frozen(t: number)
		local front = max(0, t - T.frozen - 0.15) * SPEED
		local done = seg(front, 6, 40)
		cut:mood({ ambient = (STREET.ambient :: Color3):Lerp(SEPIA.ambient, done), brightness = 1.3, clock = 0.5, fog = (STREET.fog :: Color3):Lerp(SEPIA.fog :: Color3, done), fogEnd = 210 }, if done > 0.5 then "sepia" else "street")
		paint(front)
		dialPlate.Color = rgb(255, 238, 200):Lerp(rgb(255, 206, 128), done)
		cut:cover(HOT, 1 - out(seg(t, T.frozen, T.frozen + 0.45)))
		light(base + v3(0, 4.4, 3.6), rgb(255, 204, 128), 2, 28)
		face(0)
		-- the hand that he pushed back: it stands at 11:51 and shivers
		hands(START_MINUTE - ONE * 8 + math.noise(t * 9, 5) * 0.02 + ONE * out(seg(t, 36.1, 36.18)) + ONE * out(seg(t, 36.62, 36.7)), -ONE / 12, rgb(34, 32, 40))
		rain(function(dist: number): number
			local stopAt = T.frozen + 0.15 + dist / SPEED
			return if t > stopAt then -stopAt else t
		end, 0, v3(0, 0, 11), 17)
		-- the front itself: strokes of a dial that race outwards over the ground
		if front > 0 and front < 95 then
			local n = N(72)
			for i = 1, n do
				local a = cfn(base) * ang(0, i / n * TAU, 0)
				local h = (0.8 + hash(i, floor(t * 14)) * 2.6) * (1 - front / 100)
				sw:bar(a * cfn(0, h / 2, -front), v3(0.22, h, 0.22), HOT, 0.05)
				sw:bar(a * cfn(0, 0.12, -front + 1), v3(TAU * front / n, 0.1, 0.5), GOLD, 0.1)
				if i % 2 == 0 then
					sw:bar(a * cfn(0, 0.1, -front + 3.5), v3(TAU * front / n * 1.1, 0.06, 0.16), AMBER, 0.35)
				end
			end
		end
		for _, s in set do -- the world becomes a drawing in brass: only the houses' and lamps' outlines
			if s.lined and front > s.dist then
				local k = seg(front, s.dist, s.dist + 16)
				sw:edges(s.part.CFrame, s.part.Size * 1.003, mix(0.5, 0.13, out(k)), HOT:Lerp(rgb(236, 152, 54), k), 0)
			end
		end
		-- the clock of the world stays in the sky, stopped
		if t > 28.4 then
			local k = out(seg(t, 28.4, 30))
			worldClock(base + v3(12, 74, -120), 50 * k, 24.2 + math.floor((t - 28.4) / 1) * 0.012, 1, 0.35, 0)
			sw:glow(base + v3(12, 74, -160), 170, AMBER, 1 - 0.3 * k)
		end
		-- he: wakes up in front of the clock, turns round, walks out between the drops
		local turned = ease(seg(t, 29.2, T.walk + 0.1))
		local go = 5 * 2 * STEP
		local way = go * ease(seg(t, T.walk, T.drop + 0.1))
		local turns, bob = stride(way)
		local rootCF = cfn(base + v3(0.3, H + bob, 4.2 + way)) * ang(0, pi * turned, 0)
		local dropAt = base + v3(-1.75, 4.35, 4.2 + go + 1.5)
		if t < T.walk then
			local up = ease(seg(t, 28.2, 28.9)) * (1 - ease(seg(t, 29.2, 29.7)))
			turns = { RightShoulder = ang(rad(74 * up), 0, rad(-14 * up)), LeftShoulder = ang(rad(66 * up), 0, rad(14 * up)), Neck = rx(-16 * up) } -- looks at his hands
		elseif t > T.drop then
			local up = ease(seg(t, T.drop + 0.1, T.drop + 0.8)) * (1 - ease(seg(t, 34.1, 34.7)))
			turns = { RightShoulder = if up > 0 then reach(rootCF, 1, (rootCF * v3(1.5, -1.5, -0.1)):Lerp(dropAt - v3(0, 0.1, 0.1), up)) else CFrame.identity, Neck = ang(rad(mix(0, 8, up)), rad(-10 * up), 0) }
		else
			turns.Neck = ang(rad(8 * sin(t * 1.6)), rad(26 * sin(t * 2.4)), 0) -- looks around while walking
		end
		pose(rootCF, turns)
		-- one drop, big and near: he touches it, it rings
		local ringK = seg(t, T.drop + 0.85, T.drop + 1.9)
		if t > T.walk then
			sw:bar(cfn(dropAt), v3(0.27, 0.36, 0.27), rgb(178, 216, 255):Lerp(HOT, if ringK > 0 then 1 - ringK * 0.6 else 0), 0, false, Enum.PartType.Ball)
			if ringK > 0 then
				sw:glow(dropAt, 1.2 + ringK * 2.6, COLD, 0.35 + ringK * 0.65)
				for r = 0, 1 do
					local rr = out(ringK) * (1.7 - r * 0.6) + 0.2
					for j = 1, 28 do
						local a = cfn(dropAt) * ang(0, 0, j / 28 * TAU)
						sw:bar(a * cfn(0, rr, 0), v3(TAU * rr / 28 * 1.05, 0.035, 0.035), if r == 0 then HOT else COLD, ringK ^ 1.5)
					end
				end
			end
		end
		if t < 29.2 then -- high and wide: the wave runs through the rain
			local k = seg(t, T.frozen, 29.2)
			cut:shot(base + v3(mix(5, 3.5, k), mix(18, 14, k), mix(33, 29, k)), base + v3(-0.5, 4, -4), 56, 2, 0.35 * (1 - k) ^ 2)
		elseif t < T.drop then -- beside him, drops slide past the lens
			cut:shot(hero.Position + v3(-7.2, 0.4, 3.6), hero.Position + v3(0, 0.9, 0.2), 47, -1)
		elseif t < T.last then -- face and drop
			local k = seg(t, T.drop, T.last)
			cut:shot(dropAt + v3(mix(1.9, 1.5, k), mix(0.1, 0.25, k), mix(4, 3.5, k)), dropAt + v3(mix(0.95, 0.85, k), 0, -0.9), 46, -2)
		elseif t >= T.tick then -- close: nobody touches it, and the hand moves
			local k = seg(t, T.tick, LIFE)
			cut:shot(base + v3(mix(-2.6, -2.2, k), mix(4.1, 4.5, k), mix(5.6, 4.7, k)), base + v3(-0.7, 4.9, 0.6), 44, -3)
		else -- the big picture: small boy, silent town, the stopped clock above it all
			local k = ease(seg(t, T.last, T.tick + 0.6))
			cut:shot(base + v3(mix(-3, -4.5, k), mix(2.4, 3.4, k), mix(22, 25.5, k)), base + v3(2, mix(12, 15, k), -10), mix(64, 68, k), 0)
		end
	end

	------------------------------------------------------------------ the film
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local t = j.t
		if t < 3 then
			sw:warm(if q <= 1 then 4 else 8) -- the parts for the big moments are made during the quiet walk
		end
		cut:bars(ease(seg(t, 0, 0.7)))
		cut:cover(BLACK, 1 - ease(seg(t, 0, 0.6)))
		if t < T.hand then
			street(t)
		elseif t < T.wild then
			handScene(t)
		elseif t < T.shaft then
			wild(t)
			iris(1 - ease(seg(t, 10.55, 10.95)))
		elseif t < T.glass then
			shaft(t)
			iris(ease(seg(t, 11.02, 11.5)))
		elseif t < T.black then
			glass(t)
		elseif t < T.dial then
			cut:mood(NOTHING, "nothing")
			cut:cover(BLACK, 1)
			away()
		elseif t < T.burst then
			dial(t)
		elseif t < T.frozen then
			burst(t)
		else
			frozen(t)
		end
		if t > LIFE - 0.16 then
			cut:cover(BLACK, seg(t, LIFE - 0.16, LIFE - 0.02))
		end
		sw:flush()
		return false
	end)
end

return { kind = "burst", life = LIFE, build = build }
