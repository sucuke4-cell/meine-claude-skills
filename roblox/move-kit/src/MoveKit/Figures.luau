-- Figures: things that are put together from several shapes and move: a hand with fifteen joints, an arm, a tentacle, a serpent, a guard of stone.
local Num = require(script.Parent.Num)
local V3, A, R = Vector3.new, CFrame.Angles, math.rad
local Acting = require(script.Parent.Acting)
local Figures = {}

-- cf = wrist (fingers to -Z, back of the hand up). k = length of the palm. curl 0 open .. 1 fist, number or one per finger { thumb, index, middle, ring, little }.
function Figures.hand(e: any, cf: CFrame, k: number, curl: any, row: any, o: any?)
	local col, skin = o and o.color or row.color, Figures.solid(row)
	local tr = o and o.tr or row.tr
	local left = o and o.left and -1 or 1
	e:shape("palm", cf, V3(k * left, k, k), col, skin, tr)
	local FINGER = { { -0.34, 0.1, 9, 0.86 }, { -0.115, 0.13, 3, 1 }, { 0.115, 0.12, -3, 0.95 }, { 0.33, 0.07, -10, 0.76 } } -- side, up, spread, length
	for i, f in FINGER do
		local c = if type(curl) == "table" then curl[i + 1] else curl
		local len, thick = k * 0.44 * f[4], k * 0.44
		local j = cf * CFrame.new(f[1] * k * left, f[2] * k * 0.6, -0.9 * k) * A(0, R(f[3] * (1 - c) * left), 0)
		for n = 1, 3 do
			j = j * A(R(-(({ 74, 88, 62 })[n]) * c + (if n == 1 then 8 * (1 - c) else -6 * (1 - c))), 0, 0)
			local l = len * ({ 1, 0.72, 0.62 })[n]
			local w = thick * ({ 0.78, 0.68, 0.6 })[n] * (0.92 + 0.08 * f[4])
			e:shape(if n == 3 then "fingertip" else "finger", j, V3(w, w, if n == 3 then l * 1.35 else l), if n == 3 then col:Lerp(row.light, 0.1) else col, skin, tr)
			if n == 3 and o and o.claws then
				e:shape("claw", j * CFrame.new(0, 0, -l * 1.1), l * 0.9, row.dark, Enum.Material.SmoothPlastic, 0)
			end
			j = j * CFrame.new(0, 0, -l)
		end
	end
	local c = if type(curl) == "table" then curl[1] else curl
	local j = cf * CFrame.new(-0.4 * k * left, -0.06 * k, -0.24 * k) * A(R(-14 - 30 * c), R((52 - 40 * c) * left), R((-34 - 30 * c) * left)) -- the thumb closes against the fingers
	for n = 1, 2 do
		j = j * A(R(-34 * c), R(-(if n == 2 then 24 else 0) * c * left), 0)
		local l, w = k * (if n == 1 then 0.36 else 0.3), k * (if n == 1 then 0.42 else 0.36)
		e:shape(if n == 2 then "fingertip" else "finger", j, V3(w, w, if n == 2 then l * 1.4 else l), col, skin, tr)
		j = j * CFrame.new(0, 0, -l)
	end
end
-- The arm behind a hand, one piece, from the wrist to the elbow.
function Figures.arm(e: any, wrist: Vector3, elbow: Vector3, k: number, row: any, o: any?)
	local d = wrist - elbow
	local w = k * 2.3
	e:shape("forearm", Num.face(wrist, d, o and o.up), V3(w, w, d.Magnitude), (o and o.color or row.color):Lerp(row.dark, 0.1), Figures.solid(row), o and o.tr or row.tr)
end
-- Neon swallows every shadow: a body made of light gets smooth skin and shines through its lamp instead.
function Figures.solid(row: any): Enum.Material
	return if row.mat == Enum.Material.Neon then Enum.Material.SmoothPlastic else row.mat
end
-- One link of a chain between two points; every second one stands across.
function Figures.link(e: any, a: Vector3, b: Vector3, i: number, size: number, color: Color3, mat: any, tr: number?)
	e:shape("chainlink", Num.face((a + b) / 2, b - a) * A(math.pi / 2, 0, 0) * A(0, (i % 2) * math.pi / 2, 0), size, color, mat, tr)
end
-- Links along a line of points (from the root to the tip).
function Figures.tentacle(e: any, pts: { Vector3 }, thick: number, row: any, up: Vector3?)
	local n = #pts
	for i = 1, n - 1 do
		local d = pts[i + 1] - pts[i]
		local k = (i - 1) / (n - 1)
		local w = thick * (1 - 0.86 * k ^ 1.15)
		e:shape("sucker", Num.face(pts[i], d, up), V3(w, w, d.Magnitude * 1.02), row.color:Lerp(row.dark, 0.5 * (1 - k)):Lerp(row.light, 0.12 * (i % 2)), row.mat, row.tr)
	end
	e:shape("claw", Num.face(pts[n], pts[n] - pts[n - 1], up), thick * 0.7, row.dark, row.mat, row.tr)
end
-- A long body whose links follow the head on its own way. way(s) = place after s studs, head = studs the head has gone.
function Figures.serpent(e: any, way: (number) -> Vector3, head: number, links: number, thick: number, row: any, t: number, jaw: number, o: any?)
	local gap = thick * 0.92
	local at = function(s: number): Vector3
		return way(s)
	end
	local h, h2 = at(head), at(head - thick * 0.8)
	local cf = Num.face(h, h - h2)
	local glow = o and o.eyes or row.light
	local bank = o and o.bank or 0
	cf = cf * A(0, 0, bank)
	e:shape("eelhead", cf, thick * 1.05, row.color, row.mat, 0)
	e:shape("eeljaw", cf * CFrame.new(0, -0.12 * thick, -0.12 * thick) * A(R(-46 * jaw - 4), 0, 0), thick * 1.05, row.color:Lerp(row.light, 0.18), row.mat, 0)
	for _, s in { -1, 1 } do
		e:part("Ball", cf * CFrame.new(0.27 * s * thick, 0.26 * thick, -0.47 * thick), V3(0.17, 0.14, 0.17) * thick, glow, Enum.Material.Neon, 0)
		local beat = math.sin(t * 6 + s) * 16
		e:shape("finfan", cf * CFrame.new(0.36 * s * thick, 0.05 * thick, 0.75 * thick) * A(0, R(if s > 0 then -18 else 198), R(beat * s + 14 * s)), V3(1.7, 1.5, 1.35) * thick, row.light:Lerp(row.color, 0.35), Enum.Material.SmoothPlastic, 0.08)
		-- whiskers trail behind
		local pts = {}
		for i = 0, 6 do
			pts[i + 1] = (cf * CFrame.new((0.16 + 0.16 * i) * s * thick, (0.02 + 0.06 * math.sin(t * 8 - i)) * thick, (-1.05 + 0.42 * i) * thick)).Position
		end
		e:band("spark_streak", pts, function(k: number)
			return thick * 0.12 * (1.3 - k)
		end, row.light, function(k: number)
			return 0.1 + 0.5 * k
		end, { glow = 0.4, bright = 1.4 })
	end
	if jaw > 0.25 then
		e:part("Ball", cf * CFrame.new(0, -0.12 * thick, -0.35 * thick), V3(0.3, 0.26, 0.6) * thick, glow, Enum.Material.Neon, 0.15)
	end
	for i = 1, links do
		local s = head - 0.75 * thick - (i - 1) * gap
		if s < (o and o.born or -1e9) then
			break
		end
		local p, q = at(s), at(s - gap)
		local k = i / links
		local w = thick * (0.92 + 0.34 * math.sin(math.min(1, k * 2.2) * math.pi * 0.62)) * (1 - 0.9 * Num.part(k, 0.42, 1) ^ 1.3)
		if w > 0.12 then
			e:shape("eellink", Num.face(p, p - q) * A(0, 0, bank * (1 - k)), V3(w, w * (1 + 0.1 * (i % 2)), gap * 1.12), row.color:Lerp(row.dark, 0.18 + 0.4 * k):Lerp(row.light, 0.1 * (i % 3)), row.mat, 0)
		end
	end
	local s = head - 0.75 * thick - links * gap
	if s > (o and o.born or -1e9) then
		local p = at(s)
		local f = Num.face(p, p - at(s - gap))
		e:shape("finfan", f * A(0, R(-90), R(90)) * CFrame.new(-0.1, 0, 0), V3(1.9, 1.2, 1.5) * thick, row.light:Lerp(row.color, 0.4), Enum.Material.SmoothPlastic, 0.08)
	end
end

-- A guard: 1 = as tall as a player (5.4 studs). at = frame between the feet, looking to -Z. q = a pose of Acting (degrees).
function Figures.guard(e: any, at: CFrame, k: number, q: any, row: any, o: any?): CFrame
	local col, dark, tr = row.color, row.dark, o and o.tr or row.tr
	local function box(cf: CFrame, x: number, y: number, z: number, c: Color3, shape: string?)
		e:shape(shape or "stoneblock", cf, V3(x, y, z) * k, c, row.mat, tr)
	end
	local W = CFrame.new
	local new = q.full -- a whole-body pose: turns instead of angles, feet with their own places
	local hip = if new then at * W(q.pos.X * 2.25 * k, (2.55 + q.pos.Y * 2.25) * k, q.pos.Z * 2.25 * k) * q.hip else at * W(0, (2.55 + q.y) * k, 0) * A(R(-q.lean * 0.4), R(q.turn * 0.45), 0)
	box(hip, 1.5, 0.75, 1.0, dark)
	local chest = hip * W(0, 0.35 * k, 0) * (if new then q.waist else A(R(-q.lean * 0.6), R(q.turn * 0.55), 0))
	box(chest * W(0, 0.95 * k, 0), 2.35, 1.7, 1.35, col)
	box(chest * W(0, 0.2 * k, 0), 1.45, 0.6, 1.0, dark)
	local head = chest * W(0, 1.85 * k, -0.1 * k) * (if new then q.neck else A(R(q.nod + q.lean * 0.6), R(-q.turn * 0.85), 0))
	e:shape("mask", head * W(0, 0.5 * k, 0), 0.98 * k, col:Lerp(row.light, 0.2), row.mat, tr)
	local eye = o and o.eyes or row.light
	for _, s in { -1, 1 } do
		e:part("Block", head * W(0.21 * s * k, 0.6 * k, -0.4 * k) * A(0, 0, R(-14 * s)), V3(0.24, 0.085, 0.1) * k, eye, Enum.Material.Neon, 0)
	end
	if o and o.horns then
		for _, s in { -1, 1 } do
			local root = head * W(0.36 * s * k, 0.95 * k, 0)
			e:shape("horn", if s > 0 then root else root * A(0, math.pi, 0), 1.25 * k, dark:Lerp(row.light, 0.25), row.mat, tr)
		end
	end
	local hand = hip
	for side, s in { r = 1, l = -1 } do
		local a, l = q[side .. "a"], q[side .. "l"]
		local sh = chest * W(1.42 * s * k, 1.4 * k, 0) * (if new then a else A(R(a[1]), 0, R(a[2] * s)))
		box(sh * W(0, 0.05 * k, 0), 1.15, 1.0, 1.2, col:Lerp(row.light, 0.12)) -- shoulder
		box(sh * W(0, -0.75 * k, 0), 0.66, 1.15, 0.7, dark)
		local el = sh * W(0, -1.25 * k, 0) * A(if new then q[side .. "e"] else R(a[3]), 0, 0)
		box(el * W(0, -0.62 * k, 0), 0.92, 1.35, 0.95, col)
		box(el * W(0, -1.5 * k, 0), 0.85, 0.75, 0.9, col:Lerp(dark, 0.4)) -- fist
		if side == "r" then
			hand = el * W(0, -1.5 * k, 0)
		end
		local th, bend = hip * W(0.48 * s * k, -0.25 * k, 0), 0
		if new then
			local ankle = at:Inverse() * th -- where the hip joint is, then the way to the ankle, both seen from the hips
			local turn, b = Acting.leg(Vector3.zero, ankle.Rotation:Inverse() * (V3(0.48 * s, 0.12, 0) + q[side .. "f"] * 2.2 - ankle.Position / k), ankle.Rotation:Inverse() * (A(0, q[side .. "y"], 0) * V3(0, 0, -1)), 1.05, 1.13)
			th, bend = th * turn, b
		else
			th, bend = th * A(R(l[1] + q.lean * 0.35), 0, R(l[2] * s)), R(l[3])
		end
		box(th * W(0, -0.5 * k, 0), 0.8, 1.1, 0.85, dark)
		local kn = th * W(0, -1.05 * k, 0) * A(-bend, 0, 0)
		box(kn * W(0, -0.55 * k, 0), 0.85, 1.2, 0.95, col)
		box(kn * W(0, -1.15 * k, -0.18 * k), 0.95, 0.42, 1.35, col:Lerp(dark, 0.3))
	end
	if row.glow > 0.3 then -- fire inside: it shows between the ribs, in the waist and through cracks that jump from corner to corner
		e:part("Ball", chest * W(0, 0.02 * k, 0), V3(1.36, 0.62, 0.92) * k, row.light, Enum.Material.Neon, 0)
		for side = -1, 1, 2 do
			local z = 0.69 * side * k
			local way = { { -0.55, 1.62 }, { -0.2, 1.3 }, { -0.34, 1.02 }, { 0.1, 0.8 }, { 0.02, 0.5 } }
			for i = 1, 4 do
				local p, q2 = chest * V3(way[i][1] * side * k, way[i][2] * k, z), chest * V3(way[i + 1][1] * side * k, way[i + 1][2] * k, z)
				e:part("Block", Num.face((p + q2) / 2, q2 - p), V3(0.13 - 0.02 * i, 0.06, (q2 - p).Magnitude / k * 1.1) * k, row.light, Enum.Material.Neon, 0)
				if i == 2 or i == 3 then
					local tip = p + chest.RightVector * (0.46 * k * (if i == 2 then -side else side)) + chest.UpVector * 0.12 * k
					e:part("Block", Num.face((p + tip) / 2, tip - p), V3(0.07, 0.05, (tip - p).Magnitude / k) * k, row.light, Enum.Material.Neon, 0)
				end
			end
		end
	end
	return hand * A(R(-90), 0, 0) -- grip: a blade points along -Z of it
end
-- Steps of a run, k = phase in steps
function Figures.run(k: number): any
	local a, s = k * math.pi, math.sin
	return { weight = 1, lean = 20, turn = 12 * s(a), nod = -8, y = -0.12 + 0.16 * math.abs(math.cos(a)), ra = { -46 * s(a), 12, 74 }, la = { 46 * s(a), 12, 74 }, rl = { 50 * s(a) + 8, 4, 30 + 46 * math.max(0, math.cos(a)) }, ll = { -50 * s(a) + 8, 4, 30 + 46 * math.max(0, -math.cos(a)) } }
end
return Figures
