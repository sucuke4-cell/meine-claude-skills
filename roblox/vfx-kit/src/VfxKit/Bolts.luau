--!strict
-- Bolts: lightning of different KINDS.
--   sky  = drawn by hand: thick angular splinters with a deep warm rim, golden, one strike from above; four shapes, then it tears into pieces
--   arc  = real current: thin crawling strands that jump from point to point, sag, spit sparks (ctx.points = 2 to 4 places)
--   black = out of the floor: thorns of black lightning with a red rim, dark on light, reads in full daylight
-- Never more than 3 bright jumps per second: shapes change, but the light does not go off and on.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Sounds = require(script.Parent.Sounds)
local Lightning = require(script.Parent.Lightning)
type Job = Runner.Job

local rgb = Color3.fromRGB
local ALONG = Enum.ParticleOrientation.VelocityParallel

local Bolts = {}
Bolts.LIFE = { sky = 2.4, arc = 2, black = 2.2 }
Bolts.HIT = { sky = 0.42, arc = 0.1, black = 0.42 } -- seconds until it hurts

function Bolts.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local at = cf.Position
	local phone = not Quality.allows(2)
	local rng = Random.new(ctx.seed or 5)
	local base = Build.part(job.model, CFrame.new(at + Vector3.new(0, 0.3 * k, 0)), Vector3.one * 0.4 * k, { Transparency = 1 })
	local function shoot(e: ParticleEmitter, when: number, n: number)
		Runner.at(job, when, function()
			e:Emit(n)
		end)
	end
	local function sparks(holder: Part, tint: Color3, hot: Color3, size: number, speed: number, spread: number): ParticleEmitter
		return Build.emitter(holder, { Name = "Sparks", TextureName = "drop_long", Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(speed * 0.35 * k, speed * k), SpreadAngle = Vector2.new(spread, spread), Drag = 1.6, Acceleration = Vector3.new(0, -62 * k, 0),
			Lifetime = NumberRange.new(0.3, 0.75), Size = Build.ns({ 0, size * k, size * 0.5 * k }, { 1, 0 }), Color = Build.cs({ 0, hot }, { 0.5, tint }, { 1, tint }), LightEmission = 0.8, Brightness = 1.5, Transparency = Build.ns(0), ZOffset = 0.5 })
	end

	if kind == "sky" then
		local gold, amber, ink, white = rgb(255, 206, 44), rgb(255, 146, 20), rgb(30, 16, 44), rgb(255, 252, 232)
		local T = Bolts.HIT.sky
		-- warning: a ring closes on the place, small sparks jump up
		local ring = Build.glowCard(job.model, CFrame.new(at + Vector3.new(0, 0.1, 0)), "ring_line", gold, 0.1)
		Motion.animate(job, 0, T, Motion.inCubic, function(x: number)
			ring((13 - 9 * x) * k, if x >= 1 then 1 else 0.55 - 0.45 * x)
		end)
		shoot(sparks(base, amber, white, 0.22, 17, 26), 0.12, 6)
		shoot(sparks(base, amber, white, 0.28, 24, 20), 0.28, 8)
		-- the strike: a tall card that always faces the camera, foot on the place
		local tall = 40 * k
		local card = Build.part(job.model, CFrame.new(at + Vector3.new(0, tall / 2 - 0.4 * k, 0)), Vector3.one * 0.1, { Transparency = 1 })
		local function bolt(name: string, when: number, life: number, tint: Color3, z: number, glow: number, bright: number)
			shoot(Build.emitter(card, { Name = name, TextureName = name, Orientation = Enum.ParticleOrientation.FacingCameraWorldUp, Speed = NumberRange.new(0), Lifetime = NumberRange.new(life), Size = Build.ns(tall / 2), Color = Build.cs(tint), Transparency = Build.ns(0),
				LightEmission = glow, Brightness = bright, ZOffset = z, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = Enum.ParticleFlipbookMode.OneShot }), when, 1)
		end
		bolt("bolt_drawn_body_a", T, 0.32, gold, 1, 0, 1.25)
		bolt("bolt_drawn_core_a", T, 0.32, white, 1.4, 0.6, 1.6)
		bolt("bolt_drawn_body_b", T + 0.32, 0.4, amber, 1, 0, 1.15)
		bolt("bolt_drawn_core_b", T + 0.32, 0.3, white, 1.4, 0.4, 1.3)
		-- the place that is hit
		local glow = Build.glowCard(job.model, CFrame.new(at + Vector3.new(0, 0.12, 0)), "ring_spikes", gold, 0.3)
		local wave = Build.glowCard(job.model, CFrame.new(at + Vector3.new(0, 0.16, 0)), "ring_wave", amber, 0.2)
		Motion.animate(job, T, 0.5, Motion.outCubic, function(x: number)
			glow((5 + 13 * x) * k, if x >= 1 then 1 else x ^ 2)
			wave((3 + 23 * x) * k, if x >= 1 then 1 else 0.1 + 0.9 * x ^ 1.6)
		end)
		local star = Build.emitter(base, { Name = "Star", TextureName = "star_uneven", Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.3), Rotation = NumberRange.new(20), Size = Build.ns({ 0, 7.5 * k }, { 0.25, 6 * k }, { 1, 0.5 * k }), Color = Build.cs(white), Transparency = Build.ns(0), LightEmission = 0.5, Brightness = 1.4, ZOffset = 1.8 })
		shoot(star, T, 1)
		shoot(sparks(base, gold, white, 0.5, 58, 62), T, Quality.count(26, 10))
		-- black cracks with a glowing heart that cools down
		local burnt = Build.card(job.model, CFrame.new(at + Vector3.new(0, 0.05, 0)), Vector2.one * 13 * k, "crack_web", ink, 1)
		local heat = Build.glowCard(job.model, CFrame.new(at + Vector3.new(0, 0.08, 0)), "crack_web", amber, 0.05)
		Motion.animate(job, T, 0.12, Motion.outCubic, function(x: number)
			Build.cardSet(burnt, Vector2.one * (5 + 8 * x) * k, nil, 0.05)
		end)
		Motion.animate(job, T, job.life - T - 0.35, Motion.linear, function(x: number)
			heat(12.6 * k, if x >= 1 then 1 else 0.1 + 0.9 * x ^ 0.6)
		end)
		Motion.animate(job, job.life - 0.5, 0.45, Motion.linear, function(x: number)
			Build.cardSet(burnt, nil, nil, 0.05 + 0.95 * x)
		end)
		-- stones break out of the floor, solid, low-poly
		for i = 1, (if phone then 6 else 12) do
			local a = i * 2.4 + rng:NextNumber(-0.3, 0.3)
			local out = Vector3.new(math.cos(a), 0, math.sin(a))
			local v = (out * rng:NextNumber(7, 18) + Vector3.yAxis * rng:NextNumber(16, 34)) * k
			local g, s = 78 * k, rng:NextNumber(0.55, 1.7) * k
			local from = at + out * rng:NextNumber(0.6, 1.8) * k + Vector3.new(0, s * 0.4, 0)
			local land = 2 * v.Y / g
			local stone: Color3 = rgb(84, 82, 104):Lerp(rgb(132, 126, 146), rng:NextNumber())
			local rock = Build.part(job.model, CFrame.new(from), Vector3.new(s, s * 0.75, s * 0.85), { Shape = Enum.PartType.Wedge, Material = Enum.Material.SmoothPlastic, Color = stone, Transparency = 1 })
			local axis = Vector3.new(rng:NextNumber(-1, 1), 0.2, rng:NextNumber(-1, 1)).Unit
			local spin, full = rng:NextNumber(5, 13), job.life - T - 0.05
			Motion.animate(job, T, full, Motion.linear, function(x: number)
				local t = math.min(x * full, land)
				rock.CFrame = CFrame.new(from + v * t - Vector3.new(0, 0.5 * g * t * t, 0)) * CFrame.fromAxisAngle(axis, spin * t)
				rock.Transparency = if x >= 1 then 1 else math.clamp((x - 0.8) / 0.2, 0, 1)
			end)
		end
		local light = Build.light(base, gold, 0, 34 * k)
		Motion.animate(job, T, 0.9, Motion.linear, function(x: number)
			light.Brightness = if x >= 1 then 0 else 4 * (1 - x) ^ 1.5
		end)
	elseif kind == "arc" then
		local blue, violet, hot = rgb(70, 150, 255), rgb(150, 96, 255), rgb(232, 246, 255)
		local points: { Vector3 } = ctx.points or { at + Vector3.new(0, 3, 0), at + cf.LookVector * 9 + Vector3.new(0, 4, 0) }
		local spans = math.min(3, #points - 1)
		local STOP = 1.45
		for s = 1, spans do
			local a, b = points[s], points[s + 1]
			local start = 0.1 + 0.13 * (s - 1)
			local len = (b - a).Magnitude
			local strands = if phone then 2 else 4
			for i = 1, strands do
				local main = i == 1
				local bolt = Lightning.new(job.model, (if phone then 9 elseif main then 16 else 12), if i % 2 == 1 then blue else violet, (if main then 0.5 else 0.2) * k, nil, hot, true)
				local nextShape, sag = 0, rng:NextNumber(-0.16, 0.16)
				-- every strand burns in its own spells: the main one nearly always, thin ones jump on and off
				Runner.every(job, function(j: Job): boolean?
					local t = j.t - start - (if main then 0 else 0.05 * i)
					if t < 0 then
						return false
					end
					if j.t > STOP + 0.06 * i then
						Lightning.show(bolt, false)
						return true
					end
					if j.t >= nextShape then
						nextShape = j.t + rng:NextNumber(0.045, 0.12)
						local on = main or rng:NextNumber() > 0.38
						Lightning.show(bolt, on)
						if on then
							local reach = math.min(1, t / 0.07 + 0.35) -- the first picture has not arrived yet
							local slip = if main then 0 else 0.7 * k
							local p = a + Vector3.new(rng:NextNumber(-slip, slip), rng:NextNumber(-slip, slip), rng:NextNumber(-slip, slip))
							local q = a:Lerp(b, reach) + Vector3.new(rng:NextNumber(-slip, slip), rng:NextNumber(-slip, slip), rng:NextNumber(-slip, slip))
							Lightning.strike(bolt, p, q + Vector3.new(0, sag * len * 0.1, 0), (0.05 + 0.035 * i) * len, 0.018 * len, rng, at.Y + 0.1)
						end
					end
					return false
				end)
			end
		end
		for s = 1, spans + 1 do
			local holder = Build.part(job.model, CFrame.new(points[s]), Vector3.one * 0.5 * k, { Transparency = 1 })
			local start = 0.1 + 0.13 * math.max(0, s - 1)
			local halo = Build.emitter(holder, { Name = "Halo", TextureName = "disc_glow", Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.14, 0.2), Rate = 16, Size = Build.ns({ 0, 0.5 * k }, { 0.4, 0.8 * k, 0.25 * k }, { 1, 0.3 * k }), Color = Build.cs(blue), Transparency = Build.ns({ 0, 0.45 }, { 0.6, 0.55 }, { 1, 1 }), LightEmission = 0.8, ZOffset = 0.8 })
			-- small discharges that crawl over the thing that was hit
			local crawl = Build.emitter(holder, { Name = "Crawl", TextureName = "flip_arcs_4x4", Speed = NumberRange.new(0.1), Lifetime = NumberRange.new(0.08, 0.16), Rate = if phone then 9 else 16, Rotation = NumberRange.new(0, 360), Size = Build.ns({ 0, 1.9 * k, 0.6 * k }, { 1, 1.9 * k, 0.6 * k }), Color = Build.cs({ 0, hot }, { 1, violet }), Transparency = Build.ns(0), LightEmission = 0.8, Brightness = 1.6, ZOffset = 1,
				FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.Random, FlipbookFramerate = NumberRange.new(1), FlipbookStartRandom = true })
			local spit = sparks(holder, blue, hot, 0.2, 26, 80)
			Runner.at(job, start, function()
				halo.Enabled, crawl.Enabled = true, true
				spit:Emit(if phone then 6 else 14)
			end)
			shoot(spit, start + 0.4 + 0.11 * s, if phone then 3 else 7)
			shoot(spit, start + 0.85 - 0.06 * s, if phone then 3 else 7)
			Runner.at(job, STOP, function()
				halo.Enabled, crawl.Enabled = false, false
			end)
			local light = Build.light(holder, blue, 0, 13 * k)
			Motion.animate(job, start, STOP - start + 0.25, Motion.linear, function(x: number)
				light.Brightness = if x >= 1 then 0 else math.min(1, x * 12) * (1.5 + 0.35 * math.sin(x * 47 + s)) * math.min(1, (1 - x) * 6)
			end)
		end
	else
		-- black: the floor glows and tears, then thorns of black lightning with a red rim shoot UP out of the cracks. Dark on light: reads in full daylight
		local red, blood, black, pale = rgb(255, 34, 58), rgb(150, 8, 40), rgb(12, 6, 16), rgb(255, 214, 206)
		local T = Bolts.HIT.black
		local heat = Build.glowCard(job.model, CFrame.new(at + Vector3.new(0, 0.08, 0)), "crack_web", red, 0.05)
		local burnt = Build.card(job.model, CFrame.new(at + Vector3.new(0, 0.05, 0)), Vector2.one * 9 * k, "crack_web", black, 1)
		Motion.animate(job, 0.04, T, Motion.outCubic, function(x: number)
			heat((3 + 15 * x) * k, 0.55 - 0.5 * x)
			Build.cardSet(burnt, Vector2.one * (3 + 15.6 * x) * k, nil, 0.75 - 0.75 * x)
		end)
		Motion.animate(job, T + 0.3, 0.9, Motion.linear, function(x: number)
			heat(18 * k, 0.05 + 0.95 * x)
		end)
		Motion.animate(job, job.life - 0.5, 0.45, Motion.linear, function(x: number)
			Build.cardSet(burnt, nil, nil, x)
		end)
		-- crumbs lift off before the hit: something pushes from below
		local area = Build.part(job.model, CFrame.new(at + Vector3.new(0, 0.3 * k, 0)), Vector3.new(11, 0.2, 11) * k, { Transparency = 1 })
		shoot(Build.emitter(area, { Name = "Lift", TextureName = "pixel", Rotation = NumberRange.new(0, 90), RotSpeed = NumberRange.new(-200, 200), Speed = NumberRange.new(2 * k, 9 * k), Drag = 1, Lifetime = NumberRange.new(0.5, 1), Size = Build.ns({ 0, 0 }, { 0.2, 0.17 * k, 0.1 * k }, { 1, 0 }), Color = Build.cs(black), LightEmission = 0, Transparency = Build.ns(0) }), 0.1, Quality.count(16, 7))
		-- the thorns: the drawn bolts turned upside down, thick foot in the floor, thin tip in the air
		local spots = { { 0, 0, 25, 3 }, { 4.6, 1, 18, 15 }, { -4, 0.8, 16, -12 }, { 8.2, -1.6, 12, 30 }, { 2.2, 3, 8, -20 }, { -2.2, -3.4, 11, -28 } }
		for i = 1, (if phone then 4 else 6) do
			local s = spots[i]
			local tall = s[3] * k
			local when = T + 0.028 * (i - 1)
			local foot = Build.part(job.model, CFrame.new(at + Vector3.new(s[1] * k, tall / 2 - 0.8 * k, s[2] * k)), Vector3.one * 0.1, { Transparency = 1 })
			local function thorn(name: string, start: number, life: number, tint: Color3, z: number, bright: number)
				shoot(Build.emitter(foot, { Name = name, TextureName = name, Orientation = Enum.ParticleOrientation.FacingCameraWorldUp, Rotation = NumberRange.new(180 + s[4]), Speed = NumberRange.new(0), Lifetime = NumberRange.new(life), Size = Build.ns({ 0, tall * 0.4 }, { 0.12, tall * 0.5 }, { 1, tall * 0.5 }), Color = Build.cs(tint), Transparency = Build.ns(0),
					LightEmission = 0, Brightness = bright, ZOffset = z, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = Enum.ParticleFlipbookMode.OneShot }), start, 1)
			end
			local hold = 0.3 + 0.02 * i
			thorn("bolt_drawn_body_a", when, hold, red, 1, 1.3)
			thorn("bolt_drawn_heart_a", when, hold, black, 1.4, 1)
			thorn("bolt_drawn_body_b", when + hold, 0.34, blood, 1, 1.2)
			thorn("bolt_drawn_heart_b", when + hold, 0.34, black, 1.4, 1)
		end
		-- the hit: black star, red heart, one ring, splinters
		shoot(Build.emitter(base, { Name = "Star", TextureName = "star_uneven", Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.22), Rotation = NumberRange.new(10), Size = Build.ns({ 0, 7 * k }, { 0.3, 5.6 * k }, { 1, 0.6 * k }), Color = Build.cs(black), Transparency = Build.ns(0), LightEmission = 0, ZOffset = 1.8 }), T, 1)
		shoot(Build.emitter(base, { Name = "Heart", TextureName = "star_uneven", Speed = NumberRange.new(0), Lifetime = NumberRange.new(0.18), Rotation = NumberRange.new(28), Size = Build.ns({ 0, 4 * k }, { 1, 0.4 * k }), Color = Build.cs({ 0, pale }, { 1, red }), Transparency = Build.ns(0), LightEmission = 0.3, Brightness = 1.4, ZOffset = 2 }), T, 1)
		local wave = Build.glowCard(job.model, CFrame.new(at + Vector3.new(0, 0.16, 0)), "ring_spikes", red, 0.2)
		Motion.animate(job, T, 0.5, Motion.outCubic, function(x: number)
			wave((5 + 22 * x) * k, if x >= 1 then 1 else 0.05 + 0.95 * x ^ 1.6)
		end)
		for i, tint in { black, red } do
			shoot(Build.emitter(base, { Name = "Splinters", TextureName = "drop_long", Orientation = ALONG, Rotation = NumberRange.new(-90), EmissionDirection = Enum.NormalId.Top, Speed = NumberRange.new(18 * k, 62 * k), SpreadAngle = Vector2.new(70, 70), Drag = 3, Acceleration = Vector3.new(0, -30 * k, 0),
				Lifetime = NumberRange.new(0.35, 0.85), Size = Build.ns({ 0, 0.55 * k, 0.25 * k }, { 1, 0 }), Color = Build.cs(tint), LightEmission = 0, Brightness = 1.3, Transparency = Build.ns(0), ZOffset = 1.5 }), T, Quality.count(if i == 1 then 18 else 10, 6))
		end
		-- ash rises for a while
		shoot(Build.emitter(area, { Name = "Ash", TextureName = "pixel", Rotation = NumberRange.new(0, 90), RotSpeed = NumberRange.new(-120, 120), Speed = NumberRange.new(3 * k, 12 * k), Drag = 1.5, Lifetime = NumberRange.new(0.6, 1.3), Size = Build.ns({ 0, 0.16 * k, 0.08 * k }, { 1, 0 }), Color = Build.cs({ 0, red }, { 0.4, blood }, { 1, black }), LightEmission = 0, Brightness = 1.3, Transparency = Build.ns(0) }), T + 0.1, Quality.count(22, 9))
		local light = Build.light(base, red, 0, 24 * k)
		Motion.animate(job, 0.05, T + 0.9, Motion.linear, function(x: number)
			local t = x * (T + 0.9)
			light.Brightness = if x >= 1 then 0 elseif t < T then 0.8 * t / T else 2 * (1 - (t - T) / 0.9)
		end)
	end
	Sounds.at(job, 0, "bolt_" .. kind, base, 1, 160 * k)
end

return Bolts
