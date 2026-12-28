-- Pieces of air, light and place: the whirlwind, the gate, the dash, weather, the aura, a body on fire.
local Kit = script.Parent.Parent
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Pen = require(Kit.Pen)
local V3, WHITE, BLACK, A = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0), CFrame.Angles
local function rootOf(m: any): BasePart?
	return m and m.Parent and m:FindFirstChild("HumanoidRootPart")
end
return {
	vortex = {
		say = "A whirlwind that walks from the caster to the aim (or stands there: still). Whoever it takes goes round inside and is thrown out on top.",
		set = { radius = 6, tall = 22, time = 2.8, damage = 5, hold = 1.7, last = 14, still = false, bits = 14 },
		stuff = "stone",
		marks = { "caught", "done" },
		plan = function(c, s)
			c.stop = c.time + 1
			c.where = function(t: number): Vector3
				if c.still then
					return c.at
				end
				local k = Num.part(t, 0.1, c.time * 0.8)
				local d = c.at + c.dir * 5 - (s.feet + c.dir * 6)
				return s.feet + c.dir * 6 + d * (k * (2 - k)) + c.dir:Cross(Vector3.yAxis) * math.sin(k * 7) * 2.2
			end
			c.seats = 4
			c.marks, c.spots = { done = c.time }, { done = c.at }
			c.zones = { { t0 = 0.15, t1 = c.time * 0.7, at = c.where, r = c.radius * 0.85, high = c.tall * 0.6, damage = c.damage, hold = c.hold, mark = "caught", after = c.last, throw = 44, throwup = 40 } }
			c.wishes = { { t = 0, life = c.time, shake = 0.22, up = 2, back = 3, at = c.at, reach = 60 } }
		end,
		seat = function(c, h, k)
			local z = c.where(math.min(c.time, h.t + k))
			local q = Num.soft(k / h.life)
			local a = h.seat * 2.1 + k * 8.5
			local r = c.radius * (0.35 + 0.45 * q)
			local g = Ground.under(z)
			local goal = g.p + Num.dir(a) * r + V3(0, 3 + c.tall * 0.62 * q, 0)
			return CFrame.lookAt(h.from:Lerp(goal, Num.part(k, 0, 0.22)), goal + V3(-math.sin(a), 0.1, math.cos(a)) * 4) * A(k * 5, 0, k * 3)
		end,
		draw = function(p, c, t)
			local row = c.stuff
			local g = Ground.under(c.where(math.min(t, c.time)))
			local up = Num.over(Num.part(t, 0, 0.45), 0.05)
			local gone = Num.part(t, c.time - 0.1, c.time + 0.5)
			local H, R = c.tall * up, c.radius * (1 + 0.4 * gone)
			local col = if row.glow > 0.3 then c.color else row.dust
			local function spine(k: number): Vector3 -- it bends like a rope
				return g.p + V3(math.sin(t * 2.3 + k * 3.1) * 2.1 * k, H * k, math.cos(t * 1.9 + k * 2.6) * 2.1 * k)
			end
			local function wide(k: number): number
				return R * (0.22 + 0.2 * k + 0.72 * k ^ 1.7)
			end
			if gone < 1 then
				for q = 1, 6 do -- threads that climb
					local pts = {}
					for i = 0, 16 do
						local k = i / 16
						local a = q * 1.047 - t * 9.5 + k * 9
						pts[i + 1] = spine(k) + Num.dir(a) * wide(k)
					end
					p.e:band("band_fire", pts, function(k: number)
						return R * (0.18 + 0.42 * k)
					end, col:Lerp(if q % 2 == 0 then WHITE else row.dark, 0.25), function(k: number)
						return 1 - (0.8 - 0.35 * k) * (1 - gone) * math.min(1, k * 9)
					end, { glow = if row.glow > 0.3 then 0.6 else 0, bright = 1.15 })
				end
				for i = 1, 7 do -- slices of dust that turn
					local k = (i - 0.4) / 7
					local r = wide(k) * 2.1
					p.e:flat("whirl", CFrame.new(spine(k)) * A(math.sin(t * 2 + i) * 0.12, -t * (9 - 4 * k) + i, math.cos(t * 2 + i) * 0.12), r, col:Lerp(row.dark, 0.25), 0.45 + 0.5 * gone, { glow = if row.glow > 0.3 then 0.6 else 0 })
				end
				for i = 1, c.bits do -- what it has torn out
					local h = Num.hash(i, c.seed)
					local k = (t * (0.24 + 0.2 * h) + h) % 1
					local a = i * 2.4 - t * (7.5 - 3 * k)
					p.e:shape(row.bit[1 + i % #row.bit], CFrame.new(spine(k) + Num.dir(a) * wide(k) * (1 + 0.25 * h)) * A(t * 6 + i, t * 5, i), (0.6 + 1.3 * h * h) * up * (1 - gone), row.color:Lerp(row.dark, h * 0.4), row.mat, row.tr)
				end
			end
			local on = if t < c.time - 0.1 then 1 else 0
			p:stream("wall", 44 * on, CFrame.new(g.p + V3(0, H * 0.35, 0)), V3(R * 0.9, H * 0.7, R * 0.9), function()
				return { Texture = "flip_smoke_4x4", Color = ColorSequence.new(col:Lerp(row.dark, 0.2)), Size = Pen.ns({ 0, R * 0.25 }, { 0.4, R * 0.5 }, { 1, R * 0.7 }), Transparency = Pen.ns({ 0, 1 }, { 0.2, 0.55 }, { 0.7, 0.65 }, { 1, 1 }), Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(8, 16), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-220, -120), Squash = Pen.ns({ 0, -0.3 }, { 1, -0.3 }) }
			end)
			p:stream("foot", 34 * on, CFrame.new(g.p + V3(0, 0.8, 0)), V3(R * 0.8, 0.4, R * 0.8), function()
				return { Texture = "flip_billow_4x4", Color = ColorSequence.new(g.color:Lerp(row.dust, 0.5)), Size = Pen.ns({ 0, 0.8 }, { 0.4, 1.9 }, { 1, 2.6 }), Transparency = Pen.ns({ 0, 0.1 }, { 0.6, 0.3 }, { 1, 1 }), Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(12, 22), SpreadAngle = Vector2.new(85, 85), Drag = 3, Squash = Pen.ns({ 0, -0.4 }, { 1, -0.4 }) }
			end)
			p.e:flat("whirl", Ground.frame(g, Vector3.zAxis, 0.1) * A(0, -t * 6, 0), R * 2.6 * up, row.dark, 0.35 + 0.65 * gone, { glow = 0 })
			if row.glow > 0.3 then
				p.e:lamp(g.p + V3(0, H * 0.4, 0), c.color, 5 * up * (1 - gone), 34)
				p:embers("em", 40 * on, CFrame.new(g.p + V3(0, H * 0.5, 0)), V3(R * 2, H, R * 2), c.color, 14)
			end
			if row.name == "fire" then
				p:flames("fire", 34 * on, CFrame.new(g.p + V3(0, 0.3, 0)), V3(R, 0.4, R), 9, c.color)
			end
			p:bits("end", c.time, CFrame.new(spine(0.6)), V3(R, H * 0.6, R), 12, 26, 1, row, { life = 1 })
		end,
	},
	rift = {
		say = "A gate: a black hole with a turning rim, upright, on the floor or hanging in the sky (lie). Other cues can come out of it (from = rift.open).",
		set = { size = 9, time = 2.4, lie = "up", high = 5, damage = 0, pull = 0 },
		stuff = "shadow",
		marks = { "open", "shut" },
		plan = function(c, s)
			c.stop = c.time + 0.5
			c.mid = if c.lie == "floor" then Ground.under(c.at).p + V3(0, 0.15, 0) else Ground.under(c.at).p + V3(0, if c.lie == "sky" then math.max(18, c.high) else c.size * 0.5 + 0.6, 0)
			c.marks, c.spots = { open = 0.3, shut = c.time }, { open = c.mid, shut = c.mid }
			if c.damage > 0 or c.pull > 0 then
				c.zones = { { t0 = 0.3, t1 = c.time, every = 0.25, at = c.at, r = c.size * 0.9, high = 10, damage = c.damage, push = if c.pull > 0 then c.pull else nil, pull = true, lift = 6, soft = true } }
			end
			c.wishes = { { t = 0.05, life = 0.15, shake = 0.35, at = c.at, reach = 50 } }
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local col = if row.glow > 0.3 and row.name ~= "shadow" then c.color else row.light
			local k = Num.over(Num.part(t, 0, 0.3), 0.14) * (1 - Num.into(Num.part(t, c.time, c.time + 0.28), 2))
			local R = c.size * k
			local cf = if c.lie == "up" then CFrame.lookAt(c.mid, c.mid - s.dir) * A(math.pi / 2, 0, 0) else CFrame.new(c.mid)
			if R > 0.15 then
				p.e:flat("glow_soft", cf * CFrame.new(0, -0.1, 0), R * 2.1, col, 0.45, { glow = 1, bright = 1.3 })
				p.e:flat("disc_solid", cf, R * 0.93, Color3.new(0.015, 0.01, 0.03), 0, { glow = 0, z = 0.1 })
				for q = 1, 3 do -- deeper and deeper
					p.e:flat("whirl", cf * CFrame.new(0, -0.35 * q, 0) * A(0, t * (1.4 + q) * 1.2, 0), R * (0.98 - 0.2 * q), col:Lerp(BLACK, 0.12 * q), 0.25 + 0.12 * q, { glow = 0.8, bright = 1.4, z = 0.2 + 0.1 * q })
				end
				p.e:flat("star_field", cf * A(0, -t * 0.3, 0), R * 0.8, WHITE, 0.35, { glow = 1, z = 0.45 })
				for q = 1, 3 do -- a rim that licks
					local pts = {}
					for i = 0, 30 do
						local a = i / 30 * 6.283 + t * (2.4 - q) + q
						local r = R * 0.5 * (0.97 + 0.045 * math.sin(a * 5 + t * 9 + q * 2) + 0.03 * math.sin(a * 9 - t * 13))
						pts[i + 1] = cf * V3(math.cos(a) * r, 0.05 * q, math.sin(a) * r)
					end
					p.e:band(if q == 1 then "band_fire" else "band_soft", pts, R * ({ 0.2, 0.025, 0.11 })[q], if q == 2 then WHITE else col, ({ 0, 0, 0.45 })[q], { glow = 0.8, bright = ({ 1.8, 2.6, 1.4 })[q], z = 0.3 })
				end
				p.e:lamp(c.mid - s.dir * 3 + V3(0, 1, 0), col, 4 * k, c.size * 2.8)
			end
			p:stream("in", if t < c.time then 26 else 0, cf, V3(c.size * 1.5, 0.5, c.size * 1.5), function()
				return { Texture = "spark_streak", Color = Pen.cs({ 0, col }, { 1, WHITE }), Size = Pen.ns({ 0, 0.1 }, { 0.5, 0.45, 0.2 }, { 1, 0 }), Lifetime = NumberRange.new(0.4, 0.9), Speed = NumberRange.new(2, 8), SpreadAngle = Vector2.new(180, 180), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = Pen.ns({ 0, 0.8 }, { 1, 0.8 }), LightEmission = 1, Brightness = 2.2 }
			end)
			p:flash("open", 0, c.mid, c.size * 0.8, col)
			p:flash("shut", c.time + 0.25, c.mid, c.size * 0.6, col)
			if c.lie == "floor" then
				p:cracks(0, Ground.under(c.at), c.size * 0.85, col, c.stop)
			end
		end,
	},
	well = {
		say = "A black star that swallows light: draws everybody in, holds the nearest in a circle round it, then bursts (mark burst).",
		set = { radius = 17, size = 5, high = 7, time = 2.6, pull = 20, damage = 3, every = 0.3, hold = 1.5, last = 26, throw = 62 },
		stuff = "shadow",
		marks = { "open", "caught", "burst" },
		plan = function(c)
			c.stop = c.time + 1.4
			c.mid = Ground.under(c.at).p + V3(0, c.high, 0)
			c.seats = 5
			c.marks, c.spots = { open = 0.35, burst = c.time }, { open = c.mid, burst = c.mid }
			c.zones = {
				{ t0 = 0.3, t1 = c.time - c.hold - 0.05, every = c.every, at = c.at, r = c.radius, high = 18, damage = c.damage, push = c.pull, pull = true, lift = 7, soft = true },
				{ t0 = c.time - c.hold, t1 = c.time - c.hold + 0.12, at = c.at, r = c.radius * 0.62, high = 18, hold = c.hold, till = true, mark = "caught", after = c.last, throw = c.throw, throwup = 30 },
				{ t0 = c.time, at = c.at, r = c.radius * 0.9, high = 18, damage = c.last * 0.5, push = c.throw * 0.7, lift = 30 },
			}
			c.wishes = { { t = 0.2, life = c.time - 0.3, shake = 0.2, wide = -5, dark = 0.35, at = c.at, reach = 70 }, { t = c.time, life = 0.3, shake = 1.3, wide = 9, at = c.at, reach = 90 } }
		end,
		seat = function(c, h, k)
			local q = Num.part(k, 0, h.life)
			local a = h.seat * 2.4 + k * (3 + 5 * q)
			local goal = c.mid + Num.dir(a) * c.size * (1.5 - 0.75 * q) + V3(0, math.sin(a * 0.7) * 1.4, 0)
			return CFrame.lookAt(h.from:Lerp(goal, Num.soft(Num.part(k, 0, 0.4))), c.mid) * A(math.rad(70) * q, 0, k * 2)
		end,
		draw = function(p, c, t)
			local col = if c.stuff.name == "shadow" then c.stuff.light else c.color
			local g = Ground.under(c.at)
			local late = Num.part(t, c.time - 0.3, c.time)
			local k = Num.over(Num.part(t, 0, 0.35), 0.1) * (1 - 0.72 * Num.into(late, 2)) * (if t > c.time then 0 else 1)
			local S = c.size * k * (1 + 0.03 * math.sin(t * 23))
			if S > 0.1 then
				p.e:part("Ball", CFrame.new(c.mid), V3(1, 1, 1) * S, Color3.new(0.008, 0.004, 0.016), Enum.Material.SmoothPlastic, 0)
				p.e:part("Ball", CFrame.new(c.mid), V3(1, 1, 1) * S * 1.07, col, Enum.Material.ForceField, 0.72)
				local lie = CFrame.new(c.mid) * A(0.36, 0, 0.2)
				for q = 1, 3 do -- the disc of light that falls in, one arm faster than the other
					p.e:flat("whirl", lie * CFrame.new(0, 0.05 * q, 0) * A(0, t * (1.7 + 1.6 * q), 0), S * (4.4 - 0.75 * q), if q == 3 then col:Lerp(WHITE, 0.6) else col, 0.12 + 0.12 * (3 - q), { glow = 1, bright = 1.9 })
				end
				p.e:flat("ring_wave", lie * A(0, -t, 0), S * 2.5, col:Lerp(WHITE, 0.45), 0.1, { glow = 1, bright = 2.2, z = 0.2 })
				p.e:flat("glow_soft", lie, S * 5, col, 0.62, { glow = 1 })
				for i = 1, 10 do -- threads of light that are drawn in
					local z = (t * 0.9 + Num.hash(i, c.seed)) % 1
					local pts = {}
					for w = 0, 6 do
						local u = math.min(1, z + w * 0.055)
						pts[w + 1] = c.mid + Num.dir(i * 2.4 + u * 5) * c.radius * 0.75 * (1 - u) ^ 1.3 + V3(0, (Num.hash(i, 5) - 0.5) * 9 * (1 - u), 0)
					end
					p.e:band("spark_streak", pts, 0.55 * k, col:Lerp(WHITE, 0.3), function(w: number)
						return 1 - 0.85 * w * math.min(1, z * 5)
					end, { glow = 1, bright = 1.9 })
				end
				for i = 1, 14 do -- the floor comes up in pieces
					local z = (t * 0.42 + Num.hash(i, c.seed + 2)) % 1
					local h = Num.hash(i, 9)
					local pos = g.p + Num.dir(i * 2.4 + z * 4) * c.radius * (0.3 + 0.6 * h) * (1 - z) + V3(0, c.high * z ^ 1.6, 0)
					p.e:shape(({ "rock1", "rock2", "rock3" })[1 + i % 3], CFrame.new(pos) * A(t * 2 + i, t * 1.7, i), (0.45 + 1.1 * h) * math.min(1, z * 6) * (1 - 0.6 * z) * k, g.color:Lerp(BLACK, 0.2), g.mat, 0)
				end
				p.e:lamp(c.mid, col, 5 * k, 34)
			end
			local on = if t < c.time - 0.2 then 1 else 0
			p:stream("suck", 50 * on, CFrame.new(g.p + V3(0, 0.6, 0)), V3(c.radius * 1.5, 0.3, c.radius * 1.5), function()
				return { Texture = "flip_smoke_4x4", Color = ColorSequence.new(g.color:Lerp(col, 0.35)), Size = Pen.ns({ 0, 0.8 }, { 1, 2 }), Transparency = Pen.ns({ 0, 1 }, { 0.3, 0.5 }, { 1, 1 }), Lifetime = NumberRange.new(0.6, 1), Speed = NumberRange.new(3, 9), Acceleration = V3(0, 9, 0) }
			end)
			p.e:flat("whirl", Ground.frame(g, Vector3.zAxis, 0.1) * A(0, t * 1.6, 0), c.radius * 1.9 * math.min(1, k + 0.02), c.stuff.dark, 0.3 + 0.7 * (1 - on), { glow = 0 })
			p:ring(0, g, c.radius * 0.7, col, 0.4)
			p:flash("burst", c.time, c.mid, c.size * 2.6, col)
			p:ring(c.time, g, c.radius * 1.5, col, 0.5)
			p:cracks(c.time, g, c.radius * 0.6, col, 1.2)
			p:skirt("burst", c.time, g, c.radius * 0.7, g.color:Lerp(WHITE, 0.25), 14)
			p:stones("burst", c.time, g, 12, c.radius * 1.1, c.radius * 0.5, c.size * 0.26, { bit = { "rock1", "rock2", "rock3" }, color = g.color, light = WHITE, dark = BLACK, mat = g.mat, tr = 0, dust = c.stuff.dust })
			p:sparks("burst", c.time, c.mid, 44, 90, col, nil, 180)
			p:burst("shell", c.time, 1, CFrame.new(c.mid), nil, function()
				return { Texture = "ring_thin", Color = ColorSequence.new(col:Lerp(WHITE, 0.4)), Size = Pen.ns({ 0, c.size * 0.4 }, { 1, c.radius * 1.2 }), Transparency = Pen.ns({ 0, 0 }, { 1, 1 }), Lifetime = NumberRange.new(0.4), Speed = NumberRange.new(0), LightEmission = 1, Brightness = 2 }
			end)
		end,
	},
	scatter = {
		say = "Light the pieces fly away and roll down: petals, leaves, paper, coins, notes, splinters. way: burst (all round), fountain (up), whirl (round a place), rain of them = weather.",
		set = { what = "petal", count = 34, way = "burst", size = 1, speed = 26, time = 1.8, radius = 6, rainbow = false },
		stuff = "flower",
		marks = { "off" },
		plan = function(c)
			c.stop = c.time + 1
			c.marks = { off = c.time }
		end,
		draw = function(p, c, t)
			local g = Ground.under(c.at)
			local base = if c.at.Y - g.p.Y > 2 then c.at else g.p + V3(0, 2.6, 0)
			for i = 1, c.count do
				local h, h2, h3 = Num.hash(i, c.seed), Num.hash(i, c.seed + 1), Num.hash(i, c.seed + 2)
				local life = (c.time + 0.9) * (0.65 + 0.35 * h)
				local see = math.min(1, t * 14, (life - t) * 4)
				if see > 0 then
					local col = if c.rainbow then Color3.fromHSV((h + i * 0.13) % 1, 0.55, 1) else c.stuff.color:Lerp(c.stuff.light, h2)
					local pos
					local a = i * 2.4 + h
					if c.way == "whirl" then
						local w = a + t * (4 - 1.6 * h)
						pos = g.p + Num.dir(w) * c.radius * (0.5 + 0.6 * h2) * Num.soft(t / 0.4) + V3(0, 1 + 7 * h3 * Num.soft(t / 0.6) + 1.2 * math.sin(t * 3 + i), 0)
					else
						local up = c.way == "fountain"
						local drag = 2.2
						local far = (1 - math.exp(-drag * t)) / drag -- slows down in the air, then sinks swaying
						local v = Num.dir(a) * c.speed * (if up then 0.22 else 0.95) * (0.4 + 0.8 * h2) + V3(0, c.speed * (if up then 1.9 else 0.8) * (0.5 + 0.8 * h3), 0)
						local heavy = c.what == "coin" or c.what == "splinter"
						pos = base + v * far - V3(0, if heavy then 19 * t * t else 3.4 * math.max(0, t - 0.35) ^ 1.25, 0) + (if heavy then Vector3.zero else V3(math.sin(t * 3 + i), 0, math.cos(t * 2.6 + i * 2)) * math.min(1, t) * 1.1)
					end
					local low = pos.Y < g.p.Y + 0.12
					pos = if low then V3(pos.X, g.p.Y + 0.12, pos.Z) else pos
					local turn = if low then A(0, i, 0) else A(math.sin(t * (4 + 3 * h) + i) * 1.4, t * (2 + 4 * h2), t * (3 + 5 * h3) + i)
					if c.what == "note" then
						turn = Num.face(Vector3.zero, V3(math.sin(i), 0, math.cos(i))) * A(0, 0, 0.35 * math.sin(t * 5 + i))
					end
					p.e:shape(c.what, CFrame.new(pos) * turn, c.size * (if c.what == "note" then 2 else 1) * (0.8 + 0.6 * h3) * see, col, c.stuff.mat, 0)
				end
			end
			p:flash("go", 0, base, 4.5 * c.size, c.stuff.light)
			p:embers("dust", if t < 0.5 then 50 else 0, CFrame.new(base), V3(3, 2, 3), c.stuff.light, 9)
		end,
	},
	dash = {
		say = "The caster is gone and stands somewhere else: goal = behind (the target), aim, over (up in the air above it) or back (where he came from). Leaves pictures of himself on the way. away = seconds nobody sees him in between.",
		set = { goal = "behind", time = 0.16, damage = 0, push = 0, high = 14, ghosts = 5, away = 0 },
		stuff = "shadow",
		home = "self",
		marks = { "gone", "there" },
		plan = function(c, s)
			local goal = s.aim
			if c.goal == "behind" then
				goal = s.aim + s.dir * 4.5
			elseif c.goal == "back" then
				goal = s.feet
			end
			local floor = Ground.under(goal)
			goal = if floor.hit then floor.p else s.aim
			if c.goal == "over" then
				goal += V3(0, c.high, 0)
			end
			local from = s.stand or s.feet
			local free = Ground.free(from, Num.flat(goal - from, s.dir), (V3(goal.X, 0, goal.Z) - V3(from.X, 0, from.Z)).Magnitude)
			local way = V3(goal.X - from.X, 0, goal.Z - from.Z)
			if free < way.Magnitude - 0.5 then -- never through a wall
				goal = from + way.Unit * math.max(0, free - 2) + V3(0, goal.Y - from.Y, 0)
			end
			c.a, c.b = from, goal
			s.stand = goal
			c.land = c.time + c.away
			c.stop = c.land + 0.7
			c.marks, c.spots = { gone = 0, there = c.land }, { gone = from, there = goal }
			c.moves = { t = c.land, to = CFrame.lookAt(goal + V3(0, 3, 0), V3(s.aim.X, goal.Y + 3, s.aim.Z) + (if (V3(s.aim.X, 0, s.aim.Z) - V3(goal.X, 0, goal.Z)).Magnitude < 0.5 then s.dir else Vector3.zero)) }
			if c.damage > 0 then
				c.zones = { { t0 = 0, t1 = c.time, at = from, to = goal, r = 3.5, damage = c.damage, push = if c.push > 0 then c.push else nil } }
			end
		end,
		draw = function(p, c, t, s)
			local col = if c.stuff.name == "shadow" then c.stuff.light else c.color
			local a, b = c.a + V3(0, 3, 0), c.b + V3(0, 3, 0)
			local far = (b - a).Magnitude
			local look = if far > 0.5 then Num.flat(b - a) else Vector3.zAxis
			if not c.body and s.caster then -- the caster as he left: his real clothes and hair, only the big parts
				c.body, c.ghostsOf = {}, {}
				local root = s.caster:FindFirstChild("HumanoidRootPart")
				for _, d in s.caster:GetDescendants() do
					if root and d:IsA("BasePart") and d ~= root and d.Transparency < 0.95 and d.Size.Magnitude > 0.95 * root.Size.X / 2 then
						table.insert(c.body, { part = d, rel = root.CFrame:ToObjectSpace(d.CFrame) })
					end
				end
				for i = 1, c.ghosts do
					local set = {}
					for _, q in c.body do
						local g = q.part:Clone()
						for _, x in g:GetChildren() do
							if not x:IsA("DataModelMesh") then
								x:Destroy()
							end
						end
						g.Anchored, g.CanCollide, g.CanQuery, g.CanTouch, g.CastShadow = true, false, false, false, false
						g.Color, g.Material, g.MaterialVariant, g.Transparency = col, Enum.Material.Neon, "", 1
						g.Parent = s.folder
						table.insert(set, g)
					end
					c.ghostsOf[i] = set
				end
			end
			for i, set in c.ghostsOf or {} do
				local k = (i - 1) / c.ghosts
				local born = c.time * k
				local see = if t < born then 1 else 0.45 + 0.55 * Num.part(t, born + 0.04, born + 0.42)
				if see < 1 then
					local at = a:Lerp(b, k)
					local cf = CFrame.lookAt(at, at + look) * A(math.rad(-20), 0, 0)
					for j, g in set do
						g.CFrame = cf * c.body[j].rel
						g.Transparency = see
						g.Color = col:Lerp(c.stuff.dark, 0.55 * Num.part(t, born, born + 0.4))
					end
				end
			end
			local k = Num.part(t, 0, c.time)
			local gone = Num.part(t, c.time, c.time + 0.3)
			if gone < 1 and far > 1 then
				for i = 1, 6 do
					local off = V3(0, (Num.hash(i, c.seed) - 0.5) * 4.4, 0) + look:Cross(Vector3.yAxis) * (Num.hash(i, 7) - 0.5) * 2.6
					p.e:band("spark_streak", { a:Lerp(b, math.max(0, k - 0.6 - 0.2 * Num.hash(i, 3))) + off, a:Lerp(b, k) + off }, 0.55, col, gone, { glow = 0.9, bright = 2.2 })
				end
			end
			for i, q in { { 0, a }, { c.land, b } } do
				p:flash("f" .. i, q[1], q[2], 5.5, col)
				p:burst("puff" .. i, q[1], 8, CFrame.new(q[2]), V3(2, 4, 2), function()
					return { Texture = "flip_smoke_4x4", Color = ColorSequence.new(c.stuff.dust:Lerp(col, 0.3)), Size = Pen.ns({ 0, 1.2 }, { 1, 3 }), Transparency = Pen.ns({ 0, 0.15 }, { 1, 1 }), Lifetime = NumberRange.new(0.3, 0.65), Speed = NumberRange.new(4, 11), SpreadAngle = Vector2.new(180, 180), Drag = 3 }
				end)
				p:ring(q[1], Ground.under(q[2]), 6, col, 0.3)
			end
			p:sparks("s", c.land, b, 16, 36, col)
			if c.away > 0 and s.caster then
				c.hidden = c.hidden or {}
				for _, d in s.caster:GetDescendants() do
					if d:IsA("BasePart") or d:IsA("Decal") then
						d.LocalTransparencyModifier = if t < c.land then 1 else 0
						c.hidden[d] = true
					end
				end
			end
		end,
		finish = function(_, c)
			for _, set in c.ghostsOf or {} do
				for _, g in set do
					g:Destroy()
				end
			end
			c.ghostsOf = nil
			for d in c.hidden or {} do
				d.LocalTransparencyModifier = 0
			end
		end,
	},
	weather = {
		say = "Something falls over a whole place for a while: rain, snow, petals, embers, stars, paper, leaves; the sky above it closes.",
		set = { kind = "rain", radius = 26, high = 26, time = 4, damage = 0, every = 0.5, rate = 1, sky = true },
		stuff = "water",
		marks = { "on", "off" },
		plan = function(c)
			c.stop = c.time + 0.8
			c.marks = { on = 0.4, off = c.time }
			if c.damage ~= 0 then
				c.zones = { { t0 = 0.5, t1 = c.time, every = c.every, at = c.at, r = c.radius, high = c.high, damage = c.damage } }
			end
			c.wishes = if c.kind == "rain" then { { t = 0.4, life = c.time - 0.4, tint = c.color:Lerp(WHITE, 0.75), at = c.at, reach = c.radius * 2 } } else {}
		end,
		draw = function(p, c, t)
			local g = Ground.under(c.at)
			local on = Num.part(t, 0, 0.4) * (1 - Num.part(t, c.time - 0.3, c.time))
			local top, R = g.p + V3(0, c.high, 0), c.radius
			local row = c.stuff
			if c.kind == "rain" then
				p:stream("rain", 170 * c.rate * on, CFrame.new(top), V3(R * 1.8, 1, R * 1.8), function()
					return { Texture = "spark_streak", Color = ColorSequence.new(row.light), Size = Pen.ns({ 0, 1.1, 0.3 }, { 1, 1.1, 0.3 }), Transparency = Pen.ns({ 0, 0.2 }, { 1, 0.3 }), Lifetime = NumberRange.new(c.high / 82), Speed = NumberRange.new(80, 84), EmissionDirection = Enum.NormalId.Bottom, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = Pen.ns({ 0, 1.6 }, { 1, 1.6 }), LightEmission = 0.3 }
				end)
				p:stream("spat", 55 * c.rate * on, CFrame.new(g.p + V3(0, 0.15, 0)), V3(R * 1.8, 0.1, R * 1.8), function()
					return { Texture = "ring_thin", Color = ColorSequence.new(row.light), Size = Pen.ns({ 0, 0.1 }, { 1, 0.75 }), Transparency = Pen.ns({ 0, 0.3 }, { 1, 1 }), Lifetime = NumberRange.new(0.25, 0.4), Speed = NumberRange.new(0.01), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }
				end)
				p:stream("hop", 35 * c.rate * on, CFrame.new(g.p + V3(0, 0.2, 0)), V3(R * 1.8, 0.1, R * 1.8), function()
					return { Texture = "glow_soft", Color = ColorSequence.new(row.light), Size = Pen.ns({ 0, 0.2 }, { 1, 0.08 }), Transparency = Pen.ns({ 0, 0.2 }, { 1, 0.7 }), Lifetime = NumberRange.new(0.2, 0.35), Speed = NumberRange.new(6, 11), SpreadAngle = Vector2.new(30, 30), Acceleration = V3(0, -60, 0) }
				end)
			elseif c.kind == "snow" or c.kind == "embers" or c.kind == "stars" then
				local snow = c.kind == "snow"
				local col = if snow then WHITE else c.color
				p:stream("flakes", 90 * c.rate * on, CFrame.new(if snow then top else g.p + V3(0, 1, 0)), V3(R * 1.8, if snow then 6 else 2, R * 1.8), function()
					return { Texture = if c.kind == "stars" then "glint_star4" else "glow_soft", Color = if snow then ColorSequence.new(WHITE) else Pen.cs({ 0, col:Lerp(WHITE, 0.5) }, { 1, col }), Size = Pen.ns({ 0, 0 }, { 0.1, 0.26, 0.14 }, { 0.9, 0.24, 0.12 }, { 1, 0 }), Transparency = Pen.ns({ 0, 0.05 }, { 0.85, 0.15 }, { 1, 1 }), Lifetime = NumberRange.new(2, 3), Speed = NumberRange.new(5, 10), EmissionDirection = if snow then Enum.NormalId.Bottom else Enum.NormalId.Top, SpreadAngle = Vector2.new(24, 24), Acceleration = V3(1.4, 0, 0.6), Drag = 0.1, RotSpeed = NumberRange.new(-60, 60), LightEmission = if snow then 0.2 else 1, Brightness = if snow then 1.1 else 2.4 }
				end)
			end
			local shape = ({ petals = "petal", leaves = "leaf", paper = "paper", coins = "coin", notes = "note" })[c.kind]
			if shape then
				for i = 1, math.floor(46 * c.rate) do
					local h, h2, h3 = Num.hash(i, c.seed), Num.hash(i, c.seed + 1), Num.hash(i, c.seed + 2)
					local L = 2.2 + 1.4 * h
					local n = math.floor((t + h2 * L) / L)
					local k = (t + h2 * L) / L % 1
					local a, r = Num.hash(i, n + 20) * 6.283, R * math.sqrt(Num.hash(i, n + 40))
					local see = math.min(1, k * 8, (1 - k) * 8) * on
					local pos = g.p + Num.dir(a) * r + V3(math.sin(t * 1.7 + i) * 1.7, c.high * 0.8 * (1 - k) + 0.2, math.cos(t * 1.4 + i) * 1.7)
					p.e:shape(shape, CFrame.new(pos) * A(math.sin(t * 2.6 + i) * 1.1, t * (1 + h3) + i, math.cos(t * 2.2 + i) * 1.1), (0.8 + 0.6 * h3) * see, row.color:Lerp(row.light, h3), row.mat, 0)
				end
			end
			if c.sky and on > 0 then
				local dark = if c.kind == "rain" then row.dark:Lerp(Color3.new(0.35, 0.37, 0.42), 0.6) else row.dust
				for q = 1, 3 do
					p.e:flat("nebula", CFrame.new(top + V3(0, 1 + 1.4 * q, 0)) * A(0, t * 0.12 * (if q == 2 then -1 else 1) + q * 2, 0), R * (2.9 - 0.4 * q), dark, 1 - 0.62 * on, { glow = 0, bright = 1 })
				end
				p:mist("cloud", 9 * on, CFrame.new(top + V3(0, 2, 0)), V3(R * 1.7, 2, R * 1.7), 15, dark, 2, 0.35)
			end
		end,
	},
	aura = {
		say = "Power round the caster: a ring of flames, rays, rising sparks; grows, stays, breaks off. damage below 0 heals him.",
		set = { time = 2.6, size = 5, damage = 0, every = 0.4, rings = true },
		stuff = "storm",
		home = "self",
		marks = { "full", "off" },
		plan = function(c)
			c.stop = c.time + 0.5
			c.marks, c.spots = { full = 0.4, off = c.time }, { full = c.feet, off = c.feet }
			if c.damage ~= 0 then
				c.zones = { { t0 = 0.2, t1 = c.time, every = c.every, at = c.feet, r = c.size * 3, damage = c.damage, self = if c.damage < 0 then "only" else nil } }
			end
			c.wishes = { { t = 0.05, life = 0.3, shake = 0.3, at = c.feet, reach = 30 } }
		end,
		draw = function(p, c, t, s)
			local root = rootOf(s.caster)
			local feet = Ground.under(if root then root.Position else c.feet)
			local on = Num.out(Num.part(t, 0, 0.35)) * (1 - Num.part(t, c.time - 0.1, c.stop))
			local S, col, row = c.size, c.color, c.stuff
			local mid = (if root then root.Position else c.feet + V3(0, 3, 0))
			local n = 10
			for i = 1, n do -- tongues of light that climb round the body
				local a = i / n * 6.283 + t * 1.1
				local h = S * (1.1 + 0.5 * math.sin(t * 9 + i * 2.3) + 0.35 * Num.hash(i, math.floor(t * 9))) * on
				local pts = {}
				for q = 0, 5 do
					local k = q / 5
					pts[q + 1] = V3(mid.X, feet.p.Y, mid.Z) + Num.dir(a + k * 0.5) * S * (0.52 - 0.2 * k * k) + V3(0, h * k, 0)
				end
				p.e:band("band_fire", pts, function(k: number)
					return S * 0.36 * (1 - k) ^ 0.7
				end, if i % 3 == 0 then col:Lerp(WHITE, 0.55) else col, function(k: number)
					return 1 - on * (0.75 - 0.6 * k)
				end, { glow = 0.85, bright = 1.9 })
			end
			p:stream("up", 46 * on, CFrame.new(V3(mid.X, feet.p.Y + 0.5, mid.Z)), V3(S * 0.9, 0.4, S * 0.9), function()
				return { Texture = "flip_flame_4x4", Color = Pen.cs({ 0, col:Lerp(WHITE, 0.6) }, { 0.5, col }, { 1, row.dark }), Size = Pen.ns({ 0, S * 0.14 }, { 0.3, S * 0.3 }, { 1, S * 0.12 }), Transparency = Pen.ns({ 0, 0.4 }, { 0.3, 0.25 }, { 1, 1 }), Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(S * 1.2, S * 2.4), SpreadAngle = Vector2.new(6, 6), LightEmission = 0.8, Brightness = 2 }
			end)
			p:embers("em", 34 * on, CFrame.new(mid), V3(S * 1.6, 3, S * 1.6), col, 13)
			if c.rings then
				local cf = Ground.frame(feet, Vector3.zAxis, 0.12)
				p.e:flat("ring_wave", cf * A(0, t * 2.2, 0), S * 1.9 * on, col, 0.15 + 0.85 * (1 - on), { glow = 0.8, bright = 1.8 })
				p.e:flat("rays_burst", cf * A(0, -t * 1.4, 0), S * 2.8 * on, col, 0.55 + 0.45 * (1 - on), { glow = 1, bright = 1.3, z = 0.2 })
				local k = (t * 1.6) % 1
				if on > 0.9 then
					p.e:flat("ring_thin", CFrame.new(V3(mid.X, feet.p.Y + S * 1.4 * k, mid.Z)), S * (1.35 - 0.5 * k), col:Lerp(WHITE, 0.4), 0.2 + 0.8 * k, { glow = 1, bright = 2 })
				end
			end
			p:floorlight(feet, S * 1.7, col, on)
			p.e:lamp(mid + V3(0, 3, 0), col, 4 * on * (0.85 + 0.15 * math.sin(t * 31)), S * 5)
			p:flash("in", 0, mid, S * 1.3, col)
			p:ring(0, feet, S * 2.2, col, 0.4)
			p:stones("st", 0.05, feet, 7, S * 1.2, S * 0.9, S * 0.13, { bit = { "rock1", "rock2" }, color = feet.color, light = WHITE, dark = BLACK, mat = feet.mat, tr = 0, dust = row.dust }, { stay = 0.5 })
			p:sparks("off", c.time, mid, 30, 46, col, nil, 180)
		end,
	},
	afire = {
		say = "A person burns, freezes, is poisoned or charged: sits on the body of everybody who was caught or touched, and goes with him.",
		set = { time = 3, damage = 3, every = 0.5, radius = 6, heal = false },
		stuff = "fire",
		marks = { "touch", "off" },
		plan = function(c)
			c.stop = c.time + 0.4
			c.marks = { off = c.time }
			if c.person then
				c.on = { c.person }
				c.zones = { { t0 = 0, t1 = c.time, every = c.every, at = function()
					local r = rootOf(c.person)
					return if r then r.Position else c.at
				end, r = 1.2, damage = c.damage } }
			end
		end,
		draw = function(p, c, t)
			local row, col = c.stuff, c.color
			local on = Num.part(t, 0, 0.2) * (1 - Num.part(t, c.time - 0.2, c.time))
			local r = rootOf(c.person)
			if not r then
				return
			end
			local cf = CFrame.new(r.Position)
			local hot = row.name == "fire" or row.name == "lava"
			if hot then
				p:flames("on", 46 * on, cf * CFrame.new(0, -1.2, 0), V3(2.6, 3.4, 2), 4.6, col, { bare = true })
				p:flames("feet", 20 * on, cf * CFrame.new(0, -2.7, 0), V3(2.6, 0.3, 2.6), 3.6, col)
				p:embers("em", 26 * on, cf, V3(2, 4, 2), col, 9)
				p:mist("sm", 9 * on, cf * CFrame.new(0, 3, 0), V3(1.5, 1, 1.5), 4, Color3.new(0.17, 0.15, 0.15), 8, 0.35)
			elseif row.wet or row.name == "poison" then
				for i = 1, 7 do
					local k = (t * 0.9 + Num.hash(i, c.seed)) % 1
					p.e:part("Ball", cf * CFrame.new(Num.dir(i * 2.4) * (1.1 + 0.5 * k) + V3(0, -2.4 + 5.6 * k, 0)), V3(1, 1, 1) * (0.25 + 0.3 * Num.hash(i, 3)) * on * math.sin(k * math.pi), col:Lerp(row.light, 0.3), row.mat, 0.15)
				end
				p:mist("sm", 14 * on, cf, V3(2, 4, 2), 3.4, col, 4, 0.5)
			elseif row.name == "ice" or row.name == "frost" then
				for i = 1, 9 do
					local a = i * 2.4
					p.e:shape("crystal1", cf * CFrame.new(Num.dir(a) * 0.75 + V3(0, -2.6 + 0.55 * i, 0)) * A(math.sin(a) * 0.9, 0, -math.cos(a) * 0.9), V3(0.5, 1.5, 0.5) * on * (0.7 + 0.5 * Num.hash(i, c.seed)), row.light, row.mat, row.tr)
				end
				p:mist("sm", 16 * on, cf, V3(2, 4, 2), 3.2, WHITE, 2, 0.5)
			else
				for i = 1, 3 do
					local b = math.floor(t * 16)
					local x, y = Num.hash(i, b) * 6.28, Num.hash(i, b + 3) * 6.28
					p:bolt(0, c.time, r.Position + Num.dir(x) * 1.2 + V3(0, Num.hash(i, b + 5) * 5 - 2.6, 0), r.Position + Num.dir(y) * 1.4 + V3(0, Num.hash(i, b + 7) * 5 - 2.6, 0), 0.24, col, { forks = 1, step = 1, wild = 0.2 })
				end
				p:embers("em", 26 * on, cf, V3(2.4, 5, 2.4), col, 5)
			end
			if row.glow > 0.3 then
				p.e:lamp(r.Position + V3(0, 3, 0), col, 3 * on, 18)
			end
		end,
	},
}
