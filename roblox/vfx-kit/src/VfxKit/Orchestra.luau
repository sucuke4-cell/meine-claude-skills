--!strict
-- Orchestra: he conducts, and every point of his beat is a blow (movement: StageMoves.luau `music`, pictures: tools/orchestra_textures.py).
--   an orchestra of light sits down behind the two. Beat 1: the strings whip five lines. Beat 2: the horns blow the target back. Beat 3: a mallet drives the floor up under it.
--   Beat 4: harp strings catch it in the air. Then everybody plays, louder and louder, two giant cymbals open, a breath of silence, and they close. He cuts the sound off with his fist: all gone.
--   The target falls, a very small triangle says "ting", and he bows.
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Orchestra.REACH in front). ctx.character / ctx.targetCharacter = both people.
-- What the game does itself: play both movements, hold the target, damage at every TIMES.beats and most of it at TIMES.clash.
-- A phone gets four musicians, three lines and fewer sparks.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local Shapes = require(script.Parent.Shapes)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID = Enum.ParticleFlipbookLayout.Grid4x4
local ONCE = Enum.ParticleFlipbookMode.OneShot
local seg, smooth, plane = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane
local burst, limbs, ring, star, streak = Marvels.tools.burst, Marvels.tools.limbs, Marvels.tools.ring, Marvels.tools.star, Marvels.tools.streak
local turn, upright = Shapes.turn, Shapes.up

local Orchestra = {}
Orchestra.LIFE = 6.2
Orchestra.REACH = 10.4
-- moments for the game: the four beats, everybody plays, the cymbals close, the sound is cut off, the target lies on the floor, the triangle
Orchestra.TIMES = { beats = { 0.72, 1.16, 1.60, 2.04 }, hold = 2.46, clash = 3.62, cut = 4.32, down = 4.70, ting = 5.34 }
local GOLD, BRONZE, IVORY = rgb(244, 186, 66), rgb(198, 132, 44), rgb(255, 240, 208)
local AMBER, ROSE, VIOLET, SKY = rgb(255, 184, 72), rgb(255, 112, 150), rgb(176, 122, 255), rgb(98, 190, 255)
local COLORS = { AMBER, ROSE, VIOLET, SKY }

-- who sits where: what they play, angle round the middle, how far, how high, the beat on which they come in
local SEATS = {
	{ kind = "violin", a = -46, r = 6.6, up = 0.9, beat = 1 },
	{ kind = "violin", a = -25, r = 6.6, up = 0.9, beat = 1 },
	{ kind = "horn", a = -33, r = 8.8, up = 3.3, beat = 2 },
	{ kind = "horn", a = 14, r = 8.8, up = 3.3, beat = 2 },
	{ kind = "drum", a = -10, r = 9.6, up = 4.5, beat = 3 },
	{ kind = "harp", a = -3, r = 6.6, up = 0.7, beat = 4 },
}

local function between(a: Vector3, b: Vector3): CFrame -- a piece whose long side is Y, laid from a to b
	local y = (b - a).Unit
	local x = y:Cross(if math.abs(y.Z) > 0.9 then UP else Vector3.zAxis).Unit
	return CFrame.fromMatrix((a + b) / 2, x, y, x:Cross(y))
end

function Orchestra.build(job: Job, ctx: any)
	local k: number = ctx.scale or 1
	local rng = Random.new(ctx.seed or 5)
	local phone = not Quality.allows(2)
	local base: CFrame = ctx.cf or CFrame.identity
	local here = base.Position
	local dir = v3(base.LookVector.X, 0, base.LookVector.Z)
	dir = if dir.Magnitude > 0.05 then dir.Unit else -Vector3.zAxis
	local there: Vector3 = ctx.target or here + dir * Orchestra.REACH * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		dir = flat.Unit
	end
	local side = dir:Cross(UP)
	local floor = here.Y
	there = v3(there.X, floor, there.Z)
	local slip = (there - v3(here.X, floor, here.Z)).Magnitude - Orchestra.REACH * k
	local function at(x: number, y: number, z: number): Vector3 -- from the feet of the user: ahead, up, to the right
		return v3(here.X, floor, here.Z) + dir * (x * k + slip * math.clamp((x - 2) / 8.4, 0, 1)) + UP * (y * k) + side * (z * k)
	end
	local T = Orchestra.TIMES
	local HOLD, CLASH, CUT, DOWN, TING = T.hold, T.clash, T.cut, T.down, T.ting
	local function n(count: number): number
		return if phone then math.ceil(count * 0.5) else count
	end
	local camera = workspace.CurrentCamera
	local s = if camera and side:Dot(camera.CFrame.Position - at(5.2, 0, 0)) < 0 then -1 else 1 -- the musicians sit on the side away from the viewer
	local function eye(p: Vector3): Vector3
		local c = workspace.CurrentCamera
		local d = if c then c.CFrame.Position - p else side
		return if d.Magnitude > 0.1 then d.Unit else side
	end
	local function face(p: Vector3, roll: number?): CFrame -- a picture of `plane` that looks at the viewer
		local e = eye(p)
		local x = UP:Cross(e).Unit
		return CFrame.fromMatrix(p, x, e, -e:Cross(x)) * CFrame.Angles(0, roll or 0, 0)
	end
	Sounds.at(job, 0, "last_note", Build.anchor(job.model, CFrame.new(at(5.2, 2, 0))), 1, 160)
	local me = limbs(ctx.character, CFrame.lookAt(here, here + dir), k)
	local foe = limbs(ctx.targetCharacter, CFrame.lookAt(there, there - dir), k)
	local function find(list: any, names: { string }): any
		for _, limb in list do
			if table.find(names, limb.name) then
				return limb
			end
		end
		return list[1]
	end
	local fist = find(me, { "RightHand", "Right Arm" })
	local chest, crown = find(foe, { "UpperTorso", "Torso" }), find(foe, { "Head" })
	local function body(): Vector3
		return chest.at().Position
	end

	-- ---- the baton: ivory, cork grip, a spark at its tip
	local baton = Shapes.rig(job.model, "Baton")
	baton.add("Cylinder", CFrame.new(0.62, 0, 0), v3(1.5, 0.075, 0.075), IVORY, { Neon = true })
	baton.add("Ball", CFrame.new(-0.16, 0, 0), v3(0.24, 0.24, 0.24), GOLD)
	local tipHome = Build.anchor(job.model, CFrame.new(here))
	local spark = Build.emitter(tipHome, { Name = "Tip", TextureName = "glint_star4", Lifetime = NumberRange.new(0.12), Speed = NumberRange.new(0), LockedToPart = true, Rotation = NumberRange.new(0, 30), Color = Build.cs(rgb(255, 236, 180)), Size = Build.ns({ 0, 0.7 * k }, { 1, 0.4 * k }), Transparency = Build.ns(0), ZOffset = 1 })
	local dust = Build.emitter(tipHome, { Name = "GoldDust", TextureName = "glint_star4", Lifetime = NumberRange.new(0.35, 0.7), Speed = NumberRange.new(0.4 * k, 2 * k), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -3 * k, 0), Color = Build.cs(AMBER), Size = Build.ns({ 0, 0.22 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	local function pointer(): (Vector3, Vector3)
		local h = fist.at()
		local grip = h.Position - h.UpVector * 0.2 * k
		local d = (-h.UpVector * 0.55 + UP * 0.55 + dir * 0.35)
		return grip, d.Unit
	end
	local tips: { { t: number, p: Vector3 } } = {}
	local swing = { streak(job, tipHome, "soft_band", 0.9, 5), streak(job, tipHome, "soft_band", 1, 5) }
	local nextTip = 0
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local grip, d = pointer()
		local show = smooth(seg(t, 0, 0.12)) * (1 - smooth(seg(t, 5.8, 6.0)))
		if show < 0.03 then
			baton.hide()
		else
			local z = d:Cross(UP).Unit
			baton.set(CFrame.fromMatrix(grip, d, z:Cross(d), z), 1.15 * k * show)
		end
		local tip = grip + d * 1.58 * k * show
		tipHome.CFrame = CFrame.new(tip)
		table.insert(tips, 1, { t = t, p = tip })
		while #tips > 24 or (#tips > 2 and tips[#tips].t < t - 0.16) do
			table.remove(tips)
		end
		if t >= nextTip and show > 0.5 then
			nextTip = t + 0.07
			spark:Emit(1)
			if t < CUT then
				dust:Emit(if phone then 1 else 2)
			end
		end
		local on = if t > 0.45 and t < CUT + 0.1 then 0.1 else 1
		local last = #tips
		local function way(u: number): Vector3
			local x = 1 + math.clamp(u, 0, 1) * (last - 1)
			local i = math.clamp(math.floor(x), 1, math.max(1, last - 1))
			local a, b = tips[i], tips[math.min(last, i + 1)]
			return a.p:Lerp(b.p, x - i)
		end
		swing[1](way, 0.55 * k, AMBER, if on < 1 then 0.45 else 1)
		swing[2](way, 0.16 * k, IVORY, on)
		return t > 6.1
	end)

	-- ---- the orchestra of light. local axes of a seat: -Z looks to the two people, Y up, hips at 2.0
	local MID = at(5.4, 0, 0)
	local heart = Vector3.zero -- where the target is, for horns and lines
	local mouths: { [number]: () -> Vector3 } = {}
	for i, seat in SEATS do
		if phone and (i == 2 or i == 4) then
			continue
		end
		local a = math.rad(seat.a)
		local far = seat.r * k
		local place = MID + (dir * math.sin(a) * far * 1.12 - side * s * math.cos(a) * far) + UP * seat.up * k
		local to = MID + UP * place.Y - UP * MID.Y
		local seatAt = CFrame.lookAt(place, to + dir * math.sin(a) * 2 * k)
		if seat.kind == "harp" then -- a harp is read from its side
			seatAt *= CFrame.Angles(0, math.rad(62) * s, 0)
		end
		local when = T.beats[seat.beat]
		local start = when - 0.34
		local rig = Shapes.rig(job.model, "Musician")
		local BLUE, NIGHT, ICE = rgb(58, 132, 226), rgb(34, 62, 156), rgb(120, 206, 255)
		local hair = ({ rgb(40, 74, 176), rgb(64, 158, 236), rgb(30, 54, 142) })[i % 3 + 1]
		rig.add("Block", CFrame.new(0, 2.95, 0), v3(1.75, 1.75, 0.95), BLUE)
		rig.add("Block", CFrame.new(0, 1.55, 0.05), v3(1.85, 1.3, 1.05), NIGHT)
		rig.add("Block", CFrame.new(0, 2.95, -0.49), v3(0.62, 1.5, 0.05), ICE, { Neon = true })
		rig.add("Block", CFrame.new(0, 3.62, -0.54), v3(0.5, 0.2, 0.08), GOLD)
		local head = rig.add("Block", CFrame.new(0, 4.45, 0), v3(1.1, 1.1, 1.1), ICE)
		local cap = rig.add("Block", CFrame.new(0, 4.95, 0.1), v3(1.26, 0.44, 1.26), hair)
		local back = rig.add("Block", CFrame.new(0, 4.4, 0.52), v3(1.26, 1.1, 0.3), hair)
		local eyes = { rig.add("Block", CFrame.new(-0.25, 4.4, -0.56), v3(0.22, 0.05, 0.04), NIGHT), rig.add("Block", CFrame.new(0.25, 4.4, -0.56), v3(0.22, 0.05, 0.04), NIGHT) } -- eyes shut: they listen
		local arm: { [number]: { up: Shapes.Piece, low: Shapes.Piece, cuff: Shapes.Piece } } = {}
		for _, q in { -1, 1 } do
			arm[q] = { up = rig.add("Block", CFrame.identity, v3(0.56, 1.15, 0.56), BLUE), low = rig.add("Block", CFrame.identity, v3(0.48, 1.1, 0.48), ICE), cuff = rig.add("Block", CFrame.identity, v3(0.54, 0.14, 0.54), GOLD) }
		end
		local function reach(q: number, goal: Vector3) -- two joints: shoulder, elbow, hand
			local from = v3(1.08 * q, 3.55, 0)
			local way = goal - from
			local long = math.min(way.Magnitude, 2.1)
			local axis = way.Unit
			local hand = from + axis * long
			local pole = v3(0.8 * q, -1, 0.1)
			pole = (pole - axis * pole:Dot(axis)).Unit
			local elbow = from + axis * long / 2 + pole * math.sqrt(math.max(0.01, 1.08 * 1.08 - long * long / 4))
			arm[q].up.at, arm[q].low.at = between(from, elbow), between(elbow, hand)
			arm[q].cuff.at = between(elbow, hand) * CFrame.new(0, 0.42, 0)
		end
		local tool: any = {}
		local picture: any = false
		if seat.kind == "violin" then
			picture = plane(job, "orch_violin", 0.25, 0.1)
			tool.wood = rig.add("Block", CFrame.identity, v3(0.72, 1.35, 0.2), rgb(122, 58, 20))
			tool.bow = rig.add("Cylinder", CFrame.identity, v3(2.5, 0.06, 0.06), IVORY, { Neon = true })
		elseif seat.kind == "horn" then
			tool.pipe = rig.add("Cylinder", CFrame.identity, v3(1.9, 0.14, 0.14), GOLD, { Metal = true })
			for w = 1, 4 do
				tool["b" .. w] = rig.add("Cylinder", CFrame.identity, v3(0.12, ({ 0.28, 0.44, 0.68, 0.98 })[w], ({ 0.28, 0.44, 0.68, 0.98 })[w]), GOLD, { Metal = true })
			end
			tool.dark = rig.add("Cylinder", CFrame.identity, v3(0.03, 0.8, 0.8), rgb(120, 70, 18))
			tool.low = rig.add("Cylinder", CFrame.identity, v3(1.1, 0.12, 0.12), GOLD, { Metal = true })
			for w = 1, 3 do
				tool["v" .. w] = rig.add("Cylinder", CFrame.identity, v3(0.56, 0.16, 0.16), rgb(255, 224, 138), { Metal = true })
			end
		elseif seat.kind == "drum" then
			for _, q in { -1, 1 } do
				rig.add("Ball", CFrame.new(1.05 * q, 1.35, -1.75), v3(1.85, 1.85, 1.85), rgb(214, 124, 50), { Metal = true })
				rig.add("Cylinder", CFrame.new(1.05 * q, 1.72, -1.75) * upright, v3(0.62, 1.95, 1.95), rgb(214, 124, 50), { Metal = true })
				rig.add("Cylinder", CFrame.new(1.05 * q, 2.02, -1.75) * upright, v3(0.12, 2.06, 2.06), GOLD)
				tool["skin" .. q] = rig.add("Cylinder", CFrame.new(1.05 * q, 2.08, -1.75) * upright, v3(0.06, 1.86, 1.86), rgb(255, 246, 226))
				tool["stick" .. q] = rig.add("Cylinder", CFrame.identity, v3(1.3, 0.09, 0.09), IVORY)
				tool["ball" .. q] = rig.add("Ball", CFrame.identity, v3(0.36, 0.36, 0.36), WHITE)
			end
		else
			rig.add("Cylinder", CFrame.new(-0.2, 2.6, -2.2) * upright, v3(4.6, 0.26, 0.26), GOLD, { Metal = true })
			rig.add("Ball", CFrame.new(-0.2, 5.0, -2.2), v3(0.5, 0.5, 0.5), GOLD, { Metal = true })
			rig.add("Block", CFrame.new(-0.2, 0.35, -1.45), v3(0.9, 0.3, 2.0), rgb(176, 112, 36))
			rig.add("Block", CFrame.new(-0.2, 2.15, -0.95) * turn(-22, 0, 0), v3(0.5, 3.9, 0.36), rgb(206, 122, 46))
			for w = 0, 5 do -- the bent neck
				local u = w / 5
				local z = -2.2 + 2.05 * u
				rig.add("Block", CFrame.new(-0.2, 4.85 - 0.75 * math.sin(u * math.pi * 0.9) + 0.1 * u, z) * turn(-34 * math.cos(u * math.pi * 0.95), 0, 0), v3(0.24, 0.24, 0.56), GOLD)
			end
			for w = 1, if phone then 5 else 8 do
				local u = w / (if phone then 6 else 9)
				local z = -2.1 + 1.7 * u
				local low, high = 0.6 + 2.3 * math.max(0, u - 0.25), 4.8 - 0.75 * math.sin(u * math.pi * 0.9)
				tool["s" .. w] = rig.add("Cylinder", CFrame.new(-0.2, (low + high) / 2, z) * upright, v3(high - low, 0.045, 0.045), rgb(255, 238, 190), { Neon = true })
			end
		end
		local light = Build.emitter(Build.anchor(job.model, seatAt * CFrame.new(0, 2.6 * k, 0.8 * k)), { Name = "Aura", TextureName = "glow_soft", Lifetime = NumberRange.new(0.5), Speed = NumberRange.new(0), Color = Build.cs(SKY), LightEmission = 1, Size = Build.ns(6.4 * k), Transparency = Build.ns({ 0, 1 }, { 0.5, 0.72 }, { 1, 1 }), ZOffset = -1 })
		local cloud = Build.emitter(Build.anchor(job.model, seatAt * CFrame.new(0, 0.7 * k, -0.2 * k)), { Name = "Cloud", TextureName = "smoke_puff", Lifetime = NumberRange.new(0.8, 1.2), Speed = NumberRange.new(0.3 * k, 1 * k), SpreadAngle = Vector2.new(70, 20), EmissionDirection = Enum.NormalId.Bottom, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-30, 30), Color = Build.cs(rgb(150, 216, 255)), LightEmission = 0.4, Size = Build.ns(0.7 * k, 1.5 * k), Transparency = Build.ns({ 0, 1 }, { 0.25, 0.55 }, { 1, 1 }) })
		local sparks = Build.anchor(job.model, seatAt * CFrame.new(0, 3 * k, 0))
		for w, c in { ICE, AMBER } do
			burst(job, sparks, start, n(9), "glint_star4", { Name = "Arrive", Lifetime = NumberRange.new(0.3, 0.6), Speed = NumberRange.new(3 * k, 9 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Color = Build.cs(c), Size = Build.ns({ 0, 0.34 * k }, { 1, 0 }), Transparency = Build.ns(0) })
			burst(job, sparks, CUT + 0.02 * w, n(20), "glint_star4", { Name = "Leave", Lifetime = NumberRange.new(0.5, 1.1), Speed = NumberRange.new(2 * k, 8 * k), SpreadAngle = Vector2.new(180, 180), Drag = 2.5, Acceleration = Vector3.new(0, 3 * k, 0), Color = Build.cs(c), Size = Build.ns({ 0, 0.42 * k }, { 1, 0 }), Transparency = Build.ns(0) })
		end
		burst(job, sparks, CUT, n(12), "smoke_puff", { Name = "Fade", Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(1 * k, 5 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(96, 176, 255)), LightEmission = 0.4, Size = Build.ns(1.2 * k, 2.2 * k), Transparency = Build.ns({ 0, 0.35 }, { 1, 1 }) })
		mouths[i] = function(): Vector3
			return (seatAt * CFrame.new(v3(0, 4.3, -2.6) * k)).Position
		end
		local nextGlow, nextCloud = start, start
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < start then
				return false
			elseif t > CUT + 0.10 then
				rig.hide()
				if seat.kind == "violin" then
					picture(CFrame.identity, 0, 0, WHITE, 1)
				end
				return true
			end
			local u = seg(t, start, start + 0.24)
			local size = (0.3 + 0.7 * Motion.outBack(u)) * (1 - 0.9 * smooth(seg(t, CUT, CUT + 0.10)))
			-- loud = how hard they play: their own beat, then everybody, louder and louder
			local own = if t < when then -smooth(seg(t, when - 0.22, when - 0.05)) else math.exp(-(t - when) * 5)
			local all = smooth(seg(t, HOLD - 0.1, CLASH - 0.35))
			local quiet = t > CLASH - 0.10 and t < CLASH -- a breath before the blow
			local fast = if quiet or t > CLASH then 0 elseif t > HOLD - 0.1 then 1 else 0
			local shake = fast * math.sin(t * (30 + 26 * all) + i)
			local sway = 0.10 * math.sin(t * 5 + i) * (1 - fast) + 0.05 * shake
			local lift = if t >= CLASH then 0.35 * math.exp(-(t - CLASH) * 2) else 0
			local F = seatAt * CFrame.new(0, (0.10 * math.sin(t * 2.6 + i * 2) + lift) * k, 0) * CFrame.Angles(-0.10 * math.max(0, own) - 0.10 * all * (0.5 + 0.5 * math.sin(t * 9)) + 0.12 * lift, sway * 0.6, sway * 0.4)
			local nod = CFrame.new(0, 3.9, 0) * CFrame.Angles(-0.16 * math.max(0, own) - 0.06 * shake + 0.5 * lift, 0, if seat.kind == "violin" then 0.22 else 0) * CFrame.new(0, -3.9, 0)
			head.at, cap.at, back.at = nod * CFrame.new(0, 4.45, 0), nod * CFrame.new(0, 4.95, 0.1), nod * CFrame.new(0, 4.4, 0.52)
			eyes[1].at, eyes[2].at = nod * CFrame.new(-0.25, 4.4, -0.56), nod * CFrame.new(0.25, 4.4, -0.56)
			if seat.kind == "violin" then
				local low, high = v3(-0.42, 3.72, -0.42), v3(-1.15, 3.95, -2.15) -- chin, scroll
				local along = (high - low).Unit
				local out = (v3(0.35, 0.75, -0.55) - along * v3(0.35, 0.75, -0.55):Dot(along)).Unit -- the front of the violin
				local mid = low + along * 0.95
				tool.wood.at = CFrame.fromMatrix(low + along * 0.66 - out * 0.10, along:Cross(out), along)
				local string = low + along * 0.78 + out * 0.2
				local stroke = (if t < HOLD - 0.1 then 0.75 * own else 0.62 * shake) + lift
				local bowed = (out:Cross(along) + v3(0, -0.12, 0)).Unit
				tool.bow.at = CFrame.fromMatrix(string + bowed * stroke, bowed, out, bowed:Cross(out))
				reach(-1, high - along * 0.45 - out * 0.12)
				reach(1, string + bowed * (stroke + 1.2 * (if bowed.X > 0 then 1 else -1)))
				local M = F * CFrame.new(mid * size * k)
				picture(CFrame.fromMatrix(M.Position, (F:VectorToWorldSpace(along:Cross(out))), (F:VectorToWorldSpace(out)), (F:VectorToWorldSpace(-along))), 1.35 * size * k, 2.7 * size * k, WHITE, 0)
			elseif seat.kind == "horn" then
				local lip = v3(0, 4.12, -0.62)
				local along = (v3(0, 0.16 + 0.10 * math.max(0, own) + 0.18 * all + 0.3 * lift, -1)).Unit
				local up = v3(1, 0, 0):Cross(along).Unit
				if up.Y < 0 then
					up = -up
				end
				local function p(x: number, y: number): Vector3
					return lip + along * x + up * y
				end
				local lying = CFrame.fromMatrix(Vector3.zero, along, up, along:Cross(up))
				tool.pipe.at = CFrame.new(p(0.95, 0)) * lying
				for w = 1, 4 do
					tool["b" .. w].at = CFrame.new(p(({ 1.80, 1.92, 2.04, 2.16 })[w], 0)) * lying
				end
				tool.dark.at = CFrame.new(p(2.225, 0)) * lying
				tool.low.at = CFrame.new(p(0.95, -0.42)) * lying
				for w = 1, 3 do
					tool["v" .. w].at = CFrame.new(p(0.65 + 0.24 * w, -0.16 - 0.05 * fast * math.max(0, math.sin(t * 24 + w * 2)))) * lying * upright
				end
				reach(1, p(0.92, -0.05) + v3(0.16, 0, 0))
				reach(-1, p(0.70, -0.40) - v3(0.16, 0, 0))
				mouths[i] = function(): Vector3
					return (F * CFrame.new(p(2.3, 0) * k)).Position
				end
			elseif seat.kind == "drum" then
				for _, q in { -1, 1 } do
					local up = if t < when then -own * 1.5 elseif t < HOLD - 0.1 then 0.5 * (1 - own) else (if quiet then 1.7 else (0.5 + 0.5 * q * math.sin(t * (30 + 20 * all))) * (0.3 + 0.7 * all))
					if t >= CLASH then
						up = 1.6 * smooth(seg(t, CLASH, CLASH + 0.3))
					end
					local hand = v3(0.95 * q, 2.75 + 0.75 * up, -1.0)
					local tip = v3(1.0 * q, 2.16 + 1.6 * up, -1.95 + 0.4 * up)
					reach(q, hand)
					tool["stick" .. q].at = between(hand, tip) * upright
					tool["ball" .. q].at = CFrame.new(tip)
				end
			else
				for _, q in { -1, 1 } do
					local pluck = if t < when then -own else 0.3 * math.sin(t * (if fast > 0 then 17 else 4) + q)
					reach(q, v3(-0.2 + 0.3 * q, 3.2 + 0.5 * q * math.sin(t * 3 + i) + 0.4 * lift, -1.45 + 0.35 * pluck))
				end
				for w = 1, 8 do
					local str = tool["s" .. w]
					if str then
						str.at = CFrame.new(-0.2 + 0.03 * math.sin(t * 90 + w * 2) * (math.max(0, own) + fast), str.at.Y, str.at.Z) * upright
					end
				end
			end
			rig.set(F, size * k, nil, 0)
			if t >= nextGlow and t < CUT - 0.3 then
				nextGlow = t + 0.2
				light:Emit(1)
			end
			if t >= nextCloud and t < CUT - 0.1 then
				nextCloud = t + (if phone then 0.2 else 0.1)
				cloud:Emit(1)
			end
			return false
		end)
	end

	-- ---- lines of music: a bundle that runs along a way (head and tail in 0..1), the notes hang on it
	local LINES = if phone then 3 else 5
	local lineHome = Build.anchor(job.model, CFrame.new(at(5, 3, 0)))
	local function staff(gap: number): ((number) -> (Vector3, Vector3), number, number, number, Color3, number) -> ()
		local lines, cores = {}, {}
		for i = 1, LINES do
			lines[i] = streak(job, lineHome, "soft_band", 0.8, if phone then 5 else 8)
			cores[i] = streak(job, lineHome, "soft_band", 1, if phone then 5 else 8)
		end
		return function(way: (number) -> (Vector3, Vector3), head: number, tail: number, thick: number, color: Color3, clear: number)
			for i = 1, LINES do
				local off = (i - (LINES + 1) / 2) * gap * (if phone then 1.7 else 1)
				local function p(u: number): Vector3
					local q, up = way(head + (tail - head) * math.clamp(u, 0, 1))
					return q + up * off * k
				end
				lines[i](p, 0.34 * thick * k, color, if clear < 1 then 0.45 + 0.55 * clear else 1)
				cores[i](p, 0.17 * thick * k, IVORY, clear)
			end
		end
	end
	-- a note as a real thing: head, stem, flag
	local function note(kind: number, color: Color3): Shapes.Rig
		local r = Shapes.rig(job.model, "Note")
		for q = 0, if kind == 2 then 1 else 0 do
			local x = if kind == 2 then -0.45 + q else 0
			r.add("Ball", CFrame.new(x, 0, 0) * turn(0, 0, 24), v3(0.72, 0.5, 0.42), color)
			r.add("Block", CFrame.new(x + 0.29, 0.75, 0), v3(0.10, 1.5, 0.10), color)
		end
		if kind == 2 then
			r.add("Block", CFrame.new(0.34, 1.42, 0), v3(1.10, 0.22, 0.14), color)
			r.add("Block", CFrame.new(0.34, 1.10, 0), v3(1.02, 0.12, 0.14), color)
		else
			r.add("Block", CFrame.new(0.44, 1.30, 0) * turn(0, 0, -46), v3(0.46, 0.20, 0.12), color)
			r.add("Block", CFrame.new(0.60, 1.00, 0) * turn(0, 0, -78), v3(0.36, 0.12, 0.10), color)
		end
		return r
	end
	local function hit(when: number, color: Color3, big: number) -- sparks on the target itself
		Runner.at(job, when, function()
			local p = body()
			heart = p
			local h = Build.anchor(job.model, CFrame.new(p + eye(p) * 0.9 * k))
			star(job, p + eye(p) * -0.8 * k, 0, 4.6 * big * k, color:Lerp(WHITE, 0.45), rng:NextNumber(0, 90))
			burst(job, h, 0, n(16), "spark_streak", { Name = "Hit", Lifetime = NumberRange.new(0.2, 0.4), Speed = NumberRange.new(10 * k, 28 * big * k), SpreadAngle = Vector2.new(180, 180), Drag = 5, Orientation = Enum.ParticleOrientation.VelocityParallel, Color = Build.cs(color), Size = Build.ns(0.6 * k, 0.2 * k), Transparency = Build.ns(0, 1), ZOffset = 1 })
			burst(job, h, 0, n(7), "toy_note_a", { Name = "Notes", Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(5 * k, 13 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Rotation = NumberRange.new(-30, 30), RotSpeed = NumberRange.new(-90, 90), Color = Build.cs(color), LightEmission = 0, Brightness = 1.4, Size = Build.ns({ 0, 0.2 * k }, { 0.15, 0.62 * k }, { 0.7, 0.5 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1.4 })
			burst(job, h, 0, 1, "ring_thin", { Name = "Ping", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Color = Build.cs(color), Size = Build.ns({ 0, 0.5 * k }, { 0.4, 2.6 * big * k }, { 1, 3.2 * big * k }), Transparency = Build.ns({ 0, 0.1 }, { 1, 1 }), ZOffset = -1 })
		end)
		Screen.kick(job, when, 0.55 * big, 0.2, there, 60)
	end
	local BEATS = T.beats
	hit(BEATS[1], AMBER, 1)
	hit(BEATS[2], ROSE, 1.1)
	hit(BEATS[3], VIOLET, 1.25)
	hit(BEATS[4], SKY, 0.9)

	-- beat 1: five lines crack like a whip from the baton to the chest
	local whip = staff(0.30)
	local flying = { note(1, AMBER), note(2, rgb(255, 128, 84)), note(1, ROSE) }
	local from1 = Vector3.zero
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local t0, t1 = BEATS[1] - 0.16, BEATS[1]
		if t < t0 then
			from1 = tipHome.CFrame.Position
			return false
		end
		if t < t1 + 0.02 then
			from1 = from1:Lerp(tipHome.CFrame.Position, 0.5)
		end
		local to = if t < t1 then body() else heart
		local function way(u: number): (Vector3, Vector3)
			local p = from1:Lerp(to, u)
			local bow = math.sin(u * math.pi)
			local curl = math.sin(u * 11 - t * 24) * 0.55 * bow * (1 - seg(t, t1, t1 + 0.3))
			return p + UP * (2.3 * bow * (1 - 0.6 * seg(t, t0, t1)) + curl) * k + side * s * 0.6 * bow * k, (UP * (1 - 0.75 * u) + side * s * 0.35 * u).Unit * (1 - 0.7 * u * seg(t, t0, t1))
		end
		local head, tail = Motion.inCubic(seg(t, t0, t1)), smooth(seg(t, t1 - 0.02, t1 + 0.34))
		whip(way, head, tail, 1.3, AMBER, if t > t1 + 0.34 then 1 else 0.05)
		for i, r in flying do
			local u = math.clamp(head - 0.15 * i, 0, 1)
			if u > 0.02 and t < t1 + 0.05 * i then
				local p, up = way(u)
				r.set(CFrame.lookAt(p + up * (0.3 * (i - 2)) * k, p + up * (0.3 * (i - 2)) * k - eye(p)) * CFrame.Angles(0, 0, -0.3), 0.8 * k * seg(u, 0, 0.2))
			else
				r.hide()
			end
		end
		return t > t1 + 0.36
	end)

	-- beat 2: the horns: cones of sound run from the bells to the target
	for i, seat in SEATS do
		if seat.kind ~= "horn" or not mouths[i] then
			continue
		end
		local fans = { plane(job, "orch_fan", 1, 0.5), plane(job, "orch_fan", 1, 0.6) }
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			local when = BEATS[2]
			local loud = if t >= when - 0.1 and t < when + 0.32 then 1 elseif t > HOLD and t < CLASH - 0.12 then 2 else 0
			if loud == 0 then
				for _, f in fans do
					f(CFrame.identity, 0, 0, WHITE, 1)
				end
				return t > CLASH
			end
			local p = mouths[i]()
			local to = body()
			local x = (to - p).Unit
			local e = eye(p)
			local up = e:Cross(x).Unit
			local out = x:Cross(up).Unit
			if out:Dot(e) < 0 then
				out, up = -out, -up
			end
			local reachOut = (to - p).Magnitude
			for q, f in fans do
				local u = if loud == 1 then seg(t, when - 0.1 + 0.05 * (q - 1), when + 0.12 + 0.05 * (q - 1)) else (t * 2.6 + q * 0.5) % 1
				local long = reachOut * (0.35 + 0.65 * u) * (if loud == 1 then 1.05 else 0.8)
				local fade = if loud == 1 then 0.08 + 0.92 * smooth(seg(t, when + 0.06, when + 0.32)) else 0.62 + 0.38 * math.abs(2 * u - 1)
				f(CFrame.fromMatrix(p + x * long / 2, x, out, x:Cross(out)), long, long * (if loud == 1 then 1.0 else 0.6), if q == 1 then rgb(255, 206, 120) else ROSE, fade)
			end
			return false
		end)
	end
	Runner.at(job, BEATS[2], function() -- rings that push it back
		for i = 0, 2 do
			burst(job, Build.anchor(job.model, CFrame.new(heart + dir * (0.4 + 0.9 * i) * k)), 0.04 * i, 1, "ring_thin", { Name = "Push", Lifetime = NumberRange.new(0.28), Speed = NumberRange.new(5 * k), EmissionDirection = Enum.NormalId.Front, Color = Build.cs(ROSE:Lerp(IVORY, 0.3 * i)), Size = Build.ns(1.2 * k, (2.6 + 0.5 * i) * k), Transparency = Build.ns(0.1, 1), ZOffset = -0.5 })
		end
	end)

	-- beat 3: a mallet as large as a man drives the floor up
	local mallet = Shapes.rig(job.model, "Mallet")
	mallet.add("Cylinder", CFrame.new(2.6, 0, 0), v3(5.0, 0.30, 0.30), IVORY)
	mallet.add("Cylinder", CFrame.new(5.0, 0, 0), v3(0.5, 0.44, 0.44), GOLD)
	mallet.add("Cylinder", CFrame.new(0.72, 0, 0), v3(0.24, 0.72, 0.72), GOLD)
	mallet.add("Ball", CFrame.identity, v3(1.9, 1.9, 1.9), rgb(250, 236, 214))
	mallet.add("Cylinder", CFrame.identity, v3(0.46, 1.98, 1.98), rgb(206, 72, 92))
	local BLOW = at(11.0, 0.95, 1.5 * s)
	local skin = plane(job, "orch_hall", 1, 0.5)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local when = BEATS[3]
		if t < when - 0.36 then
			return false
		elseif t > when + 0.7 then
			mallet.hide()
			skin(CFrame.identity, 0, 0, WHITE, 1)
			return true
		end
		local down = if t < when then 1 - Motion.inCubic(seg(t, when - 0.17, when)) else 0.22 * math.abs(math.sin((t - when) * 13)) * math.exp(-(t - when) * 7) + 0.7 * smooth(seg(t, when + 0.2, when + 0.5))
		local a = math.rad(24 + 74 * down)
		local grip = BLOW - dir * 4.7 * k + UP * 1.6 * k
		local arm = 4.96 * k
		local line = dir * math.cos(a - math.rad(43)) + UP * math.sin(a - math.rad(43))
		local ball = grip + line * arm
		local x = (grip - ball).Unit
		local z = x:Cross(UP).Unit
		local size = smooth(seg(t, when - 0.36, when - 0.2)) * (1 - smooth(seg(t, when + 0.36, when + 0.56)))
		if size > 0.03 then
			mallet.set(CFrame.fromMatrix(ball, x, z:Cross(x), z), size * k)
		else
			mallet.hide()
		end
		local w = t - when
		if w >= 0 then
			local r = (5 + 9 * Motion.outCubic(seg(w, 0, 0.5))) * (1 + 0.03 * math.sin(w * 90) * math.exp(-w * 6))
			skin(CFrame.new(at(11.2, 0.12, 0.4 * s)) * CFrame.Angles(0, w * 0.5, 0), r * k, r * k, VIOLET:Lerp(IVORY, 0.35), smooth(seg(w, 0.12, 0.62)))
		end
		return false
	end)
	local blowAt = at(11.0, 0.3, 0.8 * s)
	for i = 1, 8 do
		local a = i / 8 * math.pi * 2
		local d = v3(math.cos(a), 0, math.sin(a))
		burst(job, Build.anchor(job.model, CFrame.lookAt(blowAt + d * k, blowAt + d * 2 * k)), BEATS[3], n(4), "flip_puff_4x4", { Name = "Dust", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(9 * k, 20 * k), SpreadAngle = Vector2.new(24, 10), Drag = 5, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(240, 222, 204)), LightEmission = 0.08, LightInfluence = 0.7, Size = Build.ns(0.6 * k, 1.7 * k), Transparency = Build.ns(0.3, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	end

	-- beat 4: harp strings shoot out of the floor and catch it
	local STRINGS = if phone then 6 else 9
	local strings = {}
	for i = 1, STRINGS do
		local holder = Build.anchor(job.model, CFrame.identity)
		local a, b = Build.attachment(holder), Build.attachment(holder)
		strings[i] = { a = a, b = b, beam = Build.beam(holder, a, b, { TextureName = "soft_band", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = 0, FaceCamera = true, Segments = 10, Width0 = 0.3 * k, Width1 = 0.16 * k, Color = Build.cs(COLORS[i % 4 + 1]:Lerp(IVORY, 0.35), IVORY), LightEmission = 1, Enabled = false }) }
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local when = BEATS[4]
		if t < when - 0.14 then
			return false
		end
		local up = Motion.outCubic(seg(t, when - 0.14, when + 0.02))
		local fade = smooth(seg(t, HOLD + 0.1, HOLD + 0.5))
		for i, q in strings do
			local u = (i - 0.5) / STRINGS * 2 - 1
			local foot = at(10.9 + 2.3 * u, 0.05, 1.1 * (if i % 2 == 0 then 1 else -1))
			local top = at(10.6 + 3.0 * u, 10.2 * up, 1.4 * (if i % 2 == 0 then 1 else -1))
			q.beam.Enabled = fade < 0.98
			q.a.CFrame, q.b.CFrame = CFrame.fromMatrix(foot, UP, dir), CFrame.fromMatrix(top, UP, dir)
			local shiver = 1.5 * math.sin((t - when) * 74 + i) * math.exp(-math.max(0, t - when) * 5) * k
			q.beam.CurveSize0, q.beam.CurveSize1 = shiver, shiver
			q.a.CFrame = CFrame.fromMatrix(foot, (UP + dir * 0.4 * math.sign(shiver)).Unit, (dir - UP * 0.4 * math.sign(shiver)).Unit)
			q.beam.Transparency = Build.ns(0.05 + 0.95 * fade, 0.3 + 0.7 * fade)
		end
		return t > HOLD + 0.55
	end)

	-- ---- everybody plays: the lines wind from the baton round the target, clef and notes ride on them
	local HEART = at(10.4, 4.6, 0)
	local song = staff(0.27)
	local clef = plane(job, "orch_clef", 0.35, 1.2)
	local riders = {}
	for i = 1, if phone then 4 else 7 do
		riders[i] = { rig = note(i % 2 + 1, ({ AMBER, rgb(255, 134, 92), ROSE, rgb(226, 130, 255), rgb(124, 158, 255) })[i % 5 + 1]), u = 0.16 + 0.11 * i }
	end
	local function round(u: number, t: number): (Vector3, Vector3)
		local tip = tipHome.CFrame.Position
		if u < 0.45 then -- the way to the target: a high soft bow in front of the orchestra
			local q = u / 0.45
			local a, b, c, d = tip, tip + (UP * 3.6 + dir * 1.8) * k, at(6.4, 8.4, -0.6 * s), at(8.5, 6.0, 1.6 * s)
			local p = a * (1 - q) ^ 3 + b * 3 * q * (1 - q) ^ 2 + c * 3 * q * q * (1 - q) + d * q ^ 3
			return p + UP * 0.22 * math.sin(q * 9 - t * 8) * q * k, UP * math.min(1, q * 3)
		end
		local q = (u - 0.45) / 0.55
		local w = math.rad(140 + 620 * q)
		local r = (2.5 - 0.35 * q) * (1 - 0.30 * smooth(seg(t, HOLD, CLASH - 0.2)))
		local p = HEART + (dir * math.cos(w) * r + side * s * math.sin(w) * r + UP * (1.9 - 3.9 * q)) * k
		local first = at(8.5, 6.0, 1.6 * s)
		return first:Lerp(p, smooth(math.min(1, q * 5))), UP * (1 - 0.3 * q)
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local t0 = BEATS[4] + 0.12
		if t < t0 then
			return false
		end
		local head = smooth(seg(t, t0, HOLD + 0.35))
		local tail = 0.42 * smooth(seg(t, CLASH - 0.5, CLASH - 0.12))
		local over = t >= CLASH - 0.04
		local function way(u: number): (Vector3, Vector3)
			return round(u, t)
		end
		local glow = AMBER:Lerp(ROSE, smooth(seg(t, HOLD, CLASH - 0.4)))
		song(way, head, tail, 1.5, glow, if over then 1 else 0.05)
		local p, up = way(math.min(head, 0.13))
		if over or head < 0.12 then
			clef(CFrame.identity, 0, 0, WHITE, 1)
		else
			clef(face(p + eye(p) * 0.4 * k, 0.12 * math.sin(t * 6)), 1.75 * k, 3.06 * k, WHITE, 0)
		end
		for _, r in riders do
			local u = r.u + 0.10 * (t - t0)
			if over or u > head - 0.02 or u < tail or u > 0.97 then
				r.rig.hide()
			else
				p, up = way(u)
				local d = way(u + 0.02) - way(u - 0.02)
				local c = p + up * 0.27 * math.sin(r.u * 40) * k + eye(p) * 0.3 * k
				r.rig.set(CFrame.lookAt(c, c - eye(c)) * CFrame.Angles(0, 0, 0.25 * math.sin(t * 9 + r.u * 20) - (if d.Magnitude > 0 then 0.25 * d.Unit.Y else 0)), 0.85 * k * smooth(seg(head, u, u + 0.08)))
			end
		end
		return over
	end)

	-- ---- the cymbals: they come out of light on both sides, open wide, wait, close
	local cymbals: { [number]: { rig: Shapes.Rig, front: any, back: any } } = {}
	for _, q in { -1, 1 } do
		local r = Shapes.rig(job.model, "Cymbal")
		local metal = { Metal = true }
		for i, w in { { 0.02, 5.2, 0.05 }, { 0.09, 4.5, 0.09 }, { 0.16, 3.5, 0.09 }, { 0.23, 2.4, 0.09 } } do -- a shallow bowl: X points away from the target
			r.add("Cylinder", CFrame.new(w[1], 0, 0), v3(w[3], w[2], w[2]), if i % 2 == 0 then BRONZE else rgb(222, 156, 58), metal)
		end
		r.add("Ball", CFrame.new(0.28, 0, 0), v3(0.75, 1.36, 1.36), rgb(222, 156, 58), metal)
		r.add("Cylinder", CFrame.new(0.72, 0, 0), v3(0.16, 0.5, 0.5), rgb(122, 36, 52))
		for i = 1, 6 do -- the strap
			local a = i / 7 * math.pi
			r.add("Block", CFrame.new(0.76 + 0.62 * math.sin(a), 0.62 * math.cos(a), 0) * CFrame.Angles(0, 0, -a), v3(0.30, 0.10, 0.42), rgb(148, 44, 60))
		end
		cymbals[q] = { rig = r, front = plane(job, "orch_cymbal", 0.12, 0.05), back = plane(job, "orch_cymbal", 0.12, 0.05) }
	end
	local across = if camera then camera.CFrame.RightVector else dir -- they close from left and right of the picture
	across = v3(across.X, 0, across.Z)
	across = if across.Magnitude > 0.1 then across.Unit else dir
	local near = across:Cross(UP) -- towards the viewer
	local gleam = { Build.anchor(job.model, CFrame.new(HEART)), Build.anchor(job.model, CFrame.new(HEART)) }
	local ARRIVE = 2.62
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < ARRIVE then
			return false
		end
		local gone = t > CUT + 0.12
		local grown = (0.2 + 0.8 * Motion.outBack(seg(t, ARRIVE, ARRIVE + 0.35))) * (1 - 0.95 * smooth(seg(t, CUT, CUT + 0.12)))
		local open = 2.9 + 1.7 * smooth(seg(t, ARRIVE + 0.3, CLASH - 0.12))
		local gap
		if t < CLASH then
			gap = open + (0.74 - open) * Motion.inCubic(seg(t, CLASH - 0.12, CLASH))
		else
			gap = 0.74 + 1.5 * Motion.outCubic(seg(t, CLASH + 0.02, CLASH + 0.3)) + 0.25 * math.sin((t - CLASH) * 7) * math.exp(-(t - CLASH) * 3)
		end
		for q, c in cymbals do
			if gone then
				c.rig.hide()
				c.front(CFrame.identity, 0, 0, WHITE, 1)
				c.back(CFrame.identity, 0, 0, WHITE, 1)
				continue
			end
			local lean = 0.62 * (1 - 0.62 * seg(t, CLASH - 0.12, CLASH)) -- the struck side is turned a little to the viewer
			local ringing = if t > CLASH then math.exp(-(t - CLASH) * 2.2) else 0
			local away = (across * q * math.cos(lean) - near * math.sin(lean) + UP * (0.06 * q + 0.10 * ringing * math.sin(t * 70 + q))).Unit
			local p = HEART + (across * q * gap + UP * 0.12 * math.sin(t * 3 + q)) * k + near * (-0.5 * lean) * k + near * 0.07 * ringing * math.sin(t * 118) * k
			local y = (UP - away * UP:Dot(away)).Unit
			local F = CFrame.fromMatrix(p, away, y, away:Cross(y)) * CFrame.Angles(t * 1.4 * q, 0, 0)
			c.rig.set(F, grown * k)
			-- the light on turned metal stays where it is while the disc turns
			local wide = 5.2 * grown * k
			c.front(CFrame.fromMatrix(p - away * 0.045 * k, y, -away, y:Cross(-away)), wide, wide, WHITE, 0)
			c.back(CFrame.fromMatrix(p + away * 0.05 * k, y, away, y:Cross(away)), wide, wide, rgb(214, 190, 170), 0)
			gleam[if q == 1 then 2 else 1].CFrame = CFrame.new(p - away * 0.4 * k + UP * 1.9 * grown * k)
		end
		return gone
	end)
	for i, h in gleam do
		burst(job, h, ARRIVE + 0.02, n(18), "glint_star4", { Name = "Arrive", Lifetime = NumberRange.new(0.3, 0.7), Speed = NumberRange.new(4 * k, 14 * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Color = Build.cs(AMBER), Size = Build.ns({ 0, 0.5 * k }, { 1, 0 }), Transparency = Build.ns(0) })
		burst(job, h, CLASH - 0.30 + 0.05 * i, 1, "glint_star4", { Name = "Gleam", Lifetime = NumberRange.new(0.26), Speed = NumberRange.new(0), LockedToPart = true, Color = Build.cs(IVORY), Size = Build.ns({ 0, 0 }, { 0.4, 2.2 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 2 })
	end
	-- light gathers while it gets louder
	local gather = Build.emitter(Build.anchor(job.model, CFrame.new(HEART)), { Name = "Gather", TextureName = "spark_streak", Lifetime = NumberRange.new(0.3, 0.42), Speed = NumberRange.new(-16 * k, -10 * k), Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, Orientation = Enum.ParticleOrientation.VelocityParallel, Color = Build.cs(AMBER, ROSE), Size = Build.ns({ 0, 0 }, { 0.4, 0.5 * k }, { 1, 0.1 * k }), Transparency = Build.ns({ 0, 1 }, { 0.3, 0.1 }, { 1, 0.4 }) })
	;(gather.Parent :: BasePart).Size = v3(9, 9, 9) * k
	local nextGather = HOLD
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t > nextGather and t < CLASH - 0.14 then
			nextGather = t + 0.05
			gather:Emit(math.ceil(n(5) * smooth(seg(t, HOLD, CLASH))))
		end
		return t > CLASH
	end)
	Screen.shake(job, HOLD + 0.2, 0.10, CLASH - HOLD - 0.35)

	-- ---- the last note
	local lamp = Build.light(Build.anchor(job.model, CFrame.new(HEART + near * 2 * k)), rgb(255, 190, 104), 0, 26 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		lamp.Brightness = 0.9 * smooth(seg(t, HOLD, CLASH - 0.15)) * (if t < CLASH then 1 else 0) + (if t >= CLASH then 2.6 * math.exp(-(t - CLASH) * 4) else 0)
		return t > CUT + 0.3
	end)
	local back = HEART - near * 1.6 * k
	star(job, back, CLASH, 12.5 * k, rgb(255, 232, 178), 12)
	star(job, back, CLASH + 0.05, 8 * k, WHITE, 40)
	for i, q in { { 8, AMBER, 0.42 }, { 12, ROSE, 0.55 }, { 17, VIOLET, 0.7 } } do
		burst(job, Build.anchor(job.model, CFrame.new(back)), CLASH + 0.05 * (i - 1), 1, "orch_hall", { Name = "Hall", Lifetime = NumberRange.new(q[3] :: number), Speed = NumberRange.new(0), Rotation = NumberRange.new(20 * i), RotSpeed = NumberRange.new(30), Color = Build.cs((q[2] :: Color3):Lerp(IVORY, 0.35)), Size = Build.ns({ 0, 1.5 * k }, { 0.35, 0.75 * (q[1] :: number) * k }, { 1, (q[1] :: number) * k }), Transparency = Build.ns({ 0, 0.05 }, { 0.5, 0.35 }, { 1, 1 }), ZOffset = -2 })
		ring(job, at(10.4, 0.12, 0), CLASH + 0.05 * (i - 1), "orch_hall", 3 * k, (14 + 7 * i) * k, 0.6, (q[2] :: Color3), 0.9, 0.1 * i)
	end
	local core = Build.anchor(job.model, CFrame.new(HEART))
	for i, c in COLORS do
		burst(job, core, CLASH, n(16), "spark_streak", { Name = "Shower", Lifetime = NumberRange.new(0.4, 0.9), Speed = NumberRange.new(16 * k, 46 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3.6, Acceleration = Vector3.new(0, -14 * k, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Color = Build.cs(c), Size = Build.ns(0.9 * k, 0.2 * k), Transparency = Build.ns({ 0, 0 }, { 0.6, 0.1 }, { 1, 1 }), ZOffset = 0.5 })
		burst(job, core, CLASH + 0.02, n(3), if i % 2 == 0 then "toy_note_b" else "toy_note_a", { Name = "Notes", Lifetime = NumberRange.new(0.7, 1.2), Speed = NumberRange.new(20 * k, 34 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3.4, Rotation = NumberRange.new(-40, 40), RotSpeed = NumberRange.new(-120, 120), Color = Build.cs(c), LightEmission = 0, Brightness = 1.35, Size = Build.ns({ 0, 0.2 * k }, { 0.12, 0.95 * k }, { 0.75, 0.8 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1 })
	end
	for i = 1, 10 do -- the pressure wave wipes over the floor
		local a = i / 10 * math.pi * 2
		local d = v3(math.cos(a), 0, math.sin(a))
		local p = at(10.4, 0.35, 0)
		burst(job, Build.anchor(job.model, CFrame.lookAt(p + d * 1.5 * k, p + d * 3 * k)), CLASH + 0.03, n(4), "flip_puff_4x4", { Name = "Dust", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.5, 1.0), Speed = NumberRange.new(16 * k, 32 * k), SpreadAngle = Vector2.new(20, 8), Drag = 4.4, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(244, 224, 200)), LightEmission = 0.08, LightInfluence = 0.7, Size = Build.ns(0.8 * k, 2.4 * k), Transparency = Build.ns(0.35, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	end
	Screen.kick(job, CLASH, 1.5, 0.45, HEART, 80)
	Screen.pulse(job, CLASH, 0.3, rgb(255, 236, 206), 0.06, 0.12, 0.1)

	-- ---- cut off: one ring closes on his fist, gold falls
	burst(job, tipHome, CUT, 1, "ring_thin", { Name = "Cut", Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Color = Build.cs(IVORY), Size = Build.ns(4.5 * k, 0.2 * k), Transparency = Build.ns(0.3, 0), ZOffset = 1 })
	burst(job, core, CUT, n(40), "glint_star4", { Name = "Gold", Lifetime = NumberRange.new(0.8, 1.6), Speed = NumberRange.new(2 * k, 9 * k), SpreadAngle = Vector2.new(180, 180), Drag = 2, Acceleration = Vector3.new(0, -6 * k, 0), Color = Build.cs(AMBER), Size = Build.ns({ 0, 0.36 * k }, { 0.7, 0.26 * k }, { 1, 0 }), Transparency = Build.ns(0) })
	local low = at(10.4, 0.3, 0)
	for i = 1, 6 do
		local a = i / 6 * math.pi * 2
		local d = v3(math.cos(a), 0, math.sin(a))
		burst(job, Build.anchor(job.model, CFrame.lookAt(low + d * 0.8 * k, low + d * 2 * k)), DOWN, n(3), "flip_puff_4x4", { Name = "Dust", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(6 * k, 12 * k), SpreadAngle = Vector2.new(24, 8), Drag = 5, Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(240, 222, 204)), LightEmission = 0.08, LightInfluence = 0.7, Size = Build.ns(0.4 * k, 1.1 * k), Transparency = Build.ns(0.35, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	end
	Screen.kick(job, DOWN, 0.6, 0.2, there, 50)

	-- ---- ting: a triangle as small as a hand, and its beater
	local iron = Shapes.rig(job.model, "Triangle")
	local STEEL = rgb(222, 230, 246)
	for i = 0, 2 do
		local a, b = math.rad(90 + 120 * i), math.rad(210 + 120 * i)
		local p, q = v3(math.cos(a), math.sin(a), 0) * 0.62, v3(math.cos(b), math.sin(b), 0) * 0.62
		if i == 1 then
			q = p:Lerp(q, 0.86) -- the open corner
		end
		iron.add("Cylinder", between(p, q) * upright, v3((q - p).Magnitude, 0.10, 0.10), STEEL)
		iron.add("Ball", CFrame.new(p), v3(0.12, 0.12, 0.12), STEEL)
	end
	iron.add("Cylinder", CFrame.new(0, 0.95, 0) * upright, v3(0.65, 0.03, 0.03), IVORY)
	local beater = Shapes.rig(job.model, "Beater")
	beater.add("Cylinder", CFrame.new(0.45, 0, 0), v3(0.9, 0.07, 0.07), STEEL)
	beater.add("Ball", CFrame.new(0.9, 0, 0), v3(0.16, 0.16, 0.16), GOLD)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < TING - 0.36 then
			return false
		elseif t > 5.98 then
			iron.hide()
			beater.hide()
			return true
		end
		local size = Motion.outBack(seg(t, TING - 0.36, TING - 0.16)) * (1 - smooth(seg(t, 5.82, 5.98))) * k * 1.45
		local p = crown.at().Position + UP * 1.9 * k + near * 0.7 * k
		local w = t - TING
		local tilt = if w > 0 then 0.22 * math.exp(-w * 4) * math.sin(w * 26) else 0
		local F = CFrame.lookAt(p, p - eye(p)) * CFrame.new(0, 1.2 * size, 0) * CFrame.Angles(0, 0, tilt) * CFrame.new(0, -1.2 * size, 0)
		iron.set(F, size)
		local back2 = if w < 0 then 1 - Motion.inCubic(seg(t, TING - 0.09, TING)) else 0.6 * Motion.outCubic(seg(w, 0, 0.12))
		beater.set(CFrame.lookAt(p, p - eye(p)) * CFrame.new((0.40 + 0.75 * back2) * size, (0.02 + 0.10 * back2) * size, 0.05) * CFrame.Angles(0, 0, 0.35 - 0.4 * back2), size)
		return false
	end)
	Runner.at(job, TING, function()
		local p = crown.at().Position + UP * 1.9 * k + near * 0.9 * k
		local h = Build.anchor(job.model, CFrame.new(p))
		burst(job, h, 0, 1, "glint_star4", { Name = "Ting", Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Color = Build.cs(WHITE), Size = Build.ns({ 0, 0 }, { 0.3, 1.3 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 2 })
		burst(job, h, 0, 1, "toy_note_a", { Name = "Small", Lifetime = NumberRange.new(0.8), Speed = NumberRange.new(2.4 * k), SpreadAngle = Vector2.new(8, 8), RotSpeed = NumberRange.new(20), Color = Build.cs(AMBER), LightEmission = 0, Brightness = 1.3, Size = Build.ns({ 0, 0.1 * k }, { 0.2, 0.42 * k }, { 0.7, 0.42 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 2 })
	end)
end

return Orchestra
