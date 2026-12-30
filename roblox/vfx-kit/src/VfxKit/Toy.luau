--!strict
-- Toy: the target becomes a figure in a music box (movement: StageMoves.luau `toy`, pictures: tools/toy_textures.py).
--   she swings a big key, a music box grows out of the floor, three turns of the key. The box plays: with every note the target gets smaller, flies into the glass ball on top and
--   has to dance in the snow; only its boots still stand there. Then the box is wound up too far, everything is still, it bursts, the target is shot out and falls back into its boots.
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Toy.REACH in front). ctx.character / ctx.targetCharacter = both people.
-- From TIMES.shrink to TIMES.land the target itself is not seen (LocalTransparencyModifier, given back in every case): a double of its parts is shown at Toy.doll(t).
-- What the game does itself: play both movements, hold the target, damage at TIMES.burst and TIMES.land.
-- A phone gets fewer pins, teeth, snow and paper.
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
local LOOP = Enum.ParticleFlipbookMode.Loop
local seg, smooth, plane, fling = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane, Wonders.tools.fling
local burst, limbs, ring, star = Marvels.tools.burst, Marvels.tools.limbs, Marvels.tools.ring, Marvels.tools.star
local turn, upright = Shapes.turn, Shapes.up

local Toy = {}
Toy.LIFE = 6.4
Toy.REACH = 10.4
-- moments for the game: the box is there, the key is in, it plays, the target is taken, it is in the glass, the music stops, the box bursts, the target is itself again
Toy.TIMES = { box = 0.30, key = 0.86, play = 1.80, shrink = 1.92, inside = 2.76, stop = 4.10, burst = 4.46, land = 5.04 }
Toy.TURNS = { 1.00, 1.26, 1.52 } -- the key is turned half round, each time
Toy.NOTES = { 1.98, 2.20, 2.42, 2.64 } -- the notes that make the target small
Toy.BEATS = { 2.80, 3.12, 3.44, 3.76 }
local PINK, AMBER, MINT, BLUE = rgb(255, 92, 168), rgb(255, 178, 62), rgb(70, 236, 184), rgb(108, 168, 255)
local RED, DEEP, GOLD, CREAM = rgb(176, 36, 48), rgb(82, 22, 44), rgb(238, 182, 70), rgb(255, 240, 210)
local COLORS = { PINK, AMBER, MINT, BLUE }

-- the way of the small figure: time, ahead (from the user), up, to the right, size, turn, roll. Its middle is 2.9 above its feet. The same table stands in directors/toy.js
Toy.WAY = {
	{ 1.92, 10.4, 2.9, 0, 1, 0, 0 },
	{ 2.08, 10.9, 4.5, 0.9, 0.94, 70, 20 },
	{ 2.26, 10.3, 6.8, -0.9, 0.78, 230, 110 },
	{ 2.44, 8.5, 8.8, 0.8, 0.62, 420, 220 },
	{ 2.60, 6.4, 8.9, 0.4, 0.52, 580, 330 },
	{ 2.74, 5.1, 6.4, 0.1, 0.46, 690, 360 },
	{ 2.80, 5.1, 4.5, 0.1, 0.46, 720, 360 },
	{ 4.10, 5.1, 4.5, 0.1, 0.46, 1440, 360 },
	{ 4.44, 5.1, 4.5, 0.1, 0.46, 1440, 360 },
	{ 4.54, 5.5, 8.6, 0.1, 0.56, 1440, 330 },
	{ 4.74, 8.0, 11.2, 0.5, 0.84, 1440, 80 },
	{ 4.92, 10.1, 7.4, 0.1, 1, 1440, -240 },
	{ 5.04, 10.4, 2.9, 0, 1, 1440, -360 },
}
function Toy.doll(t: number): (number, number, number, number, number, number) -- x, y, z, size, turn, roll
	local W = Toy.WAY
	local i = 1
	while i < #W - 1 and t >= W[i + 1][1] do
		i += 1
	end
	local a, b = W[i], W[i + 1]
	local h = b[1] - a[1]
	local u = math.clamp((t - a[1]) / h, 0, 1)
	local before, after = W[math.max(1, i - 1)], W[math.min(#W, i + 2)]
	local out = {}
	for n = 2, 7 do
		local v
		if n <= 4 and i ~= 7 and i ~= 8 then -- round on its way, but no swinging over once it stands
			local s0 = if i == 9 then 0 else (b[n] - before[n]) / math.max(1e-3, b[1] - before[1])
			local s1 = if i == 6 then 0 else (after[n] - a[n]) / math.max(1e-3, after[1] - a[1])
			local u2, u3 = u * u, u * u * u
			v = a[n] * (2 * u3 - 3 * u2 + 1) + s0 * h * (u3 - 2 * u2 + u) + b[n] * (3 * u2 - 2 * u3) + s1 * h * (u3 - u2)
		else
			v = a[n] + (b[n] - a[n]) * u
		end
		out[n - 1] = v
	end
	return out[1], out[2], out[3], out[4], out[5], out[6]
end

local function tremble(t: number, a: number, b: number): number
	return if t > a and t < b then seg(t, a, b) * math.sin(t * 97) else 0
end

function Toy.build(job: Job, ctx: any)
	local k: number = ctx.scale or 1
	local rng = Random.new(ctx.seed or 5)
	local phone = not Quality.allows(2)
	local base: CFrame = ctx.cf or CFrame.identity
	local here = base.Position
	local dir = v3(base.LookVector.X, 0, base.LookVector.Z)
	dir = if dir.Magnitude > 0.05 then dir.Unit else -Vector3.zAxis
	local there: Vector3 = ctx.target or here + dir * Toy.REACH * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		dir = flat.Unit
	end
	local side = dir:Cross(UP)
	local floor = here.Y
	there = v3(there.X, floor, there.Z)
	local far = (there - v3(here.X, floor, here.Z)).Magnitude
	local slip = far - Toy.REACH * k -- the box stands before the user, the rest of the way is stretched
	local function at(x: number, y: number, z: number): Vector3 -- from the feet of the user: ahead, up, to the right
		return v3(here.X, floor, here.Z) + dir * (x * k + slip * math.clamp((x - 6) / 4.4, 0, 1)) + UP * (y * k) + side * (z * k)
	end
	local T = Toy.TIMES
	local BOX, KEY, PLAY, SHRINK, IN, STOP, BURST, LAND = T.box, T.key, T.play, T.shrink, T.inside, T.stop, T.burst, T.land
	local camera = workspace.CurrentCamera
	local mid = at(5.1, 0, 0)
	local s = if camera and side:Dot(camera.CFrame.Position - mid) < 0 then -1 else 1 -- the open side of the box looks to the viewer
	local B = CFrame.fromMatrix(mid, dir * s, UP, side * s)
	local function eye(p: Vector3): Vector3
		local c = workspace.CurrentCamera
		local d = if c then c.CFrame.Position - p else side
		return if d.Magnitude > 0.1 then d.Unit else side
	end
	local function face(p: Vector3): CFrame -- a picture of `plane` that looks at the viewer
		local n = eye(p)
		local x = UP:Cross(n).Unit
		return CFrame.fromMatrix(p, x, n, -n:Cross(x))
	end
	local home = Build.anchor(job.model, CFrame.new(at(5.1, 2, 0)))
	local globe = Build.anchor(job.model, CFrame.new(at(5.1, 4.2, 0)))
	Sounds.at(job, 0, "toy_box", home, 1, 160)
	local me = limbs(ctx.character, CFrame.lookAt(here, here + dir), k)
	local fist = me[1]
	for _, limb in me do
		if limb.name == "RightHand" or limb.name == "Right Arm" then
			fist = limb
		end
	end

	-- ---- the box. local axes: X to the right of the viewer, Y up, Z towards the viewer
	local metal = { Metal = true }
	local case = Shapes.rig(job.model, "MusicBox")
	local function box(x: number, y: number, z: number, a: number, b: number, c: number, color: Color3, r: CFrame?, more: any?)
		return case.add("Block", CFrame.new(x, y, z) * (r or CFrame.identity), v3(a, b, c), color, more)
	end
	local function rod(x: number, y: number, z: number, long: number, thick: number, color: Color3, r: CFrame, more: any?) -- r = identity: lies along X
		return case.add("Cylinder", CFrame.new(x, y, z) * r, v3(long, thick, thick), color, more)
	end
	box(0, 0.16, 0, 4.5, 0.32, 2.7, RED)
	box(0, 0.35, 0, 4.3, 0.08, 2.5, GOLD)
	box(0, 1.95, 0, 4.4, 0.26, 2.6, RED)
	box(0, 1.79, 0, 4.25, 0.08, 2.45, GOLD)
	box(0, 2.11, 0, 4.1, 0.08, 2.3, GOLD)
	box(0, 1.06, -1.0, 4.0, 1.5, 0.16, DEEP)
	for _, q in { -1, 1 } do
		box(1.98 * q, 1.06, 0, 0.2, 1.5, 2.2, RED)
		for _, z in { -1.12, 1.12 } do
			rod(2.02 * q, 1.06, z, 1.42, 0.26, GOLD, upright)
			case.add("Ball", CFrame.new(2.02 * q, 0.42, z), v3(0.38, 0.38, 0.38), GOLD)
			case.add("Ball", CFrame.new(2.02 * q, 1.70, z), v3(0.38, 0.38, 0.38), GOLD)
			case.add("Ball", CFrame.new(2.05 * q, 0.06, z * 1.06), v3(0.46, 0.46, 0.46), GOLD)
		end
	end
	for i = 0, 8 do
		for _, y in if phone then { 0.16 } else { 0.16, 1.95 } do
			box(-1.84 + 0.46 * i, y, if y < 1 then 1.35 else 1.30, 0.15, 0.15, 0.05, if i % 2 == 0 then GOLD else CREAM, turn(0, 0, 45))
		end
	end
	box(-0.35, 0.60, 1.08, 2.6, 0.16, 0.26, rgb(128, 136, 158)) -- the comb: its teeth are moved one by one
	rod(0, 2.24, 0, 0.22, 3.44, rgb(122, 36, 52), upright)
	rod(0, 2.38, 0, 0.14, 3.20, GOLD, upright)
	for i = 1, if phone then 12 else 24 do
		local a = i / (if phone then 12 else 24) * math.pi * 2
		case.add("Ball", CFrame.new(math.cos(a) * 1.7, 2.28, math.sin(a) * 1.7), v3(0.17, 0.17, 0.17), rgb(255, 232, 170), { Neon = true })
	end
	local teeth: { Shapes.Piece } = {}
	local TEETH = if phone then 9 else 15
	for i = 0, TEETH - 1 do
		local w = 2.4 / TEETH
		teeth[i + 1] = box(-1.55 + w * (i + 0.5), 0.70, 0.66 + 0.012 * i, w * 0.72, 0.06, 0.64 - 0.02 * i, rgb(204, 212, 230), nil, metal)
	end
	-- the roller with its pins
	local roller = Shapes.rig(job.model, "Roller")
	roller.add("Cylinder", CFrame.identity, v3(2.5, 0.92, 0.92), rgb(220, 164, 58))
	for _, x in { -1.27, 1.27 } do
		roller.add("Cylinder", CFrame.new(x, 0, 0), v3(0.1, 1.08, 1.08), rgb(184, 122, 40))
	end
	for i = 1, if phone then 18 else 56 do
		local a = rng:NextNumber(0, math.pi * 2)
		local x = -1.2 + 2.4 / TEETH * (rng:NextInteger(0, TEETH - 1) + 0.5)
		roller.add("Block", CFrame.Angles(a, 0, 0) * CFrame.new(x, 0.49, 0), v3(0.055, 0.12, 0.055), rgb(255, 242, 196))
	end
	-- wheels: turned faster and faster, the small one against the big one
	local wheels: { { rig: Shapes.Rig, at: CFrame, speed: number } } = {}
	for i, w in { { 1.36, 1.24, 0.62, 0.44, 14, 1 }, { 1.62, 0.70, 0.74, 0.25, 9, -1.7 }, { 1.02, 0.66, 0.52, 0.22, 8, 1.9 } } do
		local rig = Shapes.rig(job.model, "Wheel")
		local r, n, color = w[4], if phone then 6 else w[5], ({ rgb(224, 168, 64), rgb(200, 204, 216), rgb(208, 138, 48) })[i]
		rig.add("Cylinder", turn(0, 90, 0), v3(0.1, r * 2, r * 2), color)
		rig.add("Cylinder", CFrame.new(0, 0, 0.06) * turn(0, 90, 0), v3(0.12, r * 0.6, r * 0.6), rgb(122, 74, 32))
		for j = 1, n do
			local a = j / n * math.pi * 2
			rig.add("Block", CFrame.Angles(0, 0, a) * CFrame.new(r * 1.06, 0, 0), v3(r * 0.24, r * 0.24, 0.1), color)
		end
		for j = 1, if phone then 0 else 5 do
			local a = j / 5 * math.pi * 2
			rig.add("Cylinder", CFrame.new(math.cos(a) * r * 0.62, math.sin(a) * r * 0.62, 0.05) * turn(0, 90, 0), v3(0.03, r * 0.34, r * 0.34), DEEP)
		end
		wheels[i] = { rig = rig, at = CFrame.new(w[1], w[2], w[3]), speed = w[6] }
	end
	-- the world in the glass
	local snow = Shapes.rig(job.model, "World")
	snow.add("Cylinder", CFrame.new(0, -1.62, 0) * upright, v3(0.36, 2.70, 2.70), rgb(232, 242, 255))
	snow.add("Cylinder", CFrame.new(0, -1.36, 0) * upright, v3(0.20, 3.10, 3.10), rgb(246, 250, 255))
	snow.add("Cylinder", CFrame.new(0, -1.18, 0.1) * upright, v3(0.18, 1.30, 1.30), GOLD)
	snow.add("Cylinder", CFrame.new(0, -1.08, 0.1) * upright, v3(0.08, 1.12, 1.12), RED)
	for _, q in { { -0.95, -1.44, 0.75, 0.9 }, { 1.0, -1.46, 0.6, 0.8 }, { 0.1, -1.5, -1.1, 1.0 } } do
		snow.add("Ball", CFrame.new(q[1], q[2], q[3]), v3(q[4], q[4], q[4]), WHITE)
	end
	snow.add("Block", CFrame.new(-1.02, -1.06, 0.30) * turn(0, 24, 0), v3(0.46, 0.44, 0.36), rgb(232, 128, 120))
	for _, q in { -1, 1 } do
		snow.add("Block", CFrame.new(-1.02, -1.06, 0.30) * turn(0, 24, 0) * CFrame.new(0.14 * q, 0.32, 0) * turn(0, 0, -42 * q), v3(0.44, 0.08, 0.46), WHITE)
		snow.add("Block", CFrame.new(-1.02, -1.06, 0.30) * turn(0, 24, 0) * CFrame.new(0.12 * q, 0.02, 0.19), v3(0.11, 0.14, 0.02), rgb(255, 216, 120), { Neon = true })
	end
	local glass = Shapes.rig(job.model, "Glass")
	glass.add("Ball", CFrame.identity, v3(4.24, 4.24, 4.24), rgb(196, 230, 255), { Clear = 0.92 })
	local shine = plane(job, "toy_shine", 0.35, 1.9)
	local pines = {}
	for i, q in { { -1.12, -0.70, 1.25 }, { -0.66, -1.05, 1.75 }, { 1.05, -0.75, 1.4 }, { 0.62, -1.10, 1.95 }, { 1.36, 0.0, 0.8 } } do
		pines[i] = { q = q, set = plane(job, "toy_pine", 0, 0) }
	end
	-- the key: along X, its grip at 0, its end at +1.55
	local key = Shapes.rig(job.model, "Key")
	key.add("Cylinder", CFrame.new(0.80, 0, 0), v3(1.45, 0.20, 0.20), GOLD)
	key.add("Ball", CFrame.new(0.08, 0, 0), v3(0.40, 0.40, 0.40), GOLD)
	key.add("Cylinder", CFrame.new(0.36, 0, 0), v3(0.10, 0.36, 0.36), rgb(255, 214, 110))
	for _, q in { -1, 1 } do
		key.add("Block", CFrame.new(1.42, 0.17 * q, 0), v3(0.16, 0.16, 0.10), GOLD)
		for i = 1, 10 do -- two open rings
			local a = i / 10 * math.pi * 2
			key.add("Cylinder", CFrame.new(-0.10 + 0.32 * math.cos(a), 0.46 * q + 0.34 * math.sin(a), 0) * CFrame.Angles(0, 0, a + math.pi / 2), v3(0.26, 0.17, 0.17), GOLD)
		end
	end
	local HOLE = at(2.95, 1.46, 0)

	local function gone(t: number): number -- the box folds away at the end
		return 1 - smooth(seg(t, 5.62, 5.98))
	end
	local function grown(t: number): (number, number) -- size, height: jumps out, too tall, too flat, right
		if t < BOX then
			return 0, 1
		end
		local size = math.min(1, 0.35 + 0.65 * Motion.outCubic(seg(t, BOX, BOX + 0.10)))
		local w = t - BOX
		local tall = 1 + 0.62 * math.exp(-w * 7.5) * math.cos(w * 24) * seg(t, BOX, BOX + 0.03)
		if t > PLAY and t < STOP then -- it breathes with the beat
			for _, b in Toy.BEATS do
				if t >= b then
					tall = 1 - 0.05 * math.exp(-(t - b) * 9) * math.cos((t - b) * 20)
				end
			end
		end
		tall *= 1 - 0.10 * smooth(seg(t, STOP, BURST - 0.04))
		if t >= BURST then
			w = t - BURST
			tall = 1 + 0.34 * math.exp(-w * 6) * math.cos(w * 22)
		end
		return size * gone(t), tall
	end
	local function wound(t: number): number -- turn of the key in half turns; when it plays, it runs back
		local n = 0
		for _, a in Toy.TURNS do
			n += Motion.outCubic(seg(t, a - 0.05, a + 0.18))
		end
		if t > PLAY then
			n -= 0.9 * (math.min(t, STOP) - PLAY) + (if t > STOP then 0.25 * math.sin((t - STOP) * 60) * seg(t, STOP, BURST) else 0)
		end
		if t > BURST then
			n -= 9 * (1 - math.exp(-(t - BURST) * 3))
		end
		return n
	end
	local function drum(t: number): number -- turn of the roller
		local n = -wound(math.min(t, PLAY)) * 0.5
		if t > PLAY then
			n += 2.6 * (math.min(t, STOP) - PLAY)
		end
		if t > BURST then
			n += 5 * (1 - math.exp(-(t - BURST) * 2.5))
		end
		return n
	end

	local lit = Build.light(home, rgb(255, 190, 110), 0, 16 * k)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local size, tall = grown(t)
		if size < 0.02 then
			case.hide()
			roller.hide()
			snow.hide()
			glass.hide()
			for _, w in wheels do
				w.rig.hide()
			end
			for _, p in pines do
				p.set(CFrame.identity, 0, 0, WHITE, 1)
			end
			shine(CFrame.identity, 0, 0, WHITE, 1)
		else
			local tremor = seg(t, STOP, BURST) * (if t < BURST then 1 else 0)
			local F = B * CFrame.new(0.10 * tremor * math.sin(t * 97) * k, 0, 0.05 * tremor * math.sin(t * 83) * k) * CFrame.Angles(0, 0, 0.022 * tremor * math.sin(t * 71))
			local z = size * k
			for i, q in teeth do -- a tooth that is plucked jumps
				local a = (drum(t) * TEETH * 0.53 + i * 5) % TEETH
				local up = if t > PLAY and t < STOP and a < 1 then (1 - a) * 0.10 else 0
				q.at = CFrame.new(q.at.X, 0.70 + up, q.at.Z)
				q.part.Color = if up > 0.02 then rgb(255, 236, 170) else q.color
			end
			case.set(F, z, tall)
			roller.set(F * CFrame.new(-0.35 * z, 1.12 * z * tall, 0.05 * z) * CFrame.Angles(drum(t) * math.pi * 2 / 3, 0, 0), z)
			for _, w in wheels do
				w.rig.set(F * CFrame.new(w.at.X * z, w.at.Y * z * tall, w.at.Z * z) * CFrame.Angles(0, 0, drum(t) * 4 * w.speed), z)
			end
			local C = F * CFrame.new(0, (2.2 * tall + 2.0) * z, 0)
			snow.set(C, z)
			local whole = t < BURST
			local bloat = 1 + 0.07 * tremor + 0.10 * math.exp(-(t - BOX) * 6) * math.cos((t - BOX) * 26)
			if whole then
				glass.set(C, z * bloat)
				-- the reflection stands before the glass, not in its middle: two clear things at one depth change places from picture to picture
				local view = workspace.CurrentCamera
				local far = if view then math.max(6, (view.CFrame.Position - C.Position).Magnitude) else 14
				local before = 2.3 * z * bloat * k
				local toward = if view then (view.CFrame.Position - C.Position).Unit * before else Vector3.zero
				local wide = 4.36 * z * bloat * (far - before) / far
				shine(face(C.Position + toward), wide, wide, WHITE, 0.02)
			else
				glass.hide()
				shine(CFrame.identity, 0, 0, WHITE, 1)
			end
			for i, p in pines do
				local q = p.q
				local d = eye(C.Position)
				local e = v3(d.X, 0, d.Z).Unit
				local tip = C * v3(q[1] * z, (-1.36 + q[3] * 0.5) * z, q[2] * z)
				p.set(CFrame.fromMatrix(tip, UP:Cross(e), e, -UP) * CFrame.Angles(0, 0.03 * math.sin(t * 2 + i), 0), q[3] * z, q[3] * z, WHITE, 0)
			end
		end
		lit.Brightness = (1.1 * seg(t, BOX, BOX + 0.3) + 0.9 * smooth(seg(t, PLAY, PLAY + 0.3)) * (1 - seg(t, STOP, STOP + 0.2)) + 2.2 * math.exp(-math.max(0, t - BURST) * 5) * (if t >= BURST then 1 else 0)) * gone(t)
		-- the key: in her hand, then in its hole
		local r = wound(t) * math.pi
		local grip = fist.at() * CFrame.new(0, -0.22 * k, 0)
		local held = CFrame.fromMatrix(grip.Position, -grip.UpVector, grip.LookVector, -grip.UpVector:Cross(grip.LookVector))
		local put = CFrame.fromMatrix(HOLE - dir * 0.92 * k, dir, UP, dir:Cross(UP)) * CFrame.Angles(r, 0, 0)
		if t < BURST + 0.02 then
			local u = smooth(seg(t, KEY - 0.10, KEY + 0.02))
			local show = smooth(seg(t, -0.05, 0.08))
			key.set(if u >= 1 then put * CFrame.new(-0.035 * tremble(t, STOP, BURST) * k, 0, 0) else held:Lerp(put, u), 1.12 * k * show)
		elseif t < 5.9 then -- it is shot out to her side
			local w = t - BURST
			local g = math.min(w, 0.66)
			local p = HOLE + dir * (-3.4 * g - (if w > 0.66 then 0.3 * (1 - math.exp(-(w - 0.66) * 5)) else 0)) * k + UP * (math.max(0.12 - 1.46, 7 * g - 13.8 * g * g)) * k + side * 2.6 * g * k
			key.set(CFrame.new(p) * CFrame.fromMatrix(Vector3.zero, dir, UP, dir:Cross(UP)) * CFrame.Angles(math.min(w, 0.66) * 6, 0, math.min(w, 0.66) * 14.3) * CFrame.new(-0.6 * k, 0, 0), 1.12 * k * (1 - seg(t, 5.7, 5.9)))
		else
			key.hide()
		end
		return t > 6.1
	end)
	Runner.every(job, function(j: Job): boolean?
		if j.t > 6.1 then
			for _, r in { case, roller, snow, key } do
				r.hide()
			end
		end
		return j.t > 6.1
	end)

	-- ---- it comes out of the floor
	local ground = at(5.1, 0.1, 0)
	local mark = plane(job, "toy_star_floor", 0.9, 0.3)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local a = Motion.outCubic(seg(t, 0.10, 0.42))
		mark(CFrame.new(ground) * CFrame.Angles(0, t * 0.7, 0), 9.6 * a * k, 9.6 * a * k, AMBER:Lerp(PINK, 0.5 + 0.5 * math.sin(t * 3)), 1 - 0.85 * seg(t, 0.10, 0.25) * (1 - smooth(seg(t, 5.4, 6.0))))
		return t > 6.1
	end)
	local out = Build.anchor(job.model, CFrame.new(ground))
	local function n(count: number): number
		return if phone then math.ceil(count * 0.5) else count
	end
	local function dust(p: Vector3, when: number, count: number, speed: number, big: number, color: Color3)
		for i = 1, 8 do
			local a = i / 8 * math.pi * 2
			local d = v3(math.cos(a), 0, math.sin(a))
			burst(job, Build.anchor(job.model, CFrame.lookAt(p + d * 0.8 * k, p + d * 2 * k)), when, math.ceil(n(count) / 8), "flip_puff_4x4", { Name = "Dust", EmissionDirection = Enum.NormalId.Front, Lifetime = NumberRange.new(0.4, 0.75), Speed = NumberRange.new(speed * 0.6 * k, speed * k), SpreadAngle = Vector2.new(24, 6), Drag = 5, Rotation = NumberRange.new(0, 360), Color = Build.cs(color), LightEmission = 0.1, LightInfluence = 0.6, Size = Build.ns(0.4 * big * k, big * k), Transparency = Build.ns(0.35, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
		end
	end
	dust(ground + UP * 0.3 * k, BOX, 24, 19, 1.4, rgb(255, 226, 206))
	local function paper(home_: Instance, when: number, count: number, speed: number, up: number, color: Color3, long: number)
		burst(job, home_, when, n(count), "toy_confetti", { Name = "Paper", Lifetime = NumberRange.new(long * 0.7, long), Speed = NumberRange.new(speed * 0.5 * k, speed * k), SpreadAngle = Vector2.new(up, up), Drag = 2.2, Acceleration = v3(0, -13 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-260, 260), Color = Build.cs(color), LightEmission = 0.12, Brightness = 1.2, Size = Build.ns({ 0, 0.16 * k }, { 0.8, 0.16 * k }, { 1, 0 }), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookMode = LOOP, FlipbookFramerate = NumberRange.new(16, 30), FlipbookStartRandom = true })
	end
	for _, c in COLORS do
		paper(out, BOX + 0.02, 7, 24, 50, c, 1.1)
	end
	ring(job, ground, BOX, "ring_thin", 3 * k, 12 * k, 0.4, rgb(255, 214, 150), 0.9, 0.2)
	Screen.kick(job, BOX, 0.5, 0.22, ground, 60)
	-- ---- the key goes in and is turned: teeth click, small sparks
	local lock = Build.anchor(job.model, CFrame.new(HOLE))
	for i, when in { KEY, Toy.TURNS[1] + 0.06, Toy.TURNS[2] + 0.06, Toy.TURNS[3] + 0.06 } do
		burst(job, lock, when, n(9 + 2 * i), "spark_streak", { Name = "Clicks", Lifetime = NumberRange.new(0.16, 0.30), Speed = NumberRange.new(7 * k, (13 + 2 * i) * k), SpreadAngle = Vector2.new(180, 180), Drag = 4, Orientation = Enum.ParticleOrientation.VelocityParallel, Color = Build.cs(rgb(255, 226, 150)), Size = Build.ns(0.34 * k, 0.12 * k), Transparency = Build.ns(0, 1), ZOffset = 1 })
		burst(job, lock, when, 1, "glint_star4", { Name = "Glint", Lifetime = NumberRange.new(0.2), Speed = NumberRange.new(0), Rotation = NumberRange.new(0, 40), Color = Build.cs(rgb(255, 240, 200)), Size = Build.ns({ 0, 0.3 * k }, { 0.3, (0.9 + 0.2 * i) * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 2 })
	end
	-- ---- the music: notes jump off the comb. While he gets small they fly with him, later round the glass
	local comb = Build.anchor(job.model, CFrame.new((B * CFrame.new(-0.35 * k, 1.0 * k, 0.9 * k)).Position))
	local function song(home_: Instance, when: number, i: number, big: number, up: number)
		local c = COLORS[(i - 1) % 4 + 1]
		burst(job, home_, when, 1, if i % 2 == 0 then "toy_note_b" else "toy_note_a", { Name = "Note", Lifetime = NumberRange.new(0.75, 1.0), Speed = NumberRange.new(3.4 * k, 5.2 * k), SpreadAngle = Vector2.new(34, 34), Drag = 1.6, Acceleration = v3(0, up * k, 0), Rotation = NumberRange.new(-16, 16), RotSpeed = NumberRange.new(-30, 30), Color = Build.cs(c), LightEmission = 0, Brightness = 1.35, Size = Build.ns({ 0, 0.1 * k }, { 0.14, big * 1.2 * k }, { 0.24, big * k }, { 0.8, big * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1.6 })
		burst(job, home_, when, 1, "glow_soft", { Name = "Gleam", Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Color = Build.cs(c), Size = Build.ns(0.5 * k, 1.1 * k), Transparency = Build.ns(0.35, 1), ZOffset = 1 })
	end
	local crown = Build.anchor(job.model, CFrame.new(at(5.1, 5.6, 0) + eye(at(5.1, 5.6, 0)) * 1.2 * k))
	local count = 0
	for _, when in { 1.84, 1.98, 2.09, 2.20, 2.31, 2.42, 2.53, 2.64 } do
		count += 1
		song(comb, when, count, 0.46, 3)
	end
	for i, b in Toy.BEATS do
		for q = 0, if phone then 1 else 2 do
			count += 1
			song(if q == 1 then comb else crown, b + 0.107 * q, count + i, if q == 0 then 0.62 else 0.44, 3)
		end
		burst(job, crown, b, n(7), "glint_star4", { Name = "Twinkle", Lifetime = NumberRange.new(0.3, 0.55), Speed = NumberRange.new(2 * k, 6 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Color = Build.cs(COLORS[i]:Lerp(WHITE, 0.5)), Size = Build.ns({ 0, 0 }, { 0.3, 0.34 * k }, { 1, 0 }), Transparency = Build.ns(0), ZOffset = 1.4 })
	end

	-- ---- the target gets small: a double of it flies, its boots stay
	local veil = Shapes.veil(job, ctx.targetCharacter)
	local foot = CFrame.lookAt(there, there - dir)
	local core = foot * CFrame.new(0, 2.9 * k, 0)
	local small = Shapes.twin(job, ctx.targetCharacter, foot, k)
	local undo = core:Inverse()
	local function doll(t: number): CFrame
		local x, y, z, _, yaw, roll = Toy.doll(t)
		local e = 0.045 * tremble(t, STOP, BURST) * k
		return CFrame.new(at(x, y, z) + dir * e) * CFrame.fromAxisAngle(side, math.rad(-roll)) * CFrame.Angles(0, math.rad(yaw), 0) * core.Rotation
	end
	local boots: { BasePart } = {}
	Runner.at(job, SHRINK, function()
		local ghost = Shapes.twin(job, ctx.targetCharacter, foot, k)
		ghost.set(function(cf: CFrame): CFrame
			return cf
		end, 1)
		for _, d in ghost.model:GetChildren() do
			if d:IsA("BasePart") then
				if string.find(d.Name, "Foot") or string.find(d.Name, "LowerLeg") then
					table.insert(boots, d)
					local low = string.find(d.Name, "Foot") ~= nil
					local q = if string.find(d.Name, "Right") then 1 else -1
					d.CFrame = foot * CFrame.new(0.5 * q * k, if low then d.Size.Y / 2 else 0.72 * k, if low then -0.16 * k else 0)
				else
					d:Destroy()
				end
			end
		end
	end)
	local tints = { { 1.92, WHITE, 0 }, { 1.98, PINK, 0.45 }, { 2.20, AMBER, 0.45 }, { 2.42, MINT, 0.4 }, { 2.66, BLUE, 0.35 }, { 2.95, WHITE, 0 }, { 9, WHITE, 0 } }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < SHRINK then
			return false
		elseif t >= LAND then
			veil(false)
			small.hide()
			for _, p in boots do
				p.Transparency = 1
			end
			return true
		end
		veil(true)
		local _, _, _, size = Toy.doll(t)
		local M = doll(t)
		local tint, amount = WHITE, 0
		for i = 1, #tints - 1 do
			if t >= tints[i][1] :: number and t < tints[i + 1][1] :: number then
				local u = seg(t, tints[i][1] :: number, tints[i + 1][1] :: number)
				tint = (tints[i][2] :: any):Lerp(tints[i + 1][2], u)
				amount = (tints[i][3] :: number) + ((tints[i + 1][3] :: number) - (tints[i][3] :: number)) * u
			end
		end
		small.set(function(cf: CFrame): CFrame
			local r = undo * cf
			return M * (CFrame.new(r.Position * size) * r.Rotation)
		end, size, tint, amount)
		return false
	end)
	-- coloured doubles stay behind for a moment: that is how one reads that it gets smaller
	for i, when in { 2.02, 2.22, 2.42 } do
		local copy: Shapes.Twin? = nil
		Runner.at(job, when, function()
			copy = Shapes.twin(job, ctx.targetCharacter, foot, k)
			local _, _, _, size = Toy.doll(when)
			local M = doll(when)
			local c: any = copy
			local held: { CFrame } = {}
			local slot = 0
			c.set(function(cf: CFrame): CFrame
				local r = undo * cf
				slot += 1
				held[slot] = M * (CFrame.new(r.Position * size) * r.Rotation)
				return held[slot]
			end, size, COLORS[i], 0.55)
			Runner.every(job, function(j: Job): boolean?
				local u = seg(j.t, when + 0.16, when + 0.52)
				slot = 0
				c.set(function(): CFrame
					slot += 1
					return CFrame.new(M.Position):Lerp(CFrame.new(M.Position + UP * 0.6 * k), u) * CFrame.new(-M.Position) * CFrame.new(M.Position + (held[slot].Position - M.Position) * (1 - u)) * held[slot].Rotation
				end, size * math.max(0.02, 1 - u), COLORS[i], 0.55)
				if u >= 1 then
					c.hide()
				end
				return u >= 1
			end)
		end)
	end
	-- the candy twist: light winds along its way from the floor into the glass, runs after it and is gone
	local PARTS = if phone then 5 else 9
	local twist = {}
	for i = 1, PARTS do
		local holder = Build.anchor(job.model, CFrame.new(there))
		local a, b = Build.attachment(holder), Build.attachment(holder)
		twist[i] = { a = a, b = b, holder = holder, wide = Build.beam(holder, a, b, { TextureName = "toy_twist", TextureMode = Enum.TextureMode.Stretch, TextureLength = 1, TextureSpeed = -1.6, FaceCamera = true, Segments = 6, LightEmission = 0.8, Brightness = 2, ZOffset = 0.4, Enabled = false }) }
	end
	local function way(t: number): Vector3
		local x, y, z = Toy.doll(math.clamp(t, SHRINK, IN))
		return at(x, y - 0.5, z)
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < SHRINK - 0.02 then
			return false
		end
		local head, tail = SHRINK + (IN - SHRINK) * seg(t, SHRINK, IN), SHRINK + (IN - SHRINK) * smooth(seg(t, SHRINK + 0.42, IN + 0.36))
		for i, q in twist do
			local t0, t1 = math.clamp(SHRINK + (IN - SHRINK) * (i - 1) / PARTS, tail, head), math.clamp(SHRINK + (IN - SHRINK) * i / PARTS, tail, head)
			local on = t1 - t0 > 0.004
			q.wide.Enabled = on
			if on then
				local p0, p1 = way(t0), way(t1)
				local d0, d1 = way(t0 + 0.01) - way(t0 - 0.01), way(t1 + 0.01) - way(t1 - 0.01)
				local function frame(p: Vector3, d: Vector3): CFrame
					local x = if d.Magnitude > 1e-4 then d.Unit else UP
					local z = x:Cross(if math.abs(x.Y) > 0.95 then dir else UP).Unit
					return CFrame.fromMatrix(p, x, z:Cross(x), z)
				end
				q.holder.CFrame = CFrame.identity
				q.a.CFrame, q.b.CFrame = frame(p0, d0), frame(p1, d1)
				local L = (p1 - p0).Magnitude / 3
				q.wide.CurveSize0, q.wide.CurveSize1 = L, L
				local function col(x: number): Color3
					local u = (x - SHRINK) / (IN - SHRINK) * 3
					local i0 = math.clamp(math.floor(u), 0, 2)
					return COLORS[i0 + 1]:Lerp(COLORS[i0 + 2], u - i0)
				end
				local function w(x: number): number
					return (6.4 - 3.8 * (x - SHRINK) / (IN - SHRINK)) * k
				end
				q.wide.Width0, q.wide.Width1 = w(t0), w(t1)
				q.wide.Color = Build.cs(col(t0), col(t1))
				local clear = 0.12 + 0.88 * smooth(seg(t, IN + 0.06, IN + 0.36))
				q.wide.Transparency = Build.ns(if t0 <= tail + 0.001 then 1 else clear, clear)
			end
		end
		return t > IN + 0.4
	end)
	local tail = Build.anchor(job.model, CFrame.new(there))
	local bits = {}
	for i, c in { PINK, AMBER, MINT } do
		bits[i] = Build.emitter(tail, { Name = "Trail", TextureName = if i == 2 then "toy_confetti" else "glint_star4", Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(1 * k, 5 * k), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -6 * k, 0), Rotation = NumberRange.new(0, 360), Color = Build.cs(c:Lerp(WHITE, 0.25)), LightEmission = if i == 2 then 0.15 else 1, Size = Build.ns({ 0, 0.05 }, { 0.2, 0.26 * k }, { 1, 0 }), Transparency = Build.ns(0), FlipbookLayout = if i == 2 then GRID else Enum.ParticleFlipbookLayout.None, FlipbookMode = LOOP, FlipbookFramerate = NumberRange.new(20) })
	end
	local nextBit = SHRINK
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < SHRINK then
			return false
		end
		tail.CFrame = CFrame.new(doll(math.min(t, IN)).Position)
		if t > nextBit and t < IN then
			nextBit = t + (if phone then 0.07 else 0.035)
			for _, e in bits do
				e:Emit(1)
			end
		end
		return t > IN
	end)
	for i, when in Toy.NOTES do
		Runner.at(job, when, function()
			local p = doll(when).Position
			local h = Build.anchor(job.model, CFrame.new(p))
			burst(job, h, 0, 1, "ring_thin", { Name = "Ping", Lifetime = NumberRange.new(0.32), Speed = NumberRange.new(0), Color = Build.cs(COLORS[i]), Size = Build.ns({ 0, 0.5 * k }, { 0.4, (3.3 - 0.4 * i) * k }, { 1, (3.8 - 0.4 * i) * k }), Transparency = Build.ns({ 0, 0.1 }, { 1, 1 }), ZOffset = -1 })
		end)
	end
	ring(job, there + UP * 0.1, SHRINK, "ring_thin", 5 * k, 1.5 * k, 0.35, PINK, 0.95, 0.1)
	burst(job, Build.anchor(job.model, CFrame.new(there + UP * 0.9 * k)), SHRINK + 0.05, n(10), "smoke_puff", { Name = "Steam", Lifetime = NumberRange.new(0.6, 1.1), Speed = NumberRange.new(1 * k, 3 * k), SpreadAngle = Vector2.new(24, 24), Rotation = NumberRange.new(0, 360), Color = Build.cs(rgb(255, 206, 228)), LightEmission = 0.25, Size = Build.ns(0.4 * k, 1.1 * k), Transparency = Build.ns({ 0, 0.45 }, { 1, 1 }) })

	-- ---- snow in the glass: it is stirred up when he falls in and with every beat
	local flakes = Build.emitter(globe, { Name = "Snow", TextureName = "toy_flakes", Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(0.6 * k, 2.2 * k), SpreadAngle = Vector2.new(180, 180), Drag = 1.5, Acceleration = Vector3.new(0, -1.6 * k, 0), Shape = Enum.ParticleEmitterShape.Sphere, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-90, 90), Color = Build.cs(WHITE), LightEmission = 0.35, Size = Build.ns({ 0, 0 }, { 0.2, 0.13 * k }, { 0.8, 0.13 * k }, { 1, 0 }), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookStartRandom = true, FlipbookFramerate = NumberRange.new(0), ZOffset = 0.8 })
	globe.Size = v3(2.7, 2.6, 2.7) * k
	local nextSnow = 0
	local whirl = { Marvels.tools.streak(job, home, "soft_band", 0.8, 4), Marvels.tools.streak(job, home, "soft_band", 0.8, 4) }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < BOX + 0.2 then
			return false
		end
		if t > nextSnow and t < BURST then
			nextSnow = t + (if phone then 0.10 else 0.05)
			flakes:Emit(if t > IN and t < IN + 0.5 then 5 elseif t > IN and t < STOP then 2 else 1)
		end
		local o = at(5.1, 4.3, 0)
		local a = seg(t, IN - 0.05, IN + 0.15) * (1 - seg(t, STOP - 0.3, STOP))
		for i, w in whirl do
			w(function(u: number): Vector3
				local q = t * 7 + i * math.pi - u * 4.4
				local y = -0.9 + 1.9 * u
				local r = 1.62 * math.sqrt(math.max(0.05, 1 - (y / 2.0) ^ 2))
				return o + (dir * math.cos(q) * r + side * math.sin(q) * r + UP * y) * k
			end, 0.42 * k, rgb(214, 238, 255), 1 - 0.75 * a)
		end
		return t > BURST
	end)

	-- ---- wound up too far
	for i = 0, 5 do
		local q = if i % 2 == 0 then 1 else -1
		burst(job, Build.anchor(job.model, CFrame.new((B * CFrame.new(2.1 * q * k, (0.5 + 0.28 * i) * k, 0.9 * k)).Position)), STOP + 0.06 * i, n(3), "flip_puff_4x4", { Name = "Steam", Lifetime = NumberRange.new(0.25, 0.4), Speed = NumberRange.new(4 * k, 8 * k), SpreadAngle = Vector2.new(30, 30), EmissionDirection = Enum.NormalId.Top, Drag = 4, Rotation = NumberRange.new(0, 360), Color = Build.cs(WHITE), LightEmission = 0.2, Size = Build.ns(0.2 * k, 0.8 * k), Transparency = Build.ns(0.3, 1), FlipbookLayout = GRID, FlipbookMode = ONCE })
	end
	-- ---- burst: first shards, then snow, then paper. Behind the man, so that he can be read against it
	local C = at(5.1, 4.2, 0)
	star(job, C - eye(C) * 1.5 * k, BURST, 7 * k, rgb(255, 240, 206), 20)
	ring(job, ground, BURST, "ring_thin", 4 * k, 17 * k, 0.45, rgb(210, 236, 255), 0.9, 0.1)
	ring(job, ground, BURST + 0.08, "ring_thin", 3 * k, 12 * k, 0.5, PINK, 0.9, 0.3)
	burst(job, globe, BURST, n(30), "smoke_puff", { Name = "Powder", Lifetime = NumberRange.new(0.6, 1.1), Speed = NumberRange.new(8 * k, 22 * k), SpreadAngle = Vector2.new(180, 180), Drag = 5, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60), Color = Build.cs(rgb(238, 247, 255), rgb(188, 214, 246)), LightEmission = 0.12, LightInfluence = 0.4, Size = Build.ns(0.6 * k, 1.9 * k), Transparency = Build.ns({ 0, 0.15 }, { 0.5, 0.5 }, { 1, 1 }), ZOffset = -1.5 })
	burst(job, globe, BURST, n(60), "toy_flakes", { Name = "Flakes", Lifetime = NumberRange.new(1.0, 1.7), Speed = NumberRange.new(6 * k, 26 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Acceleration = v3(0, -7 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120), Color = Build.cs(WHITE), LightEmission = 0.45, Size = Build.ns({ 0, 0.1 }, { 0.1, 0.24 * k }, { 0.8, 0.22 * k }, { 1, 0 }), Transparency = Build.ns(0), FlipbookLayout = GRID, FlipbookStartRandom = true, FlipbookFramerate = NumberRange.new(0), ZOffset = 0.6 })
	for _, c in COLORS do
		paper(globe, BURST + 0.02, 14, 34, 180, c, 1.6)
	end
	for i = 1, if phone then 10 else 22 do -- pieces of glass
		local a, b = rng:NextNumber(0, math.pi * 2), rng:NextNumber(-0.5, 1)
		local o = v3(math.cos(a), b, math.sin(a)).Unit
		local p = Shapes.plain("Wedge", rgb(206, 234, 255))
		p.Size = v3(0.05, rng:NextNumber(0.3, 0.8), rng:NextNumber(0.3, 0.7)) * k
		p.Parent = job.model
		fling(job, BURST, p, C + o * 1.9 * k, (o * rng:NextNumber(9, 19) + UP * 7) * k, floor + 0.08, v3(rng:NextNumber(-14, 14), rng:NextNumber(-9, 9), rng:NextNumber(-14, 14)), 1.3 + 0.02 * i, function(q, age)
			q.Transparency = if age > 1.3 then 1 else 0.30 + 0.25 * math.sin(age * 23 + i)
		end)
	end
	-- a spring jumps out of the lid with a gold ball on top and swings itself still
	local coil = Shapes.rig(job.model, "Spring")
	local LOOPS = if phone then 7 else 11
	local loops: { Shapes.Piece } = {}
	for i = 1, LOOPS do
		loops[i] = coil.add("Cylinder", CFrame.new(0, i * 0.2, 0) * upright, v3(0.09, 0.95 - 0.03 * i, 0.95 - 0.03 * i), if i % 2 == 0 then rgb(214, 220, 234) else rgb(168, 176, 196))
	end
	local top = coil.add("Ball", CFrame.new(0, 2.6, 0), v3(0.62, 0.62, 0.62), GOLD)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < BURST then
			return false
		end
		local w = t - BURST
		local long = (2.7 + 2.6 * math.exp(-w * 3.2) * math.cos(w * 15)) * seg(t, BURST, BURST + 0.05) * gone(t)
		local swing = 0.42 * math.exp(-w * 1.6) * math.sin(w * 11)
		for i, q in loops do
			local u = i / LOOPS
			q.at = CFrame.new(math.sin(swing * u) * long * u, long * u, 0) * CFrame.Angles(0, 0, -swing * u) * upright
		end
		top.at = CFrame.new(math.sin(swing) * long * 1.02, long + 0.25, 0)
		if gone(t) < 0.03 then
			coil.hide()
			return true
		end
		coil.set(B * CFrame.new(0, 2.3 * gone(t) * k, 0), gone(t) * k)
		return false
	end)
	Screen.kick(job, BURST, 1.1, 0.3, C, 70)
	-- ---- he falls into his boots
	ring(job, there + UP * 0.1, LAND, "ring_thin", 2 * k, 9 * k, 0.35, rgb(255, 226, 180), 0.9, 0.15)
	dust(there + UP * 0.3 * k, LAND, 16, 14, 1.0, rgb(255, 232, 220))
	Screen.kick(job, LAND, 0.6, 0.22, there, 50)
	-- stars and one last note go round his head
	local foe = limbs(ctx.targetCharacter, foot, k)
	local head = foe[1]
	for _, limb in foe do
		if limb.name == "Head" then
			head = limb
		end
	end
	for i = 0, 4 do
		local h = Build.anchor(job.model, CFrame.new(there))
		local e = Build.emitter(h, { Name = "Dizzy", TextureName = if i == 2 then "toy_note_a" else "emoji_sparkle", Lifetime = NumberRange.new(0.09), Speed = NumberRange.new(0), LockedToPart = true, Color = Build.cs(if i == 2 then PINK else AMBER), LightEmission = if i == 2 then 0 else 0.5, Size = Build.ns(0.42 * k), Transparency = Build.ns(0), ZOffset = 0.5 })
		local nextOne = LAND + 0.26
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < LAND + 0.26 then
				return false
			end
			local a = t * 4.4 + i / 5 * math.pi * 2
			h.CFrame = CFrame.new(head.at().Position + v3(0, 1.05 * k, 0) + (dir * math.cos(a) + side * math.sin(a)) * 1.05 * k)
			if t >= nextOne and t < 6.1 then
				nextOne = t + 0.07
				e:Emit(1)
			end
			return t > 6.2
		end)
	end
end

return Toy
