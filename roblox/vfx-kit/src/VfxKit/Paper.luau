--!strict
-- Paper: a dragon folded out of a hundred pages (movement: PaperMoves.luau, pictures: tools/paper_textures.py).
--   dragon = he claps, a scroll jumps open, pages whirl up and fold themselves one after the other into the body of a dragon that crawls out of the scroll.
--            It roars over him, dives, takes the man in its jaws, carries him over the top, shakes him and goes head first into the ground: every ring turns back into pages, cranes fly off
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Paper.REACH in front). ctx.character / ctx.targetCharacter = both people.
-- The mouth flies along Paper.WAY (time, ahead, up, to the right). While it holds him it follows his real chest if the game moves him along that way.
-- What the game does itself: play both movements, move the target along Paper.mouth(t) from TIMES.bite to TIMES.slam, damage at bite and slam.
-- Light on purpose: the dragon is made of plain parts in one table (no meshes, no joints); a phone gets fewer rings.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local Cuts = require(script.Parent.Cuts)
local Veils = require(script.Parent.Veils)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID = Enum.ParticleFlipbookLayout.Grid4x4
local FRONT = Enum.NormalId.Front
local seg, smooth, plane = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane
local burst, ring, limbs = Marvels.tools.burst, Marvels.tools.ring, Marvels.tools.limbs
local streakCard = Cuts.tools.streakCard
local setFloor, cloud = Veils.tools.setFloor, Veils.tools.cloud

local Paper = {}
Paper.LIFE = 6.2
Paper.REACH = 12.5
-- moments for the game: the clap, the head leaves the scroll, the roar, the dive, the bite, into the ground
Paper.TIMES = { clap = 0.30, out = 0.95, roar = 1.98, dive = 2.36, bite = 2.66, slam = 4.05 }
-- the way of the mouth: time, ahead, up, to the right (the same table stands in tools/preview/bodies9.py)
Paper.WAY = {
	{ 0.95, 2.8, 0.2, 1.4 }, { 1.12, 4.8, 2.4, 1.9 }, { 1.36, 3.6, 6.2, 1.4 }, { 1.60, -0.6, 8.9, 0.4 }, { 1.85, -1.4, 9.7, -3.0 }, { 2.10, 2.4, 9.9, -2.8 }, { 2.36, 4.4, 9.0, -0.8 },
	{ 2.54, 8.6, 5.2, 0.2 }, { 2.66, 12.2, 3.5, 0.1 }, { 2.84, 16.2, 5.0, 0.4 }, { 3.08, 17.6, 9.6, -0.6 }, { 3.36, 14.6, 13.2, -1.4 }, { 3.62, 10.2, 12.2, -0.8 }, { 3.84, 9.0, 8.2, 0.2 }, { 4.05, 11.4, 0.9, 0.6 },
}
local PAPER, SHADE, RED, GOLD, CREAM = rgb(251, 247, 236), rgb(222, 224, 226), rgb(212, 60, 42), rgb(234, 178, 78), rgb(240, 216, 168)

-- a natural spline through Paper.WAY, solved once: no corners, so the body has no jolts
local bend: { Vector3 } = {}
local spot: { Vector3 } = {}
do
	local W = Paper.WAY
	local n = #W
	for i, p in W do
		spot[i], bend[i] = v3(p[2], p[3], p[4]), Vector3.zero
	end
	local c, d = { 0 }, { Vector3.zero }
	for i = 2, n - 1 do
		local a, b = W[i][1] - W[i - 1][1], W[i + 1][1] - W[i][1]
		local m = 2 * (a + b) - a * c[i - 1]
		c[i] = b / m
		d[i] = (((spot[i + 1] - spot[i]) / b - (spot[i] - spot[i - 1]) / a) * 6 - d[i - 1] * a) / m
	end
	for i = n - 1, 2, -1 do
		bend[i] = d[i] - bend[i + 1] * c[i]
	end
end
-- the mouth at the time t: x = ahead, y = up, z = to the right, in studs
function Paper.mouth(t: number): Vector3
	local W = Paper.WAY
	local x = math.clamp(t, W[1][1], W[#W][1])
	local i = 1
	while i < #W - 1 and W[i + 1][1] < x do
		i += 1
	end
	local h = W[i + 1][1] - W[i][1]
	local a, b = (W[i + 1][1] - x) / h, (x - W[i][1]) / h
	return spot[i] * a + spot[i + 1] * b + (bend[i] * (a ^ 3 - a) + bend[i + 1] * (b ^ 3 - b)) * h * h / 6
end

local function pages(k: number, size: number, speed: number, spread: number, life: number): { [string]: any } -- pages that tumble through the air
	return { Name = "Pages", EmissionDirection = FRONT, Speed = NumberRange.new(speed * 0.35 * k, speed * k), SpreadAngle = Vector2.new(spread, spread), Drag = 2.6, Acceleration = v3(0, -5 * k, 0), Lifetime = NumberRange.new(life * 0.6, life), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-70, 70), Size = Build.ns({ 0, size * 0.5 * k }, { 0.08, size * k, size * 0.2 * k }, { 0.85, size * k, size * 0.2 * k }, { 1, 0 }), Color = Build.cs(WHITE), LightEmission = 0, LightInfluence = 0.6, Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = NumberRange.new(14, 24), FlipbookStartRandom = true, ZOffset = 0.2 }
end
local function scraps(k: number, size: number, speed: number, spread: number, life: number): { [string]: any }
	local p = pages(k, size, speed, spread, life)
	p.Name, p.FlipbookMode, p.FlipbookFramerate, p.RotSpeed, p.Acceleration, p.Drag = "Scraps", Enum.ParticleFlipbookMode.Random, NumberRange.new(0), NumberRange.new(-420, 420), v3(0, -16 * k, 0), 2.2
	return p
end
local function cranes(k: number, size: number, speed: number, spread: number, life: number): { [string]: any }
	local p = pages(k, size, speed, spread, life)
	p.Name, p.Drag, p.Acceleration, p.Rotation, p.RotSpeed, p.FlipbookFramerate = "Cranes", 0.7, v3(1.5 * k, 5 * k, 0), NumberRange.new(-14, 22), NumberRange.new(-8, 8), NumberRange.new(22, 32)
	return p
end

type Piece = { part: BasePart, at: CFrame, size: Vector3 }
local function make(list: { Piece }, parent: Instance, class: string, at: CFrame, size: Vector3, color: Color3, k: number, glow: boolean?): Piece
	local p: any = Instance.new(class)
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Massless = true, false, false, false, size.Magnitude > 1.2, true
	p.Material = if glow then Enum.Material.Neon else Enum.Material.SmoothPlastic
	p.Color, p.Size, p.CFrame, p.Transparency = color, size * k, CFrame.new(0, -60, 0), 1
	p.Parent = parent
	local piece = { part = p :: BasePart, at = CFrame.new(at.Position * k) * at.Rotation, size = size * k }
	table.insert(list, piece)
	return piece
end
local function put(list: { Piece }, cf: CFrame, q: number, flat: number)
	for _, one in list do
		if q < 0.02 then
			one.part.Transparency = 1
		else
			local p = one.at.Position
			one.part.CFrame = cf * CFrame.new(p.X * q, p.Y * q, p.Z * flat) * one.at.Rotation
			one.part.Size = v3(math.max(0.03, one.size.X * q), math.max(0.03, one.size.Y * q), math.max(0.03, one.size.Z * flat))
			one.part.Transparency = 0
		end
	end
end
local turn = function(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

function Paper.build(job: Job, ctx: any)
	local k: number = ctx.scale or 1
	local phone = not Quality.allows(2)
	local rng = Random.new(ctx.seed or 5)
	local cf: CFrame = ctx.cf or CFrame.identity
	local here = cf.Position
	local dir = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local there: Vector3 = ctx.target or here + dir * Paper.REACH * k
	local flatWay = v3(there.X - here.X, 0, there.Z - here.Z)
	if flatWay.Magnitude > 0.1 then
		dir = flatWay.Unit
	end
	local side = dir:Cross(UP)
	local floor = here.Y
	setFloor(job, floor)
	local T = Paper.TIMES
	local CLAP, OUT, ROAR, DIVE, BITE, SLAM = T.clap, T.out, T.roar, T.dive, T.bite, T.slam
	local me = limbs(ctx.character, CFrame.lookAt(here, here + dir), k)
	local foe = limbs(ctx.targetCharacter, CFrame.lookAt(there, here), k)
	local palm = me[1]
	for _, limb in me do
		if limb.name == "RightHand" or limb.name == "Right Arm" then
			palm = limb
		end
	end
	local chest = foe[1]
	for _, limb in foe do
		if limb.name == "UpperTorso" or limb.name == "Torso" then
			chest = limb
		end
	end
	-- the way is made for a distance of 12.5 studs; the far part moves with the target
	local far = flatWay.Magnitude / k - Paper.REACH
	local function world(p: Vector3): Vector3
		local x = p.X + (if flatWay.Magnitude > 0.1 then far * smooth(seg(p.X, 3, 11)) else 0)
		return v3(here.X, floor, here.Z) + (dir * x + UP * p.Y + side * p.Z) * k
	end
	local scroll = world(v3(2.8, 0.2, 1.4))

	-- the whole way as a table: place, length so far, up. Every ring only looks up its place
	local START, N = OUT, 260
	local way: { Vector3 }, long: { number }, over: { Vector3 } = {}, {}, {}
	for i = 0, N do
		local p = world(Paper.mouth(START + (SLAM - START) * i / N))
		way[i + 1] = p
		long[i + 1] = if i == 0 then 0 else long[i] + (p - way[i]).Magnitude
		local t = if i == 0 then UP else (p - way[i]).Unit
		local u = if i == 0 then dir else over[i]
		u = u + (UP - u) * 0.10 -- its back slowly turns up again wherever it flies
		u = u - t * u:Dot(t)
		over[i + 1] = if u.Magnitude > 0.01 then u.Unit else over[i]
	end
	local total = long[N + 1]
	local function frame(s: number): CFrame -- a place on the way, looking ahead
		local x = math.clamp(s, 0, total - 0.01)
		local lo, hi = 1, N + 1
		while hi - lo > 1 do
			local mid = (lo + hi) // 2
			if long[mid] <= x then
				lo = mid
			else
				hi = mid
			end
		end
		local q = (x - long[lo]) / math.max(1e-4, long[hi] - long[lo])
		local ahead = (way[hi] - way[lo]).Unit
		if hi <= N then
			ahead = ahead:Lerp((way[hi + 1] - way[hi]).Unit, q).Unit
		end
		return CFrame.lookAt(way[lo]:Lerp(way[hi], q), way[lo]:Lerp(way[hi], q) + ahead, over[lo]:Lerp(over[hi], q))
	end
	local function length(t: number): number -- how far the mouth is; after the end the body still pours into the ground
		if t >= SLAM then
			return total + 46 * k * (t - SLAM)
		end
		local i = math.clamp((t - START) / (SLAM - START), 0, 1) * N
		local lo = math.min(N, math.floor(i) + 1)
		return long[lo] + (long[lo + 1] - long[lo]) * (i - lo + 1)
	end

	local body = Instance.new("Model")
	body.Name = "Dragon"
	body.Parent = job.model

	-- ---- the head: folded pieces, -Z is ahead, 0 is the back of the jaw
	local H = 1.42
	local head: { Piece } = {}
	local jaw: { Piece } = {}
	local mane: { { piece: Piece, a: number, row: number } } = {}
	local function h(class: string, x: number, y: number, z: number, sx: number, sy: number, sz: number, color: Color3, r: CFrame?, glow: boolean?)
		make(head, body, class, CFrame.new(x * H, y * H, z * H) * (r or CFrame.identity), v3(sx, sy, sz) * H, color, k, glow)
	end
	h("Part", 0, 0.42, 0.05, 1.36, 0.86, 1.2, PAPER)
	h("WedgePart", 0, 1.0, -0.05, 1.12, 0.36, 1.4, RED)
	h("WedgePart", 0, 0.62, -1.45, 0.86, 0.46, 1.8, RED)
	h("Part", 0, 0.22, -1.40, 1.02, 0.36, 1.9, PAPER)
	h("WedgePart", 0, 0.20, -2.52, 0.98, 0.36, 0.34, SHADE)
	h("Part", 0, 0.0, -1.2, 0.80, 0.10, 2.1, rgb(150, 38, 40))
	for _, s in { -1, 1 } do
		h("WedgePart", 0.62 * s, 0.20, -0.72, 0.22, 0.62, 0.9, SHADE, turn(0, 8 * s, 0)) -- cheek
		h("WedgePart", 0.30 * s, 0.56, -2.22, 0.26, 0.34, 0.42, GOLD, turn(0, 180, 0)) -- nostril
		h("Part", 0.60 * s, 0.78, -0.62, 0.10, 0.20, 0.50, rgb(60, 16, 12), turn(-22, 14 * s, 20 * s))
		h("Part", 0.63 * s, 0.77, -0.64, 0.10, 0.11, 0.36, rgb(255, 122, 50), turn(-22, 14 * s, 20 * s), true) -- eye
		h("WedgePart", 0.62 * s, 0.98, -0.56, 0.24, 0.22, 0.86, GOLD, turn(-16, 12 * s, 0)) -- brow
		h("Part", 0.44 * s, 1.30, 0.72, 0.20, 0.20, 1.0, GOLD, turn(-32, 12 * s, 0)) -- horn
		h("WedgePart", 0.62 * s, 1.92, 1.50, 0.18, 0.20, 1.0, CREAM, turn(-50, 184 + 14 * s, 0))
		h("WedgePart", 0.70 * s, 0.75, 0.92, 0.14, 0.36, 0.95, RED, turn(-14, 180 + 28 * s, 0)) -- ear
		for i = 0, if phone then 2 else 4 do
			h("WedgePart", 0.42 * s, -0.08 - (if i == 4 then 0.10 else 0), -0.62 - 0.42 * i, 0.10, if i == 4 then 0.56 else 0.32, 0.26, WHITE, turn(180, 0, 0))
		end
	end
	local function j(class: string, x: number, y: number, z: number, sx: number, sy: number, sz: number, color: Color3, r: CFrame?)
		make(jaw, body, class, CFrame.new(x * H, y * H, z * H) * (r or CFrame.identity), v3(sx, sy, sz) * H, color, k)
	end
	j("Part", 0, -0.24, -0.95, 0.92, 0.26, 1.9, PAPER)
	j("WedgePart", 0, -0.24, -2.05, 0.90, 0.26, 0.34, SHADE)
	j("WedgePart", 0, -0.50, -0.75, 0.70, 0.30, 1.5, CREAM, turn(0, 0, 180))
	j("Part", 0, -0.09, -1.0, 0.50, 0.06, 1.7, RED)
	for _, s in { -1, 1 } do
		for i = 0, if phone then 2 else 3 do
			j("WedgePart", 0.38 * s, 0.04, -0.60 - 0.44 * i, 0.10, if i == 3 then 0.44 else 0.28, 0.24, WHITE)
		end
	end
	for row = 0, 1 do
		local n = if phone then 7 else 11
		for i = 0, n - 1 do
			local piece = make({}, body, "WedgePart", CFrame.identity, v3(0.07, 0.62, 1.75 - 0.35 * row) * H, if (i + row) % 2 == 0 then RED else (if row == 0 then PAPER else GOLD), k)
			table.insert(mane, { piece = piece, a = 6.283 * (i + 0.5 * row) / n, row = row })
		end
	end
	local whisk = { streakCard(job, "soft_band", 0, 0.2), streakCard(job, "soft_band", 0, 0.2) }

	-- ---- the body: ring after ring, every second one narrower, so each fold has a light and a dark side
	local RINGS = if phone then 18 else 28
	local GAP = (if phone then 1.08 else 0.70) * k
	type Ring = { list: { Piece }, limbs: { Piece }, s: number, r: number, born: number, gone: boolean }
	local rings: { Ring } = {}
	for i = 1, RINGS do
		local u = i / RINGS
		local r = (1.20 * math.sin(math.min(1, 0.55 + u * 0.9) * 1.571) * (1 - smooth(seg(u, 0.35, 1.02)) * 0.86) + 0.05) * (if i % 2 == 0 then 0.80 else 1)
		local L = GAP / k * 1.04
		local list: { Piece } = {}
		local band = i % 6 == 3
		make(list, body, "Part", CFrame.identity, v3(1.56, 0.92, 0) * r + v3(0, 0, L), if band then GOLD else PAPER, k)
		make(list, body, "Part", turn(0, 0, 45), v3(1.36, 1.36, 0) * r + v3(0, 0, L * 0.98), if band then CREAM else SHADE, k)
		make(list, body, "Part", CFrame.new(0, 0.80 * r, 0), v3(0.86, 0.30, 0) * r + v3(0, 0, L * 1.02), RED, k)
		if not phone then
			make(list, body, "Part", CFrame.new(0, -0.80 * r, 0), v3(0.80, 0.26, 0) * r + v3(0, 0, L * 1.02), CREAM, k)
		end
		make(list, body, "WedgePart", CFrame.new(0, 1.26 * r + 0.08, 0.16), v3(0.07, 0.72 * r + 0.14, L * 1.7), if i % 2 == 0 then PAPER else GOLD, k)
		local extra: { Piece } = {}
		local at = math.floor(u * 30 + 0.5)
		if at == 6 or at == 17 then -- legs: two bones and three claws
			for _, s in { -1, 1 } do
				make(extra, body, "Part", CFrame.new(0.95 * r * s, -0.62 * r, 0.30) * turn(38, 0, 24 * s), v3(0.42, 1.10, 0.46), if s > 0 then PAPER else SHADE, k)
				make(extra, body, "Part", CFrame.new(1.16 * r * s, -1.42 * r, 0.18) * turn(-46, 0, 8 * s), v3(0.30, 1.0, 0.32), PAPER, k)
				for c = -1, 1 do
					make(extra, body, "WedgePart", CFrame.new(1.20 * r * s + 0.19 * c, -1.86 * r, -0.42) * turn(-24, -16 * c, 0), v3(0.13, 0.20, 0.66), GOLD, k)
				end
			end
		elseif at == 9 or at == 22 then -- fans like folded hand fans
			for _, s in { -1, 1 } do
				for b = 0, if phone then 2 else 4 do
					local a = -18 + 24 * b
					make(extra, body, "WedgePart", CFrame.new(0.6 * r * s, 0.35 * r, 0.1) * turn(0, 0, 26 * s) * turn(0, -s * (90 - a), 0) * CFrame.new(0, 0, -1.15 * (if at == 9 then 1 else 0.75)) * turn(0, 0, if b % 2 == 0 then 78 else 102), v3(0.05, 0.62, 2.3 * (if at == 9 then 1 else 0.75)), if b % 2 == 0 then RED else PAPER, k)
				end
			end
		elseif u == 1 then -- the end of the tail: a bunch of long folds
			for b = -2, 2 do
				make(extra, body, "WedgePart", turn(18 * b, 180, 0) * CFrame.new(0, 0, -0.95), v3(0.06, 0.46, 1.9), if b % 2 == 0 then RED else GOLD, k)
			end
		end
		rings[i] = { list = list, limbs = extra, s = 1.9 * k + i * GAP, r = r, born = 0, gone = false }
	end

	-- pages fly round the place where they are needed and turn into the ring
	local function follower(i: number)
		local one = rings[math.clamp(i, 1, RINGS)]
		local card = plane(job, "paper_page", 0, 0.1)
		local at = CLAP + rng:NextNumber(0.02, 0.34)
		local a0, spin, wide, high = rng:NextNumber(0, 6.28), rng:NextNumber(4, 8), rng:NextNumber(1.8, 4.0) * k, rng:NextNumber(0.4, 4.6) * k
		local rot = v3(rng:NextNumber(-7, 7), rng:NextNumber(-5, 5), rng:NextNumber(-4, 4))
		local size = rng:NextNumber(0.42, 0.66) * k
		Runner.every(job, function(jb: Job): boolean?
			local t = jb.t
			if t < at then
				return false
			end
			local s = length(t) - one.s
			local near = smooth(seg(s, -5.5 * k, 0.4 * k)) -- 1 = the ring is there
			local home = if s > 0 then frame(s).Position else scroll
			local q = Motion.outCubic(seg(t, at, at + 0.45))
			local a = a0 + spin * (t - at)
			local r = wide * q * (1 - near) + 0.25 * k
			local p = home + v3(math.cos(a) * r, high * q * (1 - near) + 0.3 * k * math.sin(a * 1.7), math.sin(a) * r)
			local shrink = 1 - smooth(seg(near, 0.86, 1))
			local tt = t - at
			card(CFrame.new(p) * CFrame.Angles(rot.X * tt + a0, rot.Y * tt, rot.Z * tt), size * 1.5 * shrink * math.min(1, q * 3), size * 2 * shrink * math.min(1, q * 3), WHITE, if near >= 1 then 1 else 0)
			return near >= 1
		end)
	end
	for i = 1, if phone then 14 else 44 do
		follower(math.ceil(i / (if phone then 14 else 44) * RINGS))
	end

	-- one loop moves the whole dragon
	local open = 0
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < OUT - 0.02 then
			return false
		end
		local s0 = length(t)
		-- head
		local mouth = frame(s0)
		if t > BITE - 0.02 and t < SLAM then
			local gap = chest.at().Position - mouth.Position
			if gap.Magnitude < 4.5 * k then -- he is really there: the jaws keep hold of him
				mouth += gap * 0.85 * seg(t, BITE - 0.02, BITE + 0.05)
			end
		end
		local out = Motion.outBack(seg(t, OUT, OUT + 0.24))
		local roar = smooth(seg(t, ROAR - 0.10, ROAR + 0.06)) * (1 - smooth(seg(t, ROAR + 0.28, DIVE + 0.02)))
		local want = 26 * roar + 34 * smooth(seg(t, DIVE - 0.06, DIVE + 0.12)) * (1 - seg(t, BITE - 0.035, BITE + 0.01)) + 6 * math.max(0, math.sin(t * 9)) * (1 - roar) * (if t < DIVE then 1 else 0) + (if t > BITE then 11 else 0)
		open += (want - open) * (if t > BITE - 0.04 and t < BITE + 0.05 then 1 else 0.4)
		local shake = 13 * math.sin((t - 2.9) * 15) * smooth(seg(t, 2.86, 3.0)) * (1 - smooth(seg(t, 3.7, 3.9)))
		local tremor = roar * 2.2 * math.sin(t * 70)
		local at = mouth * turn(14 * roar + tremor + open * 0.34, shake * 0.9, shake * 0.7) * CFrame.new(0, 0, 1.75 * H * k)
		local shown = if t < SLAM + 0.01 then out else 0
		put(head, at, shown, shown)
		put(jaw, at * CFrame.new(0, -0.05 * k, 0.15 * k) * turn(-open, 0, 0), shown, shown)
		for i, one in mane do
			local flare = 0.55 + 0.30 * roar + 0.07 * math.sin(t * (9 + 14 * roar) + i * 1.9) - 0.16 * smooth(seg(t, DIVE, DIVE + 0.15)) * (1 - seg(t, BITE, BITE + 0.2))
			local cfm = at * CFrame.new(0, 0.28 * k, (0.45 + 0.42 * one.row) * k) * CFrame.Angles(0, 0, one.a) * CFrame.new(0, 0.46 * k, 0) * CFrame.Angles(flare, 0, 0) * CFrame.new(0, 0.14 * k, one.piece.size.Z / 2 * shown) * turn(0, 180, 0)
			put({ one.piece }, cfm, shown, shown)
			-- the piece itself has its place 0, so it only takes the frame
		end
		for n, card in whisk do
			local s = if n == 1 then -1 else 1
			local root = at * (v3(0.46 * s, 0.32, -2.15) * H * k)
			local e = at * (v3((1.35 + 0.3 * math.sin(t * 7 + n)) * s, 0.7 + 0.5 * math.sin(t * 6 + n * 2), 0.5) * H * k)
			card(root, e, 0.16 * k, (at.RightVector * s * 0.5 + at.UpVector * 0.35) * k, 0, 1, if shown > 0.5 then 0 else 1, RED)
		end
		-- body
		for i, one in rings do
			local s = s0 - one.s
			if s > 0 and not one.gone then
				if one.born == 0 then
					one.born = t
				end
				if s >= total then
					one.gone = true
					put(one.list, mouth, 0, 0)
					put(one.limbs, mouth, 0, 0)
					local p = way[N + 1]
					local n = if phone then 1 else 3
					burst(jb, Build.anchor(jb.model, CFrame.lookAt(p, p + UP + v3(rng:NextNumber(-0.6, 0.6), 0, rng:NextNumber(-0.6, 0.6)))), 0, n, "paper_tumble", pages(k, 0.95, 28, 60, 2.2))
					burst(jb, Build.anchor(jb.model, CFrame.lookAt(p, p + UP, dir)), 0, n + 1, "paper_scrap", scraps(k, 0.55, 30, 70, 1.4))
				else
					local q = Motion.outBack(seg(t, one.born, one.born + 0.20))
					local wave = 0.16 * k * math.sin(t * 10 - i * 0.55) * math.min(1, i / 6) * smooth(seg(s, 0, 4 * k))
					local place = frame(s) * CFrame.new(wave, 0.10 * k * math.sin(t * 8 - i * 0.4), 0) * turn(0, 0, 60 * (1 - math.min(1, q)) + 5 * math.sin(t * 6 - i * 0.5))
					local swell = 1 + 0.10 * roar * math.sin(i * 0.9 - t * 26)
					put(one.list, place, q * swell, math.min(1.1, 0.25 + 0.75 * q))
					put(one.limbs, place * turn(12 * math.sin(t * 8 + i), 0, 0), q, q)
				end
			end
		end
		return t > SLAM + 0.75
	end)

	-- the scroll: two rollers and the page between them. It jumps open at the clap and rolls up at the end
	local rollers: { Piece } = {}
	for _, s in { -1, 1 } do
		make(rollers, job.model, "Part", CFrame.new(0, 0, s), v3(2.0, 0.5, 0.5), rgb(244, 232, 204), k).part.Name = "Roll"
		make(rollers, job.model, "Part", CFrame.new(0, 0, s), v3(2.5, 0.22, 0.22), RED, k).part.Name = "Rod"
	end
	for _, one in rollers do
		(one.part :: Part).Shape = Enum.PartType.Cylinder
	end
	local sheet = plane(job, "paper_page", 0, 0)
	local sheet2 = plane(job, "paper_page", 0, 0)
	local glow = plane(job, "glow_soft", 0.8, 0.02)
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < CLAP - 0.16 then
			return false
		end
		local fall = seg(t, CLAP - 0.16, CLAP + 0.02)
		local half = (0.22 + 1.5 * Motion.outBack(seg(t, CLAP, CLAP + 0.24)) * (1 - smooth(seg(t, ROAR + 0.15, ROAR + 0.5)))) * k
		local gone = seg(t, ROAR + 0.55, ROAR + 0.75)
		local rise = if t < CLAP + 0.02 then (1 - fall * fall) * 3.2 * k else 0.5 * k * math.sin(math.pi * seg(t, CLAP + 0.02, CLAP + 0.18))
		local mid = CFrame.lookAt(v3(scroll.X, floor + 0.28 * k + rise, scroll.Z), v3(scroll.X, floor + 0.28 * k + rise, scroll.Z) + dir)
		for i, one in rollers do
			local s = if i <= 2 then -1 else 1
			one.part.CFrame = mid * CFrame.new(0, 0, s * half) * CFrame.Angles(s * half / (0.25 * k), 0, 0)
			one.part.Size = one.size * (1 - 0.96 * gone)
			one.part.Transparency = if gone >= 1 then 1 else 0
		end
		local low = mid * CFrame.new(0, -0.20 * k, 0)
		sheet(low * CFrame.new(0, 0, -half / 2), 1.9 * k, half, WHITE, gone)
		sheet2(low * CFrame.new(0, 0, half / 2), 1.9 * k, half, WHITE, gone)
		local hot = seg(t, CLAP, CLAP + 0.2) * (1 - smooth(seg(t, OUT + 0.3, ROAR)))
		glow(CFrame.new(scroll.X, floor + 0.12, scroll.Z), 6.5 * k, 6.5 * k, rgb(255, 178, 96), 1 - 0.42 * hot)
		return gone >= 1
	end)

	-- the clap
	Runner.at(job, CLAP, function()
		local p = palm.at() * v3(0, -palm.size.Y * 0.5, 0)
		ring(job, p, 0, "ring_wind", 0.5 * k, 7 * k, 0.4, rgb(255, 250, 238), 0.1, 0.3)
		burst(job, Build.anchor(job.model, CFrame.new(p)), 0, 1, "paper_star", { Name = "Star", Lifetime = NumberRange.new(0.18), Speed = NumberRange.new(0), Rotation = NumberRange.new(15), Color = Build.cs(WHITE), LightEmission = 0, Size = Build.ns({ 0, 0.8 * k }, { 0.4, 1.7 * k }, { 1, 1.9 * k }), Transparency = Build.ns({ 0, 0 }, { 0.6, 0 }, { 1, 1 }), ZOffset = 1.2 })
		burst(job, Build.anchor(job.model, CFrame.lookAt(scroll, scroll + UP, dir)), 0.05, if phone then 5 else 16, "paper_tumble", pages(k, 0.95, 20, 34, 1.5))
		burst(job, Build.anchor(job.model, CFrame.lookAt(scroll, scroll + UP, dir)), 0.05, if phone then 3 else 10, "paper_scrap", scraps(k, 0.42, 20, 60, 1.1))
	end)
	Screen.kick(job, CLAP, 0.4, 0.14, here, 50 * k)
	-- the head comes out
	Runner.at(job, OUT, function()
		ring(job, v3(scroll.X, floor + 0.15, scroll.Z), 0, "ring_wind", 1 * k, 8 * k, 0.5, rgb(255, 240, 214), 0.1, 0.25)
		burst(job, Build.anchor(job.model, CFrame.new(scroll + UP * 0.6 * k)), 0, 1, "rays_burst", { Name = "Rays", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(40), Color = Build.cs(rgb(255, 214, 150)), LightEmission = 0.8, Size = Build.ns(2 * k, 5.5 * k), Transparency = Build.ns({ 0, 0.25 }, { 1, 1 }), ZOffset = -0.5 })
		for i = 1, if phone then 1 else 4 do
			burst(job, Build.anchor(job.model, CFrame.lookAt(scroll, scroll + UP * 2 + dir * 0.6, side)), 0.12 * (i - 1), if phone then 3 else 5, "paper_tumble", pages(k, 0.9, 18, 40, 1.4))
		end
	end)
	Screen.kick(job, OUT, 0.35, 0.2, here, 60 * k)
	-- the roar: three waves of air, the pages on its way are blown off
	for i = 0, 2 do
		Runner.at(job, ROAR + 0.02 + 0.10 * i, function()
			local f = frame(length(job.t))
			ring(job, f.Position + f.LookVector * 0.8 * k, 0, "ring_wind", 0.8 * k, (7 + 2 * i) * k, 0.42, rgb(255, 246, 230), 0.2, 0.35)
			burst(job, Build.anchor(job.model, CFrame.lookAt(f.Position, f.Position + f.LookVector)), 0, if phone then 2 else 5, "paper_scrap", scraps(k, 0.45, 34, 30, 0.9))
		end)
	end
	Screen.kick(job, ROAR, 0.6, 0.4, here, 80 * k)
	-- the dive: lines of air beside it
	for i = 1, if phone then 3 else 9 do
		local line = streakCard(job, "soft_band", 0.5, 0.2)
		local a = 6.283 * i / 9 + 0.4
		local r = rng:NextNumber(1.7, 2.8) * k
		local lag = rng:NextNumber(0.0, 0.12)
		Runner.every(job, function(jb: Job): boolean?
			local t = jb.t
			if t < DIVE + 0.03 + lag then
				return false
			end
			local s1 = length(math.min(t, BITE + 0.16) - lag)
			local f, g = frame(s1), frame(math.max(0, s1 - 4.2 * k))
			local gone = seg(t, BITE - 0.02, BITE + 0.18)
			local off = v3(math.cos(a) * r, math.sin(a) * r, 0)
			line(g * off, f * off, 0.13 * k, Vector3.zero, 0, 1, 0.25 + 0.75 * gone, WHITE)
			return gone >= 1
		end)
	end
	-- the bite
	Runner.at(job, BITE, function()
		local p = chest.at().Position
		burst(job, Build.anchor(job.model, CFrame.new(p)), 0, 1, "paper_star", { Name = "Star", Lifetime = NumberRange.new(0.26), Speed = NumberRange.new(0), Rotation = NumberRange.new(20), RotSpeed = NumberRange.new(60), Color = Build.cs(WHITE), LightEmission = 0, Size = Build.ns({ 0, 2.4 * k }, { 0.25, 4.6 * k }, { 1, 5.0 * k }), Transparency = Build.ns({ 0, 0 }, { 0.5, 0 }, { 1, 1 }), ZOffset = -2.2 })
		ring(job, p, 0, "ring_wind", 1 * k, 9 * k, 0.4, rgb(255, 240, 220), 0.3, 0.2)
		burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + dir + UP * 0.3)), 0, if phone then 6 else 18, "paper_scrap", scraps(k, 0.6, 38, 60, 1.2))
		burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + dir + UP * 0.6)), 0, if phone then 3 else 8, "paper_tumble", pages(k, 1.0, 26, 50, 1.6))
	end)
	Screen.kick(job, BITE, 1.0, 0.24, there, 80 * k)
	for i = 0, 3 do -- it shakes him, pages come off
		Runner.at(job, 2.98 + 0.21 * i, function()
			local p = frame(length(job.t)).Position
			burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + side * (-1) ^ i)), 0, if phone then 1 else 5, "paper_tumble", pages(k, 0.85, 18, 40, 1.7))
			burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + side * (-1) ^ i)), 0, if phone then 1 else 4, "paper_scrap", scraps(k, 0.42, 20, 50, 1.1))
		end)
	end
	-- into the ground
	local pit = v3(way[N + 1].X, floor, way[N + 1].Z)
	local crease = plane(job, "paper_floor", 0, 0.02)
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < SLAM then
			return false
		end
		local q = Motion.outCubic(seg(t, SLAM, SLAM + 0.14))
		local gone = smooth(seg(t, 5.4, 6.1))
		crease(CFrame.new(pit + UP * 0.08), 13 * k * q, 13 * k * q, WHITE, gone)
		return gone >= 1
	end)
	Runner.at(job, SLAM, function()
		burst(job, Build.anchor(job.model, CFrame.new(pit + UP * 1.4 * k)), 0, 1, "paper_star", { Name = "Star", Lifetime = NumberRange.new(0.34), Speed = NumberRange.new(0), Rotation = NumberRange.new(-12), RotSpeed = NumberRange.new(30), Color = Build.cs(WHITE), LightEmission = 0, Size = Build.ns({ 0, 3.4 * k }, { 0.25, 7.6 * k }, { 1, 8.4 * k }), Transparency = Build.ns({ 0, 0 }, { 0.5, 0 }, { 1, 1 }), ZOffset = -3 })
		ring(job, pit + UP * 0.2, 0, "ring_wind", 2 * k, 19 * k, 0.7, rgb(255, 244, 226), 0.1, 0.2)
		for i = 1, if phone then 4 else 11 do
			local a = 6.283 * i / 11
			local out = dir * math.cos(a) + side * math.sin(a)
			cloud(job, pit + out * 1.2 * k, 0, 1, rng:NextNumber(1.3, 2.2) * k, 1.2, out * rng:NextNumber(9, 15) * k + UP * 2.5 * k, { Color = Build.cs(rgb(255, 248, 230)), Transparency = Build.ns({ 0, 0.4 }, { 1, 1 }) })
		end
		burst(job, Build.anchor(job.model, CFrame.lookAt(pit + UP * 0.5, pit + UP * 2, dir)), 0, if phone then 8 else 26, "paper_scrap", scraps(k, 0.7, 46, 80, 1.5))
	end)
	Screen.kick(job, SLAM, 1.5, 0.4, pit, 90 * k)
	-- what is left flies away: cranes up into the light, single pages come down slowly
	for i = 0, if phone then 2 else 6 do
		burst(job, Build.anchor(job.model, CFrame.lookAt(pit + UP * 1.5 * k, pit + UP * 4 * k + dir * rng:NextNumber(-2.5, 2) + side * rng:NextNumber(-2, 2))), SLAM + 0.16 + 0.09 * i, if phone then 2 else 3, "paper_crane", cranes(k, rng:NextNumber(0.9, 1.35), 13, 40, 2.0))
	end
	for i = 0, if phone then 2 else 7 do
		local air = Build.anchor(job.model, CFrame.lookAt(pit + UP * 8 * k, pit + UP * 20 * k, dir))
		air.Size = v3(13, 5, 2) * k
		local fall = pages(k, 0.75, 1.5, 60, 2.0)
		fall.Acceleration = v3(-1.2 * k, -3.4 * k, 0)
		burst(job, air, SLAM + 0.10 + 0.12 * i, if phone then 2 else 3, "paper_tumble", fall)
	end
	Sounds.at(job, 0, "paper_dragon", Build.anchor(job.model, CFrame.new(here:Lerp(there, 0.5) + UP * 5 * k)), 1, 170 * k)
end

return Paper
