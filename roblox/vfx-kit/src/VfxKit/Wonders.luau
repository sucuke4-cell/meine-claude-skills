--!strict
-- Wonders: four hard KINDS of effects, each one made together with the movement of the figure (ArtMoves.luau, recorded from real people).
--   grow  = plants: roots run over the floor, thorny vines wind around the target, leaves roll out, buds open, everything dries
--   forge = molten metal: a crack runs to the target, a crown of liquid metal shoots up, gets a skin and stands there as steel, then it breaks
--   sound = three claps: sand on the floor jumps into the figures of the tone (Chladni), fronts of pressure fly, the last one throws
--   still = time stands: everything hangs in the air, blows are only marked, then all of them happen at once
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: 9 studs in front).
local Lighting = game:GetService("Lighting")
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local FLAT, UPRIGHT, ALONG = Enum.ParticleOrientation.VelocityPerpendicular, Enum.ParticleOrientation.FacingCameraWorldUp, Enum.ParticleOrientation.VelocityParallel

local Wonders = {}
Wonders.LIFE = { grow = 3.7, forge = 3.7, sound = 3.3, still = 4.4 }

local function seg(t: number, a: number, b: number): number
	return math.clamp((t - a) / (b - a), 0, 1)
end
local function smooth(x: number): number
	return x * x * (3 - 2 * x)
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

-- a picture in the XZ plane of a CFrame, moved every frame (top edge = -Z, right edge = +X)
local function plane(job: Job, name: string, emission: number, z: number): (CFrame, number, number, Color3, number) -> ()
	local holder = Build.anchor(job.model, CFrame.identity)
	local a, b = Build.attachment(holder), Build.attachment(holder)
	local beam = Build.beam(holder, a, b, { TextureName = name, TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = false, Segments = 1, LightEmission = emission, ZOffset = z, Enabled = false })
	local flat = CFrame.fromMatrix(Vector3.zero, Vector3.zAxis, -Vector3.xAxis, -Vector3.yAxis) -- the left edge of a picture lies at +Y of the attachment: without the minus the clock is mirrored
	return function(cf: CFrame, wide: number, long: number, color: Color3, transparency: number)
		beam.Enabled = transparency < 0.985 and wide > 0.02 and long > 0.02
		if beam.Enabled then
			holder.CFrame = cf
			a.CFrame, b.CFrame = CFrame.new(0, 0, -long / 2) * flat, CFrame.new(0, 0, long / 2) * flat
			beam.Width0, beam.Width1 = wide, wide
			beam.Color = ColorSequence.new(color)
			beam.Transparency = NumberSequence.new(math.clamp(transparency, 0, 1))
		end
	end
end

-- a plant stem out of bent beams: the way is a function of 0..1, the beams are laid along it so that they pass into each other without a corner.
-- set(shown, thick, color, transparency): `shown` = grown so far, the tip is always pointed
local function stem(job: Job, way: (number) -> Vector3, parts: number, tile: number): (number, number, Color3, number) -> ()
	local beams = {}
	for i = 1, parts do
		local holder = Build.anchor(job.model, CFrame.new(way((i - 0.5) / parts)))
		local a, b = Build.attachment(holder), Build.attachment(holder)
		beams[i] = { a = a, b = b, holder = holder, beam = Build.beam(holder, a, b, { TextureName = "vine_bark", TextureMode = Enum.TextureMode.Stretch, TextureLength = tile, TextureSpeed = 0, FaceCamera = true, Segments = 10, LightEmission = 0, LightInfluence = 1, Enabled = false }) }
	end
	return function(shown: number, thick: number, color: Color3, transparency: number)
		for i, s in beams do
			local u0, u1 = (i - 1) / parts, math.min(i / parts, shown)
			local on = u1 - u0 > 0.004 and transparency < 0.98
			s.beam.Enabled = on
			if on then
				local p0, p1 = way(u0), way(u1)
				local e = 0.004
				local d0, d1 = (way(u0 + e) - way(u0 - e)) / (2 * e), (way(u1 + e) - way(u1 - e)) / (2 * e)
				local third = (u1 - u0) / 3
				local function frame(p: Vector3, d: Vector3): CFrame
					local x = d.Unit
					local side = if math.abs(x.Y) > 0.9 then Vector3.xAxis else UP
					local z = x:Cross(side).Unit
					return CFrame.fromMatrix(p, x, z:Cross(x), z)
				end
				s.a.CFrame = s.holder.CFrame:ToObjectSpace(frame(p0, d0))
				s.b.CFrame = s.holder.CFrame:ToObjectSpace(frame(p1, d1))
				s.beam.CurveSize0, s.beam.CurveSize1 = d0.Magnitude * third, d1.Magnitude * third
				local function wide(u: number): number
					return thick * (1 - 0.5 * u) * math.min(1, 0.12 + u * 5) * math.min(1, (shown - u) * 5) ^ 0.7
				end
				s.beam.Width0, s.beam.Width1 = wide(u0), math.max(0.01, wide(u1))
				s.beam.Color = ColorSequence.new(color)
				s.beam.Transparency = NumberSequence.new(transparency)
			end
		end
	end
end

-- flying pieces with weight: they start at `from`, bounce once and lie still. look(piece, age, lies) may colour them
local function fling(job: Job, at: number, part: BasePart, from: Vector3, speed: Vector3, ground: number, turn: Vector3, gone: number, look: ((BasePart, number, boolean) -> ())?)
	local G = 62
	local size = part.Size
	Runner.every(job, function(j: Job): boolean?
		local s = j.t - at
		if s < 0 then
			return false
		end
		local fall = (speed.Y + math.sqrt(math.max(0, speed.Y ^ 2 + 2 * G * (from.Y - ground)))) / G
		local lies = s > fall
		local x = math.min(s, fall)
		local after = s - fall
		local hop = if after > 0 and after < 0.22 then 2.4 * after * (1 - after / 0.22) else 0
		local slide = if lies then 0.10 * (1 - math.exp(-6 * after)) else 0
		local p = v3(from.X + speed.X * (x + slide), if lies then ground + hop else from.Y + speed.Y * s - G / 2 * s * s, from.Z + speed.Z * (x + slide))
		local spin = turn * (x + slide * 1.5)
		part.CFrame = CFrame.new(p) * CFrame.Angles(spin.X, spin.Y, spin.Z)
		part.Size = size * (1 - smooth(seg(s, gone - 0.35, gone)))
		part.Transparency = if s >= gone then 1 else 0
		if look then
			look(part, s, lies)
		end
		return s > gone
	end)
end

Wonders.tools = { seg = seg, smooth = smooth, shoot = shoot, plane = plane, fling = fling } -- also used by Marvels.luau

type Frame = (number, number, number) -> Vector3 -- ahead, up, to the right (studs, counted from the feet of the user)

------------------------------------------------------------------------------------------------ plants
local function grow(job: Job, k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random)
	local DRY = 2.62
	local fresh, dead = WHITE, rgb(150, 112, 78)
	local far = (there - at(0, 0, 0)).Magnitude
	local function color(t: number): Color3
		return fresh:Lerp(dead, smooth(seg(t, DRY - 0.15, DRY + 0.4)))
	end
	-- 1. the floor rises before anything is seen: crumbs along three ways
	local ways: { (number) -> Vector3 } = {}
	for i = 1, 3 do
		local z0, z1 = ({ 0.55, -0.6, 0 })[i], ({ 1.7, -1.9, 0.2 })[i]
		table.insert(ways, function(u: number): Vector3
			return at(0, 0, 0) + dir * (1.9 * k + (far - 1.9 * k - (if i == 3 then 0.6 else 0) * k) * u) + side * ((z0 + (z1 - z0) * u) + 0.55 * math.sin(u * 9 + i * 2.1) * math.sin(math.pi * math.clamp(u, 0, 1))) * k + UP * (0.12 + 0.20 * math.sin(u * 14 + i)) * k
		end)
	end
	local dirt = Build.emitter(Build.anchor(job.model, CFrame.new(there)), { Name = "Dirt", TextureName = "flip_puff_4x4", Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(2 * k, 6 * k), SpreadAngle = Vector2.new(40, 40), Acceleration = Vector3.new(0, -6 * k, 0), Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(150, 122, 92)), LightEmission = 0, LightInfluence = 1, Size = Build.ns(0.35 * k, 1.0 * k), Transparency = Build.ns(0.25, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	local clodE = Build.emitter(dirt.Parent :: Instance, { Name = "Clods", TextureName = "flip_rock_4x4", Lifetime = NumberRange.new(0.45, 0.7), Speed = NumberRange.new(7 * k, 13 * k), SpreadAngle = Vector2.new(32, 32), Acceleration = Vector3.new(0, -44 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-300, 300), Color = Build.cs(rgb(120, 92, 66)), LightEmission = 0, LightInfluence = 1, Size = Build.ns(0.16 * k, 0.12 * k), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = ONCE })
	for i, way in ways do
		local set = stem(job, way, if phone then 2 else 3, 1)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			set(smooth(seg(t, 0.02 + 0.05 * i, 0.40 + 0.03 * i)) * (1 - 0.75 * smooth(seg(t, DRY + 0.15, DRY + 0.95))), (1.15 - 0.1 * i) * k * (1 - 0.5 * seg(t, DRY + 0.2, DRY + 0.9)), color(t), smooth(seg(t, DRY + 0.55, DRY + 0.98)))
			return false
		end)
		if i <= 2 then -- broken ground on both sides of the root
			for n = 1, if phone then 4 else 8 do
				local u = n / 8.5
				local p = way(u)
				local s = (if n % 2 == 0 then 1 else -1) * rng:NextNumber(0.28, 0.46)
				local size = v3(rng:NextNumber(0.35, 0.6), rng:NextNumber(0.16, 0.26), rng:NextNumber(0.25, 0.45)) * k
				local tone: Color3 = rgb(112, 88, 64):Lerp(rgb(74, 58, 46), rng:NextNumber())
				local clod = Build.part(job.model, CFrame.new(p), size, { Material = Enum.Material.Ground, Color = tone, Transparency = 1 })
				local turn = rng:NextNumber(0, 6)
				Runner.every(job, function(j: Job): boolean?
					local up = Motion.outBack(seg(j.t, 0.03 + 0.05 * i + u * 0.34, 0.16 + 0.05 * i + u * 0.34))
					local down = smooth(seg(j.t, DRY + 0.4, DRY + 1))
					clod.Transparency = if up > 0.01 and down < 1 then 0 else 1
					clod.CFrame = CFrame.new(v3(p.X, there.Y - 0.15 * k + (0.22 * up - 0.3 * down) * k, p.Z) + side * s * k) * CFrame.Angles(0, turn, 0) * CFrame.Angles(0.5 * up * math.sign(s), 0, 0.2)
					return down >= 1
				end)
			end
		end
	end
	local host = dirt.Parent :: BasePart
	Runner.every(job, function(j: Job): boolean?
		local u = seg(j.t, 0.04, 0.42)
		if u > 0 and u < 1 then
			host.CFrame = CFrame.new(ways[math.floor(j.t * 60) % 3 + 1](smooth(u)))
			dirt:Emit(1)
			clodE:Emit(if phone then 1 else 2)
		end
		return j.t > 0.5
	end)
	Runner.at(job, 0.43, function()
		host.CFrame = CFrame.new(there + UP * 0.2 * k)
		host.Size = v3(2.4, 0.1, 2.4) * k
		dirt:Emit(if phone then 7 else 14)
		clodE:Emit(if phone then 8 else 18)
	end)
	shoot(job, Build.emitter(host, { Name = "Ring", TextureName = "dust_ring", Lifetime = NumberRange.new(0.5), Speed = NumberRange.new(0.01), Orientation = FLAT, Color = Build.cs(rgb(190, 170, 130)), LightEmission = 0, Size = Build.ns(1.2 * k, 4.6 * k), Transparency = Build.ns(0.35, 1) }), 0.44, 1)

	-- 2. the vines: burst out around the target, wind around it, get tight, hold
	local COUNT = if phone then 3 else 5
	local leafHost = Build.anchor(job.model, CFrame.new(there))
	local leaf = Build.emitter(leafHost, { Name = "Leaf", TextureName = "leaf_unfold", Lifetime = NumberRange.new(2.0, 2.35), Speed = NumberRange.new(0), Rotation = NumberRange.new(-75, 75), RotSpeed = NumberRange.new(-3, 3), Color = Build.cs(WHITE), LightEmission = 0.05, LightInfluence = 0.8, Size = Build.ns(0.62 * k), Transparency = Build.ns({ 0, 0 }, { 0.9, 0 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.35 })
	local small = leaf:Clone()
	small.Name = "Small"
	small.Size = Build.ns(0.40 * k)
	small.Rotation = NumberRange.new(-150, 150)
	small.Parent = leafHost
	-- young leaves out of the broken ground along the roots: they hide where the roots go into the floor
	for n = 1, if phone then 5 else 14 do
		local u = (n - 0.6) / 14 * (if phone then 2.8 else 1)
		Runner.at(job, 0.16 + u * 0.42, function()
			local p = ways[n % 2 + 1](u)
			leafHost.CFrame = CFrame.new(v3(p.X, there.Y + 0.24 * k, p.Z) + side * rng:NextNumber(-0.35, 0.35) * k)
			small:Emit(1)
		end)
	end
	local tipHost = Build.anchor(job.model, CFrame.new(there))
	local tip = Build.emitter(tipHost, { Name = "Tip", TextureName = "glow_soft", Lifetime = NumberRange.new(0.12, 0.3), Speed = NumberRange.new(0, 1.5 * k), SpreadAngle = Vector2.new(180, 180), Color = Build.cs(rgb(198, 255, 130)), LightEmission = 0.9, Size = Build.ns(0.42 * k, 0), Transparency = Build.ns(0.25, 1), ZOffset = 0.6 })
	local bloomHost = Build.anchor(job.model, CFrame.new(there))
	for i = 1, COUNT do
		local a0 = i / COUNT * math.pi * 2 + 0.5
		local turn = (if i % 2 == 0 then -1 else 1) * rng:NextNumber(1.05, 1.35)
		local high = ({ 6.3, 5.2, 6.9, 4.6, 5.8 })[i]
		local start, full = 0.40 + 0.055 * i, 1.0 + 0.06 * i
		local tight = 0
		local function way(u0: number): Vector3
			local u = math.max(0, u0) -- a power of a number below zero is no number
			local a = a0 + turn * 2 * math.pi * u ^ 1.15 -- wide circles first, then it winds
			local r = 2.3 + (1.02 - 2.3) * smooth(math.clamp(u / 0.42, 0, 1)) + 1.5 * smooth(math.clamp((u - 0.80) / 0.2, 0, 1)) - 0.16 * tight * math.sin(math.pi * math.clamp(u, 0, 1))
			local y = -0.3 + high * (u ^ 0.92) - 0.9 * smooth(math.clamp((u - 0.86) / 0.14, 0, 1))
			return there + (dir * math.cos(a) * r * 1.05 + side * math.sin(a) * r + UP * y) * k
		end
		local set = stem(job, way, if phone then 4 else 6, 1)
		local fat = ({ 1.35, 1.1, 1.0, 1.25, 0.9 })[i] * k
		local put = 0
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < start then
				return false
			end
			local shown = Motion.outCubic(seg(t, start, full)) * (1 - 0.82 * smooth(seg(t, DRY + 0.06 * i, DRY + 0.8)))
			tight = Motion.outBack(seg(t, 1.02, 1.2)) * (1 - seg(t, DRY, DRY + 0.2)) + 0.18 * math.sin(t * 7 + i) * seg(t, 1.2, 1.4) * (1 - seg(t, DRY, DRY + 0.2))
			set(shown, fat * (1 + 0.10 * math.sin(math.pi * seg(t, 1.0, 1.25))) * (1 - 0.6 * smooth(seg(t, DRY + 0.1, DRY + 0.8))), color(t), smooth(seg(t, DRY + 0.45, DRY + 0.85)))
			if t < full - 0.05 then
				tipHost.CFrame = CFrame.new(way(shown))
				tip:Emit(1)
			end
			-- leaves come out behind the tip
			local want = math.floor(shown * (if phone then 6 else 13))
			if t < full and want > put then
				put = want
				local u = shown - 0.05
				local p = way(u)
				local out = v3(p.X - there.X, 0, p.Z - there.Z).Unit
				leafHost.CFrame = CFrame.new(p + out * 0.28 * k)
				if put % 3 == 0 then
					small:Emit(1)
				else
					leaf:Emit(1)
				end
			end
			return t > DRY + 0.9
		end)
		-- 3. the flowers, one after the other
		for n = 1, if phone then 1 else 2 do
			local u = if n == 1 then 0.995 else 0.44 + 0.05 * i
			local when = 0.98 + 0.075 * ((i * 2 + n * 3) % 9)
			local size = (if n == 1 then 0.98 else 0.62) * rng:NextNumber(0.9, 1.15) * k
			local e = Build.emitter(bloomHost, { Name = "Bloom", TextureName = "bloom", Lifetime = NumberRange.new(DRY + 0.62 - when), Speed = NumberRange.new(0), Rotation = NumberRange.new(-26, 26), Color = Build.cs(WHITE), LightEmission = 0.12, LightInfluence = 0.5, Size = Build.ns(size), Transparency = Build.ns({ 0, 0 }, { 0.92, 0 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.9 })
			Runner.at(job, when, function()
				bloomHost.CFrame = CFrame.new(way(u))
				e:Emit(1)
			end)
			Runner.at(job, when + 0.55, function() -- open: a breath of gold dust
				bloomHost.CFrame = CFrame.new(way(u))
				local gold = Build.emitter(bloomHost, { Name = "Pollen", TextureName = "glow_soft", Lifetime = NumberRange.new(0.6, 1.4), Speed = NumberRange.new(0.8 * k, 3.2 * k), SpreadAngle = Vector2.new(180, 180), Drag = 2.4, Acceleration = Vector3.new(0, 0.5 * k, 0), Color = Build.cs(rgb(255, 226, 120)), LightEmission = 0.9, Size = Build.ns(0.11 * k, 0.05 * k), Transparency = Build.ns({ 0, 0 }, { 0.6, 0.2 }, { 1, 1 }), ZOffset = 1 })
				gold:Emit(if phone then 4 else 9)
			end)
		end
	end
	-- small leaves hide the line where stem and floor meet
	local rim = Build.anchor(job.model, CFrame.new(there + UP * 0.35 * k))
	rim.Size = v3(4.4, 0.1, 3.6) * k
	local bush = leaf:Clone()
	bush.Name = "Bush"
	bush.Size = Build.ns(0.5 * k)
	bush.Rotation = NumberRange.new(-60, 60)
	bush.Lifetime = NumberRange.new(2.2, 2.7)
	bush.Parent = rim
	shoot(job, bush, 0.52, if phone then 8 else 18)
	-- the big one behind the target, and light that comes from it
	local big = Build.anchor(job.model, CFrame.new(there + UP * 5.0 * k - side * 1.5 * k))
	shoot(job, Build.emitter(big, { Name = "Halo", TextureName = "glow_soft", Lifetime = NumberRange.new(1.25), Speed = NumberRange.new(0), Color = Build.cs(rgb(255, 150, 200)), LightEmission = 0.8, Size = Build.ns(2 * k, 5.6 * k, 5.2 * k), Transparency = Build.ns(1, 0.62, 1), ZOffset = -3 }), 1.32, 1)
	shoot(job, Build.emitter(big, { Name = "BigBloom", TextureName = "bloom", Lifetime = NumberRange.new(2.1), Speed = NumberRange.new(0), Rotation = NumberRange.new(8), Color = Build.cs(WHITE), LightEmission = 0.12, LightInfluence = 0.4, Size = Build.ns(3.3 * k), Transparency = Build.ns({ 0, 0 }, { 0.92, 0 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = -2.6 }), 1.02, 1)
	local lamp = Build.light(big, rgb(255, 170, 200), 0, 18 * k)
	Runner.every(job, function(j: Job): boolean?
		lamp.Brightness = 1.1 * smooth(seg(j.t, 1.3, 1.75)) * (1 - smooth(seg(j.t, 2.2, 2.8)))
		return false
	end)
	-- petals and dry leaves drift down
	local cloud = Build.anchor(job.model, CFrame.new(there + UP * 5.4 * k))
	cloud.Size = v3(5, 2.4, 4) * k
	local petals = Build.emitter(cloud, { Name = "Petals", TextureName = "petal", Lifetime = NumberRange.new(1.5, 2.3), Speed = NumberRange.new(0.3 * k, 2.2 * k), SpreadAngle = Vector2.new(180, 180), Drag = 1.6, Acceleration = Vector3.new(-0.7, -3.4, 0.4) * k, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-170, 170), Color = Build.cs(WHITE), LightEmission = 0.12, LightInfluence = 0.5, Size = Build.ns(0.17 * k, 0.14 * k), Transparency = Build.ns({ 0, 0.05 }, { 0.8, 0.05 }, { 1, 1 }), ZOffset = 1.2 })
	shoot(job, petals, 1.62, if phone then 7 else 16)
	shoot(job, petals, 2.05, if phone then 5 else 12)
	shoot(job, petals, DRY, if phone then 6 else 16)
	local dry = Build.emitter(cloud, { Name = "DryLeaves", TextureName = "leaf", Lifetime = NumberRange.new(0.9, 1.1), Speed = NumberRange.new(0.5 * k, 3 * k), SpreadAngle = Vector2.new(180, 180), Drag = 1.2, Acceleration = Vector3.new(0, -7 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-240, 240), Color = Build.cs(rgb(168, 120, 62)), LightEmission = 0, LightInfluence = 1, Size = Build.ns(0.24 * k, 0.18 * k), Transparency = Build.ns({ 0, 0 }, { 0.75, 0 }, { 1, 1 }), ZOffset = 1 })
	shoot(job, dry, DRY + 0.05, if phone then 7 else 16)
	Screen.kick(job, 0.45, 0.35, 0.3, there, 60 * k)
end

------------------------------------------------------------------------------------------------ molten metal
-- what a smith sees: white, yellow, orange, cherry red, dark red, steel
local HEAT = { { 0, rgb(255, 246, 208) }, { 0.18, rgb(255, 200, 80) }, { 0.36, rgb(255, 138, 28) }, { 0.54, rgb(226, 72, 14) }, { 0.72, rgb(150, 26, 10) }, { 0.88, rgb(66, 20, 20) }, { 1, rgb(74, 82, 98) } }
local function heat(cooled: number): Color3
	for i = 2, #HEAT do
		local a, b = HEAT[i - 1], HEAT[i]
		if cooled <= (b[1] :: number) then
			return (a[2] :: Color3):Lerp(b[2] :: Color3, seg(cooled, a[1] :: number, b[1] :: number))
		end
	end
	return HEAT[#HEAT][2] :: Color3
end

local function forge(job: Job, k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random)
	local HIT, UPT, STEEL, BREAK = 0.30, 0.50, 1.02, 2.62
	local blow = at(4.65, 0, 0)
	local c = v3(there.X, there.Y, there.Z) - dir * 0.6 * k
	local hot = rgb(255, 170, 60)
	-- 1. the blow: one white moment, a fan of sparks, a ring of dust
	local anvil = Build.anchor(job.model, CFrame.new(blow + UP * 0.2 * k))
	shoot(job, Build.emitter(anvil, { Name = "Flash", TextureName = "star_impact", Lifetime = NumberRange.new(0.12), Speed = NumberRange.new(0), Rotation = NumberRange.new(20), Color = Build.cs(rgb(255, 236, 180)), LightEmission = 1, Size = Build.ns(1.6 * k, 2.6 * k), Transparency = Build.ns(0, 0.9), ZOffset = 2 }), HIT, 1)
	local sparks = Build.emitter(anvil, { Name = "Sparks", TextureName = "spark_streak", Lifetime = NumberRange.new(0.35, 0.95), Speed = NumberRange.new(9 * k, 30 * k), SpreadAngle = Vector2.new(74, 74), Drag = 1.1, Acceleration = Vector3.new(0, -46 * k, 0), Orientation = ALONG, Rotation = NumberRange.new(-90), Color = Build.cs(rgb(255, 244, 200), rgb(255, 150, 40), rgb(190, 40, 10)), LightEmission = 1, Size = Build.ns(0.42 * k, 0.12 * k), Transparency = Build.ns({ 0, 0 }, { 0.7, 0.1 }, { 1, 1 }), ZOffset = 1 })
	shoot(job, sparks, HIT, if phone then 16 else 44)
	shoot(job, Build.emitter(anvil, { Name = "Dust", TextureName = "dust_ring", Lifetime = NumberRange.new(0.45), Speed = NumberRange.new(0.01), Orientation = FLAT, Color = Build.cs(rgb(196, 176, 160)), LightEmission = 0.1, Size = Build.ns(1 * k, 4.4 * k), Transparency = Build.ns(0.35, 1) }), HIT + 0.01, 1)
	shoot(job, Build.emitter(anvil, { Name = "Net", TextureName = "crack_web", Lifetime = NumberRange.new(3), Speed = NumberRange.new(0.01), Orientation = FLAT, Color = Build.cs(rgb(20, 16, 20)), LightEmission = 0, Size = Build.ns(1.9 * k), Transparency = Build.ns({ 0, 0.15 }, { 0.7, 0.3 }, { 1, 1 }) }), HIT, 1)
	-- 2. the crack runs through the floor to the target
	local from0 = blow - dir * 0.5 * k
	local far = (c - from0).Magnitude
	local PIECES = 2
	for i = 1, PIECES do
		local set = plane(job, "magma_crack", 0.35, 0.02)
		local long = far / PIECES
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local u = seg(t, HIT + 0.02 + (i - 1) * 0.09, HIT + 0.02 + i * 0.09)
			local cooled = seg(t, HIT + 0.4 + i * 0.12, BREAK + 0.2)
			if u > 0 then
				local mid = from0 + dir * (long * (i - 1) + long * u / 2) + UP * 0.05 * k
				set(CFrame.fromMatrix(mid, side, UP, -dir) * CFrame.Angles(0, if i % 2 == 0 then 0 else math.pi, 0), 2.6 * k, long * u * 1.02, WHITE:Lerp(rgb(120, 40, 34), smooth(cooled)), 0.02 + 0.98 * smooth(seg(t, BREAK, BREAK + 0.7)))
			end
			return false
		end)
		do -- small spurts where it opens
			local h = Build.anchor(job.model, CFrame.new(from0 + dir * long * (i - 0.4) + UP * 0.15 * k))
			local e = sparks:Clone()
			e.Speed = NumberRange.new(7 * k, 16 * k)
			e.SpreadAngle = Vector2.new(26, 26)
			e.Parent = h
			shoot(job, e, HIT + 0.01 + i * 0.09, if phone then 4 else 8)
		end
	end
	-- 3. the floor lifts a moment before the metal comes
	for i = 1, if phone then 7 else 13 do
		local a = i * 2.399
		local r = rng:NextNumber(1.7, 2.9)
		local size = v3(rng:NextNumber(0.6, 1.1), rng:NextNumber(0.3, 0.5), rng:NextNumber(0.5, 0.9)) * k
		local tone: Color3 = rgb(92, 86, 96):Lerp(rgb(58, 54, 64), rng:NextNumber())
		local slab = Build.part(job.model, CFrame.new(c), size, { Material = Enum.Material.Slate, Color = tone, Transparency = 1 })
		local out = dir * math.cos(a) + side * math.sin(a)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local up = Motion.outBack(seg(t, UPT - 0.07 + 0.004 * i, UPT + 0.09 + 0.004 * i))
			local down = smooth(seg(t, BREAK + 0.3, BREAK + 0.9))
			slab.Transparency = if up > 0.01 and down < 1 then 0 else 1
			slab.CFrame = CFrame.lookAt(c + out * (r + 0.25 * up) * k + UP * (-0.25 + 0.38 * up - 0.5 * down) * k, c + UP * 0.1 * k) * CFrame.Angles(-0.55 * up, 0, 0.2 * math.sin(a * 3))
			return down >= 1
		end)
	end
	-- 4. pool and crown. The crown is one shape in three books: it rises (0.55 s), it gets a skin (1.3 s), it stands as steel
	local floorAt = Build.anchor(job.model, CFrame.new(c + UP * 0.09 * k))
	shoot(job, Build.emitter(floorAt, { Name = "Pool", TextureName = "molten_pool", Lifetime = NumberRange.new(BREAK + 0.8 - UPT), Speed = NumberRange.new(0.01), Orientation = FLAT, Rotation = NumberRange.new(30), Color = Build.cs(WHITE), LightEmission = 0.12, Size = Build.ns(3.4 * k, 3.9 * k, 3.9 * k), Transparency = Build.ns({ 0, 0 }, { 0.82, 0 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE }), UPT - 0.02, 1)
	local S = 4.3 * k
	local body = Build.anchor(job.model, CFrame.new(c + UP * 3.42 * k))
	local function crown(name: string, picture: string, from: number, life: number, emission: number, book: boolean)
		local props: { [string]: any } = { Name = name, TextureName = picture, Lifetime = NumberRange.new(life), Speed = NumberRange.new(0), Orientation = UPRIGHT, Color = Build.cs(WHITE), LightEmission = emission, LightInfluence = 0, Size = Build.ns(S), Transparency = Build.ns(0) }
		if book then
			props.FlipbookLayout, props.FlipbookMode = GRID, ONCE
		end
		shoot(job, Build.emitter(body, props), from, 1)
	end
	crown("Rise", "metal_crown", UPT, STEEL + 0.03 - UPT, 0.1, true)
	crown("Skin", "metal_cool", STEEL, 1.35, 0.06, true)
	crown("Steel", "metal_still", STEEL + 1.33, BREAK - STEEL - 1.33, 0, false)
	shoot(job, Build.emitter(body, { Name = "Glow", TextureName = "glow_soft", Lifetime = NumberRange.new(1.35), Speed = NumberRange.new(0), Color = Build.cs(rgb(255, 190, 90), rgb(255, 110, 30), rgb(180, 30, 10)), LightEmission = 1, Size = Build.ns(3 * k, 6.4 * k, 5.4 * k, 4.6 * k), Transparency = Build.ns(0.55, 0.66, 0.84, 1), ZOffset = -1.5 }), UPT, 1)
	local lamp = Build.light(body, hot, 0, 26 * k)
	local lampHit = Build.light(anvil, hot, 0, 16 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		lampHit.Brightness = if t > HIT then 2.4 * math.exp(-7 * (t - HIT)) else 0
		lamp.Color = heat(0.18 + 0.6 * seg(t, UPT, STEEL + 1))
		lamp.Brightness = if t > UPT then 2.6 * smooth(seg(t, UPT, UPT + 0.12)) * (1 - smooth(seg(t, UPT + 0.2, STEEL + 1.1))) else 0
		return false
	end)
	-- 5. drops: real balls that get long when they are fast, get dark on the way and lie flat on the floor
	for i = 1, if phone then 9 else 20 do
		local a = i * 2.399 + 0.4
		local first: Color3 = heat(0)
		local size = rng:NextNumber(0.14, 0.36) * k
		local speed = (dir * math.cos(a) + side * math.sin(a)) * rng:NextNumber(3, 11) * k + UP * rng:NextNumber(13, 25) * k
		local born = UPT + rng:NextNumber(0.02, 0.2)
		local from = c + (dir * math.cos(a) + side * math.sin(a)) * 1.1 * k + UP * 0.6 * k
		local drop = Build.part(job.model, CFrame.new(from), Vector3.one * size, { Shape = Enum.PartType.Ball, Color = first, Transparency = 1 })
		local G = 46 * k
		local fall = (speed.Y + math.sqrt(speed.Y ^ 2 + 2 * G * 0.55 * k)) / G
		local slow = 0.75 + size / k * 2.2
		Runner.every(job, function(j: Job): boolean?
			local s = j.t - born
			if s < 0 then
				return false
			end
			local cooled = math.min(1, s / slow)
			drop.Color = heat(cooled)
			drop.Material = if cooled < 0.8 then Enum.Material.Neon else Enum.Material.Metal
			if s < fall then
				local v = speed - UP * G * s
				local long = 1 + math.min(1.4, v.Magnitude / k * 0.05)
				drop.Size = v3(size / math.sqrt(long), size / math.sqrt(long), size * long)
				local p = from + speed * s - UP * G * s * s / 2
				drop.CFrame = CFrame.lookAt(p, p + v)
			else
				local q = 1 + 0.9 * Motion.outBack(math.min(1, (s - fall) / 0.12))
				local p = from + speed * fall
				drop.Size = v3(size * q, size / q / q * 1.3, size * q)
				drop.CFrame = CFrame.new(p.X, there.Y + size / q / q * 0.5, p.Z)
			end
			drop.Transparency = seg(j.t, BREAK + 0.5, BREAK + 0.95)
			return false
		end)
	end
	local up = Build.anchor(job.model, CFrame.new(c + UP * 0.6 * k))
	up.Size = v3(2.6, 0.2, 2.6) * k
	local rain = sparks:Clone()
	rain.Speed = NumberRange.new(12 * k, 34 * k)
	rain.SpreadAngle = Vector2.new(34, 34)
	rain.Lifetime = NumberRange.new(0.6, 1.4)
	rain.Parent = up
	shoot(job, rain, UPT + 0.02, if phone then 16 else 40)
	shoot(job, rain, UPT + 0.14, if phone then 8 else 22)
	-- smoke over the skin
	local smoke = Build.emitter(up, { Name = "Smoke", TextureName = "flip_mist_4x4", Lifetime = NumberRange.new(1.1, 1.7), Speed = NumberRange.new(1.5 * k, 3.6 * k), SpreadAngle = Vector2.new(18, 18), Acceleration = Vector3.new(0, 1.4 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-20, 20), Color = Build.cs(rgb(196, 188, 196)), LightEmission = 0.05, Size = Build.ns(0.8 * k, 2.2 * k), Transparency = Build.ns({ 0, 1 }, { 0.2, 0.72 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.5 })
	for i = 0, 4 do
		shoot(job, smoke, STEEL + 0.1 + i * 0.24, if phone then 1 else 2)
	end
	shoot(job, Build.emitter(body, { Name = "Glint", TextureName = "glint_star4", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(60), Color = Build.cs(rgb(236, 244, 255)), LightEmission = 1, Size = Build.ns(0, 1.5 * k, 0), Transparency = Build.ns(0), ZOffset = 3 }), BREAK - 0.36, 1)
	-- 6. the steel breaks: splinters where the jets were
	for i = 1, if phone then 12 else 30 do
		local a = i * 2.399
		local h = rng:NextNumber(0.4, 5.8)
		local out = dir * math.cos(a) + side * math.sin(a)
		local from = c + out * (1.5 + 0.12 * h) * k + UP * h * k
		local size = v3(rng:NextNumber(0.10, 0.2), rng:NextNumber(0.4, 1.25), rng:NextNumber(0.16, 0.42)) * k
		local tone: Color3 = rgb(110, 122, 142):Lerp(rgb(58, 64, 80), rng:NextNumber())
		local piece = Build.part(job.model, CFrame.new(from), size, { Material = Enum.Material.Metal, Color = tone, Transparency = 1 })
		fling(job, BREAK, piece, from, out * rng:NextNumber(1.5, 7) * k + UP * rng:NextNumber(-1, 6) * k, there.Y + 0.08 * k, v3(rng:NextNumber(-7, 7), rng:NextNumber(-5, 5), rng:NextNumber(-7, 7)), rng:NextNumber(0.8, 1.05))
	end
	shoot(job, Build.emitter(body, { Name = "Break", TextureName = "burst_shards", Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Color = Build.cs(rgb(220, 232, 250)), LightEmission = 0.7, Size = Build.ns(3 * k, 4.6 * k), Transparency = Build.ns(0.2, 1), ZOffset = 1 }), BREAK, 1)
	Screen.kick(job, HIT, 0.9, 0.4, blow, 70 * k)
	Screen.kick(job, UPT, 0.7, 0.45, c, 70 * k)
end

------------------------------------------------------------------------------------------------ sound
local function sound(job: Job, k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random)
	local CLAP = { 0.22, 0.82, 1.62 }
	local HANDS = { at(1.95, 3.1, 0), at(1.95, 2.85, 0), at(2.0, 1.95, 0) }
	local POWER = { 0.55, 0.8, 1.35 }
	local cyan, pink = rgb(120, 236, 255), rgb(255, 150, 214)
	local middle = at(4.9, 0.05, 0)
	local lying = CFrame.fromMatrix(middle, dir, UP, dir:Cross(UP))
	-- how much the air shakes at a moment
	local function shake(t: number): number
		local s = 0
		for i, c in CLAP do
			if t > c then
				s += POWER[i] * math.exp(-(t - c) * (if i == 3 then 5 else 4.2))
			end
		end
		return s
	end
	-- 1. sand on the floor: it dances while the tone is loud and lies down where the plate stands still. A higher tone makes a finer figure
	local figures = { plane(job, "chladni_1", 0, 0.01), plane(job, "chladni_2", 0, 0.01), plane(job, "chladni_3", 0, 0.01) }
	local until_ = { CLAP[2] + 0.02, CLAP[3] + 0.03, 99 }
	local END = 2.75
	local size = { 11.5, 13, 15.5 }
	for i, set in figures do
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local come = seg(t, CLAP[i] + 0.05, CLAP[i] + 0.26)
			local go = if i < 3 then seg(t, until_[i], until_[i] + 0.09) else smooth(seg(t, END, END + 0.45))
			if come > 0 and go < 1 then
				local w = shake(t)
				local wob = 0.012 * w * math.sin(t * 190 + i)
				set(lying * CFrame.new(wob * 3, 0, -wob * 2) * CFrame.Angles(0, math.rad(({ 0, 22, 45 })[i]), 0), size[i] * k * (1.10 - 0.10 * Motion.outCubic(come) + wob), size[i] * k * (1.10 - 0.10 * Motion.outCubic(come) - wob), WHITE, 1 - smooth(come) * (1 - go))
			else
				set(lying, 0, 0, WHITE, 1)
			end
			return go >= 1
		end)
	end
	local plate = Build.anchor(job.model, CFrame.new(middle))
	plate.Size = v3(11, 0.1, 9) * k
	local grains = Build.emitter(plate, { Name = "Grains", TextureName = "glow_soft", Lifetime = NumberRange.new(0.16, 0.42), Speed = NumberRange.new(3 * k, 11 * k), SpreadAngle = Vector2.new(16, 16), Acceleration = Vector3.new(0, -52 * k, 0), Color = Build.cs(rgb(250, 224, 170)), LightEmission = 0.15, Size = Build.ns(0.075 * k, 0.05 * k), Transparency = Build.ns({ 0, 0 }, { 0.8, 0.1 }, { 1, 1 }), ZOffset = 0.3 })
	-- 2. pebbles hop on the floor, every clap a little higher
	for i = 1, if phone then 10 else 24 do
		local p = at(0, 0, 0) + dir * rng:NextNumber(2.2, 11) * k + side * rng:NextNumber(-3.6, 4.2) * k
		local s = rng:NextNumber(0.12, 0.34) * k
		local tone: Color3 = rgb(134, 138, 158):Lerp(rgb(84, 86, 108), rng:NextNumber())
		local stone = Build.part(job.model, CFrame.new(p + UP * s * 0.35), v3(s * 1.2, s * 0.8, s), { Material = Enum.Material.Slate, Color = tone, Transparency = 1 })
		local late = (p - at(1.6, 0, 0)).Magnitude / (46 * k)
		local own, spin = rng:NextNumber(0.7, 1.25), rng:NextNumber(-9, 9)
		local thrown = dir * rng:NextNumber(5, 13) * k + side * rng:NextNumber(-3, 3) * k
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local y, a, slip = 0, i * 1.3, 0
			for n, c in CLAP do
				local s0 = t - c - late
				if s0 > 0 then -- three hops, each one lower
					local v, x = POWER[n] * own * 13, s0
					for _ = 1, 3 do
						local d = 2 * v / 60
						if x < d then
							y = math.max(y, (v * x - 30 * x * x) * k)
							break
						end
						x -= d
						v *= 0.5
					end
					a += spin * math.min(s0, 0.5) * POWER[n]
					if n == 3 then
						slip = 1 - math.exp(-3.4 * s0)
					end
				end
			end
			stone.Transparency = 1 - smooth(seg(t, 0.02, 0.1)) * (1 - seg(t, 2.8, 3.2))
			stone.CFrame = CFrame.new(p + thrown * slip * 0.32 + UP * (s * 0.35 + y)) * CFrame.Angles(a, i, a * 0.6)
			return false
		end)
	end
	-- 3. the tone you can see: a row of thin bars between the hands and the target, their height is the wave that runs through
	local BARS = if phone then 14 else 30
	for i = 1, BARS do
		local x = 2.6 + (i - 1) / (BARS - 1) * 5.2
		local bar = Build.part(job.model, CFrame.new(at(x, 3, 0)), v3(0.05, 0.05, 0.05) * k, { Color = cyan, Transparency = 1 })
		local env = math.sin(math.pi * (i - 0.5) / BARS) ^ 0.6
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local h, tint = 0, 0
			for n, c in CLAP do
				local s0 = t - c - (x - 2) / 40
				if s0 > 0 then
					local loud = POWER[n] * math.exp(-s0 * (if n == 3 then 6.5 else 5)) * math.min(1, s0 / 0.03)
					h += loud * (0.25 + 0.75 * math.abs(math.sin(x * ({ 2.3, 4.1, 7.3 })[n] - s0 * 34) * math.cos(x * 1.7 + s0 * 13)))
					tint = math.max(tint, if n == 3 then loud else 0)
				end
			end
			local y = if t < CLAP[3] then 2.95 else 2.6
			bar.Transparency = if h < 0.02 then 1 else 0.12
			bar.Color = cyan:Lerp(WHITE, math.min(1, h * 0.5)):Lerp(pink, math.min(0.7, tint * (i / BARS)))
			bar.Size = v3(0.075, math.max(0.05, 3.3 * h * env), 0.075) * k
			bar.CFrame = CFrame.lookAt(at(x, y, 0), at(x, y, 0) + dir)
			return false
		end)
	end
	-- 4. every clap: a hard little star in the hands, fronts of pressure that fly and open, a ring on the floor whose line is the tone
	for n, c in CLAP do
		local power = POWER[n]
		local hands = HANDS[n]
		local spot = Build.anchor(job.model, CFrame.new(hands))
		shoot(job, Build.emitter(spot, { Name = "Clap", TextureName = "star_impact", Lifetime = NumberRange.new(0.1), Speed = NumberRange.new(0), Rotation = NumberRange.new(35 * n), Color = Build.cs(rgb(226, 250, 255)), LightEmission = 1, Size = Build.ns(0.8 * power * k, 1.9 * power * k), Transparency = Build.ns(0, 0.8), ZOffset = 1.5 }), c, 1)
		shoot(job, Build.emitter(spot, { Name = "Ring", TextureName = "ring_thin", Lifetime = NumberRange.new(0.2), Speed = NumberRange.new(0), Color = Build.cs(cyan), LightEmission = 0.9, Size = Build.ns(0.4 * k, 3.2 * power * k), Transparency = Build.ns(0.1, 1), ZOffset = 1 }), c + 0.01, 1)
		shoot(job, grains, c + 0.01, if phone then 14 else ({ 26, 40, 60 })[n])
		shoot(job, grains, c + 0.09, if phone then 8 else ({ 14, 24, 40 })[n])
		local lamp = Build.light(spot, cyan, 0, 14 * k)
		Runner.every(job, function(j: Job): boolean?
			lamp.Brightness = if j.t > c then 1.7 * power * math.exp(-9 * (j.t - c)) else 0
			return j.t > c + 0.6
		end)
		for i = 1, if phone then 1 + n else 2 + n do
			local up, flat = plane(job, "press_arc", 0.45, 0.4), if phone then nil else plane(job, "press_arc", 0.45, 0.3)
			local born = c + 0.012 + (i - 1) * 0.052
			local tall, reach = (4.2 + 2.6 * power) * k, (if n == 3 then 15 else 7.4) * k
			Runner.every(job, function(j: Job): boolean?
				local s = j.t - born
				if s < 0 then
					return false
				end
				local life = if n == 3 then 0.52 else 0.34
				local u = s / life
				local x = reach * (1 - (1 - math.min(1, u)) ^ 1.5)
				local size2 = tall * (0.30 + 0.85 * math.min(1, u) ^ 0.7) * (1 - 0.10 * (i - 1))
				local clear = 0.05 + 0.13 * (i - 1) + 0.95 * smooth(seg(u, 0.35, 1))
				-- the bright front of the picture lies at 0.38 of its width in front of the middle
				local p = hands + dir * (x - 0.38 * size2) + UP * (if n == 3 then 0.9 * k * math.min(1, u * 2) else 0)
				up(CFrame.fromMatrix(p, dir, dir:Cross(UP) * -1 * -1, -UP), size2, size2, WHITE, clear)
				if flat then
					flat(CFrame.fromMatrix(p, dir, UP, dir:Cross(UP)), size2, size2 * 0.9, WHITE, math.min(1, clear + 0.35))
				end
				return u >= 1
			end)
		end
		local ring = plane(job, "tone_ring", 0.85, 0.03)
		local ring2 = plane(job, "ring_thin", 0.6, 0.02)
		Runner.every(job, function(j: Job): boolean?
			local s = j.t - c
			if s < 0 then
				return false
			end
			local u = s / (0.55 + 0.12 * n)
			local open = 1 - (1 - math.min(1, u)) ^ 2.4
			local base = CFrame.new(v3(hands.X, there.Y + 0.07 * k, hands.Z))
			ring(base * CFrame.Angles(0, n + s * 1.2, 0), (2 + 19 * power * open) * k, (2 + 19 * power * open) * k, cyan:Lerp(WHITE, 0.3), 0.10 + 0.9 * smooth(seg(u, 0.25, 1)))
			ring2(base, (2 + 25 * power * open) * k, (2 + 25 * power * open) * k, if n == 3 then pink else cyan, 0.55 + 0.45 * seg(u, 0, 0.8))
			return u >= 1
		end)
		Screen.kick(job, c, 0.35 * n * n * 0.32, 0.3 + 0.05 * n, hands, 60 * k)
	end
	-- 5. the last one hits: dust leaves the floor in a wall, the colours go away for a blink
	local hit = CLAP[3] + 0.10
	local wall = Build.anchor(job.model, CFrame.new(there + UP * 0.25 * k))
	shoot(job, Build.emitter(wall, { Name = "Wall", TextureName = "dust_ring", Lifetime = NumberRange.new(0.6), Speed = NumberRange.new(0.01), Orientation = FLAT, Color = Build.cs(rgb(206, 204, 220)), LightEmission = 0.15, Size = Build.ns(2 * k, 8.5 * k), Transparency = Build.ns(0.3, 1) }), hit, 1)
	shoot(job, Build.emitter(wall, { Name = "Puffs", TextureName = "flip_puff_4x4", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.5, 0.95), Speed = NumberRange.new(9 * k, 24 * k), SpreadAngle = Vector2.new(12, 34), Drag = 3.4, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(212, 206, 214)), LightEmission = 0.05, Size = Build.ns(0.6 * k, 1.9 * k), Transparency = Build.ns(0.35, 1), FlipbookLayout = GRID, FlipbookMode = ONCE }), hit, if phone then 7 else 16)
	wall.CFrame = CFrame.lookAt(wall.Position, wall.Position + dir)
	local starAt = Build.anchor(job.model, CFrame.new(there + UP * 2.6 * k - dir * 0.8 * k))
	shoot(job, Build.emitter(starAt, { Name = "Hit", TextureName = "flip_starburst_4x4", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Color = Build.cs(rgb(230, 250, 255)), LightEmission = 0.9, Size = Build.ns(3.4 * k), Transparency = Build.ns(0.05, 0.4), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 1.5 }), hit, 1)
	Screen.pulse(job, CLAP[3], 0.34, rgb(236, 244, 255), 0.02, 0.16, -0.7)
end

------------------------------------------------------------------------------------------------ time
local function still(job: Job, k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random)
	local STOP, GO = 0.02, 3.02
	local BLOWS = { 1.70, 1.89, 2.09 }
	local gold, pale, blue = rgb(255, 214, 130), rgb(255, 244, 214), rgb(140, 206, 255)
	-- the clock of everything that is not the user: runs, stops within a blink, jumps ahead when it goes on. It is the time the world has lived
	local function world(t: number): number
		if t < STOP then
			return t
		elseif t < GO then
			return STOP + 0.055 * (1 - math.exp(-(t - STOP) * 18)) + 0.012 * (t - STOP)
		end
		return STOP + 0.055 + 0.036 + (t - GO) * 1.0 + 0.16 * (1 - math.exp(-(t - GO) * 9))
	end
	local palm = at(2.75, 3.5, 0.3)
	-- 1. the shell of stopped time runs out of the palm
	local palmAt = Build.anchor(job.model, CFrame.new(palm))
	for i = 0, 1 do
		shoot(job, Build.emitter(palmAt, { Name = "Shell", TextureName = "time_shell", Lifetime = NumberRange.new(0.62 + 0.12 * i), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(if i == 0 then 26 else -18), Color = Build.cs(if i == 0 then WHITE else gold), LightEmission = 0.65, Size = Build.ns({ 0, 0.3 * k }, { 0.25, 5.4 * k }, { 1, 15 * k }), Transparency = Build.ns({ 0, 0 }, { 0.4, 0.2 }, { 1, 1 }), ZOffset = 1 }), STOP + 0.09 * i, 1)
	end
	shoot(job, Build.emitter(palmAt, { Name = "Star", TextureName = "glint_star4", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(90), Color = Build.cs(pale), LightEmission = 1, Size = Build.ns(0.4 * k, 2.3 * k, 0), Transparency = Build.ns(0), ZOffset = 2 }), STOP - 0.01, 1)
	local lamp = Build.light(palmAt, gold, 0, 20 * k)
	-- 2. the dial under both. The hands turn madly, get slow and stand on twelve; when time goes on they race
	local mid = v3(0, there.Y + 0.05 * k, 0) + (at(0, 0, 0) + (there - at(0, 0, 0)) * 0.55) * v3(1, 0, 1)
	local base = CFrame.fromMatrix(mid, side, UP, -dir) -- twelve lies towards the target
	local dial, long, short = plane(job, "clock_dial", 0.75, 0.02), plane(job, "clock_hand", 0.8, 0.05), plane(job, "clock_hand", 0.8, 0.04)
	local under = plane(job, "glow_soft", 0, 0)
	local wheels: { { any } } = {}
	for i, g in { { -5.2, 4.4, 3.3, 1 }, { 6.6, 3.8, 2.5, -1.35 }, { 4.3, -5.0, 3.9, -0.85 }, { -3.4, -4.7, 2.3, 1.45 } } do
		if i <= (if phone then 2 else 4) then
			table.insert(wheels, { plane(job, "gear", 0.1, 0.01), g[1], g[2], g[3], g[4] })
		end
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local come, go = Motion.outCubic(seg(t, STOP, 0.42)), smooth(seg(t, GO + 0.25, GO + 0.85))
		local clear = 1 - smooth(seg(t, STOP, 0.2)) * (1 - go)
		local race = Motion.inCubic(seg(t, GO - 0.04, GO + 0.7))
		local tick = 0
		for i = 1, 6 do -- it wants to go on, but it cannot: a small jump and back
			tick += math.exp(-(t - 0.55 - i * 0.4) * 16) * (if t > 0.55 + i * 0.4 and t < GO then 1 else 0)
		end
		local a = -math.rad(900) * (1 - Motion.outCubic(seg(t, STOP - 0.05, 0.62))) + math.rad(5) * tick * math.cos(t * 60) + math.rad(1500) * race
		local size = 15.5 * k * (0.35 + 0.65 * come) * (1 + 0.12 * go)
		dial(base * CFrame.Angles(0, -math.rad(50) * (1 - come) - race * 0.6, 0), size, size, gold, clear)
		long(base * CFrame.new(0, 0.02 * k, 0) * CFrame.Angles(0, -a, 0), size * 0.80, size * 0.80, pale, clear)
		short(base * CFrame.new(0, 0.015 * k, 0) * CFrame.Angles(0, -a / 12 - 0.9, 0), size * 0.52, size * 0.52, pale, clear)
		under(base, size * 1.35, size * 1.35, rgb(10, 12, 30), 1 - 0.62 * (1 - clear))
		for _, w in wheels do
			local s = (w[4] :: number) * k * Motion.outBack(seg(t, 0.12, 0.42)) * (1 - 0.3 * go)
			local turn = (w[5] :: number) * (1.6 * (Motion.outCubic(seg(t, 0.05, 0.62)) - 1) + 0.03 * tick * math.cos(t * 60) + 6 * race);
			(w[1] :: any)(base * CFrame.new((w[2] :: number) * k, 0.01 * k, (w[3] :: number) * k) * CFrame.Angles(0, turn, 0), s, s, WHITE, clear)
		end
		lamp.Brightness = if t > STOP then 2 * math.exp(-5 * (t - STOP)) else 0
		return go >= 1
	end)
	-- 3. what was in the air stays there: leaves, stones from the jump, grains of dust
	local leaves = {}
	for i = 1, if phone then 9 else 22 do
		local set = plane(job, "leaf", 0.05, 0.1)
		local p = at(rng:NextNumber(-2, 11), rng:NextNumber(0.8, 7.4), rng:NextNumber(-3.4, 3.2))
		leaves[i] = { set = set, p = p, v = (dir * rng:NextNumber(-9, -4) + UP * rng:NextNumber(-2.2, 0.8) + side * rng:NextNumber(-1, 1)) * k, a = v3(rng:NextNumber(0, 6), rng:NextNumber(0, 6), rng:NextNumber(0, 6)), w = v3(rng:NextNumber(-7, 7), rng:NextNumber(-5, 5), rng:NextNumber(-7, 7)), s = rng:NextNumber(0.4, 0.75) * k, c = ({ rgb(206, 92, 52), rgb(228, 152, 64), rgb(176, 64, 56) })[i % 3 + 1] }
	end
	Runner.every(job, function(j: Job): boolean?
		local w = world(j.t)
		local clear = 1 - smooth(seg(j.t, 0, 0.04)) * (1 - smooth(seg(j.t, GO + 0.7, GO + 1.3)))
		for i, l in leaves do
			local sway = math.sin(w * 6 + i) * 0.5 * k
			local p = l.p + l.v * (w - STOP) + UP * sway
			if p.Y < there.Y + 0.1 then
				p = v3(p.X, there.Y + 0.1, p.Z)
			end
			local r = l.a + l.w * (w - STOP)
			l.set(CFrame.new(p) * CFrame.Angles(r.X, r.Y, r.Z), l.s, l.s, l.c, clear)
		end
		return false
	end)
	for i = 1, if phone then 6 else 14 do
		local s = rng:NextNumber(0.12, 0.32) * k
		local tone: Color3 = rgb(148, 142, 150):Lerp(rgb(96, 92, 108), rng:NextNumber())
		local stone = Build.part(job.model, CFrame.new(there), v3(s, s * 0.8, s * 1.1), { Material = Enum.Material.Slate, Color = tone, Transparency = 1 })
		local from = there + dir * rng:NextNumber(0.4, 3) * k + side * rng:NextNumber(-1.8, 1.8) * k
		local v = (dir * rng:NextNumber(-1, 5) + UP * rng:NextNumber(9, 17) + side * rng:NextNumber(-4, 4)) * k
		local spin = v3(rng:NextNumber(-9, 9), rng:NextNumber(-9, 9), 3)
		Runner.every(job, function(j: Job): boolean?
			local w = world(j.t) + 0.10 -- the jump was a moment before the stop
			local p = from + v * w - UP * 30 * k * w * w
			stone.Transparency = 1 - smooth(seg(j.t, 0, 0.03)) * (1 - seg(j.t, GO + 0.8, GO + 1.2))
			stone.CFrame = CFrame.new(p.X, math.max(there.Y + s * 0.4, p.Y), p.Z) * CFrame.Angles(spin.X * w, spin.Y * w + i, spin.Z * w)
			return false
		end)
	end
	local air = Build.anchor(job.model, CFrame.new(mid + UP * 3.6 * k))
	air.Size = v3(11, 6, 7) * k
	shoot(job, Build.emitter(air, { Name = "Motes", TextureName = "glow_soft", Lifetime = NumberRange.new(2.5, 2.95), Speed = NumberRange.new(0.02), Color = Build.cs(pale), LightEmission = 0.85, Size = Build.ns(0.05 * k), Transparency = Build.ns({ 0, 1 }, { 0.08, 0.25 }, { 0.92, 0.25 }, { 1, 1 }) }), 0.1, if phone then 14 else 40)
	-- 4. each blow leaves its mark and nothing happens
	local marks = { at(6.0, 3.6, 1.05), at(5.85, 2.75, 0.5), at(6.1, 4.5, 0.8) }
	for i, when in BLOWS do
		local spot = Build.anchor(job.model, CFrame.new(marks[i]))
		local size = ({ 1.25, 1.1, 1.6 })[i] * k
		local off = GO + ({ 0, 0.05, 0.11 })[i]
		shoot(job, Build.emitter(spot, { Name = "Mark", TextureName = "frozen_hit", Lifetime = NumberRange.new(off - when + 0.02), Speed = NumberRange.new(0), Rotation = NumberRange.new(40 * i), RotSpeed = NumberRange.new(0), Color = Build.cs(WHITE), LightEmission = 0.3, Size = Build.ns({ 0, size * 0.3 }, { 0.06, size * 1.25 }, { 0.12, size }, { 1, size }), Transparency = Build.ns(0.06), ZOffset = 1.6 + 0.2 * i }), when, 1)
		shoot(job, Build.emitter(spot, { Name = "MarkRing", TextureName = "time_shell", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), Color = Build.cs(pale), LightEmission = 0.7, Size = Build.ns(0.3 * k, 1.7 * k), Transparency = Build.ns(0.1, 1), ZOffset = 1.4 }), when, 1)
		-- 5. time goes on: all of them at once
		shoot(job, Build.emitter(spot, { Name = "Burst", TextureName = "flip_starburst_4x4", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), Rotation = NumberRange.new(50 * i), Color = Build.cs(pale), LightEmission = 0.95, Size = Build.ns(size * 2.5, size * 3), Transparency = Build.ns(0, 0.4), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 2 }), off, 1)
		shoot(job, Build.emitter(spot, { Name = "Wave", TextureName = "ring_thin", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Color = Build.cs(if i == 3 then blue else gold), LightEmission = 0.9, Size = Build.ns(0.6 * k, (3.4 + i) * k), Transparency = Build.ns(0, 1), ZOffset = 1.2 }), off, 1)
		shoot(job, Build.emitter(spot, { Name = "Splinters", TextureName = "shard", Lifetime = NumberRange.new(0.3, 0.75), Speed = NumberRange.new(10 * k, 30 * k), SpreadAngle = Vector2.new(180, 180), Drag = 2.6, Acceleration = Vector3.new(0, -24 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-300, 300), Color = Build.cs(pale, gold), LightEmission = 0.8, Size = Build.ns(0.26 * k, 0.08 * k), Transparency = Build.ns({ 0, 0 }, { 0.7, 0.1 }, { 1, 1 }), ZOffset = 1 }), off, if phone then 6 else 15)
		Screen.kick(job, off, 0.35 + 0.3 * i, 0.32, marks[i], 60 * k)
	end
	local snap = Build.anchor(job.model, CFrame.new(at(4.5, 4.25, 2.1)))
	shoot(job, Build.emitter(snap, { Name = "Snap", TextureName = "glint_star4", Lifetime = NumberRange.new(0.16), Speed = NumberRange.new(0), Color = Build.cs(pale), LightEmission = 1, Size = Build.ns(1.3 * k, 0.2 * k), Transparency = Build.ns(0), ZOffset = 2 }), GO - 0.02, 1)
	shoot(job, Build.emitter(snap, { Name = "SnapShell", TextureName = "time_shell", Lifetime = NumberRange.new(0.4), Speed = NumberRange.new(0), Color = Build.cs(gold), LightEmission = 0.7, Size = Build.ns(0.4 * k, 13 * k), Transparency = Build.ns(0.1, 1), ZOffset = 1 }), GO, 1)
	-- the colours leave the world while it stands
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "VfxKit_Still"
	cc.Parent = Lighting
	Runner.onCleanup(job, function()
		cc:Destroy()
	end)
	Runner.every(job, function(j: Job): boolean?
		local h = smooth(seg(j.t, STOP, 0.36)) * (1 - seg(j.t, GO - 0.01, GO + 0.05))
		cc.Saturation, cc.Contrast, cc.TintColor = -0.62 * h, 0.08 * h, WHITE:Lerp(rgb(214, 226, 255), h)
		return false
	end)
end

local KINDS: { [string]: (Job, number, Frame, Vector3, Vector3, Vector3, boolean, Random) -> () } = { grow = grow, forge = forge, sound = sound, still = still }

function Wonders.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local fwd = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local here = cf.Position
	local there: Vector3 = ctx.target or here + fwd * 9 * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		fwd = flat.Unit
	end
	there = here + fwd * math.max(flat.Magnitude, 6 * k) -- nearer than 6 studs the way of root, crack and wave has no length
	local side = fwd:Cross(UP)
	local function at(x: number, y: number, z: number): Vector3
		return here + (fwd * x + UP * y + side * z) * k
	end
	KINDS[kind](job, k, at, there, fwd, side, not Quality.allows(2), Random.new(ctx.seed or 5))
	Sounds.at(job, 0, "wonder_" .. kind, Build.anchor(job.model, CFrame.new(at(4.5, 2, 0))), 1, 160 * k)
end

return Wonders
