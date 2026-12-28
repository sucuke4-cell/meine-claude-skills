-- Pen: the strokes that many pieces share (flash, ring, cracks, stones that land, plates of the floor, earth, smoke, fire, sparks, lightning ...).
-- A pen belongs to one cue of one move. `at` = seconds after the cue began, positions in the world, sizes in studs as you see them.
local Ground = require(script.Parent.Ground)
local Num = require(script.Parent.Num)
local Stuff = require(script.Parent.Stuff)
local V3 = Vector3.new
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new(0, 0, 0)
local G = 90 -- gravity of thrown things, studs/s^2: a little stronger than earth's, so that they feel heavy

local function ns(...: any): NumberSequence
	local keys = {}
	for i, k in { ... } do
		keys[i] = NumberSequenceKeypoint.new(k[1], math.clamp(k[2], 0, 400), k[3] or 0)
	end
	return NumberSequence.new(keys)
end
local function cs(...: any): ColorSequence
	local keys = {}
	for i, k in { ... } do
		keys[i] = ColorSequenceKeypoint.new(k[1], k[2])
	end
	return ColorSequence.new(keys)
end
local Easel = require(script.Parent.Easel)
local Pen = { ns = ns, cs = cs, G = G }
Pen.__index = Pen
export type Pen = any
function Pen.new(e: any, key: string, seed: number)
	return setmetatable({ e = e, key = key, t = 0, t0 = 0, seed = seed }, Pen)
end

function Pen.burst(p: Pen, name: string, at: number, n: number, cf: CFrame, size: Vector3?, props: () -> any)
	local key = p.key .. name
	if p.t >= at and not p.e.fired[key] then
		p.e:burst(key, p.t0 + at, n, cf, size, props())
	end
end
function Pen.stream(p: Pen, name: string, rate: number, cf: CFrame, size: Vector3?, props: () -> any)
	local key = p.key .. name
	p.e:stream(key, rate, cf, size, if p.e.dust[key] then nil else props())
end
function Pen.lamp(p: Pen, at: number, pos: Vector3, color: Color3, bright: number, range: number, life: number)
	local k = (p.t - at) / life
	if k >= 0 and k < 1 then
		-- never lower than nine studs over the floor: near the ground a lamp burns a hard white disc
		p.e:lamp(pos + V3(0, 9, 0), color:Lerp(BLACK, k * 0.35), bright * (1 - k) ^ 1.6, range)
	end
end

-- ---- the first tenth of a second
function Pen.flash(p: Pen, name: string, at: number, pos: Vector3, size: number, color: Color3)
	p:burst(name .. "star", at, 1, CFrame.new(pos), nil, function()
		return { Texture = "star_impact", Color = cs({ 0, WHITE }, { 1, color:Lerp(WHITE, 0.6) }), Size = ns({ 0, size * 0.32 }, { 0.4, size * 0.6 }, { 1, size * 0.42 }), Transparency = ns({ 0, 0 }, { 0.6, 0.05 }, { 1, 1 }), Lifetime = NumberRange.new(0.1), Speed = NumberRange.new(0), Rotation = NumberRange.new(0, 360), LightEmission = 1, Brightness = 2.6, ZOffset = size * 0.5 }
	end)
	p:burst(name .. "glow", at, 1, CFrame.new(pos + V3(0, size * 0.18, 0)), nil, function()
		return { Texture = "glow_soft", Color = ColorSequence.new(color), Size = ns({ 0, size * 0.95 }, { 1, size * 0.7 }), Transparency = ns({ 0, 0.55 }, { 1, 1 }), Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), LightEmission = 1, Brightness = 1.2, ZOffset = size * 0.4 }
	end)
end
-- Hard thin wave over the floor, white first, then the colour, with a dark twin below that one sees by day.
function Pen.ring(p: Pen, at: number, spot: any, r: number, color: Color3, life: number?, from: number?)
	local L = life or 0.45
	local k = (p.t - at) / L
	if k < 0 or k >= 1 then
		return
	end
	local size = 2 * Num.mix((from or 0.12) * r, r, Num.out(k, 2.6))
	local turn = CFrame.Angles(0, p.seed % 6, 0)
	local cf = Ground.frame(spot, Vector3.zAxis, 0.14) * turn
	p.e:flat("ring_wave", Ground.frame(spot, Vector3.zAxis, 0.08) * turn, size * 0.98, BLACK, 0.45 + 0.55 * k, { glow = 0, z = 0.2 })
	p.e:flat("ring_wave", cf, size, WHITE:Lerp(color, Num.soft(k * 2.2)), k ^ 1.8, { glow = 0.75, bright = 2.2 - k, z = 0.3 })
	p.e:flat("ring_wave", cf * CFrame.Angles(0, 1.3, 0), size * 0.72, color, 0.35 + 0.65 * k, { glow = 0.8, bright = 1.4, z = 0.25 })
end
-- Cracks that glow and cool: white, colour, dark, gone. The dark one stays longest.
function Pen.cracks(p: Pen, at: number, spot: any, r: number, color: Color3?, stay: number?)
	local t, S = p.t - at, stay or 2.4
	if t < 0 or t > S then
		return
	end
	local grow = Num.out(t / 0.16, 2)
	local cf = Ground.frame(spot, Vector3.zAxis, 0.1) * CFrame.Angles(0, (p.seed * 1.7 + at) % 6.28, 0)
	local away = Num.soft(Num.part(t, S * 0.5, S))
	p.e:flat("crack_floor", cf, 2 * r * (0.35 + 0.65 * grow), Color3.fromRGB(34, 25, 22), 0.28 + 0.72 * away, { glow = 0, z = 0.22 }) -- burnt earth, not a black hole: the picture has a solid middle
	if color then
		local cool = Num.part(t, 0.05, S * 0.75)
		p.e:flat("crack_floor", cf + V3(0, 0.05, 0), 2 * r * (0.34 + 0.63 * grow), WHITE:Lerp(color, Num.soft(cool * 3)):Lerp(BLACK, cool ^ 2 * 0.6), cool ^ 1.5, { glow = 0.9, bright = 2.6 * (1 - cool) + 0.5, z = 0.35 })
	end
end
-- Real pieces that fly in a calculated arc, land, roll a little, lie there and sink. n pieces, thrown up to r studs away and up to `high`.
function Pen.stones(p: Pen, name: string, at: number, spot: any, n: number, r: number, high: number, big: number, row: any, o: any?)
	local t = p.t - at
	local stay = o and o.stay or 1.6
	if t < 0 or t > 2.2 + stay + 0.8 then
		return
	end
	for i = 1, n do
		local h1, h2, h3 = Num.hash(i, p.seed), Num.hash(i, p.seed + 3), Num.hash(i, p.seed + 7)
		local a = if o and o.dir then o.dir + (h1 - 0.5) * (o.wide or 1.4) else Num.ring(i, n, p.seed, 0.9)
		local far = r * (0.3 + 0.7 * h2 ^ 0.6)
		local top = high * (0.35 + 0.65 * h3)
		local T = 2 * math.sqrt(2 * top / G)
		local size = big * (0.22 + 0.78 * h1 ^ 2.3)
		local kind = row.bit[1 + i % #row.bit]
		local d = Num.dir(a)
		local home = p.spots and p.spots[name .. i]
		if not home then
			p.spots = p.spots or {}
			home = Ground.under(spot.p + d * far, 12)
			p.spots[name .. i] = home
		end
		local k, pos = t / T, nil
		local spin = CFrame.fromAxisAngle(V3(d.Z, 0.3 * h2, -d.X).Unit, math.min(t, T) * (3 + 7 * h2) * (1.4 - size / big * 0.6)) * CFrame.Angles(h1 * 6, h2 * 6, h3 * 6)
		if k < 1 then
			pos = spot.p:Lerp(home.p, k) + V3(0, 4 * top * k * (1 - k), 0)
		else
			local u = t - T
			local hop = Num.part(u, 0, 0.22)
			local sink = Num.into(Num.part(u, stay * (0.55 + 0.45 * h2), stay * (0.55 + 0.45 * h2) + 0.7), 2)
			pos = home.p + d * size * 0.9 * Num.out(hop, 2) + V3(0, 4 * hop * (1 - hop) * size * 0.35 + size * 0.28 - sink * size * 1.5, 0)
			spin = spin * CFrame.Angles(Num.out(hop, 2) * 0.7, 0, 0)
			if sink >= 1 then
				continue
			end
			if i <= 4 and size > big * 0.2 then
				p:burst(name .. "land" .. i, at + T, 5, CFrame.new(home.p + V3(0, 0.3, 0)), V3(size, 0.2, size), function()
					return { Texture = "flip_billow_4x4", Color = ColorSequence.new(row.dust), Size = ns({ 0, size * 0.5 }, { 0.3, size * 1.2 }, { 1, size * 1.6 }), Transparency = ns({ 0, 0.15 }, { 0.6, 0.35 }, { 1, 1 }), Lifetime = NumberRange.new(0.45, 0.8), Speed = NumberRange.new(size * 2, size * 5), SpreadAngle = Vector2.new(75, 75), Drag = 5, Squash = ns({ 0, -0.5 }, { 1, -0.5 }), Rotation = NumberRange.new(-20, 20) }
				end)
			end
		end
		local shade = row.color:Lerp(if h2 > 0.5 then row.light else row.dark, math.abs(h2 - 0.5) * 0.7)
		local s = if kind == "coin" or kind == "leaf" or kind == "petal" or kind == "paper" then size * 0.9 elseif string.find(kind, "crystal") or kind == "splinter" then size * 1.6 else size
		p.e:shape(kind, CFrame.new(pos) * spin, s, shade, row.mat, row.tr)
	end
end
-- Pieces that burst off in every direction and fall (or float): shards, coins, petals, drops.
function Pen.bits(p: Pen, name: string, at: number, from: CFrame, box: Vector3, n: number, speed: number, big: number, row: any, o: any?)
	local t, life = p.t - at, o and o.life or 1.3
	if t < 0 or t > life * 1.3 then
		return
	end
	local fall, calm = o and o.fall or G, o and o.calm or 0.4
	for i = 1, n do
		local a, b, c, d = Num.hash(i, p.seed + 11), Num.hash(i, p.seed + 13), Num.hash(i, p.seed + 17), Num.hash(i, p.seed + 19)
		local mine = life * (0.6 + 0.7 * d)
		if t < mine then
			local z = 1 - 1.5 * b
			local dir = V3(math.sqrt(math.max(0, 1 - z * z)) * math.cos(a * 6.283), z, math.sqrt(math.max(0, 1 - z * z)) * math.sin(a * 6.283))
			local start = from * V3((a - 0.5) * box.X, (b - 0.5) * box.Y, (c - 0.5) * box.Z)
			local way = speed * (0.45 + 0.55 * c) * (1 - math.exp(-calm * t)) / calm
			local pos = start + dir * way - V3(0, 0.5 * fall * t * t, 0)
			local flut = if o and o.flutter then V3(math.sin(t * 5 + a * 9), 0, math.cos(t * 4 + b * 9)) * 1.1 * math.min(t, 1) else Vector3.zero
			pos += flut
			local low = p.low or from.Position.Y - 60
			if pos.Y < low + 0.1 then
				pos = V3(pos.X, low + 0.1, pos.Z)
			end
			local k = big * (0.35 + 0.65 * d ^ 1.6) * (1 - Num.into(t / mine, 6))
			p.e:shape(row.bit[1 + i % #row.bit], CFrame.new(pos) * CFrame.Angles(a * 6 + t * (4 + 9 * b), c * 6 + t * 5 * d, b * 6 + t * 3), k, row.color:Lerp(row.light, c), row.mat, row.tr)
		end
	end
end
-- The floor's own plates stand up round a hole and lie down again.
function Pen.slabs(p: Pen, at: number, spot: any, r: number, n: number, stay: number, tilt: number?)
	local t = p.t - at
	if t < 0 or t > stay + 1.2 then
		return
	end
	for i = 1, n do
		local a, h1, h2 = Num.ring(i, n, p.seed + 1, 0.5), Num.hash(i, p.seed + 21), Num.hash(i, p.seed + 23)
		local d = Num.dir(a)
		local up = Num.over(Num.part(t, 0.02 * h1, 0.17 + 0.05 * h1), 0.16)
		local back = Num.soft(Num.part(t, stay * (0.7 + 0.3 * h2), stay * (0.7 + 0.3 * h2) + 0.6))
		local k = up * (1 - back)
		if k > 0.01 then
			local w = r * (0.34 + 0.3 * h2)
			local lean = math.rad((tilt or 30) * (0.5 + 0.9 * h1)) * k
			local pos = spot.p + d * r * (0.86 + 0.24 * h2) + V3(0, w * 0.34 * k - 0.12, 0)
			local cf = CFrame.lookAt(pos, pos + d) * CFrame.Angles(-lean, (h1 - 0.5) * 0.7, (h2 - 0.5) * 0.35)
			p.e:shape("slab", cf, V3(w * 0.72, w * 0.62, w * 0.62), spot.color:Lerp(BLACK, 0.05 + 0.25 * h1), spot.mat, 0)
		end
	end
	-- the hole: dark earth with a deep middle, no black plate. It closes by fading, not by shrinking to a dot.
	local shut = Num.soft(Num.part(t, stay * 0.66, stay + 0.2))
	if shut < 0.98 then
		local wide = 2 * r * Num.out(Num.part(t, 0, 0.12)) * (1 - 0.2 * shut)
		local earth = spot.color:Lerp(Color3.fromRGB(96, 70, 52), 0.6):Lerp(BLACK, 0.5)
		p.e:flat("glow_soft", Ground.frame(spot, Vector3.zAxis, 0.08), wide * 1.5, BLACK, 1 - 0.45 * (1 - shut), { glow = 0, z = 0.18 })
		p.e:flat("disc_solid", Ground.frame(spot, Vector3.zAxis, 0.09), wide * 0.88, earth, 1 - 0.86 * (1 - shut), { glow = 0, z = 0.2 })
		p.e:flat("glow_soft", Ground.frame(spot, Vector3.zAxis, 0.1), wide * 0.9, BLACK, 1 - 0.72 * (1 - shut), { glow = 0, z = 0.22 })
	end
end

-- ---- clouds
-- Earth, water or snow thrown up as one big torn picture with others leaning out of it. high = studs.
function Pen.column(p: Pen, name: string, at: number, pos: Vector3, high: number, color: Color3, o: any?)
	local dark = color:Lerp(BLACK, 0.45)
	local hot = o and o.hot
	for i, d in { { 0, 0, 1, 0 }, { 0.1, -4, 0.92, 1 }, { -0.24, -17, 0.62, 0 }, { 0.25, 14, 0.7, 0 } } do
		local s = high * d[3]
		p:burst(name .. "col" .. i, at + (i - 1) * 0.02, 1, CFrame.new(pos + V3(d[1] * high * 0.8, s * 0.46, d[1] * high * 0.3)), nil, function()
			local c = if d[4] == 1 then dark else color
			local seq = if hot and d[4] == 0 then cs({ 0, hot:Lerp(WHITE, 0.55) }, { 0.1, hot }, { 0.24, c }, { 1, c:Lerp(BLACK, 0.25) }) else cs({ 0, c }, { 1, c:Lerp(BLACK, 0.2) })
			return { Texture = "flip_blast_4x4", Color = seq, Size = ns({ 0, s * 0.34 }, { 0.16, s * 0.52 }, { 1, s * 0.56 }), Transparency = ns({ 0, 0 }, { 0.86, 0.04 }, { 1, 1 }), Lifetime = NumberRange.new(o and o.life or 1.35), Speed = NumberRange.new(0), Rotation = NumberRange.new(d[2]), ZOffset = if d[4] == 1 then -1.5 else i * 0.4, LightEmission = 0, Brightness = if hot then 1.25 else 1 }
		end)
	end
	if hot then
		p:burst(name .. "fire", at, 1, CFrame.new(pos + V3(0, high * 0.33, 0)), nil, function()
			return { Texture = "flip_blast_4x4", Color = cs({ 0, WHITE }, { 0.25, hot }, { 1, hot:Lerp(BLACK, 0.5) }), Size = ns({ 0, high * 0.22 }, { 0.2, high * 0.4 }, { 1, high * 0.36 }), Transparency = ns({ 0, 0.1 }, { 0.5, 0.45 }, { 1, 1 }), Lifetime = NumberRange.new(0.7), Speed = NumberRange.new(0), LightEmission = 0.8, Brightness = 2.4, ZOffset = 2.4 }
		end)
	end
end
-- Low broad banks of dust that roll out flat over the floor.
function Pen.skirt(p: Pen, name: string, at: number, spot: any, r: number, color: Color3, n: number?, o: any?)
	local m = n or 14
	for i = 1, m do
		local a = Num.ring(i, m, p.seed + 5, 0.8)
		local d, h = Num.dir(a), Num.hash(i, p.seed + 31)
		local s = r * (0.2 + 0.14 * h)
		p:burst(name .. "sk" .. i, at + 0.03 * h, 1, CFrame.lookAt(spot.p + d * r * 0.26 + V3(0, s * 0.42, 0), spot.p + d * r * 2 + V3(0, s * 0.5, 0)), nil, function()
			if i % 3 ~= 0 or (o and o.thin) then -- most puffs are thin and wide: hard balls alone look like popcorn
				return { Texture = "flip_smoke_4x4", Color = cs({ 0, color:Lerp(WHITE, 0.05) }, { 1, color:Lerp(BLACK, 0.12) }), Size = ns({ 0, s * 0.7 }, { 0.3, s * 1.5 }, { 1, s * 2.1 }), Transparency = ns({ 0, 0.3 }, { 0.5, 0.5 }, { 1, 1 }), Lifetime = NumberRange.new(0.7, 1.15), Speed = NumberRange.new(r * 1.5, r * 2.1), Drag = 3.4, Acceleration = V3(0, 2, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40), LightEmission = 0.05 }
			end
			return { Texture = "flip_billow_4x4", Color = cs({ 0, color:Lerp(WHITE, 0.12) }, { 1, color:Lerp(BLACK, 0.18) }), Size = ns({ 0, s * 0.45 }, { 0.3, s * 0.95 }, { 1, s * 1.25 }), Transparency = ns({ 0, 0.1 }, { 0.5, 0.42 }, { 1, 1 }), Lifetime = NumberRange.new(0.75 + 0.35 * h), Speed = NumberRange.new(r * (1.9 + 0.9 * h) * (o and o.speed or 1)), Drag = 4.2, EmissionDirection = Enum.NormalId.Front, Squash = ns({ 0, -0.55 }, { 1, -0.4 }), Rotation = NumberRange.new(-14 + 28 * h), RotSpeed = NumberRange.new(-20, 20), LightEmission = o and o.glow or 0 }
		end)
	end
end
function Pen.smoke(p: Pen, name: string, at: number, pos: Vector3, size: number, n: number, color: Color3, rise: number?, o: any?)
	p:burst(name .. "smoke", at, n, CFrame.new(pos), V3(size * 0.8, size * 0.3, size * 0.8), function()
		return { Texture = "flip_billow_4x4", Color = cs({ 0, o and o.lit or color:Lerp(BLACK, 0.3) }, { 0.35, color }, { 1, color:Lerp(BLACK, 0.25) }), Size = ns({ 0, size * 0.28, size * 0.08 }, { 0.4, size * 0.5, size * 0.12 }, { 1, size * 0.66, size * 0.12 }), Transparency = ns({ 0, 0.25 }, { 0.15, 0.06 }, { 0.75, 0.3 }, { 1, 1 }), Lifetime = NumberRange.new(1.2, 1.9), Speed = NumberRange.new((rise or 6) * 0.6, rise or 6), SpreadAngle = Vector2.new(24, 24), Drag = 0.7, Rotation = NumberRange.new(-25, 25), RotSpeed = NumberRange.new(-16, 16), LightEmission = o and o.glow or 0 }
	end)
end
-- A ball of fire that rolls and turns to soot.
function Pen.fireball(p: Pen, name: string, at: number, pos: Vector3, size: number, color: Color3, n: number?)
	local dark = color:Lerp(BLACK, 0.6)
	p:burst(name .. "ball", at, n or 7, CFrame.new(pos), V3(size * 0.6, size * 0.4, size * 0.6), function()
		return { Texture = "flip_billow_4x4", Color = cs({ 0, WHITE }, { 0.12, color:Lerp(WHITE, 0.45) }, { 0.34, color }, { 0.62, dark }, { 1, Color3.new(0.11, 0.09, 0.09) }), Size = ns({ 0, size * 0.2, size * 0.05 }, { 0.2, size * 0.4, size * 0.1 }, { 1, size * 0.54, size * 0.12 }), Transparency = ns({ 0, 0 }, { 0.7, 0.08 }, { 1, 1 }), Lifetime = NumberRange.new(0.7, 1.15), Speed = NumberRange.new(size * 0.4, size * 1.3), SpreadAngle = Vector2.new(80, 80), Drag = 3.4, Acceleration = V3(0, size * 0.8, 0), Rotation = NumberRange.new(-60, 60), RotSpeed = NumberRange.new(-50, 50), LightEmission = 0.12, Brightness = 2.6 }
	end)
end
function Pen.sparks(p: Pen, name: string, at: number, pos: Vector3, n: number, speed: number, color: Color3, dir: Vector3?, spread: number?, o: any?)
	p:burst(name .. "sparks", at, n, Num.face(pos, dir or Vector3.yAxis), nil, function()
		return { Texture = "spark_streak", Color = cs({ 0, WHITE }, { 0.3, color:Lerp(WHITE, 0.35) }, { 1, color }), Size = ns({ 0, 0.55, 0.25 }, { 0.6, 0.4, 0.15 }, { 1, 0.05 }), Transparency = ns({ 0, 0 }, { 0.75, 0.1 }, { 1, 1 }), Lifetime = NumberRange.new(0.3, o and o.life or 0.85), Speed = NumberRange.new(speed * 0.25, speed), SpreadAngle = Vector2.new(spread or 70, spread or 70), Drag = 2.4, Acceleration = V3(0, o and o.fall or -46, 0), EmissionDirection = Enum.NormalId.Front, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ns({ 0, 0.8 }, { 1, 0.8 }), LightEmission = 1, Brightness = 2.4 }
	end)
end
function Pen.embers(p: Pen, name: string, rate: number, cf: CFrame, box: Vector3, color: Color3, rise: number?)
	p:stream(name .. "embers", rate, cf, box, function()
		return { Texture = "glow_soft", Color = cs({ 0, color:Lerp(WHITE, 0.6) }, { 0.5, color }, { 1, color:Lerp(BLACK, 0.6) }), Size = ns({ 0, 0.05 }, { 0.2, 0.26, 0.12 }, { 1, 0.03 }), Transparency = ns({ 0, 0 }, { 0.8, 0.2 }, { 1, 1 }), Lifetime = NumberRange.new(0.6, 1.7), Speed = NumberRange.new(1, rise or 6), SpreadAngle = Vector2.new(50, 50), Drag = 0.6, LightEmission = 1, Brightness = 2.6 }
	end)
end
-- Flames that stand and lick up out of a box. tall = studs.
function Pen.flames(p: Pen, name: string, rate: number, cf: CFrame, box: Vector3, tall: number, color: Color3, o: any?)
	p:stream(name .. "flames", rate, cf * CFrame.new(0, tall * 0.42, 0), box, function()
		return { Texture = "flip_flame_4x4", Color = cs({ 0, color:Lerp(WHITE, 0.62) }, { 0.35, color:Lerp(WHITE, 0.2) }, { 0.75, color }, { 1, color:Lerp(BLACK, 0.6) }), Size = ns({ 0, tall * 0.24, tall * 0.08 }, { 0.25, tall * 0.5, tall * 0.16 }, { 1, tall * 0.42, tall * 0.1 }), Transparency = ns({ 0, 0.25 }, { 0.12, 0 }, { 0.8, 0.1 }, { 1, 1 }), Lifetime = NumberRange.new(0.34, 0.62), Speed = NumberRange.new(tall * 0.35, tall * 0.9), SpreadAngle = Vector2.new(9, 9), Rotation = NumberRange.new(-9, 9), LightEmission = o and o.glow or 0.45, Brightness = 2.3, ZOffset = o and o.z or 0 }
	end)
	if not (o and o.bare) then
		p:stream(name .. "core", rate * 0.45, cf * CFrame.new(0, tall * 0.2, 0), box * 0.8, function()
			return { Texture = "flip_fireball_4x4", Color = cs({ 0, WHITE }, { 0.4, color:Lerp(WHITE, 0.5) }, { 1, color }), Size = ns({ 0, tall * 0.16 }, { 1, tall * 0.26 }), Transparency = ns({ 0, 0.2 }, { 1, 1 }), Lifetime = NumberRange.new(0.2, 0.36), Speed = NumberRange.new(tall * 0.3), Rotation = NumberRange.new(0, 360), LightEmission = 0.8, Brightness = 2.2, ZOffset = 0.4 }
		end)
	end
end
-- Drops thrown from a spot: long while fast.
function Pen.drops(p: Pen, name: string, at: number, cf: CFrame, box: Vector3, n: number, speed: number, color: Color3, big: number?, spread: number?)
	local k = big or 0.5
	p:burst(name .. "drops", at, n, cf, box, function()
		return { Texture = "spark_streak", Color = cs({ 0, WHITE }, { 0.4, color:Lerp(WHITE, 0.6) }, { 1, color:Lerp(WHITE, 0.25) }), Size = ns({ 0, k, k * 0.5 }, { 0.8, k * 0.7, k * 0.3 }, { 1, 0 }), Transparency = ns({ 0, 0.05 }, { 0.8, 0.2 }, { 1, 1 }), Lifetime = NumberRange.new(0.5, 1.1), Speed = NumberRange.new(speed * 0.4, speed), SpreadAngle = Vector2.new(spread or 38, spread or 38), Acceleration = V3(0, -G * 0.8, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ns({ 0, 0.4 }, { 1, 0.1 }), LightEmission = 0.25, Brightness = 1.3 }
	end)
end
function Pen.mist(p: Pen, name: string, rate: number, cf: CFrame, box: Vector3, size: number, color: Color3, speed: number?, see: number?)
	p:stream(name .. "mist", rate, cf, box, function()
		local s = see or 0.45
		return { Texture = "flip_smoke_4x4", Color = ColorSequence.new(color), Size = ns({ 0, size * 0.3 }, { 0.4, size * 0.5 }, { 1, size * 0.65 }), Transparency = ns({ 0, 1 }, { 0.2, s }, { 0.7, s + 0.15 }, { 1, 1 }), Lifetime = NumberRange.new(0.8, 1.5), Speed = NumberRange.new(0.5, speed or 3), SpreadAngle = Vector2.new(180, 30), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-20, 20), Squash = ns({ 0, -0.35 }, { 1, -0.35 }) }
	end)
end
-- Lightning from a to b: a coloured band round a slightly paler core, jumps to a new way 24 times a second, with side bolts. o.z = that much nearer to the camera (a bolt that runs over a body)
function Pen.bolt(p: Pen, at: number, life: number, a: Vector3, b: Vector3, wide: number, color: Color3, o: any?)
	local t = p.t - at
	if t < 0 or t > life then
		return
	end
	local beat = math.floor(t * 24)
	local fade, z = Num.into(t / life, 3), o and o.z or 0
	local flick = 0.7 + 0.3 * Num.hash(beat, p.seed + 2)
	local long = (b - a).Magnitude
	local n = math.clamp(math.floor(long / (o and o.step or 5)), 4, 14)
	local x = (b - a).Unit
	local s1 = (if math.abs(x.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis):Cross(x).Unit
	local s2 = x:Cross(s1)
	local pts = {}
	for i = 0, n do
		local k = i / n
		local loose = math.sin(k * math.pi) ^ 0.5 * long * (o and o.wild or 0.055)
		pts[i + 1] = a + x * long * k + (s1 * (Num.hash(i + beat * 13, p.seed) - 0.5) + s2 * (Num.hash(i + beat * 17, p.seed + 1) - 0.5)) * 2 * loose
	end
	if Easel.detail > 0.6 then
		p.e:band("glow_soft", { pts[1], pts[2 + n // 3], pts[1 + n - n // 3], pts[n + 1] }, wide * 5, color, 0.62 + 0.38 * fade, { glow = 1, bright = 1.2, z = z })
	end
	-- both ends run out to a point, a band cut off square looks like a stick
	local tip = o and o.ends or 0.16
	local function slim(k: number): number
		return 0.12 + 0.88 * math.min(1, k / tip, (1 - k) / tip)
	end
	p.e:band("band_bolt", pts, function(k: number)
		return wide * 3.2 * slim(k)
	end, color, 0.1 + 0.9 * fade, { glow = 1, bright = 2.4 * flick, z = z })
	p.e:band("spark_streak", pts, function(k: number)
		return wide * 0.9 * slim(k)
	end, color:Lerp(WHITE, 0.72), fade, { glow = 1, bright = 3 * flick, z = z })
	for f = 1, if Easel.detail > 0.6 then o and o.forks or 3 else 1 do
		local i = 2 + math.floor(Num.hash(f, beat + p.seed) * (n - 2))
		local from = pts[i]
		local d = (x + (s1 * (Num.hash(f, beat + 5) - 0.5) + s2 * (Num.hash(f, beat + 9) - 0.5)) * 2.4).Unit
		local len = long * (0.1 + 0.16 * Num.hash(f, beat + 3))
		local side = s1 * (Num.hash(f, beat) - 0.5) * len * 0.3
		p.e:band("band_bolt", { from, from + d * len * 0.5 + side, from + d * len }, function(k: number)
			return wide * 1.7 * (1 - 0.95 * k)
		end, color, function(k: number)
			return 0.25 + 0.75 * math.max(k * 0.8, fade)
		end, { glow = 1, bright = 2, z = z })
	end
end
-- Soft shadow of something in the air: tells everybody where it will come down.
function Pen.shade(p: Pen, pos: Vector3, r: number, dark: number)
	local g = Ground.under(pos, 1)
	if g.hit then
		p.e:flat("glow_soft", Ground.frame(g, Vector3.zAxis, 0.07), r * 2.6, BLACK, 1 - math.clamp(dark, 0, 0.85), { glow = 0, z = 0.15 })
	end
end
-- Light on the floor below something bright: torn, never an even circle.
function Pen.floorlight(p: Pen, spot: any, r: number, color: Color3, strong: number)
	if strong > 0.03 then
		p.e:flat("nebula", Ground.frame(spot, Vector3.zAxis, 0.12) * CFrame.Angles(0, p.seed % 6 + p.t * 0.15, 0), r * 2.3, color, 1 - math.min(0.6, strong * 0.5), { glow = 1, z = 0.28 })
		p.e:flat("glow_soft", Ground.frame(spot, Vector3.zAxis, 0.11), r * 2, color, 1 - math.min(0.5, strong * 0.42), { glow = 1, z = 0.26 })
	end
end
-- A tail behind something that flies: points from the tip backwards.
function Pen.tail(p: Pen, pts: { Vector3 }, wide: number, color: Color3, o: any?)
	local see = o and o.tr or 0
	p.e:band("glow_soft", pts, function(k: number)
		return wide * 2.3 * (1 - 0.6 * k) * math.min(1, 0.25 + k * 6)
	end, color, function(k: number)
		return 0.5 + 0.5 * k
	end, { glow = 1, bright = 1.1 })
	p.e:band("energy_noise", pts, function(k: number)
		return wide * 1.5 * (1 - 0.75 * k) * math.min(1, 0.2 + k * 6)
	end, color:Lerp(WHITE, 0.25), function(k: number)
		return see + (1 - see) * k ^ 1.4
	end, { glow = 0.8, bright = 2 })
	p.e:band("spark_streak", pts, function(k: number)
		return wide * 0.6 * (1 - k)
	end, color:Lerp(WHITE, 0.8), function(k: number)
		return see + (1 - see) * k
	end, { glow = 1, bright = 2.4 })
end

-- ---- the whole blow: everything of a heavy hit in the right order. `row` decides what flies and which colour burns.
function Pen.blow(p: Pen, name: string, at: number, spot: any, size: number, row: any, o: any?)
	local hot = if row.glow > 0.25 or o and o.hot then (o and o.hot or row.color) else nil
	local up = spot.p + V3(0, size * 0.1, 0)
	local earth = if o and o.pure then row.dust else spot.color:Lerp(Color3.fromRGB(150, 122, 92), 0.55)
	p:flash(name, at, up, size * 0.55, hot or row.light)
	p:ring(at, spot, size * (o and o.ring or 1.25), hot or row.dust, 0.45)
	p:cracks(at, spot, size * 0.62, hot, o and o.stay or 2.6)
	if not (o and o.flat) then
		p:column(name, at + 0.02, spot.p, size * (o and o.high or 1), earth, { hot = hot })
	end
	p:skirt(name, at + 0.03, spot, size * 0.72, earth:Lerp(WHITE, 0.1), 14)
	p:stones(name, at + 0.02, spot, o and o.stones or 9, size * 0.95, size * 0.75, size * 0.16, if o and o.pure then row else Stuff.rows and { bit = { "rock1", "rock2", "rock3" }, color = spot.color, light = spot.color:Lerp(WHITE, 0.3), dark = spot.color:Lerp(BLACK, 0.5), mat = spot.mat, tr = 0, dust = earth, glow = 0 } or row)
	p:slabs(at, spot, size * 0.3, 11, o and o.stay or 2.6)
	if hot then
		if row.name == "fire" or row.name == "lava" then
			p:fireball(name, at, up + V3(0, size * 0.18, 0), size * 0.62, hot, 9)
		end
		p:sparks(name, at, up, 34, size * 2.6, hot)
		p:lamp(at, up, hot, 6, size * 2, 0.7)
		local cool = 1 - Num.part(p.t - at, 0.1, 1.7)
		if p.t >= at and cool > 0 then
			p:floorlight(spot, size * 0.8, hot, cool)
		end
	end
	if row.wet then
		p:drops(name, at, CFrame.new(up), V3(size * 0.3, 0.5, size * 0.3), 46, size * 2.2, row.color, size * 0.035)
	end
	p:smoke(name, at + 0.62, spot.p + V3(0, size * 0.12, 0), size * 0.5, 4, earth:Lerp(BLACK, 0.12), size * 0.35, { lit = hot and hot:Lerp(BLACK, 0.35) or nil })
end
return Pen
