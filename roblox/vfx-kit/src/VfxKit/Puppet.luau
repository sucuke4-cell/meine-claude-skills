--!strict
-- Puppet: ten threads out of ten fingers (movement: PuppetMoves.luau, pictures: tools/puppet_textures.py).
--   threads = she throws them, they wind round arms, legs and chest, a cross of wood rises above him, he hangs on it and has to dance to her hands.
--             Needles sew him into the air, everything is pulled tight, then two fingers cut: all threads at once, he falls like a puppet
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Puppet.REACH in front). ctx.character / ctx.targetCharacter = both people:
-- the threads start at her real hands and end at his real joints, so every dance the game plays looks right. The cross tips with the height of her hands.
-- What the game does itself: play both movements, lift him from TIMES.lift to TIMES.snip, damage at every beat, at the pins and at TIMES.heap.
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
local ALONG = Enum.ParticleOrientation.VelocityParallel
local FRONT = Enum.NormalId.Front
local seg, smooth, plane, fling = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane, Wonders.tools.fling
local burst, ring, limbs = Marvels.tools.burst, Marvels.tools.ring, Marvels.tools.limbs
local streakCard = Cuts.tools.streakCard
local setFloor, cloud = Veils.tools.setFloor, Veils.tools.cloud

local Puppet = {}
Puppet.LIFE = 6.1
Puppet.REACH = 9.4
-- moments for the game: she throws, they hold him, he is lifted, six beats of the dance, five needles, everything tight, the cut, he lies in a heap
Puppet.TIMES = { throw = 0.52, catch = 0.70, lift = 1.04, beats = { 1.50, 1.78, 2.06, 2.34, 2.62, 2.90 }, needles = 3.12, pins = { 3.38, 3.46, 3.54, 3.62, 3.70 }, tight = 3.90, snip = 4.22, heap = 4.62 }

local RED, WARM, GOLD, WOOD = rgb(255, 52, 72), rgb(255, 196, 170), rgb(226, 172, 72), rgb(140, 86, 54)
type Limb = { name: string, size: Vector3, at: () -> CFrame }

local function find(list: { Limb }, ...: string): Limb
	for _, name in { ... } do
		for _, limb in list do
			if limb.name == name then
				return limb
			end
		end
	end
	return list[1]
end
local function sparks(k: number, speed: number, spread: number, size: number, life: number): { [string]: any }
	return { Name = "Sparks", EmissionDirection = FRONT, Orientation = ALONG, Rotation = NumberRange.new(-90), Speed = NumberRange.new(speed * 0.3 * k, speed * k), SpreadAngle = Vector2.new(spread, spread), Drag = 2.4, Acceleration = v3(0, -20 * k, 0), Lifetime = NumberRange.new(life * 0.4, life), Size = Build.ns({ 0, size * 3 * k }, { 1, 0.03 * k }), Color = Build.cs({ 0, WHITE }, { 0.35, WARM }, { 1, RED }), LightEmission = 0.8, Transparency = Build.ns(0), ZOffset = 0.8 }
end
local function bits(k: number, speed: number, spread: number, life: number): { [string]: any } -- ends of thread that sink down and turn
	return { Name = "Bits", EmissionDirection = FRONT, Speed = NumberRange.new(speed * 0.3 * k, speed * k), SpreadAngle = Vector2.new(spread, spread), Drag = 3.4, Acceleration = v3(0, -7 * k, 0), Lifetime = NumberRange.new(life * 0.6, life), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-200, 200), Size = Build.ns({ 0, 0.36 * k, 0.12 * k }, { 1, 0.3 * k, 0.1 * k }), Color = Build.cs(WHITE), LightEmission = 0.45, Transparency = Build.ns({ 0, 0 }, { 0.75, 0.1 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = Enum.ParticleFlipbookMode.Random, FlipbookFramerate = NumberRange.new(0), FlipbookStartRandom = true, ZOffset = 0.4 }
end
local function glint(job: Job, p: Vector3, at: number, size: number, life: number)
	burst(job, Build.anchor(job.model, CFrame.new(p)), at, 1, "glint_star4", { Name = "Glint", Lifetime = NumberRange.new(life), Speed = NumberRange.new(0), Rotation = NumberRange.new(8), RotSpeed = NumberRange.new(50), Color = Build.cs(rgb(255, 224, 206)), LightEmission = 0.95, Size = Build.ns({ 0, size * 0.2 }, { 0.25, size * 0.5 }, { 1, 0 }), Transparency = Build.ns(0, 0.2), ZOffset = 1.6 })
end

function Puppet.build(job: Job, ctx: any)
	local k: number = ctx.scale or 1
	local phone = not Quality.allows(2)
	local rng = Random.new(ctx.seed or 8)
	local cf: CFrame = ctx.cf or CFrame.identity
	local here = cf.Position
	local dir = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local there: Vector3 = ctx.target or here + dir * Puppet.REACH * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		dir = flat.Unit
	end
	local side = dir:Cross(UP)
	local floor = there.Y
	setFloor(job, floor)
	local me, foe = limbs(ctx.character, CFrame.lookAt(here, here + dir), k), limbs(ctx.targetCharacter, CFrame.lookAt(there, here), k)
	local T = Puppet.TIMES
	local THROW, CATCH, LIFT, NEEDLES, TIGHT, SNIP, HEAP = T.throw, T.catch, T.lift, T.needles, T.tight, T.snip, T.heap
	local rh, lh = find(me, "RightHand", "Right Arm"), find(me, "LeftHand", "Left Arm")
	local chest = find(foe, "UpperTorso", "Torso")
	local function on(limb: Limb, x: number, y: number, z: number): () -> Vector3
		return function(): Vector3
			return limb.at() * v3(limb.size.X * x, limb.size.Y * y, limb.size.Z * z)
		end
	end
	local joint = {
		on(find(foe, "RightHand", "Right Arm"), 0, 0.2, 0), on(find(foe, "RightLowerArm", "Right Arm"), 0, 0.45, 0), on(find(foe, "RightUpperArm", "Right Arm"), 0, 0.5, 0), on(find(foe, "Head"), 0.25, 0.5, 0), on(find(foe, "RightLowerLeg", "Right Leg"), 0, 0.5, -0.4),
		on(find(foe, "LeftHand", "Left Arm"), 0, 0.2, 0), on(find(foe, "LeftLowerArm", "Left Arm"), 0, 0.45, 0), on(find(foe, "LeftUpperArm", "Left Arm"), 0, 0.5, 0), on(find(foe, "Head"), -0.25, 0.5, 0), on(find(foe, "LeftLowerLeg", "Left Leg"), 0, 0.5, -0.4),
	}
	local spread = { 0.30, 0.15, 0.0, -0.15, -0.30 } -- five fingers side by side
	local finger: { () -> Vector3 } = {}
	for i = 1, 10 do
		finger[i] = on(if i <= 5 then rh else lh, 0, -0.55, spread[(i - 1) % 5 + 1] * 1.3)
	end

	-- the cross nobody holds. It hangs above him, tips with her hands and nods on every beat
	local high = 9.3 * k
	local tip = 0
	local function cross(t: number): CFrame
		local lift = Motion.outCubic(seg(t, LIFT - 0.14, LIFT + 0.16))
		local want = math.clamp((rh.at().Position.Y - lh.at().Position.Y) / k * 0.13, -0.32, 0.32)
		tip += (want - tip) * 0.22
		local dip = 0
		for _, at in T.beats do
			dip += 0.35 * math.exp(-math.max(0, t - at) * 11) * seg(t, at - 0.03, at)
		end
		local pull = smooth(seg(t, NEEDLES, TIGHT)) * 0.7
		local y = 6.6 * k + (high - 6.6 * k) * lift + (pull - dip) * k + 0.08 * math.sin(t * 3) * k
		return CFrame.fromMatrix(v3(there.X, floor + y, there.Z), dir, UP, dir:Cross(UP)) * CFrame.Angles(tip, 0.10 * math.sin(t * 2.1), tip * 0.35)
	end
	local now = cross(0)
	local bars: { { part: Part, at: CFrame, size: Vector3, ball: boolean } } = {}
	local function bar(at: CFrame, size: Vector3, ball: boolean)
		local part = Build.part(job.model, now, size * k, { Material = if ball then Enum.Material.Metal else Enum.Material.Wood, Transparency = 1 })
		if ball then
			part.Shape = Enum.PartType.Ball
		end
		table.insert(bars, { part = part, at = CFrame.new(at.Position * k) * at.Rotation, size = size * k, ball = ball })
	end
	for _, one in { { CFrame.new(0, 0, 0), v3(6.2, 0.30, 0.52) }, { CFrame.new(1.9, 0.2, 0), v3(0.5, 0.28, 3.4) }, { CFrame.new(-1.9, 0.2, 0), v3(0.5, 0.28, 3.4) } } :: { { any } } do
		local at: CFrame, size: Vector3 = one[1], one[2]
		bar(at, size, false)
		for _, s in { -1, 1 } do
			local off = if size.X > size.Z then v3(size.X / 2 * s, 0, 0) else v3(0, 0, size.Z / 2 * s)
			bar(at * CFrame.new(off), v3(0.54, 0.54, 0.54), true)
		end
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t >= SNIP then
			return true
		end
		now = cross(t)
		local come = Motion.outBack(seg(t, LIFT - 0.16, LIFT + 0.10))
		for _, one in bars do
			one.part.CFrame = now * CFrame.new(one.at.Position * math.max(0.05, come)) * one.at.Rotation
			one.part.Size = one.size * math.max(0.05, come)
			one.part.Transparency = if t < LIFT - 0.14 then 1 else 0
			one.part.Color = (if one.ball then GOLD else WOOD):Lerp(rgb(255, 120, 110), 0.55 * (1 - seg(t, LIFT, LIFT + 0.5)) + 0.25 * seg(t, NEEDLES, TIGHT))
		end
		return false
	end)
	local hang: { () -> Vector3 } = {} -- where a thread runs over the cross
	local spots = { v3(-1.9, 0, 1.6), v3(-1.9, 0, 0.9), v3(-0.7, 0, 0.1), v3(0.2, 0, 0.12), v3(1.9, 0, 1.5), v3(-1.9, 0, -1.6), v3(-1.9, 0, -0.9), v3(-0.4, 0, -0.1), v3(0.6, 0, -0.12), v3(1.9, 0, -1.5) }
	for i, spot in spots do
		hang[i] = function(): Vector3
			return now * (spot * k)
		end
	end

	-- the threads: finger -> cross -> joint. First they fly straight at him
	for i = 1, 10 do
		local a, b = streakCard(job, "thread_red", 0.55, 0.3), streakCard(job, "thread_red", 0.55, 0.32)
		local late = 0.012 * ((i - 1) % 5)
		local sway, soft = rng:NextNumber(0, 6.28), rng:NextNumber(0.25, 0.85)
		local cutA, cutB = Vector3.zero, Vector3.zero
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < THROW + late then
				return false
			end
			local from, aim = finger[i](), joint[i]()
			local over = hang[i]()
			local tight = smooth(seg(t, TIGHT - 0.25, TIGHT))
			if t < SNIP then
				local fly = Motion.outCubic(seg(t, THROW + late, CATCH + late))
				local up = smooth(seg(t, LIFT - 0.12, LIFT + 0.12))
				local goal = aim:Lerp(over, up)
				local to = from:Lerp(goal, fly)
				local loose = (0.9 * (1 - seg(t, CATCH, CATCH + 0.12)) + soft * 0.9 * up * (1 - tight)) * k
				local shake = 0.05 * math.sin(t * 60 + i) * tight
				local wave = 0.5 * math.sin(t * 9 + sway) * (1 - fly) + 0.10 * math.sin(t * 5 + sway) * (1 - tight)
				a(from, to, (0.42 + 0.12 * tight) * k, -UP * loose * 0.5 + side * (wave + shake) * k, 0, 1, 0, WHITE)
				b(over, aim, (0.42 + 0.12 * tight) * k, side * (0.10 * math.sin(t * 7 + sway) * (1 - tight) + shake) * k, 0, 1, if up > 0.3 then 0 else 1, WHITE)
				cutA, cutB = from:Lerp(over, 0.45), over:Lerp(aim, 0.35)
				return false
			end
			-- cut: her half springs back to the hand, his half falls down on him
			local s = t - SNIP
			local gone = seg(s, 0.30, 0.8)
			local drop = 48 * s * s * k
			local rest = cutA:Lerp(from - UP * 1.4 * k + dir * 0.5 * k, Motion.outCubic(seg(s, 0, 0.35)))
			a(from, v3(rest.X, math.max(floor + 0.1, rest.Y), rest.Z), 0.46 * k, (UP * 0.5 * math.cos(s * 11 + sway) + side * 0.5 * math.sin(s * 9 + sway)) * k * (1 - gone), 0, 1, gone, WHITE)
			local fallen = v3(cutB.X, math.max(floor + 0.12, cutB.Y - drop), cutB.Z) + side * math.sin(sway) * 1.2 * seg(s, 0.1, 0.5) * k
			b(fallen, aim, 0.46 * k, (UP * 0.5 + side * 0.9 * math.sin(s * 8 + sway) + dir * 0.6 * math.cos(s * 7 + sway)) * k * seg(s, 0, 0.12), 0, 1, gone, WHITE)
			return s > 0.82
		end)
		Runner.at(job, THROW + late, function()
			glint(job, finger[i](), 0, 1.0 * k, 0.2)
		end)
	end
	for h, hand in { rh, lh } do
		local lamp = plane(job, "glow_soft", 0.9, 0.5)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local p = hand.at() * v3(0, -hand.size.Y * 0.55, 0)
			lamp(CFrame.new(p) * CFrame.Angles(math.pi / 2, 0, 0), 1.9 * k, 1.9 * k, RED, 1 - 0.34 * seg(t, THROW - 0.2, THROW) * (1 - seg(t, SNIP, SNIP + 0.4)))
			return t > SNIP + 0.45
		end)
		Runner.at(job, THROW, function()
			local p = finger[h * 5 - 2]()
			burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + dir)), 0, if phone then 5 else 14, "spark_streak", sparks(k, 24, 22, 0.13, 0.4))
			ring(job, p, 0, "ring_thin", 0.3 * k, 2.6 * k, 0.3, WARM, 0.9, 0.2)
		end)
	end
	Screen.kick(job, CATCH, 0.5, 0.2, there, 60 * k)

	-- wound round him: arms, shins, chest. They come loose with the cut
	local wraps = { { find(foe, "RightLowerArm", "Right Arm"), 1.75, 0 }, { find(foe, "LeftLowerArm", "Left Arm"), 1.75, 0 }, { find(foe, "RightLowerLeg", "Right Leg"), 1.75, 0 }, { find(foe, "LeftLowerLeg", "Left Leg"), 1.75, 0 }, { chest, 1.5, 0.12 } } :: { { any } }
	for i, wrap in wraps do
		local limb: Limb, fat: number, y0: number = wrap[1], wrap[2], wrap[3]
		for n = 1, if phone then 1 else 3 do
			local loop = plane(job, "thread_loop", 0.5, 0.05)
			local at = CATCH + 0.03 * i + 0.05 * n
			Runner.every(job, function(j: Job): boolean?
				local t = j.t
				local q = Motion.outCubic(seg(t, at, at + 0.22))
				local loose = seg(t, SNIP + 0.02 * n, SNIP + 0.4)
				local size = 1 + 1.6 * (1 - q) + 0.8 * loose - 0.05 * smooth(seg(t, TIGHT - 0.2, TIGHT))
				local lie = limb.at() * CFrame.new(0, limb.size.Y * (y0 + 0.17 * (n - 2)) - 1.2 * loose * k, 0) * CFrame.Angles(0.16 * math.sin(n * 2.3 + i), t * 1.2 * (1 - q) * 6, 0.16 * math.cos(n * 1.7 + i))
				loop(lie, limb.size.X * fat * size, limb.size.Z * (if i == 5 then 1.75 else fat) * size, WHITE, 1 - q * (1 - loose))
				return loose >= 1
			end)
		end
		Runner.at(job, CATCH + 0.03 * i, function()
			local p = limb.at().Position
			burst(job, Build.anchor(job.model, CFrame.lookAt(p, p - dir + UP * 0.3)), 0, if phone then 2 else 6, "spark_streak", sparks(k, 16, 80, 0.12, 0.35))
		end)
	end
	-- his joints are made of wood and gold as long as he hangs there
	local pegs: { { part: Part, limb: Limb, y: number, size: number } } = {}
	local wood = Instance.new("Model")
	wood.Name = "Joints"
	wood:SetAttribute("Film", true)
	wood.Parent = job.model
	for _, one in { { "RightLowerArm", 0.5, 1.18 }, { "LeftLowerArm", 0.5, 1.18 }, { "RightLowerLeg", 0.5, 1.12 }, { "LeftLowerLeg", 0.5, 1.12 } } :: { { any } } do
		local limb = find(foe, one[1], (string.gsub(one[1], "Lower", " ")))
		local part = Build.part(wood, limb.at(), Vector3.one, { Shape = Enum.PartType.Ball, Color = Color3.fromRGB(216, 164, 104), Material = Enum.Material.Wood, Transparency = 1 })
		table.insert(pegs, { part = part, limb = limb, y = one[2], size = limb.size.X * one[3] })
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local q = Motion.outBack(seg(t, LIFT, LIFT + 0.18)) * (1 - seg(t, 5.3, 5.7))
		for _, peg in pegs do
			peg.part.CFrame = peg.limb.at() * CFrame.new(0, peg.limb.size.Y * peg.y, 0)
			peg.part.Size = Vector3.one * math.max(0.05, peg.size * q)
			peg.part.Transparency = if q > 0.02 then 0 else 1
		end
		return t > 5.72
	end)

	-- the circle sewn into the floor: it grows with the lift, jumps on every beat
	local circle, light = plane(job, "thread_circle", 0.6, 0.02), plane(job, "glow_soft", 0.9, 0)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local q = Motion.outCubic(seg(t, CATCH, LIFT + 0.1))
		local gone = smooth(seg(t, SNIP + 0.3, 5.7))
		local beat = 0
		for _, at in T.beats do
			beat += math.exp(-math.max(0, t - at) * 8) * seg(t, at - 0.02, at)
		end
		local lie = CFrame.new(there.X, floor + 0.07, there.Z) * CFrame.Angles(0, t * 0.22 - 1.6 * (1 - q), 0)
		circle(lie, 8.8 * k * q * (1 + 0.05 * beat), 8.8 * k * q * (1 + 0.05 * beat), WHITE, 1 - (0.78 + 0.22 * math.min(1, beat)) * q * (1 - gone))
		light(CFrame.new(there.X, floor + 0.09, there.Z), 12 * k * q, 12 * k * q, RED, 1 - (0.20 + 0.26 * math.min(1, beat)) * q * (1 - gone))
		return gone >= 1
	end)
	local lamp = Build.light(Build.anchor(job.model, CFrame.new(there + UP * 5 * k)), rgb(255, 110, 104), 0, 17 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		lamp.Brightness = 1.1 * seg(t, CATCH, LIFT) * (1 - seg(t, SNIP, SNIP + 0.3))
		return t > SNIP + 0.35
	end)

	-- the dance: every beat a knock, light runs down the threads, on the last two he hits himself
	for i, at in T.beats do
		local from = if i % 2 == 1 then finger[2] else finger[7]
		for n = 0, if phone then 1 else 4 do -- pearls of light
			local a, b, c = finger[n * 2 + 1], hang[n * 2 + 1], joint[n * 2 + 1]
			local pearl = plane(job, "disc_glow", 0.9, 1.0)
			local born = at - 0.17 + 0.012 * n
			Runner.every(job, function(j: Job): boolean?
				local q = seg(j.t, born, born + 0.24)
				if q > 0 then
					local p = if q < 0.6 then a():Lerp(b(), q / 0.6) - UP * 1.1 * k * (q / 0.6) * (1 - q / 0.6) else b():Lerp(c(), (q - 0.6) / 0.4)
					pearl(CFrame.new(p) * CFrame.Angles(math.pi / 2, 0, 0), 0.6 * k, 0.6 * k, WARM, if q < 1 then 0.05 else 1)
				end
				return q >= 1
			end)
		end
		Runner.at(job, at, function()
			ring(job, v3(there.X, floor + 0.12, there.Z), 0, "ring_thin", 1.5 * k, (6 + i * 0.5) * k, 0.4, if i % 2 == 0 then WARM else RED, 0.8, 0.25)
			glint(job, from(), 0, 1.3 * k, 0.2)
			if i >= 5 then
				local fist = joint[if i == 5 then 1 else 6]():Lerp(find(foe, "Head").at().Position, 0.4)
				burst(job, Build.anchor(job.model, CFrame.new(fist)), 0, 1, "volt_hit", { Name = "Hit", Lifetime = NumberRange.new(0.2), Speed = NumberRange.new(0), Rotation = NumberRange.new(70 * i), Color = Build.cs(rgb(255, 226, 190)), LightEmission = 0.8, Size = Build.ns(1.0 * k, 1.9 * k), Transparency = Build.ns({ 0, 0 }, { 1, 1 }), ZOffset = 1.6 })
				burst(job, Build.anchor(job.model, CFrame.lookAt(fist, fist + UP, dir)), 0, if phone then 3 else 9, "spark_streak", sparks(k, 20, 80, 0.14, 0.4))
			end
		end)
		Screen.kick(job, at, if i >= 5 then 0.5 else 0.18, 0.14, there, 50 * k)
	end

	-- needles: a fan behind him, a short wait, then one after the other right through his coat; every one leaves a thread
	for i, pin in T.pins do
		local a = math.rad(({ 152, 30, 118, 62, 90 })[i])
		local out = dir * math.cos(a) + UP * math.sin(a) * 0.92 + side * 0.18 * (-1) ^ i
		local start = there + UP * 4.3 * k + out * 4.9 * k
		local goal = there + UP * 3.9 * k - out * 5.4 * k
		if goal.Y < floor + 0.15 then
			goal = start:Lerp(goal, (start.Y - floor - 0.15) / (start.Y - goal.Y))
		end
		local line = goal - start
		local needle, tail = streakCard(job, "thread_needle", 0.3, 0.6), streakCard(job, "thread_red", 0.55, 0.25)
		local born = NEEDLES - 0.10 + 0.045 * i
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < born then
				return false
			end
			local come = Motion.outBack(seg(t, born, born + 0.16))
			local back = smooth(seg(t, pin - 0.12, pin - 0.02)) * 0.9 * k
			local fly = seg(t, pin, pin + 0.055)
			local s = t - SNIP
			local head = start - line.Unit * (back * (1 - fly)) + line * fly * 0.96
			local fall = if s > 0 then UP * math.min(12 * s * s * k, math.max(0, head.Y - floor - 0.1)) else Vector3.zero
			local gone = seg(s, 0.12, 0.42)
			head -= fall
			local way = if s > 0 then line.Unit:Lerp(side, 0.6 * seg(s, 0, 0.4)) else line.Unit
			needle(head - way * 1.25 * k * come, head + way * 1.25 * k * come, 1.1 * k * come, Vector3.zero, 0, 1, gone, WHITE)
			local root = if fly > 0 then start else head - way * 2.6 * k * come - UP * 0.7 * k
			tail(head - way * 1.08 * k, root - fall * 0.9, 0.44 * k, (if fly > 0 then UP * 0.05 * math.sin(t * 70 + i) * (1 - seg(t, pin, pin + 0.3)) else UP * 0.35 + side * 0.25 * math.sin(t * 8 + i)) * k - fall * 0.1, 0, 1, math.max(gone, 1 - come), WHITE)
			return gone >= 1
		end)
		glint(job, start + line.Unit * 1.1 * k, born + 0.1, 1.5 * k, 0.26)
		Runner.at(job, pin + 0.03, function()
			local p = chest.at().Position
			burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + line)), 0, if phone then 3 else 8, "spark_streak", sparks(k, 30, 22, 0.15, 0.35))
			burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + line)), 0, if phone then 1 else 3, "thread_bits", bits(k, 14, 50, 1.2))
			glint(job, goal, 0.02, 1.6 * k, 0.22)
			ring(job, goal, 0.02, "ring_thin", 0.2 * k, 1.8 * k, 0.25, WARM, 0.9, 0.2)
		end)
		Screen.kick(job, pin, 0.28, 0.1, there, 50 * k)
	end

	-- the cut
	Runner.at(job, SNIP, function()
		local p = finger[3]()
		local mid = p:Lerp(now.Position, 0.45)
		burst(job, Build.anchor(job.model, CFrame.new(p + dir * 0.4 * k)), 0, 1, "thread_snip", { Name = "Snip", Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Rotation = NumberRange.new(12), Color = Build.cs(WHITE), LightEmission = 0.6, Size = Build.ns({ 0, 1.6 * k }, { 0.3, 2.6 * k }, { 1, 2.9 * k }), Transparency = Build.ns({ 0, 0 }, { 0.4, 0.1 }, { 1, 1 }), ZOffset = 1.8 })
		burst(job, Build.anchor(job.model, CFrame.new(mid)), 0.02, 1, "thread_snip", { Name = "Snip", Lifetime = NumberRange.new(0.26), Speed = NumberRange.new(0), Rotation = NumberRange.new(-20), Color = Build.cs(WHITE), LightEmission = 0.6, Size = Build.ns({ 0, 2.6 * k }, { 0.3, 4.4 * k }, { 1, 4.8 * k }), Transparency = Build.ns({ 0, 0 }, { 0.4, 0.15 }, { 1, 1 }), ZOffset = 1.4 })
		for i = 1, 10 do
			local q = (if i % 2 == 0 then finger[i]():Lerp(hang[i](), 0.45) else hang[i]():Lerp(joint[i](), 0.35))
			burst(job, Build.anchor(job.model, CFrame.lookAt(q, q + UP + side * rng:NextNumber(-1, 1))), 0, if phone then 2 else 6, "thread_bits", bits(k, 9, 90, 1.5))
			burst(job, Build.anchor(job.model, CFrame.lookAt(q, q + UP, dir)), 0, if phone then 1 else 4, "spark_streak", sparks(k, 18, 100, 0.12, 0.35))
		end
		-- the cross belongs to nobody any more
		for i, one in bars do
			local at = one.part.CFrame
			local out = (at.Position - now.Position)
			fling(job, SNIP, one.part, at.Position, (out.Unit * (if one.ball then 5 else 2.4) + UP * (if one.ball then 7 else 2.5) + side * rng:NextNumber(-2.5, 2.5) - dir * 1.5) * k, floor + math.min(one.size.Y, one.size.Z) * 0.5, if one.ball then v3(4, 2, 3) else v3(0.5 * (-1) ^ i, 1.3, 0.35), 1.75)
			one.part.Color = if one.ball then GOLD else WOOD
		end
	end)
	Screen.kick(job, SNIP, 0.4, 0.15, here, 60 * k)

	-- he comes down in a heap
	for i, at in { 4.44, HEAP, 4.86 } do
		Runner.at(job, at, function()
			local p = v3(chest.at().Position.X, floor + 0.12, chest.at().Position.Z)
			ring(job, p, 0, "ring_wind", 1 * k, (12 - 3 * i) * k, 0.6, rgb(232, 206, 176), 0.1, 0.4)
			for n = 1, if phone then 2 else 7 - i do
				local a = 6.283 * n / (7 - i) + i
				cloud(job, p + (dir * math.cos(a) + side * math.sin(a)) * 0.9 * k, 0, 1, rng:NextNumber(0.9, 1.5) * k, 1.0, (dir * math.cos(a) + side * math.sin(a)) * rng:NextNumber(5, 9) * k + UP * 1.5 * k, { Color = Build.cs(rgb(214, 186, 156)), Transparency = Build.ns({ 0, 0.45 }, { 1, 1 }) })
			end
		end)
	end
	Screen.kick(job, 4.44, 0.8, 0.25, there, 60 * k)
	for i = 0, if phone then 2 else 7 do -- the last ends of thread float down over the stage
		local air = Build.anchor(job.model, CFrame.new(there - dir * 2.5 * k + UP * 7 * k))
		air.Size = v3(11, 3, 5) * k
		local fall = bits(k, 3, 60, 2.1)
		fall.Acceleration = v3(0, -4 * k, 0)
		burst(job, air, SNIP + 0.05 + 0.07 * i, if phone then 3 else 5, "thread_bits", fall)
	end
	Sounds.at(job, 0, "thread_dance", Build.anchor(job.model, CFrame.new(there + UP * 4 * k)), 1, 150 * k)
end

return Puppet
