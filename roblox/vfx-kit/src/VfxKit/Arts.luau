--!strict
-- Arts: six more KINDS of effects. Each one has its own material, its own rhythm and its own way to end.
--   smoke   = a drawn cloud that swallows a figure, runs on as a trail and opens at another place; the balls are eaten to curls. No glow, reads by day
--   wind    = air has no picture of its own: strokes, leaves and dust show it. The whirl wanders, then opens and lets everything go
--   cloth   = one long piece of cloth out of the sleeve: wave, wrapping, pull tight, tear. Every piece is lit by its own direction
--   sand    = real grains: three waves rear up one after the other, bend over, let go at the tip and pour down
--   gravity = stones rise and circle, everything falls in, nothing at all for a moment, then it comes back
--   light   = seal, shafts from above one after the other, feathers. Stays under white, so its edges can be read
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: 9 studs in front).
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Sounds = require(script.Parent.Sounds)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local ACROSS, UPRIGHT = Enum.ParticleOrientation.VelocityPerpendicular, Enum.ParticleOrientation.FacingCameraWorldUp

local Arts = {}
Arts.LIFE = { smoke = 1.9, wind = 3, cloth = 2, sand = 2.3, gravity = 2.9, light = 3.4 }

local function seg(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function smooth(x: number): number
	return x * x * (3 - 2 * x)
end

-- a glowing or plain picture that lies in the XZ plane of a CFrame and can be moved every frame (top edge = -Z)
local function disc(job: Job, name: string, emission: number, z: number): (CFrame, number, Color3, number) -> ()
	local holder = Build.anchor(job.model, CFrame.identity)
	local a, b = Build.attachment(holder), Build.attachment(holder)
	local beam = Build.beam(holder, a, b, { TextureName = name, TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 1, LightEmission = emission, ZOffset = z, Enabled = false })
	local flat = CFrame.fromMatrix(Vector3.zero, Vector3.zAxis, Vector3.xAxis, Vector3.yAxis)
	return function(cf: CFrame, size: number, color: Color3, transparency: number)
		beam.Enabled = transparency < 0.985 and size > 0.02
		if beam.Enabled then
			holder.CFrame = cf
			a.CFrame, b.CFrame = CFrame.new(0, 0, -size / 2) * flat, CFrame.new(0, 0, size / 2) * flat
			beam.Width0, beam.Width1 = size, size
			beam.Color = ColorSequence.new(color)
			beam.Transparency = NumberSequence.new(math.clamp(transparency, 0, 1))
		end
	end
end

local function shoot(job: Job, e: ParticleEmitter, at: number, n: number)
	if at <= 0 then
		e:Emit(n)
		return
	end
	Runner.at(job, at, function()
		e:Emit(n)
	end)
end

local function smoke(job: Job, k: number, here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local pale, shade = rgb(247, 243, 250), rgb(168, 158, 192)
	local way = there - here
	local dir = way.Unit
	local function puff(at: number, p: Vector3, size: number, life: number, tint: Color3, z: number, speed: Vector3?, name: string?)
		local v = speed or v3(0, 0.6, 0)
		local holder = Build.part(job.model, CFrame.lookAt(p, p + v), Vector3.one * 0.1, { Transparency = 1 })
		shoot(job, Build.emitter(holder, { Name = "Smoke", TextureName = name or (if rng:NextNumber() < 0.5 then "smoke_curl_a" else "smoke_curl_b"), EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(v.Magnitude), Drag = 3, Lifetime = NumberRange.new(life), Rotation = NumberRange.new(rng:NextNumber(-24, 24)),
			Size = Build.ns({ 0, size * 1.9 * k }, { 0.1, size * 1.35 * k }, { 0.24, size * k }, { 1, size * k }), Color = Build.cs({ 0, tint }, { 0.7, tint }, { 1, tint:Lerp(shade, 0.5) }), LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.66, 0 }, { 0.9, 1 }, { 1, 1 }) --[[gone before only thin curls are left]], FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = z }), at, 1)
	end
	-- one cloud: dark ball behind, big ball, smaller ones that roll out along the floor
	local function cloud(at: number, p: Vector3, size: number, life: number)
		puff(at, p + v3(0.5, 2.9, 0) * k, size * 1.16, life * 0.94, shade, 0)
		puff(at, p + v3(0, 2.5, 0) * k, size * 1.06, life, pale, 2.6, nil, "smoke_curl_a")
		local n = if phone then 3 else 7
		for i = 1, n do
			local a = i / n * 2 * math.pi + rng:NextNumber(-0.3, 0.3)
			local out = v3(math.cos(a), 0, math.sin(a))
			puff(at + 0.03 + 0.012 * i, p + (out * 0.9 + v3(0, 0.75 + 0.3 * rng:NextNumber(), 0)) * k, size * rng:NextNumber(0.32, 0.5), life * rng:NextNumber(0.62, 0.85), pale:Lerp(shade, rng:NextNumber(0, 0.35)), 2.8 + out.Z, out * 7 * k)
		end
	end
	cloud(0, here, 3.3, 1.05)
	-- the trail: every ball a little later and smaller, low above the floor
	local n = if phone then 5 else 9
	for i = 1, n do
		local x = i / (n + 1)
		local p = here + way * x + v3(0, (1.5 + 0.9 * math.sin(x * math.pi) + rng:NextNumber(-0.3, 0.3)) * k, 0)
		puff(0.15 + 0.19 * x, p, 1.45 - 0.55 * x, 0.72, pale:Lerp(shade, 0.12), 0.6, dir * 9 * k + UP * k)
	end
	cloud(0.38, there, 3.35, 1)
	-- soft shadow under both clouds: without it they hang in the air
	for i, p in { here, there } do
		local t0 = if i == 1 then 0 else 0.38
		local dark = Build.card(job.model, CFrame.new(p + v3(0, 0.07 * k, 0)), Vector2.one, "glow_soft", rgb(38, 30, 52), 1)
		Motion.animate(job, t0, 1, Motion.linear, function(x: number)
			Build.cardSet(dark, Vector2.one * (5 + 7 * Motion.outCubic(math.min(1, x * 3))) * k, nil, 1 - 0.5 * math.min(1, x * 8) * (1 - smooth(seg(x, 0.45, 1))))
		end)
	end
	-- what is left behind: a piece of wood that drops out of the cloud, bounces once and lies there
	local wood, cut = rgb(122, 84, 54), rgb(226, 190, 138)
	local log = Build.part(job.model, CFrame.new(here + v3(0, 3, 0) * k), v3(2.7, 1.05, 1.05) * k, { Shape = Enum.PartType.Cylinder, Material = Enum.Material.Wood, Color = wood, Transparency = 1 })
	local ends = { Build.part(job.model, log.CFrame, v3(0.06, 0.86, 0.86) * k, { Shape = Enum.PartType.Cylinder, Material = Enum.Material.Wood, Color = cut, Transparency = 1 }), Build.part(job.model, log.CFrame, v3(0.06, 0.86, 0.86) * k, { Shape = Enum.PartType.Cylinder, Material = Enum.Material.Wood, Color = cut, Transparency = 1 }) }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t - 0.1
		if t < 0 then
			return false
		end
		local fall = math.sqrt(2 * 2.5 / 34)
		local y = 0.53
		if t < fall then
			y = 3.03 - 17 * t * t
		elseif t < fall + 0.24 then
			local b = (t - fall) / 0.24
			y = 0.53 + 0.62 * 4 * b * (1 - b)
		end
		local roll = math.min(t, 0.75)
		local at = CFrame.new(here + (v3(0, y, 0) + dir * 0.5 * roll) * k) * CFrame.Angles(0, 0.5 + 0.5 * smooth(seg(t, 0, 0.6)), 1.25 * (1 - smooth(seg(t, 0, fall + 0.02))) + 0.16 * math.sin(math.pi * seg(t, fall, fall + 0.24)))
		local gone = seg(j.t, j.life - 0.22, j.life - 0.02)
		log.CFrame, log.Transparency = at, gone
		for i, e in ends do
			e.CFrame, e.Transparency = at * CFrame.new((if i == 1 then 1.35 else -1.35) * k, 0, 0), gone
		end
		return false
	end)
	Runner.at(job, 0.5, function()
		puff(0, here + v3(0.6, 0.45, 0.3) * k, 0.85, 0.6, pale, 2, v3(3, 0.4, 0) * k)
		puff(0, here + v3(-0.8, 0.4, 0.3) * k, 0.7, 0.6, pale, 2, v3(-3, 0.4, 0) * k)
	end)
end

local function wind(job: Job, k: number, here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local air, dust = rgb(238, 250, 244), rgb(214, 196, 160)
	local start = here + (there - here).Unit * 2.4 * k
	local OPEN = 2.0 -- here the whirl lets go
	local function middle(t: number): Vector3
		local x = smooth(seg(t, 0.12, OPEN))
		return start:Lerp(there, x) + v3(0, 0, 0.9 * math.sin(x * 5.2)) * k
	end
	local function grown(t: number): number -- half height of the picture
		return (1.1 + 3.1 * Motion.outCubic(seg(t, 0, 0.75)) + 0.9 * seg(t, 0.75, OPEN) + 1.1 * seg(t, OPEN, OPEN + 0.45)) * k
	end
	-- the picture is a closed loop, so one after the other makes one long whirl. The inner layer turns fast, the outer slowly: same speed would look like one stiff picture
	local function layer(beat: number, size: number, tr: number, tint: Color3, z: number)
		local t = 0
		while t < OPEN + 0.4 do
			local t0, t1 = t, t + beat
			local s0, s1 = grown(t0) * size, grown(t1) * size
			local p0, p1 = middle(t0) + UP * 0.9 * s0, middle(t1) + UP * 0.9 * s1
			local holder = Build.part(job.model, CFrame.lookAt(p0, if (p1 - p0).Magnitude > 0.01 then p1 else p0 + UP), Vector3.one * 0.1, { Transparency = 1 })
			local function fade(at: number): number
				return 1 - (1 - tr) * smooth(seg(at, 0, 0.22)) * (1 - seg(at, OPEN - 0.05, OPEN + 0.42))
			end
			shoot(job, Build.emitter(holder, { Name = "Whirl", TextureName = "gale_body", Orientation = UPRIGHT, EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(math.max(0.01, (p1 - p0).Magnitude / beat)), Lifetime = NumberRange.new(beat), Size = Build.ns({ 0, s0 }, { 1, s1 }),
				Color = Build.cs(tint), LightEmission = 0.15, Transparency = Build.ns({ 0, fade(t0) }, { 0.5, fade((t0 + t1) / 2) }, { 1, fade(t1) }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = z }), t0, 1)
			t = t1
		end
	end
	layer(0.4, 1, 0.12, air, 0.5)
	if not phone then
		layer(0.66, 1.22, 0.66, dust, -0.5)
	end
	-- rings on the floor and in the body give the depth that a flat picture does not have
	local rings = {}
	for i = 1, if phone then 1 else 3 do
		rings[i] = disc(job, "gale_ring", 0.1, 0.1 * i)
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local s, vis = grown(t), smooth(seg(t, 0, 0.3)) * (1 - seg(t, OPEN, OPEN + 0.5))
		for i, set in rings do
			local h = ({ 0.035, 0.55, 1.15 })[i]
			local wide = ({ 1.55, 0.95, 1.75 })[i] * (1 + 0.5 * seg(t, OPEN, OPEN + 0.5))
			set(CFrame.new(middle(t) + UP * (0.06 * k + (h - 0.035) * s)) * CFrame.Angles(if i == 1 then 0 else 0.10, 0, if i == 1 then 0 else 0.13 * (-1) ^ i) * CFrame.Angles(0, t * ({ 7, 11, 8 })[i], 0), wide * s, if i == 1 then dust else air, 1 - vis * ({ 0.6, 0.42, 0.42 })[i])
		end
		return false
	end)
	-- dust at the foot
	for i = 1, if phone then 5 else 11 do
		local t0 = 0.05 + i * (OPEN - 0.1) / (if phone then 5 else 11)
		local a = rng:NextNumber(0, 6.28)
		local out = v3(math.cos(a), 0.25, math.sin(a))
		local holder = Build.part(job.model, CFrame.lookAt(middle(t0) + v3(0, 0.45, 0) * k, middle(t0) + v3(0, 0.45, 0) * k + out), Vector3.one * 0.1, { Transparency = 1 })
		shoot(job, Build.emitter(holder, { Name = "Dust", TextureName = "flip_mist_4x4", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(7 * k), Drag = 3, Lifetime = NumberRange.new(0.85), RotSpeed = NumberRange.new(70), Size = Build.ns({ 0, 1 * k }, { 1, 2.3 * k }),
			Color = Build.cs(dust), LightEmission = 0, Transparency = Build.ns({ 0, 0.2 }, { 1, 0.5 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.2 }), t0, 1)
	end
	-- leaves: they are what makes the wind visible. Lifted at the floor, carried up in the whirl, thrown out at the top, then they rock down
	local COLOURS = { rgb(226, 92, 44), rgb(240, 150, 48), rgb(250, 200, 74), rgb(190, 58, 44), rgb(150, 164, 70) }
	for i = 1, if phone then 12 else 26 do
		local size = rng:NextNumber(0.7, 1.1) * k
		local card = Build.card(job.model, CFrame.new(start), Vector2.new(size * 0.8, size), "leaf", COLOURS[i % #COLOURS + 1], 1)
		local born, up = rng:NextNumber(0, 1.1), rng:NextNumber(0.75, 1.25)
		local a0, turn = rng:NextNumber(0, 6.28), rng:NextNumber(6.5, 9.5)
		local tip, tilt, wide = rng:NextNumber(0, 6.28), rng:NextNumber(4, 9), rng:NextNumber(0.85, 1.25)
		local rest = start + (there - start) * rng:NextNumber(-0.1, 0.95) + v3(rng:NextNumber(-1.6, 1.6), 0, rng:NextNumber(-1.8, 1.8)) * k
		local free: Vector3? = nil
		local speed, before = Vector3.zero, rest
		local land = -1
		Runner.every(job, function(j: Job, dt: number): boolean?
			local t = j.t
			local p: Vector3
			local spin = CFrame.Angles(t * tilt + tip, a0 + t * 3, math.sin(t * 5 + tip) * 0.8)
			local on = math.min(1, t / 0.15)
			if t < born then -- lies on the floor and starts to tremble
				p = rest + UP * 0.07 * k
				spin = CFrame.Angles(0, a0, 0.35 * seg(t, born - 0.25, born) * math.sin(t * 50))
			elseif not free then
				local x = seg(t, born, born + 1.15 * up)
				local s = grown(t)
				local h = smooth(x) * 1.62
				local r = (0.11 + 0.62 * (h / 1.75) ^ 1.55) * s * wide * 1.08
				local a = a0 + turn * (t - born) * (1.25 - 0.35 * x)
				local q = middle(t) + v3(math.cos(a) * r, 0.12 * k + h * s, math.sin(a) * r)
				p = rest:Lerp(q, smooth(math.min(1, (t - born) / 0.3)))
				if x >= 1 or t > OPEN then
					free = p
					speed = (p - before) / math.max(dt, 0.004) * 0.55 + UP * 3 * k
				end
			else
				speed += (v3(0, -17 * k, 0) - speed * 2.1) * dt + v3(math.cos(t * 6 + tip), 0, math.sin(t * 5 + a0)) * 16 * k * dt
				p = (free :: Vector3) + speed * dt
				if p.Y <= here.Y + 0.08 * k then
					p = v3(p.X, here.Y + 0.08 * k, p.Z)
					speed *= v3(0.86, 0, 0.86)
					if land < 0 then
						land = t
					end
					spin = CFrame.Angles(0, a0 + tip, 0)
				end
				free = p
			end
			before = p
			Build.cardMove(card, CFrame.new(p) * spin)
			Build.cardSet(card, nil, nil, math.max(1 - on, seg(t, j.life - 0.35, j.life - 0.02)))
			return false
		end)
	end
end

local function cloth(job: Job, k: number, here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local red, dark, gold = rgb(206, 34, 52), rgb(92, 10, 34), rgb(246, 200, 112)
	local fwd = (there - here).Unit
	local side = fwd:Cross(UP)
	local hand = here + (fwd * 1.75 + side * 0.55 + v3(0, 3.35, 0)) * k
	local N = if phone then 26 else 44
	local TURNS, LOW, HIGH = 2.6, 1.3, 3.75
	local DEEP, WIDE, MEAN = 1.2, 2.42, 1.87 -- half axes of the wrapping: the arms of a block figure hang outside, 2 studs from the middle
	local line = (there - hand).Magnitude * 0.93
	local whole = line + TURNS * 2 * math.pi * MEAN * k -- length that has to come out of the sleeve
	local piece = whole / N
	local TIGHT, RIP = 0.58, 1.12
	local light = v3(-0.35, 0.72, 0.6).Unit
	local holder = Build.anchor(job.model, CFrame.identity)
	local joints: { Attachment } = {}
	local pieces: { { body: Beam, trim: Beam } } = {}
	for i = 0, N do
		joints[i + 1] = Build.attachment(holder)
	end
	for i = 1, N do
		local function make(name: string, z: number): Beam
			return Build.beam(holder, joints[i], joints[i + 1], { TextureName = name, TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 1, LightEmission = 0, ZOffset = z, Transparency = Build.ns(0), Enabled = false })
		end
		pieces[i] = { body = make(if i == N then "cloth_tail" else "cloth_body", 0), trim = make(if i == N then "cloth_tail_trim" else "cloth_trim", 0.03) }
	end
	-- where the cloth is at the distance d from the hand, and which way its width points
	local function at(d: number, t: number): (Vector3, Vector3)
		local calm = 1 - smooth(seg(t, TIGHT - 0.14, TIGHT))
		local back = seg(t, RIP, RIP + 0.1)
		local r = (1.12 - 0.12 * smooth(seg(t, TIGHT - 0.12, TIGHT)) + 0.07 * math.exp(-10 * math.max(0, t - TIGHT)) * math.sin(40 * (t - TIGHT)) * (if t > TIGHT then 1 else 0)) * k
		local a0 = math.atan2(side:Dot(hand - there), fwd:Dot(hand - there))
		local function round(q: number): Vector3
			local a = a0 + 0.9 + q
			return there + (fwd * math.cos(a) * DEEP + side * math.sin(a) * WIDE) * r + UP * (LOW + (HIGH - LOW) * math.min(1, q / (TURNS * 6.283)) + 0.16 * math.sin(q * 0.5 + 1)) * k
		end
		if d < line then
			local x = d / line
			local env = math.sin(math.pi * math.min(1, x * 1.02)) ^ 0.75
			local wave = (0.95 * calm + 0.8 * back) * env
			local mid = hand:Lerp(round(0), x) - UP * 4 * x * (1 - x) * (0.12 + 0.25 * calm) * k
			local ph = d / k * 1.05 - t * 19
			local p = mid + (UP * math.sin(ph) * 0.62 + side * math.cos(ph * 0.8 + 0.6) * 0.75) * wave * k
			local roll = (0.35 + 0.95 * math.sin(d / k * 0.62 - t * 11)) * (0.25 + 0.75 * calm) * env
			return p, (UP * math.cos(roll) + side * math.sin(roll)).Unit
		end
		local q = (d - line) / (MEAN * k)
		local a = a0 + 0.9 + q
		local flutter = 0.45 * calm * math.sin(q * 3 - t * 16)
		return round(q) + (fwd * math.cos(a) + side * math.sin(a)) * (0.5 * calm * math.max(0, math.sin(q * 2.2 - t * 15))) * k, (UP + (fwd * math.cos(a) + side * math.sin(a)) * flutter + (side * math.cos(a) - fwd * math.sin(a)) * 0.12).Unit
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local out = whole * (1 - (1 - seg(t, 0, TIGHT - 0.1)) ^ 1.9)
		local first = 1
		if t > RIP then -- the wrapped part is torn, the rest whips back into the sleeve
			out = line * (1 - Motion.inCubic(seg(t, RIP + 0.02, RIP + 0.42)))
		end
		local ps, ws = {}, {}
		for i = 0, N do
			local d = math.max(0, out - (N - i) * piece)
			local p, w = at(d, t)
			ps[i + 1], ws[i + 1] = p, w
			if d <= 0 then
				first = i + 1
			end
		end
		local shade = {}
		for i = 0, N do
			local a, b = ps[math.max(1, i)], ps[math.min(N + 1, i + 2)]
			local d = b - a
			local dir = if d.Magnitude > 0.001 then d.Unit else fwd
			local w = ws[i + 1]
			w = (w - dir * w:Dot(dir)).Unit -- the width stands square on the way, otherwise the cloth gets thin in the bends
			joints[i + 1].CFrame = CFrame.fromMatrix(ps[i + 1], dir, w)
			local n = dir:Cross(w)
			if out > line and out - (N - i) * piece > line and n:Dot(v3(ps[i + 1].X - there.X, 0, ps[i + 1].Z - there.Z)) < 0 then
				n = -n -- wrapped: only the outer side can be seen
			end
			shade[i + 1] = math.clamp(0.52 + 0.6 * n:Dot(light), 0.08, 1)
		end
		for i = 1, N do
			local on = i >= first and out > 0.2 and (ps[i + 1] - ps[i]).Magnitude > 0.01
			for q, b in { pieces[i].body, pieces[i].trim } do
				b.Enabled = on
				if on then
					local function wide(x: number): number
						return (0.55 + 0.6 * smooth(math.clamp((out - (N - x) * piece) / (2.2 * k), 0, 1))) * k
					end
					b.Width0, b.Width1 = wide(i - 1), wide(i)
					local lo: Color3, hi: Color3 = if q == 1 then dark else rgb(150, 92, 52), if q == 1 then red:Lerp(rgb(255, 120, 104), 0.25) else gold
					b.Color = Build.cs({ 0, lo:Lerp(hi, smooth(shade[i])) }, { 1, lo:Lerp(hi, smooth(shade[i + 1])) })
				end
			end
		end
		return false
	end)
	-- pull tight: dust leaves the cloth, one thin ring at the height of the chest
	local ring = disc(job, "gale_ring", 0.1, 0.2)
	Motion.animate(job, TIGHT, 0.3, Motion.outCubic, function(x: number)
		ring(CFrame.new(there + UP * 2.8 * k) * CFrame.Angles(0.12, x * 1.5, 0.1), (2.6 + 5 * x) * k, rgb(255, 236, 220), if x >= 1 then 1 else 0.35 + 0.65 * x)
	end)
	-- the tear: scraps of cloth with loose threads, they brake quickly and rock down. Thin gold threads between them
	for i = 1, if phone then 5 else 9 do
		local q = i / (if phone then 5 else 9) * TURNS * 6.283
		local a = q
		local out = fwd * math.cos(a) + side * math.sin(a)
		local p = there + (fwd * math.cos(a) * DEEP + side * math.sin(a) * WIDE) * k + UP * (LOW + (HIGH - LOW) * q / (TURNS * 6.283)) * k
		local h = Build.part(job.model, CFrame.lookAt(p, p + out + UP * 0.35), Vector3.one * 0.5 * k, { Transparency = 1 })
		shoot(job, Build.emitter(h, { Name = "Scraps", TextureName = "cloth_scrap", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(10 * k, 24 * k), SpreadAngle = Vector2.new(40, 40), Drag = 4.2, Acceleration = Vector3.new(0, -9 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-260, 260), Lifetime = NumberRange.new(0.55, 0.86),
			Size = Build.ns({ 0, 0.72 * k, 0.24 * k }, { 0.85, 0.66 * k, 0.2 * k }, { 1, 0.1 * k }), Color = Build.cs(red:Lerp(rgb(255, 120, 104), 0.3)), LightEmission = 0, Transparency = Build.ns(0), ZOffset = 0.5 }), RIP, 2)
		shoot(job, Build.emitter(h, { Name = "Threads", TextureName = "drop_long", EmissionDirection = Enum.NormalId.Front, Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(-90), Speed = NumberRange.new(14 * k, 30 * k), SpreadAngle = Vector2.new(50, 50), Drag = 5, Acceleration = Vector3.new(0, -14 * k, 0), Lifetime = NumberRange.new(0.3, 0.6),
			Size = Build.ns({ 0, 0.3 * k }, { 1, 0.05 * k }), Color = Build.cs(gold), LightEmission = 0.2, Transparency = Build.ns(0.05), ZOffset = 0.6 }), RIP, 2)
		shoot(job, Build.emitter(h, { Name = "GoldScraps", TextureName = "cloth_scrap", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(8 * k, 18 * k), SpreadAngle = Vector2.new(50, 50), Drag = 4, Acceleration = Vector3.new(0, -9 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-300, 300), Lifetime = NumberRange.new(0.5, 0.8), Size = Build.ns({ 0, 0.4 * k }, { 1, 0.1 * k }), Color = Build.cs(gold), LightEmission = 0, Transparency = Build.ns(0), ZOffset = 0.7 }), RIP, 1)
	end
end

local function sand(job: Job, k: number, here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local bright, warm, deep = rgb(255, 222, 158), rgb(236, 184, 112), rgb(168, 112, 66)
	local fwd = (there - here).Unit
	local side = fwd:Cross(UP)
	local far = (there - here).Magnitude / k
	-- the picture stands in the plane that contains the way of the wave, so it leans forward from both sides
	local function wave(at: number, p: Vector3, size: number, life: number, name: string, tint: Color3, yaw: number, z: number)
		local n = (CFrame.fromAxisAngle(UP, yaw) * side).Unit
		local x = UP:Cross(n).Unit
		local holder = Build.part(job.model, CFrame.fromMatrix(p + UP * 0.895 * size * k, x, n), Vector3.one * 0.1, { Transparency = 1 })
		shoot(job, Build.emitter(holder, { Name = "Wave", TextureName = name, Orientation = ACROSS, Speed = NumberRange.new(0.02), Lifetime = NumberRange.new(life), Rotation = NumberRange.new(Arts.SAND_TURN), Size = Build.ns(size * k), Color = Build.cs({ 0, tint:Lerp(bright, 0.3) }, { 1, tint }),
			LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.93, 0 }, { 1, 0.6 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = z }), at, 1)
	end
	local W = { { 0.27, 1.6, 0 }, { 0.54, 2.6, 0.13 }, { 1.0, 4.7, 0.27 } } -- place on the way, half size, start
	for i, w in W do
		local p = here + fwd * (far * w[1] - 0.25 * w[2]) * k
		local life = 0.95 + 0.14 * i
		wave(w[3], p - side * 0.55 * k, w[2] * 1.08, life * 1.04, if i % 2 == 0 then "sand_wave_a" else "sand_wave_b", deep, -0.2, 0)
		wave(w[3] + 0.02, p, w[2], life, if i % 2 == 0 then "sand_wave_b" else "sand_wave_a", warm, 0.08, 0.8)
		if not phone then
			wave(w[3] + 0.05, p + side * 0.85 * k + fwd * 0.5 * k, w[2] * 0.62, life * 0.92, if i % 2 == 0 then "sand_wave_a" else "sand_wave_b", warm:Lerp(bright, 0.35), 0.28, 1.8)
		end
		-- grains thrown up at the foot, and low dust that stays a moment longer
		local low = Build.part(job.model, CFrame.lookAt(p + UP * 0.2 * k, p + UP * 1.6 * k + fwd), v3(1, 0.4, 0.4) * w[2] * k, { Transparency = 1 })
		shoot(job, Build.emitter(low, { Name = "Grains", TextureName = "pixel", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(8 * k, (11 + 5 * w[2]) * k), SpreadAngle = Vector2.new(34, 34), Acceleration = Vector3.new(0, -46 * k, 0), Lifetime = NumberRange.new(0.4, 0.85), Size = Build.ns({ 0, 0.05 * k, 0.02 * k }, { 1, 0.04 * k }), Color = Build.cs(bright), LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.8, 0 }, { 1, 1 }), RotSpeed = NumberRange.new(-300, 300), ZOffset = 1 }), w[3] + 0.02, Quality.count(26, 10))
		for q = 1, if phone then 1 else 3 do
			local out = (fwd * rng:NextNumber(-0.4, 1) + side * rng:NextNumber(-1, 1)).Unit
			local h = Build.part(job.model, CFrame.lookAt(p + UP * 0.4 * k, p + UP * 0.5 * k + out), Vector3.one * 0.1, { Transparency = 1 })
			shoot(job, Build.emitter(h, { Name = "Dust", TextureName = if q == 2 then "smoke_curl_a" else "smoke_curl_b", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(6 * k), Drag = 2.6, Lifetime = NumberRange.new(0.8 + 0.1 * i), Rotation = NumberRange.new(rng:NextNumber(0, 90)), Size = Build.ns(w[2] * 0.36 * k), Color = Build.cs(warm:Lerp(bright, 0.5)),
				LightEmission = 0, Transparency = Build.ns(0.25), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 1.8 }), w[3] + 0.06 + 0.05 * q, 1)
		end
		-- what lies there afterwards
		local patch = Build.card(job.model, CFrame.new(p + fwd * 0.5 * k + UP * (0.05 + 0.012 * i) * k) * CFrame.Angles(0, rng:NextNumber(-0.5, 0.5), 0), Vector2.one, "sand_patch", warm:Lerp(deep, 0.12), 1)
		Motion.animate(job, w[3], 0.5, Motion.outCubic, function(x: number)
			Build.cardSet(patch, Vector2.one * w[2] * (1 + 1.35 * x) * k, nil, 0)
		end)
		Motion.animate(job, job.life - 0.5, 0.45, Motion.linear, function(x: number)
			Build.cardSet(patch, nil, nil, x)
		end)
	end
	-- the last wave has gone over the target: sand runs off its head and arms in thin streams
	local top = Build.part(job.model, CFrame.new(there + UP * 3.3 * k), v3(3.4, 1.8, 2) * k, { Transparency = 1 })
	local run = Build.emitter(top, { Name = "RunOff", TextureName = "pixel", EmissionDirection = Enum.NormalId.Bottom, Speed = NumberRange.new(0.5 * k, 2 * k), Acceleration = Vector3.new(0, -26 * k, 0), Lifetime = NumberRange.new(0.35, 0.5), Size = Build.ns(0.05 * k), Color = Build.cs(bright), LightEmission = 0, Transparency = Build.ns({ 0, 0 }, { 0.85, 0 }, { 1, 1 }), ZOffset = 1.2 })
	for i = 0, 6 do
		shoot(job, run, 1.15 + 0.07 * i, Quality.count(16 - 2 * i, 5))
	end
end
Arts.SAND_TURN = 0 -- turn of a picture that stands across its way so that its top is up

local function gravity(job: Job, k: number, _here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local amber, hot, cold = rgb(255, 158, 72), rgb(255, 226, 176), rgb(112, 150, 230)
	local PULL, EMPTY, BACK = 1.05, 1.5, 1.68 -- everything falls in | nothing | it comes back
	local c = there + UP * 3.9 * k
	local tilt = CFrame.new(c) * CFrame.Angles(0.30, 0, -0.24)
	local night: Color3 = rgb(2, 2, 6)
	local ball = Build.part(job.model, CFrame.new(c), Vector3.one * 0.05, { Shape = Enum.PartType.Ball, Material = Enum.Material.Neon, Color = night, Transparency = 1 })
	local function radius(t: number): number
		if t < PULL then
			return 1.28 * Motion.outBack(seg(t, 0.12, 0.6)) * (1 + 0.02 * math.sin(t * 30)) * k
		end
		local x = seg(t, PULL, EMPTY)
		return 1.28 * (1 + 0.28 * math.sin(math.pi * math.min(1, x * 1.35)) * (if x < 0.74 then 1 else 0)) * (1 - Motion.inCubic(seg(t, EMPTY - 0.2, EMPTY))) * k
	end
	local wide, near = disc(job, "accretion", 0.55, 0.05), disc(job, "accretion", 0.55, 0.1)
	local floorDark = Build.card(job.model, CFrame.new(there + UP * 0.06 * k), Vector2.one, "glow_soft", rgb(4, 4, 14), 1)
	-- the bent light always looks at the camera
	local eye = Build.part(job.model, CFrame.new(c), Vector3.one * 0.1, { Transparency = 1 })
	local lamp = Build.light(eye, amber, 0, 22 * k)
	local rim = {} -- the ring of light sits on the ball at every moment: its size is read from the same function (the ring in the picture has the radius 0.485 of the half side)
	for i = 0, 18 do
		table.insert(rim, { i / 18, radius(0.12 + (EMPTY - 0.12) * i / 18) / 0.475 })
	end
	shoot(job, Build.emitter(eye, { Name = "Lens", TextureName = "lens_ring", Speed = NumberRange.new(0), Lifetime = NumberRange.new(EMPTY - 0.12), Color = Build.cs(hot), LightEmission = 0.7, ZOffset = 2, Size = Build.ns(table.unpack(rim)), Transparency = Build.ns(0.05) }), 0.12, 1)
	shoot(job, Build.emitter(eye, { Name = "Lines", TextureName = "pull_lines", Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.62), Size = Build.ns(5.4 * k), Color = Build.cs(cold:Lerp(hot, 0.4)), LightEmission = 0.5, Transparency = Build.ns(0.25), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.2 }), 0.3, 1)
	shoot(job, Build.emitter(eye, { Name = "Lines2", TextureName = "pull_lines", Speed = NumberRange.new(0), Rotation = NumberRange.new(70), Lifetime = NumberRange.new(0.5), Size = Build.ns(6.6 * k), Color = Build.cs(hot), LightEmission = 0.5, Transparency = Build.ns(0.1), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.2 }), PULL - 0.06, 1)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local r = radius(t)
		local seen = smooth(seg(t, 0.2, 0.6)) * (1 - seg(t, EMPTY - 0.12, EMPTY - 0.02))
		ball.Size, ball.Transparency = Vector3.one * math.max(0.05, 2 * r), if t > 0.12 and t < EMPTY then 0 else 1
		local s = t * 3 + 9 * Motion.inCubic(seg(t, PULL - 0.1, EMPTY))
		local close = 1 - 0.75 * Motion.inCubic(seg(t, PULL + 0.05, EMPTY))
		wide(tilt * CFrame.Angles(0, -s * 0.7, 0), 9.4 * k * smooth(seg(t, 0.2, 0.7)) * close, amber, 1 - 0.75 * seen)
		near(tilt * CFrame.new(0, 0.03, 0) * CFrame.Angles(0, -s * 1.25 + 2, 0), 6.3 * k * smooth(seg(t, 0.2, 0.6)) * close, hot, 1 - 0.85 * seen)
		Build.cardSet(floorDark, Vector2.one * (6 + 9 * smooth(seg(t, 0, 0.6))) * k, nil, 1 - 0.75 * smooth(seg(t, 0, 0.5)) * (1 - seg(t, BACK, BACK + 0.1)))
		lamp.Brightness = 1.1 * seen + 2.4 * math.exp(-7 * math.max(0, t - BACK)) * (if t > BACK then 1 else 0)
		return false
	end)
	-- stones: tremble, rise, circle in the plane of the disc, get long when they fall in, come back in the other direction
	for i = 1, if phone then 12 else 24 do
		local a0 = i * 2.399
		local r0 = rng:NextNumber(3.0, 5.6)
		local big = (if i % 4 == 0 then rng:NextNumber(0.75, 1.05) else rng:NextNumber(0.25, 0.55)) * k
		local shape = v3(rng:NextNumber(0.8, 1.2), rng:NextNumber(0.6, 1), rng:NextNumber(0.8, 1.2)) * big
		local grey: Color3 = rgb(96, 100, 122):Lerp(rgb(58, 60, 82), rng:NextNumber())
		local stone = Build.part(job.model, CFrame.new(there), shape, { Material = Enum.Material.Slate, Color = grey, Transparency = 1 })
		local from = there + v3(math.cos(a0) * r0 * 0.95, 0.16, math.sin(a0) * r0 * 0.75) * k
		local late, tumble = rng:NextNumber(0, 0.28), v3(rng:NextNumber(-3, 3), rng:NextNumber(-3, 3), rng:NextNumber(-3, 3))
		local back = v3(math.cos(a0 * 1.7), rng:NextNumber(-0.05, 0.8), math.sin(a0 * 1.7)).Unit * rng:NextNumber(17, 34) * k
		local ground = there.Y + big * 0.36
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < PULL + 0.42 then
				local up = Motion.outCubic(seg(t, 0.1 + late, 0.85 + late))
				local q = seg(t, PULL + late * 0.5, PULL + 0.24 + late * 0.6)
				local a = a0 + 1.15 * math.max(0, t - 0.1 - late) + 2.6 * q ^ 2
				local r = r0 * k * (1 - q ^ 1.8)
				local h = (0.35 * math.sin(a0 * 5) * (1 - q)) * k
				local p = from:Lerp(tilt * v3(math.cos(a) * r, h, math.sin(a) * r), up)
				local long = 1 + 2.4 * q ^ 2
				local pulled = CFrame.lookAt(p, c)
				local turning = CFrame.new(p) * CFrame.Angles(tumble.X * up * t, tumble.Y * up * t + a0, tumble.Z * up * t)
				stone.CFrame = if q > 0 then turning:Lerp(pulled, math.min(1, q * 2)) else turning * CFrame.new(math.sin(t * 60 + i) * 0.03 * k * (1 - up), 0, 0)
				stone.Size = v3(shape.X / math.sqrt(long), shape.Y / math.sqrt(long), shape.Z * long) * (1 - 0.6 * q ^ 3)
				stone.Transparency = if q >= 1 then 1 else 1 - math.min(1, t / 0.1)
			elseif t < BACK then
				stone.Transparency = 1
			else
				local s = t - BACK
				local way = back * (1 - math.exp(-1.6 * s)) / 1.6
				local y = math.max(ground, c.Y + way.Y - 30 * k * s * s)
				local lying = seg(s, 0.45, 0.6)
				stone.Size = shape
				stone.CFrame = CFrame.new(c.X + way.X, y, c.Z + way.Z) * CFrame.Angles(tumble.X * 2.5 * s * (1 - lying * 0.9), tumble.Y * s, tumble.Z * 2.5 * s * (1 - lying * 0.9))
				stone.Transparency = seg(t, j.life - 0.3, j.life - 0.02)
			end
			return false
		end)
	end
	-- back: a point, one flat ring in the plane of the disc, one on the floor, dust, and the floor is broken
	shoot(job, Build.emitter(eye, { Name = "Point", TextureName = "glint_star4", Speed = NumberRange.new(0), Lifetime = NumberRange.new(BACK - EMPTY + 0.12), Size = Build.ns({ 0, 0 }, { 0.3, 0.7 * k }, { 0.6, 0.35 * k }, { 0.75, 3.2 * k }, { 1, 0 }), Color = Build.cs(hot), LightEmission = 0.8, Transparency = Build.ns(0), ZOffset = 1 }), EMPTY, 1)
	local ring, low, crack = disc(job, "ring_wave", 0.5, 0.2), disc(job, "ring_wind", 0.4, 0.2), Build.card(job.model, CFrame.new(there + UP * 0.08 * k) * CFrame.Angles(0, 1, 0), Vector2.one, "crack_web", rgb(20, 18, 34), 1)
	Motion.animate(job, BACK, 0.55, Motion.outCubic, function(x: number)
		local tr = if x >= 1 then 1 else 0.05 + 0.95 * x ^ 2
		ring(tilt, (2 + 15 * x) * k, amber:Lerp(hot, 1 - x), tr)
		low(CFrame.new(there + UP * 0.1 * k) * CFrame.Angles(0, x, 0), (3 + 13 * x) * k, hot, tr)
		Build.cardSet(crack, Vector2.one * (5 + 5 * x) * k, nil, 0.1)
	end)
	Motion.animate(job, job.life - 0.4, 0.38, Motion.linear, function(x: number)
		Build.cardSet(crack, nil, nil, 0.1 + 0.9 * x)
	end)
	-- light that was swallowed comes out again, and the dust of the floor rolls away in a closed ring
	shoot(job, Build.emitter(eye, { Name = "Sparks", TextureName = "spark_streak", Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(-90), Speed = NumberRange.new(24 * k, 62 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4.5, Lifetime = NumberRange.new(0.25, 0.6), Size = Build.ns({ 0, 1.5 * k, 0.6 * k }, { 1, 0.2 * k }), Color = Build.cs({ 0, hot }, { 1, amber }), LightEmission = 0.6, Transparency = Build.ns(0), ZOffset = 0.6 }), BACK, Quality.count(34, 14))
	local M = if phone then 7 else 15
	for i = 1, M do
		local a = i / M * 6.283
		local out = v3(math.cos(a), 0.05, math.sin(a))
		local size = rng:NextNumber(1.3, 2)
		local at = there + (out * 1.4 + UP * (0.35 * size + 0.1)) * k
		local h = Build.part(job.model, CFrame.lookAt(at, at + out), Vector3.one * 0.1, { Transparency = 1 })
		shoot(job, Build.emitter(h, { Name = "Dust", TextureName = if i % 2 == 0 then "smoke_curl_a" else "smoke_curl_b", EmissionDirection = Enum.NormalId.Front, Speed = NumberRange.new(rng:NextNumber(17, 23) * k), Drag = 3.4, Lifetime = NumberRange.new(rng:NextNumber(0.7, 1)), Rotation = NumberRange.new(a * 57), Size = Build.ns({ 0, size * 1.3 * k }, { 0.25, size * k }, { 1, size * k }), Color = Build.cs({ 0, rgb(236, 196, 160) }, { 0.3, rgb(140, 138, 168) }, { 1, rgb(104, 110, 148) }), LightEmission = 0,
			Transparency = Build.ns({ 0, 0.05 }, { 0.5, 0.05 }, { 0.76, 1 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.3 }), BACK + 0.01 * (i % 3), 1)
	end
end

local function light(job: Job, k: number, _here: Vector3, there: Vector3, phone: boolean, rng: Random)
	local cream, gold, sky = rgb(255, 240, 206), rgb(255, 200, 104), rgb(176, 206, 255)
	local GO = 0.62 -- the big shaft arrives
	local END = job.life - 0.75
	-- the seal is drawn first: outer ring, then it grows bright when the light arrives
	local seal, runes = disc(job, "seal_dawn", 0.45, 0.05), disc(job, "ring_runes", 0.45, 0.06)
	local pool = Build.card(job.model, CFrame.new(there + UP * 0.05 * k), Vector2.one, "glow_soft", gold, 1)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local on = smooth(seg(t, 0, 0.35)) * (1 - seg(t, END + 0.25, END + 0.7))
		local lit = 0.42 + 0.5 * smooth(seg(t, GO - 0.05, GO + 0.1))
		seal(CFrame.new(there + UP * 0.08 * k) * CFrame.Angles(0, 0.9 - 0.9 * Motion.outCubic(seg(t, 0, 0.7)) + 0.12 * t, 0), 9.4 * k * (0.55 + 0.45 * Motion.outCubic(seg(t, 0, 0.45))), gold:Lerp(cream, 0.35 * lit), 1 - on * lit)
		if not phone then
			runes(CFrame.new(there + UP * 0.1 * k) * CFrame.Angles(0, -0.35 * t, 0), 12.2 * k * (0.6 + 0.4 * Motion.outCubic(seg(t, 0.1, 0.6))), gold, 1 - 0.55 * on * lit)
		end
		Build.cardSet(pool, Vector2.one * 13 * k, nil, 1 - 0.42 * on * smooth(seg(t, GO - 0.05, GO + 0.15)))
		return false
	end)
	-- shafts: thin ones first, around, then the big one. Each one is a picture with clear edges, laid over the scene instead of added to it: it keeps its colour
	local eye = Build.anchor(job.model, CFrame.identity)
	local S: { { number } } = { { -2.7, 1.1, 1.7, 0.30 }, { 2.4, -1.4, 1.5, 0.38 }, { -1.1, -2.2, 1.9, 0.46 }, { 3.6, 1.6, 1.2, 0.54 }, { 0, 0, 4.7, GO }, { -4.3, -1.2, 1.0, 0.72 }, { 4.9, 2.4, 1.1, 0.8 } }
	for i, s in S do
		if phone and i > 5 then
			break
		end
		local foot = there + v3(s[1], 0.1, s[2]) * k
		local top = foot + v3(-4.4, 17, -1.6) * k
		local a, b = Build.attachment(eye, CFrame.new(top)), Build.attachment(eye, CFrame.new(foot))
		local main = i == 5
		local beam = Build.beam(eye, a, b, { TextureName = "shaft", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, Segments = 1, LightEmission = if main then 0.6 else 0.5, Color = Build.cs(gold:Lerp(cream, if main then 0.6 else 0.35)), ZOffset = if main then -2.2 elseif s[2] > 0 then 1.5 else -0.2 * i, Enabled = false })
		Runner.every(job, function(j: Job): boolean?
			local t = j.t - s[4]
			local off = seg(j.t, END - 0.1 + 0.05 * i, END + 0.3 + 0.05 * i)
			local w = s[3] * (0.12 + 0.88 * Motion.outBack(seg(t, 0, 0.16))) * (1 - 0.85 * smooth(off)) * (1 + 0.035 * math.sin(j.t * 4 + i))
			beam.Enabled = t > 0 and off < 1
			beam.Width0, beam.Width1 = w * 0.9 * k, w * 1.15 * k
			beam.Transparency = NumberSequence.new(math.clamp((if main then 0.02 else 0.22) + 0.06 * math.sin(j.t * 3.1 + i * 2) + smooth(off), 0, 1))
			-- the light comes down (the big one stands behind the figure, otherwise it cuts through it): the lower end runs to the floor in a tenth of a second
			b.CFrame = CFrame.new(top:Lerp(foot, Motion.outCubic(seg(t, 0, 0.11))) + v3(0.12 * math.sin(j.t * 0.9 + i), 0, 0) * k)
			return false
		end)
		if not main and not phone then -- a small ring where a thin shaft meets the floor
			local r = disc(job, "ring_wave", 0.4, 0.1)
			Motion.animate(job, s[4] + 0.1, 0.4, Motion.outCubic, function(x: number)
				r(CFrame.new(foot), (0.5 + 3 * x) * k, gold, if x >= 1 then 1 else 0.3 + 0.7 * x)
			end)
		end
	end
	local ring, soft = disc(job, "ring_wave", 0.45, 0.12), disc(job, "ring_wind", 0.3, 0.13)
	Motion.animate(job, GO + 0.09, 0.8, Motion.outCubic, function(x: number)
		local tr = if x >= 1 then 1 else 0.1 + 0.9 * x ^ 1.6
		ring(CFrame.new(there + UP * 0.12 * k), (3 + 14 * x) * k, cream, tr)
		soft(CFrame.new(there + UP * 0.14 * k) * CFrame.Angles(0, 0.6 * x, 0), (2 + 10 * x) * k, sky, tr)
	end)
	local lampHolder = Build.anchor(job.model, CFrame.new(there + UP * 4 * k))
	local lamp = Build.light(lampHolder, gold, 0, 20 * k)
	Motion.animate(job, GO, job.life - GO - 0.1, Motion.linear, function(x: number)
		lamp.Brightness = 1.5 * math.min(1, x * 12) * (1 - smooth(seg(x, 0.62, 1)))
	end)
	-- motes rise slowly inside the light
	local low = Build.part(job.model, CFrame.new(there + UP * 1.2 * k), v3(6, 2, 5) * k, { Transparency = 1 })
	local motes = Build.emitter(low, { Name = "Motes", TextureName = "disc_glow", Speed = NumberRange.new(0.8 * k, 2.4 * k), SpreadAngle = Vector2.new(20, 20), Lifetime = NumberRange.new(0.9, 1.7), Size = Build.ns({ 0, 0 }, { 0.2, 0.17 * k, 0.07 * k }, { 1, 0 }), Color = Build.cs(cream), LightEmission = 0.6, Transparency = Build.ns({ 0, 1 }, { 0.2, 0.1 }, { 1, 1 }), ZOffset = 0.8 })
	for i = 0, 5 do
		shoot(job, motes, GO + 0.1 + 0.2 * i, Quality.count(8, 3))
	end
	-- feathers: they do not fall, they swing. Slow in the turn, fast through the middle, always the broad side to the air
	for i = 1, if phone then 6 else 13 do
		local size = rng:NextNumber(1.3, 2.1) * k
		local card = Build.card(job.model, CFrame.new(there), Vector2.new(size, size), "feather", if i % 4 == 0 then rgb(255, 232, 188) else rgb(250, 248, 255), 1)
		local a = i * 2.399
		local p0 = there + v3(math.cos(a) * (1.1 + 0.27 * i), rng:NextNumber(6.5, 10.5), math.sin(a) * (0.8 + 0.2 * i)) * k
		local born, slow = GO + rng:NextNumber(-0.05, 0.4), rng:NextNumber(3.3, 4.6)
		local ph, big, face = rng:NextNumber(0, 6.28), rng:NextNumber(0.6, 1.2), rng:NextNumber(0, 6.28)
		Runner.every(job, function(j: Job): boolean?
			local t = math.max(0, j.t - born)
			local s = t * 3.1 + ph
			local y = p0.Y - slow * k * t - 0.28 * k * math.cos(2 * s)
			local floor = there.Y + 0.09 * k
			local lies = y <= floor
			local sw = if lies then 0 else 1
			local at = CFrame.new(p0.X + big * k * math.sin(s), math.max(y, floor), p0.Z + 0.4 * big * k * math.cos(s * 0.7))
			Build.cardMove(card, at * CFrame.Angles(0, face, 0) * CFrame.Angles(0.95 * sw, 0, 0.75 * math.cos(s) * sw))
			Build.cardSet(card, nil, nil, math.max(1 - math.min(1, t / 0.25), seg(j.t, j.life - 0.45, j.life - 0.03)))
			return false
		end)
	end
end

local KINDS: { [string]: (Job, number, Vector3, Vector3, boolean, Random) -> () } = { smoke = smoke, wind = wind, cloth = cloth, sand = sand, gravity = gravity, light = light }

function Arts.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local fwd = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local here = cf.Position
	local there: Vector3 = ctx.target or here + fwd * 9 * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude < 3 * k then -- too close: keep the direction, otherwise the way has no length
		there = here + (if flat.Magnitude > 0.1 then flat.Unit else fwd) * 3 * k
	end
	KINDS[kind](job, k, here, v3(there.X, here.Y, there.Z), not Quality.allows(2), Random.new(ctx.seed or 5))
	Sounds.at(job, 0, "art_" .. kind, Build.anchor(job.model, CFrame.new((if kind == "smoke" or kind == "cloth" then here else there) + UP * 2 * k)), 1, 160 * k)
end

return Arts
