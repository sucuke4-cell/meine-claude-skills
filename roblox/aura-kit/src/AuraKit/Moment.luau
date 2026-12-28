-- Moment: things that happen once and are over: the burst, a landing, the fire that goes out. Each has its own easel and takes everything along when it ends.
local Parts = require(script.Parent.Parts)
local Look = require(script.Parent.Look)
local Easel, Pen, Num, Ground, Aura = Parts.Easel, Parts.Pen, Parts.Num, Parts.Ground, Parts.Aura
local V3, CF, C, NR = Vector3.new, CFrame.new, Color3.fromRGB, NumberRange.new
local ns, cs = Pen.ns, Pen.cs
local WHITE = Color3.new(1, 1, 1)
local Moment = {}
Moment.flashes = true -- false: no white core in the burst (for people who cannot stand flashes)
local list: { any } = {}

-- draw(pen, seconds) every frame until `long`
function Moment.start(home: Instance, zero: number, long: number, draw: (any, number) -> ())
	local f = Instance.new("Folder")
	f.Name = "Moment"
	f.Parent = home
	local e = Easel.new(f)
	table.insert(list, { folder = f, easel = e, pen = Pen.new(e, "m", math.floor(zero * 7 % 97) + 1), zero = zero, long = long, draw = draw })
end
function Moment.step(now: number): number
	for i = #list, 1, -1 do
		local m = list[i]
		local t = now - m.zero
		if t > m.long + m.easel:longest() then
			m.folder:Destroy()
			table.remove(list, i)
			continue
		end
		m.easel:open(t)
		if t >= 0 and t <= m.long then
			m.pen.t = t
			local ok, err = pcall(m.draw, m.pen, t)
			if not ok then
				warn("[AuraKit] " .. tostring(err))
				m.long = -99
			end
		end
		m.easel:close()
	end
	return #list
end

-- The floor tears open: dark gaps that stay, light in them that cools from white over blue to nothing. r = studs from the middle, stay = seconds
local function gaps(p: any, spot: any, r: number, stay: number)
	local t = p.t
	if t > stay then
		return
	end
	local cf = Ground.frame(spot, Vector3.zAxis, 0.09) * CFrame.Angles(0, p.seed * 1.7 % 6.28, 0)
	local size = 2 * r * (0.3 + 0.7 * Num.out(Num.part(t, 0, 0.18), 3))
	local shut = Num.soft(Num.part(t, stay * 0.6, stay))
	p.e:flat("sim_gaps", cf, size, C(12, 10, 20), 0.12 + 0.88 * shut, { glow = 0, z = 0.2 })
	local live = 0.88 + 0.12 * math.sin(t * 31) * math.sin(t * 13)
	local cool = 1 - Num.part(t, 0.12, stay * 0.55)
	p.e:flat("sim_crack", cf + V3(0, 0.05, 0), size, WHITE:Lerp(Look.color.deep, Num.soft(1 - cool) ^ 1.5), 1 - 0.95 * cool ^ 1.7 * live, { glow = 1, bright = 0.9 + 0.9 * cool ^ 3, z = 0.32 })
end
-- The power breaks loose. mid = chest, view = level direction to the camera, u = size of the body
function Moment.burst(home: Instance, zero: number, mid: Vector3, foot: Vector3, level: number, view: Vector3, u: number)
	local l = Look.level(level)
	local size = l.ball * u
	local spot = Ground.under(foot + V3(0, 1, 0), 2)
	local near = spot.hit and foot.Y - spot.p.Y < 4 * u
	local stone = { bit = { "rock1", "rock2", "rock3" }, color = spot.color, light = spot.color:Lerp(WHITE, 0.28), dark = spot.color:Lerp(Color3.new(), 0.5), mat = spot.mat, tr = 0, dust = spot.color:Lerp(Look.color.dust, 0.6), glow = 0 }
	Moment.start(home, zero, if near and level >= 2 then 3.4 else 1.4, function(p, t)
		if t < 0.6 then
			Aura.ball(p, 0, mid, size, view, { core = false })
			if Moment.flashes then
				p:burst("flash", 0, 1, CF(mid - view * 2 * u), nil, function()
					return { Texture = "glow_soft", Color = ColorSequence.new(C(206, 228, 255)), Size = ns({ 0, size * 0.75 }, { 1, size * 1.2 }), Transparency = ns({ 0, 0.4 }, { 0.3, 0.8 }, { 1, 1 }), Lifetime = NR(0.26), Speed = NR(0), LightEmission = 1, Brightness = 1.2, ZOffset = -2.4 }
				end)
			end
			p:burst("pillar", 0, 4 + 3 * level, CF(foot + V3(0, 1.4 * u, 0) - view * 1.4 * u), V3(2.6 + level, 0.6, 1.4) * u, function() -- the fire shoots up
				return { Texture = "sim_flame_8x8", FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = NR(34, 46), FlipbookStartRandom = true, Color = cs({ 0, WHITE }, { 0.4, C(190, 220, 255) }, { 1, Look.color.violet }), Size = ns({ 0, size * 0.35, size * 0.1 }, { 0.25, size * 1.05, size * 0.2 }, { 1, size * 0.8, size * 0.2 }), Transparency = ns({ 0, 0.4 }, { 0.15, 0.1 }, { 0.6, 0.35 }, { 1, 1 }), Lifetime = NR(0.45, 0.95), Speed = NR(size * 0.8, size * 2.1), SpreadAngle = Vector2.new(16, 16), Drag = 2.6, Rotation = NR(-16, 16), LightEmission = 0.7, Brightness = 1.4, ZOffset = -1.8 }
			end)
			if near then
				Aura.wave(p, "w", 0, spot, l.wave * u)
				for i = 1, 2 + 2 * level do -- lightning in all directions into the floor, one after the other
					local d = Num.dir(Num.ring(i, 2 + 2 * level, p.seed + 11, 0.5))
					local far = l.wave * (0.32 + 0.3 * Num.hash(i, p.seed + 5)) * u
					local q = Pen.new(p.e, p.key .. "r" .. i, i * 37 + p.seed)
					q.t = t
					q:bolt(0.03 * (i % 4), 0.2 + 0.12 * Num.hash(i, 8), mid + d * 0.6 * u, spot.p + d * far + V3(0, 0.1, 0), (0.12 + 0.05 * level) * u, if i % 3 == 0 then Look.color.violet else Look.color.blue, { wild = 0.09, step = 2.4, forks = 2 })
				end
			end
		end
		if near and level >= 2 then
			gaps(p, spot, l.wave * 0.72 * u, 3.2)
			p:stones("st", 0, spot, 6 + 5 * level, l.wave * 0.85 * u, 5 * level * u, (0.32 + 0.16 * level) * u, stone, { stay = 0.8 })
		end
		if near and level >= 3 then
			p:slabs(0, spot, 4.2 * u, 11, 2.1, 24)
		end
	end)
end
-- Comes down: force 0..1
function Moment.land(home: Instance, zero: number, foot: Vector3, force: number, u: number)
	local spot = Ground.under(foot + V3(0, 1, 0), 2)
	if not spot.hit then
		return
	end
	Moment.start(home, zero, if force > 0.55 then 2.4 else 0.5, function(p, t)
		if t < 0.4 then
			Aura.wave(p, "w", 0, spot, (4.5 + 8 * force) * u, { few = true })
		end
		if force > 0.55 then
			gaps(p, spot, (3.5 + 5 * force) * u, 2.3)
		end
	end)
end
-- Goes out: the fire draws itself together, tears into threads, the last sparks fall.
function Moment.off(home: Instance, zero: number, mid: Vector3, view: Vector3, u: number)
	Moment.start(home, zero, 0.5, function(p, t)
		p:burst("gasp", 0, 1, CF(mid), nil, function()
			return { Texture = "glow_soft", Color = ColorSequence.new(Look.color.blue), Size = ns({ 0, 5 * u }, { 1, 0.4 * u }), Transparency = ns({ 0, 0.75 }, { 0.8, 0.3 }, { 1, 1 }), Lifetime = NR(0.3), Speed = NR(0), LightEmission = 1, Brightness = 1.2, ZOffset = -1.5 }
		end)
		p:burst("threads", 0.26, 6, CF(mid), V3(1.6, 3.4, 1.6) * u, function()
			return { Texture = "sim_wisp_8x8", Color = cs({ 0, WHITE }, { 1, Look.color.violet }), Size = ns({ 0, 0.9 * u }, { 0.5, 2.4 * u, 0.6 }, { 1, 3.2 * u, 0.6 }), Transparency = ns({ 0, 0 }, { 0.5, 0.2 }, { 1, 1 }), Lifetime = NR(0.8, 1.3), Speed = NR(2, 6), SpreadAngle = Vector2.new(70, 70), Drag = 2, Rotation = NR(0, 360), RotSpeed = NR(-50, 50), LightEmission = 0.9, Brightness = 1.6 }
		end)
		p:burst("smoke", 0.24, 5, CF(mid), V3(1.6, 3, 1.6) * u, function()
			return { Texture = "sim_smoke_8x8", Color = cs({ 0, C(104, 98, 160) }, { 1, C(50, 46, 80) }), Size = ns({ 0, 1.1 * u }, { 0.4, 2.3 * u, 0.4 }, { 1, 3.2 * u, 0.5 }), Transparency = ns({ 0, 1 }, { 0.15, 0.35 }, { 0.6, 0.6 }, { 1, 1 }), Lifetime = NR(0.8, 1.4), Speed = NR(1, 4), SpreadAngle = Vector2.new(60, 60), Rotation = NR(0, 360), Acceleration = V3(0, 3, 0), LightEmission = 0.05, ZOffset = -0.8 }
		end)
		p:burst("sparks", 0.26, 26, CF(mid), V3(1.4, 3, 1.4) * u, function()
			return { Texture = "spark_streak", Color = cs({ 0, WHITE }, { 0.4, Look.color.hot }, { 1, Look.color.violet }), Size = ns({ 0, 0.32 * u, 0.12 }, { 1, 0 }), Transparency = ns({ 0, 0 }, { 0.8, 0.2 }, { 1, 1 }), Lifetime = NR(0.5, 1.1), Speed = NR(3, 12), SpreadAngle = Vector2.new(80, 80), Acceleration = V3(0, -26, 0), Drag = 1, Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = ns({ 0, 1 }, { 1, 0.4 }), LightEmission = 1, Brightness = 2.4 }
		end)
	end)
end
function Moment.count(): number
	return #list
end
return Moment
