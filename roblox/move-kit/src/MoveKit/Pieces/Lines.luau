-- Pieces that go from here to there at once: the ray, the breath, lightning, cuts, the flying crescent, the floor that rips open.
local Kit = script.Parent.Parent
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Pen = require(Kit.Pen)
local V3, WHITE, BLACK, A = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0), CFrame.Angles

local function mouth(c: any, s: any): Vector3 -- the live spot in front of the caster's hands, or the fixed place the move named
	local r = c.byHand and s.caster and s.caster:FindFirstChild("HumanoidRootPart")
	return if r then r.Position + V3(0, 0.5, 0) + s.dir * 2.6 else c.from
end
return {
	ray = {
		say = "A thick beam of light from the hands (or from cue.mark) to the aim: loads up, breaks out, burns the spot, thins out.",
		set = { width = 4, load = 0.5, time = 1.4, damage = 7, every = 0.15, push = 14 },
		stuff = "storm",
		marks = { "out", "hit", "done" },
		plan = function(c)
			local a = c.from
			local d = c.to + V3(0, 1, 0) - a
			local free = Ground.free(a - V3(0, 2.2, 0), d.Unit, d.Magnitude)
			c.tip = a + d.Unit * free
			c.stop = c.load + c.time + 1.4
			c.marks, c.spots = { out = c.load, hit = c.load + 0.06, done = c.load + c.time }, { out = a, hit = c.tip, done = c.tip }
			c.zones = { { t0 = c.load + 0.04, t1 = c.load + c.time, every = c.every, at = a, to = c.tip, r = c.width * 0.6 + 0.5, high = c.width + 4, damage = c.damage, push = c.push, along = true, dir = Num.flat(d) } }
			c.wishes = { { t = c.load, life = c.time, shake = 0.8, back = 3, wide = 8, at = a, reach = 60 }, { t = c.load, life = 0.06, dark = 0.7, at = a, reach = 90 } }
		end,
		draw = function(p, c, t, s)
			local a = mouth(c, s)
			local b, col, W = c.tip, c.color, c.width
			local x = (b - a).Unit
			local u = t - c.load
			if u < 0 then -- load: rays come in, the ball grows and shakes
				local k = Num.part(t, 0, c.load)
				local r = W * (0.25 + 0.4 * k) * (1 + 0.08 * math.sin(t * 60))
				p.e:part("Ball", CFrame.new(a), V3(r, r, r), col:Lerp(WHITE, 0.65), Enum.Material.Neon, 0)
				for i = 1, 9 do
					local q = (t * 2.6 + Num.hash(i, c.seed)) % 1
					local d = (Num.dir(i * 2.4) + V3(0, Num.hash(i, 3) * 1.6 - 0.7, 0)).Unit
					p.e:band("spark_streak", { a + d * W * 2.6 * (1 - q), a + d * W * 2.6 * (1 - q) * 0.55 }, 0.5 * q + 0.1, col, 0.1 + 0.4 * (1 - q), { glow = 1, bright = 2 })
				end
				p.e:lamp(a, col, 3 * k, 14)
				return
			end
			local out = Num.part(u, 0, 0.06)
			local fade = Num.part(u, c.time, c.time + 0.25)
			if fade < 1 then
				local tip = a + (b - a) * out
				local w = W * Num.over(Num.part(u, 0, 0.12), 0.35) * (1 - fade) ^ 1.5
				local pts = {}
				for i = 0, 12 do
					pts[i + 1] = a:Lerp(tip, i / 12)
				end
				local function wide(m: number, fast: number): (number) -> number
					return function(k: number)
						return w * m * (0.35 + 0.65 * math.min(1, k * 7)) * (1 + 0.16 * math.sin(k * 26 - t * fast))
					end
				end
				p.e:band("glow_soft", pts, wide(1.5, 40), col, 0.6, { glow = 1, bright = 1 })
				p.e:band("energy_noise", pts, wide(1.05, 55), col, 0.05, { glow = 0.2, bright = 1.25 })
				p.e:band("glow_soft", pts, wide(0.34, 65), col:Lerp(WHITE, 0.85), 0, { glow = 0.6, bright = 1.8 })
				local side = if math.abs(x.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis
				local s1 = side:Cross(x).Unit
				local s2 = x:Cross(s1)
				local far = (b - a).Magnitude
				for q = 0, 1 do -- two threads wind round it
					local line = {}
					for i = 0, 26 do
						local k = i / 26 * out
						local an = k * far * 0.5 - t * 24 + q * math.pi
						line[i + 1] = a + x * far * k + (s1 * math.cos(an) + s2 * math.sin(an)) * w * (0.42 - 0.1 * k) * math.min(1, k * 6)
					end
					p.e:band("spark_streak", line, w * 0.1, col:Lerp(WHITE, 0.55), 0.1, { glow = 0.8, bright = 1.8 })
				end
				for i = 1, 3 do -- rings that run along
					local k = (u * 2.4 + i / 3) % 1
					p.e:flat("ring_thin", Num.face(a:Lerp(tip, k), x) * A(math.pi / 2, 0, 0), w * (1.7 + 0.9 * k), col, 0.25 + 0.6 * k, { glow = 1, bright = 1.8 })
				end
				p.e:part("Ball", CFrame.new(a), V3(1, 1, 1) * w * 0.46, col:Lerp(WHITE, 0.7), Enum.Material.Neon, 0)
				if out >= 1 then
					local r = w * (0.62 + 0.08 * math.sin(t * 70))
					p.e:part("Ball", CFrame.new(b), V3(r, r, r), col:Lerp(WHITE, 0.6), Enum.Material.Neon, 0)
					p:stream("hit", 40, Num.face(b, -x), V3(1, 1, 0.2), function()
						return { Texture = "spark_streak", Color = Pen.cs({ 0, WHITE }, { 1, col }), Size = Pen.ns({ 0, 0.7, 0.3 }, { 1, 0.1 }), Lifetime = NumberRange.new(0.2, 0.55), Speed = NumberRange.new(20, 60), SpreadAngle = Vector2.new(75, 75), Drag = 2, Acceleration = V3(0, -40, 0), EmissionDirection = Enum.NormalId.Front, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = Pen.ns({ 0, 0.9 }, { 1, 0.9 }), LightEmission = 1, Brightness = 2.4 }
					end)
					p:mist("hot", 26, CFrame.new(b), V3(2, 1, 2), W * 1.8, col:Lerp(WHITE, 0.4), 9, 0.35)
				end
				p.e:lamp(a, col, 5, 26)
				p.e:lamp(b + V3(0, 3, 0), col, 6, 34)
				p.e:lamp(a:Lerp(b, 0.5) + V3(0, 3, 0), col, 4, 30)
				local g = Ground.under(a:Lerp(b, 0.5))
				if g.hit then
					p.e:flat("glow_soft", Ground.frame(g, x), W * 2.8, col, 0.68, { long = far, glow = 1 })
				end
			end
			p:flash("out", c.load, a, W * 2.6, col)
			local g = Ground.under(b)
			if g.hit and b.Y - g.p.Y < 5 then
				p:ring(c.load + 0.06, g, W * 3, col, 0.4)
				p:cracks(c.load + 0.06, g, W * 1.9, col, c.time + 1.3)
				p:skirt("dust", c.load + 0.08, g, W * 2.1, g.color:Lerp(WHITE, 0.25), 9)
				p:stones("st", c.load + 0.1, g, 6, W * 2.8, W * 1.6, W * 0.35, { bit = { "rock1", "rock2", "rock3" }, color = g.color, light = g.color:Lerp(WHITE, 0.3), dark = g.color:Lerp(BLACK, 0.5), mat = g.mat, tr = 0, dust = g.color:Lerp(WHITE, 0.2) }, { stay = 0.7 })
			end
			p:smoke("end", c.load + c.time, b, W * 1.6, 5, Color3.new(0.3, 0.3, 0.34), 7)
		end,
	},
	breath = {
		say = "A cone blown out of the mouth or the hands: flames, frost, poison, ink, storm. Lies on whatever it reaches.",
		set = { far = 26, wide = 9, time = 1.6, damage = 5, every = 0.2, push = 8 },
		stuff = "fire",
		marks = { "done" },
		plan = function(c, s)
			c.stop = c.time + 1.5
			c.reach = Ground.free(s.feet, s.dir, c.far)
			c.tip = s.feet + s.dir * c.reach + V3(0, 2, 0)
			c.marks, c.spots = { done = c.time }, { done = c.tip }
			c.zones = { { t0 = 0.15, t1 = c.time, every = c.every, at = s.feet + V3(0, 3, 0) + s.dir, to = c.tip, r = c.wide * 0.5, cone = true, high = 8, damage = c.damage, push = c.push, along = true, dir = s.dir } }
			c.wishes = { { t = 0, life = c.time, shake = 0.35, wide = 5, back = 2, at = s.feet, reach = 50 } }
		end,
		draw = function(p, c, t, s)
			local a = mouth(c, s) - s.dir * 0.8
			local row, col = c.stuff, c.color
			local on = Num.part(t, 0, 0.12) * (1 - Num.part(t, c.time - 0.1, c.time))
			local cf = Num.face(a, c.tip - a)
			local far = c.reach
			local ang = math.deg(math.atan(c.wide / 2 / far))
			local hot = row.name == "fire" or row.name == "lava" or row.name == "storm" or row.name == "light"
			local pic = if hot then "flip_flame_4x4" else "flip_smoke_4x4"
			for q = 1, 3 do -- three rivers: a hot core, the body, slow curls at the edge
				p:stream("river" .. q, ({ 46, 60, 26 })[q] * on, cf, V3(0.5, 0.5, 0.2), function()
					local L = ({ 0.34, 0.5, 0.75 })[q]
					local w = c.wide * ({ 0.42, 0.82, 0.95 })[q]
					local grad = if hot then (if q == 1 then Pen.cs({ 0, WHITE }, { 0.5, col:Lerp(WHITE, 0.5) }, { 1, col }) elseif q == 2 then Pen.cs({ 0, col:Lerp(WHITE, 0.6) }, { 0.35, col }, { 0.8, row.dark }, { 1, Color3.new(0.12, 0.1, 0.1) }) else Pen.cs({ 0, col }, { 0.5, row.dark }, { 1, Color3.new(0.14, 0.12, 0.12) })) else Pen.cs({ 0, row.light }, { 0.4, col }, { 1, col:Lerp(row.dust, 0.5) })
					return { Texture = if q == 3 and hot then "flip_billow_4x4" else pic, Color = grad, Size = Pen.ns({ 0, w * 0.12 }, { 0.35, w * 0.5, w * 0.1 }, { 1, w, w * 0.2 }), Transparency = Pen.ns({ 0, 0.1 }, { 0.6, if hot then 0.1 else 0.3 }, { 1, 1 }), Lifetime = NumberRange.new(L * 0.8, L * 1.15), Speed = NumberRange.new(far / L * 1.15, far / L * 1.4), Drag = 1.1, SpreadAngle = Vector2.new(ang * ({ 0.4, 0.95, 1.2 })[q], ang * ({ 0.35, 0.75, 0.9 })[q]), EmissionDirection = Enum.NormalId.Front, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-140, 140), Acceleration = V3(0, if hot then 6 else -3, 0), LightEmission = if hot then ({ 0.8, 0.35, 0 })[q] else 0.15, Brightness = if hot then 2.3 else 1.2, ZOffset = if q == 1 then 1 else 0 }
				end)
			end
			if on > 0 then
				p.e:part("Ball", cf, V3(1, 1, 1.6) * (0.9 + 0.15 * math.sin(t * 50)) * on, row.light, if row.glow > 0.3 then Enum.Material.Neon else row.mat, 0)
				local pts = {}
				for i = 0, 6 do
					pts[i + 1] = a:Lerp(c.tip, i / 6 * 0.8)
				end
				p.e:band("energy_noise", pts, function(k: number)
					return (0.6 + c.wide * 0.42 * k) * (1 + 0.15 * math.sin(k * 18 - t * 50))
				end, col:Lerp(WHITE, 0.3), function(k: number)
					return 1 - on * (0.75 - 0.7 * k)
				end, { glow = if hot then 0.9 else 0.3, bright = 1.8 })
				if row.glow > 0.2 then
					p.e:lamp(a + s.dir * far * 0.35, col, 5 * on, 30)
					p.e:lamp(a + s.dir * far * 0.8, col, 5 * on, 30)
				end
				p:embers("em", 40 * on, CFrame.new(a:Lerp(c.tip, 0.6)), V3(c.wide * 0.7, 3, far * 0.7), row.light, 8)
			end
			-- what stays on the floor
			for i = 1, 5 do
				local g = Ground.under(s.feet + s.dir * far * (0.3 + 0.15 * i))
				local k = Num.part(t, 0.15 + 0.08 * i, 0.6 + 0.08 * i)
				local rest = Num.part(t, c.stop - 0.7, c.stop)
				if g.hit then
					local w = c.wide * (0.5 + 0.16 * i) * Num.out(k)
					p.e:flat(if hot then "nebula" else "frost_floor", Ground.frame(g, Num.dir(i * 1.7), 0.06 + 0.01 * i), w * 1.5, if hot then BLACK else row.light, (if hot then 0.45 else 0.35) + 0.6 * rest, { glow = if hot then 0 else 0.2, z = 0.15 })
					if hot and k > 0 then
						p:flames("rest" .. i, 7 * (1 - rest), CFrame.new(g.p), V3(w * 0.6, 0.1, w * 0.6), 2.6, col, { bare = true })
					end
				end
			end
		end,
	},
	bolt = {
		say = "Lightning out of the sky, one or several. judge = a turning ring of signs hangs over the target first.",
		set = { count = 1, gap = 0.16, spread = 7, wait = 0.3, judge = false, high = 60, size = 12, damage = 24, push = 20 },
		stuff = "storm",
		marks = { "hit", "last" },
		plan = function(c)
			c.wait = if c.judge then math.max(c.wait, 1) else c.wait
			c.marks, c.spots = { hit = {} }, { hit = {} }
			for i = 1, c.count do
				local r = if c.count == 1 then 0 else c.spread * math.sqrt((i - 1) / c.count)
				local at = Ground.under(c.at + Num.dir(i * 2.4 + c.seed) * r).p
				c.marks.hit[i], c.spots.hit[i] = c.wait + (i - 1) * c.gap, at
				table.insert(c.zones, { t0 = c.marks.hit[i], at = at, r = c.size * 0.5, high = 40, damage = c.damage, push = c.push })
				table.insert(c.wishes, { t = c.marks.hit[i], life = 0.1, shake = if i == 1 then 0.9 else 0.4, at = at, reach = 70 })
			end
			table.insert(c.wishes, { t = c.wait, life = 0.02, dark = 0.8, at = c.at, reach = 110 })
			c.marks.last, c.spots.last = c.marks.hit[c.count], c.spots.hit[c.count]
			c.stop = c.marks.last + 2.2
		end,
		draw = function(p, c, t)
			local col = c.color
			local over = c.at + V3(0, 15, 0)
			if c.judge then
				local k = Num.over(Num.part(t, 0, 0.35), 0.12) * (1 - Num.part(t, c.stop - 2, c.stop - 1.7))
				if k > 0.02 then
					local fast = Num.part(t, 0.4, c.wait)
					for q = 1, 3 do
						local cf = CFrame.new(over + V3(0, (q - 1) * 3.2 * fast, 0)) * A(0, t * (1.2 + 3 * fast) * (if q % 2 == 0 then -1 else 1), 0)
						p.e:flat(if q == 2 then "ring_thin" else "ring_runes", cf, c.size * (1.55 - 0.32 * q) * k * (1.15 - 0.15 * fast), col, 0.05 + 0.12 * q, { glow = 0.9, bright = 2 })
					end
					p.e:part("Ball", CFrame.new(over), V3(1, 1, 1) * (0.6 + 2 * fast) * k, col:Lerp(WHITE, 0.7), Enum.Material.Neon, 0)
					p.e:flat("ring_runes", Ground.frame(Ground.under(c.at), Vector3.zAxis, 0.12) * A(0, -t, 0), c.size * 1.1 * k, col, 0.35, { glow = 0.8, bright = 1.6 })
					p.e:lamp(over, col, 2 + 2 * fast, 26)
					p:embers("in", 24, CFrame.new(c.at + V3(0, 7, 0)), V3(c.size, 12, c.size), col, 9)
				end
			end
			for i, at in c.marks.hit do
				local to = c.spots.hit[i]
				local h = Num.hash(i, c.seed)
				local top = if c.judge then over else to + V3(16 * (h - 0.5), c.high, 16 * (Num.hash(i, 5) - 0.5))
				local u = t - at
				if u > -0.1 and u < 0 then -- the thin feeler that comes first
					p:bolt(at - 0.1, 0.1, top, top:Lerp(to, Num.part(u, -0.1, -0.02)), 0.25, col, { forks = 2 })
				end
				p:bolt(at, 0.3, top, to, c.size * 0.12, col, { forks = if c.count > 3 then 2 else 4, wild = 0.07, step = if c.count > 3 then 9 else 6 })
				if u >= 0 and u < 2.2 then
					local g = Ground.under(to)
					p:flash("f" .. i, at, to + V3(0, 1.5, 0), c.size * 0.85, col)
					p:ring(at, g, c.size * 0.95, col, 0.35)
					p:cracks(at, g, c.size * 0.42, col, 1.8)
					p:sparks("s" .. i, at, to + V3(0, 0.5, 0), 26, c.size * 5, col)
					p:lamp(at, to, col, 9, c.size * 3.4, 0.3)
					p:skirt("d" .. i, at + 0.02, g, c.size * 0.5, g.color:Lerp(WHITE, 0.2), 7)
					if c.count <= 3 then
						p:column("c" .. i, at + 0.02, to, c.size * 0.5, g.color:Lerp(Color3.fromRGB(150, 130, 110), 0.5), { life = 0.9 })
					end
					if u < 0.55 and c.count <= 4 then -- small arcs crawl over the floor
						for q = 1, 3 do
							local d = Num.dir(q * 2.1 + math.floor(u * 12) * 1.3 + i)
							local z = Ground.under(to + d * c.size * (0.35 + 0.4 * Num.hash(q, math.floor(u * 12)))).p
							p:bolt(at, 0.55, to + V3(0, 0.4, 0), z + V3(0, 0.3, 0), 0.22, col, { forks = 0, step = 3, wild = 0.14 })
						end
					end
				end
			end
		end,
	},
	cuts = {
		say = "Many fast cuts through one place, then a last big one. The blade itself is never seen.",
		set = { count = 10, time = 0.7, size = 13, damage = 5, last = 22, push = 34 },
		stuff = "light",
		marks = { "cut", "last" },
		plan = function(c)
			c.mid = c.at + V3(0, 3, 0)
			c.marks, c.spots = { cut = {}, last = c.time + 0.22 }, { last = c.at }
			for i = 1, c.count do
				c.marks.cut[i] = c.time * ((i - 1) / c.count) ^ 0.8
			end
			c.stop = c.time + 1.4
			c.zones = { { t0 = 0, t1 = c.time, every = c.time / math.min(6, c.count), at = c.at, r = c.size * 0.55, damage = c.damage }, { t0 = c.time + 0.22, at = c.at, r = c.size * 0.75, damage = c.last, push = c.push } }
			c.wishes = { { t = 0, life = c.time + 0.2, dark = 0.55, at = c.at, reach = 60 }, { t = c.time + 0.22, life = 0.2, shake = 1, wide = 5, at = c.at, reach = 60 } }
		end,
		draw = function(p, c, t)
			local col = c.color
			local function cut(at: number, key: string, i: number, size: number, life: number, slim: number)
				local k = (t - at) / life
				if k < 0 or k >= 1 then
					return
				end
				local a, b = Num.hash(i, c.seed) * 6.28, (Num.hash(i, c.seed + 5) - 0.5) * 1.9
				local off = V3(Num.hash(i, 1) - 0.5, Num.hash(i, 2) * 0.5 - 0.1, Num.hash(i, 3) - 0.5) * size * 0.35
				local cf = CFrame.new(c.mid + off) * A(0, a, 0) * A(0, 0, b)
				-- a bow through the air: the light runs along it once
				local pts, n = {}, 11
				for q = 0, n do
					local w = (q / n - 0.5) * 2.1
					pts[q + 1] = (cf * CFrame.new(math.sin(w) * size * 0.72, 0, (1 - math.cos(w)) * size * 0.55)).Position
				end
				local run = Num.out(k / 0.45, 2)
				local thin = 1 - Num.part(k, 0.25, 1) ^ 0.8
				local function see(edge: number): (number) -> number
					return function(q: number)
						return if q > run then 1 else math.min(1, edge + Num.part(k, 0.35, 1) + 0.5 * Num.part(run - q, 0.5, 1))
					end
				end
				local function wide(m: number): (number) -> number
					return function(q: number)
						return size * m * slim * math.sin(math.clamp(q, 0.02, 0.98) * math.pi) ^ 0.7 * thin
					end
				end
				p.e:band("glow_soft", pts, wide(0.2), col, see(0.55), { glow = 1, bright = 1.4 })
				p.e:band("spark_streak", pts, wide(0.13), col, see(0), { glow = 0.6, bright = 1.8 })
				p.e:band("spark_streak", pts, wide(0.05), WHITE, see(0), { glow = 1, bright = 2.2 })
			end
			for i, at in c.marks.cut do
				cut(at, "c" .. i, i, c.size * (0.8 + 0.5 * Num.hash(i, 9)), 0.24, 1)
				p:sparks("s" .. i, at + 0.03, c.mid, 5, 40, col, Num.dir(i * 2.4))
			end
			local L = c.time + 0.22
			for q = 1, 2 do
				cut(L, "l" .. q, 40 + q, c.size * 1.6, 0.45, 0.5) -- long and thin: a broad one burns out to a white sheet
			end
			p:flash("last", L, c.mid, c.size * 0.9, col)
			p:ring(L, Ground.under(c.at), c.size * 1.2, col, 0.4)
			p:sparks("last", L, c.mid, 40, 75, col)
			p:lamp(L, c.at, col, 7, c.size * 2.4, 0.4)
			local g = Ground.under(c.at)
			for q = 1, 4 do -- the floor keeps the cuts
				local u = Num.part(t, L, L + 0.05) * (1 - Num.part(t, c.stop - 0.5, c.stop))
				if u > 0 and g.hit then
					local d = Num.dir(q * 0.8 + c.seed)
					local z = Ground.frame(g, d, 0.1) * CFrame.new((q - 2.5) * c.size * 0.12, 0, 0)
					p.e:flat("spark_streak", z * A(0, math.pi / 2, 0), c.size * 1.3, BLACK, 1 - 0.85 * u, { long = 0.9, glow = 0 })
					p.e:flat("spark_streak", z * A(0, math.pi / 2, 0) * CFrame.new(0, 0.04, 0), c.size * 1.2, col, 1 - u * (1 - Num.part(t, L, L + 0.7)), { long = 0.6, glow = 1, bright = 2.4, z = 0.2 })
				end
			end
		end,
	},
	crescent = {
		say = "A blade of light that flies over the floor and cuts a furrow. Upright, level or slanted (tilt in degrees).",
		set = { size = 10, speed = 70, tilt = 78, damage = 22, push = 30, count = 1, gap = 0.18, through = true },
		stuff = "storm",
		marks = { "go", "land" },
		plan = function(c, s)
			local d = c.to - c.from
			local far = Vector3.new(d.X, 0, d.Z).Magnitude + 8
			far = Ground.free(s.feet, c.dir, far)
			c.far, c.time = far, far / c.speed
			c.marks, c.spots = { go = 0, land = {} }, { land = {} }
			for i = 1, c.count do
				local at = (i - 1) * c.gap
				c.marks.land[i], c.spots.land[i] = at + c.time, Ground.under(s.feet + c.dir * far).p
				table.insert(c.zones, { t0 = at + 0.02, t1 = at + c.time, at = function(t: number)
					return s.feet + V3(0, 3, 0) + c.dir * (2 + (far - 2) * Num.part(t, at, at + c.time))
				end, r = c.size * 0.42, high = 9, damage = c.damage, push = c.push, along = true, dir = c.dir })
			end
			c.stop = (c.count - 1) * c.gap + c.time + 1.4
			c.wishes = { { t = 0, life = c.time, shake = 0.5, at = s.feet, reach = 50 } }
		end,
		draw = function(p, c, t, s)
			local col = c.color
			for i = 1, c.count do
				local at = (i - 1) * c.gap
				local k = (t - at) / c.time
				if k >= 0 and k < 1.12 then
					local tilt = math.rad(if i % 2 == 0 then -c.tilt else c.tilt)
					local size = c.size * Num.over(Num.part(t, at, at + 0.1), 0.15) * (1 - Num.part(k, 1, 1.12))
					for ghost = 0, 3 do -- the blade is one piece; three pale ones hang behind it
						local pos = s.feet + V3(0, 0.36 * c.size + 0.4, 0) + c.dir * (2 + (c.far - 2) * math.min(1, k) - ghost * 1.5)
						local cf = Num.face(pos, c.dir) * A(0, 0, tilt)
						local z = size * (1 - 0.07 * ghost)
						if ghost == 0 then
							p.e:shape("sickle", cf, V3(z * 1.12, z * 1.6, z * 1.12), col, Enum.Material.Neon, 0)
							p.e:shape("sickle", cf * CFrame.new(0, 0, -0.012 * z), V3(z * 1.05, z * 2.6, z * 0.98), col:Lerp(WHITE, 0.85), Enum.Material.Neon, 0)
							p.e:flat("glow_soft", cf, z * 1.7, col, 0.45, { long = z * 1.3, glow = 1, bright = 1.2 })
							p.e:lamp(pos, col, 6, 26)
						else
							p.e:shape("sickle", cf, V3(z * 1.12, z * 0.6, z * 1.12), col, Enum.Material.Neon, 0.35 + 0.18 * ghost)
						end
					end
					for q = -1, 1, 2 do -- the two tips draw lines in the air
						local tip = Num.face(s.feet + V3(0, 0.36 * c.size + 0.4, 0) + c.dir * (2 + (c.far - 2) * math.min(1, k)), c.dir) * A(0, 0, tilt) * CFrame.new(q * size * 0.55, 0, size * 0.4)
						p.e:band("spark_streak", { tip.Position, tip.Position - c.dir * math.min(9, 2 + c.far * k) }, 0.5, col:Lerp(WHITE, 0.3), 0.25, { glow = 0.8, bright = 1.6 })
					end
					local g = Ground.under(s.feet + c.dir * (2 + (c.far - 2) * math.min(1, k)))
					p:stream("cut" .. i, 90, Num.face(g.p + V3(0, 0.3, 0), V3(0, 1, 0) - c.dir * 0.6), V3(1.5, 0.1, 1.5), function()
						return { Texture = "spark_streak", Color = Pen.cs({ 0, WHITE }, { 1, col }), Size = Pen.ns({ 0, 0.6, 0.3 }, { 1, 0.05 }), Lifetime = NumberRange.new(0.2, 0.6), Speed = NumberRange.new(14, 46), SpreadAngle = Vector2.new(40, 40), Acceleration = V3(0, -70, 0), EmissionDirection = Enum.NormalId.Front, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = Pen.ns({ 0, 0.8 }, { 1, 0.8 }), LightEmission = 1, Brightness = 2.4 }
					end)
					p:mist("dust" .. i, 60, CFrame.new(g.p + V3(0, 0.8, 0)), V3(3, 0.5, 3), 4.5, g.color:Lerp(WHITE, 0.3), 5, 0.35)
				end
			end
			-- the furrow
			local run = math.min(1, t / c.time)
			local n = math.max(3, math.floor(c.far / 6))
			local gone = Num.part(t, c.stop - 0.6, c.stop)
			for q = 1, n do
				local at = (q - 0.5) / n
				if at < run then
					local g = Ground.under(s.feet + c.dir * (2 + (c.far - 2) * at))
					local cool = Num.part(t, at * c.time, at * c.time + 0.8)
					local cf = Ground.frame(g, c.dir, 0.09)
					p.e:flat("spark_streak", cf * A(0, math.pi / 2, 0), c.far / n * 1.35, BLACK, 0.1 + 0.9 * gone, { long = 1.5, glow = 0 })
					p.e:flat("spark_streak", cf * A(0, math.pi / 2, 0) * CFrame.new(0, 0.04, 0), c.far / n * 1.3, col, cool, { long = 1.1, glow = 1, bright = 2.6, z = 0.2 })
				end
			end
			for i, at in c.marks.land do
				p:flash("land" .. i, at, c.spots.land[i] + V3(0, 3, 0), c.size * 0.7, col)
			end
		end,
	},
	rip = {
		say = "The floor tears open from the caster to the aim, light or fire comes up out of the gap, then it closes again.",
		set = { wide = 5, time = 0.45, stay = 1.4, damage = 24, lift = 46, long = 0 },
		stuff = "lava",
		marks = { "open", "shut" },
		plan = function(c, s)
			local far = (V3(c.to.X, 0, c.to.Z) - V3(s.feet.X, 0, s.feet.Z)).Magnitude + 5
			c.far = Ground.free(s.feet, c.dir, if c.long > 0 then c.long else far)
			c.stop = c.time + c.stay + 1.1
			c.marks, c.spots = { open = c.time, shut = c.time + c.stay + 0.35 }, { open = c.at, shut = c.at }
			c.zones = { { t0 = 0.05, t1 = c.time, at = function(t: number)
				return s.feet + c.dir * (3 + (c.far - 3) * t / c.time)
			end, r = c.wide * 0.9, high = 8, damage = c.damage, lift = c.lift, push = 8 }, { t0 = c.time, t1 = c.time + c.stay, every = 0.4, at = s.feet + c.dir * 4, to = s.feet + c.dir * c.far, r = c.wide * 0.5, high = 5, damage = c.damage * 0.25 } }
			c.wishes = { { t = 0, life = c.time, shake = 1, up = 2, at = c.at, reach = 60 }, { t = c.time + c.stay + 0.3, life = 0.1, shake = 0.6, at = c.at, reach = 50 } }
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local hot = if row.name == "lava" then row.light else c.color
			local side = c.dir:Cross(Vector3.yAxis)
			local n = math.max(5, math.floor(c.far / 3.2))
			local shut = Num.into(Num.part(t, c.time + c.stay, c.time + c.stay + 0.35), 2)
			local mid, pts = {}, {}
			for i = 0, n do
				local k = i / n
				local bend = (Num.hash(i, c.seed) - 0.5) * c.wide * 0.7 * math.min(1, k * 4)
				mid[i] = s.feet + c.dir * (3 + (c.far - 3) * k) + side * bend
			end
			for i = 0, n do
				local born = c.time * i / n
				local open = Num.over(Num.part(t, born, born + 0.14), 0.15) * (1 - shut)
				local w = c.wide * (0.35 + 0.65 * math.sin(math.min(1, i / n * 1.15 + 0.08) * math.pi) ^ 0.5) * open
				pts[i] = w
				if i < n and t > born then
					local a, b = mid[i], mid[i + 1]
					local w2 = w
					local g = Ground.under((a + b) / 2)
					local cf = Ground.frame(g, b - a, 0.09)
					local long = (b - a).Magnitude * 1.25
					p.e:flat("glow_soft", cf, w2 * 2.1, BLACK, 0.05, { long = long * 1.9, glow = 0 })
					p.e:flat("disc_solid", cf, w2 * 0.95, g.color:Lerp(BLACK, 0.85), 0.1, { long = long * 1.2, glow = 0 })
					if row.glow > 0.2 then
						local beat = 0.8 + 0.2 * math.sin(t * 13 + i * 1.7)
						p.e:flat("nebula", cf * CFrame.new(0, 0.03, 0), w2 * 1.05, hot, 1 - 0.95 * open * beat, { long = long * 1.35, glow = 0.7, bright = 2.6, z = 0.2 })
						p.e:flat("glow_soft", cf * CFrame.new(0, 0.05, 0), w2 * 0.8, hot:Lerp(WHITE, 0.55), 1 - 0.75 * open * beat, { long = long * 1.3, glow = 1, bright = 2.2, z = 0.25 })
					end
					for _, q in { -1, 1 } do -- the edges stand up
						local h = Num.hash(i * 2 + q, c.seed + 6)
						local lean = math.rad(24 + 34 * h) * open
						local pos = g.p + side * q * (w2 * 0.55 + 0.9) + V3(0, 0.55 * open * (0.7 + h), 0)
						if open > 0.02 then
							p.e:shape("slab", CFrame.lookAt(pos, pos + c.dir) * A(0, (h - 0.5) * 0.8, lean * q), V3(1.5 + 0.9 * h, 1.2 + h, long * 0.62), g.color:Lerp(BLACK, 0.12 + 0.2 * h), g.mat, 0)
						end
					end
					p:burst("pop" .. i, born, 1, CFrame.new(g.p + V3(0, 2.6 + 0.6 * i % 2, 0)), nil, function()
						local S = c.wide * 1.25
						return { Texture = "flip_blast_4x4", Color = if row.glow > 0.2 then Pen.cs({ 0, WHITE }, { 0.18, hot }, { 0.4, row.dust }, { 1, row.dust:Lerp(BLACK, 0.4) }) else ColorSequence.new(g.color:Lerp(row.dust, 0.6)), Size = Pen.ns({ 0, S * 0.4 }, { 0.2, S * 0.75 }, { 1, S * 0.8 }), Transparency = Pen.ns({ 0, 0 }, { 0.8, 0.1 }, { 1, 1 }), Lifetime = NumberRange.new(0.85), Speed = NumberRange.new(0), Rotation = NumberRange.new(-10, 10), Brightness = 1.4 }
					end)
				end
			end
			if row.glow > 0.2 and t > 0.1 and shut < 0.5 then
				local reach = math.min(1, t / c.time)
				for q = 1, 3 do
					local z = mid[math.floor(n * reach * q / 3.4)]
					p:flames("up" .. q, 20, CFrame.new(z), V3(c.wide * 0.4, 0.2, c.wide * 0.5), 6 + 2 * q % 3, hot)
					p.e:lamp(z + V3(0, 7, 0), hot, 5, 26)
				end
				p:embers("em", 50, Num.face(mid[math.floor(n / 2)] + V3(0, 1, 0), c.dir), V3(c.wide, 1, c.far * reach), hot, 16)
			end
			p:stones("st", c.time * 0.5, Ground.under(mid[math.floor(n / 2)]), 9, c.far * 0.4, 9, 2.4, { bit = { "rock1", "rock2", "rock3" }, color = Ground.under(c.at).color, light = row.dust, dark = BLACK, mat = Enum.Material.Slate, tr = 0, dust = row.dust })
			for i = 1, 5 do
				local g = Ground.under(mid[math.floor(n * i / 5)])
				p:skirt("sh" .. i, c.time + c.stay + 0.33, g, 4, g.color:Lerp(WHITE, 0.3), 4)
			end
		end,
	},
}
