--!nonstrict
-- Moonmoth: wing beat and effects of the moth sword. Client only, it shows things. The server decides about hits and damage.
--   local moth = Moonmoth.attach(model, { fx = ReplicatedStorage.MoonmothFX, sounds = { slash = "rbxassetid://..." } })
--   moth:equip()            wings unfold            moth:charge(true / false)     gather moonlight, or let it go again
--   moth:slash()            trace of the blade      moth:wave(cframe, studs)      the wing of light flies away and turns into small moths
--   moth:hit(position)      small burst             Moonmoth.GRIP                  turn of the sword in the hand, so that no wing goes through the arm
--               moth:destroy()
-- Without `fx` (the three small meshes of MoonmothFX.glb) everything else still works.
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local LivingRig = require(script.Parent.LivingRig)
local Moonmoth = {}
Moonmoth.__index = Moonmoth

local D, TAU, HZ = math.pi / 180, 2 * math.pi, 120
local BLADE, X, Y = Vector3.new(0, 0, -1), Vector3.xAxis, Vector3.yAxis
local MINT, GOLD, ICE = Color3.fromRGB(150, 255, 220), Color3.fromRGB(255, 220, 145), Color3.fromRGB(205, 248, 255)
local SPARK = "rbxasset://textures/particles/sparkles_main.dds" -- part of Roblox itself, no upload
local CHARGE, WAVE = 1.0, 1.5 -- seconds until full, seconds of the flying wave
local V = Vector3.new
Moonmoth.GRIP = CFrame.Angles(0, 0, math.pi / 2) -- wings to the left and right of the hand

local DATA = {
	ref = { ForeUF3 = V(0.2600, 1.3200, -1.8600), ForeUB3 = V(-0.2600, 1.3200, -1.8600), ForeLF3 = V(0.2600, -1.3200, -1.8600) },
	tips = {
		ForeUF3 = V(0.4057, 1.8301, -2.0867), ForeUB3 = V(-0.4057, 1.8301, -2.0867),
		ForeLF3 = V(0.4057, -1.8301, -2.0867), ForeLB3 = V(-0.4057, -1.8301, -2.0867),
		AntUF3 = V(0.0903, 0.4313, -3.1526), AntUB3 = V(-0.0903, 0.4313, -3.1526),
		AntLF3 = V(0.0903, -0.4313, -3.1526), AntLB3 = V(-0.0903, -0.4313, -3.1526),
		TailUF5 = V(0.0872, 1.3986, 1.1386), TailUB5 = V(-0.0872, 1.3986, 1.1386),
		TailLF5 = V(0.0872, -1.3986, 1.1386), TailLB5 = V(-0.0872, -1.3986, 1.1386),
	},
}
Moonmoth.DATA = DATA
-- u: up or down wing, f: front or back wing, span: direction of the wing at rest
local SIDES = {
	{ k = "UF", u = 1, f = 1, span = V(.1453, .9270, -.3457) }, { k = "UB", u = 1, f = -1, span = V(-.1453, .9270, -.3457) },
	{ k = "LF", u = -1, f = 1, span = V(.1453, -.9270, -.3457) }, { k = "LB", u = -1, f = -1, span = V(-.1453, -.9270, -.3457) },
}
for _, d in SIDES do
	d.s, d.side, d.tail = d.u * d.f, V(d.f, 0, 0), {}
	for i = 1, 5 do d.tail[i] = `Tail{d.k}{i}` end
end

local function sat(x: number) return math.clamp(x, 0, 1) end
local function smooth(a: number, b: number, x: number)
	x = sat((x - a) / (b - a))
	return x * x * (3 - 2 * x)
end
local function near(a: number, b: number, k: number, dt: number) return a + (b - a) * (1 - math.exp(-k * dt)) end
local rot = CFrame.fromAxisAngle

-- one wing beat, p = 0..1. Push in the first half; measured on luna moths (Actias luna; Sikandar, Aiello, Sponberg 2024)
function Moonmoth.stroke(p: number)
	p %= 1
	local u = if p < .52 then p / .52 * .5 else .5 + (p - .52) / .48 * .5
	return { open = -math.cos(TAU * u), speed = math.sin(TAU * u), pitch = (14 + 11.5 * math.cos(TAU * (p - .86))) * D, rise = math.sin(TAU * (p - .08)) }
end

---------------------------------------------------------------------------------------------- wings, antennae, tails
local function wings(self, dt: number, c)
	local r = self.rig
	if not self.last then 
		self.last, self.vel, self.acc = c.flap, 0, 0
		r.x = { hind = { c.flap * .85, 0 }, a = { c.ant, 0 }, b2 = { 0, 0 }, b3 = { 0, 0 }, h2 = { 0, 0 }, tw = { 0, 0 }, a2 = { 0, 0 } }
	end
	local v = (c.flap - self.last) / dt
	local acc = (v - self.vel) / dt
	self.last, self.vel = c.flap, v
	self.acc += (acc - self.acc) * math.min(1, dt * 60)
	acc = self.acc
	local hind = math.min(r:spring("hind", c.flap * .85, 4.2, .75, 0, dt), c.flap + .10)
	local b2 = r:spring("b2", 0, 3.6, .5, -.22 * acc - 11 * v, dt)
	local b3 = r:spring("b3", 0, 3.0, .45, -.28 * acc - 13 * v, dt)
	local h2 = r:spring("h2", 0, 3.0, .5, -.2 * acc - 10 * v, dt)
	local tw = r:spring("tw", math.clamp(v * .045, -.34, .34) * (c.thrust or 1), 5, .7, 0, dt)
	local ant = r:spring("a", c.ant, 2.6, .42, -1.2 * v, dt)
	local an2 = r:spring("a2", c.ant * .5, 2.0, .35, -2.4 * v, dt)
	for _, d in SIDES do
		local function flap(a) return rot(BLADE, a * d.s) end
		local function twist(a) return rot(d.span, -a * d.s) end
		local function out(a, l) return rot(X, a * d.u) * rot(Y, -l * d.f) end
		local k = d.k
		r:turn(`Fore{k}1`, flap(c.flap) * twist(tw)); r:turn(`Fore{k}2`, flap(b2 * .8) * twist(tw * .5)); r:turn(`Fore{k}3`, flap(b3) * twist(tw * .6))
		r:turn(`Hind{k}1`, flap(hind) * twist(tw * .5)); r:turn(`Hind{k}2`, flap(h2 * .9))
		r:turn(`Ant{k}1`, out(ant, .10 + ant * .25)); r:turn(`Ant{k}2`, out(an2 * .6, an2 * .1)); r:turn(`Ant{k}3`, out(an2 * .7, an2 * .1))
	end
	r:solve()
	for _, d in SIDES do r:chain(d.tail, d, c.wind or Vector3.zero, dt) end
end
Moonmoth.wings = wings

---------------------------------------------------------------------------------------------- building
local function attachment(self, name: string)
	local a = Instance.new("Attachment")
	a.Name = name
	a.Parent = self.base
	self.made[#self.made + 1] = a
	return a
end
local function flakes(at: Attachment, rate: number, size: number)
	local e = Instance.new("ParticleEmitter")
	e.Texture = SPARK
	e.Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, ICE), ColorSequenceKeypoint.new(.35, MINT), ColorSequenceKeypoint.new(1, GOLD) })
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(.12, size, size * .4), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, .15), NumberSequenceKeypoint.new(.7, .35), NumberSequenceKeypoint.new(1, 1) })
	e.LightEmission, e.LightInfluence = .9, 0
	e.Lifetime, e.Speed = NumberRange.new(.9, 2.0), NumberRange.new(.2, 1.4)
	e.Drag, e.Acceleration, e.SpreadAngle = 1.6, V(0, -.5, 0), Vector2.new(180, 180)
	e.RotSpeed, e.Rotation = NumberRange.new(-160, 160), NumberRange.new(0, 360)
	e.Rate, e.Enabled = rate, false
	e.Parent = at
	return e
end
local function trail(a0: Attachment, a1: Attachment, life: number, color: Color3, clear: number)
	local t = Instance.new("Trail")
	t.Attachment0, t.Attachment1 = a0, a1
	t.Lifetime, t.MinLength, t.FaceCamera = life, .05, false
	t.Color = ColorSequence.new(Color3.new(1, 1, 1), color)
	t.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, clear), NumberSequenceKeypoint.new(1, 1) })
	t.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0) })
	t.LightEmission, t.LightInfluence, t.Enabled = .9, 0, false
	t.Parent = a0
	return t
end

function Moonmoth.attach(model: Instance, opt)
	opt = opt or {}
	local rig = LivingRig.new(model, DATA)
	local self = setmetatable({ rig = rig, base = rig.base, fx = opt.fx, ids = opt.sounds or {}, made = {}, flying = {}, sounds = {}, t = 0, rest = 0, phi = 0, amp = 0, mid = 4, psi = 0, power = 0, open = 0, mode = "rest", at = 0, beats = 0, glow = {} }, Moonmoth)
	local weak = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled -- a phone: half of the flakes
	self.few = if opt.few ~= nil then opt.few elseif weak then .5 else 1
	for _, d in model:GetDescendants() do
		if d:IsA("SurfaceAppearance") then table.insert(self.glow, d) end
	end
	local k = rig.k
	self.wing = {}
	for _, d in SIDES do
		local a, b, m = attachment(self, "Tip" .. d.k), attachment(self, "Edge" .. d.k), attachment(self, "Dust" .. d.k)
		self.wing[d.k] = { a = a, b = b, m = m, line = trail(a, b, .34, MINT, .45), dust = flakes(m, 0, .11 * k) }
	end
	local c = attachment(self, "Core")
	c.CFrame = self:place(0, 0, -3.7)
	self.core = c
	self.way = {} -- the places of the blade tip during a cut
	self.gather = flakes(c, 0, .16 * k)
	self.gather.Lifetime, self.gather.Speed = NumberRange.new(.45, .62), NumberRange.new(-4.5 * k, -2.5 * k) -- they run inwards
	self.gather.Shape, self.gather.ShapeStyle = Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShapeStyle.Surface
	self.spray = flakes(c, 0, .15 * k)
	local l = Instance.new("PointLight")
	l.Color, l.Brightness, l.Range, l.Shadows, l.Parent = MINT, .6, 9 * k, false, c
	self.light = l
	self:light_(0)
	self.loop = RunService.PreSimulation:Connect(function(dt) self:update(dt) end)
	return self
end
function Moonmoth:place(x: number, y: number, z: number): CFrame return self.rig.frame + (self.rig.frame.Rotation * V(x, y, z) * self.rig.k) end

---------------------------------------------------------------------------------------------- sound, light, meshes
function Moonmoth:sound(name: string, speed: number?, volume: number?)
	local id = self.ids[name]
	if not id or id == "" then return end
	local s = self.sounds[name]
	if not s then
		s = Instance.new("Sound")
		s.Name, s.SoundId, s.RollOffMaxDistance, s.Parent = name, id, 90, self.core
		self.sounds[name] = s
	end
	s.PlaybackSpeed, s.Volume = speed or 1, volume or .6
	s:Play()
	return s
end
function Moonmoth:light_(p: number)
	self.light.Brightness = .6 + 2.6 * p
	for _, s in self.glow do s.EmissiveStrength = .85 + 1.6 * p end
end
-- a mesh out of MoonmothFX, `size` = how many times bigger than in the file
function Moonmoth:mesh(name: string, at: CFrame, size: number)
	local from = self.fx and self.fx:FindFirstChild(name, true)
	if not from then return nil end
	local m = from:Clone()
	m.Anchored, m.CanCollide, m.CanQuery, m.CanTouch, m.CastShadow, m.Massless = true, false, false, false, false, true
	m.Size, m.CFrame, m.Transparency, m.Parent = from.Size * size, at, .02, workspace
	return m
end

---------------------------------------------------------------------------------------------- what the game calls
function Moonmoth:go(mode: string) self.mode, self.at = mode, self.t end
function Moonmoth:equip() self.amp, self.mid = 0, -22; self:go("rest"); self:sound("equip") end
function Moonmoth:charge(on: boolean)
	if on and self.mode == "rest" then
		self:go("charge")
		self.hum, self.fade = self:sound("charge"), false
	elseif not on and self.mode == "charge" then
		self:go("rest")
		self.fade = true -- let go: the sound fades, a hard stop would click
	end
end
function Moonmoth:full(): boolean return self.mode == "charge" and self.t - self.at >= CHARGE end
function Moonmoth:slash()
	self.fade = true
	self:go("cut")
	self:sound("slash", 1 + (math.random() - .5) * .08)
	self.spray:Emit(math.floor(26 * self.few))
end
-- the wing of light: `from` looks where it flies. Several players see the same because only the numbers are sent
function Moonmoth:wave(from: CFrame, studs: number)
	local k = self.rig.k
	local m = self:mesh("Wave", from, k)
	table.insert(self.flying, { m = m, from = from, studs = studs, born = self.t, k = k * 1.55, moths = {} })
end
function Moonmoth:hit(where: Vector3)
	local a = Instance.new("Attachment")
	a.WorldPosition, a.Parent = where, workspace.Terrain
	local e = flakes(a, 0, .2)
	e.Speed = NumberRange.new(3, 9)
	e:Emit(math.floor(18 * self.few))
	table.insert(self.flying, { spot = a, born = self.t })
	self:sound("hit")
end

-- The line behind the blade tip. A Trail would show corners, because the blade moves far between two pictures (and more on slow
-- phones). So every piece is a Beam that is bent along the real way: smooth at any speed.
function Moonmoth:trace(on: boolean, dt: number)
	local W = self.way
	local function width(w) return w.wide * smooth(0, .035, w.age) * (1 - w.age / .3) end -- thin at the blade, full, thin at the end; one number per place, so the pieces fit together
	for _, w in W do w.age = math.min(.3, w.age + dt) end
	for i = #W, 1, -1 do
		local w = W[i]
		if w.beam then
			local clear = math.clamp(.12 + w.age / .3, 0, 1)
			w.beam.Transparency = NumberSequence.new(clear)
			w.beam.Width0, w.beam.Width1 = if W[i - 1] then width(W[i - 1]) else 0, width(w)
		end
		if w.age >= .3 then
			if w.beam then w.beam:Destroy() end
			w.at:Destroy()
			table.remove(W, i)
		end
	end
	if not on then return end
	local a = Instance.new("Attachment")
	a.WorldPosition, a.Parent = self.rig:at(0, 0, -5.5), workspace.Terrain
	table.insert(W, { at = a, p = a.WorldPosition, age = 0, wide = .55 * self.rig.k * smooth(0, .08, self.t - self.at) })
	local n = #W
	if n < 3 then return end
	-- the piece between the last two known places: its bend needs one place before and one after
	local p0, p1, p2, p3 = (W[n - 3] or W[n - 2]).p, W[n - 2].p, W[n - 1].p, W[n].p
	local t1, t2 = (p2 - p0) / 6, (p3 - p1) / 6
	if t1.Magnitude < 1e-3 or t2.Magnitude < 1e-3 then return end
	local w0, w1 = W[n - 2], W[n - 1]
	w0.at.WorldAxis, w1.at.WorldAxis = t1.Unit, t2.Unit
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1, b.CurveSize0, b.CurveSize1 = w0.at, w1.at, t1.Magnitude, t2.Magnitude
	b.FaceCamera, b.Segments, b.LightEmission, b.LightInfluence = true, 6, 1, 0
	b.Width0, b.Width1, b.Color = width(w0), width(w1), ColorSequence.new(MINT)
	b.Transparency = NumberSequence.new(.12) -- or it would blink half see-through in its first picture
	b.Parent = w1.at
	w1.beam = b
end

---------------------------------------------------------------------------------------------- every frame
function Moonmoth:step(dt: number)
	self.t += dt
	local a, mode = self.t - self.at, self.mode
	local beat = mode == "rest"
	self.amp = near(self.amp, if beat then 27 else 0, if beat then 3 else 7, dt)
	local mid = if beat then 20 else 4
	if mode == "charge" then
		mid, self.open, self.power = -9, smooth(0, .8, a), near(self.power, 1, 4, dt)
	else
		self.power = near(self.power, 0, 1.6, dt)
	end
	if mode == "cut" then
		mid, self.open = if a > .14 then 46 else -9, self.open * math.exp(-14 * dt)
		if a > .55 then self:go("rest") end
	elseif mode == "rest" then
		self.open *= math.exp(-6 * dt)
	end
	self.mid = near(self.mid, mid, if mode == "cut" then 22 else 5, dt)
	local was = self.phi
	self.phi += 1.55 * math.min(1, self.amp / 8) * dt
	local s = Moonmoth.stroke(self.phi)
	if math.floor(was - .26) ~= math.floor(self.phi - .26) and self.amp > 8 then
		self.beats += 1
		self:sound(if self.beats % 2 == 0 then "flap_a" else "flap_b", .95 + math.random() * .1, .28)
	end
	self.push = math.max(0, s.speed) * self.amp / 35
	local ant = .2 + .03 * math.sin(self.t * 2.3) - (if mode == "charge" then .2 else 0)
	wings(self, dt, { flap = (self.mid + self.amp * s.open + 1.2 * math.sin(self.t * 1.7)) * D, ant = ant, wind = V(.25 * math.sin(self.t * .8), 0, 0) })
end

function Moonmoth:update(dt: number)
	local rig = self.rig
	if not self.base.Parent then return end
	local cam = workspace.CurrentCamera
	local far = if cam then (cam.CFrame.Position - self.base.Position).Magnitude else 0
	if far > 260 then return end -- nobody can see it: no work
	-- the hand moves between two frames too: walk there in small steps, or the tails would jerk
	local old, new = rig.cf, self.base.CFrame
	if (old.Position - new.Position).Magnitude > 25 then old = new end
	local hz = if far > 70 then HZ / 2 else HZ -- far away half the work is enough
	self.rest += math.min(dt, .1)
	local n = math.floor(self.rest * hz)
	for i = 1, n do rig.cf = old:Lerp(new, i / n); self:step(1 / hz) end
	self.rest -= n / hz
	if n == 0 then return end
	rig:apply()
	local inv, close = new:Inverse(), far < 110
	for _, d in SIDES do
		local w, tip = self.wing[d.k], rig:tip(`Fore{d.k}3`)
		local fore = rig.bones[`Fore{d.k}2`].world
		w.a.Position, w.b.Position = inv * tip, inv * (tip + (fore.Position - tip).Unit * (.09 * rig.k))
		w.m.Position = inv * fore.Position:Lerp(tip, math.random())
		w.line.Enabled = close and self.amp > 6
		w.dust.Enabled, w.dust.Rate = close, (1.5 + 80 * self.push ^ 3) * self.few
	end
	self:trace(self.mode == "cut" and self.t - self.at < .34, dt)
	self.gather.Enabled = close and self.mode == "charge"
	self.gather.Rate = 90 * self.few * smooth(0, .8, self.t - self.at)
	self.gather.ShapePartial = 1
	self:light_(self.power)
	if self.fade and self.hum then
		self.hum.Volume *= math.exp(-22 * dt)
		if self.hum.Volume < .01 then self.hum:Stop(); self.hum = nil end
	end
	-- ring with the moons
	if self.open > .02 and not self.ring then self.ring = self:mesh("Dial", new, rig.k) end
	if self.ring then
		self.spin = (self.spin or 0) - dt * (.25 + 1.4 * self.open)
		local grow = if self.mode == "cut" then 1 + .75 * (1 - self.open) else .55 + .45 * self.open
		self.ring.CFrame = new * self:place(0, 0, -1.3) * CFrame.Angles(self.spin, 0, 0)
		self.ring.Size = self.fx:FindFirstChild("Dial", true).Size * (rig.k * grow)
		self.ring.Transparency = math.max(.02, 1 - self.open)
		if self.open <= .02 then self.ring:Destroy(); self.ring = nil end
	end
	for i = #self.flying, 1, -1 do
		if self:fly(self.flying[i], dt) then table.remove(self.flying, i) end
	end
end

-- wave: flies, gets bigger, fades from the ends while small moths leave it. true = finished
function Moonmoth:fly(f, dt: number): boolean
	local a = self.t - f.born
	if f.spot then
		if a > 2.2 then f.spot:Destroy() end
		return a > 2.2
	end
	local u = sat(a / WAVE)
	local way = u * (1.35 - .35 * u) -- fast, then a little slower
	local at = f.from * CFrame.new(0, 0, -f.studs * way)
	if f.m then
		f.m.CFrame = at
		f.m.Size = self.fx:FindFirstChild("Wave", true).Size * (f.k * (.65 + .35 * way)) -- grows while it flies
		f.m.Transparency = math.clamp(.02 + smooth(.62, 1, u), .02, 1)
	end
	if u > .55 and not f.heard then f.heard = true; self:sound("burst", 1, .5) end
	local want = if self.fx and u > .55 then math.floor(12 * self.few * sat((u - .55) / .4)) else 0
	while #f.moths < want do
		local i = #f.moths + 1
		local ang = (i * .618034 % 1 - .5) * 3.6
		local p = at * (V(math.sin(ang) * 3.6, math.cos(ang) * 3.6 - 1.74, 0) * f.k) -- on the arc, 1.74 = middle of the mesh
		local q = { p = p, v = at.LookVector * 5 + V(math.cos(i * 2.1) * 3, 2.5 + i % 3, math.sin(i * 2.1) * 3), born = self.t, i = i, l = self:mesh("MothL", CFrame.new(p), .27 * f.k), r = self:mesh("MothR", CFrame.new(p), .27 * f.k) }
		if not q.l or not q.r then break end
		table.insert(f.moths, q)
	end
	local left = 0
	for _, q in f.moths do
		local b = self.t - q.born
		if b < 2.6 then
			left += 1
			q.v = q.v * math.exp(-1.1 * dt) + V(math.sin(b * 5 + q.i) * 9, math.sin(b * 7.3 + q.i * 2) * 7 + 2, math.cos(b * 4.3 + q.i) * 9) * dt
			q.p += q.v * dt
			local open = .95 + .75 * math.cos(TAU * (4.6 + q.i % 7 * .22) * b)
			local look = CFrame.lookAt(q.p, q.p + q.v, Y) * CFrame.Angles(.5, 0, 0)
			q.l.CFrame, q.r.CFrame = look * CFrame.Angles(0, 0, -open) * CFrame.new(-q.l.Size.X / 2, 0, 0), look * CFrame.Angles(0, 0, open) * CFrame.new(q.r.Size.X / 2, 0, 0) -- the wings hang on the body with their edge
			local size = smooth(0, .25, b)
			q.l.Transparency = math.clamp(1 - size + smooth(1.8, 2.6, b), .02, 1)
			q.r.Transparency = q.l.Transparency
		elseif q.l then
			q.l:Destroy(); q.r:Destroy(); q.l = nil
		end
	end
	if u < 1 or left > 0 then return false end
	if f.m then f.m:Destroy() end
	return true
end

function Moonmoth:destroy()
	if self.gone then return end
	self.gone = true
	self.loop:Disconnect()
	for _, f in self.flying do
		if f.m then f.m:Destroy() end
		if f.spot then f.spot:Destroy() end
		for _, q in f.moths or {} do if q.l then q.l:Destroy(); q.r:Destroy() end end
	end
	for _, w in self.way do
		if w.beam then w.beam:Destroy() end
		w.at:Destroy()
	end
	if self.ring then self.ring:Destroy() end
	for _, x in self.made do x:Destroy() end
end
return Moonmoth
