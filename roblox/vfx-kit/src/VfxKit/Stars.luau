--!strict
-- Stars: she joins the seven stars of the dipper with her finger and pulls the Great Bear down (movement: StageMoves.luau `stars`, pictures: tools/stars_textures.py, bear: tools/bear_mesh.py).
--   seven stars light up one after the other, a line runs from star to star. She pulls: out of the figure faces of night grow into a bear, it drops to the ground, rears up, and does what she does:
--   she lifts her hand, it lifts its paw, she strikes, it strikes. Then it falls apart into stars and climbs back. One star was forgotten and lands on the head of the target.
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Stars.REACH in front). ctx.character / ctx.targetCharacter = both people.
-- What the game does itself: play both movements, hold the target, damage at TIMES.blow (and a little at TIMES.stand, the ground shakes).
-- The bear is made of plain wedges, so it needs no upload. A phone gets a bear with half as many faces that is moved every second picture.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local Shapes = require(script.Parent.Shapes)
local BearData = require(script.Parent.BearData)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID = Enum.ParticleFlipbookLayout.Grid4x4
local ONCE = Enum.ParticleFlipbookMode.OneShot
local seg, smooth, plane = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane
local burst, limbs, star, streak = Marvels.tools.burst, Marvels.tools.limbs, Marvels.tools.star, Marvels.tools.streak

local Stars = {}
Stars.LIFE = 6.0
Stars.REACH = 10.4
-- moments for the game: the seven stars, she pulls, the bear stands on the ground, it rears up, the blow, it goes back, the last star lands on the head
Stars.TIMES = { stars = { 0.34, 0.50, 0.66, 0.82, 0.98, 1.14, 1.30 }, pull = 1.50, stand = 2.14, roar = 2.36, blow = 3.20, leave = 4.20, bonk = 5.20 }
-- the dipper in the air: ahead, up, to the right (seen from the user, tail first). The same table stands in tools/preview/bodies11.py
local SKY = { v3(1.6, 7.6, 1.6), v3(3.0, 8.5, 1.9), v3(4.2, 8.3, 2.2), v3(5.4, 7.9, 2.4), v3(5.9, 6.4, 2.5), v3(8.0, 6.3, 2.6), v3(8.2, 8.0, 2.6) }
-- where the same stars sit on the bear: three on its tail of light, four on its flank
local SEATS = { v3(-8.6, 9.2, 0.2), v3(-7.6, 7.4, 0.2), v3(-6.2, 5.9, 0.2), v3(-4.5, 5.2, 1.5), v3(-3.2, 3.4, 1.85), v3(-0.6, 4.6, 2.15), v3(-0.9, 7.5, 1.35) }
local LINKS = { { 1, 2 }, { 2, 3 }, { 3, 4 }, { 4, 5 }, { 5, 6 }, { 6, 7 }, { 7, 4 } }
local ICE, SKYBLUE, GOLD = rgb(214, 236, 255), rgb(108, 184, 255), rgb(255, 214, 128)

-- time, hip ahead, hip up, body (degrees over the ground), head up, jaw open, head to the viewer, then both paws: the one that strikes and the other one (ahead, up, out)
local POSES = {
	{ 1.40, -3.3, 3.9, 44, 0, 4, 10, 3.4, 4.0, 2.1, 3.2, 3.4, 2.1 },
	{ 1.92, -3.3, 3.9, 50, 8, 10, 10, 3.6, 6.2, 2.4, 3.4, 5.6, 2.4 },
	{ 2.12, -3.2, 3.7, 40, -4, 6, 10, 3.6, 3.6, 2.4, 3.4, 3.0, 2.4 },
	{ 2.22, -2.6, 2.9, 24, -12, 4, 10, 3.3, 0.8, 2.3, 3.0, 0.8, 2.3 },
	{ 2.46, -3.0, 4.3, 70, -8, 40, 16, 1.6, 7.6, 4.4, 1.8, 8.6, 4.0 },
	{ 2.84, -3.1, 4.4, 76, -16, 44, 20, 1.2, 7.4, 4.5, 1.6, 8.9, 4.0 },
	{ 3.04, -3.5, 4.3, 82, -18, 24, 8, 0.2, 11.0, 3.0, 2.8, 7.4, 3.6 },
	{ 3.11, -3.0, 4.0, 62, -8, 24, 4, 3.6, 9.4, 3.2, 3.2, 5.0, 2.8 },
	{ 3.20, -1.3, 3.2, 14, -16, 28, 6, 0, 0, 0, 2.6, 0.8, 2.4 },
	{ 3.42, -1.4, 3.2, 15, -14, 14, 6, 3.5, 0.9, 2.2, 2.6, 0.8, 2.4 },
	{ 3.80, -2.2, 3.6, 30, 0, 4, 30, 3.5, 0.9, 2.2, 2.7, 0.8, 2.4 },
	{ 4.20, -2.6, 3.8, 40, 20, 8, 20, 3.4, 1.8, 2.2, 3.0, 1.2, 2.4 },
	{ 5.20, -2.8, 4.0, 60, 40, 14, 10, 3.2, 6.0, 2.2, 3.2, 5.6, 2.4 },
}
local function posed(t: number): { number }
	local i = 1
	while i < #POSES - 1 and t >= POSES[i + 1][1] do
		i += 1
	end
	local a, b = POSES[i], POSES[i + 1]
	local u = math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
	u = if b[1] == 3.20 then u * u else u * u * (3 - 2 * u)
	local out = {}
	for n = 1, #a do
		out[n] = a[n] + (b[n] - a[n]) * u
	end
	return out
end

local function frame(p: Vector3, along: Vector3): CFrame -- X runs along, Z stays as near as it can to the side
	local x = along.Unit
	local ref = if math.abs(x.Z) > 0.95 then UP else Vector3.zAxis
	local z = (ref - x * ref:Dot(x)).Unit
	return CFrame.fromMatrix(p, x, z:Cross(x), z)
end
local function fit(a: Vector3, b: Vector3, A: Vector3, B: Vector3): CFrame -- moves a bone from its place in the model to a new place
	return frame(A, B - A) * frame(a, b - a):Inverse()
end
local function joint(from: Vector3, to: Vector3, l1: number, l2: number, pole: Vector3): (Vector3, Vector3) -- middle and end of a limb with two bones
	local way = to - from
	local long = math.clamp(way.Magnitude, math.abs(l1 - l2) + 0.1, l1 + l2 - 0.02)
	local x = way.Unit
	local q = (l1 * l1 - l2 * l2 + long * long) / (2 * long)
	local up = (pole - x * pole:Dot(x)).Unit
	return from + x * q + up * math.sqrt(math.max(0, l1 * l1 - q * q)), from + x * long
end

type Face = { part: BasePart?, slot: number, out2: Vector3?, color: Color3, size: Vector3, at: CFrame, bone: string, t0: number, out: Vector3, from: number, done: boolean }

function Stars.build(job: Job, ctx: any)
	local k: number = ctx.scale or 1
	local rng = Random.new(ctx.seed or 5)
	local phone = not Quality.allows(2)
	local base: CFrame = ctx.cf or CFrame.identity
	local here = base.Position
	local dir = v3(base.LookVector.X, 0, base.LookVector.Z)
	dir = if dir.Magnitude > 0.05 then dir.Unit else -Vector3.zAxis
	local there: Vector3 = ctx.target or here + dir * Stars.REACH * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		dir = flat.Unit
	end
	local side = dir:Cross(UP)
	local floor = here.Y
	there = v3(there.X, floor, there.Z)
	local slip = (there - v3(here.X, floor, here.Z)).Magnitude - Stars.REACH * k
	local camera = workspace.CurrentCamera
	local s = if camera and side:Dot(camera.CFrame.Position - here - dir * 5 * k) < 0 then -1 else 1
	local function at(x: number, y: number, z: number): Vector3 -- from the feet of the user: ahead, up, to the viewer
		return v3(here.X, floor, here.Z) + dir * (x * k + slip * math.clamp(x / 6, 0, 1)) + UP * (y * k) + side * (z * s * k)
	end
	local T = Stars.TIMES
	local PULL, STAND, ROAR, BLOW, LEAVE, BONK = T.pull, T.stand, T.roar, T.blow, T.leave, T.bonk
	local function n(count: number): number
		return if phone then math.ceil(count * 0.5) else count
	end
	local function eye(p: Vector3): Vector3
		local c = workspace.CurrentCamera
		local d = if c then c.CFrame.Position - p else side
		return if d.Magnitude > 0.1 then d.Unit else side
	end
	Sounds.at(job, 0, "great_bear", Build.anchor(job.model, CFrame.new(at(5.2, 3, 0))), 1, 160)
	local foot = CFrame.lookAt(there, there - dir)
	local me, foe = limbs(ctx.character, CFrame.lookAt(here, here + dir), k), limbs(ctx.targetCharacter, foot, k)
	local function find(list: any, names: { string }): any
		for _, limb in list do
			if table.find(names, limb.name) then
				return limb
			end
		end
		return list[1]
	end
	local hand, crown = find(me, { "RightHand", "Right Arm" }), find(foe, { "Head" })
	local function finger(): Vector3
		local h = hand.at()
		return h.Position - h.UpVector * 0.55 * k
	end

	-- ---- where the bear stands: behind the two, seen from the viewer, turned to the target
	local home = at(4.7, 0, -3.3)
	local GOAL = at(11.5, 0.8, 0.1)
	local look = (v3(GOAL.X, 0, GOAL.Z) - v3(home.X, 0, home.Z)).Unit:Lerp(dir, 0.45).Unit
	local DEN = CFrame.fromMatrix(home, look, UP, look:Cross(UP))
	local J = BearData.joints
	local flip = v3(1, 1, -1)
	local goal = DEN:PointToObjectSpace(GOAL) / k
	local function lift(t: number): number -- it takes shape in the air and drops
		local up = 3.4 * (1 - seg(t, 1.90, STAND) ^ 2)
		return if t < LEAVE then up else 2.5 * smooth(seg(t, LEAVE + 0.1, 5.2))
	end
	local bones: { [string]: CFrame } = {}
	local pawAt = Vector3.zero
	local function pose(t: number)
		local p = posed(t)
		local h = lift(t)
		local breath = 0.06 * math.sin(t * 4)
		local hip = v3(p[2], p[3] + h + breath, 0)
		local torso = CFrame.new(hip) * CFrame.Angles(0, 0, math.rad(p[4] - 42.3)) * CFrame.new(-J.hip)
		bones.torso = torso
		local roar = if t > ROAR and t < 3.0 then 0.03 * math.sin(t * 46) else 0
		local neck = torso * J.neck
		bones.head = CFrame.new(neck) * CFrame.Angles(0, math.rad(-p[7]) * s, 0) * CFrame.Angles(0, 0, math.rad(p[5]) + 0.3 * math.rad(p[4] - 42.3) + roar) * CFrame.new(-J.neck)
		bones.jaw = bones.head * CFrame.new(J.jaw) * CFrame.Angles(0, 0, -math.rad(p[6]) - roar) * CFrame.new(-J.jaw)
		for _, q in { 1, -1 } do
			local name = if q == 1 then "R" else "L"
			local m = if q == 1 then Vector3.one else flip
			local strikes = q == s
			local target = if strikes then v3(p[8], p[9], p[10] * q) else v3(p[11], p[12], p[13] * q)
			if strikes and t > 3.04 and t < 3.8 then -- the blow: one round swing over the head down to the target
				local u = seg(t, 3.04, BLOW) ^ 1.7
				local from, over, down = v3(0.2, 11.0, 3.0 * q), v3(goal.X - 0.5, 12.6, goal.Z), v3(goal.X - 0.7, goal.Y, goal.Z)
				local swing = from:Lerp(over, u):Lerp(over:Lerp(down, u), u)
				target = swing:Lerp(target, smooth(seg(t, 3.46, 3.8)))
			end
			target += UP * h * (if t < BLOW then 1 else 0.6)
			local from = torso * (J.sh * m)
			local elbow, paw = joint(from, target, (J.el - J.sh).Magnitude, (J.pa - J.el).Magnitude, v3(-0.35, -0.55, 0.8 * q))
			bones["arm" .. name], bones["paw" .. name] = fit(J.sh * m, J.el * m, from, elbow), fit(J.el * m, J.pa * m, elbow, paw)
			if strikes then
				pawAt = (DEN * CFrame.new((paw + (paw - elbow).Unit * 0.8) * k)).Position
			end
			local root = torso * (J.hi * m)
			local tuck = if t < STAND then 0.8 * seg(h, 0, 2) else 0.5 * seg(h, 0, 2)
			local ground = v3(J.an.X + (if q == s then 0.7 else -0.9), J.an.Y + h + tuck, J.an.Z * q)
			local knee, ankle = joint(root, ground, (J.kn - J.hi).Magnitude, (J.an - J.kn).Magnitude, v3(1, 0.1, 0.25 * q))
			bones["leg" .. name] = fit(J.hi * m, J.kn * m, root, knee)
			bones["foot" .. name] = CFrame.new(ankle) * CFrame.Angles(0, 0, -0.5 * tuck) * CFrame.new(-(J.an * m))
		end
	end

	-- ---- its faces. Every triangle becomes two wedges, the light on them is painted: night above, a cold glow below
	local bear = Instance.new("Model")
	bear.Name = "GreatBear"
	bear.Parent = job.model
	local faces: { Face } = {}
	local parts: { BasePart } = {}
	local frames: { CFrame } = {}
	local free: { number } = {}
	local function piece(kind: string, color: Color3, neon: boolean): number
		local p = Shapes.plain(kind, color, neon)
		p.Size = Vector3.one * 0.05
		p.Parent = bear
		table.insert(parts, p)
		table.insert(frames, p.CFrame)
		return #parts
	end
	-- facing: the way a face looks. On a phone a face only gets a real wedge while it looks at the camera, nobody sees the far side
	local function put(kind: string, bone: string, cf: CFrame, size: Vector3, color: Color3, neon: boolean, near: number, facing: Vector3?)
		local lazy = if phone then facing else nil
		local slot = if lazy then 0 else piece(kind, color, neon)
		local wait = 1.52 + 0.26 * near + rng:NextNumber(0, 0.10)
		table.insert(faces, { part = if slot > 0 then parts[slot] else nil, slot = slot, out2 = lazy, color = color, size = size, at = cf, bone = bone, t0 = wait, out = v3(rng:NextNumber(-1, 1), rng:NextNumber(-0.4, 1), rng:NextNumber(-1, 1)), from = rng:NextInteger(1, 7), done = false })
	end
	local function near(p: Vector3): number -- 0 = tail, 1 = nose: that is how it grows
		return math.clamp((p.X + 5) / 10, 0, 1)
	end
	local function form(name: string, bone: string, m: Vector3)
		local d = BearData.bones[name][if phone then "phone" else "pc"]
		local function corner(i: number): Vector3
			return v3(d.v[i * 3 - 2], d.v[i * 3 - 1], d.v[i * 3]) / 100 * m
		end
		for i = 1, #d.f, 3 do
			local a, b, c = corner(d.f[i]), corner(d.f[i + 1]), corner(d.f[i + 2])
			local out = (b - a):Cross(c - a)
			out = if out.Magnitude > 1e-6 then out.Unit * m.Z else UP
			local mid = (a + b + c) / 3
			local ab, ac, bc = b - a, c - a, c - b
			local x, y, z = ab:Dot(ab), ac:Dot(ac), bc:Dot(bc)
			if x > y and x > z then
				c, a = a, c
			elseif y > z and y > x then
				a, b = b, a
			end
			ab, ac, bc = b - a, c - a, c - b
			local right = ac:Cross(ab)
			if right.Magnitude > 1e-6 then
				right = right.Unit
				local up = bc:Cross(right).Unit
				local back = bc.Unit
				local high = math.abs(ab:Dot(up))
				local l = math.clamp(0.40 + 0.42 * out.Y + 0.14 * out.Z * s + 0.24 * out.X + rng:NextNumber(-0.08, 0.08), 0, 1)
				local color = rgb(6, 10, 40):Lerp(rgb(34, 88, 190), l * l * 1.25):Lerp(rgb(130, 200, 250), math.max(0, l - 0.62) * 1.7):Lerp(rgb(92, 44, 150), 0.34 * (1 - near(mid)))
				put("Wedge", bone, CFrame.fromMatrix((a + b) / 2, right, up, back), v3(0.10, high, math.abs(ab:Dot(back))), color, true, near(mid), out)
				put("Wedge", bone, CFrame.fromMatrix((a + c) / 2, -right, up, -back), v3(0.10, high, math.abs(ac:Dot(back))), color, true, near(mid), out)
			end
		end
		if not phone then
			for i = 1, #d.e, 2 do
				local a, b = corner(d.e[i]), corner(d.e[i + 1])
				put("Block", bone, frame((a + b) / 2, b - a), v3((b - a).Magnitude, 0.065, 0.065), rgb(150, 212, 255), true, near(a))
			end
		end
	end
	local function sprinkle(name: string, bone: string, m: Vector3, count: number) -- small stars that sit on the corners and in the faces
		local d = BearData.bones[name].pc
		for _ = 1, if phone then math.ceil(count * 0.3) else count do
			local i = rng:NextInteger(0, #d.f // 3 - 1) * 3
			local u, w = rng:NextNumber(0, 0.6), rng:NextNumber(0, 0.4)
			local p = Vector3.zero
			for j, q in { u, w, 1 - u - w } do
				local c = d.f[i + j]
				p += v3(d.v[c * 3 - 2], d.v[c * 3 - 1], d.v[c * 3]) / 100 * q
			end
			local size = 0.07 + 0.12 * rng:NextNumber() ^ 3
			put("Ball", bone, CFrame.new(p * m), Vector3.one * size * 1.4, if rng:NextNumber() > 0.8 then rgb(255, 226, 160) else rgb(224, 240, 255), true, near(p))
		end
	end
	sprinkle("torso", "torso", Vector3.one, 44)
	sprinkle("head", "head", Vector3.one, 12)
	form("torso", "torso", Vector3.one)
	form("head", "head", Vector3.one)
	form("jaw", "jaw", Vector3.one)
	local H = J.head
	for _, q in { 1, -1 } do
		local name = if q == 1 then "R" else "L"
		local m = if q == 1 then Vector3.one else flip
		for _, q2 in { { "arm", 9 }, { "paw", 6 }, { "leg", 6 }, { "foot", 4 } } do
			sprinkle(q2[1] :: string, q2[1] .. name, m, q2[2] :: number)
		end
		form("arm", "arm" .. name, m)
		form("paw", "paw" .. name, m)
		form("leg", "leg" .. name, m)
		form("foot", "foot" .. name, m)
		-- round ears, eyes of gold, teeth, claws of light
		put("Ball", "head", CFrame.new(H + v3(-0.30, 1.12, 0.98 * q)), v3(0.94, 0.94, 0.94), rgb(30, 74, 172), true, 0.8)
		put("Ball", "head", CFrame.new(H + v3(-0.10, 1.14, 1.06 * q)), v3(0.66, 0.66, 0.66), rgb(112, 178, 246), true, 0.8)
		put("Block", "head", CFrame.new(H + v3(1.02, 0.42, 0.86 * q)) * CFrame.Angles(0, -0.75 * q, -0.25), v3(0.26, 0.30, 0.56), rgb(255, 224, 140), true, 0.9)
		put("Block", "head", CFrame.new(H + v3(1.02, 0.66, 0.86 * q)) * CFrame.Angles(0.35 * q, -0.75 * q, -0.25), v3(0.40, 0.20, 0.80), rgb(12, 24, 78), true, 0.9)
		for i = 0, if phone then 0 else 2 do
			local big = if i == 0 then 1 else 0.6
			put("Wedge", "head", CFrame.new(H + v3(1.80 - 0.34 * i, -0.86, (0.26 + 0.08 * i) * q)) * CFrame.Angles(math.pi, 0, 0), v3(0.13, 0.42 * big, 0.17), WHITE, true, 1)
			put("Wedge", "jaw", CFrame.new(J.jaw + v3(1.24 - 0.32 * i, -0.18, (0.22 + 0.07 * i) * q)), v3(0.13, 0.36 * big, 0.17), WHITE, true, 1)
		end
		for i = 1, 4 do
			put("Cylinder", "paw" .. name, CFrame.new(J.pa * m + v3(1.30, -0.42, (i - 2.5) * 0.44)) * CFrame.Angles(0, 0, -0.55), v3(0.85, 0.20, 0.20), ICE, true, 1)
		end
	end
	put("Ball", "head", CFrame.new(H + v3(1.98, -0.20, 0)), v3(0.46, 0.42, 0.56), rgb(8, 14, 48), true, 1)

	-- ---- the seven stars
	local dipper = {}
	for i = 1, 7 do
		local ball = Shapes.plain("Ball", WHITE, true)
		ball.Parent = job.model
		local h = Build.anchor(job.model, CFrame.new(at(SKY[i].X, SKY[i].Y, -SKY[i].Z)))
		local shine = Build.emitter(h, { Name = "Star", TextureName = "stars_star", Lifetime = NumberRange.new(0.10), Speed = NumberRange.new(0), LockedToPart = true, Rotation = NumberRange.new(-4, 4), Color = Build.cs(ICE), LightEmission = 1, Size = Build.ns(1.9 * k), Transparency = Build.ns(0.05), ZOffset = 2 })
		dipper[i] = { ball = ball, home = h, shine = shine }
	end
	local wires = {}
	for i = 1, #LINKS do
		local core = Shapes.plain("Block", ICE, true)
		core.Parent = job.model
		local a, b = Build.attachment(dipper[LINKS[i][1]].home), Build.attachment(dipper[LINKS[i][2]].home)
		wires[i] = { core = core, a = a, b = b, soft = Build.beam(dipper[LINKS[i][1]].home, a, b, { TextureName = "soft_band", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 1, Width0 = 0.5 * k, Width1 = 0.5 * k, Color = Build.cs(SKYBLUE), Transparency = Build.ns(0.15), LightEmission = 1, Enabled = false }) }
	end
	local LEAD = T.stars
	local function starAt(i: number, t: number): Vector3
		local air = at(SKY[i].X, SKY[i].Y, -SKY[i].Z)
		local u = smooth(seg(t, PULL, PULL + 0.42))
		if u <= 0 then
			return air
		end
		local q = SEATS[i]
		local on = (DEN * CFrame.new((if i > 3 then bones.torso * v3(q.X, q.Y, q.Z * s) else (CFrame.new(bones.torso * J.hip) * CFrame.Angles(0, 0, 0.05 * i * math.sin(t * 3 - i)) * CFrame.new(-J.hip)) * (q + v3(0, 0.25 * math.sin(t * 2.6 + i), 0))) * k)).Position
		local p = air:Lerp(on, u)
		local w = seg(t, LEAVE + 0.35, 5.5)
		return p + UP * 26 * w * w * k
	end
	local reins = { streak(job, Build.anchor(job.model, CFrame.new(at(1, 6, 0))), "soft_band", 1, 5), streak(job, Build.anchor(job.model, CFrame.new(at(1, 6, 0))), "soft_band", 1, 5) }
	local nextShine, odd = 0, false
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		-- the bear
		local shape = t > PULL and t < 5.3
		if shape then
			pose(t)
			odd = not odd
			if not (phone and odd) then
				local turned: { [string]: CFrame } = {}
				for name, cf in bones do
					turned[name] = DEN * (CFrame.new(cf.Position * k) * cf.Rotation)
				end
				local quake = if t > BLOW and t < BLOW + 0.12 then 0 else 1
				local lens = workspace.CurrentCamera
				local from = if lens then lens.CFrame.Position else here
				if phone then -- give back what turned away, before others ask for it
					for _, q in faces do
						local out2 = q.out2
						if out2 and q.part then
							local b = turned[q.bone]
							if b:VectorToWorldSpace(out2):Dot(from - b * (q.at.Position * k)) <= 0 then
								q.part.Transparency = 1
								table.insert(free, q.slot)
								q.part, q.slot = nil, 0
							end
						end
					end
				end
				for _, q in faces do
					local cf = turned[q.bone] * (CFrame.new(q.at.Position * k) * q.at.Rotation)
					if not q.part then
						local out2 = q.out2
						if not out2 or t < q.t0 or turned[q.bone]:VectorToWorldSpace(out2):Dot(from - cf.Position) <= 0 then
							continue
						end
						q.slot = table.remove(free) or piece("Wedge", q.color, true)
						parts[q.slot].Color = q.color
						q.part, q.done = parts[q.slot], false
					end
					local part = parts[q.slot]
					if t < q.t0 + 0.30 then
						local u = Motion.outCubic(seg(t, q.t0, q.t0 + 0.28))
						if u > 0 then
							local start = starAt(q.from, t)
							cf = CFrame.new((start + q.out * 1.6 * math.sin(u * math.pi) * k):Lerp(cf.Position, u)) * cf.Rotation * CFrame.Angles((1 - u) * 5, (1 - u) * 4, 0)
							part.Size, part.Transparency = q.size * k * math.max(0.05, u), 0
						end
					elseif not q.done then
						q.done = true
						part.Size, part.Transparency = q.size * k, 0
					elseif t > LEAVE then -- from the nose to the tail it becomes night again
						local w = seg(t, LEAVE + (1.8 - q.t0) * 1.2, LEAVE + 0.46 + (1.8 - q.t0) * 1.2)
						if w > 0 then
							cf = CFrame.new(q.out * 2.4 * w * k + UP * 6 * w * w * k) * cf * CFrame.Angles(w * 3, w * 2, 0)
							part.Size = q.size * k * math.max(0.05, 1 - w)
							part.Transparency = if w >= 1 then 1 else 0
						end
					end
					frames[q.slot] = cf
				end
				if quake > 0 or not phone then
					workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
				end
			end
		elseif t >= 5.3 then
			for _, part in parts do
				part.Transparency = 1
			end
		end
		-- stars and lines
		local gone = seg(t, 4.9, 5.4)
		for i, q in dipper do
			local on = seg(t, LEAD[i], LEAD[i] + 0.10)
			local pop = 1 + 1.6 * math.exp(-math.max(0, t - LEAD[i]) * 9)
			local p = starAt(i, t)
			q.home.CFrame = CFrame.new(p)
			q.ball.CFrame = CFrame.new(p)
			q.ball.Size = Vector3.one * math.max(0.05, 0.34 * on * pop * (1 - gone)) * k
			q.ball.Transparency = if on > 0 and gone < 1 then 0 else 1
		end
		if t >= nextShine then
			nextShine = t + 0.05
			for i, q in dipper do
				if t > LEAD[i] and gone < 0.8 then
					q.shine:Emit(1)
				end
			end
		end
		for i, w in wires do
			local a, b = LINKS[i][1], LINKS[i][2]
			local begin = if i == 7 then 1.32 else LEAD[i]
			local u = seg(t, begin, begin + 0.14)
			local p0 = starAt(a, t)
			local p1 = p0:Lerp(starAt(b, t), u)
			local on = u > 0 and gone < 0.6
			w.soft.Enabled = on
			w.core.Transparency = if on then 0 else 1
			if on and (p1 - p0).Magnitude > 0.05 then
				w.core.CFrame = frame((p0 + p1) / 2, p1 - p0)
				w.core.Size = v3((p1 - p0).Magnitude, 0.06 * k, 0.06 * k)
				w.a.WorldPosition, w.b.WorldPosition = p0, p1
			end
		end
		-- a thread of light from her finger: to the star she is touching, later to the tail of the bear like a rein
		local tip = finger()
		local now = 0
		for i, when in LEAD do
			if t > when - 0.10 then
				now = i
			end
		end
		local show = now > 0 and t < LEAVE + 0.1
		local target = if now == 0 then tip elseif t < PULL then starAt(now, t) else starAt(1, t)
		if t >= PULL and t < PULL + 0.2 then
			target = starAt(7, t):Lerp(starAt(1, t), seg(t, PULL, PULL + 0.2))
		end
		local slack = if t < PULL then 0.1 else 0.9
		local function way(u: number): Vector3
			return tip:Lerp(target, u) - UP * math.sin(u * math.pi) * slack * k + side * 0.10 * math.sin(u * 14 - t * 16) * k
		end
		reins[1](way, 0.45 * k, GOLD, if show then 0.35 else 1)
		reins[2](way, 0.15 * k, WHITE, if show then 0.05 else 1)
		return t > 5.7
	end)
	for i, when in LEAD do
		local h = dipper[i].home
		burst(job, h, when, n(8), "glint_star4", { Name = "Ping", Lifetime = NumberRange.new(0.25, 0.5), Speed = NumberRange.new(3 * k, 9 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Color = Build.cs(if i % 2 == 0 then ICE else GOLD), Size = Build.ns({ 0, 0.4 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1 })
		burst(job, h, when, 1, "ring_thin", { Name = "Ping", Lifetime = NumberRange.new(0.30), Speed = NumberRange.new(0), Color = Build.cs(SKYBLUE), Size = Build.ns(0.4 * k, 1.8 * k), Transparency = Build.ns(0.1, 1), ZOffset = 1 })
		local p = at(SKY[i].X, 0.12, -SKY[i].Z)
		burst(job, Build.anchor(job.model, CFrame.new(p)), when + 0.02, 1, "stars_ripple", { Name = "Ripple", Lifetime = NumberRange.new(0.8), Speed = NumberRange.new(0.01), Orientation = Enum.ParticleOrientation.VelocityPerpendicular, EmissionDirection = Enum.NormalId.Top, Color = Build.cs(SKYBLUE), Size = Build.ns(0.4 * k, 2.2 * k), Transparency = Build.ns(0.2, 1) })
	end

	-- ---- she pulls: stars fall into the figure
	local flash = Build.anchor(job.model, CFrame.new(at(5.4, 7.4, -2.4)))
	burst(job, flash, PULL, n(26), "glint_star4", { Name = "Loose", Lifetime = NumberRange.new(0.4, 0.9), Speed = NumberRange.new(5 * k, 18 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Color = Build.cs(ICE), Size = Build.ns({ 0, 0.5 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	for i = 1, if phone then 6 else 13 do
		local start = PULL + 0.03 * i
		local h = Build.anchor(job.model, CFrame.new(at(3, 12, -3)))
		local draw = streak(job, h, "soft_band", 1, 3)
		local to = at(rng:NextNumber(1, 8), rng:NextNumber(4, 9), -3.2)
		local from = to + (UP * 11 - dir * 7 + side * rng:NextNumber(-2, 2)) * k
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < start then
				return false
			end
			local u = seg(t, start, start + 0.26)
			local tail = smooth(seg(t, start + 0.12, start + 0.36))
			draw(function(q: number): Vector3
				return from:Lerp(to, u + (tail - u) * math.clamp(q, 0, 1))
			end, 0.42 * k, if i % 3 == 0 then GOLD else ICE, if tail >= 1 then 1 else 0.05)
			return tail >= 1
		end)
	end
	local chart = plane(job, "stars_chart", 1, 0.2)
	local chart2 = plane(job, "stars_chart", 1, 0.2)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local a = Motion.outCubic(seg(t, 1.36, 1.9))
		local c = 1 - 0.80 * seg(t, 1.36, 1.6) * (1 - smooth(seg(t, LEAVE + 0.2, 5.1)))
		local p = at(5.4, 0.10, -1.6)
		chart(CFrame.new(p) * CFrame.Angles(0, t * 0.35, 0), 17 * a * k, 17 * a * k, SKYBLUE, c)
		chart2(CFrame.new(p + UP * 0.02) * CFrame.Angles(0, -t * 0.5, 0), 9 * a * k, 9 * a * k, GOLD, 1 - (1 - c) * 0.6)
		return t > 5.2
	end)

	-- ---- water or dust: a crown of spray that is thrown up. heavy = how much
	local function crownOf(p: Vector3, when: number, r: number, heavy: number)
		local count = if phone then 9 else 20
		for i = 1, count do
			local a = i / count * math.pi * 2 + rng:NextNumber(-0.1, 0.1)
			local d = dir * math.cos(a) + side * math.sin(a)
			local h = (3.2 + rng:NextNumber(0, 2.6)) * heavy
			burst(job, Build.anchor(job.model, CFrame.new(p + d * r * k + UP * h * 0.42 * k)), when + 0.012 * (i % 4), 1, "foam_burst", { Name = "Spray", Lifetime = NumberRange.new(0.6, 0.85), Speed = NumberRange.new(0.01), Orientation = Enum.ParticleOrientation.FacingCameraWorldUp, Acceleration = Vector3.new(d.X * 7 * k, 1 * k, d.Z * 7 * k), Color = Build.cs(ICE, SKYBLUE), LightEmission = 0.35, LightInfluence = 0.2, Size = Build.ns(h * 0.55 * k, h * 0.7 * k), Transparency = Build.ns({ 0, 0 }, { 0.7, 0.25 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 0.4 })
		end
		local h = Build.anchor(job.model, CFrame.new(p + UP * 0.4 * k))
		burst(job, h, when, n(34 * heavy), "glint_star4", { Name = "Drops", Lifetime = NumberRange.new(0.6, 1.2), Speed = NumberRange.new(10 * k, 26 * heavy * k), SpreadAngle = Vector2.new(62, 62), EmissionDirection = Enum.NormalId.Top, Drag = 1, Acceleration = Vector3.new(0, -34 * k, 0), Color = Build.cs(ICE), Size = Build.ns({ 0, 0.26 * k }, { 1, 0.08 * k }), Transparency = Build.ns({ 0, 0 }, { 0.8, 0.1 }, { 1, 1 }) })
		for i = 0, 2 do
			burst(job, Build.anchor(job.model, CFrame.new(p + UP * (0.12 + 0.02 * i))), when + 0.10 * i, 1, "stars_ripple", { Name = "Ripple", Lifetime = NumberRange.new(0.9), Speed = NumberRange.new(0.01), Orientation = Enum.ParticleOrientation.VelocityPerpendicular, EmissionDirection = Enum.NormalId.Top, Rotation = NumberRange.new(0, 360), Color = Build.cs(if i == 1 then ICE else SKYBLUE), Size = Build.ns({ 0, r * 0.7 * k }, { 0.4, r * (1.7 + 0.4 * i) * k }, { 1, r * (2.4 + 0.6 * i) * k }), Transparency = Build.ns({ 0, 0.05 }, { 0.5, 0.35 }, { 1, 1 }) })
		end
	end
	crownOf(at(2.6, 0, -3.2), STAND, 2.6, 0.85)
	Screen.kick(job, STAND, 1.0, 0.3, home, 80)
	Screen.shake(job, ROAR + 0.05, 0.13, 0.45)
	for i = 0, 2 do -- the breath of the bear: rings and small stars out of its mouth
		Runner.at(job, ROAR + 0.10 + 0.11 * i, function()
			local mouth = DEN * (CFrame.new(bones.head.Position * k) * bones.head.Rotation) * CFrame.new((H + v3(2.0, -0.8, 0)) * k)
			local h = Build.anchor(job.model, CFrame.lookAt(mouth.Position, mouth.Position + mouth.RightVector))
			burst(job, h, 0, 1, "ring_thin", { Name = "Breath", Lifetime = NumberRange.new(0.4), Speed = NumberRange.new(13 * k), EmissionDirection = Enum.NormalId.Front, Color = Build.cs(ICE), Size = Build.ns(0.5 * k, 2.6 * k), Transparency = Build.ns(0.15, 1) })
			burst(job, h, 0, n(12), "glint_star4", { Name = "Breath", Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(10 * k, 24 * k), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(24, 24), Drag = 2.4, Color = Build.cs(if i == 1 then GOLD else ICE), Size = Build.ns({ 0, 0.36 * k }, { 1, 0 }), Transparency = Build.ns(0) })
		end)
	end

	-- ---- the blow: four rakes of light behind the claws, then the spray
	local trails = {}
	for i = 1, if phone then 2 else 4 do
		trails[i] = streak(job, Build.anchor(job.model, CFrame.new(GOAL)), "soft_band", 1, 6)
	end
	local path: { { t: number, p: Vector3 } } = {}
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < 3.02 then
			return false
		end
		if t < BLOW + 0.02 then
			table.insert(path, 1, { t = t, p = pawAt })
		end
		local fade = smooth(seg(t, BLOW + 0.04, BLOW + 0.30))
		for i, draw in trails do
			local off = (i - (#trails + 1) / 2) * 0.55 * k
			draw(function(u: number): Vector3
				local x = 1 + math.clamp(u, 0, 1) * (#path - 1)
				local a = math.clamp(math.floor(x), 1, math.max(1, #path - 1))
				local p = path[a].p:Lerp(path[math.min(#path, a + 1)].p, x - a)
				return p + side * off + dir * off * 0.4
			end, 0.62 * k, if i % 2 == 0 then ICE else SKYBLUE, if #path > 2 then 0.05 + 0.95 * fade else 1)
		end
		return fade >= 1
	end)
	local rake = plane(job, "stars_claw", 1, 1.4)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < BLOW - 0.03 then
			return false
		end
		local u = Motion.outCubic(seg(t, BLOW - 0.03, BLOW + 0.07))
		local p = GOAL + UP * 1.9 * k - dir * 0.5 * k
		local e = eye(p)
		local x = UP:Cross(e).Unit
		local lying = CFrame.fromMatrix(p + e * 1.2 * k, x, e, x:Cross(e)) * CFrame.Angles(0, math.rad(-52) * s, 0)
		rake(lying * CFrame.new((u - 1) * 2 * k, 0, 0), 7.4 * k * (0.5 + 0.5 * u), 4.8 * k, WHITE, smooth(seg(t, BLOW + 0.10, BLOW + 0.36)))
		return t > BLOW + 0.4
	end)
	local low = v3(GOAL.X, floor, GOAL.Z)
	star(job, GOAL - eye(GOAL) * 1.6 * k + UP * 0.6 * k, BLOW, 9 * k, ICE, 24)
	crownOf(low, BLOW + 0.01, 2.7, 1.45)
	burst(job, Build.anchor(job.model, CFrame.new(GOAL)), BLOW, n(34), "spark_streak", { Name = "Sparks", Lifetime = NumberRange.new(0.3, 0.7), Speed = NumberRange.new(14 * k, 40 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Orientation = Enum.ParticleOrientation.VelocityParallel, Color = Build.cs(ICE, SKYBLUE), Size = Build.ns(0.9 * k, 0.2 * k), Transparency = Build.ns(0, 1), ZOffset = 1 })
	burst(job, Build.anchor(job.model, CFrame.new(low + UP * 0.6 * k)), BLOW + 0.04, n(16), "smoke_puff", { Name = "Mist", Lifetime = NumberRange.new(0.8, 1.4), Speed = NumberRange.new(4 * k, 13 * k), SpreadAngle = Vector2.new(80, 80), EmissionDirection = Enum.NormalId.Top, Drag = 3, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-30, 30), Color = Build.cs(rgb(168, 208, 246)), LightEmission = 0.3, Size = Build.ns(1 * k, 2.8 * k), Transparency = Build.ns({ 0, 0.55 }, { 1, 1 }), ZOffset = -1 })
	Screen.kick(job, BLOW, 1.7, 0.45, GOAL, 80)
	Screen.pulse(job, BLOW, 0.25, rgb(206, 230, 255), 0.05, 0.12, 0.1)
	local lamp = Build.light(Build.anchor(job.model, CFrame.new(at(6, 6, 0))), rgb(150, 200, 255), 0, 26 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		lamp.Brightness = 0.9 * smooth(seg(t, PULL, STAND)) * (1 - smooth(seg(t, LEAVE, 5.1))) + (if t > BLOW then 2 * math.exp(-(t - BLOW) * 5) else 0)
		return t > 5.2
	end)

	-- ---- it goes home
	for i = 1, if phone then 5 else 10 do
		burst(job, Build.anchor(job.model, CFrame.new(at(rng:NextNumber(1, 9), rng:NextNumber(2, 8), -3.2))), LEAVE + 0.06 * i, n(7), "glint_star4", { Name = "Climb", Lifetime = NumberRange.new(0.8, 1.4), Speed = NumberRange.new(3 * k, 9 * k), EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(30, 30), Acceleration = Vector3.new(0, 9 * k, 0), Color = Build.cs(if i % 3 == 0 then GOLD else ICE), Size = Build.ns({ 0, 0 }, { 0.2, 0.42 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	end
	-- one star was forgotten
	local little = Shapes.rig(job.model, "LittleStar")
	for i = 1, 5 do
		local a = i / 5 * math.pi * 2 + math.pi / 2
		local tip = v3(math.cos(a), math.sin(a), 0) * 0.92
		local left, right = v3(math.cos(a + 0.63), math.sin(a + 0.63), 0) * 0.32, v3(math.cos(a - 0.63), math.sin(a - 0.63), 0) * 0.32
		for _, q in { left, right } do
			local along = tip - q
			little.add("Block", CFrame.fromMatrix((tip + q) / 2 * 0.86, along.Unit, Vector3.zAxis:Cross(along.Unit), Vector3.zAxis), v3(along.Magnitude * 0.96, 0.17, 0.24), rgb(255, 176, 40), { Neon = true })
		end
	end
	little.add("Cylinder", Shapes.turn(0, 90, 0), v3(0.30, 0.60, 0.60), rgb(255, 216, 110), { Neon = true })
	local tail = Build.emitter(Build.anchor(job.model, CFrame.new(at(10, 12, 0))), { Name = "Tail", TextureName = "glint_star4", Lifetime = NumberRange.new(0.3, 0.6), Speed = NumberRange.new(0.5 * k, 2 * k), SpreadAngle = Vector2.new(180, 180), Color = Build.cs(GOLD), Size = Build.ns({ 0, 0.34 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	local hitAt, fell, nextTail = Vector3.zero, dir, 0
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < BONK - 0.42 then
			return false
		end
		local top = crown.at().Position + UP * 0.95 * k
		local p, roll
		if t < BONK then
			local u = seg(t, BONK - 0.42, BONK)
			p, roll = top + UP * 11 * (1 - u * u) * k - dir * 2.4 * (1 - u) * k, u * 9
			hitAt = top
		else -- up again, to the side, once more on the floor
			local w = t - BONK
			local y = 6.4 * w - 17 * w * w
			local ground = floor + 0.62 * k - hitAt.Y
			local w1 = 0.62
			if w > w1 then
				y = math.max(ground / k, ground / k + 3 * (w - w1) - 17 * (w - w1) ^ 2)
			else
				y = math.max(ground / k, y)
			end
			p, roll = hitAt - fell * math.min(w, 0.8) * 2.3 * k + UP * y * k + side * s * 0.9 * math.min(w, 0.8) * k, 9 + 7 * math.min(w, 0.8)
		end
		local e = eye(p)
		little.set(CFrame.lookAt(p, p - e) * CFrame.Angles(0, 0, roll), k * (1 - smooth(seg(t, 5.85, 5.98))))
		;(tail.Parent :: BasePart).CFrame = CFrame.new(p)
		if t > nextTail and t < 5.7 then
			nextTail = t + 0.03
			tail:Emit(1)
		end
		if t > 5.98 then
			little.hide()
		end
		return t > 5.98
	end)
	Runner.at(job, BONK, function()
		local h = Build.anchor(job.model, CFrame.new(crown.at().Position + UP * 0.8 * k))
		burst(job, h, 0, 5, "emoji_sparkle", { Name = "Bonk", Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(5 * k, 9 * k), SpreadAngle = Vector2.new(70, 70), Drag = 4, Color = Build.cs(GOLD), Size = Build.ns({ 0, 0.2 * k }, { 0.2, 0.5 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1 })
		burst(job, h, 0, 1, "ring_thin", { Name = "Bonk", Lifetime = NumberRange.new(0.25), Speed = NumberRange.new(0), Color = Build.cs(GOLD), Size = Build.ns(0.3 * k, 1.5 * k), Transparency = Build.ns(0, 1), ZOffset = 1 })
	end)
end

return Stars
