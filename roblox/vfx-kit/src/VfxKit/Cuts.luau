--!strict
-- Cuts: sword cuts of different KINDS, each with its own material and its own way to end. Not one look in three colours.
--   water = a running wave: heavy body, foam crest, drops that fall, splash on the floor
--   ink   = a brush stroke: the thin line of the blade first, then the stroke, dry bristles, blots. No glow at all, reads by day
--   prism = solid crystals that grow out of the cut one after the other, stand, and break
-- ctx.cf = feet of the attacker, LookVector = towards the target. The cut runs from behind the head, over the top, down to the floor in front.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Sounds = require(script.Parent.Sounds)
local Textures = require(script.Parent.Textures)
type Job = Runner.Job

local rgb = Color3.fromRGB
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local ACROSS, ALONG = Enum.ParticleOrientation.VelocityPerpendicular, Enum.ParticleOrientation.VelocityParallel
local FROM, TO = math.rad(126), math.rad(-78) -- angle of the blade: 90 = straight up, 0 = forward

local Cuts = {}
Cuts.LIFE = { water = 1.5, ink = 1.7, prism = 1.7 }

function Cuts.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local phone = not Quality.allows(2)
	local rng = Random.new(ctx.seed or 5)
	local fwd = Vector3.new(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local side = fwd:Cross(Vector3.yAxis)
	local mid = cf.Position + (fwd * 0.9 + Vector3.new(0, 3.1, 0)) * k
	local end_ = cf.Position + (fwd * 3.6 + Vector3.new(0, 0.12, 0)) * k -- where the blade meets the floor

	-- a holder whose top looks along the axis of the cut; lean tips the plane, so two layers never lie in one another
	local function plane(lean: number, out: number): Part
		local n = (side + Vector3.yAxis * lean).Unit
		local x = n:Cross(fwd).Unit
		return Build.part(job.model, CFrame.fromMatrix(mid + side * out * k, x, n), Vector3.one * 0.1, { Transparency = 1 })
	end
	local function sheet(holder: Part, name: string, size: number, life: number, tint: ColorSequence, more: { [string]: any }): ParticleEmitter
		local e = Build.emitter(holder, { Name = name, TextureName = name, Orientation = ACROSS, Speed = NumberRange.new(0.02), Lifetime = NumberRange.new(life), Rotation = NumberRange.new(66), Size = Build.ns(size * k), Color = tint,
			LightEmission = 0, Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE })
		for key, v in more do
			(e :: any)[key] = v
		end
		return e
	end
	local function shoot(e: ParticleEmitter, at: number, n: number)
		Runner.at(job, at, function()
			e:Emit(n)
		end)
	end
	local function arc(a: number, r: number): Vector3
		return mid + (fwd * math.cos(a) + Vector3.yAxis * math.sin(a)) * r * k
	end

	if kind == "water" then
		local deep, sea, light, foam = rgb(18, 74, 138), rgb(34, 150, 214), rgb(120, 222, 246), rgb(244, 253, 255)
		-- three waves on top of each other: a dark one behind, the big one, a small bright one in front that runs a little later
		shoot(sheet(plane(0.12, -0.7), "cut_water_body", 7.9, 0.86, Build.cs({ 0, deep }, { 1, deep }), {}), 0, 1)
		local main = plane(0.05, 0)
		shoot(sheet(main, "cut_water_body", 7.3, 0.82, Build.cs({ 0, light }, { 0.35, sea:Lerp(light, 0.5) }, { 1, sea }), { ZOffset = 1.2 }), 0, 1)
		shoot(sheet(main, "cut_water_foam", 7.3, 0.82, Build.cs(foam), { ZOffset = 1.3, LightEmission = 0.25 }), 0, 1)
		if not phone then
			local front = plane(-0.14, 0.8)
			shoot(sheet(front, "cut_water_body", 5.1, 0.74, Build.cs({ 0, rgb(176, 240, 252) }, { 1, rgb(110, 214, 244) }), { ZOffset = 1.5, Rotation = NumberRange.new(52) }), 0.05, 1)
			shoot(sheet(front, "cut_water_foam", 5.1, 0.74, Build.cs(foam), { ZOffset = 1.6, Rotation = NumberRange.new(52), LightEmission = 0.25 }), 0.05, 1)
		end
		-- drops leave the crest in the direction of the blade
		for i = 1, (if phone then 4 else 7) do
			local x = i / (if phone then 4 else 7)
			local a = FROM + (TO - FROM) * x
			local along = fwd * math.sin(a) - Vector3.yAxis * math.cos(a)
			local out = fwd * math.cos(a) + Vector3.yAxis * math.sin(a)
			local p = arc(a, 5.4)
			local holder = Build.part(job.model, CFrame.lookAt(p, p + along * 1.4 + out), Vector3.one * 0.6 * k, { Transparency = 1 })
			shoot(Build.emitter(holder, { Name = "Drops", TextureName = "drop_long", EmissionDirection = Enum.NormalId.Front, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(9 * k, 24 * k), SpreadAngle = Vector2.new(26, 26), Acceleration = Vector3.new(0, -58 * k, 0), Drag = 0.6,
				Lifetime = NumberRange.new(0.4, 0.8), Size = Build.ns({ 0, 0.6 * k, 0.2 * k }, { 0.7, 0.42 * k, 0.12 * k }, { 1, 0 }), Color = Build.cs({ 0, foam }, { 1, light }), LightEmission = 0.3, Transparency = Build.ns(0.05), ZOffset = 0.7 }), 0.02 + 0.17 * x ^ 1.5, 5)
		end
		-- the wave lands: crown, ring, wet spot
		local low = Build.part(job.model, CFrame.new(end_), Vector3.new(2, 0.1, 2) * k, { Transparency = 1 })
		shoot(Build.emitter(low, { Name = "Splash", TextureName = "drop_long", Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(12 * k, 27 * k), SpreadAngle = Vector2.new(48, 48), Acceleration = Vector3.new(0, -70 * k, 0), Lifetime = NumberRange.new(0.35, 0.7),
			Size = Build.ns({ 0, 0.75 * k, 0.25 * k }, { 1, 0.1 * k }), Color = Build.cs({ 0, foam }, { 1, light }), LightEmission = 0.3, Transparency = Build.ns(0.05), ZOffset = 0.4 }), 0.18, Quality.count(22, 9))
		local ring = Build.glowCard(job.model, CFrame.new(end_), "ring_wave", light, 0.1)
		local wind = Build.glowCard(job.model, CFrame.new(end_ + Vector3.new(0, 0.05, 0)) * CFrame.Angles(0, 1, 0), "ring_wind", foam, 0.12)
		Motion.animate(job, 0.18, 0.6, Motion.outCubic, function(x: number)
			ring((2 + 12 * x) * k, if x >= 1 then 1 else 0.1 + 0.9 * x ^ 2)
			wind((1.5 + 8 * x) * k, if x >= 1 then 1 else 0.05 + 0.95 * x ^ 1.6)
		end)
	elseif kind == "ink" then
		local ink, blood = rgb(18, 15, 22), rgb(224, 26, 44)
		-- first only the line of the blade, two pictures later the stroke. Turned so far back that its torn end stops just above the floor: a stroke that runs into the floor is cut off in a straight line
		local line = plane(0.03, 0.1)
		shoot(sheet(line, "cut_ink_edge", 7.6, 0.95, Build.cs(blood), { Rotation = NumberRange.new(22), ZOffset = 1.4, LightEmission = 0.2 }), 0, 1)
		shoot(sheet(plane(0.03, 0), "cut_ink_body", 7.6, 1.05, Build.cs(ink), { Rotation = NumberRange.new(22), ZOffset = 1.2 }), 0.04, 1)
		if not phone then
			shoot(sheet(plane(0.16, -0.9), "cut_ink_body", 6.3, 0.9, Build.cs(ink:Lerp(rgb(120, 116, 128), 0.45)), { Rotation = NumberRange.new(34) }), 0.08, 1) -- a paler, half dry stroke behind
		end
		-- thrown ink: long drops that go straight with the blade, then hang and fall
		for i = 1, (if phone then 2 else 4) do
			local a = TO + math.rad(18 + 22 * i)
			local along = fwd * math.sin(a) - Vector3.yAxis * math.cos(a)
			local p = arc(a, 5.2)
			local holder = Build.part(job.model, CFrame.lookAt(p, p + along * 1.2 + fwd * 0.8), Vector3.one * 0.5 * k, { Transparency = 1 })
			shoot(Build.emitter(holder, { Name = "Thrown", TextureName = "drop_long", EmissionDirection = Enum.NormalId.Front, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(10 * k, 34 * k), SpreadAngle = Vector2.new(16, 16), Drag = 3.4, Acceleration = Vector3.new(0, -26 * k, 0),
				Lifetime = NumberRange.new(0.35, 0.8), Size = Build.ns({ 0, 0.6 * k, 0.3 * k }, { 0.5, 0.34 * k, 0.12 * k }, { 1, 0 }), Color = Build.cs(ink), LightEmission = 0, Transparency = Build.ns(0), ZOffset = 0.5 }), 0.16 - 0.025 * i, 5)
		end
		-- blots stay on the floor and dry
		for i = 1, 3 do
			local at = end_ + (fwd * ({ 0, 2.6, -1.6 })[i] + side * ({ 0, 1.3, 1.9 })[i] + Vector3.new(0, 0.02 * i, 0)) * k
			local size = ({ 7.4, 2.8, 2 })[i] * k
			local blot = Build.card(job.model, CFrame.new(at) * CFrame.Angles(0, rng:NextNumber(0, 6), 0), Vector2.one * size, "ink_splat", ink, 1)
			Motion.animate(job, 0.07 + 0.05 * i, 0.1, Motion.outCubic, function(x: number)
				Build.cardSet(blot, Vector2.one * size * (0.55 + 0.45 * x), nil, 0)
			end)
			Motion.animate(job, job.life - 0.6, 0.5, Motion.linear, function(x: number)
				Build.cardSet(blot, nil, nil, x)
			end)
		end
	else
		local a0, a1, a2 = rgb(255, 236, 250), rgb(255, 104, 196), rgb(96, 84, 255)
		local n = if phone then 9 else 15
		-- the cut itself: a hair-thin line of light that is there at once
		local points: { Attachment } = {}
		local holder = Build.anchor(job.model, CFrame.identity)
		local PTS = if phone then 14 else 24
		for i = 0, PTS do
			local p = Build.attachment(holder)
			p.Position = arc(FROM + (TO - FROM) * i / PTS, 4.7)
			points[i + 1] = p
		end
		for i = 1, PTS do
			local w0 = 0.75 * math.max(0, math.sin(math.pi * (i - 1) / PTS)) ^ 0.7 * k
			local w1 = 0.75 * math.max(0, math.sin(math.pi * i / PTS)) ^ 0.7 * k
			for _, layer in { { tint = a1, w = 2.6, tex = "soft_band", z = 0.1 }, { tint = a0, w = 0.5, tex = "", z = 0.2 } } do
				local b = Build.beam(holder, points[i], points[i + 1], { Color = Build.cs(layer.tint), Width0 = w0 * layer.w, Width1 = w1 * layer.w, Segments = 1, LightEmission = 1, Brightness = 1.6, ZOffset = layer.z, Enabled = false, Transparency = Build.ns(0) })
				if layer.tex ~= "" then
					b.Texture = Textures.get(layer.tex)
				end
				Runner.at(job, 0.075 * i / PTS, function()
					b.Enabled = true
				end)
				Motion.animate(job, 0.1 + 0.08 * i / PTS, 0.26, Motion.linear, function(x: number)
					b.Width0 = w0 * layer.w * (1 - x)
					b.Width1 = w1 * layer.w * (1 - x)
					b.Enabled = x < 1
				end)
			end
		end
		-- crystals: big in the middle of the cut, thin at both ends, leaning with the blade
		local broke = 0.62
		for i = 1, n do
			local x = (i - 0.5) / n
			local a = FROM + (TO - FROM) * x
			local out = (fwd * math.cos(a) + Vector3.yAxis * math.sin(a))
			local along = (fwd * math.sin(a) - Vector3.yAxis * math.cos(a))
			local up = (out + along * 0.55 + side * rng:NextNumber(-0.42, 0.42)).Unit
			local bell = math.sin(math.pi * math.min(1, x * 0.95 + 0.08)) ^ 0.8
			local tall = (0.9 + 3.6 * bell) * rng:NextNumber(0.7, 1.15) * (if i % 2 == 0 then 0.62 else 1) * k
			local thick = tall * rng:NextNumber(0.24, 0.34)
			local tone = a1:Lerp(a2, math.clamp(x + rng:NextNumber(-0.2, 0.2), 0, 1))
			local set = Build.spike(job.model, CFrame.fromMatrix(arc(a, 4.1), up:Cross(side).Unit, up), tone:Lerp(rgb(255, 250, 255), 0.92), tone:Lerp(rgb(96, 34, 176), 0.35))
			local foot = if i % 2 == 1 and not phone then Build.spike(job.model, CFrame.fromMatrix(arc(a, 4.1), up:Cross(side).Unit, -up), tone:Lerp(a0, 0.7), tone:Lerp(rgb(96, 34, 176), 0.5)) else nil -- short point on the inner side: a crystal, not a cone with a flat end
			local start = 0.03 + 0.17 * x
			Motion.animate(job, start, 0.16, Motion.outBack, function(q: number)
				set(thick * math.min(1, q * 1.2), tall * q, 0.06)
				if foot then
					foot(thick * math.min(1, q * 1.2), tall * 0.2 * q, 0.06)
				end
			end)
			local gone = broke + 0.09 * x
			Motion.animate(job, gone, 0.1, Motion.linear, function(q: number)
				local fade = if q >= 1 then 1 else 0.06 + 0.8 * q
				set(thick * (1 - 0.6 * q), tall * (1 - 0.25 * q), fade)
				if foot then
					foot(thick * (1 - 0.6 * q), tall * 0.2, fade)
				end
			end)
			-- the pieces: solid splinters that spin, fall and lie for a moment
			for _ = 1, (if phone or i % 2 == 0 then 1 else 2) do
				local from = arc(a, 4.1) + up * tall * rng:NextNumber(0.3, 0.8)
				local v = (out * rng:NextNumber(4, 13) + along * rng:NextNumber(2, 10) + side * rng:NextNumber(-7, 7)) * k
				local g = 62 * k
				local land = (v.Y + math.sqrt(v.Y * v.Y + 2 * g * math.max(0.02, from.Y - cf.Position.Y - 0.12 * k))) / g
				local s = thick * rng:NextNumber(0.35, 0.7)
				local pale: Color3 = tone:Lerp(a0, rng:NextNumber(0.2, 0.8))
				local piece = Build.part(job.model, CFrame.new(from), Vector3.new(s * 0.5, s * 1.7, s * 0.7), { Shape = Enum.PartType.Wedge, Material = Enum.Material.SmoothPlastic, Color = pale, Transparency = 1 })
				local axis = Vector3.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1) + 0.01).Unit
				local spin = rng:NextNumber(6, 15)
				local full = job.life - gone - 0.06
				Motion.animate(job, gone, full, Motion.linear, function(q: number)
					local t = math.min(q * full, land)
					piece.CFrame = CFrame.new(from + v * t - Vector3.new(0, 0.5 * g * t * t, 0)) * CFrame.fromAxisAngle(axis, spin * t)
					piece.Transparency = if q >= 1 then 1 else 0.05 + 0.95 * math.clamp((q - 0.75) / 0.25, 0, 1)
				end)
			end
			if i % 3 == 2 then
				local tip = Build.part(job.model, CFrame.new(arc(a, 4.1) + up * tall), Vector3.one * 0.1, { Transparency = 1 })
				local glint = Build.emitter(tip, { Name = "Glint", TextureName = "glint_star4", Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.24), LightEmission = 1, Brightness = 2, ZOffset = 1, Size = Build.ns({ 0, 0 }, { 0.35, 1.5 * k }, { 1, 0 }), Color = Build.cs(a0), Transparency = Build.ns(0) })
				shoot(glint, start + 0.13, 1)
				shoot(glint, gone, 1)
			end
		end
		local light = Build.light(plane(0, 0), a1, 0, 18 * k)
		Motion.animate(job, 0, job.life - 0.1, Motion.linear, function(x: number)
			local t = x * (job.life - 0.1)
			light.Brightness = if t < broke then 0.75 * math.min(1, t / 0.08) else 0.75 * math.max(0, 1 - (t - broke) / 0.6)
		end)
	end
	Sounds.at(job, 0, "cut_" .. kind, plane(0, 0), 1, 110 * k)
end

return Cuts
