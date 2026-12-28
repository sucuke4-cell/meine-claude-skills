-- Wear: one burning body on this screen. draw() runs once per picture, act() after the animations. The state comes from Judge (one attribute), the rows from Look.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local Parts = require(script.Parent.Parts)
local Judge = require(script.Parent.Judge)
local Look = require(script.Parent.Look)
local Moment = require(script.Parent.Moment)
local Stance = require(script.Parent.Stance)
local Easel, Pen, Num, Ground, Aura, Doll, Lens, Voice, Sounds = Parts.Easel, Parts.Pen, Parts.Num, Parts.Ground, Parts.Aura, Parts.Doll, Parts.Lens, Parts.Voice, Parts.Sounds
local V3, CF, A, C, R = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local WHITE = Color3.new(1, 1, 1)
local part, soft = Num.part, Num.soft
local Wear = {}
Wear.__index = Wear
Wear.settings = { shake = true, sound = 0.8, stance = true, day = nil :: number? } -- day: 0 night, 1 day, nil = the clock of the game decides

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
		limbs = {}, rows = {}, shots = {}, feet = {}, hands = {}, seats = {}, hums = {}, notes = {}, born = Workspace:GetServerTimeNow(),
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
	local function note(t: number, name: string, loud: number, speed: number, life: number?)
		table.insert(w.notes, { t = at + t, name = name, loud = loud, speed = speed, life = life })
	end
	if to > from then
		note(0, "charge", 0.5 + 0.12 * L, 1.35 - 0.16 * L)
		note(0, "rumble_loop", 0.3 + 0.2 * L, 0.85, r)
		note(r * 0.35, "whirl_loop", 0.5, 1.1, r * 0.6)
		note(r, "star_burst", 0.55 + 0.32 * L, 0.98 - 0.12 * L)
		note(r + 0.01, "wave", 0.45 + 0.25 * L, 1.05 - 0.08 * L)
		if L >= 2 then
			note(r, "quake", 0.4 * L, 0.8)
			note(r + 0.05, "stone_break", 0.3 * L, 0.85)
			note(r + 0.8, "stone_hit", 0.35, 1.2)
		end
		if L >= 3 then
			note(r + 0.35, "harp3", 0.5, 0.8)
			note(r + 0.7, "harp5", 0.45, 0.9)
		end
		if Wear.settings.shake then
			local mid = w.root.Position
			local wishes: { any } = {}
			if w:own() then
				table.insert(wishes, { t = 0.3, life = r - 0.45, wide = -5 - 1.5 * L })
				table.insert(wishes, { t = r + 0.3, life = 0.15, wide = 4 + 2 * L })
				for i = 1, math.floor(r / 0.16) do
					table.insert(wishes, { t = i * 0.16, life = 0.16, shake = 0.05 + 0.13 * i * 0.16 / r })
				end
			end
			table.insert(wishes, { t = r, life = 0.3, shake = 0.24 + 0.22 * L, at = mid, reach = 16 + 14 * L })
			Lens.add(wishes, at)
		end
	elseif to == 0 then
		note(0, "fire_break", 0.35, 1.1)
		note(0.24, "light_break", 0.4, 0.75)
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
		if not w.shots[name] then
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
		local size = (0.16 + 0.3 * c * c) * w.u
		if wish then
			p.wait -= dt
			if p.wait < 0 then
				p.v = 0
				p.y += ((0.5 + 3 * b) * w.u - p.y) * (1 - math.exp(-dt * (1.4 + a)))
			end
		else
			p.v += 70 * dt
			p.y = math.max(p.y - p.v * dt, -0.5)
		end
		if p.y > -0.45 then
			alive = true
			local way = Num.ring(i, #s.list, s.seed, 0.7) + s.turn * (0.1 + 0.12 * a)
			local far = (2.3 + 1.9 * c) * w.u
			local pos = s.spot.p + Num.dir(way) * far + V3(0, p.y + (if wish then 0.16 * math.sin(t * (1.1 + a) + i) else 0), 0)
			if shake > 0 then
				pos += V3(math.sin(t * 71 + i), math.sin(t * 63 + i * 2), math.sin(t * 57 + i * 3)) * 0.05 * shake
			end
			w.easel:shape("rock" .. (1 + i % 3), CF(pos) * A(a * 6 + t * (0.3 + 0.5 * b), c * 6 + t * 0.35, b * 6), size, s.spot.color:Lerp(if a > 0.5 then WHITE else Color3.new(), 0.22 * b), s.spot.mat, 0)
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
-- Sounds that stay with him
local function hum(w: any, name: string, loud: number, speed: number)
	local h = w.hums[name]
	if not h then
		h = { loud = 0 }
		w.hums[name] = h
		local row = Sounds.list[name]
		if Sounds.id ~= "" and row then
			local s = Instance.new("Sound")
			s.Name, s.SoundId, s.Volume, s.PlaybackSpeed, s.PlaybackRegionsEnabled = "AuraHum", Sounds.id, 0, speed, true
			s.PlaybackRegion, s.LoopRegion, s.Looped = NumberRange.new(row[1], row[1] + row[2]), NumberRange.new(row[1], row[1] + row[2]), true
			s.RollOffMode, s.RollOffMinDistance, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 12, 90
			s.Parent = w.root
			s:Play()
			h.sound, h.full = s, row[3] * 2.2
		end
	end
	h.loud, h.speed = loud, speed
	if h.sound then
		h.sound.Volume = math.min(3, h.full * loud * Voice.volume)
	end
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
			local x = part(t, 0, rise)
			k = Num.mix(if from > 0 then 1 else 0.12, if from > 0 then 1.25 else 0.62, soft(x))
			k *= 1 - 0.8 * soft(part(t, rise - 0.15, rise - 0.03)) -- one short breath in before it breaks loose
		else
			k = 1 + 0.8 * math.exp(-(t - rise) * 3.2)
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
			if now - n.t < 0.4 then
				Voice.play(w.home, n.name, mid, n.loud * Wear.settings.sound, n.speed, n.life)
			end
		end
	end
	if not grounded then
		if w.air == 0 and v.Y > 20 and k > 0.4 and tier >= 2 then -- jumps off
			shoot(w, "ring", floor.p + floor.n * 0.1, 2, floor.n)
			shoot(w, "kick", foot, 14)
		end
		w.air += dt
		w.fall = math.min(w.fall, v.Y)
	else
		if w.air > 0.14 and w.fall < -24 and k > 0.4 and tier >= 2 then
			local force = part(-w.fall, 24, 110) * (if level >= 2 then 1 else 0.5)
			Moment.land(w.home, now, foot, force, u)
			Voice.play(w.home, "giant_step", foot, (0.25 + 0.7 * force) * Wear.settings.sound, 1.15 - 0.3 * force)
			Voice.play(w.home, "wind_hit", foot, 0.5 * Wear.settings.sound, 1.1)
			if Wear.settings.shake and force > 0.25 then
				Lens.add({ { t = 0, life = 0.15, shake = 0.5 * force, at = foot, reach = 18 } }, now)
			end
		end
		w.air, w.fall = 0, 0
	end

	-- the fire: small ones on every limb, the big ones round the body
	local own = if w:own() then 1 - 0.3 * w.go else 1 -- his own view stays free while he runs
	-- rising it hangs below him, falling it goes along: otherwise a pillar of fire stands in the air above him
	local tail = if w.air > 0.05 then 0.62 + 0.26 * math.clamp(-v.Y / 40, -1, 1) else 1
	for name, s in w.limbs do
		local b = s.on
		if not b.Parent then
			w.limbs[name] = nil
			w.built = nil -- a new arm or leg (the avatar has just been changed): it gets its fire in the next picture
			continue
		end
		local rate = if tier >= 2 and not (first and (name == "Head" or string.find(name, "Torso"))) then 6 * k * Easel.detail * (if tier == 3 then 1 else 0.6) else 0
		flow(s, rate, tail)
		if rate > 0 then
			place(s, b.CFrame * V3(b.Size.X * 0.9 * random(), b.Size.Y * 0.85 * random(), b.Size.Z * 0.5 * random()) + V3(0, s.lift * u, 0))
		end
	end
	local side = Vector3.yAxis:Cross(view)
	for name, s in w.rows do
		local row = Look.rows[name]
		local rate = row.rate[level] * k * Easel.detail * own
		if name == "smoke" then
			rate *= 1 - 0.6 * w.go -- he would run into his own smoke
		end
		if row.tier > tier or first and name ~= "embers" or row.when == "floor" and (not grounded or w.calm < 0.4 or rising) then
			rate = 0
		end
		flow(s, rate, tail)
		if rate > 0 then
			local q = row.at(random) * u
			if row.when == "floor" then
				place(s, floor.p + V3(q.X, q.Y, q.Z), floor.n)
			else
				place(s, mid + side * q.X + V3(0, q.Y - 0.4 * u, 0) + view * q.Z)
			end
		end
	end

	-- drawn light
	local pulse = 0.93 + 0.07 * math.sin(now * 23) * math.sin(now * 7.1)
	local glow = l.glow * math.min(k, 1.15)
	if not first then
		local eye = if cam then cam.CFrame.Position - mid else view
		local face = CFrame.lookAt(mid - view * 2.4 * u, mid - view * 2.4 * u + (if eye.Magnitude > 0.1 then eye.Unit else view)) * A(R(90), 0, 0)
		e:flat("glow_soft", face, 13 * u * pulse, Look.color.deep, 1 - 0.2 * glow, { glow = 1, z = -4 })
		e:flat("glow_soft", face, 6.6 * u * pulse, C(120, 180, 255), 1 - 0.13 * glow, { glow = 1, z = -3 })
	end
	if floor.hit and tier >= 2 then
		p:floorlight(floor, (6.4 + level * 0.5) * u, C(88, 110, 255), l.floor * math.min(k, 1.3) * math.clamp(1 - up / (9 * u), 0, 1))
	end
	if tier == 3 then
		e:lamp(mid + V3(0, 1.4 * u, 0) + view * 6.5 * u, C(170, 192, 255), 0.55 * glow * pulse, 18 * u)
		e:lamp(mid - view * 3 * u, C(110, 120, 255), 1.5 * glow * pulse, 24 * u)
		local head = model:FindFirstChild("Head")
		local doll = Doll.get(model)
		local burn = l.eyes * math.min(k, 1) * (if rising and from == 0 then soft(part(t, rise * 0.4, rise)) else 1)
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
		Aura.crackle(p, mid, 3 * u, math.min(k, 1.3) * (if rising then 0.5 + 0.7 * t / rise else 1), view, { n = l.bolts, wide = u })
		if level >= 2 then
			crawl(w, now, view, if level >= 3 then 2 else 1)
			ribbons(w, now, soft(part(speed, 8, 15)) * math.min(k, 1))
		end
		if grounded and speed > 6 and w.high < 0.3 and k > 0.4 then
			steps(w, floor, now)
		end
		if l.stones or rising then
			stones(w, dt, now, grounded and w.calm > (if rising then 0.2 else 0.9) and k > 0.12 and (not w.done or t > rise + 1.6 or w.late), floor, l.stones or 5, if rising then part(t, 0, rise) else 0)
		end
	elseif w.stones then
		stones(w, dt, now, false, floor, 0, 0)
	end
	if l.galaxy and tier >= 2 and not first then
		local up2 = mid + V3(0, 2.9 * u, 0) - view * 7 * u
		local open = if w.late then k else soft(part(t, rise + 0.1, rise + 1.2)) * math.min(k, 1)
		if to == 3 or from == 3 then
			Aura.galaxy(p, CFrame.lookAt(up2, up2 + view) * A(R(90), 0, 0) * A(R(-22), 0, R(16)), 24 * u, -now * 0.35 % (2 * math.pi), (if to == 3 then open else k) * (1 - 0.8 * w.go))
		end
	end
	if rising then -- light and dust are pulled in from all sides
		local x = part(t, 0, rise)
		p:stream("pull", (34 + 20 * to) * soft(x * 3) * (1 - soft(part(t, rise - 0.3, rise - 0.12))), CF(mid - V3(0, 0.6 * u, 0)), V3(1, 0.8, 1) * (9 + 1.5 * to) * u, function()
			return { Texture = "spark_streak", Color = Pen.cs({ 0, Look.color.violet }, { 0.5, Look.color.hot }, { 1, WHITE }), Size = Pen.ns({ 0, 0 }, { 0.3, 0.5 * u, 0.2 }, { 1, 0.12 }), Transparency = Pen.ns({ 0, 1 }, { 0.3, 0.1 }, { 1, 0.1 }), Lifetime = NumberRange.new(0.32, 0.42), Speed = NumberRange.new(9 * u, 13 * u), Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, SpreadAngle = Vector2.zero, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = Pen.ns({ 0, 1.6 }, { 1, 2 }), Drag = -0.8, LightEmission = 1, Brightness = 2.2 }
		end)
		e:flat("glow_soft", CFrame.lookAt(mid, mid + view) * A(R(90), 0, 0), (3 + 5 * x - 6 * soft(part(t, rise - 0.15, rise))) * u, Look.color.hot, 1 - 0.3 * x * x, { glow = 1, z = -1 })
	end
	if Wear.settings.sound > 0 then
		hum(w, "fire_loop", (0.42 + 0.16 * level) * math.min(k, 1.2) * Wear.settings.sound, 0.72)
		if level >= 3 then
			hum(w, "whirl_loop", 0.36 * w.high * Wear.settings.sound, 0.8)
		end
	end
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
	elseif w.to == 2 and (w.late or t > w.rise + 1) and w.calm > 0.7 then
		Stance.play(w.model, Stance.proud(now, soft(part(w.calm, 0.7, 1.3))))
	end
	if w.to > w.from and not w.late and t < w.rise + 1.5 and w.air < 0.2 then
		local pose = Stance.rise(t, w.rise, w.still)
		if pose.weight > 0.01 then
			Stance.play(w.model, pose)
		end
	end
end
function Wear.close(w: any)
	for _, s in w.seats do
		s.m.Enabled = false
		local a = s.a
		task.delay(2.7, function() -- the last flames burn out first
			a:Destroy()
		end)
	end
	for _, h in w.hums do
		if h.sound then
			h.sound:Destroy()
		end
	end
	if w.burnt ~= 0 and Doll.get(w.model) then
		Doll.power(w.model, 0, Look.color.blue)
		Doll.wind(w.model, nil)
	end
	w.folder:Destroy()
end
return Wear
