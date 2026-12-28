-- Pieces that are alive: the giant hand, tentacles, the storm eel, the shark, the colossus, the stone guards, the eye.
local Kit = script.Parent.Parent
local Acting = require(Kit.Acting)
local Figures = require(Kit.Figures)
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Pen = require(Kit.Pen)
local V3, WHITE, BLACK, A, R = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0), CFrame.Angles, math.rad
local ROCKS = { "rock1", "rock2", "rock3" }
local function rubble(g: any, row: any): any
	return { bit = ROCKS, color = g.color, light = g.color:Lerp(WHITE, 0.3), dark = g.color:Lerp(BLACK, 0.5), mat = g.mat, tr = 0, dust = g.color:Lerp(row.dust, 0.5), glow = 0 }
end
-- everything that belongs to something heavy hitting the floor
local function thump(p: any, key: string, at: number, g: any, S: number, row: any)
	p:flash(key, at, g.p + V3(0, 1.2, 0), S * 0.7, if row.glow > 0.2 then row.color else row.light)
	p:ring(at, g, S * 1.5, if row.glow > 0.2 then row.color else row.dust, 0.42)
	p:cracks(at, g, S * 0.85, if row.glow > 0.4 then row.color else nil, 2.2)
	p:skirt(key, at + 0.01, g, S * 0.9, g.color:Lerp(row.dust, 0.5), 12)
	p:stones(key, at + 0.02, g, 8, S * 1.1, S * 0.65, S * 0.15, rubble(g, row))
	p:slabs(at, g, S * 0.42, 9, 1.8)
end
return {
	fist = {
		say = "A giant hand from the sky. mode slam (a fist falls), palm (flat, squashes), flick (a finger snaps somebody away), swat (sweeps from the side), clap (two hands), snatch (comes down, closes round one person, carries him up and throws him down).",
		set = { mode = "slam", size = 9, wait = 0.55, stay = 0.8, damage = 34, push = 52, lift = 40, claws = false, hold = 1.7 },
		stuff = "stone",
		marks = { "show", "hit", "gone", "caught", "drop" },
		plan = function(c)
			c.hit = c.wait + (if c.mode == "flick" then 0.34 else 0.2)
			c.stop = c.hit + c.stay + 1.6
			c.marks, c.spots = { show = 0, hit = c.hit, gone = c.hit + c.stay }, { hit = c.at, show = c.at + V3(0, c.size * 3, 0), gone = c.at }
			local side = c.dir:Cross(Vector3.yAxis)
			local z: any = { t0 = c.hit, at = c.at, r = c.size * 0.85, high = c.size * 1.4, damage = c.damage, push = c.push, lift = c.lift }
			if c.mode == "flick" then
				z.at, z.r, z.along, z.dir, z.push, z.lift = c.at, c.size * 0.55, true, c.dir, c.push * 1.6, 34
			elseif c.mode == "swat" then
				z.t0, z.t1, z.r, z.along, z.dir = c.hit - 0.1, c.hit + 0.15, c.size * 0.8, true, side
				z.at = function(t: number)
					return c.at + side * (Num.part(t, c.hit - 0.12, c.hit + 0.15) - 0.45) * c.size * 3
				end
			end
			if c.mode == "snatch" then
				c.stay, c.seats = c.hold + 0.25, 1
				z.r, z.t1, z.hold, z.till, z.mark, z.after, z.throw, z.throwup, z.damage = c.size * 0.6, c.hit + 0.12, c.hold, true, "caught", c.damage, 30, -46, c.damage * 0.3
				c.stop = c.hit + c.stay + 1.6
				c.marks.gone = c.hit + c.stay
				c.marks.drop = c.hit + c.hold + 0.12
			end
			c.palm = function(t: number): Vector3 -- where the middle of the closed hand is
				local up = Num.soft(Num.part(t, c.hit + 0.18, c.hit + 0.75)) * (1 - 0.35 * Num.into(Num.part(t, c.hit + c.hold - 0.18, c.hit + c.hold), 2))
				local shake = Num.part(t, c.hit + 0.6, c.hit + 0.9) * (1 - Num.part(t, c.hit + c.hold - 0.3, c.hit + c.hold - 0.1))
				return Ground.under(c.at).p + V3(math.sin(t * 13) * 1.1 * shake, 3 + up * c.size * 1.5, math.cos(t * 11) * 1.1 * shake)
			end
			c.zones = { z }
			c.wishes = { { t = c.hit, life = 0.35, shake = 1.3, wide = 5, at = c.at, reach = 90 }, { t = c.wait * 0.4, life = c.hit - c.wait * 0.4, up = 3, back = 4, at = c.at, reach = 70 } }
		end,
		seat = function(c, h, k)
			local p = c.palm(c.held[1].t + k)
			return CFrame.lookAt(p, p - c.dir) * A(0.12 * math.sin(k * 17), 0, 0.12 * math.cos(k * 15))
		end,
		draw = function(p, c, t)
			local row, K, H = c.stuff, c.size, c.hit
			local g = Ground.under(c.at)
			local side = c.dir:Cross(Vector3.yAxis)
			local born = Num.over(Num.part(t, 0, 0.3), 0.1)
			local gone = Num.into(Num.part(t, H + c.stay, H + c.stay + 0.5), 2)
			local breathe = V3(0, math.sin(t * 5) * 0.25, 0)
			local o = { claws = c.claws }
			if gone < 1 then
				if c.mode == "slam" or c.mode == "palm" then
					local fall = Num.into(Num.part(t, c.wait, H), 2.2)
					local lift = Num.soft(Num.part(t, c.wait - 0.25, c.wait - 0.02)) * (1 - Num.part(t, c.wait, H)) * K * 0.5
					local top = K * 3.1 + lift
					local low = if c.mode == "slam" then K * 0.3 else K * 0.24
					local y = Num.mix(top, low, fall) + K * 0.12 * math.sin(math.min(1, (t - H) / 0.2) * math.pi) * (if t > H then 1 else 0) + gone * K * 3.4
					local pos = g.p + V3(0, y, 0) + c.dir * K * 0.95 + breathe * (1 - fall)
					local cf
					if c.mode == "slam" then
						-- knuckles first, the arm steep behind it
						local down = (V3(0, -1, 0) - c.dir * (0.75 - 0.3 * fall)).Unit
						local wrist = g.p + V3(0, y, 0) - down * K * 0.8 + breathe * (1 - fall)
						cf = Num.face(wrist, down, -c.dir)
						Figures.hand(p.e, cf, K * born, 0.97, row, o)
					else
						cf = Num.face(pos, -c.dir, Vector3.yAxis) * A(R(34 * (1 - fall) - 2 * fall), 0, 0)
						Figures.hand(p.e, cf, K * born, 0.06 + 0.12 * math.sin(t * 6) * (1 - fall) - 0.05 * fall, row, o)
					end
					Figures.arm(p.e, cf.Position, cf.Position + (cf.ZVector * 1.1 + V3(0, if c.mode == "slam" then 0.25 else 1.1 * (1 - fall * 0.4), 0)) * K * 1.7, K * 0.42 * born, row)
				elseif c.mode == "snatch" then
					local fall = Num.into(Num.part(t, c.wait - 0.1, H), 2)
					local shut = Num.over(Num.part(t, H - 0.02, H + 0.12), 0.06) * (1 - Num.part(t, H + c.hold - 0.04, H + c.hold + 0.1))
					local mid = c.palm(t) + V3(0, K * 3 * (1 - fall) + gone * K * 3, 0) + breathe * (1 - fall)
					local down = (V3(0, -1, 0) - c.dir * 0.4).Unit
					local cf = Num.face(mid - down * K * 0.95 + c.dir * K * 0.33, down, c.dir) -- the palm looks at the caster, the fingers hang down
					Figures.hand(p.e, cf, K * born, { shut * 1, 0.08 + shut * 0.66, 0.06 + shut * 0.64, 0.08 + shut * 0.66, 0.1 + shut * 0.7 }, row, o)
					Figures.arm(p.e, cf.Position, cf.Position - down * K * 2.2 + c.dir * K * 0.6, K * 0.42 * born, row, { up = c.dir })
				elseif c.mode == "flick" then
					local slide = 1 - Num.out(Num.part(t, 0, 0.35))
					-- The hand reaches in from the side, palm to the caster: so he sees finger and thumb, and the finger snaps away from him.
					local reach = (c.dir * 0.5 - side * 0.86).Unit
					local pos = g.p + V3(0, K * 0.62, 0) - reach * K * (1.62 + 2 * slide + gone * 2.4) + breathe
					local cf = Num.face(pos, reach, c.dir)
					local load = Num.soft(Num.part(t, 0.25, c.wait))
					local snap = Num.over(Num.part(t, H - 0.05, H + 0.03), 0.1)
					local index = 0.72 * load * (1 - snap) + 0.0
					local shake = if t > c.wait and t < H - 0.05 then math.sin(t * 90) * 0.015 else 0
					Figures.hand(p.e, cf, K * born, { 0.75 - 0.5 * snap, index + shake, 0.8, 0.88, 0.94 }, row, o)
					Figures.arm(p.e, cf.Position, cf.Position - reach * K * 1.9 + V3(0, K * 0.75, 0), K * 0.42 * born, row, { up = c.dir })
				elseif c.mode == "swat" then
					local k = Num.part(t, H - 0.12, H + 0.15)
					local wind = Num.soft(Num.part(t, 0.1, c.wait))
					local x = Num.mix(-1.5 - 0.5 * wind, 1.7, k * k * (3 - 2 * k)) + gone * 1.6
					local pos = g.p + V3(0, K * (0.75 + 0.35 * wind * (1 - k) + 1.4 * gone), 0) + side * x * K + c.dir * K * 0.9
					local cf = CFrame.fromMatrix(pos, V3(0, 1, 0), -side, V3(0, 1, 0):Cross(-side)) -- the palm looks the way it sweeps
					Figures.hand(p.e, cf, K * born, 0.16, row, o)
					Figures.arm(p.e, cf.Position, cf.Position + c.dir * K * 2 + V3(0, K * 1.1, 0), K * 0.42 * born, row)
					if k > 0 and k < 1 then
						for q = 1, 5 do
							local z = V3(0, K * (0.2 + 0.28 * q), 0) - c.dir * K * 0.4
							p.e:band("spark_streak", { g.p + z + side * (x - 0.3) * K, g.p + z + side * (x - 1.9) * K }, 0.7, WHITE, 0.35, { glow = 0.6 })
						end
					end
				else -- clap
					local k = Num.into(Num.part(t, c.wait, H), 2)
					local open = Num.mix(1.9, 0.17, k) + gone * 1.8 + 0.12 * math.sin(math.min(1, math.max(0, (t - H) / 0.2)) * math.pi)
					for q = -1, 1, 2 do
						local pos = g.p + V3(0, K * 0.7 + gone * K * 2, 0) + side * q * open * K + c.dir * K * 0.75
						local cf = CFrame.fromMatrix(pos, V3(0, q, 0), side * q, V3(0, q, 0):Cross(side * q))
						cf = if cf.LookVector:Dot(-c.dir) < 0 then CFrame.fromMatrix(pos, V3(0, -q, 0), side * q, V3(0, -q, 0):Cross(side * q)) else cf
						Figures.hand(p.e, cf, K * born, 0.05 + 0.1 * (1 - k), row, { claws = c.claws, left = q == 1 })
						Figures.arm(p.e, cf.Position, cf.Position + c.dir * K * 1.8 + side * q * K * 0.9 + V3(0, K * 1.2, 0), K * 0.42 * born, row)
					end
				end
				if row.glow > 0.3 then
					p.e:lamp(g.p + V3(0, K * 1.2, 0), row.color, 4 * born * (1 - gone), K * 4)
				end
			end
			if t < H then -- the shadow tells everybody
				local k = Num.part(t, 0, H)
				p.e:flat("glow_soft", Ground.frame(g, Vector3.zAxis, 0.08), K * (1.6 + 1.2 * k), BLACK, 0.85 - 0.55 * k, { glow = 0, z = 0.1 })
			end
			if c.mode == "snatch" then
				p:flash("hit", H, g.p + V3(0, 3, 0), K * 0.6, row.light)
				p:skirt("hit", H, g, K * 0.6, g.color:Lerp(row.dust, 0.5), 8)
				thump(p, "drop", H + c.hold + 0.12, g, K * 0.9, row)
			elseif c.mode == "slam" or c.mode == "palm" then
				thump(p, "hit", H, g, K * (if c.mode == "slam" then 1.25 else 1.5), row)
				p:column("hit", H + 0.02, g.p + c.dir * K * -0.6, K * 1.5, g.color:Lerp(row.dust, 0.6), { life = 1 })
			else
				local m = g.p + V3(0, K * 0.7, 0)
				p:flash("hit", H, m, K * 1.1, if row.glow > 0.2 then row.color else row.light)
				p:burst("air", H, 1, CFrame.new(m), nil, function()
					return { Texture = "ring_thin", Color = ColorSequence.new(WHITE), Size = p.ns({ 0, K * 0.3 }, { 1, K * 1.7 }), Transparency = p.ns({ 0, 0.1 }, { 1, 1 }), Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), LightEmission = 0.8, Brightness = 1.6 }
				end)
				p:skirt("hit", H, g, K * 0.9, g.color:Lerp(row.dust, 0.5), 9)
				p:sparks("hit", H, m, 26, K * 7, if row.glow > 0.2 then row.color else row.light, if c.mode == "flick" then c.dir else side)
			end
			p:mist("trail", if t > c.wait and t < H then 60 else 0, CFrame.new(g.p + V3(0, K, 0)), V3(K, K * 1.4, K), K * 0.5, row.dust, 4, 0.5)
		end,
	},
	arms = {
		say = "Tentacles shoot out of the floor round the aim, sway, and strike down one after the other (mode strike), or wind round one person and shake him (mode hold).",
		set = { mode = "strike", count = 6, size = 15, radius = 9, thick = 2.4, time = 2.2, damage = 12, last = 20, push = 26, hole = true },
		stuff = "ink",
		marks = { "up", "strike", "caught", "gone" },
		plan = function(c)
			c.stop = c.time + 1.1
			c.marks, c.spots = { up = 0.3, strike = {}, gone = c.time }, { up = c.at, strike = {}, gone = c.at }
			c.zones = {}
			if c.mode == "hold" then
				c.seats = 1
				c.zones = { { t0 = 0.3, t1 = 0.45, at = c.at, r = 6, damage = c.damage, hold = c.time - 0.45, mark = "caught", after = c.last, throw = 20, throwup = -10 } }
			else
				for i = 1, c.count do
					local at = 0.75 + (c.time - 1.1) * (i - 1) / math.max(1, c.count - 1)
					local z = Ground.under(c.at + Num.dir(Num.ring(i, c.count, c.seed, 0.4) + 2.6) * c.radius * 0.35).p
					c.marks.strike[i], c.spots.strike[i] = at, z
					table.insert(c.zones, { t0 = at, at = z, r = 4.6, damage = c.damage, push = c.push })
					table.insert(c.wishes, { t = at, life = 0.1, shake = 0.45, at = z, reach = 50 })
				end
			end
		end,
		seat = function(c, h, k)
			return CFrame.new(Ground.under(c.at).p + V3(math.sin(k * 5) * 2, 3 + 8 * Num.soft(k / 0.5) + math.sin(k * 9) * 1.2, math.cos(k * 4) * 2)) * A(math.sin(k * 6) * 0.6, k * 2, math.cos(k * 7) * 0.6)
		end,
		draw = function(p, c, t)
			local row = c.stuff
			local g = Ground.under(c.at)
			local h = c.held[1]
			local prey = h and t - h.t < h.life and h.who and h.who.Parent and h.who:FindFirstChild("HumanoidRootPart")
			for i = 1, c.count do
				local a = Num.ring(i, c.count, c.seed, 0.4)
				local d = Num.dir(a)
				local root = Ground.under(g.p + d * c.radius).p
				local v = Num.hash(i, c.seed)
				local grow = Num.over(Num.part(t, 0.12 * v, 0.12 * v + 0.35), 0.08) * (1 - Num.into(Num.part(t, c.time + 0.15 * v, c.time + 0.15 * v + 0.6), 2))
				if grow > 0.03 then
					local L = c.size * (0.85 + 0.3 * v) * grow
					local hit = c.marks.strike and c.marks.strike[i]
					local slap = if hit then Num.into(Num.part(t, hit - 0.14, hit), 2) * (1 - Num.soft(Num.part(t, hit + 0.3, hit + 0.75))) else 0
					local wind = if hit then Num.soft(Num.part(t, hit - 0.5, hit - 0.14)) * (1 - Num.part(t, hit - 0.14, hit)) else 0
					local goal = if hit then c.spots.strike[i] else g.p
					local pts, n = {}, 11
					local lastStand, lastFlat = root, root
					for q = 0, n do
						local k = q / n
						local sway = V3(math.sin(t * 2.6 + i * 1.9 - k * 3.2), 0, math.cos(t * 2.2 + i * 2.3 - k * 3)) * L * 0.17 * k
						local stand = root + V3(0, L * (k - 0.12 * k * k), 0) + sway - d * L * 0.16 * math.sin(k * 2.4) + d * L * 0.5 * wind * k * k
						local pos = stand
						if slap > 0 then -- lies along the floor with its tip on the goal. Directions are blended piece by piece: blended places would fold the arm
							local flat = root:Lerp(goal, k * 1.12) + V3(0, math.sin(k * math.pi) * L * 0.2 + 0.5, 0)
							if q > 0 then
								local s1, s2 = stand - lastStand, flat - lastFlat
								local whip = math.clamp(slap * 1.35 - 0.35 * k, 0, 1) -- the root goes first, the tip cracks after it
								pos = pts[q] + s1.Unit:Lerp(s2.Unit, whip).Unit * (s1.Magnitude + (s2.Magnitude - s1.Magnitude) * whip)
							end
							lastStand, lastFlat = stand, flat
						end
						if prey then -- winds round the prey
							local w = k * 7 + i * 6.283 / c.count + t * 1.5
							local body = (prey :: BasePart).Position
							local coil = body + V3(math.cos(w) * 1.9, (k - 0.8) * 5, math.sin(w) * 1.9)
							local way = root:Lerp(body, k / 0.55) + V3(0, math.sin(k / 0.55 * math.pi) * 3, 0)
							pos = if k < 0.55 then way else way:Lerp(coil, 1):Lerp(coil, 1)
						end
						pts[q + 1] = pos
					end
					Figures.tentacle(p.e, pts, c.thick * (0.8 + 0.4 * v) * math.min(1, grow * 1.6), row)
					p.e:flat("puddle", CFrame.new(root + V3(0, 0.1, 0)) * A(0, i, 0), c.thick * 2.6 * math.min(1, grow * 2), row.dark, 0.05, { glow = 0 })
				end
				local z = Ground.under(root)
				p:skirt("r" .. i, 0.12 * v, z, 3.4, z.color:Lerp(row.dust, 0.6), 5)
				p:stones("r" .. i, 0.12 * v, z, 3, 5, 5, 1, rubble(z, row))
				p:drops("r" .. i, 0.12 * v, CFrame.new(z.p), V3(2, 0.4, 2), 12, 30, row.light, 0.35)
				if c.marks.strike and c.marks.strike[i] and c.mode ~= "hold" then
					local s = Ground.under(c.spots.strike[i])
					p:ring(c.marks.strike[i], s, 7, row.dust, 0.35)
					p:cracks(c.marks.strike[i], s, 3.6, nil, 1.4)
					p:skirt("s" .. i, c.marks.strike[i], s, 4, s.color:Lerp(row.dust, 0.4), 7)
					p:flash("s" .. i, c.marks.strike[i], s.p + V3(0, 1, 0), 4, row.light)
				end
			end
			if c.hole then
				local k = Num.out(Num.part(t, 0, 0.35)) * (1 - Num.part(t, c.time + 0.5, c.stop))
				p.e:flat("puddle", Ground.frame(g, Vector3.zAxis, 0.07) * A(0, 1, 0), c.radius * 2.5 * math.max(0.05, k), row.dark, 1 - 0.85 * k, { glow = 0, z = 0.1 })
				p.e:flat("foam_lace", Ground.frame(g, Vector3.zAxis, 0.09) * A(0, t * 0.2, 0), c.radius * 2 * math.max(0.05, k), row.light, 1 - 0.55 * k, { glow = 0.5, z = 0.14 })
			end
		end,
	},
	serpent = {
		say = "A long storm eel comes out of the floor behind the caster, rises in a bow over him, dives through the aim and vanishes in the floor. Bites, throws, leaves a spout.",
		set = { size = 4, speed = 62, damage = 34, push = 52, high = 21, links = 17, loops = 1 },
		stuff = "storm",
		marks = { "up", "bite", "gone" },
		plan = function(c, s)
			local side = c.dir:Cross(Vector3.yAxis)
			local a = Ground.under(s.feet - c.dir * 11 + side * 7).p - V3(0, 9, 0)
			local b = Ground.under(c.at).p
			-- the way as points: up, one loop over the caster, down through the aim
			local knots = { a, a + V3(0, 14, 0), s.feet + V3(0, c.high, 0) + side * 9 - c.dir * 3, s.feet + V3(0, c.high * 1.12, 0) - side * 5 + c.dir * 3, s.feet + V3(0, c.high * 0.86, 0) - side * 9 - c.dir * 6, s.feet + V3(0, c.high * 0.95, 0) - side * 1 - c.dir * 5, s.feet:Lerp(b, 0.42) + V3(0, c.high * 1.1, 0), b + V3(0, c.high * 0.42, 0) - c.dir * 5, b + V3(0, 1, 0), b + c.dir * 5 - V3(0, 13, 0), b + c.dir * 7 - V3(0, 60, 0) }
			local pts, len, sum = {}, {}, 0
			for i = 1, #knots - 1 do -- Catmull-Rom, then equal steps
				local p0, p1, p2, p3 = knots[math.max(1, i - 1)], knots[i], knots[i + 1], knots[math.min(#knots, i + 2)]
				for q = 0, 11 do
					local k = q / 12
					local z = (p1 * 2 + (p2 - p0) * k + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * k * k + (p1 * 3 - p0 - p2 * 3 + p3) * k * k * k) * 0.5
					if #pts > 0 then
						sum += (z - pts[#pts]).Magnitude
					end
					table.insert(pts, z)
					table.insert(len, sum)
				end
			end
			c.long = sum
			c.way = function(x: number): Vector3
				if x <= 0 then
					return a + V3(0, x, 0)
				end
				local lo, hi = 1, #pts
				while hi - lo > 1 do
					local m = (lo + hi) // 2
					if len[m] <= x then
						lo = m
					else
						hi = m
					end
				end
				return pts[lo]:Lerp(pts[hi], Num.part(x, len[lo], len[hi]))
			end
			c.bite = len[8 * 12 + 1]
			c.go = function(t: number): number -- rises quickly, hangs, dives
				return c.bite * (if t < 0.62 then 0.86 * Num.soft(t / 0.62 * 0.5 + 0.08) / Num.soft(0.58) * 0.86 else 0)
			end
			local T = c.bite / c.speed
			c.T = T
			c.go = function(t: number): number
				local k = t / T
				if k >= 1 then
					return c.bite + (t - T) * c.speed * 1.5
				end
				return c.bite * (0.5 * k + 0.5 * k ^ 2.6 + 0.1 * math.sin(k * math.pi * 2))
			end
			local body = (c.links + 2) * c.size * 0.92
			c.stop = T + (body + 14) / (c.speed * 1.5) + 0.9
			c.marks, c.spots = { up = 0.25, bite = T, gone = c.stop - 0.9 }, { up = a + V3(0, 9, 0), bite = b, gone = b }
			c.zones = { { t0 = T - 0.04, t1 = T + 0.12, at = b, r = c.size * 1.7, high = 12, damage = c.damage, push = c.push, lift = 44 } }
			c.wishes = { { t = 0, life = T * 0.8, back = 9, up = 6, wide = 7, at = s.feet, reach = 70 }, { t = T, life = 0.3, shake = 1.2, at = b, reach = 80 }, { t = 0.05, life = 0.3, shake = 0.6, at = a, reach = 50 } }
			c.a = a
		end,
		draw = function(p, c, t)
			local row = c.stuff
			local x = c.go(t)
			local gape = Num.soft(Num.part(t, c.T * 0.62, c.T * 0.86)) * (1 - Num.part(t, c.T - 0.03, c.T + 0.04))
			gape = math.max(gape, 0.45 * math.sin(Num.part(t, c.T * 0.3, c.T * 0.6) * math.pi))
			local skin = { color = if row.name == "storm" then Color3.fromRGB(62, 122, 190) else row.color, dark = if row.name == "storm" then Color3.fromRGB(16, 26, 62) else row.dark, light = if row.name == "storm" then Color3.fromRGB(150, 226, 255) else row.light, mat = Enum.Material.SmoothPlastic, tr = 0 }
			Figures.serpent(p.e, c.way, x, c.links, c.size, skin, t, gape, { eyes = Color3.new(1, 0.95, 0.6):Lerp(row.light, 0.3), bank = 0.25 * math.sin(t * 3) })
			-- light runs down its back
			local pts = {}
			for i = 0, 18 do
				local q = x - i / 18 * c.links * c.size * 0.85
				local z = c.way(q)
				local d = (c.way(q + 1) - z)
				local up = if math.abs(d.Unit.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis
				local n = d.Unit:Cross(up).Unit:Cross(d.Unit)
				pts[i + 1] = z + n * c.size * 0.62
			end
			p.e:band("band_bolt", pts, c.size * 0.5, c.color:Lerp(WHITE, 0.3), function(k: number)
				return 0.1 + 0.5 * k + 0.3 * math.sin(t * 30 + k * 20) ^ 2
			end, { glow = 1, bright = 2.2 })
			local head = c.way(x)
			if row.glow > 0.3 then
				p.e:lamp(head, c.color, 5, 30)
				p.e:lamp(c.way(x - c.links * c.size * 0.4), c.color, 3, 26)
				for i = 1, 3 do
					local b = math.floor(t * 14)
					local q = x - Num.hash(i, b) * c.links * c.size * 0.8
					if q > 10 then
						local z = c.way(q)
						p:bolt(0, 99, z, z + V3(Num.hash(i, b + 1) - 0.5, Num.hash(i, b + 2) - 0.6, Num.hash(i, b + 3) - 0.5).Unit * c.size * 2.4, 0.3, c.color, { forks = 1, step = 2, wild = 0.16 })
					end
				end
			end
			p:embers("em", 30, CFrame.new(c.way(x - c.size * 6)), V3(c.size * 4, c.size * 3, c.size * 4), c.color, 6)
			local g0, g1 = Ground.under(c.a + V3(0, 12, 0)), Ground.under(c.at)
			thump(p, "up", 0.08, g0, c.size * 2.1, row)
			p:column("up", 0.1, g0.p, c.size * 3, g0.color:Lerp(row.dust, 0.6), { life = 1 })
			thump(p, "bite", c.T, g1, c.size * 3, row)
			p:column("bite", c.T + 0.02, g1.p, c.size * 4.6, g1.color:Lerp(row.dust, 0.6), { life = 1.2 })
			p:sparks("bite", c.T, g1.p + V3(0, 1, 0), 40, 70, c.color)
			for q, g in { g0, g1 } do -- holes it goes through
				local at = if q == 1 then 0.02 else c.T
				local k = Num.out(Num.part(t, at, at + 0.15)) * (1 - Num.part(t, c.stop - 0.7, c.stop - 0.1))
				p.e:flat("disc_solid", Ground.frame(g, Vector3.zAxis, 0.11), c.size * 1.75 * k, Color3.new(0.03, 0.03, 0.05), 0, { glow = 0, z = 0.2 })
				p.e:flat("ring_wave", Ground.frame(g, Vector3.zAxis, 0.13) * A(0, t, 0), c.size * 2.5 * k, c.color, 0.25, { glow = 0.8, bright = 1.8, z = 0.24 })
			end
			if t < c.T then
				p:shade(head, c.size * 1.4, 0.5)
				p.e:flat("ring_thin", Ground.frame(g1, Vector3.zAxis, 0.12), c.size * (5 - 2 * t / c.T), c.color, 0.7 - 0.55 * t / c.T, { glow = 0.7, bright = 1.6 })
			end
		end,
	},
	shark = {
		say = "A fin cuts through the ground as if it were water, races to the aim, then the shark jumps out with open mouth and falls back in.",
		set = { size = 5, time = 0.95, damage = 36, push = 34, high = 9 },
		stuff = "water",
		marks = { "jump", "bite", "gone" },
		plan = function(c, s)
			local far = V3(c.at.X - s.feet.X, 0, c.at.Z - s.feet.Z).Magnitude
			c.far = far
			c.T, c.air = c.time, 1.05
			c.stop = c.T + c.air + 1.6
			c.marks, c.spots = { jump = c.T, bite = c.T + 0.2, gone = c.T + c.air }, { jump = c.at, bite = c.at, gone = c.at + c.dir * c.size * 2.4 }
			c.zones = { { t0 = c.T + 0.1, t1 = c.T + 0.35, at = c.at, r = c.size * 0.95, high = 12, damage = c.damage, push = c.push, lift = 58 } }
			c.wishes = { { t = c.T, life = 0.3, shake = 0.9, at = c.at, reach = 60 }, { t = c.T + c.air, life = 0.2, shake = 0.6, at = c.at, reach = 60 } }
		end,
		draw = function(p, c, t, s)
			local row = c.stuff
			local side = c.dir:Cross(Vector3.yAxis)
			local S = c.size
			local gray = { color = Color3.fromRGB(86, 112, 136) }
			local function path(k: number): Vector3
				local z = s.feet + c.dir * (3 + (c.far - 3 - S * 1.2) * k) + side * math.sin(k * 8) * 3.4 * (1 - k)
				return Ground.under(z).p
			end
			local k = Num.part(t, 0, c.T) ^ 1.25
			if t < c.T then
				local z = path(k)
				local d = path(math.min(1, k + 0.02)) - path(math.max(0, k - 0.02))
				local cf = CFrame.lookAt(z, z + Num.flat(d, c.dir)) * A(0, 0, 0.2 * math.sin(t * 12))
				p.e:shape("shark", cf * CFrame.new(0, -S * 0.62 + S * 0.24 * Num.part(t, 0, 0.2), 0), S * 0.5, gray.color, Enum.Material.SmoothPlastic, 0)
				local grown = Num.part(k, 0.01, 0.22) -- the bow wave grows out of the fin; at the start it would be a bar across the feet
				for q = -1, 1, 2 do
					local pts = {}
					for i = 0, 7 do
						local u = i / 7
						pts[i + 1] = path(math.max(0, k - u * 0.32 * grown)) + side * q * u * S * 0.9 * grown + V3(0, 0.35 * (1 - u), 0)
					end
					p.e:band("band_water", pts, function(u: number)
						return S * (0.34 + 0.2 * u) * grown
					end, row.light, function(u: number)
						return 1 - (0.95 - 0.95 * u) * grown
					end, { glow = 0.2, bright = 1.4, up = Vector3.yAxis })
				end
				p:stream("spray", 60, cf * CFrame.new(0, 0.4, -S * 0.3), V3(S * 0.5, 0.3, S * 0.5), function()
					return { Texture = "flip_smoke_4x4", Color = ColorSequence.new(row.light), Size = p.ns({ 0, 0.6 }, { 1, 1.6 }), Transparency = p.ns({ 0, 0.1 }, { 1, 1 }), Lifetime = NumberRange.new(0.3, 0.6), Speed = NumberRange.new(8, 18), SpreadAngle = Vector2.new(50, 50), Acceleration = V3(0, -40, 0) }
				end)
			end
			for i = 1, 6 do -- the floor behind the fin is water for a while
				local at = c.T * ((i / 6) ^ 0.8)
				if t > at then
					local g = Ground.under(path((at / c.T) ^ 1.25))
					local off = Num.part(t, at + 0.5, at + 1.3)
					p.e:flat("puddle", Ground.frame(g, Vector3.zAxis, 0.07 + 0.004 * i) * A(0, i, 0), S * 1.1 * Num.out(Num.part(t, at, at + 0.3)), row.color, 0.25 + 0.75 * off, { glow = 0 })
					p.e:flat("ring_wave", Ground.frame(g, Vector3.zAxis, 0.12) * A(0, i, 0), S * (0.5 + 1.6 * Num.part(t, at, at + 0.8)), row.light, 0.3 + 0.7 * Num.part(t, at, at + 0.8), { glow = 0.3 })
				end
			end
			local u = (t - c.T) / c.air
			local g = Ground.under(c.at)
			if u >= 0 and u <= 1.12 then
				local function arc(q: number): Vector3
					return c.at + c.dir * S * (-1.2 + 3.6 * q) + V3(0, 4 * (c.high + S * 0.5) * q * (1 - q) - S * 0.5, 0)
				end
				local z = arc(u)
				local cf = Num.face(z, arc(u + 0.02) - arc(u - 0.02)) * A(0, 0, u * 2.2)
				local wag = math.sin(t * 16) * 0.12
				p.e:shape("shark", cf * A(0, wag, 0), S, gray.color, Enum.Material.SmoothPlastic, 0)
				p:drops("fall" .. math.floor(t * 10), math.floor(t * 10) / 10, cf, V3(S * 0.6, 0.5, S * 1.5), 8, 10, row.light, 0.4, 90)
			end
			local pool = Num.out(Num.part(t, c.T - 0.15, c.T + 0.15)) * (1 - Num.part(t, c.stop - 0.7, c.stop))
			p.e:flat("puddle", Ground.frame(g, Vector3.zAxis, 0.1), S * 3.4 * math.max(0.02, pool), row.color, 1 - 0.8 * pool, { glow = 0, z = 0.1 })
			p.e:flat("foam_lace", Ground.frame(g, Vector3.zAxis, 0.12) * A(0, t * 0.3, 0), S * 3 * math.max(0.02, pool), row.light, 1 - 0.7 * pool, { glow = 0.3, z = 0.14 })
			for q, x in { { c.T, c.at - c.dir * S * 0.8 }, { c.T + c.air, c.at + c.dir * S * 2 } } do
				local z = Ground.under(x[2])
				p:column("s" .. q, x[1], z.p, S * 2.6, row.light:Lerp(row.color, 0.3), { life = 0.9 })
				p:drops("s" .. q, x[1], CFrame.new(z.p + V3(0, 0.5, 0)), V3(S, 0.4, S), 44, S * 9, row.color, 0.55, 36)
				p:skirt("s" .. q, x[1], z, S * 1.1, row.light, 10)
				p:ring(x[1], z, S * 2.2, row.light, 0.45)
				local v = Num.part(t, x[1], x[1] + 0.75)
				if v > 0 and v < 1 then
					p.e:shape("splashcrown", CFrame.new(z.p) * A(0, q, 0), V3(1 + 0.6 * v, 0.95 * 4 * v * (1 - v), 1 + 0.6 * v) * S * 0.9, row.color:Lerp(row.light, 0.5), row.mat, math.min(0.95, row.tr + 0.6 * Num.part(v, 0.5, 1)))
				end
			end
			p:flash("bite", c.T + 0.2, c.at + V3(0, 4, 0), S * 0.9, row.light)
		end,
	},
	giant = {
		say = "A colossus rises behind the caster and does what the caster does (pose), ten times as big. Made of any stuff; half clear if you like (ghost), with horns or a sword.",
		set = { size = 5, pose = "slam", rise = 0.7, stay = 0.9, damage = 40, push = 60, lift = 44, radius = 12, ghost = 0, sword = false, horns = false },
		stuff = "stone",
		marks = { "up", "hit", "gone" },
		plan = function(c, s)
			local P = Acting.poses[c.pose]
			c.slow = 1.5
			c.hit = c.rise + P.go * c.slow
			c.stop = c.hit + c.stay + 1.2
			local reach = c.size * (if c.sword then 5.4 else 3.6)
			c.home = Ground.under(c.at - c.dir * math.max(0, reach)).p
			-- never in front of the caster's face
			local ahead = V3(c.home.X - s.feet.X, 0, c.home.Z - s.feet.Z):Dot(c.dir)
			if ahead > -c.size then
				c.home = Ground.under(s.feet - c.dir * c.size * 1.1).p
			end
			-- then he steps over the caster, so that the blow lands where it should
			c.step = math.max(0, V3(c.at.X - c.home.X, 0, c.at.Z - c.home.Z).Magnitude - reach)
			c.marks, c.spots = { up = c.rise, hit = c.hit, gone = c.hit + c.stay }, { up = c.home, hit = c.at, gone = c.home }
			c.zones = { { t0 = c.hit, at = c.at, r = c.radius, high = 16, damage = c.damage, push = c.push, lift = c.lift } }
			c.wishes = { { t = 0, life = c.hit, back = 13, up = 8, wide = 10, at = s.feet, reach = 80 }, { t = 0, life = c.rise, shake = 0.35, at = c.home, reach = 60 }, { t = c.hit, life = 0.3, shake = 1.5, at = c.at, reach = 100 } }
		end,
		draw = function(p, c, t)
			local row, S = c.stuff, c.size
			local up = Num.soft(Num.part(t, 0, c.rise))
			local down = Num.into(Num.part(t, c.hit + c.stay, c.stop - 0.1), 1.7)
			local q = Acting.at(c.pose, math.max(0, t - c.rise * 0.8) / (if t < c.hit then c.slow * (c.hit - c.rise * 0.8) / (c.hit - c.rise) else 1.6) + (if t > c.hit then Acting.poses[c.pose].go * (1 - 1 / 1.6) + 0 else 0))
			if t > c.hit then -- after the blow it stays in the pose
				q = Acting.at(c.pose, math.min(Acting.poses[c.pose].go + (t - c.hit) * 0.35, Acting.poses[c.pose].stop - 0.42))
			end
			local g = Ground.under(c.home)
			local walk = Num.soft(Num.part(t, c.rise * 0.75, c.hit - 0.1))
			if c.step > 1 and walk > 0 and walk < 1 then
				local a = math.sin(walk * math.pi)
				q = table.clone(q)
				q.lf, q.rf, q.pos = V3(0, 0.24 * a, -0.42 * a), V3(0, 0.03 * a, 0.36 * a), q.pos - V3(0, 0.07 * a, 0)
			end
			local now = Ground.under(c.home + c.dir * c.step * walk)
			p:skirt("step", c.hit - 0.12, Ground.under(c.home + c.dir * c.step), S * 1.6, g.color:Lerp(row.dust, 0.5), 8)
			local cf = CFrame.lookAt(now.p, now.p + c.dir) * CFrame.new(math.sin(t * 40) * 0.12 * (1 - up), -(1 - up) * S * 5.8 - down * S * 6.2, 0)
			local see = math.max(row.tr, c.ghost)
			local grip = Figures.guard(p.e, cf, S, q, row, { tr = see, horns = c.horns, eyes = if row.glow > 0.2 then row.light else Color3.fromRGB(255, 196, 90) })
			if c.sword then
				p.e:shape("sword", grip, S * 1.15, row.light, row.mat, see)
				local tip = (grip * CFrame.new(0, 0, -4.6 * S)).Position
				p.e:band("glow_soft", { grip.Position, tip }, S * 1.3, c.color, 0.5, { glow = 1 })
			end
			if c.ghost > 0 then
				for i = 1, 7 do -- a spirit: light climbs up it
					local pts = {}
					local a = i / 7 * 6.283 + t
					for z = 0, 6 do
						pts[z + 1] = g.p + Num.dir(a + z * 0.3) * S * (1.9 - 0.12 * z) + V3(0, S * (z * 0.95) * up, 0)
					end
					p.e:band("band_fire", pts, function(k: number)
						return S * 0.7 * (1 - k)
					end, c.color, function(k: number)
						return 0.45 + 0.55 * math.max(k, down)
					end, { glow = 0.9, bright = 1.6 })
				end
			end
			p:cracks(0, g, S * 2.6, if row.glow > 0.4 then c.color else nil, c.stop)
			p:skirt("up", 0.03, g, S * 2.4, g.color:Lerp(row.dust, 0.5), 14)
			p:stones("up", 0.05, g, 10, S * 3, S * 1.8, S * 0.4, rubble(g, row))
			p:slabs(0, g, S * 1.7, 11, c.hit + c.stay)
			p:mist("dust", if t < c.rise or down > 0 then 30 else 0, CFrame.new(g.p + V3(0, 1, 0)), V3(S * 4, 1, S * 3), S * 1.4, row.dust, 5, 0.35)
			p:mist("crumb", if up >= 1 and down <= 0 then 8 else 0, CFrame.new(g.p + V3(0, S * 3.4, 0)), V3(S * 3, S * 2, S), S * 0.5, row.dust, 1, 0.5)
			local z = Ground.under(c.at)
			thump(p, "hit", c.hit, z, S * 2.7, row)
			p:column("hit", c.hit + 0.02, z.p, S * 4.2, z.color:Lerp(row.dust, 0.6), { life = 1.3, hot = if row.name == "lava" or row.name == "fire" then row.light else nil })
			if row.glow > 0.3 then
				p.e:lamp(cf.Position + V3(0, S * 4, 0) + c.dir * S, if row.name == "lava" then row.light else c.color, 5 * up * (1 - down), S * 7)
				p:embers("em", 24 * up * (1 - down), CFrame.new(g.p + V3(0, S * 2.6, 0)), V3(S * 3, S * 4, S * 2), if row.name == "lava" then row.light else c.color, 6)
			end
			if t < c.hit then
				p.e:flat("ring_thin", Ground.frame(z, Vector3.zAxis, 0.12), c.radius * 2 * (1.25 - 0.25 * t / c.hit), if row.glow > 0.2 then c.color else Color3.fromRGB(255, 90, 60), 0.75 - 0.6 * t / c.hit, { glow = 0.7, bright = 1.6 })
			end
		end,
	},
	twin = {
		say = "Copies of the caster's own body, with his real clothes, that move exactly as he moves: a row beside him (beside), a circle round the aim (round) or one giant behind him (giant). They leap and strike at the end (mark strike).",
		set = { mode = "beside", count = 4, size = 1, time = 1, skin = false, clear = 0.15, damage = 12, push = 30, stay = 0.35 },
		stuff = "shadow",
		home = "self",
		marks = { "up", "strike", "gone" },
		plan = function(c, s)
			c.aim = Ground.under(s.aim).p
			local side = s.dir:Cross(Vector3.yAxis)
			c.hit = c.time
			c.stop = c.time + c.stay + 0.7
			c.list = {}
			local n = if c.mode == "giant" then 1 else c.count
			for i = 1, n do
				local a, b
				if c.mode == "round" then
					local d = Num.dir(i / n * 6.283 + 0.4)
					a, b = c.aim + d * 11, c.aim + d * 3.4
				elseif c.mode == "giant" then
					a = s.feet - s.dir * c.size * 1.6
					b = c.aim - s.dir * math.min(c.size * 3.4, (c.aim - a).Magnitude) -- one great step, then the blow lands on the aim
				else
					local x = math.ceil(i / 2) * (if i % 2 == 0 then 1 else -1)
					a, b = s.feet + side * x * 4.4 - s.dir * math.abs(x) * 1.4, c.aim + Num.dir(math.atan2(-s.dir.Z, -s.dir.X) - x * 0.75) * 3.4
				end
				c.list[i] = { a = Ground.under(a).p, b = Ground.under(b).p, late = 0.045 * i }
			end
			c.marks, c.spots = { up = 0.3, strike = c.hit, gone = c.hit + c.stay }, { up = s.feet, strike = c.aim, gone = c.aim }
			c.zones = { { t0 = c.hit, at = c.aim, r = if c.mode == "giant" then 4 + c.size * 1.6 else 6, damage = c.damage, push = c.push, lift = 24 } }
			c.wishes = { { t = c.hit, life = 0.2, shake = if c.mode == "giant" then 1.3 else 0.6, at = c.aim, reach = 60 } }
		end,
		draw = function(p, c, t, s)
			local root = s.caster and s.caster:FindFirstChild("HumanoidRootPart")
			if not root then
				return
			end
			local row, K = c.stuff, c.size
			if not c.skins then -- one copy of every visible part, without joints and scripts
				c.skins = {}
				for i in c.list do
					local set = {}
					for _, d in s.caster:GetDescendants() do
						if d:IsA("BasePart") and d ~= root and d.Transparency < 0.95 then
							local q = d:Clone()
							for _, x in q:GetDescendants() do
								if x:IsA("JointInstance") or x:IsA("Attachment") or x:IsA("LuaSourceContainer") or x:IsA("WeldConstraint") or not c.skin and (x:IsA("Decal") or x:IsA("SurfaceAppearance")) then
									x:Destroy()
								end
							end
							q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.Size = true, false, false, false, d.Size * K
							if not c.skin then
								q.Color, q.Material = row.color:Lerp(row.dark, 0.3), row.mat
							end
							q.Transparency = c.clear
							q.Parent = s.folder
							table.insert(set, { q, d })
						end
					end
					c.skins[i] = set
				end
			end
			for i, m in c.list do
				local go = c.hit - 0.24
				local k = if c.mode == "giant" then Num.soft(Num.part(t, c.hit - 0.4, c.hit - 0.03)) else Num.into(Num.part(t, go, c.hit), 1.6)
				local rise = Num.soft(Num.part(t, m.late, m.late + 0.3))
				local fade = Num.part(t, c.hit + c.stay + m.late, c.hit + c.stay + m.late + 0.4)
				local pos = m.a:Lerp(m.b, k) + V3(0, 3 * K - (1 - rise) * 6.4 * K + math.sin(k * math.pi) * (if c.mode == "giant" then K * 0.6 else 5), 0)
				local look = if c.mode == "giant" then s.dir else Num.flat(c.aim - m.a, s.dir)
				local at = CFrame.lookAt(pos, pos + look) * A(0, 0, if c.mode == "giant" then 0 else k * (1 - k) * 2)
				for _, x in c.skins[i] do
					if x[2].Parent then
						local rel = root.CFrame:ToObjectSpace(x[2].CFrame)
						x[1].CFrame = at * (rel - rel.Position + rel.Position * K)
						x[1].Transparency = math.max(c.clear + (1 - c.clear) * fade, p.e.veil(x[1].CFrame, x[1].Size))
					end
				end
				local g = Ground.under(m.a)
				local wide = 6.5 * K * math.min(1, rise * 2) * (1 - Num.part(t, 0.5, 0.9))
				if row.glow > 0.4 then -- light has no puddle, it shines out of the floor
					p.e:flat("glow_soft", Ground.frame(g, Num.dir(i * 2.1), 0.1), wide * 1.2, row.color, 0.35, { glow = 1, z = 0.2 })
				else
					p.e:flat("puddle", Ground.frame(g, Num.dir(i * 2.1), 0.1), wide, row.dark, 0.1, { glow = 0, z = 0.2 })
				end
				p:mist("m" .. i, if rise < 1 or fade > 0 and fade < 1 then 34 else 0, CFrame.new(pos), V3(2.2, 5, 1.4) * K, 2.4 * K, row.dust, 5, 0.25)
				if k > 0 and t < c.hit + 0.15 and c.mode ~= "giant" then
					local pts = {}
					for z = 0, 6 do
						local u = math.max(0, k - 0.09 * z)
						pts[z + 1] = m.a:Lerp(m.b, u) + V3(0, 3 + math.sin(u * math.pi) * 5, 0)
					end
					p.e:band("band_soft", pts, function(u: number)
						return 2.6 * (1 - u)
					end, if row.name == "shadow" then row.light else c.color, function(u: number)
						return 0.3 + 0.7 * u
					end, { glow = 0.8, bright = 1.6 })
				end
				p:burst("off" .. i, c.hit + c.stay + m.late, 14, CFrame.new(m.b + V3(0, 3, 0)), V3(2, 5, 2), function()
					return { Texture = "flip_smoke_4x4", Color = ColorSequence.new(row.dust), Size = Pen.ns({ 0, 1.2 }, { 1, 3 }), Transparency = Pen.ns({ 0, 0.2 }, { 1, 1 }), Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(2, 8), SpreadAngle = Vector2.new(180, 180), Acceleration = V3(0, 5, 0) }
				end)
			end
			local g = Ground.under(c.aim)
			local light = if row.name == "shadow" then row.light else c.color
			local R = if c.mode == "giant" then K * 2.2 else 6
			p:flash("hit", c.hit, c.aim + V3(0, 3, 0), R * 1.3, light)
			p:ring(c.hit, g, R * 2, light, 0.4)
			p:cracks(c.hit, g, R, light, 1)
			p:sparks("hit", c.hit, c.aim + V3(0, 3, 0), 26, 60, light)
			p:skirt("hit", c.hit, g, R, row.dust, 10)
		end,
		finish = function(_, c)
			for _, set in c.skins or {} do
				for _, x in set do
					x[1]:Destroy()
				end
			end
			c.skins = nil
		end,
	},
	guards = {
		say = "Small guards of any stuff climb out of the floor, run to the aim, strike and crumble.",
		set = { count = 5, size = 1, speed = 30, damage = 8, push = 18, sword = true },
		stuff = "stone",
		marks = { "up", "strike", "gone" },
		plan = function(c, s)
			local side = c.dir:Cross(Vector3.yAxis)
			c.list, c.marks, c.spots = {}, { strike = {}, up = 0.35 }, { strike = {}, up = s.feet }
			local last = 0
			for i = 1, c.count do
				local x = i - (c.count + 1) / 2
				local a = Ground.under(s.feet + side * x * 6 - c.dir * (1.5 + math.abs(x) * 1.6) + c.dir * 3).p
				local d = Num.dir(math.atan2(-c.dir.Z, -c.dir.X) - x * 4.4 / c.count)
				local b = Ground.under(c.at + d * 3.6).p
				local run = (b - a).Magnitude / (c.speed * (0.92 + 0.16 * Num.hash(i, c.seed)))
				local at = 0.4 + 0.06 * i + run + 0.24
				c.list[i] = { a = a, b = b, go = 0.4 + 0.06 * i, run = run, hit = at }
				c.marks.strike[i], c.spots.strike[i] = at, b
				last = math.max(last, at)
				table.insert(c.zones, { t0 = at, at = c.at, r = 5, damage = c.damage, push = c.push })
			end
			c.gone = last + 0.45
			c.marks.gone, c.spots.gone = c.gone, c.at
			c.stop = c.gone + 1.4
		end,
		draw = function(p, c, t)
			local row = c.stuff
			for i, m in c.list do
				local rise = Num.over(Num.part(t, 0.04 * i, 0.04 * i + 0.32), 0.06)
				local bye = c.gone + 0.1 * Num.hash(i, c.seed)
				if t < bye then
					local k = Num.part(t, m.go, m.go + m.run)
					
					local pos = m.a:Lerp(m.b, k)
					pos = V3(pos.X, m.a.Y + (m.b.Y - m.a.Y) * k, pos.Z) - V3(0, (1 - rise) * 6 * c.size, 0)
					local look = if k < 1 then m.b - m.a else c.at - m.b
					local cf = CFrame.lookAt(pos, pos + Num.flat(look, c.dir))
					local q = if t < m.go then Acting.at("raise", 0.2 * rise) elseif k < 1 then Figures.run(k * (m.b - m.a).Magnitude / (3.4 * c.size)) else Acting.at(if c.sword then "sweep" else "slam", math.min(0.55, t - (m.hit - 0.32)))
					local grip = Figures.guard(p.e, cf, c.size, q, row, {})
					if c.sword then
						p.e:shape("sword", grip, 0.95 * c.size, row.light, Enum.Material.Metal, 0)
						local w = Num.part(t, m.hit - 0.08, m.hit + 0.14)
						if w > 0 and w < 1 then
							local pts = {}
							for z = 0, 8 do
								local a = (z / 8 - 0.5) * 2.4 + (w - 0.5) * 1.4
								pts[z + 1] = (cf * CFrame.new(math.sin(-a) * 4.6 * c.size, 3.2 * c.size, -math.cos(a) * 4.6 * c.size)).Position
							end
							p.e:band("spark_streak", pts, function(u: number)
								return 1.5 * c.size * math.sin(u * math.pi)
							end, WHITE, w, { glow = 0.8, bright = 1.8 })
						end
					end
					if k > 0 and k < 1 then
						p:mist("run" .. i, 12, CFrame.new(pos + V3(0, 0.4, 0)), V3(1, 0.2, 1), 1.8, row.dust, 3, 0.4)
					end
				end
				local g = Ground.under(m.a)
				p:skirt("u" .. i, 0.04 * i, g, 3 * c.size, g.color:Lerp(row.dust, 0.5), 5)
				p:cracks(0.04 * i, g, 2.4 * c.size, nil, 1.6)
				p:flash("h" .. i, m.hit, c.at + V3(0, 3, 0) + Num.dir(i * 2) * 1.2, 4, row.light)
				p:sparks("h" .. i, m.hit, c.at + V3(0, 3, 0), 9, 34, row.light)
				p.low = Ground.under(m.b).p.Y
				p:bits("g" .. i, bye, CFrame.new(m.b + V3(0, 2.8 * c.size, 0)), V3(2.4, 4.6, 1.4) * c.size, 16, 9, 1.1 * c.size, { bit = if row.bit[1] == "coin" then { "coin" } else row.bit, color = row.color, light = row.light, mat = row.mat, tr = row.tr }, { life = 1.2 })
				p:skirt("g" .. i, bye, Ground.under(m.b), 2.6 * c.size, row.dust, 5)
			end
		end,
	},
	eye = {
		say = "A great eye opens in the sky, looks about, finds the target and stares: everything it looks at is burnt (stare) or only marked.",
		set = { size = 10, high = 20, time = 2.6, stare = true, damage = 8, every = 0.2 },
		stuff = "crystal",
		marks = { "open", "look", "shut" },
		plan = function(c, s)
			c.look = 0.95
			c.stop = c.time + 0.8
			c.pos = Ground.under(c.at).p + V3(0, c.high, 0) + s.dir * 13
			c.marks, c.spots = { open = 0.35, look = c.look, shut = c.time }, { open = c.pos, look = c.at, shut = c.pos }
			if c.stare then
				c.zones = { { t0 = c.look + 0.1, t1 = c.time, every = c.every, at = c.at, r = 4.5, high = 12, damage = c.damage } }
			end
			c.wishes = { { t = 0, life = c.time, dark = 0.5, up = -1, back = 4, wide = 6, at = c.at, reach = 80 } }
		end,
		draw = function(p, c, t, s)
			local row, S = c.stuff, c.size
			local open = Num.over(Num.part(t, 0.12, 0.42), 0.08) * (1 - Num.into(Num.part(t, c.time, c.time + 0.22), 2))
			local blink = 1 - math.sin(Num.part(t, 0.66, 0.8) * math.pi)
			local seen = Num.part(t, 0, 0.12) * (1 - Num.part(t, c.time + 0.3, c.time + 0.6))
			local goal = c.at + V3(0, 3, 0)
			local r = c.person and c.person.Parent and c.person:FindFirstChild("HumanoidRootPart")
			if r then
				goal = r.Position
			end
			local cam = Num.face(c.pos, s.feet + V3(0, 6, 0) - c.pos)
			local want = Num.face(c.pos, goal - c.pos)
			local roam = cam * A(0.25 * math.sin(t * 7), 0.55 * math.sin(t * 5.3), 0)
			local k = Num.soft(Num.part(t, c.look - 0.16, c.look))
			local ball = roam:Lerp(want, k)
			local socket = cam:Lerp(want, 0.55)
			local gap = open * blink
			if seen > 0 then
				p.e:part("Ball", CFrame.new(c.pos), V3(S, S, S) * 0.98 * math.min(1, open * 1.2 + 0.02), Color3.fromRGB(238, 232, 226), Enum.Material.SmoothPlastic, 0)
				if gap > 0.1 then
					local f = ball * CFrame.new(0, 0, -S * 0.455)
					p.e:part("Cylinder", f * A(0, math.pi / 2, 0), V3(S * 0.1, S * 0.5, S * 0.5), row.color, Enum.Material.Neon, 0)
					p.e:part("Cylinder", f * CFrame.new(0, 0, -S * 0.02) * A(0, math.pi / 2, 0), V3(S * 0.1, S * 0.42, S * 0.42), row.color:Lerp(row.light, 0.5), Enum.Material.SmoothPlastic, 0)
					p.e:part("Ball", f * CFrame.new(0, 0, -S * 0.035), V3(S * (0.1 + 0.05 * math.sin(t * 9)), S * 0.36, S * 0.1), Color3.new(0.02, 0.01, 0.03), Enum.Material.SmoothPlastic, 0)
					p.e:part("Ball", f * CFrame.new(-S * 0.11, S * 0.12, -S * 0.06), V3(1, 1, 0.5) * S * 0.09, WHITE, Enum.Material.Neon, 0)
				end
				local flesh = row.dark:Lerp(Color3.fromRGB(74, 66, 86), 0.55)
				for q = -1, 1, 2 do -- two lids, the upper one opens further and follows the look a little
					local tilt = q * (if q > 0 then 0.62 else 0.42) * gap + (if q > 0 then 0.04 * math.sin(t * 3) * gap else 0)
					local cf = socket * A(tilt, 0, if q > 0 then 0 else math.pi)
					p.e:shape("lid", cf, S * 0.5, flesh, Enum.Material.Slate, 0)
					for i = 1, 9 do -- lashes of horn
						local a = (i - 5) * 0.27
						p.e:shape("claw", cf * A(0, a, 0) * CFrame.new(0, -0.02 * S, -S * 0.57) * A(0.5 + 0.1 * math.sin(i * 2.3), 0, 0), S * (0.13 + 0.05 * math.sin(i * 1.7)), row.dark:Lerp(row.color, 0.35), Enum.Material.SmoothPlastic, 0)
					end
				end
				for i = 1, 7 do -- veins run to the iris
					local a = i / 7 * 6.283 + Num.hash(i, c.seed)
					local pts = {}
					for z = 0, 3 do
						local w = 0.62 + 0.2 * z
						local b2 = a + 0.16 * math.sin(z * 2.4 + i)
						pts[z + 1] = (ball * CFrame.new(math.cos(b2) * math.sin(w) * S * 0.497, math.sin(b2) * math.sin(w) * S * 0.497, -math.cos(w) * S * 0.497)).Position
					end
					p.e:band("spark_streak", pts, function(k: number)
						return S * (0.012 + 0.03 * k)
					end, Color3.fromRGB(150, 30, 60), 0.2, { glow = 0, z = 0.1 })
				end
				for i = 1, 12 do -- torn stone hangs round it
					local a = i / 12 * 6.283 + t * 0.4
					local z = socket * CFrame.new(math.cos(a) * S * (0.85 + 0.2 * Num.hash(i, 3)), math.sin(a) * S * 0.72, S * 0.12)
					p.e:shape(ROCKS[1 + i % 3], z * A(t + i, i, t * 0.7), S * (0.1 + 0.16 * Num.hash(i, c.seed)) * open, row.dark:Lerp(row.color, 0.25), Enum.Material.Slate, 0)
				end
				p.e:flat("rays_burst", socket * CFrame.new(0, 0, S * 0.4) * A(math.pi / 2, 0, 0) * A(0, t * 0.5, 0), S * 3.4 * open, c.color, 0.8, { glow = 1 })
				p.e:flat("glow_soft", socket * CFrame.new(0, 0, S * 0.45) * A(math.pi / 2, 0, 0), S * 3 * open, c.color, 0.78, { glow = 1 })
				p.e:lamp(c.pos + s.dir * -S, c.color:Lerp(WHITE, 0.4), 2.6 * open, 34)
			end
			if t > c.look and t < c.time + 0.1 then
				local tip = Ground.under(goal)
				local from = (ball * CFrame.new(0, 0, -S * 0.55)).Position
				local n = Num.over(Num.part(t, c.look, c.look + 0.15), 0.2) * (1 - Num.part(t, c.time, c.time + 0.1))
				local beat = 1 + 0.12 * math.sin(t * 40)
				local pts = { from, from:Lerp(tip.p, 0.33), from:Lerp(tip.p, 0.66), tip.p }
				if c.stare then
					p.e:band("glow_soft", pts, function(u: number)
						return S * (0.05 + 0.6 * u) * n * beat
					end, c.color, 0.5, { glow = 1, bright = 1.2 })
					p.e:band("band_fire", pts, function(u: number)
						return S * (0.05 + 0.32 * u) * n * beat
					end, c.color:Lerp(WHITE, 0.2), 0.1, { glow = 0.8, bright = 1.9 })
					p.e:band("spark_streak", pts, function(u: number)
						return S * (0.03 + 0.17 * u) * n
					end, WHITE, 0, { glow = 1, bright = 2.4 })
					p:mist("burn", 26, CFrame.new(tip.p + V3(0, 0.6, 0)), V3(3, 0.3, 3), 4, c.color:Lerp(WHITE, 0.4), 9, 0.3)
					p:floorlight(tip, 8, c.color, n)
					p.e:lamp(tip.p + V3(0, 7, 0), c.color, 6 * n, 26)
				end
				p.e:flat("ring_runes", Ground.frame(tip, Vector3.zAxis, 0.13) * A(0, t * 1.4, 0), 10 * n, c.color, 0.2, { glow = 0.9, bright = 1.8 })
			end
			p:ring(c.look, Ground.under(c.at), 10, c.color, 0.35)
			if c.stare then
				p:cracks(c.look + 0.05, Ground.under(c.at), 5, c.color, c.stop - c.look)
			end
			p.low = Ground.under(c.at).p.Y
			p:bits("end", c.time + 0.3, CFrame.new(c.pos), V3(S, S, S) * 0.7, 26, 22, S * 0.16, { bit = ROCKS, color = row.dark, light = row.color, mat = Enum.Material.Slate, tr = 0 }, { life = 1.2 })
			p:flash("end", c.time + 0.28, c.pos, S, c.color)
		end,
	},
}
