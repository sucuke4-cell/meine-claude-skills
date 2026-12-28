--!strict
-- Star Tide: our own galaxy aura (drawn and written by us, 2026-12-28). The night sky as weather:
--   floor     a lake of stars with a slowly turning galaxy in it and a shore of light that breathes like a tide
--   body      two ribbons of milky way climb out of the lake and wind around the body; every few seconds a wave runs up them
--   above     an umbrella of night sky, stars drip from its rim into the lake
-- Activation (0-1.7 s): five falling stars strike, the last one opens the lake; the ribbons climb; the umbrella snaps open.
-- Idle: now and then a falling star lands in the lake and makes a ring.  Movement: everything trails a little, every step makes a ring.
-- Deactivation (1.2 s): the umbrella folds, the ribbons sink, the lake runs out into one last star.
-- Cost at quality 2: about 46 beams, 5 emitters (~70 alive), 1 light, no physics. Quality 1: one layer per ribbon. Quality 0 (weak phones): lake and one ribbon.
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Motion, Runner, Char, Quality, Screen =
	VfxKit.Build, VfxKit.Motion, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Screen
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx
local V3, CF, rgb = Vector3.new, CFrame.new, Color3.fromRGB

local NIGHT = rgb(9, 8, 34)
local VIOLET, ROSE, ICE, GOLD, WHITE = rgb(134, 92, 255), rgb(255, 112, 196), rgb(112, 214, 255), rgb(255, 214, 150), rgb(236, 240, 255)
local PIECES = 6 -- beams per ribbon
local LAKE = 14 -- studs across
local CLOTH = 4.3 -- length of an umbrella rib
type Bend = (Vector3, Vector3, Vector3, Vector3, number, number, number, number, Vector3?, Vector3?) -> ()
type Sheet = (CFrame, number, number, number) -> ()

-- Until our own pictures are uploaded, pictures that already are take their place: plainer, but never a bare square.
local INSTEAD: { [string]: string } = { galaxy_arms = "star_field", star_river = "energy_noise", tide_foam = "ring_thin", tide_pool = "glow_soft", comet = "spark_streak" }
local function picture(name: string): string
	return if VfxKit.Textures.ids[name] == "" and INSTEAD[name] then INSTEAD[name] else name
end

-- a flat picture on the floor: set(at, size, turn, transparency)
local function sheet(job: Job, name: string, color: ColorSequence, z: number, shine: number, bright: number?): Sheet
	local holder = Build.anchor(job.model, CFrame.identity)
	local a, b = Build.attachment(holder), Build.attachment(holder)
	local beam = Build.beam(holder, a, b, {
		TextureName = picture(name), TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0,
		FaceCamera = false, Segments = 1, Color = color, LightEmission = shine, Brightness = bright or 1, ZOffset = z, Enabled = false,
	})
	local was = -1
	return function(at: CFrame, size: number, turn: number, tr: number)
		beam.Enabled = tr < 0.99 and size > 0.1
		if not beam.Enabled then return end
		holder.CFrame = at * CFrame.Angles(0, turn, 0)
		a.CFrame = CFrame.fromMatrix(V3(0, 0, -size / 2), Vector3.zAxis, Vector3.xAxis, Vector3.yAxis)
		b.CFrame = CFrame.fromMatrix(V3(0, 0, size / 2), Vector3.zAxis, Vector3.xAxis, Vector3.yAxis)
		beam.Width0, beam.Width1 = size, size
		if math.abs(tr - was) > 0.004 then
			was = tr
			beam.Transparency = NumberSequence.new(math.clamp(tr, 0, 1))
		end
	end
end
-- a beam that bends: set(from, way out, to, way in, widths, transparencies, up vectors for flat cloth)
local function bend(job: Job, props: { [string]: any }): Bend
	local holder = Build.anchor(job.model, CFrame.identity)
	local a, b = Build.attachment(holder), Build.attachment(holder)
	local beam = Build.beam(holder, a, b, props)
	beam.Enabled = false
	return function(p0: Vector3, d0: Vector3, p1: Vector3, d1: Vector3, w0: number, w1: number, t0: number, t1: number, across: Vector3?, across1: Vector3?)
		beam.Enabled = t0 < 0.99 or t1 < 0.99
		if not beam.Enabled then return end
		holder.CFrame = CF(p0)
		local u0 = across or (if math.abs(d0.Unit.Y) > 0.95 then Vector3.xAxis else Vector3.yAxis)
		local u1 = across1 or u0
		a.CFrame = CFrame.fromMatrix(Vector3.zero, d0.Unit, (u0 - d0.Unit * u0:Dot(d0.Unit)).Unit)
		b.CFrame = CFrame.fromMatrix(p1 - p0, d1.Unit, (u1 - d1.Unit * u1:Dot(d1.Unit)).Unit)
		beam.CurveSize0, beam.CurveSize1 = d0.Magnitude, d1.Magnitude
		beam.Width0, beam.Width1 = w0, w1
		beam.Transparency = NumberSequence.new(math.clamp(t0, 0, 1), math.clamp(t1, 0, 1))
	end
end

local function build(job: Job, ctx: Ctx)
	local s = ctx.scale or 1
	local tint, second = ctx.color or VIOLET, ctx.accent or ROSE
	local follow = Char.follower(ctx.character, ctx.cf or CFrame.identity)
	local rng: Random = job.data.rng
	local rich, cloth = Quality.allows(2), Quality.allows(1)
	local lake, climb, open, clear = 0, 0, 0, 0 -- how far each piece is there (0..1); clear = fading out
	local trail = follow().Position -- walks after the body
	local last, walked, wave, nextStar = trail, 0, -1, 4

	-- 1 the lake
	local water = sheet(job, "tide_pool", ColorSequence.new(NIGHT), 0, 0)
	local arms = sheet(job, "galaxy_arms", Build.cs({ 0, tint }, { 0.4, second:Lerp(tint, 0.45) }, { 0.7, rgb(96, 130, 255) }, { 1, ICE }), 0.02, 0.9, 3.4)
	local heart = if rich then sheet(job, "galaxy_arms", ColorSequence.new(GOLD), 0.03, 1, 1.8) else nil
	local deep = if rich then sheet(job, "star_field", ColorSequence.new(WHITE), 0.01, 1, 1.6) else nil
	local shore = sheet(job, "tide_foam", Build.cs({ 0, ICE }, { 0.5, ICE:Lerp(WHITE, 0.5) }, { 1, tint:Lerp(WHITE, 0.3) }), 0.04, 1, 1.3)

	-- 2 the ribbons
	local ribbons: { { side: number, core: boolean, pieces: { Bend } } } = {}
	for i = 1, if cloth then 2 else 1 do
		for layer = 1, if rich then 2 else 1 do
			local pieces: { Bend } = {}
			for k = 1, PIECES do
				local u0, u1 = (k - 1) / PIECES, k / PIECES
				local function shade(u: number): Color3
					local from, mid, to = if i == 1 then tint else rgb(70, 110, 255), if i == 1 then second else tint:Lerp(ICE, 0.45), if i == 1 then GOLD else ICE
					local c = if u < 0.5 then from:Lerp(mid, u * 2) else mid:Lerp(to, u * 2 - 1)
					return if layer == 2 then c:Lerp(WHITE, 0.6) else c
				end
				pieces[k] = bend(job, {
					TextureName = picture("star_river"), TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = if layer == 2 then 0.62 else 0.38,
					FaceCamera = false, Segments = 8, Color = ColorSequence.new(shade(u0), shade(u1)), Brightness = if layer == 2 then 1.9 else 0.75, LightEmission = if layer == 2 then 0.9 else 0.6, ZOffset = if layer == 2 then 0.05 else 0,
				})
			end
			table.insert(ribbons, { side = i, core = layer == 2, pieces = pieces })
		end
	end

	-- 3 the umbrella
	local panels: { Bend } = {}
	for i = 1, if cloth then 8 else 0 do
		panels[i] = bend(job, {
			TextureName = "star_panel", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 8,
			Color = Build.cs({ 0, WHITE }, { 0.3, if i % 2 == 0 then tint else tint:Lerp(ICE, 0.4) }, { 0.78, second:Lerp(tint, if i % 2 == 0 then 0.35 else 0.7) }, { 1, WHITE }), LightEmission = 0.55, Brightness = 1.1,
		})
	end
	local rim = Build.part(job.model, follow(), V3(2 * CLOTH, 0.2, 2 * CLOTH) * 0.86 * s, { Transparency = 1 })
	local drops = Build.emitter(rim, { -- stars that drip from the rim
		TextureName = "spark_streak", Color = Build.cs({ 0, WHITE }, { 1, ICE }), Shape = Enum.ParticleEmitterShape.Disc, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		EmissionDirection = Enum.NormalId.Bottom, SpreadAngle = Vector2.new(3, 3), Orientation = Enum.ParticleOrientation.VelocityParallel, Size = Build.ns({ 0, 0 }, { 0.15, 0.5 * s }, { 0.9, 0.75 * s }, { 1, 0 }),
		Lifetime = NumberRange.new(0.84, 0.9), Speed = NumberRange.new(0.5, 1), Acceleration = Vector3.new(0, -18 * s, 0), Rate = 0, Enabled = true, Brightness = 2,
	})
	local twinkle = Build.emitter(rim, {
		TextureName = "glint_star4", Color = Build.cs(WHITE), Shape = Enum.ParticleEmitterShape.Disc, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, LockedToPart = true,
		Size = Build.ns({ 0, 0 }, { 0.5, 1.1 * s }, { 1, 0 }), Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(0), Rate = 0, Enabled = true, Brightness = 2, ZOffset = 0.3,
	})
	-- 4 small stars rise out of the lake
	local bed = Build.part(job.model, follow(), V3(LAKE * 0.72, 0.2, LAKE * 0.72) * s, { Transparency = 1 })
	local rise = Build.emitter(bed, {
		TextureName = "glint_star4", Color = Build.cs({ 0, WHITE }, { 0.5, ICE }, { 1, tint }), Shape = Enum.ParticleEmitterShape.Disc,
		EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(10, 10), Size = Build.ns({ 0, 0 }, { 0.2, 0.42 * s, 0.2 * s }, { 0.7, 0.3 * s }, { 1, 0 }),
		Lifetime = NumberRange.new(1.6, 3), Speed = NumberRange.new(0.8, 2.2), Drag = 0.4, Rate = 0, Enabled = true, Brightness = 1.6,
	})
	local splash = Build.emitter(bed, { -- thrown up where a star lands (moved there first)
		TextureName = "spark_streak", Color = Build.cs({ 0, WHITE }, { 0.4, GOLD }, { 1, second }), EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(48, 48), Orientation = Enum.ParticleOrientation.VelocityParallel,
		Size = Build.ns({ 0, 0.8 * s }, { 1, 0 }), Lifetime = NumberRange.new(0.35, 0.8), Speed = NumberRange.new(9 * s, 22 * s), Acceleration = Vector3.new(0, -46 * s, 0), Enabled = false, Brightness = 2,
	})
	local well = Build.anchor(job.model, follow())
	splash.Parent = well
	local flash = Build.emitter(well, {
		TextureName = "glint_star4", Color = Build.cs(WHITE), Size = Build.ns({ 0, 2 * s }, { 0.25, 9 * s }, { 1, 0 }), Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Enabled = false, ZOffset = 1.5, Brightness = 2,
	})
	local lightHost = Build.anchor(job.model, follow())
	local light = Build.light(lightHost, tint:Lerp(ICE, 0.3), 0, 16 * s)
	local glow = 0 -- extra light after a hit, falls by itself

	-- rings on the water, used again and again
	local rings: { { set: Sheet, at: CFrame, t0: number, size: number, life: number } } = {}
	for i = 1, if rich then 6 else 3 do
		rings[i] = { set = sheet(job, "ring_thin", ColorSequence.new(if i % 2 == 0 then ICE else WHITE), 0.05, 1), at = CFrame.identity, t0 = -9, size = 1, life = 1 }
	end
	local turn = 0
	local function ripple(at: CFrame, size: number, life: number)
		turn = turn % #rings + 1
		local r = rings[turn]
		r.at, r.t0, r.size, r.life = at, job.t, size * s, life
	end
	-- falling stars
	local stars: { { set: Bend, from: Vector3, to: Vector3, t0: number, big: boolean } } = {}
	for i = 1, 5 do
		stars[i] = { set = bend(job, { TextureName = picture("comet"), TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 1, Color = Build.cs({ 0, tint }, { 0.7, if i % 2 == 0 then GOLD else ICE }, { 1, WHITE }), Brightness = 2.2 }), from = Vector3.zero, to = Vector3.zero, t0 = -9, big = false }
	end
	local FALL = 0.42
	local function feet(): CFrame
		return Char.feet(follow(), ctx.character)
	end
	local function send(i: number, spot: Vector3, big: boolean)
		local q = stars[i]
		q.to, q.t0, q.big = spot, job.t, big
		q.from = spot + V3(rng:NextNumber(9, 15) * (if rng:NextNumber() < 0.5 then -1 else 1), rng:NextNumber(24, 30), -rng:NextNumber(4, 12)) * s
		Runner.at(job, job.t + FALL, function()
			if clear > 0 then return end
			well.CFrame = CF(spot)
			splash:Emit(Quality.count(if big then 26 else 9, 4))
			ripple(CF(spot), if big then 22 else 7, if big then 0.8 else 1.1)
			glow = math.max(glow, if big then 5 else 1.4)
			if big then flash:Emit(1) end
		end)
	end
	local function around(): Vector3
		local a, r = rng:NextNumber() * math.pi * 2, rng:NextNumber(2.6, 5.6) * s
		return (feet() * CF(math.cos(a) * r, 0.1, math.sin(a) * r)).Position
	end
	for i, at in { 0, 0.13, 0.22, 0.33 } do
		Runner.at(job, at, function() send(i, around(), false) end)
	end
	Runner.at(job, 0.36, function() send(5, feet().Position + V3(0, 0.1, 0), true) end)
	Motion.animate(job, 0.78, 0.75, Motion.outBack, function(k: number) lake = k end)
	Screen.pulse(job, 0.78, 0.4, rgb(226, 222, 255), 0.12, 0.1, 0.05)
	Motion.animate(job, 0.95, 0.95, Motion.inOutSine, function(k: number) climb = k end)
	Motion.animate(job, 1.5, 0.75, Motion.outElastic, function(k: number) open = k end)
	Runner.at(job, 1.56, function() glow = math.max(glow, 2.4) end)

	Runner.every(job, function(j: Job, dt: number): boolean?
		local body = follow()
		local ground = feet()
		local t = j.t
		trail = trail:Lerp(body.Position, 1 - math.exp(-dt * 7))
		local drag = (trail - body.Position)
		drag = V3(drag.X, 0, drag.Z)
		if drag.Magnitude > 3.2 then drag = drag.Unit * 3.2 end
		local here = CF(ground.Position)
		-- lake: breathes, the shore runs out and back
		local there = lake * (1 - clear)
		local tide = math.sin(t * 1.25)
		local late = here * CF(drag * 0.35)
		water(late * CF(0, 0.05, 0), LAKE * s * there * (1 + 0.02 * tide), 0, 0.16 + 0.84 * (1 - math.min(1, there * 1.4)))
		local swirl = -t * 0.32 - clear * 7
		arms(late * CF(0, 0.05, 0), LAKE * 0.9 * s * there, swirl, 0.12 + 0.88 * clear * clear)
		if heart then heart(late * CF(0, 0.05, 0), LAKE * 0.46 * s * there, swirl * 1.7, 0.25 + 0.75 * clear * clear) end
		if deep then deep(late * CF(0, 0.05, 0) * CF(drag * 0.25), LAKE * 0.6 * s * there, t * 0.06, 0.2 + 0.8 * clear) end
		shore(late * CF(0, 0.05, 0), LAKE * s * there * (1.03 + 0.045 * tide), 0.12 * math.sin(t * 0.3), 0.12 + 0.18 * (0.5 - 0.5 * tide) + 0.7 * clear)
		-- the wave that runs up the ribbons
		if wave > 1.4 then wave = -1 - rng:NextNumber() * 1.2 end
		wave += dt * 0.95
		-- ribbons
		local up = climb * (1 - clear * 1.15)
		local function way(side: number, u: number): Vector3
			local a = side * math.pi + u * 6.1 + t * 0.85
			local r = (2.35 + 3.3 * (1 - u) ^ 1.7 + 0.28 * math.sin(t * 1.1 + u * 5 + side)) * s * (0.65 + 0.35 * up)
			return ground.Position + V3(math.cos(a) * r, (0.62 + 6.6 * u ^ 1.2 + 0.2 * math.sin(t * 1.6 + u * 7 + side * 2)) * s, math.sin(a) * r) + drag * (0.3 + 0.9 * u)
		end
		local function seen(u: number, core: boolean): number -- transparency
			local k = math.clamp((up * 1.2 - u) / 0.2, 0, 1) * math.clamp(u / 0.06 + 0.15, 0, 1) * math.clamp((1.02 - u) / 0.24, 0, 1)
			return 1 - k * (if core then 0.55 else 0.62)
		end
		local function flare(p: Vector3): Vector3 -- the cloth stands like the wall of a bowl: seen from the side and from above, it never folds into a line
			local out = p - ground.Position - drag * 0.6
			return V3(0, 1.3, 0) + V3(out.X, 0, out.Z).Unit
		end
		local function wide(u: number, core: boolean): number
			local w = (0.25 + 2.35 * math.sin(math.pi * math.min(1, u * 0.92 + 0.04))) * (1 + 0.55 * math.exp(-((u - wave) / 0.13) ^ 2))
			return w * s * (if core then 0.5 else 1)
		end
		for _, r in ribbons do
			for k, set in r.pieces do
				local u0, u1 = (k - 1) / PIECES, k / PIECES
				local e = 0.004
				local p0, p1 = way(r.side, u0), way(r.side, u1)
				local f = 1 / PIECES / 3 / e
				local d0: Vector3, d1: Vector3 = (way(r.side, u0 + e) - p0) * f, (p1 - way(r.side, u1 - e)) * f
				set(p0, d0, p1, d1, wide(u0, r.core), wide(u1, r.core), seen(u0, r.core), seen(u1, r.core), flare(p0), flare(p1))
			end
		end
		-- umbrella: leans back when he runs, turns slowly
		if cloth then
			local o = open * (1 - math.min(1, clear * 1.8))
			local lean = drag * 0.16
			local tip = CF(ground.Position + V3(0, 9.5 * s + 0.12 * math.sin(t * 1.3), 0) + drag * 1.1) * CFrame.fromMatrix(Vector3.zero, V3(1, lean.X, 0).Unit, V3(-lean.X, 1, -lean.Z).Unit) * CFrame.Angles(0, t * 0.22, 0)
			local angle = math.rad(6 + 60 * o)
			local len = CLOTH * s * math.clamp(open * 3, 0, 1)
			local reach, fall = len * math.sin(angle), len * math.cos(angle)
			local hide = 1 - 0.9 * math.clamp(open * 3, 0, 1) * (1 - math.clamp((clear - 0.45) / 0.4, 0, 1))
			for i, set in panels do
				local a = (i - 0.5) / 8 * math.pi * 2
				local dir, across = V3(math.cos(a), 0, math.sin(a)), V3(-math.sin(a), 0, math.cos(a))
				local top, edge = tip.Position, tip * (dir * reach - V3(0, fall, 0))
				local flat = tip:VectorToWorldSpace(dir * reach / 3 - V3(0, fall * 0.06, 0)) -- a third of the way each: the cloth widens evenly and the edges meet
				local steep = tip:VectorToWorldSpace(dir * reach / 3 - V3(0, fall * 0.62, 0))
				local side: Vector3 = tip:VectorToWorldSpace(across)
				local w = 2 * reach * math.tan(math.pi / 8)
				set(top, flat, edge, steep, 0.02, w * 1.01, hide, hide, side)
			end
			rim.CFrame = tip * CF(0, -fall, 0)
			local still = if o > 0.9 and clear == 0 then 1 else 0
			drops.Rate, twinkle.Rate = Quality.count(16) * still, Quality.count(7) * still
		end
		bed.CFrame = ground * CF(0, 0.2, 0)
		rise.Rate = if lake > 0.9 and clear == 0 then Quality.count(12) else 0
		-- steps make rings
		local moved = V3(body.Position.X - last.X, 0, body.Position.Z - last.Z).Magnitude
		last = body.Position
		walked += moved
		if moved < 0.002 then walked = math.min(walked, 1.5) end
		if walked > 3.1 * s and lake > 0.9 and clear == 0 then
			walked = 0
			ripple(here * CF(0, 0.1, 0), 6.5, 0.9)
		end
		for _, r in rings do
			local k = (t - r.t0) / r.life
			if k >= 0 and k < 1.05 then r.set(r.at, r.size * (0.12 + 0.88 * Motion.outCubic(math.min(1, k))), 0, 0.3 + 0.7 * math.min(1, k) ^ 0.7) end
		end
		for _, q in stars do
			local k = (t - q.t0) / FALL
			if k >= 0 and k < 1.35 then
				local head = q.from:Lerp(q.to, math.min(1, k ^ 1.3))
				local dir = (q.to - q.from).Unit
				local long = (if q.big then 15 else 10) * s * math.min(1, k * 3) * (1 - math.clamp((k - 1) / 0.35, 0, 1)) + 0.05
				local see = math.clamp((k - 1) / 0.35, 0, 1)
				q.set(head - dir * long, dir, head + dir * long * 0.1, dir, (if q.big then 4.4 else 2.6) * s, (if q.big then 4.4 else 2.6) * s, see, see)
			end
		end
		if t > nextStar and clear == 0 then
			nextStar = t + rng:NextNumber(3.2, 5.5)
			send(1 + math.floor(t) % 4, around(), false)
		end
		glow = glow * math.exp(-dt * 5)
		lightHost.CFrame = here * CF(0, 3.2 * s, -1.5 * s)
		light.Brightness = (1.1 + 0.15 * tide) * lake * (1 - clear) + glow
		return false
	end)

	table.insert(job.onStop, function(j: Job)
		rise.Rate, drops.Rate, twinkle.Rate = 0, 0, 0
		local c0, o0, l0 = climb, open, lake
		Motion.animate(j, j.t, 1.0, Motion.inCubic, function(k: number)
			clear = math.max(0.0001, k)
			climb, open, lake = c0, o0, l0
		end)
		Runner.at(j, j.t + 0.92, function()
			well.CFrame = feet() * CF(0, 0.6, 0)
			flash:Emit(1)
		end)
	end)
end

return {
	kind = "aura",
	fadeOut = 1.35,
	build = build,
}
