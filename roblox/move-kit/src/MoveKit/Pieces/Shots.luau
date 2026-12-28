-- Pieces that fly: one missile or many, flocks, light things thrown into the air.
local Kit = script.Parent.Parent
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Pen = require(Kit.Pen)
local V3, WHITE, BLACK, A = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0), CFrame.Angles
local BODY = { fire = "", lava = "rock1", ice = "crystal1", frost = "crystal1", crystal = "crystal2", stone = "rock1", earth = "rock3", water = "blob", slime = "blob", poison = "blob", ink = "blob", gold = "coin", iron = "sword", bone = "skull", paper = "paper", flower = "flower", leaf = "leaf", wood = "arrow" }

local function rootPos(m: any): Vector3?
	local r = m and m.Parent and m:FindFirstChild("HumanoidRootPart")
	return r and r.Position
end
-- where missile number i is, t seconds after it left; k = 0..1 of its way
local function fly(c: any, i: number, k: number): Vector3
	local a, b = c.ways[i][1], c.ways[i][2]
	if c.path == "home" and c.person then
		b = rootPos(c.person) or b
	end
	if c.path == "arc" then
		return a:Lerp(b, k) + V3(0, 4 * c.high * k * (1 - k), 0)
	elseif c.path == "home" then
		local side = (b - a):Cross(Vector3.yAxis)
		side = if side.Magnitude > 0.1 then side.Unit else Vector3.xAxis
		local turn = Num.ring(i, #c.ways, c.seed, 0.4)
		return Num.curve(a, (a + b) / 2 + (side * math.cos(turn) + Vector3.yAxis * (0.35 + math.abs(math.sin(turn)))) * c.high, b, k)
	end
	return a:Lerp(b, k)
end
local function look(p: Pen.Pen, c: any, i: number, t: number, k: number)
	local row, S = c.stuff, c.size
	local pos = fly(c, i, k)
	local back = fly(c, i, math.max(0, k - 0.02))
	local ahead = if (pos - back).Magnitude > 1e-3 then (pos - back).Unit else (c.ways[i][2] - c.ways[i][1]).Unit
	local cf = Num.face(pos, ahead)
	local far = (c.ways[i][2] - c.ways[i][1]).Magnitude
	local tail = {}
	for n = 0, 7 do
		tail[n + 1] = fly(c, i, math.max(0, k - n / 7 * math.min(0.5, S * 5.5 / far)))
	end
	local body = c.what or BODY[row.name] or ""
	local grow = Num.over(Num.part(t, 0, 0.12), 0.2)
	if row.name == "fire" or row.name == "lava" then
		p.e:part("Ball", cf, V3(S, S, S * 1.25) * 0.72 * grow, row.light, Enum.Material.Neon, 0)
		if body ~= "" then
			p.e:shape(body, cf * A(t * 7, t * 9, i), S * 1.1 * grow, row.color, row.mat, 0)
		end
		p:tail(tail, S * 1.15, if row.name == "lava" then row.light else row.color)
		p:stream("ff" .. i, 60, cf * CFrame.new(0, 0, S * 0.3), V3(S, S, S) * 0.45, function()
			return { Texture = "flip_flame_4x4", Color = Pen.cs({ 0, WHITE }, { 0.25, c.color:Lerp(WHITE, 0.4) }, { 0.65, c.color }, { 1, c.color:Lerp(BLACK, 0.75) }), Size = Pen.ns({ 0, S * 0.62 }, { 0.4, S * 0.95 }, { 1, S * 0.35 }), Transparency = Pen.ns({ 0, 0.05 }, { 0.7, 0.2 }, { 1, 1 }), Lifetime = NumberRange.new(0.22, 0.42), Speed = NumberRange.new(2, 8), EmissionDirection = Enum.NormalId.Back, Orientation = Enum.ParticleOrientation.VelocityParallel, SpreadAngle = Vector2.new(20, 20), LightEmission = 0.5, Brightness = 2.2 }
		end)
		p:embers("em" .. i, 24, cf, V3(S, S, S), c.color, 5)
	elseif body == "" then -- a star: nothing solid, only light
		p.e:part("Ball", cf, V3(S, S, S) * 0.55 * grow, row.light, Enum.Material.Neon, 0)
		p:tail(tail, S * 1.1, c.color)
		p:embers("em" .. i, 18, cf, V3(S, S, S), c.color, 3)
	else
		local spin = if body == "sword" or body == "arrow" or string.find(body, "crystal") then A(0, 0, t * 5) else A(t * 8 + i, t * 5, i)
		local big = if body == "sword" then S * 0.55 elseif body == "arrow" then S * 0.7 elseif body == "blob" then S * 0.75 else S * 1.2
		if string.find(body, "crystal") then
			cf = cf * A(-math.pi / 2, 0, 0) * CFrame.new(0, -S * 1.2, 0)
			spin = A(0, t * 6, 0)
			p.e:shape(body, cf * spin, V3(1.1, 2.9, 1.1) * S * grow, row.color, row.mat, row.tr)
			p.e:shape("splinter", cf * spin * CFrame.new(S * 0.3, S * 0.3, 0) * A(0, 0, -0.35), V3(0.6, 1.6, 0.6) * S * grow, row.light, row.mat, row.tr)
			p.e:shape("splinter", cf * spin * CFrame.new(-S * 0.3, S * 0.2, S * 0.2) * A(0.3, 0, 0.4), V3(0.6, 1.4, 0.6) * S * grow, row.light, row.mat, row.tr)
		elseif body == "blob" then
			local w = math.sin(t * 24) * 0.12
			p.e:shape(body, cf, V3(1 - w, 1 + w, 1.55 + w) * big * grow, row.color:Lerp(row.light, 0.2), row.mat, row.tr)
			for n = 1, 3 do
				p.e:shape(body, CFrame.new(tail[n * 2] + V3(math.sin(t * 20 + n) * 0.3, 0, 0)), big * (0.62 - 0.15 * n), row.color:Lerp(row.light, 0.35), row.mat, row.tr)
			end
		else
			p.e:shape(body, cf * spin, big * grow, row.color, row.mat, row.tr)
		end
		if row.glow > 0.1 or c.trail then
			p:tail(tail, S * (if row.glow > 0.3 then 0.9 else 0.55), if row.glow > 0.1 then c.color else row.light, { tr = 0.25 })
		end
		p:mist("mi" .. i, 26, cf, V3(S, S, S) * 0.6, S * 1.6, row.dust, 2, 0.4)
	end
	if i <= 2 and row.glow > 0.3 then
		p.e:lamp(pos, c.color, 4, S * 11)
	end
	p:shade(pos, S, 0.5 - pos.Y * 0.006)
end

local function flock(p: Pen.Pen, c: any, i: number, cf: CFrame, t: number, k: number)
	local row, S = c.stuff, c.size * k
	if S < 0.04 then
		return
	end
	local h = Num.hash(i, c.seed + 4)
	local col = row.color:Lerp(if h > 0.5 then row.light else row.dark, math.abs(h - 0.5) * 0.8)
	if c.what == "bird" then
		local beat = math.sin(t * (17 + 5 * h) + i * 2.1)
		p.e:shape("bird", cf, S, col, row.mat, 0)
		for _, s in { -1, 1 } do
			p.e:shape("birdwing", cf * CFrame.new(0.1 * s * S, 0.1 * S, 0) * A(0, if s > 0 then 0 else math.pi, 0) * A(if s > 0 then 0 else 0, 0, 0.18 + 0.85 * beat), S, col:Lerp(row.dark, 0.15), row.mat, 0)
		end
	else
		p.e:shape(c.what, cf, S, col, row.mat, row.tr)
	end
end

return {
	shot = {
		say = "Flies from the hand (or from cue.mark) to the aim. path: straight, arc, home (bends after the target), ring (hangs round the caster first), rain (falls from the sky), fan (spreads out). what = one of our shapes.",
		set = { what = false, speed = 95, path = "straight", count = 1, gap = 0.12, size = 2, high = 14, spread = 8, wait = 0.7, damage = 20, push = 26, radius = 4.5, burst = 7, trail = false },
		stuff = "fire",
		marks = { "go", "land", "last" },
		plan = function(c, s)
			c.what = c.what or nil
			c.ways, c.marks, c.spots = {}, { go = 0, land = {} }, { land = {}, go = c.from }
			for i = 1, c.count do
				local h, h2 = Num.hash(i, c.seed), Num.hash(i, c.seed + 9)
				local a, b, wait = c.from, c.to + V3(0, 1.5, 0), (i - 1) * c.gap
				if c.path == "rain" then
					local r = c.spread * math.sqrt((i - 0.5) / c.count)
					b = Ground.under(c.at + Num.dir(i * 2.4 + c.seed) * r).p
					a = b + V3(14 * (h - 0.5), 52, 14 * (h2 - 0.5)) - s.dir * 16
				elseif c.path == "fan" then
					local turn = CFrame.Angles(0, (i - (c.count + 1) / 2) * math.rad(c.spread), 0)
					local d = turn * c.dir
					b = a + d * math.max(18, (b - a).Magnitude)
					b = V3(b.X, a.Y, b.Z)
				elseif c.path == "ring" then
					local w = math.pi * (0.12 + 0.76 * (i - 0.5) / c.count)
					local side = c.dir:Cross(Vector3.yAxis)
					a = c.feet + V3(0, 4.4, 0) + side * math.cos(w) * 5.4 + V3(0, math.sin(w) * 4.8, 0) - c.dir * 1.2
					wait = c.wait + (i - 1) * c.gap
				elseif c.path == "home" then
					a += V3(0, 1, 0)
				elseif c.count > 1 then
					b += V3((h - 0.5) * 5, (h2 - 0.5) * 2, (h2 - 0.5) * 5)
				end
				if c.path == "straight" or c.path == "fan" then -- a wall stops it
					local d = b - a
					local free = Ground.free(a - V3(0, 2.2, 0), d.Unit, d.Magnitude + 2)
					if free < d.Magnitude then
						b = a + d.Unit * math.max(1, free - 0.5)
					end
				end
				local far = (b - a).Magnitude * (if c.path == "arc" or c.path == "home" then 1.15 else 1)
				local T = math.max(0.12, far / (if c.path == "rain" then c.speed * 1.2 else c.speed))
				c.ways[i] = { a, b, wait, T }
				c.marks.land[i] = wait + T
				c.spots.land[i] = b
				table.insert(c.zones, { t0 = wait + T, t1 = wait + T + 0.08, at = if c.path == "home" then function()
					return fly(c, i, 1)
				end else b, r = c.radius, high = 9, damage = c.damage, push = c.push, once = `{c.key}{i}` })
				if c.path == "straight" or c.path == "fan" then -- whoever stands in the way
					table.insert(c.zones, { t0 = wait + 0.03, t1 = wait + T, at = function(t: number)
						return a:Lerp(b, Num.part(t, wait, wait + T))
					end, r = c.size * 0.7 + 1, high = 6, damage = c.damage, push = c.push, once = `{c.key}{i}` })
				end
			end
			c.marks.last = c.marks.land[c.count]
			c.spots.last = c.spots.land[c.count]
			c.stop = c.marks.last + 1.6
			c.wishes = { { t = c.marks.land[1], life = 0.2, shake = 0.35, at = c.to, reach = 50 } }
		end,
		draw = function(p, c, t)
			local row = c.stuff
			for i, w in c.ways do
				local u = t - w[3]
				if c.path == "ring" and u < 0 then
					local k = Num.over(Num.part(t, 0.05 * i, 0.05 * i + 0.25), 0.15)
					if k > 0 then
						local cf = Num.face(w[1] + V3(0, 0.25 * math.sin(t * 4 + i), 0), w[2] - w[1])
						local body = c.what or BODY[row.name] or ""
						if body == "" then
							p.e:part("Ball", cf, V3(1, 1, 1) * c.size * 0.6 * k, row.light, Enum.Material.Neon, 0)
						elseif string.find(body, "crystal") then
							p.e:shape(body, cf * A(-math.pi / 2, 0, 0) * CFrame.new(0, -c.size * 1.2, 0) * A(0, t * 2, 0), V3(1.1, 2.9, 1.1) * c.size * k, row.color, row.mat, row.tr)
						else
							p.e:shape(body, cf * A(0, 0, t * 2 + i), c.size * (if body == "sword" then 0.55 else 1) * k, row.color, row.mat, row.tr)
						end
						p.e:flat("glint_star4", Num.face(w[1], Vector3.yAxis), 0.1, c.color, 0.5)
						p:burst("born" .. i, 0.05 * i, 1, CFrame.new(w[1]), nil, function()
							return { Texture = "star_impact", Color = ColorSequence.new(c.color:Lerp(WHITE, 0.4)), Size = Pen.ns({ 0, c.size }, { 1, c.size * 0.3 }), Transparency = Pen.ns({ 0, 0 }, { 1, 1 }), Lifetime = NumberRange.new(0.18), Speed = NumberRange.new(0), LightEmission = 1, Brightness = 2 }
						end)
					end
				elseif c.path == "rain" and u < w[4] then
					local g = Ground.under(w[2])
					local k = Num.part(t, w[3] - 0.25, w[3] + w[4])
					p.e:flat("ring_thin", Ground.frame(g, Vector3.zAxis, 0.12), c.radius * 2.1 * (1.5 - 0.5 * k), c.color, 0.75 - 0.6 * k, { glow = 0.7, bright = 1.6 })
				end
				if u >= 0 and u < w[4] then
					look(p, c, i, u, u / w[4])
				elseif u >= w[4] and u < w[4] + 1.6 and c.burst > 0 then
					local at = w[3] + w[4]
					local pos = if c.path == "home" then (c.lands and c.lands[i] or fly(c, i, 1)) else w[2]
					c.lands = c.lands or {}
					c.lands[i] = pos
					local g = Ground.under(pos)
					local low = g.hit and pos.Y - g.p.Y < 4
					p:flash("l" .. i, at, pos, c.burst, if row.glow > 0.2 then c.color else row.light)
					if low then
						p:ring(at, g, c.burst * 1.1, if row.glow > 0.2 then c.color else row.dust, 0.35)
						p:cracks(at, g, c.burst * 0.55, if row.glow > 0.4 then c.color else nil, 1.5)
						p:skirt("s" .. i, at, g, c.burst * 0.55, row.dust, 7)
					end
					if row.name == "fire" or row.name == "lava" then
						p:fireball("b" .. i, at, pos + V3(0, c.burst * 0.1, 0), c.burst * 0.85, c.color, 6)
					else
						p.low = g.p.Y
						p:bits("b" .. i, at, CFrame.new(pos), V3(1, 1, 1), math.min(12, math.ceil(26 / c.count)), c.burst * 3, c.burst * 0.11, row, { life = 0.9 })
					end
					if row.glow > 0.2 then
						p:sparks("p" .. i, at, pos, math.ceil(20 / math.sqrt(c.count)), c.burst * 5, c.color)
						if i <= 3 then
							p:lamp(at, pos, c.color, 5, c.burst * 3, 0.4)
						end
					end
					if row.wet then
						p:drops("w" .. i, at, CFrame.new(pos), V3(1, 0.5, 1), 22, c.burst * 3.4, row.color, 0.3)
					end
				end
			end
		end,
	},
	swarm = {
		say = "Many small things with one will: bird, petal, sword, paper, coin, leaf, note, fish ... mode: burst (fly up and away), gather (come from everywhere to the spot), orbit (circle round the spot), stream (a river to the aim), volley (hang in the sky, then shoot down one after another).",
		set = { what = "bird", mode = "stream", count = 26, size = 1.4, time = 1.6, radius = 8, damage = 6, every = 0.3, push = 0, high = 4 },
		stuff = "shadow",
		marks = { "full", "land", "last" },
		plan = function(c, s)
			local T = c.time
			c.stop = T + 0.9
			c.home = if c.mode == "burst" then c.at else c.from
			c.marks, c.spots = { full = T * 0.7, last = T }, { full = c.at + V3(0, c.high, 0), last = c.at }
			if c.mode == "volley" then
				c.marks.land, c.spots.land = {}, {}
				for i = 1, c.count do
					local r = c.radius * math.sqrt((i - 0.5) / c.count)
					c.spots.land[i] = Ground.under(c.at + Num.dir(i * 2.4 + c.seed) * r).p
					c.marks.land[i] = 0.55 + (i - 1) / c.count * T + 0.2
				end
				c.marks.last = c.marks.land[c.count]
				c.stop = c.marks.last + 1.6
				c.zones = { { t0 = 0.75, t1 = c.marks.last, every = c.every, at = c.at, r = c.radius + 1.5, damage = c.damage, push = if c.push > 0 then c.push else nil } }
			elseif c.mode == "stream" then
				c.zones = { { t0 = T * 0.3, t1 = T, every = c.every, at = c.from, to = c.to, r = 3.5, high = 8, damage = c.damage, push = if c.push > 0 then c.push else nil, along = true } }
			elseif c.damage ~= 0 then
				c.zones = { { t0 = if c.mode == "gather" then T * 0.6 else 0.15, t1 = T, every = c.every, at = c.at, r = c.radius, high = 14, damage = c.damage, push = if c.push > 0 then c.push else nil } }
			end
		end,
		draw = function(p, c, t)
			local T, n = c.time, c.count
			local mid = c.at + V3(0, c.high, 0)
			for i = 1, n do
				local h, h2, h3 = Num.hash(i, c.seed), Num.hash(i, c.seed + 1), Num.hash(i, c.seed + 2)
				local a = Num.ring(i, n, c.seed, 0.9)
				local size = 0.7 + 0.6 * h
				local function at(u: number): Vector3
					if c.mode == "burst" then
						local k = Num.out(u / (T + 0.6), 1.6)
						local turn = a + k * 1.6
						return mid + Num.dir(turn) * c.radius * 2.6 * k * (0.5 + 0.5 * h) + V3(0, (4 + 20 * h2) * k + math.sin(u * 6 + i) * 0.6, 0)
					elseif c.mode == "gather" then
						local k = Num.into(Num.part(u, 0.25 * h, T * 0.7 + 0.15 * h2), 1.7)
						return mid + Num.dir(a + k * 3.6) * c.radius * 3 * (1 - k) * (0.7 + 0.6 * h) + V3(0, (6 + 12 * h2) * (1 - k), 0)
					elseif c.mode == "orbit" then
						local r = c.radius * (0.75 + 0.35 * h) * Num.over(Num.part(u, 0, 0.4), 0.1)
						return mid + Num.dir(a + u * (4.2 - 1.4 * h)) * r + V3(0, (h2 - 0.5) * 6 + math.sin(u * 4 + i) * 0.8, 0)
					end
					local k = Num.part(u, 0.45 * T * h3, 0.45 * T * h3 + T * 0.62)
					local way = c.to + V3(0, 2, 0) - c.from
					local side = way:Cross(Vector3.yAxis).Unit
					local w = math.sin(k * math.pi)
					return c.from + way * (k * 1.25) + side * (math.cos(a + k * 5) * 3.4 * w) + V3(0, math.sin(a + k * 5) * 2.4 * w + 2.5 * w, 0)
				end
				if c.mode == "volley" then
					local land, spot = c.marks.land[i], c.spots.land[i]
					local go = land - 0.2
					local up = spot + V3((h - 0.5) * 6, 15 + 4 * h2, (h2 - 0.5) * 6)
					local born = Num.over(Num.part(t, 0.4 * h3, 0.4 * h3 + 0.2), 0.2)
					local d = (spot - up).Unit
					local k = Num.into(Num.part(t, go, land), 1.6)
					local fade = 1 - Num.part(t, c.stop - 0.5 - 0.3 * h, c.stop - 0.2)
					local tip = if c.what == "sword" then 4 * c.size * size else 0.6
					local pos = up:Lerp(spot - d * tip * 0.72, k)
					local shiver = if t > land then math.sin((t - land) * 60) * 0.06 * math.exp(-(t - land) * 9) else 0
					flock(p, c, i, Num.face(pos, d) * A(shiver, shiver, h * 6), t, born * size * fade)
					if k > 0 and k < 1 then
						p.e:band("spark_streak", { pos + d * 2, pos - d * 9 }, 1.3 * c.size, c.color, 0.2, { glow = 1, bright = 2 })
					elseif born > 0 and t < go then
						if c.what == "sword" or c.what == "arrow" then
							p.e:band("glow_soft", { pos + d * tip * 1.15, pos - d * tip * 0.3 }, 1.9 * c.size * born, c.color, 0.35, { glow = 1, bright = 1.6, z = -0.5 })
						end
						p.e:flat("ring_thin", Ground.frame(Ground.under(spot), Vector3.zAxis, 0.11), 2.4, c.color, 0.45, { glow = 0.7 })
					end
					local g = Ground.under(spot)
					p:ring(land, g, 3.4, c.color, 0.3)
					p:sparks("v" .. i, land, spot + V3(0, 0.3, 0), 6, 22, c.color)
					p:cracks(land, g, 1.8, if c.stuff.glow > 0.3 then c.color else nil, 1)
				else
					local pos = at(t)
					local d = at(t + 0.03) - pos
					local see = Num.part(t, 0.1 * h3, 0.1 * h3 + 0.18) * (1 - Num.part(t, T + 0.5 * h, T + 0.5 * h + 0.3))
					if c.mode == "gather" then
						see = Num.part(t, 0.25 * h, 0.25 * h + 0.2) * (1 - Num.part(t, T * 0.7 + 0.15 * h2 - 0.05, T * 0.7 + 0.15 * h2 + 0.05))
					elseif c.mode == "stream" then
						local k = Num.part(t, 0.45 * T * h3, 0.45 * T * h3 + T * 0.62)
						see = Num.part(k, 0, 0.1) * (1 - Num.part(k, 0.88, 1))
					end
					local cf = Num.face(pos, d)
					if c.what ~= "bird" and c.what ~= "sword" and c.what ~= "arrow" then
						cf = cf * A(t * (5 + 6 * h) + i, t * 4 * h2, t * 3)
					elseif c.what == "sword" then
						cf = cf * A(0, 0, t * 6)
					end
					flock(p, c, i, cf, t, see * size)
					if c.stuff.glow > 0.25 and i % 3 == 0 and see > 0.3 then
						p.e:band("spark_streak", { pos, at(t - 0.07), at(t - 0.14) }, function(k: number)
							return c.size * 0.55 * (1 - 0.7 * k)
						end, c.color, function(k: number)
							return 0.35 + 0.65 * k
						end, { glow = 0.8, bright = 1.5 })
					end
				end
			end
			if c.mode == "gather" then
				local k = Num.part(t, T * 0.35, T * 0.72)
				if k > 0 and t < T + 0.1 then
					p.e:part("Ball", CFrame.new(mid), V3(1, 1, 1) * 2.6 * k, c.color:Lerp(WHITE, 0.4), Enum.Material.Neon, 0)
				end
				p:flash("full", T * 0.7, mid, 9, c.color)
			elseif c.mode == "burst" then
				p:mist("puff", if t < 0.35 then 60 else 0, CFrame.new(mid), V3(4, 5, 4), 7, c.stuff.dust, 6, 0.3)
			end
		end,
	},
	toss = {
		say = "Light things thrown up that sail down slowly: petals, leaves, coins, notes, paper, stars. No harm.",
		set = { what = false, count = 40, size = 0.9, spread = 14, up = 10, time = 3.4, fall = 9 },
		stuff = "flower",
		marks = { "up" },
		plan = function(c)
			c.stop = c.time * 1.3
			c.marks = { up = 0.3 }
			c.row = table.clone(c.stuff)
			if c.what then
				c.row.bit = { c.what }
			end
		end,
		draw = function(p, c)
			p.low = Ground.under(c.at).p.Y
			p:bits("t", 0, CFrame.new(c.at + V3(0, 2.5, 0)), V3(3, 3, 3), c.count, c.spread, c.size, c.row, { life = c.time, fall = if c.row.bit[1] == "coin" then 50 else c.fall, calm = 1.3, flutter = c.row.bit[1] ~= "coin" })
			p:flash("t", 0, c.at + V3(0, 3, 0), 6, c.color)
		end,
	},
}
