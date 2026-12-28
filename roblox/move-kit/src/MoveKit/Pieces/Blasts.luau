-- Pieces that go off at one place: the heavy blow, the wave that spreads on the ground, the splash.
local Kit = script.Parent.Parent
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Pen = require(Kit.Pen)
local V3, WHITE, BLACK = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0)
return {
	blow = {
		say = "A heavy blow into the ground. The stuff decides what flies: fire burns, ice splinters, stone only breaks the floor.",
		set = { size = 22, radius = false, damage = 30, push = 46, stay = 2.6, high = 1, stones = 9, flat = false, shake = 1, pure = false },
		stuff = "stone",
		marks = { "hit" },
		plan = function(c)
			c.spot = Ground.under(c.at)
			c.stop = math.max(3.4, c.stay + 1.2)
			c.marks, c.spots = { hit = 0 }, { hit = c.spot.p }
			local r = c.radius or c.size * 0.62
			c.zones = { { t0 = 0, at = c.spot.p, r = r, high = c.size * 0.8, damage = c.damage, push = c.push, lift = c.push * 0.75 } }
			c.wishes = { { t = 0, life = 0.35, shake = c.shake, wide = 4, back = 2, at = c.spot.p, reach = c.size * 4 } }
		end,
		draw = function(p, c)
			p.low = c.spot.p.Y
			p:blow("b", 0, c.spot, c.size, c.stuff, { stay = c.stay, high = c.high, stones = c.stones, flat = c.flat, pure = c.pure })
			if c.stuff.name == "ice" or c.stuff.name == "crystal" or c.stuff.name == "frost" or c.stuff.name == "gold" or c.pure then
				p:bits("own", 0, CFrame.new(c.spot.p + V3(0, 1.5, 0)), V3(3, 1, 3), 26, c.size * 1.7, c.size * 0.07, c.stuff, { life = 1.1 })
			end
		end,
	},
	surge = {
		say = "A wave that spreads on the ground, all round or in a fan (arc). Fire burns on behind it, water runs, ice and stone stand up for a moment. float = seconds: whoever it touches hangs in the air so long (ghost fire).",
		set = { radius = 30, time = 0.85, arc = 360, tall = 7, damage = 18, push = 38, lift = 24, burn = 1.2, float = 0 },
		stuff = "fire",
		home = "self",
		marks = { "edge", "caught" },
		plan = function(c, s)
			c.spot = Ground.under(c.at)
			c.stop = c.time + c.burn + 1
			c.reach = Ground.around(c.spot.p, c.radius, 16)
			c.marks, c.spots = { edge = c.time }, { edge = c.at + s.dir * c.radius }
			c.face = s.dir
			c.zones = { { t0 = 0.02, t1 = c.time, at = c.spot.p, r = function(t: number)
				return c.radius * Num.out((t - 0.02) / c.time, 1.8)
			end, inner = 7, high = c.tall + 2, arc = if c.arc < 360 then c.arc else nil, dir = s.dir, damage = c.damage, push = c.push, lift = c.lift } }
			if c.float > 0 then
				local z = c.zones[1]
				z.hold, z.mark, z.after, z.throw, z.throwup = c.float, "caught", c.damage, 6, -30
				c.stop = c.time + math.max(c.burn, c.float) + 1
			end
			c.wishes = { { t = 0, life = 0.4, shake = 0.7, back = 4, up = 2, at = c.spot.p, reach = c.radius * 2.4 } }
		end,
		seat = function(_, h, k)
			local q = Num.soft(k / 0.7) * (1 - Num.into(Num.part(k, h.life - 0.15, h.life), 2) * 0.3)
			return CFrame.new(h.from + V3(0, 6.5 * q + 0.4 * math.sin(k * 3), 0)) * CFrame.Angles(0.5 * math.sin(k * 1.4), k * 1.3, 0.4 * math.cos(k * 1.7))
		end,
		draw = function(p, c, t)
			for i, h in c.held do -- a column of ghost light under everybody who hangs
				local u = t - h.t
				local r = h.who and h.who.Parent and h.who:FindFirstChild("HumanoidRootPart")
				if r and u > 0 and u < h.life then
					local g = Ground.under(h.from)
					local on = math.min(1, u * 4, (h.life - u) * 5)
					for q = 0, 2 do
						local pts = {}
						for w = 0, 9 do
							pts[w + 1] = g.p + Num.dir(q * 2.1 + w * 0.8 - t * 5) * (2.4 - 0.1 * w) + V3(0, (r.Position.Y - g.p.Y + 2) * w / 9, 0)
						end
						p.e:band("band_fire", pts, 1.5 * on, c.stuff.color:Lerp(WHITE, 0.25 * q), function(w: number)
							return 1 - on * 0.8 * math.sin(math.clamp(w, 0.02, 0.98) * math.pi)
						end, { glow = 0.8, bright = 1.7 })
					end
					p:embers("up" .. i, 22, CFrame.new(r.Position - V3(0, 2, 0)), V3(3, 3, 3), c.stuff.color, 7)
					p.e:lamp(r.Position, c.stuff.color, 3 * on, 16)
				end
			end
			local sp, row = c.spot, c.stuff
			p.low = sp.p.Y
			local full = c.arc >= 360
			local name = row.name
			local hot = row.glow > 0.5
			if full then
				p:ring(0, sp, c.radius * 1.06, row.color, c.time * 1.1, 0.06)
			end
			p:flash("go", 0, sp.p + V3(0, 1.6, 0), 11, row.color)
			local n = math.floor((if full then 34 else math.max(9, c.arc / 8)) * math.clamp(c.radius / 28, 0.7, 1.3))
			local base = math.atan2(c.face.Z, c.face.X)
			for i = 1, n do
				local h, h2 = Num.hash(i, p.seed), Num.hash(i, p.seed + 2)
				local a = if full then Num.ring(i, n, p.seed, 0.7) else base + math.rad(c.arc) * ((i - 0.5) / n - 0.5) + (h - 0.5) * 0.08
				local d = Num.dir(a)
				local wall = c.reach[1 + math.floor((a % 6.2832) / 6.2832 * 16) % 16]
				local k = Num.out(Num.part(t - 0.05 * h, 0, c.time), 1.8)
				local r = c.radius * k * (0.93 + 0.1 * h2)
				if r > wall then
					continue
				end
				local pos = sp.p + d * r
				local low = 1 - Num.part(t, c.time, c.time + 0.35)
				local tall = c.tall * (0.55 + 0.75 * h * h) * (0.35 + 0.65 * math.min(1, k * 2.4)) * low
				if name == "water" or name == "slime" or name == "ink" then
					if tall > 0.2 then
						local w = 2.4 * c.radius / n * (1.5 + k)
						p.e:shape("tongue", CFrame.lookAt(pos, pos + d) * CFrame.Angles(-0.5 - 0.5 * k, 0, 0), V3(w * 1.7, tall, tall * 1.5), row.color:Lerp(row.light, 0.25 + 0.4 * h), row.mat, row.tr)
						p.e:part("Ball", CFrame.new(pos - d * 1.2) * CFrame.Angles(0, -a, 0), V3(5, tall * 0.55, w * 3.2), row.color, row.mat, row.tr + 0.1)
					end
					if i % 2 == 0 then
						p:burst("spray" .. i, c.time * 0.35, 5, CFrame.lookAt(sp.p + d * c.radius * 0.55 + V3(0, c.tall * 0.5, 0), sp.p + d * 99), V3(3, 1, 1), function()
							return { Texture = "flip_smoke_4x4", Color = ColorSequence.new(row.light), Size = Pen.ns({ 0, 1 }, { 1, 3 }), Transparency = Pen.ns({ 0, 0.4 }, { 1, 1 }), Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(8, 24), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(25, 25), Drag = 2, Acceleration = V3(0, -12, 0) }
						end)
					end
				elseif hot then
					-- every tongue is one picture that lives a whole flame while it runs outwards
					for lap = 1, 3 do
						local at = c.time * ({ 0.06, 0.32, 0.62 })[lap] + 0.05 * h
						local rr = c.radius * Num.out(at / c.time, 1.8)
						if rr < wall then
							local size = c.tall * ({ 0.7, 1, 0.92 })[lap] * (0.6 + 0.7 * h2 * h2)
							p:burst(`f{i}.{lap}`, at, 1, CFrame.lookAt(sp.p + d * rr + V3(0, size * 0.4, 0), sp.p + d * 200 + V3(0, size * 0.4, 0)), nil, function()
								return { Texture = "flip_flame_4x4", Color = Pen.cs({ 0, row.color:Lerp(WHITE, 0.6) }, { 0.25, row.color:Lerp(WHITE, 0.3) }, { 0.6, row.color }, { 1, row.dark }), Size = Pen.ns({ 0, size * 0.3 }, { 0.25, size * 0.6 }, { 1, size * 0.5 }), Transparency = Pen.ns({ 0, 0 }, { 0.75, 0.05 }, { 1, 1 }), Lifetime = NumberRange.new(0.42 + 0.25 * h), Speed = NumberRange.new(c.radius * ({ 2.1, 1.1, 0.5 })[lap]), Drag = 2.4, EmissionDirection = Enum.NormalId.Front, Rotation = NumberRange.new(-12 + 24 * h), LightEmission = 0.4, Brightness = 2.3 }
							end)
						end
					end
				else
					local up = Num.over(Num.part(k, 0.02 + 0.0 * h, 0.12), 0.2) * low
					local w = 2 * math.pi * r / n * (c.arc / 360)
					p.e:shape(row.bit[1 + i % #row.bit], CFrame.lookAt(pos, pos + d) * CFrame.Angles(-0.5 - 0.3 * h, 0, h2), V3(math.max(2, w) * 1.3, tall * (if row.bit[1] == "rock1" then 0.5 else 1.1), math.max(2, w)) * math.max(up, 0.01), (if row.name == "stone" then sp.color else row.color):Lerp(row.dark, h * 0.4), row.mat, row.tr)
				end
			end
			if hot then
				-- a closed wall of fire runs out with the tongues in front of it
				local k = Num.out(Num.part(t, 0, c.time), 1.8)
				local low = 1 - Num.part(t, c.time * 0.85, c.time + 0.3)
				if low > 0 and k > 0.02 then
					for q = 0, 1 do
						local pts, m = {}, 30
						for i = 0, m do
							local a: number = if full then i / m * 6.283 else base + math.rad(c.arc) * (i / m - 0.5)
							local r = math.min(c.radius * k * (0.97 - 0.07 * q) + 0.5 * math.sin(a * 7 + t * 9), c.reach[1 + math.floor((a % 6.2832) / 6.2832 * 16) % 16] :: number)
							pts[i + 1] = sp.p + Num.dir(a) * r + V3(0, c.tall * (0.24 - 0.04 * q) * math.min(1, k * 2.5) * low, 0)
						end
						local w = c.tall * (0.62 - 0.12 * q) * math.min(1, k * 2.5) * low
						p.e:band("band_fire", pts, function(u: number)
							return w * (1 + 0.28 * math.sin(u * 47 + t * 21) + 0.16 * math.sin(u * 113 - t * 27))
						end, if q == 0 then row.color else row.color:Lerp(row.light, 0.6), 0.05, { glow = 0.35, bright = 1.9 })
					end
				end
				local rest = 1 - Num.part(t, c.time + c.burn * 0.4, c.time + c.burn)
				if t > c.time * 0.5 and rest > 0 then
					for q = 1, 6 do
						local a = if full then q / 6 * 6.283 + p.seed else base + math.rad(c.arc) * (q / 7 - 0.5)
						local r = c.radius * (0.55 + 0.4 * Num.hash(q, p.seed + 8))
						p:flames("rest" .. q, 9 * rest, CFrame.new(sp.p + Num.dir(a) * r), V3(6, 0.2, 6), c.tall * 0.42, row.color, { bare = true })
					end
				end
				if full then
					p.e:flat("nebula", Ground.frame(sp, Vector3.zAxis, 0.07), 2.3 * c.radius * Num.out(t / c.time, 1.8), BLACK, 0.35 + 0.65 * Num.part(t, c.time + 0.6, c.stop), { glow = 0, z = 0.12 })
				end
				p:lamp(0, sp.p, row.color, 5, c.radius * 1.5, c.time + 0.6)
			end
			p:skirt("dust", 0.02, sp, c.radius * 0.5, if row.wet then row.light else sp.color:Lerp(row.dust, 0.5), if full then 10 else 0)
		end,
	},
	splash = {
		say = "A liquid is hit: a sheet flies up all round, its rim tears into ropes, a column shoots up, drops fall, the floor stays wet.",
		set = { size = 14, high = 1, damage = 0, push = 0, wet = 3 },
		stuff = "water",
		marks = { "hit" },
		plan = function(c)
			c.spot = Ground.under(c.at)
			c.stop = 1.3 + c.wet
			c.marks, c.spots = { hit = 0 }, { hit = c.spot.p }
			c.zones = if c.damage > 0 or c.push > 0 then { { t0 = 0, at = c.spot.p, r = c.size * 0.7, damage = c.damage, push = c.push, lift = c.push * 0.7 } } else {}
			c.wishes = { { t = 0, life = 0.2, shake = 0.45, at = c.spot.p, reach = 50 } }
		end,
		draw = function(p, c, t)
			local sp, row, S = c.spot, c.stuff, c.size
			p.low = sp.p.Y
			for i, w in { { 0, 1, 1, 0 }, { 0.09, 0.55, 1.45, 1.1 } } do
				local k = Num.part(t, w[1], w[1] + 0.85)
				if k > 0 and k < 1 then
					local out = Num.out(k, 2.4)
					local h = 4 * k * (1 - k) * 0.72 + 0.12 * (1 - k)
					local r = S * 0.52 * w[2] * (0.35 + 0.65 * out)
					local cf = CFrame.new(sp.p - V3(0, 0.2, 0)) * CFrame.Angles(0, w[4] + p.seed, 0)
					local see = row.tr + 0.75 * Num.part(k, 0.6, 1)
					p.e:shape("splashcrown", cf, V3(r, S * 0.62 * w[3] * h * c.high, r), row.color:Lerp(row.light, 0.42), Enum.Material.SmoothPlastic, math.min(0.98, see + 0.12))
					p.e:shape("splashcrown", cf * CFrame.Angles(0, 0.35, 0), V3(r * 0.86, S * 0.5 * w[3] * h * c.high, r * 0.86), row.light, Enum.Material.SmoothPlastic, math.min(0.98, see + 0.3))
					p.e:shape("splashcrown", cf * CFrame.Angles(0, 0.17, 0), V3(r * 1.03, S * 0.66 * w[3] * h * c.high, r * 1.03), row.light:Lerp(Color3.new(1, 1, 1), 0.5), Enum.Material.ForceField, math.min(0.98, see + 0.1)) -- light on the thin rim
				end
			end
			local k = Num.part(t, 0.16, 1.05)
			if k > 0 and k < 1 then
				local h = S * 1.05 * c.high * 4 * k * (1 - k)
				p.e:shape("tongue", CFrame.new(sp.p) * CFrame.Angles(0, p.seed, 0), V3(S * 0.34 * (1 - 0.6 * k), h, S * 0.34 * (1 - 0.6 * k)), row.color:Lerp(row.light, 0.4), Enum.Material.SmoothPlastic, row.tr + 0.1)
				p.e:shape("blob", CFrame.new(sp.p + V3(S * 0.06, h * 1.12, 0)), S * 0.045 * (1 + 0.2 * math.sin(t * 30)), row.color:Lerp(row.light, 0.4), row.mat, row.tr)
			end
			p.e:lamp(sp.p + V3(0, S * 0.55, 0), row.light, 2.4 * (1 - Num.part(t, 0.35, 1.1)), S * 2)
			p:column("up", 0, sp.p, S * 0.62 * c.high, row.light:Lerp(row.color, 0.25), { life = 0.8 })
			p:drops("d", 0.02, CFrame.new(sp.p + V3(0, 1, 0)), V3(S * 0.3, 0.4, S * 0.3), 60, S * 3.1, row.color, S * 0.035, 46)
			p:bits("b", 0.03, CFrame.new(sp.p + V3(0, 1.4, 0)), V3(S * 0.4, 0.5, S * 0.4), 16, S * 1.7, S * 0.035, { bit = { "blob" }, color = row.color, light = row.light, mat = row.mat, tr = row.tr }, { life = 1.1 })
			p:skirt("foam", 0.03, sp, S * 0.62, row.light, 11, { speed = 0.8 })
			p:ring(0, sp, S * 1.05, row.light, 0.5)
			local wet = Num.out(Num.part(t, 0, 0.4)) * (1 - Num.part(t, c.stop - 1.2, c.stop))
			p.e:flat("nebula", Ground.frame(sp, Vector3.zAxis, 0.07) * CFrame.Angles(0, p.seed, 0), S * 2.1, row.dark:Lerp(BLACK, 0.4), 1 - 0.6 * wet, { glow = 0, z = 0.12 })
			p.e:flat("dust_ring", Ground.frame(sp, Vector3.zAxis, 0.1), S * 1.9 * Num.out(Num.part(t, 0, 0.6)), row.light, 0.35 + 0.65 * Num.part(t, 0.4, 1.8), { glow = 0.2, z = 0.2 })
		end,
	},
}
