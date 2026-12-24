--!strict
-- Star Pull: a boy looks through the telescope, a hole of stars opens at the eyepiece and pulls the room and him in. 9.6 s cutscene.
--    0.0  LOOK     he bends to the eyepiece                                  close, lamp light
--    1.7  JUMP     the eyepiece lights up, he jumps back                     his face
--    2.6  OPEN     the hole grows, papers and books lift                     over his shoulder
--    3.9  PULL     his feet leave the floor                                  from the side
--    5.0  INSIDE   seen from inside the hole: his face comes closer
--    5.9  GONE     drawn out long and thin, swallowed; at 7.0 the hole snaps shut
--    7.3  SILENCE  papers sink, the gears run out, only his scarf is left
-- Needs the 3D models: ReplicatedStorage.VfxAssets.StarPull (one GLB, made by tools/film/star_eye/export_kit.js, see tools/ImportStarPull.luau).
-- Without them, or on phones, StarPullLite plays: the same story from plain parts.
-- The stars are 8 copies of one cloud of tiny glowing meshes that shrink and turn into the hole: about 60 000 stars for the price of 32 parts.
-- Every picture is a pure function of the time. No strobing: one soft flash.
local VfxKit = require(script.Parent.Parent.VfxKit)
local Lite = require(script.Parent.StarPullLite)
local Char, Runner, Quality, Swarm, Cutscene, Props = VfxKit.Char, VfxKit.Runner, VfxKit.Quality, VfxKit.Swarm, VfxKit.Cutscene, VfxKit.Props
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local LIFE = 9.6
local T = { jump = 1.7, open = 2.6, side = 3.9, inside = 5.0, out = 5.9, shut = 7.0, silence = 7.3 }

local v3, cfn, ang = Vector3.new, CFrame.new, CFrame.Angles
local sin, cos, pi, max, min = math.sin, math.cos, math.pi, math.max, math.min
local rgb = Color3.fromRGB
local TAU = pi * 2
local WHITE, ICE, GOLD, RED = rgb(255, 255, 255), rgb(127, 180, 255), rgb(255, 180, 90), rgb(190, 38, 34)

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
local function hash(i: number, k: number): number
	local x = sin(i * 127.1 + k * 311.7 + 1.3) * 43758.5453
	return x - math.floor(x)
end

-- the room (same numbers as in the film set)
local PIVOT, TILT = v3(0, 7.7, -1), 0.66
local AIM = v3(0, sin(TILT), -cos(TILT)) -- the telescope looks this way
local OUT = -AIM -- from the eyepiece towards him
local EYE = PIVOT + OUT * 5.05
local MOUTH = EYE + OUT * 0.25
local FACING = CFrame.fromMatrix(Vector3.zero, Vector3.xAxis, OUT:Cross(Vector3.xAxis), OUT) -- +Z = towards him
local AWAY = cfn(0, 60000, 0)

-- The scene by itself, so that a longer film can play parts of it (see StarEye): enter() after every cut to it, frame(t) every frame.
local function scene(job: Job, set: any, cut: any, sw: any)
	local W: CFrame = set.world
	local rich = Quality.allows(3)
	local boy = Props.figure(set)
	local function enter()
		set:show("Room")
		set:show("Tele")
	end
	for name, p in set.pieces do
		if name == "RoomLampGlow" then
			p.part.Material, p.part.Color, p.part.CastShadow = Enum.Material.Neon, rgb(255, 214, 150), false
		elseif string.sub(name, 1, 7) == "RoomLam" or string.sub(name, 1, 4) == "Pic_" then
			p.part.CastShadow = false
		end
	end

	------------------------------------------------------------------ light
	local function lamp(class: string): (Vector3, Vector3, Color3, number, number) -> ()
		local holder = Instance.new("Part")
		holder.Name = "Light"
		holder.Anchored, holder.CanCollide, holder.CanQuery, holder.CanTouch, holder.CastShadow = true, false, false, false, false
		holder.Size, holder.Transparency = Vector3.one * 0.1, 1
		local l = Instance.new(class :: any) :: any
		l.Shadows = true
		if class == "SpotLight" then
			l.Angle, l.Face = 34, Enum.NormalId.Front
		end
		l.Parent = holder
		holder.Parent = job.model
		return function(at: Vector3, to: Vector3, color: Color3, bright: number, range: number)
			holder.CFrame = W * CFrame.lookAt(at, to)
			l.Color, l.Brightness, l.Range, l.Enabled = color, bright, range, bright > 0.01
		end
	end
	local moon, desk, key, rim = lamp("SpotLight"), lamp("PointLight"), lamp("PointLight"), lamp("PointLight")

	------------------------------------------------------------------ the hole and its stars
	local head = Vector3.zero -- where his head is
	local lens = Vector3.zero -- where the camera is
	local function opened(t: number): number -- 0 closed .. 1 open
		return io(t, T.open, T.open + 1.3) * (1 - io(t, T.shut, T.shut + 0.22))
	end
	local function radius(t: number): number
		return (0.25 + 2.5 * io(t, T.open, T.open + 1.3) + 0.4 * seg(t, T.side, T.shut)) * (1 - io(t, T.shut, T.shut + 0.22))
	end
	local function mouth(t: number): Vector3
		return MOUTH + OUT * 0.3 * io(t, T.open, T.open + 1.3)
	end
	local LAYERS = if rich then 8 else 6
	local function cloud(name: string, n: number, color: Color3)
		local put, parts = set:copies({ name }, n, true)
		for _, p in parts do
			p.Color = color
		end
		return put
	end
	local small, warm = cloud("StarSmall", LAYERS, rgb(206, 224, 255)), cloud("StarWarm", LAYERS, rgb(255, 190, 104))
	local violet, streak = cloud("StarViolet", LAYERS, rgb(176, 130, 255)), cloud("StarStreak", LAYERS, rgb(168, 198, 255))
	local dust, dustWarm = cloud("StarSmall", 2, rgb(150, 178, 235)), cloud("StarWarm", 2, rgb(255, 206, 150))
	local function stars(t: number)
		local k = opened(t)
		local at = mouth(t)
		for i = 1, LAYERS do
			local u = ((i - 1) / LAYERS + t * 0.42) % 1
			local s = 3.3 * math.exp(-3.6 * u) * k
			local spin = 3.4 * u + i * 2.4 + t * 0.5
			local cf = cfn(at) * FACING * ang(0, 0, spin)
			local tr = 1 - min(seg(u, 0, 0.16), seg(1 - u, 0, 0.1)) * (1 - 0.97 * seg(u, 0.2, 0.56)) * seg(k, 0, 0.15)
			small(i, cf, s, tr)
			warm(i, cf * ang(0, 0, 1), s, tr)
			violet(i, cf * ang(0, 0, 2.1), s, tr)
			streak(i, cf, s, 1 - (1 - tr) * 0.6)
		end
		local calm = (if t < T.open then 0.45 else 0.22) * (1 - k) * (if t > T.shut then seg(t, T.shut, T.silence + 0.5) else 1)
		for i = 1, 4 do -- quiet dust in the moonlight
			(if i <= 2 then dust else dustWarm)((i - 1) % 2 + 1, cfn(-3 + sin(t * 0.21 + i) * 0.5, 4 + i + sin(t * 0.17 + i * 2) * 0.4, -7 + i) * ang(i, t * 0.05 + i, 0), 1.9 + 0.2 * i, 1 - calm)
		end
	end
	local function hole(t: number)
		local R = radius(t)
		local at = mouth(t)
		if t >= T.inside and t < T.out then -- the edge of the hole around the lens
			local f = cut.camera.CFrame * cfn(0, 0, -1)
			sw:flat(f * ang(0, 0, t * 1.4), 2.1, GOLD, 0.55, "ring_thin", 1.6)
			sw:flat(f * ang(0, 0, -t), 2.35, ICE, 0.45, "ring_thin", 1.8)
			sw:flat(f * cfn(0, 0, 0.05) * ang(0, 0, t * 0.8), 2.8, ICE, 0.65, "ring_thin", 1.6)
			return
		end
		if R > 0.02 and t > T.open - 0.9 then
			local on = seg(t, T.open - 0.9, T.open)
			local f = W * cfn(at) * FACING
			sw:bar(f * cfn(0, 0, -0.03) * ang(0, pi / 2, 0), v3(0.02, 0.76 * R, 0.76 * R) * on, rgb(0, 0, 0), 0, false, Enum.PartType.Cylinder)
			sw:flat(f * ang(0, 0, -1.5 * t), R * 2.15, WHITE, 1 - 0.8 * on, "hole_disc_a", 0.62)
			sw:flat(f * cfn(0, 0, 0.02) * ang(0, 0, 2 - 1.1 * t), R * 2.0, WHITE, 1 - 0.55 * on, "hole_disc_b", 0.5)
			sw:glow(W * at, R * 5.2, ICE, 1 - 0.16 * on, "glow_soft", -1.1 * R, 1) -- behind the black core, or it would lie half in front of it
			sw:glow(W * at, R * 2.2, GOLD, 1 - 0.08 * on, "glow_soft", -1.1 * R, 1)
			local k = opened(t)
			for i = 1, if rich then 20 else 12 do -- long bent lines of light
				local a, r = hash(i, 1) * TAU + t * 0.25, (3 + hash(i, 2) * 7) * k
				local d = (2.5 + hash(i, 3) * 6) * k
				local from = f * cfn(cos(a) * r, sin(a) * r, d) * CFrame.lookAt(Vector3.zero, v3(-sin(a), cos(a), -0.5)) * ang(0, pi / 2, 0)
				if (from.Position - W * lens).Magnitude < 5.5 then
					continue
				end
				local b = a + 1.7
				local to = f * cfn(cos(b) * 0.5 * R, sin(b) * 0.5 * R, 0.1) * CFrame.lookAt(Vector3.zero, v3(-sin(b), cos(b), -0.8)) * ang(0, pi / 2, 0)
				sw:lane(from, to, r * 0.5, r * 0.3, 0.006, 0.018, if i % 5 == 0 then GOLD else ICE, 0.6 + 0.3 * sin(t * 6 + i * 2), "", 1, 0, 0.8)
			end
		end
		if t > T.shut then -- snaps shut: one soft ring, one glint
			local s = t - T.shut
			sw:flat(W * cfn(EYE + OUT * 0.3) * FACING, 0.5 + 9 * out(seg(s, 0.12, 0.8)), ICE, 0.45 + 0.55 * seg(s, 0.12, 0.7), "ring_thin", 1.6)
			sw:glow(W * (EYE + OUT * 0.3), 2.8 * (1 - out(seg(s, 0.1, 0.6))) * seg(s, 0, 0.12), ICE, 0.35 + 0.65 * seg(s, 0.1, 0.7), "glow_soft", 0, 2)
			sw:glow(W * (EYE + OUT * 0.15), 0.5 + 0.1 * sin(t * 5), ICE, 0.5 + 0.5 * seg(t, 8.6, 9.5), "glint_star4", 0.2, 2)
		elseif t < T.open then -- a light wakes up in the eyepiece
			local g = io(t, 0.8, T.jump)
			sw:glow(W * (EYE + OUT * 0.06), 0.4 + 0.9 * g, if t < T.jump then ICE else GOLD, 1 - 0.5 * g, "glow_soft", 0.1, 1.5)
		end
	end

	------------------------------------------------------------------ light that falls through the slit, sky behind it
	local function air(t: number, clear: number?)
		local fall = v3(0, -30, 24).Unit
		local k = clear or (1 - 0.6 * opened(t))
		for i = 1, 5 do
			local b = 0.55 + i * 0.13
			local from = v3((i - 3) * 0.7, 9 + sin(b) * 15, -cos(b) * 15)
			local len = from.Y / -fall.Y
			local a = W * CFrame.lookAt(from, from + fall) * ang(0, pi / 2, 0)
			sw:lane(a, a * cfn(len, 0, 0), 0, 0, 3.4, 4.6, rgb(110, 150, 255), 1 - 0.075 * k * (0.8 + 0.2 * sin(t * 0.7 + i)), "glow_soft", len, 0, 1)
		end
		local sky = W * CFrame.lookAt(v3(0, 34, -40), v3(0, 9, 0))
		sw:flat(sky, 74, rgb(92, 78, 190), 0.25, "nebula", 1)
		sw:flat(sky * cfn(0, 0, -1) * ang(0, 0, 2), 60, rgb(50, 96, 210), 0.35, "nebula", 1)
		sw:flat(sky * cfn(0, 0, -2), 60, WHITE, 0.1, "star_field", 1.6)
	end

	------------------------------------------------------------------ gears
	local function gears(t: number)
		local a = 0.25 * t + 2.2 * max(0, t - T.open) ^ 1.6 * (if t < T.shut then 1 else 0)
		if t >= T.shut then -- run out
			local s = t - T.shut
			a = 0.25 * t + 2.2 * (T.shut - T.open) ^ 1.6 + 9 * (1 - math.exp(-1.6 * s)) / 1.6
		end
		for _, g in { { "RoomGearA", 1.75, 7.7, -1, 1 }, { "RoomGearB", 1.75, 5.56, -0.7, -44 / 16 }, { "RoomGearC", -1.7, 7.7, -1, -1.4 } } :: { { any } } do
			local c = v3(g[2], g[3], g[4])
			set:move(g[1], cfn(c) * ang(a * 0.35 * g[5], 0, 0) * cfn(-c))
		end
	end

	------------------------------------------------------------------ the two ends of his scarf hang down and follow the wind
	local function scarf(t: number, wind: Vector3, size: number, water: boolean?) -- water: also its picture below y = 0
		local body = boy.at.Torso
		local side, back = body:VectorToWorldSpace(Vector3.xAxis), body:VectorToWorldSpace(Vector3.zAxis)
		local strong = wind.Magnitude
		for k = 0, 1 do
			local n = 18
			local c = body * (v3(if k == 1 then 0.34 else 0.06, 2.05, 0.66) * size)
			local len = (if k == 1 then 2.5 else 3.1) / n * mix(0.45, 1, size)
			local lastQ = c
			for i = 0, n do
				local f = i / n
				local d = (v3(0, -1, 0) + wind + back * (0.5 * (1 - f) ^ 2 + (if strong < 0.01 then 0.04 else 0))).Unit
				local w = (0.05 + 0.24 * min(1, strong)) * f
				local a = t * (3 + 5 * min(1.6, strong)) - f * 7 + k * 1.7
				local nrm = d:Cross(side)
				nrm = if nrm.Magnitude > 0.05 then nrm.Unit else back
				local q = c + nrm * sin(a) * w * 1.6 + side * sin(a * 0.7 + 1) * w
				if i > 0 then
					sw:bar(W * CFrame.lookAt((q + lastQ) / 2, q, nrm), v3(0.54, 0.1, (q - lastQ).Magnitude * 1.3) * v3(mix(0.4, 1, size), 1, 1), if i >= n - 1 then rgb(226, 214, 186) else RED, 0, true)
					if water then
						local f0, f1 = v3(1, -1, 1) * q, v3(1, -1, 1) * lastQ
						sw:bar(W * CFrame.lookAt((f0 + f1) / 2, f0, v3(1, -1, 1) * nrm), v3(0.54, 0.1, (q - lastQ).Magnitude * 1.3), if i >= n - 1 then rgb(150, 142, 124) else rgb(126, 25, 23), 0, true)
					end
				end
				lastQ = q
				c += d * len
			end
		end
	end

	------------------------------------------------------------------ he
	local gone = false
	local size = 1
	local function him(t: number)
		gone = t >= T.shut
		size = 1
		local p: VfxKit.PropsPose = {}
		local wind = Vector3.zero
		if t < T.jump then
			local k = io(t, 0.1, 1.3)
			p = { pos = v3(0, 0, mix(4.5, 4.02, k)), hip = v3(-0.06 * k, 0, 0), head = v3(mix(0.1, 0.34, k), 0, 0), armR = v3(1.35 * k, 0, -0.25 * k), armL = v3(1.2 * k, 0, 0.2 * k), face = if t > 1 then "peek" else "calm" }
		elseif t < T.open then
			local k = out(seg(t, T.jump, T.jump + 0.45))
			p = {
				pos = v3(0, 0.35 * sin(pi * seg(t, T.jump, T.jump + 0.4)), mix(4.02, 5.3, k)), hip = v3(0.22 * k, 0, 0), head = v3(mix(0.3, -0.02, k), 0, 0),
				armR = v3(mix(1.3, 1.9, k), 0, 0.55 * k), armL = v3(mix(1.2, 1.7, k), 0, -0.55 * k), legR = v3(0.5 * k, 0, 0), legL = v3(-0.25 * k, 0, 0), drop = -0.1 * k, face = "shock",
			}
			wind = v3(0, 0.15, -0.9 * k)
		elseif t < T.side then
			local sl = io(t, T.open, T.side)
			p = {
				pos = v3(0, 0, 5.3), hip = v3(mix(0.22, 0.35, sl), 0, 0), armR = v3(2 + 0.1 * sin(t * 20), 0, 0.5), armL = v3(1.8 + 0.1 * sin(t * 23), 0, -0.5),
				legR = v3(mix(0.5, 0.3, sl), 0, 0), legL = v3(mix(-0.25, -0.4, sl), 0, 0), drop = -0.12, face = "shock",
			}
			wind = v3(0, 0.1, -1.4 * io(t, T.open, T.open + 1))
		else
			local lift = io(t, T.side, T.side + 1.05)
			local th = mix(-0.2, 1.42, lift)
			local near = 0.36 * io(t, T.inside - 0.1, T.out) + 0.64 * seg(t, T.out + 0.25, T.shut) ^ 2.2
			size = 1 - 0.93 * ease(seg(t, T.shut - 0.42, T.shut))
			local long = 1 + 0.6 * seg(t, T.out + 0.35, T.shut - 0.08)
			local at = v3(0, 4.7 + 0.2 * lift + 0.12 * sin(t * 9) * lift, mix(5.95, 5.6, lift)):Lerp(mouth(t), near)
			local wob = sin(t * 17) * 0.16
			local feet = at - v3(0, cos(th), -sin(th)) * 4.5 * size * long
			local inside = if t >= T.inside and t < T.out then 1 else 0
			p = {
				pos = v3(feet.X, max(feet.Y, 0.02), feet.Z), rot = v3(-th, 0, 0.22 * sin(t * 4) * seg(t, T.side + 0.3, T.side + 0.9)),
				armR = v3(mix(1.9, 0.75, lift) + wob, 0, 0.55):Lerp(v3(2.1 + wob, 0, 0.75), inside), armL = v3(2.5 - wob, 0, -0.3):Lerp(v3(1.9 - wob, 0, -0.8), inside), legR = v3(mix(0.3, -0.3, lift) + wob * 1.6, 0, 0.12), legL = v3(mix(-0.4, 0.25, lift) - wob * 1.6, 0, -0.12),
				head = v3(mix(0, 0.6, lift), -0.95 * seg(t, T.side + 0.1, T.side + 0.5), 0):Lerp(v3(1.12, 0.06 * sin(t * 6), 0), inside), size = size, stretch = long, face = "shock",
			}
			wind = v3(0, 0.1, -1.9)
		end
		if gone then
			p.pos = v3(0, 60000, 0)
		end
		boy:pose(p :: any)
		head = (boy.at.Head * cfn(0, 0.6 * size, 0)).Position

		if gone then
			local s = t - T.shut -- the scarf is all that stays: it sails down and lies still
			local fall = min(1, (s * 0.52) ^ 1.25)
			local live = 1 - fall
			local last: Vector3? = nil
			for n = 0, 48 do
				local i = n / 2
				local x = i * 0.17
				local sag = sin(i * 0.33 + 0.6)
				local q = v3(-1.3 + x * 0.72 + sin(s * 3) * 0.4 * live, mix(4.2 - sag * 0.6, 0.07 + 0.05 * (1 + sin(i * 0.8)), fall) + sin(i * 0.55 - s * 7) * 0.3 * live, 4.4 - 0.55 * x * live + sin(i * 0.42) * 0.5 * fall)
				if last then
					sw:bar(W * CFrame.lookAt((q + last) / 2, q), v3(0.54, 0.09, (q - last).Magnitude * 1.5), if n < 3 or n > 46 then rgb(226, 214, 186) else RED, 0, true)
				end
				last = q
			end
			return
		end
		if t >= T.inside and t < T.out then
			return -- they would cover the lens
		end
		scarf(t, wind, size)
	end

	------------------------------------------------------------------ papers and books that fly
	local PAPERS, BOOKS = if rich then 40 else 26, if rich then 18 else 12
	local paper = set:copies({ "Loose_Paper1", "Loose_Paper1", "Loose_Paper1", "Loose_Paper2" }, PAPERS)
	local book = set:copies({ "Loose_Book1", "Loose_Book2", "Loose_Book3", "Loose_Book4" }, BOOKS)
	local function things(t: number)
		local m = mouth(t)
		local function free(p: Vector3): boolean -- never between the lens and him, never in front of the lens
			if (p - lens).Magnitude < 4.6 then
				return false
			end
			if gone then
				return true
			end
			local d = head - lens
			local k = math.clamp((p - lens):Dot(d) / d:Dot(d), 0, 1)
			return (lens + d * k - p).Magnitude > 2.1
		end
		for i = 1, PAPERS + BOOKS do
			local isBook = i > PAPERS
			local start = T.open + 0.3 + hash(i, 5) * 2.9
			local dur = 1.1 + hash(i, 6) * 1.1
			local u = (t - start) / dur
			local a0, r0 = hash(i, 7) * TAU, 2.6 + hash(i, 8) * 4.6
			local home = v3(cos(a0) * r0, 0.05 + 0.02 * (i % 5), 5.6 + sin(a0) * r0 * 0.62)
			local flat = ang(-pi / 2, 0, 0) * ang(0, 0, i * 1.7)
			if isBook then
				flat = ang(0, i * 1.7, 0)
				home += v3(0, 0.08, 0)
			end
			local cf: CFrame? = nil
			local s = 1
			local stay = i % 4 == 0 -- these are too slow: they fall down again when the hole shuts
			local function flying(when: number): (CFrame, number)
				local at = (when - start) / dur
				local w = (1 - min(at, if stay then 0.42 else 1)) ^ 1.3
				local a = a0 + min(at, 1) * 5 + (if stay then max(0, when - start) * 1.1 else 0)
				local ring = 0.3 + 6 * w
				local p = m + OUT * (0.2 + 6 * w) + v3(cos(a) * ring, sin(a) * ring * 0.85, 0)
				p = home:Lerp(v3(p.X, max(0.4, p.Y), p.Z), ease(min(1, at / 0.35)))
				return cfn(p) * flat:Lerp(ang(when * (1 + hash(i, 9) * 3) + i, when * (0.6 + hash(i, 10) * 2) + i * 2, when * hash(i, 11)), min(1, at / 0.2)), min(1, 0.2 + w * 2)
			end
			if u < 0 then
				cf = cfn(home) * flat -- still lying on the floor
			elseif stay and t > T.shut then
				local q = t - T.shut
				local from, size0 = flying(T.shut)
				local down = min(1, (q * (if isBook then 1.25 else 0.6 + 0.15 * hash(i, 13))) ^ (if isBook then 2 else 1.1))
				local drift = v3(sin(q * 3 + i) - sin(i), 0, cos(q * 2.6 + i) - cos(i)) * 0.4 * (1 - down)
				local p = from.Position
				cf = cfn(p:Lerp(v3(p.X * 1.15, home.Y, p.Z), down) + (if isBook then Vector3.zero else drift)) * from.Rotation:Lerp(flat, ease(down))
				s = mix(size0, 1, down)
			elseif u <= 1 or stay then
				cf, s = flying(t)
			end
			if cf and not free(cf.Position) then
				cf = nil
			end
			if isBook then
				book(i - PAPERS, cf, s)
			else
				paper(i, cf, s)
			end
		end
	end

	------------------------------------------------------------------ light, colours, camera
	local function world(t: number)
		local k = opened(t)
		local after = seg(t, T.shut, T.silence)
		cut:mood({ void = rgb(2, 3, 9), ambient = rgb(15, 18, 34):Lerp(rgb(8, 11, 25), k), brightness = 0, clock = 0, exposure = 0, specular = 0.7 }, "room")
		moon(v3(0, 30, -24), Vector3.zero, rgb(150, 184, 255), mix(2.6, 1.1, k), 60)
		desk(v3(-8.6, 4.4, 5.8), v3(-8.6, 0, 5.8), rgb(255, 168, 88), mix(1.7, 0.5, k) * mix(1, 0.4, after), 20)
		local m = mouth(t)
		if t < T.jump then
			key(v3(3.4, 6, 1.4), EYE, rgb(188, 210, 255), 0.6, 16)
			rim(v3(-2.5, 6, 5.5), EYE, rgb(255, 176, 96), 1.5, 14)
		elseif t < T.open then
			key(EYE + v3(0.2, 0.1, 0.25), v3(0, 5, 6), rgb(255, 208, 138), mix(0.4, 1.25, seg(t, T.jump, T.jump + 0.6)), 13)
			rim(v3(-3, 6, 7), v3(0, 4, 5), rgb(111, 160, 255), 0.9, 15)
		elseif t < T.shut then
			local inside = t >= T.inside and t < T.out
			key(m + OUT * (if inside then 0.5 else 1.3), v3(0, 4, 6), if inside then rgb(170, 204, 255) else ICE, (if inside then 1.0 else 1.5) * k, 19)
			if t < T.side then
				rim(m + v3(0, 1.2, 1), v3(0, 4, 6), GOLD, 1.3 * k, 13)
			else
				rim(if inside then v3(2.5, 6, 4) else v3(6, 6.5, 6.5), v3(0, 4, 5), rgb(255, 210, 160), if inside then 0.6 else 1.15, 13)
			end
		else
			key(EYE + OUT * 1.5, v3(0, 0, 5), ICE, mix(2, 0.5, seg(t, T.shut, T.silence + 0.4)), 24)
			rim(v3(3, 5, 7.5), v3(0, 0, 5), rgb(150, 180, 255), 0.7, 13)
		end
		cut:grade({ bloom = 0.9, threshold = 1.1, contrast = 0.12, saturation = 0.08, focus = (lens - (if gone then v3(0, 1, 4.4) else head)).Magnitude, blur = if t < T.open then 0.35 else 0.12 })
	end
	local function camera(t: number)
		local function shot(p: Vector3, at: Vector3, fov: number, roll: number?, shake: number?)
			lens = p
			cut:shot(W * p, W * at, fov, roll, shake)
		end
		if t < T.jump then
			local k = io(t, 0, 1.4)
			shot(v3(mix(4.4, 3.1, k), mix(4.9, 5.15, k), mix(1.3, 1.6, k)), v3(0, 4.75, 3.35), mix(40, 34, k))
		elseif t < T.open then
			local k = out(seg(t, T.jump, T.jump + 0.6))
			shot(v3(mix(2.3, 1.9, k), 5.1, mix(1.6, 2, k)), v3(0.05, mix(4.75, 4.6, k), 5), mix(38, 44, k), 0, 0.03)
		elseif t < T.side then
			local q = seg(t, T.open, T.side)
			shot(v3(mix(-2.9, -2.4, q), mix(5.9, 5.6, q), mix(9.5, 8.9, q)), v3(0.2, 4.7, 3), 50, -2 * q, 0.05 * q)
		elseif t < T.inside then
			local g = seg(t, T.side, T.shut)
			shot(v3(mix(8.8, 7.6, g), mix(3.7, 4.4, g), mix(8.4, 6.6, g)), v3(0, 4.5, mix(5.6, 4, g)), mix(54, 48, g), 2 + 3 * g, 0.06)
		elseif t < T.out then
			local k = seg(t, T.inside, T.out)
			shot(mouth(t) - OUT * 0.25 + v3(0, 0.25, 0), v3(0, 4.75, 6):Lerp(head, 0.75), mix(74, 70, k), mix(-6, 7, k), 0.03)
		elseif t < T.silence then
			local g = seg(t, T.side, T.shut)
			shot(v3(mix(8.8, 7.6, g), mix(3.7, 4.4, g), mix(8.4, 6.6, g)), v3(0, 4.5, mix(5.6, 4, g)), mix(54, 48, g), (2 + 3 * g) * (1 - seg(t, T.shut, T.silence)), 0.09 * (1 - seg(t, T.shut, T.silence)))
		else
			local k = ease(seg(t, T.silence, LIFE))
			shot(v3(mix(3.8, 3, k), mix(2.9, 3.1, k), mix(12.2, 11.2, k)), v3(0, mix(2.9, 1.45, k), 2.8), 50)
		end
	end

	------------------------------------------------------------------ one frame
	local hiding = false
	local function frame(t: number)
		cut:bars(1)
		him(t)
		camera(t)
		world(t)
		gears(t)
		stars(t)
		hole(t)
		air(t)
		things(t)
		local hide = t >= T.inside and t < T.out -- the lens is where the eyepiece is
		if hide ~= hiding then
			hiding = hide
			if hide then
				set:move("Tele", AWAY)
			else
				set:show("Tele")
			end
		end
	end
	return { enter = enter, frame = frame, boy = boy, scarf = scarf, gears = gears, stars = stars, air = air, moon = moon, desk = desk, key = key, rim = rim }
end

local function build(job: Job, ctx: Ctx, kit: any)
	local asset = Props.find("StarPull")
	local place = cfn(Char.feet(if ctx.cf then ctx.cf else CFrame.identity, ctx.character).Position + v3(0, 5000, 0)) -- the observatory: far above the map
	local set = if asset and Quality.allows(2) then Props.open(asset, job.model, place) else nil
	if not set then
		Lite.build(job, ctx, kit)
		return
	end
	local cut = Cutscene.begin(job, ctx.character)
	local sw = Swarm.new(job.model, 200)
	job.data.cut, job.data.swarm, job.data.set = cut, sw, set
	local film = scene(job, set, cut, sw)
	film.enter()
	Runner.every(job, function(j: Job, _dt: number): boolean?
		film.frame(j.t)
		sw:flush()
		cut:cover(rgb(0, 0, 0), max(1 - seg(j.t, 0, 0.4), seg(j.t, LIFE - 0.5, LIFE - 0.05)))
		return false
	end)
end

return { kind = "burst", life = LIFE, build = build, scene = scene }
