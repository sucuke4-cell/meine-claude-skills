--!strict
-- Ice Slam (Tier 4, own design for the umbrella game). The rain freezes, the hero slams the closed umbrella down. Timeline:
--   0.00-0.70 WIND-UP  drops freeze in the air, hang, then rush to the umbrella tip; a ring closes in on the floor
--   0.70      SLAM     short dome, star, thin speed lines, frost and cracks on the floor
--   0.70-1.00 CROWN    crystals open like umbrella ribs from the middle outwards (low ones towards the camera)
--   1.95-2.30 BREAK    each crystal blinks white, then falls into a stump and shards that fly, land and stay
--   3.40-4.40 FADE     everything sinks and shrinks away
-- One soft flash only (no strobing). Uses uploaded textures only; frost_floor is added as soon as it has an id.
-- Umbrella tip: an Attachment called "Tip" anywhere in the character (Tool or model in the hand); without it the right hand is used.
-- The server decides damage; this only draws.
local Workspace = game:GetService("Workspace")
local VfxKit = require(script.Parent.Parent.VfxKit)
local Build, Motion, Runner, Char, Quality, Screen =
	VfxKit.Build, VfxKit.Motion, VfxKit.Runner, VfxKit.Char, VfxKit.Quality, VfxKit.Screen
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

local HIT, BREAK, FADE, END = 0.7, 1.95, 3.4, 4.4
local WHITE = Color3.fromRGB(255, 255, 255)
local PALE = Color3.fromRGB(214, 243, 255)
local ICE = Color3.fromRGB(96, 200, 255)
local MID = Color3.fromRGB(52, 146, 232)
local DEEP = Color3.fromRGB(30, 100, 200)

-- plain opaque part (size and place are set by the caller)
local function solid(parent: Instance, color: Color3): Part
	local p = Build.part(parent, CFrame.identity, Vector3.one * 0.05, { Material = Enum.Material.SmoothPlastic })
	p.Color = color
	return p
end

-- pointed piece of ice (wedge)
local function splinter(parent: Instance, color: Color3): WedgePart
	local w = Instance.new("WedgePart")
	w.Anchored, w.CanCollide, w.CanQuery, w.CanTouch, w.CastShadow = true, false, false, false, false
	w.Material = Enum.Material.SmoothPlastic
	w.Reflectance = 0.08
	w.Color = color
	w.Size = Vector3.one * 0.05
	w.Parent = parent
	return w
end

type Crystal = {
	set: (k: number) -> (), -- grow, 0..1 (a little over 1 while it springs)
	blink: () -> (),
	shatter: () -> (), -- leaves the stump
	sink: (k: number) -> (),
	cf: CFrame,
	height: number,
}

-- A crystal is a dark foot (stays as the stump), a middle block (big ones only) and a light four-sided tip.
local function crystal(parent: Instance, cf: CFrame, width: number, height: number, bands: number): Crystal
	local footShare = if bands == 3 then 0.3 elseif bands == 2 then 0.34 else 0
	local midShare = if bands == 3 then 0.36 else 0
	local blocks: { { part: Part, from: number, share: number } } = {}
	if footShare > 0 then
		local foot = solid(parent, DEEP)
		blocks[1] = { part = foot, from = 0, share = footShare }
	end
	if midShare > 0 then
		local middle = solid(parent, MID)
		blocks[2] = { part = middle, from = footShare, share = midShare }
	end
	local tipFrom = footShare + midShare
	local tips: { BasePart } = {}
	for i = 1, 4 do
		local w = Instance.new("CornerWedgePart")
		w.Anchored, w.CanCollide, w.CanQuery, w.CanTouch, w.CastShadow = true, false, false, false, false
		w.Material = Enum.Material.SmoothPlastic
		w.Reflectance = 0.08
		w.Color = ICE:Lerp(PALE, ({ 1, 0.35, 0.05, 0.6 })[i])
		w.Transparency = 1
		w.Parent = parent
		tips[i] = w
	end
	local function set(k: number)
		local h = math.max(0.05, height * k)
		local hidden = if k <= 0 then 1 else 0 -- made during the wind-up, shown from the slam on
		for _, b in blocks do
			b.part.Transparency = hidden
			b.part.Size = Vector3.new(width, h * b.share, width)
			b.part.CFrame = cf * CFrame.new(0, h * (b.from + b.share / 2), 0)
		end
		local half, th = width / 2, h * (1 - tipFrom)
		for i, w in tips do
			w.Transparency = hidden
			w.Size = Vector3.new(half, th, half)
			w.CFrame = cf * CFrame.Angles(0, math.rad(90 * i), 0) * CFrame.new(-half / 2, h * tipFrom + th / 2, half / 2)
		end
	end
	set(0)
	local stump: { { part: BasePart, size: Vector3, cf: CFrame } } = {}
	return {
		cf = cf,
		height = height,
		set = set,
		blink = function()
			for _, b in blocks do
				b.part.Material = Enum.Material.Neon
				b.part.Color = WHITE
			end
			for _, w in tips do
				w.Material = Enum.Material.Neon
				w.Color = WHITE
			end
		end,
		shatter = function()
			for _, w in tips do
				w:Destroy()
			end
			if blocks[2] then
				blocks[2].part:Destroy()
			end
			local foot = blocks[1]
			if not foot then
				return
			end
			foot.part.Material = Enum.Material.SmoothPlastic
			foot.part.Color = DEEP
			-- slanted broken edge on top of the foot
			local top = splinter(parent, ICE)
			top.Size = Vector3.new(width, width * 0.7, width)
			top.CFrame = cf * CFrame.new(0, height * footShare + width * 0.35, 0)
			table.insert(stump, { part = foot.part, size = foot.part.Size, cf = foot.part.CFrame })
			table.insert(stump, { part = top, size = top.Size, cf = top.CFrame })
		end,
		sink = function(k: number)
			for _, s in stump do
				s.part.CFrame = s.cf - Vector3.new(0, height * 0.6 * k, 0)
				s.part.Transparency = k
			end
		end,
	}
end

local function build(job: Job, ctx: Ctx)
	local s = ctx.scale or 1
	local rng: Random = job.data.rng
	local character = ctx.character
	local base = VfxKit.rootCF(character) or ctx.cf or CFrame.identity
	local feet = Char.feet(base, character)
	local high = Quality.allows(2)

	-- the umbrella tip, or the hand, or a point in the air
	local tipPoint = character and character:FindFirstChild("Tip", true)
	local hand = Char.rightHand(character)
	local function tip(): Vector3
		if tipPoint and tipPoint:IsA("Attachment") then
			return tipPoint.WorldPosition
		elseif hand and hand.Parent then
			return hand.Position
		end
		return (feet * CFrame.new(0, 7 * s, 0)).Position
	end

	-- direction to this player's camera: crystals on that side stay low, so the hero is never hidden
	local camera = Workspace.CurrentCamera
	local camLocal = if camera then camera.CFrame.Position - feet.Position else Vector3.zero
	local near = camLocal.Magnitude < 90 * s
	local camFlat = Vector3.new(camLocal.X, 0, camLocal.Z)
	local toCam = if camFlat.Magnitude > 1 then camFlat.Unit else Vector3.zero

	-- SOUND (three parts, so the hit can be moved) -----------------------------------------------------
	local ear = Build.anchor(job.model, feet * CFrame.new(0, 2 * s, 0))
	VfxKit.Sounds.at(job, 0, "ice_slam_charge", ear, 0.4)
	VfxKit.Sounds.at(job, HIT, "ice_slam_hit", ear, 0.9)
	VfxKit.Sounds.at(job, BREAK - 0.02, "ice_slam_shatter", ear, 0.55)

	-- WIND-UP -----------------------------------------------------------------------------------------
	local dropCount = Quality.count(26, 6)
	local drops: { { part: BasePart, from: Vector3, born: number, go: number, size: number } } = {}
	for i = 1, dropCount do
		local a, r = rng:NextNumber(0, 2 * math.pi), rng:NextNumber(4.5, 11) * s
		local at = (feet * CFrame.new(math.cos(a) * r, rng:NextNumber(2.5, 10) * s, math.sin(a) * r)).Position
		local size = rng:NextNumber(0.35, 0.65) * s
		drops[i] = {
			part = splinter(job.model, if i % 2 == 0 then PALE else ICE),
			from = at, born = rng:NextNumber(0, 0.18), go = rng:NextNumber(0.36, 0.46), size = size,
		}
	end
	local tipHolder = Build.anchor(job.model, CFrame.new(tip()))
	local tipGlow = Build.emitter(tipHolder, {
		TextureName = "glow_soft",
		Color = Build.cs(ICE),
		Size = Build.ns(0.4 * s),
		Transparency = Build.ns({ 0, 0.35 }, { 1, 1 }),
		Lifetime = NumberRange.new(0.12),
		Speed = NumberRange.new(0),
		Rate = 30,
		LockedToPart = true,
	})
	tipGlow.Enabled = true
	local light = Build.light(tipHolder, ICE, 0, 12 * s)
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local target = tip()
		tipHolder.CFrame = CFrame.new(target)
		light.Brightness = 0.8 * math.clamp(j.t / HIT, 0, 1) ^ 2
		for i, d in drops do
			local born = math.clamp((j.t - d.born) / 0.1, 0, 1)
			local go = math.clamp((j.t - d.go) / (HIT - 0.02 - d.go), 0, 1) ^ 3
			local size = d.size * born * (1 - 0.6 * go)
			d.part.Size = Vector3.new(size * 0.6, math.max(0.05, size * (2.6 + 5 * go * (1 - go))), size)
			local p = d.from:Lerp(target, go)
			-- hanging: slow turn; rushing: the long side points at the tip
			d.part.CFrame = if go > 0.02 and (target - p).Magnitude > 0.1
				then CFrame.lookAt(p, target) * CFrame.Angles(math.rad(90), 0, 0)
				else CFrame.new(p) * CFrame.Angles(math.rad(20), j.t * 2 + i, math.rad(25))
			d.part.Transparency = if j.t >= HIT - 0.03 then 1 else 0
		end
		if j.t < HIT then
			return false
		end
		for _, d in drops do
			d.part:Destroy()
		end
		tipGlow.Enabled = false
		return true
	end)
	local warnRing = Build.glowCard(job.model, feet * CFrame.new(0, 0.15, 0), "ring_thin", ICE)
	Motion.animate(job, 0.05, HIT - 0.05, Motion.inCubic, function(k: number)
		warnRing(Motion.lerp(24, 7, k) * s, if k >= 1 then 1 else Motion.lerp(0.7, 0.05, k))
	end)

	-- CROWN (parts are made in small steps during the wind-up, so nothing stutters at the slam) ----------
	local crystals: { Crystal } = {}
	local planned = 0
	local function plan(index: number, count: number, turn: number, radius: number, height: number, width: number, lean: number, bands: number)
		local a = (index + turn) / count * 2 * math.pi + rng:NextNumber(-0.09, 0.09)
		local side = feet:VectorToWorldSpace(Vector3.new(math.cos(a), 0, math.sin(a)))
		local front = side:Dot(toCam) > 0.72
		local r = radius * rng:NextNumber(0.94, 1.08) * s
		local h = height * rng:NextNumber(0.85, 1.15) * s * (if front and bands > 1 then 0.4 else 1)
		local w = width * rng:NextNumber(0.9, 1.1) * s * (if front and bands > 1 then 0.75 else 1)
		-- foot on the ring, +Y leans outwards
		local cf = CFrame.new(feet.Position + side * r - Vector3.new(0, 0.3 * s, 0))
			* CFrame.fromAxisAngle(Vector3.new(side.Z, 0, -side.X), math.rad(lean * rng:NextNumber(0.85, 1.15)))
			* CFrame.Angles(0, rng:NextNumber(0, math.pi / 2), 0)
		planned += 1
		local n = planned
		local growAt = HIT + (r / s - 4.5) * 0.02
		local breakAt = BREAK + (r / s - 4.5) * 0.055 + rng:NextNumber(0, 0.05)
		local shardCount = if bands == 3 then Quality.count(5, 2) elseif bands == 2 then Quality.count(2, 1) else 0
		Runner.at(job, 0.02 * n, function()
			local c = crystal(job.model, cf, w, h, bands)
			table.insert(crystals, c)
			local glint = Build.emitter(Build.anchor(job.model, cf * CFrame.new(0, h * 0.55, 0)), {
				TextureName = "glint_star4",
				Color = Build.cs(PALE),
				Size = Build.ns({ 0, (if bands == 3 then 1.7 else 0.9) * s }, { 1, 0 }),
				Lifetime = NumberRange.new(0.16, 0.22),
				Speed = NumberRange.new(0),
				Rotation = NumberRange.new(0, 90),
				ZOffset = 1.5,
			})
			Motion.animate(job, growAt, 0.17, Motion.outBack, c.set)
			Runner.at(job, breakAt - 0.05, function()
				c.blink()
			end)
			Runner.at(job, breakAt, function(j: Job)
				c.shatter()
				if bands > 1 then
					glint:Emit(1)
				end
				job.data.addShards(j.t, c, side, w, shardCount)
			end)
		end)
	end
	local bigs, mediums, smalls = if high then 8 else 6, if high then 8 else 5, if high then 10 else 0
	for i = 1, bigs do
		plan(i, bigs, 0.5, 7.2, 10, 1.55, 36, 3)
	end
	for i = 1, mediums do
		plan(i, mediums, 0, 5.3, 5, 1.2, 24, 2)
	end
	for i = 1, smalls do
		plan(i, smalls, 0.25, rng:NextNumber(6, 9.5), 2.1, 0.8, 40, 1)
	end

	-- SHARDS: one updater moves all of them; the path is a formula, no physics --------------------------
	local shards: { { part: BasePart, t0: number, p: Vector3, v: Vector3, land: number, spin: Vector3, size: Vector3 } } = {}
	local floorY = feet.Position.Y + 0.15
	local G = 60 * s
	job.data.addShards = function(t0: number, c: Crystal, side: Vector3, width: number, count: number)
		for i = 1, count do
			local p = (c.cf * CFrame.new(0, c.height * (0.35 + 0.6 * i / count), 0)).Position
			local v = (side * rng:NextNumber(3, 11) + Vector3.new(rng:NextNumber(-5, 5), rng:NextNumber(6, 17), rng:NextNumber(-5, 5))) * s
			local w = width * rng:NextNumber(0.3, 0.62)
			local size = Vector3.new(w * 0.5, w * rng:NextNumber(1.3, 2.2), w)
			local part = splinter(job.model, ({ PALE, ICE, MID })[i % 3 + 1])
			part.Size = size
			part.CFrame = CFrame.new(p)
			local land = (v.Y + math.sqrt(v.Y ^ 2 + 2 * G * math.max(0.1, p.Y - floorY))) / G
			table.insert(shards, { part = part, t0 = t0, p = p, v = v, land = land, size = size,
				spin = Vector3.new(rng:NextNumber(-9, 9), rng:NextNumber(-9, 9), rng:NextNumber(-9, 9)) })
		end
	end
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local fade = math.clamp((j.t - FADE) / (END - FADE), 0, 1) ^ 2
		for _, sh in shards do
			local age = j.t - sh.t0
			local fly = math.min(age, sh.land)
			-- after landing: one small hop and a short slide
			local after = math.clamp((age - sh.land) / 0.22, 0, 1)
			local y = if age < sh.land then sh.p.Y + sh.v.Y * fly - G / 2 * fly * fly else floorY + 0.5 * s * 4 * after * (1 - after)
			local along = fly + 0.1 * Motion.outCubic(after)
			local turn = sh.spin * (fly + 0.12 * after)
			if age < sh.land + 0.25 or fade > 0 then
				sh.part.CFrame = CFrame.new(sh.p.X + sh.v.X * along, y, sh.p.Z + sh.v.Z * along) * CFrame.Angles(turn.X, turn.Y, turn.Z)
			end
			if fade > 0 then
				sh.part.Size = sh.size * math.max(0.05, 1 - fade)
			end
		end
		return false
	end)

	-- SLAM --------------------------------------------------------------------------------------------
	local centre = feet * CFrame.new(0, 0.5 * s, 0)
	Runner.at(job, HIT, function()
		local dome = Build.part(job.model, centre, Vector3.one * 2 * s, { Shape = Enum.PartType.Ball, Color = ICE, Transparency = 0.5 })
		Motion.animate(job, HIT, 0.12, Motion.outCubic, function(k: number)
			dome.Size = Vector3.one * Motion.lerp(3, 11, k) * s
			dome.Transparency = Motion.lerp(0.5, 1, k)
		end)
		for i = 1, Quality.count(18, 6) do
			local a, up = rng:NextNumber(0, 2 * math.pi), rng:NextNumber(0.05, 0.9)
			local dir = Vector3.new(math.cos(a), up, math.sin(a)).Unit
			local reach, len = rng:NextNumber(11, 20) * s, rng:NextNumber(2.5, 5) * s
			local line = Build.part(job.model, centre, Vector3.one * 0.05)
			line.Color = if i % 3 == 0 then ICE else WHITE
			Motion.animate(job, HIT, rng:NextNumber(0.16, 0.26), Motion.outCubic, function(k: number)
				local p = centre.Position + dir * Motion.lerp(2 * s, reach, k)
				line.Size = Vector3.new(0.09 * s, 0.09 * s, math.max(0.05, len * (1 - k)))
				line.CFrame = CFrame.lookAt(p, p + dir)
				line.Transparency = if k >= 1 then 1 else 0
			end)
		end
	end)
	local spot = Build.anchor(job.model, centre * CFrame.new(0, 1.5 * s, 0))
	local star = Build.emitter(spot, {
		TextureName = "glint_star4",
		Color = Build.cs(PALE),
		Size = Build.ns({ 0, 3 * s }, { 0.4, 6 * s }, { 1, 2 * s }),
		Transparency = Build.ns({ 0, 0 }, { 0.5, 0.1 }, { 1, 1 }),
		Lifetime = NumberRange.new(0.16),
		Speed = NumberRange.new(0),
		ZOffset = 1,
	})
	Runner.at(job, HIT, function()
		-- the star flashes where the tip meets the ground, so it does not cover the character
		local at = tip()
		local flat = Vector3.new(at.X, feet.Position.Y + 0.8 * s, at.Z)
		if (flat - feet.Position).Magnitude < 7 * s then
			spot.CFrame = CFrame.new(flat)
		end
		star:Emit(1)
	end)
	Motion.animate(job, HIT, 0.5, Motion.outCubic, function(k: number)
		light.Brightness = 1.6 * (1 - k)
	end)
	for i = 0, 1 do
		local wave = Build.glowCard(job.model, feet * CFrame.new(0, 0.35 + 0.05 * i, 0), "ring_thin", if i == 0 then PALE else ICE)
		Motion.animate(job, HIT + 0.07 * i, 0.4 + 0.12 * i, Motion.outCubic, function(k: number)
			wave(Motion.lerp(5, 32 - 6 * i, k) * s, Motion.lerp(0.1, 1, k ^ 2))
		end)
	end
	if near then
		Screen.pulse(job, HIT, 0.3, Color3.fromRGB(214, 240, 255), 0.05, 0.08, -0.1)
		Screen.shake(job, HIT, 0.45, 0.35)
	end

	-- cold dust, the same on all sides (one small emitter per direction)
	local puffs: { ParticleEmitter } = {}
	local ways = if high then 8 else 5
	for i = 1, ways do
		local out = feet * CFrame.Angles(0, 2 * math.pi * i / ways, 0) * CFrame.new(0, 0.8 * s, -4 * s) * CFrame.Angles(math.rad(-80), 0, 0)
		puffs[i] = Build.emitter(Build.anchor(job.model, out), {
			TextureName = "smoke_puff",
			Color = Build.cs({ 0, PALE }, { 1, Color3.fromRGB(150, 200, 235) }),
			LightEmission = 0.1,
			LightInfluence = 0.6,
			Size = Build.ns({ 0, 0.7 * s }, { 1, 2.3 * s }),
			Transparency = Build.ns({ 0, 1 }, { 0.12, 0.6 }, { 1, 1 }),
			Lifetime = NumberRange.new(0.6, 1.1),
			Speed = NumberRange.new(7 * s, 15 * s),
			SpreadAngle = Vector2.new(22, 22),
			Drag = 3,
			Rotation = NumberRange.new(0, 360),
		})
	end
	Runner.at(job, HIT, function()
		for _, e in puffs do
			e:Emit(Quality.count(3, 1))
		end
	end)
	Runner.at(job, BREAK + 0.12, function()
		for _, e in puffs do
			e:Emit(1)
		end
	end)
	local cloud = Build.part(job.model, feet * CFrame.new(0, 4 * s, 0), Vector3.new(18, 6, 18) * s)
	cloud.Transparency = 1
	local glitter = Build.emitter(cloud, {
		TextureName = "glint_star4",
		Color = Build.cs(PALE),
		Size = Build.ns({ 0, 0 }, { 0.3, 0.22 * s }, { 1, 0 }),
		Lifetime = NumberRange.new(0.5, 1.2),
		Speed = NumberRange.new(0.5, 1.5),
		EmissionDirection = Enum.NormalId.Bottom,
	})
	Runner.at(job, BREAK + 0.15, function()
		glitter:Emit(Quality.count(26, 8))
	end)

	-- FROST ON THE FLOOR: turned squares give a jagged edge without a texture ---------------------------
	local frost: { { part: Part, size: number } } = {}
	local layers = if high then 7 else 5
	for i = 1, layers do
		local outer = layers - 2
		local size = (if i <= outer then rng:NextNumber(14, 16) else 9.5) * s
		local cf = feet * CFrame.new(0, 0.03 + 0.02 * i, 0) * CFrame.Angles(0, math.rad((if i <= outer then 90 / outer * i else 45 * i) + rng:NextNumber(-3, 3)), 0)
		local tone = if i <= outer then ICE:Lerp(PALE, 0.3 + 0.12 * i) else PALE:Lerp(WHITE, 0.3)
		local sheet = solid(job.model, tone)
		sheet.CFrame = cf
		sheet.Transparency = 1
		frost[i] = { part = sheet, size = size }
	end
	local cracks: { { part: Part, len: number, width: number, cf: CFrame } } = {}
	if high then
		for i = 1, 7 do
			local at = feet * CFrame.new(0, 0.2, 0) * CFrame.Angles(0, 2 * math.pi * i / 7 + rng:NextNumber(-0.2, 0.2), 0) * CFrame.new(0, 0, -0.8 * s)
			for step = 1, 3 do
				local len = rng:NextNumber(1.6, 2.6) * s
				local line = solid(job.model, DEEP)
				line.Transparency = 1
				table.insert(cracks, { part = line, len = len, width = (0.3 - 0.08 * step) * s, cf = at })
				at = at * CFrame.new(0, 0, -len) * CFrame.Angles(0, rng:NextNumber(-0.7, 0.7), 0)
			end
		end
	end
	Motion.animate(job, HIT, 0.4, Motion.outCubic, function(k: number)
		for _, f in frost do
			f.part.Size = Vector3.new(f.size * k, 0.04, f.size * k)
			f.part.Transparency = 0.08
		end
		for i, c in cracks do
			local grow = math.clamp(k * 3 - (i - 1) % 3, 0, 1)
			c.part.Size = Vector3.new(c.width, 0.04, math.max(0.05, c.len * grow))
			c.part.CFrame = c.cf * CFrame.new(0, 0, -c.len * grow / 2)
			c.part.Transparency = if grow > 0 then 0 else 1
		end
	end)
	if VfxKit.Textures.ids.frost_floor ~= "" then
		local flower = Build.glowCard(job.model, feet * CFrame.new(0, 0.24, 0), "frost_floor", PALE)
		Motion.animate(job, HIT, 0.45, Motion.outCubic, function(k: number)
			flower(24 * k * s, 0.35)
		end)
		Motion.animate(job, FADE, END - FADE, Motion.inCubic, function(k: number)
			flower(24 * s, 0.35 + 0.65 * k)
		end)
	end

	-- FADE --------------------------------------------------------------------------------------------
	Motion.animate(job, FADE, END - FADE, Motion.inCubic, function(k: number)
		for _, c in crystals do
			c.sink(k)
		end
		for _, f in frost do
			f.part.Transparency = Motion.lerp(0.08, 1, k)
		end
		for _, c in cracks do
			c.part.Transparency = k
		end
	end)
end

return {
	kind = "burst",
	life = END + 0.05,
	build = build,
}
