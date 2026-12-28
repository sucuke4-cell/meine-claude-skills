-- Tide: the night sky as water. Dark bodies with a glowing edge and stars in them, drawn with real shapes, no pictures needed.
-- Everything is calculated from the time that is handed over, so it works in moves, auras and cutscenes alike. e = the easel.
local Num = require(script.Parent.Num)
local Ground = require(script.Parent.Ground)
local Doll = require(script.Parent.Doll)
local Tide = {}
local V3, CF, A, R, C = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local NEON = Enum.Material.Neon
local WHITE = Color3.new(1, 1, 1)
-- one family of colours: deep night, violet lines, a cold edge, a few golden suns
local COLOR = { night = C(46, 30, 146), line = C(88, 78, 255), edge = C(124, 222, 255), edge2 = C(196, 120, 255), sun = C(255, 208, 138), star = C(240, 248, 255) }
Tide.colors = COLOR

-- One wave. age 0..1 = its whole life (rises, curls over, tears off), size = its height in studs, kind = "a" | "b". cf: base, curls to +X, hollow to +Z.
function Tide.lick(e: any, cf: CFrame, age: number, size: any, kind: string, edge: Color3?, o: any?)
	if age < 0 or age >= 1 then return end
	local n = "tide_" .. kind .. (1 + math.floor(age * 7.999))
	local s = if type(size) == "number" then V3(size, size, size) else size
	-- the drawn moments jump, the size runs smoothly in between
	local soft = 1 + 0.05 * ((age * 8) % 1)
	s = V3(s.X, s.Y * soft, s.Z)
	local tr = o and o.tr or 0
	e:shape(n, cf, s, o and o.night or COLOR.night, NEON, tr)
	e:shape(n .. "_rim", cf, s, edge or COLOR.edge, NEON, tr)
	if s.Y > 1.1 and not (o and o.plain) then e:shape(n .. "_vein", cf, s, o and o.line or COLOR.line, NEON, tr) end
end

-- The aura: waves that rise round somebody and turn with him in the middle. at = floor under him (CFrame), t = seconds since it began.
-- o = { power = 0..1.5, tall = 6, r = 1.7, n = 9, turn = 1.6 (radians/s), seed, view = direction to whoever looks (waves there stay low), drag = way it is blown }
function Tide.flames(e: any, at: CFrame, t: number, o: any)
	local power = o.power or 1
	if power <= 0.02 then return end
	local n, tall, r, turn, seed = o.n or 9, o.tall or 6, o.r or 1.7, o.turn or 1.6, o.seed or 1
	local view = o.view and Num.flat(o.view)
	local drag = o.drag or Vector3.zero
	for ring = 1, 2 do -- 1 = high ones close to him, 2 = low ones that lick outwards
		for i = 1, n do
			local id = i + ring * 50
			local T = (if ring == 1 then 0.92 else 0.66) * (0.8 + 0.45 * Num.hash(id, seed))
			local x = t / T + Num.hash(id, seed + 3)
			local round, age = math.floor(x), x % 1
			if (round - Num.hash(id, seed + 3)) * T > -T and x * T - Num.hash(id, seed + 3) * T >= 0 then
				local h1, h2, h3 = Num.hash(id, round), Num.hash(id + 7, round), Num.hash(id + 13, round)
				local a = (i - 1 + 0.55 * (h1 - 0.5)) / n * 6.283 + (if ring == 1 then 0 else 0.35) - turn * t * (if ring == 1 then 1 else 0.7) - age * 0.7
				local dir = V3(-math.sin(a), 0, -math.cos(a))
				local to = if view then dir:Dot(view) else -1 -- 1 = between him and whoever looks
				local low, side = math.clamp((to + 0.45) / 0.75, 0, 1), if view then 1 - math.abs(to) else 0
				local big = tall * power * (if ring == 1 then 0.66 + 0.5 * h2 ^ 2 else 0.3 + 0.2 * h2) * (1 - (if ring == 1 then 0.8 else 0.6) * low) * (if view and ring == 1 then 1 + 0.35 * math.clamp(-to, 0, 1) - 0.28 * side else 1)
				local rr = (if ring == 1 then r * (0.82 + 0.3 * h3) else r * (1.25 + 0.35 * h3)) * (0.75 + 0.25 * power) * (1 + 0.18 * age) * (1 + 0.85 * side)
				local lift = (if ring == 1 then 0.9 else 0.35) * tall * 0.2 * age * age
				local out = if ring == 1 then -4 + 14 * h3 - 10 * age else 26 + 12 * h1
				local cf = at * CF(dir * rr + V3(0, lift - 0.12, 0) + drag * (0.35 * age * age)) * A(0, a, 0) * A(R(-out - 16 * side), 0, 0)
				if drag.Magnitude > 0.1 then -- blown over by the wind of the run
					local d = at:VectorToWorldSpace(drag)
					cf = CF(cf.Position) * CFrame.fromAxisAngle(V3(d.Z, 0, -d.X).Unit, math.min(1.15, drag.Magnitude * 0.16)) * cf.Rotation
				end
				Tide.lick(e, cf, age, V3(big * (0.9 + 0.35 * h1), big, big), if h2 > 0.5 then "a" else "b", if h3 > 0.62 then COLOR.edge2 else COLOR.edge)
			end
		end
	end
end

-- A ring of breaking waves that runs outwards over the floor. k = 0..1 of its life.
function Tide.breaker(e: any, at: Vector3, k: number, r: number, high: number, n: number, seed: number?, view: Vector3?)
	if k <= 0 or k >= 1 then return end
	local far = r * Num.out(k, 2.2)
	for i = 1, n do
		local h, g = Num.hash(i, seed or 1), Num.hash(i, (seed or 1) + 4)
		local a = (i + 0.4 * (h - 0.5)) / n * 6.283 + k * 0.5
		local age = math.clamp(k * 0.92 + 0.12 * (g - 0.5), 0, 0.999)
		local big = high * (0.65 + 0.6 * h) * math.min(1, k * 7) * (1 - 0.35 * k)
		if view then big *= 1 - 0.55 * math.clamp((V3(-math.sin(a), 0, -math.cos(a)):Dot(view) - 0.35) * 2.2, 0, 1) end -- lower towards whoever looks
		-- turned so that it curls over to the outside
		Tide.lick(e, CF(at) * A(0, a, 0) * CF(0, -0.15, -far * (0.92 + 0.16 * g)) * A(0, R(90), 0) * A(0, R(-24 + 48 * g), R(-10 - 24 * k)), age, V3(big * 1.15, big, big * 2.6), if g > 0.5 then "a" else "b", if h > 0.7 then COLOR.edge2 else COLOR.edge)
	end
end

function Tide.pillar(e: any, at: CFrame, wide: number, tall: number, turn: number, tr: number?, edge: Color3?)
	local cf, s = at * A(0, turn, 0), V3(wide, tall / 4, wide)
	e:shape("tide_pillar", cf, s, COLOR.night, NEON, tr)
	e:shape("tide_pillar_rim", cf, s, edge or COLOR.edge, NEON, tr)
	e:shape("tide_pillar_vein", cf, s, COLOR.line, NEON, tr)
end
-- A blade of tide round a stick: from `a` (the grip) towards `dir`, long studs. k = 0..1 how far it has grown.
function Tide.blade(e: any, a: Vector3, dir: Vector3, long: number, wide: number, turn: number, k: number)
	if k <= 0.02 then return end
	local y = dir.Unit
	local x = y:Cross(if math.abs(y.Y) < 0.9 then Vector3.yAxis else Vector3.xAxis).Unit
	local cf = CFrame.fromMatrix(a, x, y, x:Cross(y))
	Tide.pillar(e, cf, wide * 0.62 * k, long * 0.8 * k, turn, 0)
	local f = math.floor(math.abs(turn) * 1.7) % 3 -- the edge is a wave that never stands still
	Tide.lick(e, cf * A(0, R(90), 0) * CF(-0.12 * wide, 0, 0), 0.4 + 0.115 * f, V3(wide * 3.2, long * k, wide * 3.2), "b")
	e:band("glow_soft", { a - y * long * 0.15, a + y * (long * 1.15 * k) }, wide * 3.6, C(110, 130, 255), 0.3, { glow = 1 })
end
-- The cut: 2 x size wide in X, its edge flies to -Z.
function Tide.slash(e: any, cf: CFrame, size: any, tr: number?)
	e:shape("tide_slash", cf, size, COLOR.night, NEON, tr)
	e:shape("tide_slash_rim", cf, size, COLOR.edge, NEON, tr)
	e:shape("tide_slash_vein", cf, size, C(226, 246, 255), NEON, tr)
end
-- A galaxy, 2 x size wide, flat in the X/Z plane of cf. k = how far it has opened.
function Tide.galaxy(e: any, cf: CFrame, size: number, spin: number, k: number?, o: any?)
	k = k or 1
	if k <= 0.02 then return end
	local s = size * Num.over(k, 0.08)
	local flat = o and o.flat or 1
	local q = cf * A(0, spin - 2.4 * (1 - k), 0)
	e:shape("galaxy", q, V3(s, s * flat, s), C(66, 34, 168), NEON, o and o.tr)
	e:shape("galaxy_rim", q, V3(s, s * flat, s), COLOR.edge2, NEON, o and o.tr)
	e:shape("galaxy_stars", cf * A(0, spin * 1.06 - 2.6 * (1 - k), 0), V3(s, s * flat, s) * 1.02, COLOR.star, NEON)
	e:shape("galaxy_suns", cf * A(0, spin * 0.94 - 2.2 * (1 - k), 0), V3(s, s * flat, s) * 1.02, COLOR.sun, NEON)
	if not (o and o.dim) then
		e:flat("glow_soft", cf, s * 3.1, C(112, 70, 255), 0.62, { glow = 1 })
		e:flat("glow_soft", cf, s * 0.85, C(255, 226, 190), 0.25, { glow = 1, bright = 1.6 })
	end
end
-- Stars that circle somebody in two shells. at = floor.
function Tide.shell(e: any, at: CFrame, t: number, wide: number, tall: number, k: number, far: number?)
	if k <= 0.02 then return end
	wide *= far or 1
	e:shape("star_shell1", at * A(0, -t * 1.1, 0) * CF(0, 0.2 * math.sin(t), 0), V3(wide, tall, wide) * k, COLOR.star, NEON, 0.05)
	e:shape("star_shell1", at * A(0, t * 0.7 + 2, 0), V3(wide * 1.45, tall * 0.8, wide * 1.45) * k * (far or 1), COLOR.edge, NEON, 0.2)
	if far and far > 1 then return end -- close to the camera: no big golden stars before the face
	e:shape("star_shell2", at * A(0, -t * 1.7, 0), V3(wide * 1.15, tall * 0.9, wide * 1.15) * k, COLOR.sun, NEON, 0)
end
-- Night water on the floor: a dark round pool with the galaxy in it and small waves at its edge.
function Tide.pool(e: any, spot: any, r: number, t: number, k: number, o: any?)
	if k <= 0.02 then return end
	local rr = r * k
	e:flat("disc_solid", Ground.frame(spot, Vector3.zAxis, 0.1), rr * 2, C(7, 6, 26), 0.04, { glow = 0, z = 0.05 })
	e:flat("glow_soft", Ground.frame(spot, Vector3.zAxis, 0.08), rr * 3.0, C(70, 60, 220), 0.86, { glow = 1, z = 0.15 })
	Tide.galaxy(e, Ground.frame(spot, Vector3.zAxis, 0.3), rr * 0.92, -t * 0.5, 1, { flat = 0.3, dim = true })
	if o and o.bare then return end
	local n = math.floor(9 + r * 1.6)
	for i = 1, n do
		local T = 0.8 + 0.5 * Num.hash(i, 5)
		local x = t / T + Num.hash(i, 9)
		local a = (i + 0.5 * Num.hash(i, math.floor(x))) / n * 6.283 + t * 0.12
		local big = 0.7 + 0.7 * Num.hash(i + 3, math.floor(x))
		Tide.lick(e, CF(spot.p) * A(0, a, 0) * CF(0, -0.08, -rr) * A(0, R(90), R(-20)), x % 1, V3(big, big, big * 2.2) * (0.6 + 0.4 * k), if i % 2 == 0 then "a" else "b", if i % 3 == 0 then COLOR.edge2 else COLOR.edge)
	end
end
-- The figure itself: a glowing outline round every piece of clothing, eyes that burn. k = 0..1
function Tide.figure(e: any, model: any, k: number, edge: Color3?)
	if k <= 0.02 then return end
	Doll.tint(model, C(34, 28, 86), 0.3 * k)
	local color = (edge or COLOR.edge):Lerp(WHITE, 0.12)
	for _, p in Doll.pieces(model) do
		if p.name ~= "d_buckle" and p.name ~= "d_belt" and p.name ~= "d_sole" and p.name ~= "d_brow" and p.name ~= "d_smile" and p.name ~= "d_grin" then
			local cf = p.at
			local full = p.part.Size
			e:rim(p.name, cf, full, color, 1 - math.min(1, k * 1.4))
		end
	end
	local head = model:FindFirstChild("Head")
	for x = -1, 1, 2 do
		local at = head.CFrame * CF(0.255 * x, 0.045, -0.64) * A(0, 0, R(16 * x))
		e:part("Ball", at, V3(0.27, 0.15, 0.06), C(226, 250, 255), NEON, 1 - k)
		e:flat("glow_soft", at * CF(0, 0, -0.05) * A(R(90), 0, 0), 1.0, COLOR.edge, 1 - 0.42 * k, { glow = 1, z = 0.3 })
	end
end

-- Rain that obeys. center = where the camera is, fallen = studs it has fallen so far (may run backwards), speed = studs/s now, k = how much of it is there.
function Tide.rain(e: any, center: Vector3, fallen: number, speed: number, k: number, color: Color3?, shift: Vector3?)
	if k <= 0.03 then return end
	local line = math.clamp((math.abs(speed) - 6) / 34, 0, 1)
	local gx, gz = math.floor(center.X / 24), math.floor(center.Z / 24)
	for x = -1, 1 do
		for z = -1, 1 do
			for y = -1, 1 do
				local at = V3((gx + x + 0.5) * 24, y * 24 - fallen % 24, (gz + z + 0.5) * 24) + (shift or Vector3.zero)
				local cf = CF(at) * A(0, math.pi * ((gx + x + gz + z) % 2), 0)
				if line > 0.02 then e:shape("rain_streaks", cf, 1, color or C(150, 176, 226), NEON, 1 - 0.5 * line * k) end
				if line < 0.98 then e:shape("rain_drops", cf, 1, color or C(186, 224, 255), NEON, 1 - 0.95 * (1 - line) * k) end
			end
		end
	end
end
return Tide
