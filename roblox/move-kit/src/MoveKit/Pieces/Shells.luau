-- Pieces that hold somebody or keep something out: bubble, block of ice, cage, rope and chain, hands out of the floor.
local Kit = script.Parent.Parent
local Easel = require(Kit.Easel)
local Figures = require(Kit.Figures)
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Pen = require(Kit.Pen)
local V3, WHITE, BLACK, A = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0), CFrame.Angles
local function where(m: any): Vector3?
	local r = m and m.Parent and m:FindFirstChild("HumanoidRootPart")
	return r and r.Position
end
return {
	bubble = {
		say = "A round shell. mode prison: closes round the person at the aim, lifts and carries him, bursts. mode shield: stands round the caster and throws others back.",
		set = { mode = "prison", size = 8, hold = 2.2, rise = 9, time = 3, damage = 0, last = 18, push = 34 },
		stuff = "water",
		marks = { "caught", "pop" },
		plan = function(c, s)
			local hold = c.mode == "prison"
			c.life = if hold then c.hold + 0.25 else c.time
			c.stop = c.life + 0.9
			c.home = if hold then c.at else s.feet
			c.marks, c.spots = { pop = c.life }, { pop = c.home + V3(0, 3 + (if hold then c.rise else 0), 0) }
			if hold then
				c.seats = 1
				c.zones = { { t0 = 0.15, t1 = 0.3, at = c.at, r = c.size * 0.55, damage = c.damage, hold = c.hold, till = true, mark = "caught", after = c.last, throw = 12, throwup = 4 } }
			else
				c.zones = { { t0 = 0, t1 = c.time, every = 0.35, at = s.feet, r = c.size * 0.55, damage = c.damage, push = c.push } }
			end
			c.wishes = { { t = c.life, life = 0.1, shake = 0.4, at = c.home, reach = 40 } }
		end,
		seat = function(c, h, k)
			local up = Num.soft(k / 1.1) * c.rise
			return CFrame.new(Ground.under(c.at).p + V3(0, 3.4 + up + math.sin(k * 3) * 0.3, 0)) * A(math.sin(k * 1.7) * 0.4, k * 1.1, math.cos(k * 2.1) * 0.3)
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local born = Num.over(Num.part(t, 0, 0.28), 0.12)
			local prison = c.mode == "prison"
			local mid = if prison then Ground.under(c.at).p + V3(0, 3.4 + Num.soft((t - 0.15) / 1.1) * c.rise + math.sin((t - 0.15) * 3) * 0.3, 0) else (where(s.caster) or c.home + V3(0, 3, 0))
			if t < c.life then
				local late = Num.part(t, c.life - 0.35, c.life)
				local wob = 0.03 + 0.05 * late
				local S = c.size * born * (1 + 0.1 * late)
				local size = V3(1 + wob * math.sin(t * 8), 1 + wob * math.sin(t * 8 + 2), 1 + wob * math.sin(t * 7 + 4)) * S
				local cf = CFrame.new(mid) * A(t * 0.5, t * 0.8, 0)
				p.e:part("Ball", CFrame.new(mid), size, row.color, Enum.Material.Glass, 0.74)
				p.e:part("Ball", CFrame.new(mid), size * 0.985, row.color:Lerp(row.light, 0.4), Enum.Material.ForceField, 0.35)
				-- streams that wander over the skin
				for q = 1, 4 do
					local pts = {}
					local o = cf * A(q * 1.3, q * 2.1, 0)
					for i = 0, 9 do
						local w = i / 9 * 2.5 + t * (1.2 + 0.3 * q)
						pts[i + 1] = (o * CFrame.new(math.cos(w) * S * 0.505, math.sin(w * 1.0) * S * 0.18 * math.sin(q + t), math.sin(w) * S * 0.505)).Position
					end
					p.e:band("spark_streak", pts, function(k: number)
						return S * 0.05 * math.sin(k * math.pi)
					end, row.light, function(k: number)
						return 1 - 0.65 * math.sin(k * math.pi)
					end, { glow = 0.7, bright = 1.5 })
				end
				-- the light of a window on the skin: two bent strokes on the side of the camera
				local look = CFrame.lookAt(mid, if Easel.eye then Easel.eye[1] else mid + V3(0, 0.4, 1))
				for q, h in { { 2.0, 2.75, 0.05, 0.12 }, { 5.35, 5.75, 0.028, 0.35 } } do
					local pts = {}
					for i = 0, 5 do
						local w = h[1] + (h[2] - h[1]) * i / 5
						pts[i + 1] = (look * CFrame.new(-math.cos(w) * S * 0.38, math.sin(w) * S * 0.38, -S * 0.32)).Position
					end
					p.e:band("band_soft", pts, function(k: number)
						return S * h[3] * (0.25 + math.sin(k * math.pi))
					end, WHITE, h[4], { glow = 0.6, bright = 1.4, z = 0.1 })
				end
				if row.wet then
					for i = 1, 6 do -- small bubbles rise inside
						local k = (t * 0.7 + Num.hash(i, c.seed)) % 1
						local d = Num.dir(i * 2.4) * S * 0.24 * math.sin(k * math.pi)
						p.e:part("Ball", CFrame.new(mid + d + V3(0, (k - 0.5) * S * 0.8, 0)), V3(1, 1, 1) * S * 0.035 * (1 + k), WHITE, Enum.Material.Glass, 0.4)
					end
				else
					p:embers("in", 14, CFrame.new(mid), V3(S, S, S) * 0.7, c.color, 3)
				end
				p:shade(mid, S * 0.5, 0.5)
				if row.glow > 0.3 then
					p.e:lamp(mid, c.color, 2.5, S * 2.4)
				end
			end
			p:flash("in", 0, mid, c.size * 0.9, row.light)
			c.popAt = if t < c.life then mid else c.popAt or mid
			local z = c.popAt
			p:flash("pop", c.life, z, c.size * 0.8, row.light)
			p.low = Ground.under(c.home).p.Y
			p:bits("pop", c.life, CFrame.new(z), V3(1, 1, 1) * c.size * 0.7, 24, c.size * 2.4, c.size * 0.07, { bit = if row.wet then { "blob" } else { "splinter" }, color = row.color, light = row.light, mat = row.mat, tr = row.tr }, { life = 0.9 })
			p:drops("pop", c.life, CFrame.new(z), V3(1, 1, 1) * c.size * 0.6, 46, c.size * 3.2, row.color, 0.35, 180)
			p:burst("ring", c.life, 1, CFrame.new(z), nil, function()
				return { Texture = "ring_thin", Color = ColorSequence.new(row.light), Size = Pen.ns({ 0, c.size * 0.5 }, { 1, c.size * 1.3 }), Transparency = Pen.ns({ 0, 0.1 }, { 1, 1 }), Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), LightEmission = 0.6, Brightness = 1.6 }
			end)
		end,
	},
	block = {
		say = "Whoever stands there freezes into a block (ice, crystal, stone, gold) and is broken out at the end.",
		set = { radius = 5, hold = 2.2, damage = 8, last = 22, size = 1 },
		stuff = "ice",
		marks = { "caught", "crack" },
		plan = function(c)
			c.stop = c.hold + 1.8
			c.marks, c.spots = { crack = c.hold + 0.1 }, { crack = c.at }
			c.zones = { { t0 = 0.02, t1 = 0.15, at = c.at, r = c.radius, damage = c.damage, hold = c.hold, till = true, mark = "caught", after = c.last, throw = 22, throwup = 26 } }
		end,
		limp = true,
		still = true,
		seat = function(_, h)
			return CFrame.new(h.from)
		end,
		draw = function(p, c, t)
			local row = c.stuff
			local g = Ground.under(c.at)
			p:ring(0, g, c.radius * 1.4, row.light, 0.35)
			local k = Num.out(Num.part(t, 0, 0.35)) * (1 - Num.part(t, c.stop - 0.7, c.stop))
			p.e:flat("frost_floor", Ground.frame(g, Vector3.zAxis, 0.07), c.radius * 2.6 * math.max(k, 0.2), row.light, 1 - 0.8 * k, { glow = 0.25, z = 0.14 })
			for n, h in c.held do
				local u = t - h.t
				local pos = where(h.who) or h.from
				pos = if u < h.life then pos else h.last or h.from
				h.last = pos
				local base = CFrame.new(pos - V3(0, 3, 0)) * A(0, n + c.seed, 0)
				if u < h.life then
					local up = Num.over(Num.part(u, 0, 0.22), 0.1)
					local late = Num.part(u, h.life - 0.4, h.life)
					local shiver = CFrame.new(math.sin(t * 70) * 0.09 * late, 0, math.cos(t * 63) * 0.09 * late)
					base = base * shiver
					p.e:shape("iceblock", base * CFrame.new(0, -0.3, 0), V3(6.4, 7.6 * up, 6.2) * c.size, row.color:Lerp(row.light, 0.45), row.mat, 0.45)
					p.e:shape("iceblock", base * CFrame.new(0, -0.3, 0) * A(0, 1.1, 0), V3(5.6, 6.9 * up, 5.8) * c.size, row.light, row.mat, 0.7)
					for i = 1, 9 do
						local a = Num.ring(i, 9, c.seed + n, 0.6)
						local b = Num.over(Num.part(u, 0.05 + 0.02 * i, 0.2 + 0.02 * i), 0.2)
						p.e:shape(if i % 2 == 0 then "crystal1" else "crystal3", base * A(0, a, 0) * CFrame.new(0, -0.2, -1.9) * A(-0.55 - 0.3 * Num.hash(i, 8), 0, 0), V3(3.6, (2.4 + 2.6 * Num.hash(i, c.seed)) * b, 3.6) * c.size, row.color:Lerp(row.dark, 0.3 * Num.hash(i, 2)), row.mat, row.tr)
					end
					p:mist("cold" .. n, 10, base * CFrame.new(0, 1, 0), V3(6, 1, 6), 5, WHITE, 2, 0.55)
					if late > 0 then -- it cracks before it breaks
p.e:band("band_bolt", { (base * CFrame.new(-0.6, 0.6, -2.35)).Position, (base * CFrame.new(0.3, 2.6, -2.45)).Position, (base * CFrame.new(-0.3, 5.4, -1.9)).Position }, 1.1 * late, WHITE, 0.1, { glow = 1, bright = 2 })
						p.e:band("band_bolt", { (base * CFrame.new(0.3, 2.6, -2.45)).Position, (base * CFrame.new(1.7, 4.2, -1.7)).Position }, 0.8 * late, WHITE, 0.2, { glow = 1, bright = 2 })
					end
				end
				p:flash("in" .. n, h.t, pos, 8, row.light)
				p:flash("out" .. n, h.t + h.life, pos, 9, row.light)
				p.low = g.p.Y
				p:bits("out" .. n, h.t + h.life, CFrame.new(pos), V3(4, 7, 4) * c.size, 30, 30, 1.5 * c.size, row, { life = 1.3 })
				p:skirt("out" .. n, h.t + h.life, Ground.under(pos), 6, row.dust, 9)
				p:ring(h.t + h.life, Ground.under(pos), 10, row.light, 0.35)
			end
			if #c.held == 0 then
				p:bits("none", 0.12, CFrame.new(g.p + V3(0, 1, 0)), V3(c.radius, 1, c.radius), 10, 14, 0.7, row)
			end
		end,
	},
	cage = {
		say = "Bars shoot up in a circle and close over the head like an umbrella. Holds everybody inside.",
		set = { radius = 6, tall = 11, hold = 2.6, damage = 6, last = 16, bars = 10 },
		stuff = "iron",
		marks = { "caught", "shut", "open" },
		plan = function(c)
			c.stop = c.hold + 1.2
			c.marks, c.spots = { shut = 0.35, open = c.hold }, { shut = c.at, open = c.at }
			c.zones = { { t0 = 0.12, at = c.at, r = c.radius, damage = c.damage, hold = c.hold - 0.12, mark = "caught", after = c.last, throw = 8, throwup = 20 } }
			c.wishes = { { t = 0.3, life = 0.1, shake = 0.6, at = c.at, reach = 40 } }
		end,
		seat = function(c, h)
			return CFrame.new(h.from)
		end,
		draw = function(p, c, t)
			local row = c.stuff
			local g = Ground.under(c.at)
			local up = Num.out(Num.part(t, 0, 0.2), 2)
			local shut = Num.over(Num.part(t, 0.18, 0.36), 0.12)
			local down = Num.into(Num.part(t, c.hold, c.hold + 0.35), 2)
			local spin = 0.1 * math.sin(t * 9) * math.exp(-t * 3)
			local lift = -c.tall * 1.1 * down
			for i = 1, c.bars do
				local a = i / c.bars * 6.283 + spin
				local d = Num.dir(a)
				local foot = g.p + d * c.radius + V3(0, lift, 0)
				local pts = {}
				for q = 0, 7 do -- straight, then over to the middle
					local k = q / 7
					local r = c.radius * (1 - shut * Num.part(k, 0.5, 1) ^ 1.6 * 0.97) + (1 - shut) * k * 1.5
					pts[q + 1] = g.p + d * r + V3(0, lift + c.tall * up * (if k < 0.5 then k * 1.24 else 0.62 + 0.38 * shut * math.sin((k - 0.5) * math.pi) + (1 - shut) * (k - 0.5) * 1.2), 0)
				end
				for q = 1, 7 do
					local v = pts[q + 1] - pts[q]
					p.e:part("Cylinder", CFrame.new((pts[q] + pts[q + 1]) / 2) * (Num.face(Vector3.zero, v)) * A(0, math.pi / 2, 0), V3(v.Magnitude * 1.08, 0.62, 0.62), row.color:Lerp(row.light, 0.15 * (i % 2)), row.mat, row.tr)
				end
				p.e:shape("crystal3", CFrame.new(foot) * A(0, a, 0), V3(1.6, 1.5 * up, 1.6), row.dark, row.mat, 0)
				if i % 2 == 0 then
					p:skirt("d" .. i, 0, Ground.under(g.p + d * c.radius), 2.4, g.color:Lerp(WHITE, 0.3), 3)
				end
			end
			for q, h in { 0.3, 0.6 } do -- hoops
				local r = c.radius * 1.01
				local n = 16
				local k = Num.part(t, 0.2 + 0.05 * q, 0.35 + 0.05 * q)
				for i = 1, n do
					if i / n <= k then
						local a, b = Num.dir(i / n * 6.283 + spin), Num.dir((i + 1) / n * 6.283 + spin)
						local x, y = g.p + a * r + V3(0, c.tall * h + lift, 0), g.p + b * r + V3(0, c.tall * h + lift, 0)
						p.e:part("Block", CFrame.lookAt((x + y) / 2, y), V3(0.3, 0.7, (y - x).Magnitude * 1.05), row.color:Lerp(row.dark, 0.3), row.mat, row.tr)
					end
				end
			end
			local top = g.p + V3(0, c.tall * 1.0 + lift, 0)
			if shut > 0.8 then
				p.e:part("Ball", CFrame.new(top), V3(1, 1, 1) * 1.7, row.light, row.mat, 0)
				p.e:shape("anvil", CFrame.new(top + V3(0, 0.7, 0)) * A(0, spin * 5, 0), 0.01, row.dark, row.mat, 0)
			end
			p:sparks("shut", 0.36, top, 22, 34, if row.glow > 0.2 then c.color else Color3.fromRGB(255, 190, 90))
			p:ring(0.02, g, c.radius * 1.7, row.dust, 0.35)
			if row.glow > 0.2 then
				p:floorlight(g, c.radius * 1.2, c.color, up * (1 - down))
			end
		end,
	},
	tether = {
		say = "A line from the caster (or up out of the floor: roots = n) to the person: chain, vine, rope or bolt. pull = drags him over, else it holds him.",
		set = { kind = "chain", roots = 0, reach = 45, out = 0.22, hold = 1.6, pull = true, damage = 8, last = 10, size = 1 },
		stuff = "iron",
		marks = { "caught", "back" },
		plan = function(c, s)
			c.stop = c.out + c.hold + 0.7
			c.marks, c.spots = { back = c.out + c.hold }, { back = s.feet + s.dir * 5 }
			c.seats = 1
			c.zones = { { t0 = c.out, t1 = c.out + 0.12, at = c.at, r = 5, damage = c.damage, hold = c.hold, till = true, mark = "caught", after = c.last, throw = if c.pull then 0 else 16, throwup = 8 } }
			c.wishes = { { t = c.out, life = 0.15, shake = 0.5, at = c.at, reach = 40 } }
		end,
		seat = function(c, h, k, s)
			if c.pull then
				local q = Num.part(k, 0.3, h.life * 0.72)
				q = q * q * (3 - 2 * q)
				local goal = s.feet + s.dir * 5 + V3(0, 3, 0)
				local pos = h.from:Lerp(V3(goal.X, math.max(goal.Y, h.from.Y), goal.Z), q)
				return CFrame.lookAt(pos + V3(0, math.sin(q * math.pi) * 2.2, 0), s.feet + V3(0, 3, 0)) * A(math.rad(-22) * math.sin(q * math.pi), 0, 0)
			end
			return CFrame.new(h.from + V3(0, 2.4 * Num.soft(k / 0.5), 0) + V3(math.sin(k * 21), 0, math.cos(k * 17)) * 0.12)
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local h = c.held[1]
			local pos = (h and t - c.held[1].t < h.life and where(h.who)) or c.spots.lost and c.spots.lost[1] or c.at + V3(0, 3, 0)
			if h then
				c.spots.lost = { pos }
			end
			local out = Num.out(Num.part(t, 0, c.out), 1.5)
			local back = Num.into(Num.part(t, c.out + c.hold, c.out + c.hold + 0.4), 2)
			if not h and t > c.out + 0.2 then
				back = math.max(back, Num.part(t, c.out + 0.2, c.out + 0.6)) -- caught nobody: comes back at once
			end
			local reach = out * (1 - back)
			if reach <= 0.01 then
				return
			end
			local starts = {}
			if c.roots > 0 then
				for i = 1, c.roots do
					local d = Num.dir(Num.ring(i, c.roots, c.seed, 0.4))
					starts[i] = Ground.under(c.at + d * 8).p
				end
			else
				local hand = s.caster and (s.caster:FindFirstChild("RightHand") or s.caster:FindFirstChild("Right Arm"))
				starts[1] = if hand then hand.Position else c.from
			end
			for n, a in starts do
				local b = a:Lerp(pos, reach)
				local far = (b - a).Magnitude
				local slack = (if h then 0.02 else 0.05) * far + (1 - out) * 3
				local x = (b - a).Unit
				local side = (if math.abs(x.Y) > 0.9 then Vector3.xAxis else x:Cross(Vector3.yAxis)).Unit
				local function at(k: number): Vector3
					local w = math.sin(k * math.pi)
					return a:Lerp(b, k) + V3(0, -slack * w + (if c.roots > 0 then 2.5 * w else 0), 0) + side * math.sin(k * 14 - t * 30) * w * (1.4 * math.exp(-t * 5) + 0.07)
				end
				if c.kind == "bolt" then
					p:bolt(0, c.out + c.hold, a, b, 0.7 * c.size, c.color, { forks = 4 })
				elseif c.kind == "chain" then
					local link = 1.15 * c.size
					local m = math.clamp(math.floor(far / (link * 0.72)), 1, 60)
					for i = 0, m - 1 do
						local u, v = at(i / m), at((i + 1) / m)
						Figures.link(p.e, u, v, i, link * 1.12, row.color:Lerp(row.light, 0.2 * (i % 2)), row.mat, row.tr)
					end
				else
					local m = math.clamp(math.floor(far / 2.2), 2, 16)
					local vine = c.kind == "vine"
					for i = 0, m - 1 do
						local u, v = at(i / m), at((i + 1) / m)
						local w = (if vine then 1.15 - 0.6 * i / m else 0.55) * c.size
						p.e:shape("sucker", Num.face(u, v - u) * A(0, 0, i * 0.9), V3(w, w, (v - u).Magnitude * 1.12), row.color:Lerp(row.dark, 0.25 * (i % 2)), row.mat, row.tr)
						if vine and i % 2 == 1 then
							p.e:shape("leaf", Num.face(u, v - u) * A(0.5, i * 1.3, 0) * CFrame.new(0, 0.6 * w, 0), 1.2 * c.size, row.light, Enum.Material.SmoothPlastic, 0)
							p.e:shape("claw", Num.face(u, v - u) * A(-1.1, 0, i * 2) * CFrame.new(0, 0, -0.2), 0.7 * c.size, row.dark, row.mat, 0)
						end
					end
				end
				if h and back <= 0 then -- wound round the body
					local pts = {}
					for i = 0, 15 do
						local w = i / 15 * 6.283 * 2.4 + n * 2 + t * 0.4
						pts[i + 1] = pos + V3(math.cos(w) * 1.7, (i / 15 - 0.45) * 2.8, math.sin(w) * 1.3)
					end
					if c.kind == "bolt" then
						p.e:band("band_bolt", pts, 0.9, c.color, 0.1, { glow = 1, bright = 2 })
					else
						for i = 1, 15 do
							local v = pts[i + 1] - pts[i]
							if c.kind == "chain" then
								Figures.link(p.e, pts[i], pts[i + 1], i, v.Magnitude * 1.2, row.color:Lerp(row.light, 0.2 * (i % 2)), row.mat, row.tr)
							else
								p.e:shape("sucker", Num.face(pts[i], v) * A(0, 0, i * math.pi / 2), V3(0.5, 0.5, v.Magnitude * 1.1), row.color, row.mat, row.tr)
							end
						end
					end
				end
				if c.roots > 0 then
					p:skirt("r" .. n, 0, Ground.under(a), 2.6, Ground.under(a).color:Lerp(WHITE, 0.3), 4)
					p:cracks(0, Ground.under(a), 1.8, nil, c.stop)
				end
			end
			if h then
				p:sparks("in", h.t, pos, 14, 30, if row.glow > 0.2 then c.color else Color3.fromRGB(255, 200, 110))
				p:ring(h.t, Ground.under(pos), 6, row.light, 0.3)
			end
		end,
	},
	grasp = {
		say = "Hands reach out of the floor. mode many: small ones hold everybody by the legs. mode one: a giant hand closes round one person, lifts him and throws him down.",
		set = { mode = "one", radius = 7, size = 5, count = 9, hold = 2, damage = 10, last = 26, claws = false },
		stuff = "stone",
		marks = { "caught", "drop" },
		plan = function(c)
			c.stop = c.hold + 1.5
			c.marks, c.spots = { drop = c.hold + 0.15 }, { drop = c.at }
			c.seats = if c.mode == "one" then 1 else 8
			c.zones = { { t0 = 0.2, t1 = 0.32, at = c.at, r = if c.mode == "one" then c.size * 0.8 else c.radius, damage = c.damage, hold = c.hold, till = true, mark = "caught", after = c.last, throw = 24, throwup = if c.mode == "one" then -20 else 26 } }
			c.wishes = { { t = 0, life = 0.2, shake = 0.7, at = c.at, reach = 50 } }
		end,
		seat = function(c, h, k)
			if c.mode == "one" then
				local up = Num.soft(Num.part(k, 0.25, 0.9)) * c.size * 1.5
				return CFrame.new(Ground.under(c.at).p + V3(0, 3 + up, 0) + V3(math.sin(k * 23), math.sin(k * 19), math.cos(k * 21)) * 0.1) * A(0, 0.3 * math.sin(k * 3), 0.14 * math.sin(k * 5))
			end
			return CFrame.new(h.from - V3(0, 1.1 * Num.soft(k / 0.6), 0))
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local g = Ground.under(c.at)
			local out = Num.over(Num.part(t, 0, 0.2), 0.12)
			local down = Num.into(Num.part(t, c.hold + 0.45, c.hold + 1.05), 2)
			local K = c.size
			if c.mode == "one" then
				local lift = Num.soft(Num.part(t, 0.5, 1.15)) * K * 1.5 * (1 - Num.into(Num.part(t, c.hold + 0.15, c.hold + 0.5), 2))
				local shut = Num.over(Num.part(t, 0.2, 0.36), 0.06) * 0.62 * (1 - Num.part(t, c.hold + 0.1, c.hold + 0.25))
				-- the palm stands behind the person, fingers up and closing towards the caster
				local y = 3 + lift - K * 0.95 + (out - 1) * K * 2.6 - down * K * 3
				local cf = CFrame.lookAt(g.p + V3(0, y, 0) + s.dir * K * 0.48, g.p + V3(0, y + 1, 0) + s.dir * K * 0.48, -s.dir) -- -Z up, back of the hand away from the caster
				cf = CFrame.fromMatrix(g.p + V3(0, y, 0) + s.dir * K * 0.42, -s.dir:Cross(Vector3.yAxis).Unit * -1, s.dir, -Vector3.yAxis)
				Figures.hand(p.e, cf, K, { shut * 1.05, shut, shut, shut * 1.02, shut * 1.05 }, row, { claws = c.claws })
				Figures.arm(p.e, cf.Position - V3(0, K * 0.02, 0), g.p + s.dir * K * 0.42 - V3(0, K * 2.4, 0), K * 0.42, row)
				p:cracks(0, g, K * 1.6, if row.glow > 0.3 then c.color else nil, c.stop)
				p:slabs(0, g, K * 1.05, 9, c.stop - 0.9)
				p:skirt("up", 0, g, K * 1.3, g.color:Lerp(row.dust, 0.5), 12)
				p:stones("up", 0.02, g, 8, K * 1.8, K, K * 0.24, { bit = { "rock1", "rock2", "rock3" }, color = g.color, light = row.light, dark = BLACK, mat = g.mat, tr = 0, dust = row.dust })
				p:flash("shut", 0.34, g.p + V3(0, 3, 0), 5, row.light)
				p:skirt("down", c.hold + 0.5, g, K * 1.2, g.color:Lerp(row.dust, 0.5), 9)
				if t > 0.6 and t < c.hold then
					p:mist("crumbs", 14, CFrame.new(g.p + V3(0, y, 0)), V3(K, 1, K), 3, row.dust, 2, 0.4)
				end
				return
			end
			for i = 1, c.count do
				local a = Num.hash(i, c.seed)
				local r = c.radius * math.sqrt((i - 0.5) / c.count)
				local spot = Ground.under(c.at + Num.dir(i * 2.4 + c.seed) * r).p
				local goal = nil
				local h = c.held[1 + (i - 1) % math.max(1, #c.held)]
				if h and where(h.who) and t - h.t < h.life then -- they crowd round whoever is caught
					local body = where(h.who) :: Vector3
					local d = Num.dir(i * 2.4)
					spot = Ground.under(body + d * 2.1).p
					goal = body + V3(0, -1.2 + 1.6 * a, 0)
				end
				local k = Num.over(Num.part(t, 0.06 * a, 0.06 * a + 0.22), 0.15) * (1 - Num.into(Num.part(t, c.hold + 0.3 * a, c.hold + 0.3 * a + 0.4), 2))
				if k > 0.03 then
					local size = K * 0.36 * (0.8 + 0.5 * a)
					local tall = K * (0.55 + 0.45 * a) * k
					local sway = V3(math.sin(t * 5 + i), 0, math.cos(t * 4.4 + i * 2)) * 0.5
					local wrist = spot + V3(0, tall - size * 0.4, 0) + sway
					local up = if goal then (goal - wrist) else V3(sway.X * 0.5, 1, sway.Z * 0.5)
					local curl = if goal then 0.45 + 0.1 * math.sin(t * 9 + i) else 0.25 + 0.25 * math.sin(t * 7 + i * 1.9)
					Figures.arm(p.e, wrist, spot - V3(0, 1, 0), size * 0.42, row)
					Figures.hand(p.e, Num.face(wrist, up, Num.dir(i * 2.4)), size, curl, row, { claws = c.claws, left = i % 2 == 0 })
					p.e:flat("puddle", Ground.frame(Ground.under(spot), Vector3.zAxis, 0.08) * A(0, i, 0), size * 3 * k, row.dark, 0.15, { glow = 0 })
				end
				p:skirt("m" .. i, 0.06 * a, Ground.under(spot), 2, g.color:Lerp(row.dust, 0.5), 3)
			end
			local dark = Num.out(Num.part(t, 0, 0.3)) * (1 - down)
			p.e:flat("puddle", Ground.frame(g, Vector3.zAxis, 0.06), c.radius * 2.5 * math.max(0.1, dark), row.dark, 0.12 + 0.5 * (1 - dark), { glow = 0, z = 0.1 })
			if row.glow > 0.3 then
				p.e:flat("ring_wave", Ground.frame(g, Vector3.zAxis, 0.1) * A(0, t * 0.6, 0), c.radius * 2.5 * math.max(0.1, dark), row.light, 0.4 + 0.6 * (1 - dark), { glow = 0.8, bright = 1.5 })
			end
			p:mist("dark", if t < c.hold then 20 else 0, CFrame.new(g.p + V3(0, 0.6, 0)), V3(c.radius * 1.6, 0.4, c.radius * 1.6), 5, row.dust, 2, 0.4)
		end,
	},
}
