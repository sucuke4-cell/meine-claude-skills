-- Wear: one burning body on this screen. draw() runs once per picture, act() after the animations. The state comes from Judge (one attribute), the rows from Look.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local Parts = require(script.Parent.Parts)
local Judge = require(script.Parent.Judge)
local Look = require(script.Parent.Look)
local Moment = require(script.Parent.Moment)
local Stance = require(script.Parent.Stance)
local Ear = require(script.Parent.Ear)
local Scene = require(script.Parent.Scene)
local Easel, Pen, Num, Ground, Aura, Doll, Lens = Parts.Easel, Parts.Pen, Parts.Num, Parts.Ground, Parts.Aura, Parts.Doll, Parts.Lens
local V3, CF, A, C, R = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local WHITE = Color3.new(1, 1, 1)
local part, soft = Num.part, Num.soft
local Wear = {}
Wear.__index = Wear
Wear.settings = { shake = true, sound = 1, stance = true, scene = true, day = nil :: number? } -- day: 0 night, 1 day, nil = the clock of the game decides. scene: see Scene.luau

local function random(): number
	return math.random() - 0.5
end
local function daylight(): number
	local d = Wear.settings.day
	if d then
		return d
	end
	local h = Lighting.ClockTime
	return soft(part(h, 5.6, 7.4)) * (1 - soft(part(h, 16.8, 18.6)))
end

function Wear.new(model: Model, home: Instance): any
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	local hum = model:FindFirstChildOfClass("Humanoid")
	if not root or not hum then
		return nil
	end
	local f = Instance.new("Folder")
	f.Name = "Aura"
	f.Parent = home
	local u = math.clamp(root.Size.Y / 2, 0.3, 8)
	local easel = Easel.new(f)
	local w = setmetatable({
		model = model, root = root, hum = hum, home = home, folder = f, easel = easel, pen = Pen.new(easel, "", 1 + math.floor(math.random() * 90)), u = u,
		legs = if model:FindFirstChild("Torso") then 3 * u else root.Size.Y / 2 + hum.HipHeight, -- from the middle of the root down to the floor
		limbs = {}, rows = {}, shots = {}, feet = {}, hands = {}, seats = {}, hums = {}, notes = {}, hits = {}, seed = math.random(1, 900), beat = -1, hit = 0, heard = 0, ran = 0, born = Workspace:GetServerTimeNow(),
		tier = 3, k = 0, shown = 0, high = 0, go = 0, bank = 0, still = 1, calm = 0, air = 0, fall = 0, seen = "", burnt = 0, day = daylight(),
	}, Wear)
	w:read(true)
	return w
end
function Wear.own(w: any): boolean
	local me = Players.LocalPlayer
	return me ~= nil and me.Character == w.model
end
-- The attribute changed (or he has just come into view)
function Wear.read(w: any, first: boolean?)
	local from, to, at = Judge.read(w.model)
	local now = Workspace:GetServerTimeNow()
	w.from, w.to, w.at = from, to, at
	w.rise = if to > from then Look.level(to).rise else 0
	w.late = now - at > w.rise + 0.4 -- everything has happened already: no burst, the fire is just there
	w.done = w.late
	w.notes = {}
	if w.late then
		return
	end
	local L, r = to, w.rise
	w.surge, w.fist = 0, false
	Ear.hush(w.gather) -- he changed his mind while he gathered
	w.gather = nil
	local function note(t: number, name: string, loud: number)
		table.insert(w.notes, { t = at + t, name = name, loud = loud })
	end
	if to > from then
		note(0, "charge" .. L, 1)
		if Look.level(L).fist then
			note(Look.level(L).fist, "fist", 1)
		end
		local cinema = w:own() and Scene.start(w, L, at)
		note(r, "burst" .. L, 1)
		if Wear.settings.shake then
			local mid = w.root.Position
			local wishes: { any } = {}
			if w:own() then
				if not cinema then
					table.insert(wishes, { t = 0.3, life = r - 0.45, wide = -5 - 1.5 * L })
					table.insert(wishes, { t = r + 0.3, life = 0.15, wide = 4 + 2 * L })
				end
				local a, b = Look.level(L).pull[1], r - 0.12 -- the ground trembles more and more, then it is still for a breath
				for i = 1, math.floor((b - a) / 0.16) do
					table.insert(wishes, { t = a + i * 0.16, life = 0.16, shake = 0.04 + (0.12 + 0.03 * L) * i * 0.16 / (b - a) })
				end
				for _, s in Look.level(L).surge do
					table.insert(wishes, { t = s, life = 0.2, shake = 0.22 + 0.06 * L })
				end
				if Look.level(L).fist then
					table.insert(wishes, { t = Look.level(L).fist, life = 0.2, shake = 0.5 })
				end
			end
			table.insert(wishes, { t = r, life = 0.4 + 0.08 * L, shake = 0.5 + 0.42 * L, at = mid, reach = 20 + 18 * L })
			table.insert(wishes, { t = r + 0.22, life = 0.4 + 0.1 * L, shake = 0.2 + 0.2 * L, at = mid, reach = 20 + 18 * L })
			Lens.add(wishes, at)
		end
	elseif to == 0 then
		note(0, "off", 0.6 + 0.13 * from)
		if not first then
			Moment.off(w.home, at, w:mid(), w:view(), w.u)
		end
	end
end
function Wear.mid(w: any): Vector3 -- the middle of the chest, wherever the animation has it
	local chest = w.model:FindFirstChild("UpperTorso") or w.model:FindFirstChild("Torso") or w.root
	return chest.Position
end
function Wear.view(w: any): Vector3 -- level direction from him to the camera
	local cam = Workspace.CurrentCamera
	return if cam then Num.flat(cam.CFrame.Position - w.root.Position, w.facing) else V3(0, 0, 1)
end

-- ---- particles: one seat (attachment) for every emitter. It jumps to a new place each picture, so the births are spread over the whole limb.
local function seat(w: any, on: BasePart, props: any): any
	local a = Instance.new("Attachment")
	a.Name = "AuraSeat"
	local m = Easel.emitter(props)
	m.Parent = a
	a.Parent = on
	local s = { a = a, m = m, on = on, live = false, rate = 0, keep = props.VelocityInheritance or 0 }
	table.insert(w.seats, s)
	return s
end
local function flow(s: any, rate: number, tail: number)
	local keep = s.keep * tail -- in a jump the fire stays behind like the tail of a comet
	if s.m.VelocityInheritance ~= keep then
		s.m.VelocityInheritance = keep
	end
	local on = rate > 0.05
	if on and math.abs(rate - s.rate) > 0.04 * rate then
		s.rate = rate
		s.m.Rate = rate
	end
	if s.live ~= on then
		s.live = on
		s.m.Enabled = on
	end
end
-- Builds the fire for a level (or changes it): the flames that already fly change with it.
function Wear.build(w: any, level: number)
	local l, u, day = Look.level(level), w.u, w.day
	w.built, w.builtDay = level, day
	for _, r in Look.limbs do
		local b = w.model:FindFirstChild(r[1])
		if b and b:IsA("BasePart") then
			local props = Look.limb(r[2] * u * (0.74 + 0.1 * level), day, l.add)
			local s = w.limbs[r[1]]
			if s and s.on == b then
				Easel.dress(s.m, props)
			else
				w.limbs[r[1]] = seat(w, b, props)
				w.limbs[r[1]].lift = r[3]
			end
		end
	end
	for name, row in Look.rows do
		if row.rate[level] > 0 or w.rows[name] then
			local props = row.make(u, l, day)
			if w.rows[name] then
				Easel.dress(w.rows[name].m, props)
			else
				w.rows[name] = seat(w, w.root, props)
			end
		end
	end
	for name, make in Look.shots do
		if w.shots[name] then
			Easel.dress(w.shots[name].m, make(u, l, day))
		else
			w.shots[name] = seat(w, w.root, make(u, l, day))
		end
	end
end
local function place(s: any, at: Vector3, up: Vector3?)
	s.a.CFrame = s.on.CFrame:ToObjectSpace(if up and up.Y < 0.999 then CFrame.fromMatrix(at, Num.flat(up:Cross(V3(0, 0, -1)), Vector3.xAxis), up) else CF(at))
end
local function shoot(w: any, name: string, at: Vector3, n: number, up: Vector3?)
	local s = w.shots[name]
	if s then
		place(s, at, up)
		s.m:Emit(math.max(1, math.floor(n * Easel.detail + 0.5)))
	end
end

-- How free a point is from the way camera -> body: 0 = right in front of him or of the lens, 1 = beside it
function Wear.clear(w: any, pos: Vector3, near: number, wide: number): number
	local cam = Workspace.CurrentCamera
	if not cam then
		return 1
	end
	local from = cam.CFrame.Position
	local way = w:mid() - from
	local far = way.Magnitude
	local k = (pos - from):Dot(way.Unit)
	if k > far - 1.2 * w.u or k < 0 then
		return 1
	end
	return part((pos - from - way.Unit * k).Magnitude, near, wide) * part(k, 1.5 * w.u, 4 * w.u)
end
-- ---- pieces of the floor that hang in the air round him while he stands, and drop when he leaves
local function stones(w: any, dt: number, t: number, wish: boolean, floor: any, n: number, shake: number)
	local s = w.stones
	if wish and not s and floor.hit then
		s = { spot = floor, turn = 0, seed = math.floor(t * 13) % 90, list = {} }
		w.stones = s
		for i = 1, n do
			s.list[i] = { y = -0.4, v = 0, wait = 0.07 * i }
		end
	end
	if not s then
		return
	end
	s.turn += dt
	local alive = false
	for i, p in s.list do
		local a, b, c = Num.hash(i, s.seed), Num.hash(i, s.seed + 3), Num.hash(i, s.seed + 5)
		local size = (0.16 + 0.34 * c * c) * (0.7 + 0.3 * w.level) * w.u
		if wish then
			p.wait -= dt
			if p.wait < 0 then
				p.v = 0
				p.y += ((0.5 + (2.4 + 0.9 * w.level) * b) * w.u - p.y) * (1 - math.exp(-dt * (1.4 + a)))
			end
		else
			p.v += 70 * dt
			p.y = math.max(p.y - p.v * dt, -0.5)
		end
		if p.y > -0.45 then
			alive = true
			local way = Num.ring(i, #s.list, s.seed, 0.7) + s.turn * (0.1 + 0.12 * a)
			local far = (2.3 + 2.6 * c) * w.u
			local pos = s.spot.p + Num.dir(way) * far + V3(0, p.y + (if wish then 0.16 * math.sin(t * (1.1 + a) + i) else 0), 0)
			local free = w:clear(pos, 1 * w.u, 2 * w.u) -- one that would cover him or the whole picture fades
			if shake > 0 then
				pos += V3(math.sin(t * 71 + i), math.sin(t * 63 + i * 2), math.sin(t * 57 + i * 3)) * 0.05 * shake
			end
			w.easel:shape("rock" .. (1 + i % 3), CF(pos) * A(a * 6 + t * (0.3 + 0.5 * b), c * 6 + t * 0.35, b * 6), size, s.spot.color:Lerp(if a > 0.5 then WHITE else Color3.new(), 0.22 * b), s.spot.mat, 1 - free)
		end
	end
	if not alive and not wish then
		w.stones = nil
	end
end

-- ---- what the feet do
local FEET, HANDS = { "RightFoot", "LeftFoot", "Right Leg", "Left Leg" }, { "RightHand", "LeftHand", "Right Arm", "Left Arm" }
local function steps(w: any, floor: any, now: number)
	for i, n in FEET do
		local b = w.model:FindFirstChild(n)
		if b then
			local low = b.CFrame * V3(0, -b.Size.Y / 2, 0)
			local h = low.Y - floor.p.Y
			local f = w.feet[i] or { up = false, at = 0 }
			w.feet[i] = f
			if h > 0.4 * w.u then
				f.up = true
			elseif f.up and h < 0.24 * w.u and now - f.at > 0.16 then
				f.up, f.at = false, now
				local at = V3(low.X, floor.p.Y, low.Z)
				shoot(w, "ring", at + floor.n * 0.08, 1, floor.n)
				shoot(w, "kick", at + V3(0, 0.2, 0), 7)
				shoot(w, "print", at + V3(0, 0.75 * w.u, 0), 2)
			end
		end
	end
end
-- Two thin bands of light that the hands draw behind them
local function ribbons(w: any, now: number, k: number)
	for i, n in HANDS do
		local b = w.model:FindFirstChild(n)
		if b then
			local h = w.hands[i] or {}
			w.hands[i] = h
			table.insert(h, 1, { now, b.CFrame * V3(0, -b.Size.Y * 0.4, 0) })
			while #h > 2 and now - h[#h][1] > 0.6 do
				table.remove(h)
			end
			if k > 0.05 and #h > 4 then
				local pts = {}
				local j = 1
				local side = w.root.CFrame.RightVector
				for q = 0, 6 do -- it curls while it fades
					local want = now - q * 0.085
					while j < #h - 1 and h[j + 1][1] > want do
						j += 1
					end
					local a, c = h[j], h[j + 1]
					pts[q + 1] = a[2]:Lerp(c[2], math.clamp((a[1] - want) / math.max(1e-3, a[1] - c[1]), 0, 1))
					local curl, big = now * 11 - q * 1.15 + i * 2.4, 0.075 * q * w.u
					pts[q + 1] += side * math.sin(curl) * big + V3(0, math.cos(curl * 0.83) * big, 0)
				end
				w.easel:band("energy_noise", pts, function(q: number)
					return (0.8 + 0.3 * q) * w.u * math.min(1, 0.25 + q * 4)
				end, Look.color.blue, function(q: number)
					return 1 - 0.6 * k * (1 - q) ^ 1.2 * math.min(1, 0.4 + q * 4)
				end, { glow = 1, bright = 1.6 })
				w.easel:band("spark_streak", pts, function(q: number)
					return 0.2 * (1 - q) * w.u
				end, Look.color.hot, function(q: number)
					return 1 - 0.75 * k * (1 - q)
				end, { glow = 1, bright = 2.2 })
			end
		end
	end
end
-- Lightning that crawls over the body: from the shoulder to the hand, from the hip to the foot
local WAYS = { { "RightUpperArm", "RightHand" }, { "LeftUpperArm", "LeftHand" }, { "UpperTorso", "RightFoot" }, { "Head", "LeftUpperArm" }, { "UpperTorso", "LeftFoot" }, { "RightHand", "RightFoot" }, { "Torso", "Right Leg" }, { "Head", "Left Arm" }, { "Right Arm", "Right Leg" }, { "Left Arm", "Left Leg" } }
local function crawl(w: any, now: number, view: Vector3, n: number)
	for i = 1, n do
		local x = now * (4.5 + i) + i * 0.4
		local beat, q = math.floor(x), x % 1
		local way = WAYS[1 + math.floor(Num.hash(beat, i + 70) * #WAYS)]
		local a, b = w.model:FindFirstChild(way[1]), w.model:FindFirstChild(way[2])
		if a and b and q < 0.72 then
			local pen = Pen.new(w.easel, "c" .. i, i * 17 + beat)
			pen.t = q / (4.5 + i)
			local out = view * 0.62 * w.u
			pen:bolt(0, 0.72 / (4.5 + i), a.Position + out, b.Position + out + V3(0, -0.2, 0), 0.06 * w.u, if i == 1 then Look.color.blue else Look.color.violet, { wild = 0.16, step = 0.4, forks = 1, z = 0.9 })
		end
	end
end
-- Lightning that jumps from him into the floor: a thick bolt that strikes twice, a flash on the stones, sparks. Every strike that is seen is heard.
local function strike(w: any, now: number, floor: any, view: Vector3, loud: number)
	if not floor.hit or #w.hits > 6 then
		return
	end
	local side = Vector3.yAxis:Cross(view)
	local d, goal
	for _ = 1, 4 do -- never across his face or right in front of the lens
		local a = math.random() * 6.283
		local s = math.sin(a) * 0.9
		d = (side * math.cos(a) + view * (if w:own() and Scene.on() then -math.abs(s) else s)).Unit
		goal = floor.p + d * (3 + 5.5 * math.random()) * w.u * (0.8 + 0.18 * w.level)
		if w:clear(goal + V3(0, 1.5 * w.u, 0), 1.5 * w.u, 3 * w.u) > 0.95 then
			break
		end
	end
	local spot = Ground.under(goal + V3(0, 2, 0), 1)
	if not spot.hit or math.abs(spot.p.Y - floor.p.Y) > 4 * w.u then
		return
	end
	table.insert(w.hits, { t = now, from = d * 0.7 * w.u + V3(0, (random() * 2 + 0.6) * w.u, 0), to = spot, seed = math.random(1, 9999), wide = (0.17 + 0.05 * w.level) * w.u })
	shoot(w, "kick", spot.p + spot.n * 0.15, 9 + 3 * w.level)
	if loud > 0 and now - w.heard > 0.3 then
		w.heard = now
		Ear.play(w.home, "zap", spot.p, loud * Wear.settings.sound)
	end
end
local function strikes(w: any, now: number, mid: Vector3, close: number)
	for i = #w.hits, 1, -1 do
		local h = w.hits[i]
		local t = now - h.t
		if t > 0.46 then
			table.remove(w.hits, i)
			continue
		end
		if close < 0.25 then -- a face fills the picture: no bolt across it
			continue
		end
		local pen = Pen.new(w.easel, "h" .. h.seed % 6, h.seed)
		pen.t = t
		local color = if h.seed % 3 == 0 then Look.color.violet else Look.color.blue
		pen:bolt(0, 0.14, mid + h.from, h.to.p, h.wide, color, { wild = 0.1, step = 1, forks = 3, z = 0.6 })
		pen:bolt(0.17, 0.17, mid + h.from, h.to.p, h.wide * 0.7, color, { wild = 0.13, step = 1, forks = 2, z = 0.6 })
		w.easel:flat("glow_soft", Ground.frame(h.to, Vector3.zAxis, 0.08), (3.4 + 7 * t) * w.u, Look.color.blue, 0.35 + 0.65 * math.min(1, t / 0.42), { glow = 1, bright = 1.6, z = 0.15 })
	end
end
-- Every few seconds the fire flares up: 0..1, up in a tenth of a second, down in half a second. The beat comes from the clock and his own number, so it needs no message.
local function flaring(w: any, now: number, level: number): (number, number, number)
	local every = Look.level(level).flare
	local x = (now + w.seed * 0.37) / every
	local beat = math.floor(x)
	local t = (x - beat - 0.45 * Num.hash(beat, w.seed)) * every
	return if t < 0 then 0 else math.min(1, t / 0.1) * math.exp(-math.max(0, t - 0.1) * 3.4), if t >= 0 then beat else beat - 1, t
end

function Wear.draw(w: any, now: number, dt: number): boolean -- false = nothing left to see
	local model, root, u, e, p = w.model, w.root, w.u, w.easel, w.pen
	local t = now - w.at
	local from, to, rise = w.from, w.to, w.rise
	-- how strong it burns
	local level, k = to, 1
	if w.late then
		k = soft(part(now - w.born, 0, 0.8))
	elseif to > from then
		if t < rise then
			level = if from > 0 then from else to
			k = Num.keys(t, Look.level(to).fire) -- goes down to almost nothing right before it breaks loose
			if from == 0 then
				k *= soft(part(t, 0.3, 1.2))
			end
		else
			k = 1 + 1.4 * math.exp(-(t - rise) * 2)
		end
	end
	if to == 0 then
		level, k = math.max(from, 1), if w.late then 0 else 1 - soft(part(t, 0, 0.3))
	end
	w.k, w.level = k, level
	if to == 0 and (w.late or t > 1.3) and w.high < 0.02 then
		return false
	end
	local day = daylight()
	if w.built ~= level or math.abs((w.builtDay or 0) - day) > 0.12 then
		w.day = day
		w:build(level)
	end
	local l = Look.level(level)
	local tier = w.tier
	local rising = to > from and t < rise and not w.late

	-- where he is and how he moves
	local v = root.AssemblyLinearVelocity
	local flat = V3(v.X, 0, v.Z)
	local speed = flat.Magnitude
	local at, mid, view = root.Position, w:mid(), w:view()
	w.facing = view
	local cam = Workspace.CurrentCamera
	local first = cam ~= nil and w:own() and (cam.CFrame.Position - at - V3(0, 1.5 * u, 0)).Magnitude < 1.6 * u -- he looks out of his own eyes
	local foot = at - V3(0, w.legs, 0)
	local floor = Ground.under(at, 0.5)
	local up = if floor.hit then foot.Y - floor.p.Y else 60
	local grounded = up < 0.7 * u
	w.still = Num.mix(w.still, 1 - part(speed, 2, 7), 1 - math.exp(-dt * 10))
	w.go = Num.mix(w.go, part(speed, 3, 15 * math.sqrt(u)), 1 - math.exp(-dt * 6))
	local look = root.CFrame.LookVector
	if w.look and dt > 0 then
		local turned = math.clamp(math.deg(w.look:Cross(look).Y) / dt, -260, 260)
		w.bank = Num.mix(w.bank, math.clamp(turned * 0.16, -26, 26) * w.go, 1 - math.exp(-dt * 5))
	end
	w.look = look
	local aloft = if l.hover and to == 3 and not rising then 1 else 0
	w.high += (aloft - w.high) * (1 - math.exp(-dt * (if aloft > 0 then 4.5 else 7)))
	w.calm = if grounded and speed < 2 then w.calm + dt else 0

	e:open(now)
	p.t = now
	-- the one time things
	if to > from and not w.done and t >= rise then
		w.done = true
		w.stones = nil
		if t - rise < 0.4 then
			Moment.burst(w.home, w.at + rise, mid, foot, to, view, u)
		end
	end
	for i = #w.notes, 1, -1 do
		local n = w.notes[i]
		if n.t <= now then
			table.remove(w.notes, i)
			local gather = n.t < w.at + w.rise and rising -- he who comes in the middle of it hears the rest of it
			if now - n.t < 0.4 or gather then
				local made = Ear.play(w.home, n.name, mid, n.loud * Wear.settings.sound, 1, if now - n.t < 0.1 then 0 else now - n.t)
				if n.t < w.at + w.rise then
					w.gather = made
				end
			end
		end
	end
	-- while he gathers, it flares up on the way: at the moments of Look.surge
	if rising then
		local surge = Look.level(to).surge
		local s = surge[w.surge + 1]
		if s and t >= s then
			w.surge += 1
			if t - s < 0.3 and tier >= 2 then
				shoot(w, "jet", foot + V3(0, 1.2 * u, 0) - view * (if w:own() and Scene.on() ~= nil then 4.6 else 1.8) * u, 2 + to)
				shoot(w, "kick", mid, 16 + 6 * to)
				if grounded then
					shoot(w, "ring", floor.p + floor.n * 0.1, 2, floor.n)
				end
				for _ = 1, to - 1 do
					strike(w, now, floor, view, 0)
				end
			end
		end
	end
	if not grounded then
		if w.air == 0 and v.Y > 20 and k > 0.4 and tier >= 2 then -- jumps off
			shoot(w, "ring", floor.p + floor.n * 0.1, 2, floor.n)
			shoot(w, "kick", foot, 14 + 6 * level)
			Ear.play(w.home, "jump", foot, (0.5 + 0.15 * level) * Wear.settings.sound)
		end
		w.air += dt
		w.fall = math.min(w.fall, v.Y)
	else
		if w.air > 0.14 and w.fall < -24 and k > 0.4 and tier >= 2 then
			local force = part(-w.fall, 24, 110) * (if level >= 2 then 1 else 0.5)
			Moment.land(w.home, now, foot, force, u)
			Ear.play(w.home, if force > 0.55 then "land2" else "land1", foot, (0.55 + 0.45 * force) * Wear.settings.sound)
			if force > 0.55 then
				for _ = 1, 1 + level do
					strike(w, now, floor, view, 0)
				end
			end
			if Wear.settings.shake and force > 0.25 then
				Lens.add({ { t = 0, life = 0.15, shake = 0.5 * force, at = foot, reach = 18 } }, now)
			end
		end
		w.air, w.fall = 0, 0
	end

	local crush = Look.level(to).fist
	if to > from and crush and not w.late and t >= crush and not w.fist and w.still > 0.5 then
		w.fist = true
		local hand = model:FindFirstChild("RightHand") or model:FindFirstChild("Right Arm")
		if hand and t - crush < 0.3 and tier >= 2 then
			Moment.fist(w.home, w.at + crush, hand, u)
		end
	end
	-- how much he moves, felt at once (w.go follows slowly, for the body): 1 = stands
	local calm = 1 - math.clamp(math.max(w.go, V3(v.X, 0, v.Z).Magnitude / (9 * u), if w.air > 0.05 then 1 else 0), 0, 1)
	-- he flares up
	local flare = 0
	if k > 0.7 and not rising and to > 0 and (w.late or t > rise + 0.9) then
		local beat, since
		flare, beat, since = flaring(w, now, level)
		if w.beat < 0 and since > 0.1 then
			flare = 0 -- came in the middle of one: not this time
		end
		if beat ~= w.beat and (w.beat >= 0 or since < 0.1 or since > 0.8) then
			if since >= 0 and since < 0.1 and tier >= 2 then
				w.flares = (w.flares or 0) + 1
				-- what he sheds while he runs or jumps flies towards the camera behind him and hides him: then only bolts and sparks
				for i = 1, math.floor((3 + 2 * level) * calm + 0.3) do
					local s = if i % 2 == 0 then 1 else -1
					local lean = 0.35 + 0.75 * math.random()
					local out = view:Cross(Vector3.yAxis) * s
					shoot(w, "tongue", mid + out * 0.9 * u + V3(0, (random() * 2.4 - 0.4) * u, 0) - view * 0.7 * u, 1, (out * lean + Vector3.yAxis).Unit)
				end
				if calm > 0.6 then -- a column of fire shoots up, a wave runs over the floor
					shoot(w, "jet", foot + V3(0, 1.4 * u, 0) - view * 0.9 * u, 1 + level)
					if grounded then
						shoot(w, "blaze", floor.p + floor.n * 0.1, 1, floor.n)
					end
				end
				shoot(w, "kick", mid, 12 + 8 * level)
				Ear.play(w.home, "flare", mid, (0.5 + 0.16 * level) * Wear.settings.sound)
				if tier == 3 and level >= 2 then
					for _ = 1, level do
						strike(w, now, floor, view, 0)
					end
				end
			end
			w.beat = beat
		end
	else
		w.beat = -1
	end
	-- lightning into the floor: on its own beat, faster and faster while he gathers
	if tier == 3 and (up < 7 * u and k > 0.35 and l.strike > 0 and not rising and (w.late or t > rise + 0.7) or rising and grounded and t > Look.level(to).storm and t < rise - 0.12) then
		if now > w.hit then
			local x = if rising then part(t, Look.level(to).storm, rise) else 0
			w.hit = now + (if rising then Num.mix(0.5, 0.1, x) else l.strike * (0.5 + math.random()))
			strike(w, now, floor, view, if rising then 0 else 0.5 + 0.12 * level)
		end
	end
	local film = w:own() and Scene.on() ~= nil and rising
	-- the fire: small ones on every limb, the big ones round the body
	local own = if w:own() then (0.55 + 0.45 * calm) * (if w.air > 0.05 then 0.5 else 1) else 1 -- his own view stays free while he runs and jumps
	-- rising it hangs below him, falling it goes along: otherwise a pillar of fire stands in the air above him
	local tail = if w.air > 0.05 then 0.62 + 0.26 * math.clamp(-v.Y / 40, -1, 1) else 1
	for name, s in w.limbs do
		local b = s.on
		if not b.Parent then
			w.limbs[name] = nil
			w.built = nil -- a new arm or leg (the avatar has just been changed): it gets its fire in the next picture
			continue
		end
		local rate = if tier >= 2 and not (first and (name == "Head" or string.find(name, "Torso"))) then 6 * math.min(k, 1.2) * Easel.detail * (if film then 0.6 elseif w.air > 0.05 and w:own() then 0.5 else 1) * (if tier == 3 then 1 else 0.6) * (1 + 0.8 * flare * calm) else 0
		flow(s, rate, tail)
		if rate > 0 then
			place(s, b.CFrame * V3(b.Size.X * 0.9 * random(), b.Size.Y * 0.85 * random(), b.Size.Z * 0.5 * random()) + V3(0, s.lift * u, 0))
		end
	end
	local side = Vector3.yAxis:Cross(view)
	local lens = if cam then mid - cam.CFrame.Position else -view
	local away = if film and lens.Magnitude > 1 then lens.Unit * 3.4 * u else V3() -- seen from below, a flame in front of his feet would cover his chest: in the film the big fire stands further back
	for name, s in w.rows do
		local row = Look.rows[name]
		local rate = row.rate[level] * k * Easel.detail * own * (1 + (if row.wild then row.wild * flare * (if name == "embers" then 1 else calm) else 0))
		if name == "smoke" then
			rate *= 1 - 0.6 * w.go -- he would run into his own smoke
		end
		if film and name == "heart" then
			rate *= 0.4 -- in the film he stands dark in front of his fire, not inside it
		end
		if row.calm then
			rate *= calm
		end
		if row.tier > tier or row.needs and not Parts.Pictures.own(row.needs) or first and name ~= "embers" or row.when == "floor" and (not grounded or w.calm < 0.4 or rising) then
			rate = 0
		end
		local q, on = row.at(random, now)
		flow(s, rate * (on or 1), tail)
		if rate > 0 then
			q *= u
			if row.when == "floor" then
				place(s, floor.p + V3(q.X, q.Y, q.Z), floor.n)
			else
				place(s, mid + side * q.X + V3(0, q.Y - 0.4 * u, 0) + view * q.Z + (if row.back then away else V3()))
			end
		end
	end

	-- drawn light. In a close picture the big lights step back, otherwise the face drowns in white; in the film the light comes from behind: he is the dark shape in front of it
	local close = if cam then part((cam.CFrame.Position - mid).Magnitude, 2.5 * u, 9 * u) else 1
	local pulse = 0.93 + 0.07 * math.sin(now * 23) * math.sin(now * 7.1)
	local glow = l.glow * math.min(k, 1.15) * (1 + 0.45 * flare)
	if not first then
		local eye = if cam then cam.CFrame.Position - mid else view
		local face = CFrame.lookAt(mid - view * 2.4 * u, mid - view * 2.4 * u + (if eye.Magnitude > 0.1 then eye.Unit else view)) * A(R(90), 0, 0)
		e:flat("glow_soft", face, 13 * u * pulse, Look.color.deep, 1 - 0.2 * glow * (0.4 + 0.6 * close), { glow = 1, z = -4 })
		e:flat("glow_soft", face, 6.6 * u * pulse, C(120, 180, 255), 1 - 0.13 * glow * close, { glow = 1, z = -3 })
	end
	if floor.hit and tier >= 2 then
		p:floorlight(floor, (6.4 + level * 0.5) * u, C(88, 110, 255), l.floor * math.min(k, 1.3) * math.clamp(1 - up / (9 * u), 0, 1))
	end
	if tier == 3 then
		e:lamp(mid + V3(0, 1.4 * u, 0) + view * 6.5 * u, C(170, 192, 255), 0.55 * math.min(glow, 1) * pulse * (0.35 + 0.65 * close) * (if film then 0.35 else 1), 18 * u)
		e:lamp(mid - view * 3 * u, C(110, 120, 255), (if film then 0.55 else 1.35) * math.min(glow, 0.85) * pulse, 24 * u)
		local head = model:FindFirstChild("Head")
		local doll = Doll.get(model)
		local burn = l.eyes * math.min(k, 1) * (if rising then Num.keys(t, Look.level(to).eye) * (if from == 0 then part(t, 0.9, 1.3) else 1) else 1 + 0.6 * math.exp(-math.max(0, t - rise) * 1.5))
		if head and not first then
			Aura.eyes(p, head, burn, view, nil, if doll then nil else V3(head.Size.X * 0.17, head.Size.Y * 0.1, -head.Size.Z / 2 - 0.05))
		end
		if doll then
			if math.abs(burn - w.burnt) > 0.03 or burn == 0 and w.burnt ~= 0 then
				w.burnt = burn
				Doll.power(model, burn, Look.color.blue)
			end
			Doll.wind(model, if k > 0.1 then V3(20 * math.sin(now * 5), 70 + 20 * math.sin(now * 9), 0) - flat * 5 else nil)
		end
		Aura.crackle(p, mid, 3 * u, math.min(k, 1.3) * (0.15 + 0.85 * close) * (if rising then 1.2 else 1 + 0.8 * flare), view, { n = l.bolts, wide = u * (1.2 + 0.7 * flare) })
		strikes(w, now, mid, close)
		if level >= 2 then
			if close > 0.3 then
				crawl(w, now, view, if level >= 3 then 2 else 1)
			end
			ribbons(w, now, soft(part(speed, 8, 15)) * math.min(k, 1))
		end
		if grounded and speed > 6 and w.high < 0.3 and k > 0.4 then
			steps(w, floor, now)
		end
		local heavy = Look.level(to)
		if l.stones or rising and heavy.lift then
			stones(w, dt, now, grounded and w.calm > (if rising then 0.2 else 0.9) and (if rising then t > heavy.lift or l.stones ~= nil else k > 0.12 and (t > rise + 1.6 or w.late)), floor, if rising then heavy.stones or 5 else l.stones or 5, if rising then part(t, heavy.pull[1], rise) else 0)
		end
		if rising and heavy.palm then -- the first flame of all burns in his hand
			local a, b = heavy.palm[1], heavy.palm[2]
			local hand = model:FindFirstChild("RightHand") or model:FindFirstChild("Right Arm")
			if hand and t > a and t < b then
				local beat = math.floor(now * 15)
				local on = hand.CFrame * V3(0, -hand.Size.Y * 0.5, 0) + V3(0, 0.55 * u, 0)
				if beat ~= w.lit then
					w.lit = beat
					shoot(w, if t < a + 0.18 then "kick" else "palm", on, if t < a + 0.18 then 5 else 1)
				end
				local live = part(t, a, a + 0.15) * (0.85 + 0.15 * math.sin(now * 37))
				e:lamp(on + view * 0.8 * u, Look.color.hot, 0.8 * live, 9 * u)
				e:flat("glow_soft", CFrame.lookAt(on, on + view) * A(R(90), 0, 0), 2.4 * u * live, Look.color.blue, 1 - 0.3 * live, { glow = 1, z = -0.6 })
			end
		end
	elseif w.stones then
		stones(w, dt, now, false, floor, 0, 0)
	end
	if rising then -- light and dust are pulled in from all sides
		local pull = Look.level(to).pull
		local x = part(t, pull[1], pull[2])
		p:stream("pull", (44 + 26 * to) * soft(x * 3) * (1 - soft(part(t, rise - 0.3, rise - 0.12))), CF(mid - V3(0, 0.6 * u, 0)), V3(1, 0.8, 1) * (9 + 1.5 * to) * u, function()
			return { Texture = "spark_streak", Color = Pen.cs({ 0, Look.color.violet }, { 0.5, Look.color.hot }, { 1, WHITE }), Size = Pen.ns({ 0, 0 }, { 0.3, 0.5 * u, 0.2 }, { 1, 0.12 }), Transparency = Pen.ns({ 0, 1 }, { 0.3, 0.1 }, { 1, 0.1 }), Lifetime = NumberRange.new(0.32, 0.42), Speed = NumberRange.new(9 * u, 13 * u), Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, SpreadAngle = Vector2.zero, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = Pen.ns({ 0, 1.6 }, { 1, 2 }), Drag = -0.8, LightEmission = 1, Brightness = 2.2 }
		end)
		e:flat("glow_soft", CFrame.lookAt(mid, mid + view) * A(R(90), 0, 0), (3 + 5 * x) * (1 - soft(part(t, rise - 0.16, rise - 0.04))) * u, Look.color.hot, 1 - 0.3 * x * x * close, { glow = 1, z = -1 })
	end
	-- what one hears of it all the time: loud when it breaks loose, then it steps back; running, falling and flaring bring it up again
	local want: { [string]: { number } } = {}
	local loud = Wear.settings.sound * (if w:own() then 1 else 0.7)
	if loud > 0 and tier >= 2 and to + from > 0 then
		local fresh = if w.late or rising then 0 else math.exp(-math.max(0, t - rise - 0.5) * 0.6)
		local busy = math.max(w.go, if w.air > 0.05 then 0.8 else 0)
		local under = if to > from and not w.late and t >= rise and t < rise + 0.45 then 0.25 else 1 -- the blast stands alone
		if k > 0.1 then
			want["core" .. level] = { loud * under * math.min(k, 1) * (0.62 + 0.4 * fresh + 0.25 * busy + 0.45 * flare), 1 + 0.07 * busy + 0.05 * flare }
		end
		if busy > 0.05 then
			want.air = { loud * under * busy * math.min(k, 1) * (0.55 + 0.15 * level), 0.86 + 0.2 * busy + 0.1 * math.clamp(-v.Y / 60, -1, 1) }
		end
		if w.high > 0.05 then
			want.void = { loud * w.high * 0.85, 1 }
		end
	end
	Ear.loops(w.hums, root, want, dt, if rising then 24 else 3)
	if w.go > 0.5 and not w.runs and grounded and k > 0.5 and now - w.ran > 1.2 then
		w.ran = now
		Ear.play(w.home, "go", mid, (0.45 + 0.15 * level) * loud)
	end
	w.runs = w.go > (if w.runs then 0.25 else 0.5)
	e:close()
	return true
end

-- After the animations: the body takes part
function Wear.act(w: any, now: number)
	if not Wear.settings.stance or w.hum.Health <= 0 or w.hum.Sit or w.root.Anchored and w:own() then
		return
	end
	local t = now - w.at
	if w.high > 0.02 then
		Stance.play(w.model, Stance.hover(now, math.min(1, w.high * 1.4), (w.high * 1.7), w.go, w.bank, w.u))
	elseif (w.to == 1 or w.to == 2) and (w.late or t > w.rise + 1) and w.calm > 0.7 then
		Stance.play(w.model, Stance.proud(now, soft(part(w.calm, 0.7, 1.3)) * (if w.to == 1 then 0.75 else 1)))
	end
	if w.to > w.from and not w.late and t < Look.level(w.to).over and w.air < 0.2 then
		local pose = Stance.rise(t, w.to, w.still, now - w.born)
		if pose.weight > 0.01 then
			Stance.play(w.model, pose)
		end
	end
end
function Wear.close(w: any)
	if w:own() then
		Scene.stop(true)
	end
	for _, s in w.seats do
		s.m.Enabled = false
		local a = s.a
		task.delay(2.7, function() -- the last flames burn out first
			a:Destroy()
		end)
	end
	Ear.stop(w.hums)
	Ear.hush(w.gather)
	if w.burnt ~= 0 and Doll.get(w.model) then
		Doll.power(w.model, 0, Look.color.blue)
		Doll.wind(w.model, nil)
	end
	w.folder:Destroy()
end
return Wear
