-- Pieces that come from above, and the one that changes what somebody is made of.
local Kit = script.Parent.Parent
local Figures = require(Kit.Figures)
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Pen = require(Kit.Pen)
local V3, WHITE, BLACK, A, R = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0), CFrame.Angles, math.rad
-- how far the lowest point lies under the zero of the shape, at size 1, and how deep it sinks into the floor
local LOW = { anchor = { 2.55, 0.35 }, anvil = { 0.5, 0.04 }, bathtub = { 0.5, 0.03 }, cauldron = { 1.2, 0.04 }, rock1 = { 0.8, 0.2 }, skull = { 0.5, 0.06 }, sword = { 3.2, 0.9 }, crystal1 = { 0, 0 } }
local LOOK = { anchor = { Color3.fromRGB(70, 74, 86), "Metal" }, anvil = { Color3.fromRGB(62, 64, 74), "Metal" }, bathtub = { Color3.fromRGB(238, 240, 244), "SmoothPlastic" }, cauldron = { Color3.fromRGB(52, 54, 62), "Metal" }, skull = { Color3.fromRGB(226, 216, 190), "SmoothPlastic" }, sword = { Color3.fromRGB(190, 196, 210), "Metal" } }
return {
	fall = {
		say = "Something heavy falls out of the sky: anchor, bathtub, anvil, cauldron, rock1, skull, sword. Its shadow grows, it lands, jolts, stays, sinks away.",
		set = { what = "anchor", size = 3.4, high = 62, wait = 0.35, time = 0.5, stay = 1.4, damage = 38, push = 44, radius = 0, fire = false, chain = true, tilt = 9 },
		stuff = "stone",
		marks = { "hit", "gone" },
		plan = function(c)
			c.low = LOW[c.what] or { 0.5, 0.1 }
			c.hit = c.wait + c.time
			c.wide = c.size * (if c.what == "anchor" then 1.5 elseif c.what == "sword" then 0.9 else 1.15)
			c.stop = c.hit + c.stay + 1.6
			c.marks, c.spots = { hit = c.hit, gone = c.hit + c.stay }, { hit = c.at, gone = c.at }
			c.zones = { { t0 = c.hit, at = c.at, r = if c.radius > 0 then c.radius else c.wide * 1.6, high = 14, damage = c.damage, push = c.push, lift = c.push * 0.7 } }
			c.wishes = { { t = c.hit, life = 0.3, shake = 1.3, wide = 4, at = c.at, reach = 90 } }
		end,
		draw = function(p, c, t)
			local row, S = c.stuff, c.size
			local g = Ground.under(c.at)
			local H = c.hit
			local lk = LOOK[c.what]
			local col = if lk and row.name == "stone" then lk[1] else row.color
			local mat = if lk and row.name == "stone" then (Enum.Material :: any)[lk[2]] else row.mat
			local k = Num.part(t, c.wait, H)
			p.e:flat("glow_soft", Ground.frame(g, Vector3.zAxis, 0.08), c.wide * (4.6 - 1.7 * k), BLACK, 0.92 - 0.6 * k + Num.part(t, H, H + 0.1), { glow = 0, z = 0.1 })
			if t < H then
				p.e:flat("ring_thin", Ground.frame(g, Vector3.zAxis, 0.12), c.wide * (4.6 - 1.4 * k), c.color, 0.8 - 0.6 * k, { glow = 0.6, bright = 1.5 })
			end
			local y = c.high * (1 - k * k * (0.55 + 0.45 * k))
			local sink = Num.into(Num.part(t, H + c.stay, H + c.stay + 0.8), 2)
			local u = t - H
			local jolt = if u > 0 then math.exp(-u * 8) * math.sin(u * 42) else 0
			local squash = 1 - 0.12 * math.exp(-math.max(0, u) * 14) * (if u > 0 then 1 else 0)
			local tilt = R(c.tilt * (if u > 0 then 1 else 0.4) + jolt * 5)
			local base = g.p + V3(0, y + (c.low[1] - c.low[2]) * S - sink * S * (c.low[1] + 1.2) - (if u > 0 then 0 else 0), 0)
			local cf = CFrame.new(base) * A(tilt, c.seed % 6 + (1 - k) * 1.2, tilt * 0.6)
			if sink < 1 and t > c.wait * 0.3 then
				local turn = if c.what == "sword" then A(-math.pi / 2, 0, 0) else CFrame.identity
				p.e:shape(c.what, cf * turn, (if c.what == "sword" then V3(1, 1, 1) else V3(1 / squash, squash, 1 / squash)) * S, col, mat, 0)
				if c.what == "anchor" and c.chain then -- its chain whips after it
					local n = 12
					local link = S * 0.42
					for i = 0, n - 1 do
						local slack = if u > 0 then Num.soft(Num.part(u, 0.02 * i, 0.02 * i + 0.4)) else 0
						local function at(q: number): Vector3
							local up = cf.Position + V3(math.sin(q * 0.8 + t * 6) * 0.25 * q * 0.2, q * link * 0.74, math.cos(q * 0.7 + t * 5) * 0.25 * q * 0.2)
							local a = q * 0.42 + c.seed
							local r = c.wide * 1.1 + q * 0.12 * S
							local down = g.p + V3(math.cos(a) * r, 0.25 * S - sink * S * 2, math.sin(a) * r)
							local first = cf.Position:Lerp(down, Num.part(q, 0, 4))
							return up:Lerp(V3(first.X, if q < 4 then cf.Position.Y + (down.Y - cf.Position.Y) * (q / 4) ^ 1.6 else down.Y, first.Z), slack)
						end
						local x, z = at(i), at(i + 1)
						Figures.link(p.e, x, z, i, link, col:Lerp(WHITE, 0.08 * (i % 2)), mat, 0)
					end
				end
			end
			if t > c.wait and t < H then
				local tail = {}
				for i = 0, 6 do
					tail[i + 1] = base + V3(0, S * 0.8 + i * S * 1.5 * k, 0)
				end
				if c.fire then
					p:tail(tail, S * 1.6, if row.glow > 0.3 then c.color else Color3.fromRGB(255, 130, 40))
					p:flames("fire", 70, CFrame.new(base + V3(0, S * 0.4, 0)), V3(S, S, S), S * 1.8, Color3.fromRGB(255, 130, 40), { bare = true })
				else
					for i = 1, 5 do
						local d = Num.dir(i * 1.3) * c.wide * 0.6
						p.e:band("spark_streak", { base + d + V3(0, S, 0), base + d + V3(0, S + 12 * k, 0) }, 0.5, WHITE, 0.45, { glow = 0.5 })
					end
				end
			end
			p:blow("hit", H, g, c.wide * 2.6, row, { stay = c.stay, hot = if c.fire then Color3.fromRGB(255, 130, 40) else nil, high = if c.what == "anchor" or c.what == "sword" then 0.42 else 0.8, stones = 10 })
		end,
	},
	swing = {
		say = "A great pendulum swings down from the sky, through the aim and up again, several times: anchor or blade on a chain.",
		set = { what = "anchor", size = 2.6, high = 30, wide = 52, times = 2, beat = 1.15, damage = 26, push = 62, across = false },
		stuff = "iron",
		marks = { "hit", "gone" },
		plan = function(c)
			c.stop = c.times * c.beat + 0.7
			c.axis = if c.across then c.dir else c.dir:Cross(Vector3.yAxis)
			c.top = Ground.under(c.at).p + V3(0, c.high, 0)
			c.angle = function(t: number): number
				return R(c.wide) * math.cos(math.pi * t / c.beat)
			end
			c.marks, c.spots = { hit = {}, gone = c.times * c.beat }, { hit = {}, gone = c.at }
			for i = 1, c.times do
				c.marks.hit[i], c.spots.hit[i] = (i - 0.5) * c.beat, c.at
				local way = c.axis * (if i % 2 == 1 then -1 else 1)
				table.insert(c.zones, { t0 = (i - 0.5) * c.beat - 0.13, t1 = (i - 0.5) * c.beat + 0.13, at = function(t: number)
					return c.top + c.axis * math.sin(c.angle(t)) * (c.high - 3) - V3(0, math.cos(c.angle(t)) * (c.high - 3), 0)
				end, r = c.size * 1.3, high = 9, damage = c.damage, push = c.push, lift = 30, along = true, dir = way })
				table.insert(c.wishes, { t = (i - 0.5) * c.beat, life = 0.12, shake = 0.6, at = c.at, reach = 60 })
			end
		end,
		draw = function(p, c, t)
			local row, S = c.stuff, c.size
			local born = Num.part(t, 0, 0.2) * (1 - Num.part(t, c.stop - 0.5, c.stop - 0.1))
			local function put(z: number): (Vector3, Vector3)
				local a = c.angle(math.clamp(z, 0, c.times * c.beat))
				local d = c.axis * math.sin(a) - V3(0, math.cos(a), 0)
				return c.top, d
			end
			local top, d = put(t)
			local L = c.high - S * (if c.what == "anchor" then 2.75 else 4.4)
			if born > 0.03 then
				local n = 16
				local link = L / n / 0.72
				for i = 0, n - 1 do
					local x, z = top + d * L * i / n, top + d * L * (i + 1) / n
					Figures.link(p.e, x, z, i, link * born, row.color:Lerp(row.light, 0.2 * (i % 2)), row.mat, row.tr)
				end
				local at = top + d * L
				local cf = CFrame.fromMatrix(at, c.axis:Cross(d).Unit, -d, c.axis:Cross(d).Unit:Cross(-d))
				if c.what == "anchor" then
					p.e:shape("anchor", cf * A(0, math.pi / 2, 0), S * born, row.color, row.mat, row.tr)
				else
					p.e:shape(c.what, cf * A(-math.pi / 2, 0, 0), S * 1.2 * born, row.color, row.mat, row.tr)
				end
				local fast = math.abs(math.sin(math.pi * t / c.beat))
				if fast > 0.45 and t < c.times * c.beat then -- the air behind it
					for q = 0, 2 do
						local pts = {}
						for i = 0, 9 do
							local top2, d2 = put(t - i * 0.022)
							pts[i + 1] = top2 + d2 * (L + S * (0.6 + 0.9 * q))
						end
						p.e:band("spark_streak", pts, function(k: number)
							return S * 0.5 * (1 - k)
						end, if row.glow > 0.2 then c.color else WHITE, function(k: number)
							return 1 - (fast - 0.45) * 1.3 * (1 - k)
						end, { glow = 0.7, bright = 1.5 })
					end
				end
				p.e:flat("whirl", CFrame.new(top) * A(0, t * 2, 0), 9 * born, row.dust, 0.35, { glow = 0 })
				p:mist("cloud", 14, CFrame.new(top), V3(7, 1.5, 7), 6, row.dust, 2, 0.3)
				p:shade(at + d * S * 2, S * 1.4, 0.6)
			end
			local g = Ground.under(c.at)
			for i, h in c.marks.hit do
				p:skirt("h" .. i, h, g, S * 2.1, g.color:Lerp(WHITE, 0.3), 9)
				p:sparks("h" .. i, h, g.p + V3(0, 0.6, 0), 26, 52, Color3.fromRGB(255, 190, 90), c.axis * (if i % 2 == 1 then -1 else 1) + V3(0, 0.6, 0), 30)
				p:cracks(h, g, S * 1.5, nil, 1.5)
				p:flash("h" .. i, h, g.p + V3(0, 3, 0), S * 1.6, WHITE)
			end
		end,
	},
	change = {
		say = "Somebody's whole body turns to another stuff for a while (stone, gold, ice, ink, shadow ...), then back: a shell runs up from the feet. place = self or target.",
		set = { time = 2.5, run = 0.35, clear = 0 },
		stuff = "gold",
		marks = { "done", "back" },
		plan = function(c, s)
			c.stop = c.time + 0.6
			c.marks = { done = c.run, back = c.time }
			c.who = c.person or (if c.place == "self" or c.def.home == "self" then s.caster else s.target)
		end,
		draw = function(p, c, t)
			local row = c.stuff
			local who = c.who
			local root = who and who.Parent and who:FindFirstChild("HumanoidRootPart")
			if not root then
				return
			end
			if not c.keep then
				c.keep = {}
				for _, d in who:GetDescendants() do
					if d:IsA("BasePart") and d ~= root and d.Transparency < 0.9 then
						table.insert(c.keep, { d, d.Color, d.Material, d.Transparency })
					end
				end
			end
			local feet = root.Position.Y - 3
			local line = feet - 0.4 + 6.4 * Num.part(t, 0, c.run) - 6.6 * Num.part(t, c.time, c.time + c.run)
			for _, k in c.keep do
				local d = k[1]
				local on = d.Position.Y < line
				d.Color = if on then row.color:Lerp(row.dark, 0.15) else k[2]
				d.Material = if on then row.mat else k[3]
				d.Transparency = if on then math.max(k[4], c.clear) else k[4]
			end
			if t < c.run or t > c.time and t < c.time + c.run then
				local cf = CFrame.new(root.Position.X, line, root.Position.Z)
				p.e:flat("ring_wave", cf * A(0, t * 5, 0), 5.4, c.color:Lerp(WHITE, 0.4), 0, { glow = 0.9, bright = 2 })
				p.e:flat("glow_soft", cf, 6, c.color, 0.4, { glow = 1 })
				p:embers("line", 60, cf, V3(3, 0.3, 3), c.color, 5)
			end
			p:flash("done", c.run, root.Position, 6, c.color)
			p.low = feet
			p:bits("back", c.time, CFrame.new(root.Position), V3(2, 5, 1.4), 16, 14, 0.7, row, { life = 1 })
			if t > c.run and t < c.time then
				local z = (t * 0.9) % 1.2 -- a glint wanders over him
				p.e:flat("glint_star4", Num.face(root.Position + V3(0.7, 2.4 - 4 * z, -0.8), Vector3.yAxis) * A(0, 0, 0), 0.05, WHITE, 0.5)
				p:burst("glint" .. math.floor(t / 0.5), math.floor(t / 0.5) * 0.5, 1, CFrame.new(root.Position + V3(1.1 * math.sin(t * 9), 1.8 * math.cos(t * 7), 0.9)), nil, function()
					return { Texture = "glint_star4", Color = ColorSequence.new(WHITE), Size = Pen.ns({ 0, 0 }, { 0.4, 1 }, { 1, 0 }), Lifetime = NumberRange.new(0.35), Speed = NumberRange.new(0), LightEmission = 1, Brightness = 2, ZOffset = 1.5 }
				end)
			end
		end,
		finish = function(_, c)
			for _, k in c.keep or {} do
				k[1].Color, k[1].Material, k[1].Transparency = k[2], k[3], k[4]
			end
			c.keep = nil
		end,
	},
}
