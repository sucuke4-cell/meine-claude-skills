-- Pieces that come out of the floor and stand there: spikes, walls, stairs, cages; and rows that fall over.
local Kit = script.Parent.Parent
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local V3, WHITE, BLACK, A = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0), CFrame.Angles
local GROW = { ice = { "crystal1", "crystal3" }, crystal = { "crystal2", "crystal1" }, frost = { "crystal3", "crystal1" }, bone = { "claw" }, iron = { "sword" }, light = { "sword" }, gold = { "sword" }, wood = { "tongue" }, water = { "tongue" }, lava = { "tongue" }, shadow = { "tongue", "crystal3" }, leaf = { "tongue" }, flower = { "flower" }, poison = { "tongue" } }
local WIDE = { crystal1 = 1.75, crystal2 = 1.75, crystal3 = 1.9, tongue = 1.9, flower = 1.5, pillar = 1.05 } -- how much wider than its own measure
-- draws one grown thing, base in the floor, as tall as h
local function grown(p: any, name: string, cf: CFrame, w: number, h: number, col: Color3, row: any)
	if name == "sword" then -- the blade points up out of the floor
		p.e:shape("sword", cf * A(math.pi / 2, 0, 0) * CFrame.new(0, 0, h * 0.35), V3(w * 0.9, w * 0.9, h / 4 * 1.3), col, row.mat, row.tr)
	elseif name == "claw" then
		p.e:shape("claw", cf * A(math.pi / 2, 0, 0), V3(w * 1.5, w * 1.5, h), col, row.mat, row.tr)
	elseif name == "flower" then -- a stem and an open blossom that looks up
		p.e:part("Cylinder", cf * CFrame.new(0, h * 0.42, 0) * A(0, 0, math.pi / 2), V3(h * 0.84, w * 0.16, w * 0.16), Color3.fromRGB(86, 150, 66), Enum.Material.SmoothPlastic, 0)
		for q = -1, 1, 2 do
			p.e:shape("leaf", cf * CFrame.new(0, h * 0.3, 0) * A(0, q * 1.5, 0) * A(0.7, 0, 0) * CFrame.new(0, 0, -h * 0.16), h * 0.42, Color3.fromRGB(104, 172, 74), Enum.Material.SmoothPlastic, 0)
		end
		p.e:shape("flower", cf * CFrame.new(0, h * 0.84, 0) * A(-0.35, 0, 0), h * 0.5, col, row.mat, 0)
	else
		w *= WIDE[name] or 1
		p.e:shape(name, cf, V3(w, h, w), col, row.mat, row.tr)
	end
end
local PIPS: any = { { { 0, 0 } }, { { -1, -1 }, { 1, 1 } }, { { -1, -1 }, { 0, 0 }, { 1, 1 } }, { { -1, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 } }, { { -1, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { 0, 0 } }, { { -1, -1 }, { 1, 1 }, { -1, 1 }, { 1, -1 }, { -1, 0 }, { 1, 0 } } } -- eyes of a die
return {
	erupt = {
		say = "Things shoot out of the floor and stay a while. form: row (from the caster to the aim, bigger and bigger), crown (one big, others lean out round it), field, wall (across the way, really blocks), ring (a cage round the spot, holds), stairs (steps one can walk up), blades (a fan like a hand).",
		set = { form = "crown", size = 9, count = 0, radius = 9, time = 0.45, stay = 1.5, damage = 22, push = 12, lift = 40, hold = 0, grow = false, solid = false },
		stuff = "ice",
		marks = { "up", "down", "caught" },
		plan = function(c, s)
			local row = c.stuff
			c.names = if c.grow then { c.grow } else GROW[row.name] or { "pillar", "pillar" }
			c.list = {}
			local function add(at: Vector3, born: number, h: number, w: number, lean: Vector3?)
				local g = Ground.under(at)
				table.insert(c.list, { g = g, born = born, h = h, w = w, lean = lean or Vector3.zero })
			end
			local S, side = c.size, c.dir:Cross(Vector3.yAxis)
			local n = c.count
			if c.form == "row" then
				local far = V3(c.at.X - s.feet.X, 0, c.at.Z - s.feet.Z).Magnitude
				n = if n > 0 then n else math.max(5, math.floor(far / 3))
				for i = 1, n do
					local k = i / n
					local pos = s.feet + c.dir * (4 + (far - 3) * k) + side * (Num.hash(i, c.seed) - 0.5) * 2.4
					add(pos, c.time * k, S * (0.3 + 0.7 * k ^ 1.5), S * 0.2 * (0.6 + 0.6 * k), c.dir * 0.35)
					add(pos + side * (1.6 + 1.5 * k) * (if i % 2 == 0 then 1 else -1), c.time * k + 0.04, S * (0.2 + 0.35 * k), S * 0.13, side * (if i % 2 == 0 then 0.5 else -0.5) + c.dir * 0.3)
				end
				c.zones = { { t0 = 0, t1 = c.time, at = function(t: number)
					return s.feet + c.dir * (4 + (far - 3) * t / c.time)
				end, r = 3.6, high = S, damage = c.damage, push = c.push, lift = c.lift } }
			elseif c.form == "wall" then
				n = if n > 0 then n else 7
				local w = c.radius * 2 / n
				for i = 1, n do
					local x = (i - (n + 1) / 2) * w
					add(c.at + side * x, math.abs(x) / c.radius * c.time * 0.6, S * (0.85 + 0.3 * Num.hash(i, c.seed)), w * 1.35)
				end
				c.zones = { { t0 = 0.03, at = c.at - side * c.radius, to = c.at + side * c.radius, r = 2.5, high = S, damage = c.damage, push = c.push, lift = c.lift } }
				c.blocks = { { cf = CFrame.lookAt(c.at + V3(0, S * 0.45, 0), c.at + V3(0, S * 0.45, 0) + c.dir), size = V3(c.radius * 2, S * 0.9, 2.4) } }
			elseif c.form == "ring" then
				n = if n > 0 then n else 11
				for i = 1, n do
					local d = Num.dir(i / n * 6.283)
					add(c.at + d * c.radius, 0.03 * (i % 4), S * (0.9 + 0.25 * Num.hash(i, c.seed)), 2 * math.pi * c.radius / n * 0.8, d * -0.42)
				end
				c.zones = { { t0 = 0.05, at = c.at, r = c.radius, high = S, damage = c.damage, hold = if c.hold > 0 then c.hold else nil, mark = "caught", push = if c.hold > 0 then nil else c.push } }
			elseif c.form == "stairs" then
				n = if n > 0 then n else 8
				for i = 1, n do
					add(s.feet + c.dir * (2 + i * 3), c.time * i / n * 1.6, 1.3 * i, 3.4)
				end
				c.blocks = {}
				for i = 1, n do
					table.insert(c.blocks, { cf = CFrame.lookAt(c.list[i].g.p + V3(0, 0.65 * i, 0), c.list[i].g.p + V3(0, 0.65 * i, 0) + c.dir), size = V3(7, 1.3 * i, 3.1), at = c.list[i].born })
				end
			elseif c.form == "field" then
				n = if n > 0 then n else 14
				for i = 1, n do
					local r = c.radius * math.sqrt((i - 0.4) / n)
					add(c.at + Num.dir(i * 2.4 + c.seed) * r, c.time * Num.hash(i, c.seed), S * (0.35 + 0.65 * Num.hash(i, 4)), S * 0.17, Num.dir(i * 2.4 + c.seed) * 0.3 * r / c.radius)
				end
				c.zones = { { t0 = 0.05, at = c.at, r = c.radius, high = S, damage = c.damage, push = c.push, lift = c.lift } }
			elseif c.form == "blades" then
				n = if n > 0 then n else 7
				for i = 1, n do
					local x = (i - (n + 1) / 2) / ((n - 1) / 2)
					add(c.at + side * x * c.radius * 0.45 - c.dir * (1 - math.abs(x)) * 1.5, 0.04 * math.abs(i - (n + 1) / 2), S * (1.15 - 0.35 * math.abs(x)), S * 0.17, side * x * 0.75 - c.dir * 0.12)
				end
				c.zones = { { t0 = 0.03, at = c.at, r = c.radius, high = S, damage = c.damage, push = c.push, lift = c.lift } }
			else
				n = if n > 0 then n else 8
				add(c.at, 0, S * 1.35, S * 0.34, c.dir * 0.12)
				for i = 1, n do
					local d = Num.dir(Num.ring(i, n, c.seed, 0.5))
					add(c.at + d * S * 0.24, 0.02 + 0.05 * Num.hash(i, c.seed), S * (0.55 + 0.45 * Num.hash(i, 3)), S * 0.2, d * (0.6 + 0.3 * Num.hash(i, 6)))
				end
				for i = 1, n do
					local d = Num.dir(Num.ring(i, n, c.seed + 3, 0.8))
					add(c.at + d * S * 0.42, 0.06, S * 0.28, S * 0.11, d * 1.1)
				end
				c.zones = { { t0 = 0.02, at = c.at, r = S * 0.62, high = S * 1.4, damage = c.damage, push = c.push, lift = c.lift } }
			end
			local last = 0
			for _, x in c.list do
				last = math.max(last, x.born)
			end
			if c.form == "ring" and c.hold > 0 then
				c.stay = c.hold
			end
			c.gone = last + 0.15 + c.stay
			c.stop = c.gone + 1.2
			for _, b in c.blocks or {} do
				b.t0, b.t1 = b.at or 0.05, c.gone
			end
			c.marks, c.spots = { up = last + 0.12, down = c.gone }, { up = c.at + V3(0, S, 0), down = c.at }
			c.wishes = { { t = 0, life = last, shake = 0.9, up = 1, at = c.at, reach = 60 } }
		end,
		seat = function(c, h)
			return CFrame.new(h.from) -- stands in the cage
		end,
		draw = function(p, c, t)
			local row = c.stuff
			local earthy = row.name == "stone" or row.name == "earth"
			for i, x in c.list do
				local u = t - x.born
				if u > 0 then
					local h1, h2 = Num.hash(i, c.seed + 11), Num.hash(i, c.seed + 12)
					local k = Num.over(Num.part(u, 0, 0.13), 0.16)
					local down = Num.into(Num.part(t, c.gone + 0.25 * h1, c.gone + 0.25 * h1 + 0.45), 2)
					k *= 1 - down
					local up = (x.g.n + x.lean + V3(h1 - 0.5, 0, h2 - 0.5) * 0.16).Unit
					local name = c.names[1 + i % #c.names]
					local col = (if earthy then x.g.color:Lerp(row.color, 0.4) else row.color):Lerp(if h2 > 0.5 then row.light else row.dark, math.abs(h2 - 0.5) * 0.55)
					if k > 0.02 then
						local cf = CFrame.lookAt(x.g.p, x.g.p + (if c.form == "wall" or c.form == "stairs" then c.dir else V3(h1 - 0.5, 0.001, h2 - 0.5)))
						if c.form == "stairs" then
							local top = x.h * k
							p.e:shape("stoneblock", cf * CFrame.new(0, top / 2, 0), V3(7, math.max(top, 0.1), 3.1), col, if earthy then x.g.mat else row.mat, row.tr)
						else
							local right = up:Cross(cf.ZVector)
							right = if right.Magnitude > 0.05 then right.Unit else Vector3.xAxis
							local stand = CFrame.fromMatrix(x.g.p - up * 0.25, right, up, right:Cross(up)) * (if c.form == "wall" then CFrame.identity else A(0, h1 * 6, 0))
							grown(p, name, stand, x.w * (1 - 0.3 * down), x.h * k, col, { mat = if earthy then x.g.mat else row.mat, tr = row.tr })
							if x.h > c.size * 0.7 and i % 2 == 1 and name ~= "sword" then -- small ones at its foot
								grown(p, name, stand * CFrame.new(x.w * 0.5, 0, 0) * A(0, 1.3, -0.5), x.w * 0.42, x.h * 0.36 * k, col:Lerp(row.dark, 0.2), { mat = if earthy then x.g.mat else row.mat, tr = row.tr })
							end
						end
						local seam = 1 - Num.part(u, 0.1, 0.9)
						p.e:flat("crack_floor", Ground.frame(x.g, Vector3.zAxis, 0.09) * A(0, h1 * 6, 0), x.w * 3.4 * k, BLACK, 0.15 + 0.5 * down, { glow = 0 })
						if row.glow > 0.2 and seam > 0 then
							p.e:flat("glow_soft", Ground.frame(x.g, Vector3.zAxis, 0.12), x.w * 4, c.color, 1 - 0.55 * seam, { glow = 1, bright = 1.4 })
						end
					end
					if i % (if #c.list > 14 then 3 else 1) == 0 or i == 1 then
						local w = math.max(2, x.w * 1.6)
						p:skirt("d" .. i, x.born, x.g, w * 1.3, x.g.color:Lerp(row.dust, 0.6), 5)
						p.low = x.g.p.Y
						p:bits("b" .. i, x.born + 0.02, CFrame.new(x.g.p + V3(0, 1, 0)), V3(w, 0.5, w), 5, 22, 0.5 + 0.05 * c.size, if earthy then { bit = { "rock1", "rock2", "rock3" }, color = x.g.color, light = row.light, dark = row.dark, mat = x.g.mat, tr = 0 } else row, { life = 0.9 })
						p:bits("e" .. i, c.gone + 0.25 * h1, CFrame.new(x.g.p + V3(0, x.h * 0.4, 0)), V3(x.w, x.h * 0.7, x.w), 7, 9, 0.5 + 0.06 * c.size, if earthy then { bit = { "rock1", "rock2", "rock3" }, color = x.g.color, light = row.light, dark = row.dark, mat = x.g.mat, tr = 0 } else row, { life = 0.8 })
					end
				end
			end
			if c.form == "crown" then
				local g = c.list[1].g
				p:ring(0, g, c.size * 1.5, if row.glow > 0.2 then c.color else row.dust, 0.45)
				p:flash("up", 0, g.p + V3(0, 1.5, 0), c.size * 0.9, if row.glow > 0.2 then c.color else row.light)
				p:column("up", 0.02, g.p, c.size * 1.3, g.color:Lerp(row.dust, 0.6), { life = 0.9 })
			end
			if row.glow > 0.3 then
				p:lamp(0, c.at, c.color, 5, c.size * 3, c.gone * 0.7)
			end
			if row.name == "ice" or row.name == "frost" then
				local k = Num.out(Num.part(t, 0, 0.5)) * (1 - Num.part(t, c.gone, c.stop))
				p.e:flat("frost_floor", Ground.frame(Ground.under(c.at), Vector3.zAxis, 0.07), c.radius * 2.6 * math.max(0.3, k), WHITE, 1 - 0.75 * k, { glow = 0.2, z = 0.12 })
				p:mist("cold", if t < c.gone then 12 else 0, CFrame.new(c.at + V3(0, 0.6, 0)), V3(c.radius * 1.6, 0.4, c.radius * 1.6), 5, WHITE, 2, 0.6)
			end
		end,
	},
	topple = {
		say = "A row of tall slabs stands up and falls over one after the other. mode dominoes (the last one hits hard) or bridge (planks unroll from the caster to the aim; one can walk on it).",
		set = { mode = "dominoes", size = 11, wide = 6, time = 0.9, stay = 1.6, damage = 26, push = 30, what = "stoneblock" },
		stuff = "stone",
		marks = { "stand", "land", "last" },
		plan = function(c, s)
			local far = V3(c.at.X - s.feet.X, 0, c.at.Z - s.feet.Z).Magnitude
			c.marks, c.spots = { land = {} }, { land = {} }
			if c.mode == "bridge" then
				local n = math.max(3, math.ceil(far / 4))
				c.n, c.gap = n, far / n
				for i = 1, n do
					c.marks.land[i], c.spots.land[i] = c.time * i / n, s.feet + c.dir * c.gap * i
				end
				c.marks.stand, c.marks.last, c.spots.last = 0, c.time, c.at
				c.gone = c.time + c.stay
				c.blocks = { { cf = CFrame.lookAt(s.feet + c.dir * (far / 2 + 1), s.feet + c.dir * far) * CFrame.new(0, -0.25, 0), size = V3(c.wide, 0.5, far), t0 = c.time * 0.5, t1 = c.gone } }
			else
				local reach = c.size * 0.95
				-- every slab is taller than the one before; the gaps grow with them
				c.n = math.clamp(math.floor((far - 3) / (c.size * 0.16)), 5, 12)
				c.tall, c.way = {}, { 3 }
				local sum = 0
				for i = 1, c.n do
					c.tall[i] = c.size * (0.28 + 0.72 * ((i - 1) / (c.n - 1)) ^ 1.25)
					sum += if i < c.n then c.tall[i] else 0
				end
				for i = 1, c.n - 1 do
					c.way[i + 1] = c.way[i] + c.tall[i] / sum * (far - reach * 0.72 - 3)
				end
				c.fall = c.time / c.n
				for i = 1, c.n do
					local at = 0.4 + c.fall * i
					c.marks.land[i], c.spots.land[i] = at, s.feet + c.dir * (c.way[i] + c.tall[i] * 0.6)
				end
				c.marks.stand, c.marks.last, c.spots.last = 0.25, 0.4 + c.time + 0.12, c.at
				c.zones = { { t0 = 0.4 + c.time + 0.12, at = c.at, r = c.wide * 0.9, high = 8, damage = c.damage, push = c.push, lift = 26 }, { t0 = 0.5, t1 = 0.4 + c.time, at = function(t: number)
					return s.feet + c.dir * (3 + (far - 6) * Num.part(t, 0.5, 0.4 + c.time))
				end, r = c.wide * 0.6, high = 8, damage = c.damage * 0.5, push = c.push, along = true, dir = c.dir } }
				c.gone = 0.4 + c.time + c.stay
			end
			c.stop = c.gone + 0.9
			c.wishes = { { t = if c.mode == "bridge" then c.time else 0.4 + c.time + 0.12, life = 0.2, shake = 0.9, at = c.at, reach = 60 } }
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local down = Num.into(Num.part(t, c.gone, c.gone + 0.6), 2)
			for i = 1, c.n do
				local h = Num.hash(i, c.seed)
				local col = row.color:Lerp(if h > 0.5 then row.light else row.dark, math.abs(h - 0.5) * 0.6)
				if c.mode == "bridge" then
					local at = c.time * (i - 1) / c.n
					local k = Num.part(t, at, at + c.time / c.n * 1.7)
					if k > 0 then
						-- each plank swings over from the end of the one before
						local hinge = s.feet + c.dir * c.gap * (i - 1) + V3(0, 0.12 - down * 1.5, 0)
						local bounce = Num.over(k, 0.08)
						local cf = CFrame.lookAt(hinge, hinge + c.dir) * A(math.rad(168 * (1 - bounce)), 0, 0) * CFrame.new(0, 0, -c.gap / 2)
						p.e:shape(c.what, cf * A(0, 0, (h - 0.5) * 0.04), V3(c.wide * (0.94 + 0.1 * h), 0.45, c.gap * 0.97), col, row.mat, row.tr)
						p:skirt("p" .. i, at + c.time / c.n, Ground.under(hinge + c.dir * c.gap), 3, row.dust, 4)
					end
				else
					local up = Num.over(Num.part(t, 0.04 * i * 0.5, 0.04 * i * 0.5 + 0.2), 0.1)
					local at = 0.4 + c.fall * (i - 1)
					local base = Ground.under(s.feet + c.dir * c.way[i])
					local tall = c.tall[i]
					local gap = (c.way[i + 1] or c.way[i] + 9) - c.way[i]
					local z = 0.35 + 0.65 * tall / c.size
					-- falls until it lies on the next one; the last lies on the floor
					local rest = if i == c.n then 88 else math.clamp(90 - math.deg(math.asin(math.clamp(1.2 / gap, 0, 1))) * 0.6, 40, 84)
					local k = Num.into(Num.part(t, at, at + c.fall * (if i == c.n then 1.9 else 1.6)), 2)
					local jolt = if k >= 1 then math.exp(-(t - at - c.fall * 1.6) * 9) * math.sin((t - at) * 40) * 3 else 0
					local cf = CFrame.lookAt(base.p - V3(0, down * 3, 0), base.p - V3(0, down * 3, 0) + c.dir) * A(math.rad(-(rest * k + jolt)), 0, (h - 0.5) * 0.05)
					p.e:shape(c.what, cf * CFrame.new(0, tall / 2 * up - tall * (1 - up) * 0.5, 0.6), V3(c.wide * z * (0.9 + 0.15 * h), tall, 1.55 * z), col, row.mat, row.tr)
					-- a groove and pips on both faces: one more on every stone, so one sees at once what this is
					local wide, glow = c.wide * z * (0.9 + 0.15 * h), 0.25 + 0.75 * Num.part(t, at - 0.05, at + 0.1) * (1 - Num.part(t, at + 0.5, at + 1.1))
					local pip = row.light:Lerp(Color3.fromRGB(255, 214, 140), 0.7)
					for face = -1, 1, 2 do
						local f = cf * CFrame.new(0, tall / 2 * up - tall * (1 - up) * 0.5, 0.6 + face * 0.84 * z)
						p.e:part("Block", f, V3(wide * 0.8, 0.09 * z * 2, 0.1), row.dark, Enum.Material.SmoothPlastic, 0)
						for half = 0, 1 do
							local many = if half == 0 then math.min(i, 6) else math.max(1, math.min(i - 6, 6))
							for _, d in PIPS[many] do
								p.e:part("Cylinder", f * CFrame.new(d[1] * wide * 0.26, (if half == 0 then 1 else -1) * tall * 0.25 + d[2] * tall * 0.14, 0) * A(0, math.pi / 2, 0), V3(0.16, 0.8 * z, 0.8 * z), row.dark:Lerp(pip, glow), Enum.Material.Neon, 0)
							end
						end
					end
					p:skirt("u" .. i, 0.02 * i, base, c.wide * 0.6, base.color:Lerp(row.dust, 0.5), 5)
					if i < c.n then
						p:flash("k" .. i, at + c.fall * 1.5, base.p + c.dir * gap * 0.9 + V3(0, tall * 0.7, 0), 3.4 * z, pip)
						p:mist("k" .. i, if t > at + c.fall * 1.4 and t < at + c.fall * 1.4 + 0.16 then 40 else 0, CFrame.new(base.p + c.dir * gap * 0.6 + V3(0, 0.6, 0)), V3(c.wide * z, 0.6, gap * 0.6), 4 * z, base.color:Lerp(row.dust, 0.6), 7, 0.3)
						p:sparks("k" .. i, at + c.fall * 1.5, base.p + c.dir * gap + V3(0, tall * 0.6, 0), 7, 26, row.light)
					end
				end
			end
			if c.mode ~= "bridge" then
				local at = 0.4 + c.time + 0.12
				local g = Ground.under(c.at)
				p:ring(at, g, c.size * 1.2, row.dust, 0.45)
				p:cracks(at, g, c.size * 0.7, nil, 1.8)
				p:skirt("last", at, g, c.size * 0.8, g.color:Lerp(row.dust, 0.5), 14)
				p:stones("last", at, g, 9, c.size * 0.9, c.size * 0.6, c.size * 0.16, { bit = { "rock1", "rock2", "rock3" }, color = row.color, light = row.light, dark = row.dark, mat = row.mat, tr = 0, dust = row.dust })
				p:column("last", at + 0.02, g.p, c.size * 0.8, g.color:Lerp(row.dust, 0.6), { life = 1 })
			end
		end,
	},
}
