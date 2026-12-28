-- Pieces of water, lava, ink, poison, slime: the puddle, the great wave, the whirlpool, the pot that is poured out.
local Kit = script.Parent.Parent
local Figures = require(Kit.Figures)
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Pen = require(Kit.Pen)
local V3, WHITE, BLACK, A = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0), CFrame.Angles
local function skin(row: any): (Color3, Color3) -- body and foam of a liquid
	if row.name == "lava" then
		return row.light, Color3.new(1, 0.93, 0.7)
	end
	return row.color, row.light
end
-- a flat puddle with a thick rim
local function puddle(p: any, g: any, r: number, row: any, see: number, turn: number, t: number)
	if r < 0.1 or see > 0.98 then
		return
	end
	local body, foam = skin(row)
	local cf = Ground.frame(g, Vector3.zAxis, 0.1) * A(0, turn, 0)
	local hot = row.glow > 0.5
	foam = if hot then foam else foam:Lerp(body, 0.3)
	p.e:flat("puddle", cf * CFrame.new(0, -0.03, 0), r * 2.16, row.dark, see * 0.9 + 0.1, { glow = 0, z = 0.1 })
	p.e:flat("puddle", cf, r * 2, if hot then body else body:Lerp(row.dark, 0.45), see * 0.85 + 0.15 * (1 - row.tr), { glow = if hot then 0.5 else 0, bright = if hot then 1.5 else 1.05, z = 0.16 })
	p.e:flat("foam_lace", cf * CFrame.new(0, 0.03, 0) * A(0, t * 0.12, 0), r * 1.7, foam, 1 - (1 - see) * 0.42, { glow = if hot then 1 else 0.3, bright = 1.3, z = 0.2 })
	p.e:flat("foam_lace", cf * CFrame.new(0, 0.05, 0) * A(0, 2 - t * 0.16, 0), r * 1.35, foam, 1 - (1 - see) * 0.25, { glow = if hot then 1 else 0.3, z = 0.22 })
end
return {
	pool = {
		say = "A puddle that spreads, bubbles and stays: hurts, heals (damage below 0) or only looks wet.",
		set = { radius = 9, time = 4, damage = 4, every = 0.5, bubbles = 7, push = 0 },
		stuff = "lava",
		marks = { "full", "dry" },
		plan = function(c)
			c.stop = c.time + 1
			c.marks, c.spots = { full = 0.5, dry = c.time }, { full = c.at, dry = c.at }
			c.zones = if c.damage ~= 0 then { { t0 = 0.2, t1 = c.time, every = c.every, at = c.at, r = c.radius, high = 6, damage = c.damage } } else {}
		end,
		draw = function(p, c, t)
			local row = c.stuff
			local body, foam = skin(row)
			local g = Ground.under(c.at)
			local r = c.radius * Num.out(Num.part(t, 0, 0.55), 2.4) * (1 - 0.35 * Num.part(t, c.time, c.stop))
			local gone = Num.part(t, c.time, c.stop)
			puddle(p, g, r * (1 + 0.015 * math.sin(t * 5)), row, gone, p.seed, t)
			for i = 1, 5 do -- fingers of it creep further out
				local d = Num.dir(Num.ring(i, 5, c.seed, 0.8))
				local s = r * (0.3 + 0.16 * Num.hash(i, c.seed))
				puddle(p, Ground.under(g.p + d * r * 0.88), s, row, gone, i * 1.7, -t)
			end
			for i = 1, c.bubbles do
				local L = 0.7 + 0.5 * Num.hash(i, c.seed + 1)
				local at = Num.hash(i, c.seed) * L + 0.3
				local n = math.floor((t - at) / L)
				if n >= 0 and at + (n + 1) * L < c.time then
					local k = (t - at) / L % 1
					local spot = Ground.under(g.p + Num.dir(Num.hash(i, n + 3) * 6.28) * r * 0.8 * math.sqrt(Num.hash(i + 9, n)))
					local s = c.radius * 0.12 * (0.6 + 0.8 * Num.hash(i, n + 7))
					if k < 0.8 then
						p.e:part("Ball", CFrame.new(spot.p + V3(0, s * (0.6 * k - 0.35), 0)), V3(1, 0.85, 1) * s * 1.6 * math.sin(k / 0.8 * 1.57), body:Lerp(foam, 0.25), if row.glow > 0.5 then Enum.Material.Neon else row.mat, row.tr)
					else
						p.e:flat("ring_thin", Ground.frame(spot, Vector3.zAxis, 0.16), s * (2 + 8 * (k - 0.8)), foam, (k - 0.8) * 5, { glow = 0.8, bright = 1.6 })
						for q = 1, 4 do
							local u = (k - 0.8) * L
							p.e:shape("blob", CFrame.new(spot.p + Num.dir(q * 1.6 + n) * u * 9 + V3(0, 0.4 + 14 * u - 45 * u * u, 0)), s * 0.28, body:Lerp(foam, 0.4), if row.glow > 0.5 then Enum.Material.Neon else row.mat, 0)
						end
					end
				end
			end
			if row.glow > 0.5 then
				p:floorlight(g, c.radius * 1.5, body, (1 - gone) * Num.part(t, 0, 0.4))
				p.e:lamp(g.p + V3(0, 7, 0), body, 4 * (1 - gone), c.radius * 3)
				p:embers("em", if t < c.time then 16 else 0, CFrame.new(g.p + V3(0, 0.5, 0)), V3(r * 1.6, 0.3, r * 1.6), body, 7)
			end
			p:mist("steam", if t < c.time then 7 else 0, CFrame.new(g.p + V3(0, 1, 0)), V3(r * 1.5, 0.4, r * 1.5), 5, if row.name == "lava" then Color3.new(0.3, 0.27, 0.27) else row.dust, 4, 0.6)
		end,
	},
	wave = {
		say = "A great wave rises behind the caster and rolls through the aim; whoever is hit is carried along.",
		set = { wide = 34, tall = 15, time = 1.7, far = 0, damage = 26, push = 62 },
		stuff = "water",
		marks = { "up", "crash" },
		plan = function(c, s)
			local far = V3(c.at.X - s.feet.X, 0, c.at.Z - s.feet.Z).Magnitude
			c.back = 13
			c.far = if c.far > 0 then c.far else far + 16
			c.rise = 0.55
			c.stop = c.rise + c.time + 1.6
			c.way = function(t: number): number
				local k = Num.part(t, 0.2, c.rise + c.time)
				return -c.back + (c.far + c.back) * k ^ 1.35
			end
			c.marks, c.spots = { up = c.rise, crash = c.rise + c.time }, { up = s.feet, crash = s.feet + s.dir * c.far }
			local side = s.dir:Cross(Vector3.yAxis)
			c.zones = { { t0 = c.rise * 0.7, t1 = c.rise + c.time, at = function(t: number)
				return s.feet + s.dir * (c.way(t) + 3) - side * c.wide * 0.46
			end, to = function(t: number)
				return s.feet + s.dir * (c.way(t) + 3) + side * c.wide * 0.46
			end, r = 4, high = c.tall, damage = c.damage, push = c.push, lift = 26, along = true, dir = s.dir } }
			c.wishes = { { t = 0.1, life = c.rise + c.time, shake = 0.25, back = 6, up = 4, wide = 7, at = s.feet, reach = 90 }, { t = c.rise + c.time, life = 0.3, shake = 0.9, at = c.spots.crash, reach = 80 } }
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local body, foam = skin(row)
			local side = s.dir:Cross(Vector3.yAxis)
			local x = c.way(t)
			local up = Num.over(Num.part(t, 0, c.rise), 0.06)
			local fall = Num.into(Num.part(t, c.rise + c.time - 0.15, c.rise + c.time + 0.3), 2)
			local n = 9
			local w = c.wide / n
			local mid = s.feet + s.dir * x
			if fall < 1 then
				-- one piece in front, a darker one close behind it that rolls a little differently
				local H = c.tall * up * (1 - fall)
				local z0 = Ground.under(mid).p - V3(0, 0.35, 0)
				local whole = CFrame.lookAt(z0, z0 + s.dir) * A(math.rad(-14 * fall - 2 * math.sin(t * 4)), 0, 0)
				p.e:shape("swell", whole, V3(c.wide * 1.06, H * (1 + 0.03 * math.sin(t * 6)), H * (1.05 + 0.9 * fall)), body:Lerp(row.light, 0.42), if row.glow > 0.5 then row.mat else Enum.Material.SmoothPlastic, 0)
				p.e:shape("swell", whole * CFrame.new(math.sin(t * 2) * 0.8, 0, H * 0.8), V3(c.wide * 0.98, H * 0.86, H * 1.15), body:Lerp(row.light, 0.16), if row.glow > 0.5 then row.mat else Enum.Material.SmoothPlastic, 0)
				p.e:shape("froth", whole * CFrame.new(0, H * 0.015, 0), V3(c.wide * 1.06, H * (1 + 0.03 * math.sin(t * 6)), H * (1.05 + 0.9 * fall)), foam, if row.glow > 0.5 then Enum.Material.Neon else Enum.Material.SmoothPlastic, 0)
				p.e:lamp((whole * CFrame.new(0, H * 0.55, -H * 0.75)).Position, body:Lerp(foam, 0.55), 3 * up * (1 - fall), H * 2.4)
				p.e:lamp((whole * CFrame.new(0, H * 0.8, H * 1.6)).Position, body:Lerp(foam, 0.45), 2.2 * up * (1 - fall), H * 2.2)
				for i = 1, n do
					local q = (i - (n + 1) / 2) / (n / 2)
					local h = H * (1 - 0.62 * math.abs(q) ^ 2.2)
					local g = Ground.under(mid + side * q * c.wide / 2)
					local cf = CFrame.lookAt(g.p, g.p + s.dir)
					-- the lip: foam all along the crest, torn off forwards
					local lip = cf * CFrame.new(0, h * 0.99, -h * 0.2)
					p:stream("lip" .. i, 15 * (1 - fall) * up, lip, V3(w * 1.1, 0.8, 1.2), function()
						return { Texture = "flip_smoke_4x4", Color = Pen.cs({ 0, foam }, { 1, foam:Lerp(body, 0.35) }), Size = Pen.ns({ 0, 1.1, 0.4 }, { 0.4, 2, 0.5 }, { 1, 2.6 }), Transparency = Pen.ns({ 0, 0.05 }, { 0.6, 0.25 }, { 1, 1 }), Lifetime = NumberRange.new(0.5, 0.95), Speed = NumberRange.new(6, 16), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(25, 25), Acceleration = V3(0, -30, 0), Rotation = NumberRange.new(0, 360), LightEmission = if row.glow > 0.5 then 0.5 else 0.1 }
					end)
					p:stream("foot" .. i, 12 * (1 - fall) * up, CFrame.lookAt(g.p + V3(0, 0.8, 0) + s.dir * h * 0.35, g.p + s.dir * 99 + V3(0, 12, 0)), V3(w, 0.6, 1), function()
						return { Texture = "flip_smoke_4x4", Color = Pen.cs({ 0, foam }, { 1, foam:Lerp(body, 0.4) }), Size = Pen.ns({ 0, 1.2 }, { 0.4, 2.6 }, { 1, 3.4 }), Transparency = Pen.ns({ 0, 0.05 }, { 0.6, 0.25 }, { 1, 1 }), Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(10, 24), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(20, 14), Drag = 1.5, Acceleration = V3(0, -34, 0), Rotation = NumberRange.new(-30, 30) }
					end)
				end
				for _, q in { -1, 1 } do -- both ends break into spray
					local z = mid + side * q * c.wide * 0.47
					p:stream("end" .. q, 34 * up * (1 - fall), CFrame.lookAt(Ground.under(z).p + V3(0, H * 0.22, 0) - s.dir * H * 0.15, z + side * q * 60 + s.dir * 30 + V3(0, 26, 0)), V3(H * 0.9, H * 0.35, 2), function()
						return { Texture = "flip_smoke_4x4", Color = Pen.cs({ 0, foam }, { 1, foam:Lerp(body, 0.45) }), Size = Pen.ns({ 0, 1.2, 0.4 }, { 0.5, 2.6, 0.6 }, { 1, 3.2 }), Transparency = Pen.ns({ 0, 0.05 }, { 0.55, 0.25 }, { 1, 1 }), Lifetime = NumberRange.new(0.45, 0.8), Speed = NumberRange.new(4, 13), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(40, 30), Acceleration = V3(0, -26, 0), Rotation = NumberRange.new(0, 360) }
					end)
				end
				p:stream("drops", 60 * up * (1 - fall), CFrame.lookAt(mid + V3(0, c.tall * 0.9, 0), mid + s.dir * 90 + V3(0, 45, 0)), V3(c.wide * 0.9, 1, 1), function()
					return { Texture = "spark_streak", Color = Pen.cs({ 0, foam }, { 1, body:Lerp(foam, 0.4) }), Size = Pen.ns({ 0, 0.5, 0.3 }, { 1, 0.1 }), Transparency = Pen.ns({ 0, 0.1 }, { 1, 0.8 }), Lifetime = NumberRange.new(0.5, 1), Speed = NumberRange.new(14, 34), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(30, 24), Acceleration = V3(0, -60, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = Pen.ns({ 0, 0.5 }, { 1, 0.3 }), LightEmission = 0.2 }
				end)
			end
			-- wet floor behind it
			for i = 1, 5 do
				local at = -c.back + (c.far + c.back) * (i - 0.5) / 5
				if x > at then
					local k = Num.part(x, at, at + 6)
					puddle(p, Ground.under(s.feet + s.dir * at), c.wide * 0.36 * k, row, 0.35 + 0.65 * Num.part(t, c.stop - 1.1, c.stop), i, t)
				end
			end
			local crash = c.rise + c.time
			for i = 1, 3 do
				local z = s.feet + s.dir * c.far + side * (i - 2) * c.wide * 0.3
				p:column("cr" .. i, crash + 0.03 * i, Ground.under(z).p, c.tall * 0.85, foam:Lerp(body, 0.25), { life = 1 })
				p:skirt("cr" .. i, crash, Ground.under(z), c.wide * 0.35, foam, 8)
				p:drops("cr" .. i, crash, CFrame.new(z + V3(0, 1, 0)), V3(c.wide * 0.3, 1, 3), 34, c.tall * 3, body, 0.5, 40)
			end
			for i = 1, 2 do
				p:skirt("up" .. i, 0.05, Ground.under(s.feet - s.dir * c.back + side * (i - 1.5) * c.wide * 0.5), c.wide * 0.3, foam, 8)
			end
		end,
	},
	drain = {
		say = "A whirlpool opens in the floor and pulls everybody to its middle; at the end it shuts with a spout (mark shut). plug = true: first a rubber plug as big as a car is torn out on its chain.",
		set = { radius = 14, time = 2.6, damage = 4, every = 0.3, pull = 26, last = 20, lift = 44, plug = false },
		stuff = "water",
		marks = { "open", "shut" },
		plan = function(c)
			c.stop = c.time + 1.4
			c.marks, c.spots = { open = 0.4, shut = c.time }, { open = c.at, shut = c.at }
			c.zones = { { t0 = 0.3, t1 = c.time, every = c.every, at = c.at, r = c.radius, high = 9, damage = c.damage, push = c.pull, pull = true, lift = 4, soft = true }, { t0 = c.time, at = c.at, r = c.radius * 0.6, high = 12, damage = c.last, push = 20, lift = c.lift } }
			c.wishes = { { t = 0, life = c.time, shake = 0.2, up = 5, back = 3, at = c.at, reach = 70 }, { t = c.time, life = 0.2, shake = 0.9, at = c.at, reach = 70 } }
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local body, foam = skin(row)
			local g = Ground.under(c.at)
			if c.plug and t < 1.5 then -- it jumps out, turns over and falls down behind the caster
				local u = Num.part(t, 0, 1.3)
				local S = c.radius * 0.17
				local pos = g.p + (s.feet + s.dir * 1 + s.dir:Cross(Vector3.yAxis) * 10 - g.p) * u + V3(0, 4 * 15 * u * (1 - u) + S * 0.3, 0)
				local cf = CFrame.new(pos) * A(0, 0, u * 7) * A(u * 5, 0, 0)
				p.e:part("Cylinder", cf * A(0, 0, math.pi / 2), V3(S * 0.9, S * 2, S * 2), Color3.fromRGB(196, 58, 48), Enum.Material.SmoothPlastic, 0)
				p.e:part("Cylinder", cf * CFrame.new(0, S * 0.5, 0) * A(0, 0, math.pi / 2), V3(S * 0.35, S * 2.5, S * 2.5), Color3.fromRGB(226, 84, 66), Enum.Material.SmoothPlastic, 0)
				local ring = (cf * CFrame.new(0, S * 0.9, 0)).Position
				local hand = s.caster and (s.caster:FindFirstChild("RightHand") or s.caster:FindFirstChild("Right Arm"))
				local goal = if hand then hand.Position else s.feet + V3(0, 4, 0)
				if t < 1.1 then
					local n = math.clamp(math.floor((goal - ring).Magnitude / 1.1), 2, 34)
					local function at(k: number): Vector3
						return ring:Lerp(goal, k) - V3(0, math.sin(k * math.pi) * 3 * u, 0)
					end
					for i = 0, n - 1 do
						local v = (at((i + 1) / n) - at(i / n)).Magnitude
						Figures.link(p.e, at(i / n), at((i + 1) / n), i, v * 1.2, Color3.fromRGB(176, 180, 192), Enum.Material.Metal, 0)
					end
				end
				p:skirt("plug", 0, g, S * 2, foam, 10)
				p:flash("plug", 0, g.p + V3(0, 1, 0), S * 2, WHITE)
			end
			local open = Num.over(Num.part(t, 0, 0.45), 0.08) * (1 - Num.into(Num.part(t, c.time - 0.12, c.time + 0.1), 2))
			local R = c.radius * open
			if R > 0.3 then
				local base = Ground.frame(g, Vector3.zAxis, 0.08)
				p.e:flat("puddle", base * A(0, -t * 0.7, 0), R * 2.2, body, 0.05, { glow = 0, z = 0.1 })
				p.e:flat("glow_soft", base * CFrame.new(0, 0.03, 0), R * 2.0, row.dark:Lerp(BLACK, 0.45), 0.05, { glow = 0, z = 0.14 })
				p.e:flat("disc_solid", base * CFrame.new(0, 0.05, 0), R * 0.5, Color3.new(0.01, 0.015, 0.03), 0, { glow = 0, z = 0.16 })
				for q = 1, 4 do -- arms of foam, the inner ones faster
					local r = R * (2.15 - 0.45 * q)
					p.e:flat("whirl", base * CFrame.new(0, 0.06 + 0.02 * q, 0) * A(0, t * (1.6 + 1.5 * q) + q, 0), r, foam:Lerp(body, 0.1 * q), 0.2 + 0.08 * q, { glow = 0.25, bright = 1.2, z = 0.18 + 0.03 * q })
				end
				-- the rim is a real ring of water: two of them, one turns faster
				local hot = row.glow > 0.5
				p.e:shape("whirlwall", CFrame.new(g.p - V3(0, 0.04, 0)) * A(0, -t * 2.1, 0), V3(1, 0.6 + 0.07 * math.sin(t * 7), 1) * R, body:Lerp(foam, 0.18), if hot then row.mat else Enum.Material.SmoothPlastic, row.tr * 0.3)
				p.e:shape("whirlwall", CFrame.new(g.p - V3(0, 0.03, 0)) * A(0, 1 - t * 3.4, 0), V3(0.86, 0.5, 0.86) * R, foam:Lerp(body, 0.35), if hot then row.mat else Enum.Material.SmoothPlastic, 0.45)
				p.e:shape("whirlfroth", CFrame.new(g.p - V3(0, 0.04, 0)) * A(0, -t * 2.1, 0), V3(1, 0.6 + 0.07 * math.sin(t * 7), 1) * R, foam:Lerp(WHITE, 0.3), if hot then Enum.Material.Neon else Enum.Material.SmoothPlastic, 0)
				p:stream("rim", 46 * open, CFrame.new(g.p + V3(0, 1, 0)), V3(R * 1.7, 0.6, R * 1.7), function()
					return { Texture = "flip_smoke_4x4", Color = ColorSequence.new(foam), Size = Pen.ns({ 0, 0.7 }, { 1, 1.9 }), Transparency = Pen.ns({ 0, 0.3 }, { 1, 1 }), Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(2, 7), Acceleration = V3(0, -9, 0) }
				end)
				for i = 1, 7 do -- things that go round and go down
					local k = (t * 0.42 + Num.hash(i, c.seed)) % 1
					local a = i * 2.4 + t * 2 + k * 9
					local r = R * (1 - k) ^ 0.8
					p.e:shape(if i % 2 == 0 then "rock1" else "splinter", CFrame.new(g.p + Num.dir(a) * r + V3(0, 0.5 - 1.6 * k, 0)) * A(t * 3 + i, t * 2, i), c.radius * 0.075 * (1.2 - 0.5 * k), g.color:Lerp(BLACK, 0.2), g.mat, 0)
				end
			end
			if row.glow > 0.5 then
				p.e:lamp(g.p + V3(0, 6, 0), body, 5 * open, R * 2)
			end
			p:skirt("in", 0, g, c.radius * 0.8, foam, 10)
			p:ring(c.time, g, c.radius * 1.3, foam, 0.45)
			p:column("sp", c.time, g.p, c.radius * 1.7, foam:Lerp(body, 0.3), { life = 1.2 })
			p:skirt("sp", c.time, g, c.radius * 0.8, foam, 12)
			p:drops("sp", c.time, CFrame.new(g.p + V3(0, 1, 0)), V3(3, 1, 3), 60, c.radius * 4.4, body, 0.55, 26)
			local k = Num.part(t, c.time, c.time + 0.9)
			if k > 0 and k < 1 then
				p.e:shape("tongue", CFrame.new(g.p) * A(0, 1, 0), V3(c.radius * 0.5 * (1 - k * 0.6), c.radius * 1.9 * 4 * k * (1 - k), c.radius * 0.5 * (1 - k * 0.6)), body:Lerp(foam, 0.35), row.mat, row.tr)
				p.e:shape("splashcrown", CFrame.new(g.p) * A(0, 1, 0), V3(1, 0.8 * 4 * k * (1 - k), 1) * c.radius * 0.8, body:Lerp(foam, 0.5), row.mat, math.min(0.95, row.tr + 0.6 * k))
			end
			puddle(p, g, c.radius * 0.9 * Num.part(t, c.time, c.time + 0.3), row, 0.3 + 0.7 * Num.part(t, c.time + 0.5, c.stop), 3, t)
		end,
	},
	pour = {
		say = "A great pot (or bathtub) hangs in the sky, tips over and pours its load on the aim.",
		set = { what = "cauldron", size = 6, high = 17, time = 1.3, damage = 6, every = 0.2, radius = 6 },
		stuff = "lava",
		marks = { "land", "done" },
		plan = function(c)
			c.wait = 0.75
			c.fall = math.sqrt(2 * c.high / Pen.G)
			c.stop = c.wait + c.fall + c.time + 1.8
			c.marks, c.spots = { land = c.wait + c.fall, done = c.wait + c.fall + c.time }, { land = c.at, done = c.at }
			c.zones = { { t0 = c.wait + c.fall, t1 = c.wait + c.fall + c.time + 0.8, every = c.every, at = c.at, r = c.radius, high = 10, damage = c.damage, push = 10 } }
			c.wishes = { { t = c.wait + c.fall, life = c.time, shake = 0.4, at = c.at, reach = 50 } }
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local body, foam = skin(row)
			local S = c.size
			local g = Ground.under(c.at)
			local born = Num.over(Num.part(t, 0, 0.3), 0.12) * (1 - Num.into(Num.part(t, c.stop - 1.1, c.stop - 0.75), 2))
			local tip = Num.soft(Num.part(t, 0.35, c.wait + 0.15)) * 112 - 112 * Num.soft(Num.part(t, c.wait + c.time, c.wait + c.time + 0.5))
			local side = s.dir:Cross(Vector3.yAxis)
			local pot = g.p + V3(0, c.high + S * 0.55, 0) - side * S * 0.62
			local cf = CFrame.lookAt(pot, pot + s.dir) * A(0, 0, math.rad(-tip)) * CFrame.new(0, 0, 0)
			local iron = { color = Color3.fromRGB(58, 60, 70), light = Color3.fromRGB(150, 154, 170) }
			p.e:shape(c.what, cf * CFrame.new(0, -S * 0.45, 0), S * born, if c.what == "bathtub" then Color3.fromRGB(236, 238, 242) else iron.color, if c.what == "bathtub" then Enum.Material.SmoothPlastic else Enum.Material.Metal, 0)
			p.e:part("Cylinder", cf * CFrame.new(0, S * 0.28, 0) * A(0, 0, math.pi / 2), V3(0.3, S * 0.78, S * 0.78) * born, body, if row.glow > 0.5 then Enum.Material.Neon else row.mat, 0)
			p:mist("pot", if born > 0.9 then 9 else 0, CFrame.new(pot + V3(0, S * 0.5, 0)), V3(S * 0.7, 0.3, S * 0.7), S * 0.8, if row.name == "lava" then Color3.new(0.35, 0.3, 0.3) else row.dust, 5, 0.5)
			local a = c.wait
			if t > a and t < a + c.time + c.fall + 0.05 then
				local top = g.p + V3(0, c.high, 0)
				local lead = math.min(1, ((t - a) / c.fall) ^ 2) -- falls faster and faster
				local tail = Num.part(t - a - c.time, 0, c.fall) ^ 2
				local w = S * 0.42
				local y0, y1 = c.high * (1 - lead), c.high * (1 - tail) -- its lower and its upper end
				if y1 - y0 > 0.1 then
					local hot = row.glow > 0.5
					local mat = if hot then Enum.Material.Neon else row.mat
					local lean = CFrame.new(V3(0, y0, 0) + g.p) * A(0.02 * math.sin(t * 9), 0, 0.03 * math.sin(t * 7))
					-- two streams, one in the other, that turn against each other; at the top a thick lip, below a drop that leads
					p.e:shape("stream", lean * A(0, -t * 11, 0), V3(w * 1.35, y1 - y0, w * 1.35), body, mat, row.tr)
					p.e:shape("stream", lean * CFrame.new(0, 0, 0) * A(0, 2 - t * 15, 0), V3(w * 1.12, y1 - y0, w * 1.12) * V3(1.04, 1, 1.04), if hot then row.light:Lerp(WHITE, 0.35) else foam, mat, if hot then 0.25 else 0.35)
					if lead < 1 then
						p.e:shape("blob", lean * A(t * 6, 0, 0), V3(w * 0.72, w * 1.1, w * 0.72), body, mat, row.tr)
					end
					do -- its upper end: at the lip of the pot, later falling
						p.e:shape("blob", CFrame.new(V3(top.X, g.p.Y + y1, top.Z) - (if tail <= 0 then side * S * 0.1 else Vector3.zero)) * A(0, t * 3, 0), V3(w * 0.8, w * 0.5, w * 0.8), body, mat, row.tr)
					end
					p:drops("side" .. math.floor(t * 10), math.floor(t * 10) / 10, CFrame.new(g.p + V3(0, (y0 + y1) / 2, 0)), V3(w, y1 - y0, w), 3, 5, body, 0.3, 60)
				end
				if lead >= 1 and tail < 0.95 then
					p:drops("hit" .. math.floor(t * 8), math.floor(t * 8) / 8, CFrame.new(g.p + V3(0, 0.6, 0)), V3(w, 0.3, w), 9, 26, body, 0.45, 60)
					p:mist("hit", 22, CFrame.new(g.p + V3(0, 1, 0)), V3(w * 2, 0.5, w * 2), 4.5, foam:Lerp(body, 0.3), 10, 0.3)
					local k = (t * 3.2) % 1
					p.e:shape("splashcrown", CFrame.new(g.p) * A(0, math.floor(t * 3.2), 0), V3(1 + k, 1.5 * math.sin(k * math.pi), 1 + k) * w * 0.85, body:Lerp(foam, 0.3), if row.glow > 0.5 then Enum.Material.Neon else row.mat, math.min(0.95, row.tr + 0.5 * k))
				end
			end
			local land = c.wait + c.fall
			p:ring(land, g, c.radius * 1.5, foam, 0.4)
			p:skirt("land", land, g, c.radius * 0.8, if row.name == "lava" then row.dust else foam, 9)
			if t > land then
				puddle(p, g, c.radius * 1.15 * Num.out(Num.part(t, land, land + c.time), 1.5), row, Num.part(t, c.stop - 0.7, c.stop), p.seed, t)
			end
			if row.glow > 0.5 then
				p.e:lamp(g.p + V3(0, 6, 0), body, 5 * Num.part(t, land, land + 0.1) * (1 - Num.part(t, c.stop - 0.8, c.stop)), 34)
				p.e:lamp(pot + V3(0, S, 0), body, 2.5 * born, 18)
				p:embers("em", if t > land and t < c.stop - 0.8 then 26 else 0, CFrame.new(g.p + V3(0, 0.6, 0)), V3(c.radius * 1.5, 0.4, c.radius * 1.5), body, 10)
			end
		end,
	},
}
