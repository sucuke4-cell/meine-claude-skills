--!strict
-- Veils: three soft things that fight, each with its own idea and its own way to end (movement: VeilMoves.luau, pictures: tools/veil_textures.py).
--   smoke = he hits a man out of smoke, the real one stands behind him. The fist drills a tunnel into the cloud, two men rise out of the fog on the floor, one bursts
--           under the punch, then the palm in the back blows everything away
--   wind  = she never touches him: every punch is led past her, his own swing opens a whirl under his feet that carries him up, turns him and lets him go
--   cloth = a long red silk with a golden lining. It unrolls like a whip (the fold runs out, the end comes last), winds round him, gets tight, and her pirouette
--           spins him out of it like a top. All that time the rest of the silk flies in rings around her
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Veils.REACH in front). ctx.character / ctx.targetCharacter = both
-- people: the men of smoke copy the pose of the user, the silk follows the hands of the user and the body of the target. Without them a standing figure is used.
-- What the game does itself: play the movement, move both people, hide the user in smoke from Veils.TIMES.smoke.vanish to .show, turn the target (cloth: turns), damage.
local Build = require(script.Parent.Build)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
local Cuts = require(script.Parent.Cuts)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID, ONCE = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
local ALONG = Enum.ParticleOrientation.VelocityParallel
local FRONT = Enum.NormalId.Front
local TAU = math.pi * 2
local seg, smooth, plane = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane
local strip, streak, burst, ring, limbs, through = Marvels.tools.strip, Marvels.tools.streak, Marvels.tools.burst, Marvels.tools.ring, Marvels.tools.limbs, Marvels.tools.through
local streakCard = Cuts.tools.streakCard

local Veils = {}
Veils.LIFE = { smoke = 4.8, wind = 5.0, cloth = 5.1 }
Veils.REACH = { smoke = 3, wind = 4.6, cloth = 7 }
-- moments for the game. smoke: the user is gone, the target hits the man of smoke, the user is back (behind the target), the palm hits. wind: the three punches, he is lifted
-- (3.6 studs), the whirl opens, he lies. cloth: the silk leaves the hand, holds him, she pulls, he is free (`turns` turns in between), he sits down
Veils.TIMES = {
	smoke = { vanish = 0.42, men = 1.0, fake = 1.72, show = 2.02, hit = 2.62 },
	wind = { punches = { 0.50, 0.82, 1.16 }, lift = 1.42, open = 2.80, lands = 3.42 },
	cloth = { cast = 0.16, tight = 0.92, pull = 2.02, free = 2.86, turns = 3.4, falls = 4.12 },
}

type Frame = (number, number, number) -> Vector3 -- ahead, up, to the right (studs, counted from the feet of the user)
type Limb = { name: string, size: Vector3, at: () -> CFrame }
type Stage = { k: number, at: Frame, there: Vector3, dir: Vector3, side: Vector3, phone: boolean, rng: Random, me: { Limb }, foe: { Limb }, ctx: any }

------------------------------------------------------------------------------------------------ tools
local function limb(list: { Limb }, name: string): Limb
	for _, l in list do
		if l.name == name then
			return l
		end
	end
	return list[1]
end
local function place(l: Limb): () -> Vector3
	return function(): Vector3
		return l.at().Position
	end
end
-- A ball of smoke that sinks into the ground is cut off in a straight line. `setFloor` remembers the height of the floor for a job,
-- `afloat` follows one ball through its life and gives back a higher start and a softer fall, so that its round edge always stays above the floor.
local floors: { [any]: number } = setmetatable({}, { __mode = "k" }) :: any
local function setFloor(job: Job, y: number)
	floors[job] = y
end
local function afloat(job: Job, p: Vector3, speed: Vector3, size: number, life: number, props: { [string]: any }): Vector3
	local y = floors[job]
	if not y or p.Y < y - 0.5 * size or p.Y - y > 1.6 * size or speed.Y > 16 then
		return p -- no floor known, or a ball high in the air
	end
	local pull: Vector3 = props.Acceleration
	local start, fall = p.Y - y, pull.Y
	for _ = 1, 10 do
		local h, v, need, dt = start, speed.Y, 0, life / 12
		for i = 0, 11 do
			local q = i / 12
			local reach = size * (0.42 + 0.22 * q) * math.min(0.92, 0.4 + 3 * q) -- half a picture is one Size, the ball fills 92 % of it
			need = math.max(need, reach - h)
			v = v * 0.5 ^ (props.Drag * dt) + fall * dt
			h += v * dt
		end
		if need < 0.02 then
			break
		end
		start += need * 0.55
		fall += need * 0.8 / (life * life)
	end
	props.Acceleration = v3(pull.X, fall, pull.Z)
	return v3(p.X, y + start, p.Z)
end
-- a ball of smoke with real depth. The light in the picture comes from the upper left, that is why it may only turn a little
local function cloud(job: Job, p: Vector3, at: number, n: number, size: number, life: number, speed: Vector3, more: { [string]: any }?)
	local quick = speed.Magnitude
	local props: { [string]: any } = { Name = "Smoke", EmissionDirection = FRONT, Lifetime = NumberRange.new(life * 0.8, life * 1.15), Speed = NumberRange.new(quick * 0.7, quick * 1.2), SpreadAngle = Vector2.new(24, 24), Drag = 2.6, Acceleration = v3(0, 0.8, 0), Rotation = NumberRange.new(-24, 24), RotSpeed = NumberRange.new(-9, 9), Color = Build.cs(WHITE), LightEmission = 0, LightInfluence = 0, Size = Build.ns({ 0, size * 0.42 }, { 0.25, size * 0.52 }, { 1, size * 0.64 }), Transparency = Build.ns({ 0, 0.02 }, { 0.6, 0.05 }, { 1, 0.5 }), FlipbookLayout = GRID, FlipbookMode = ONCE }
	if more then
		for key, value in more do
			props[key] = value
		end
	end
	p = afloat(job, p, speed, size, life, props)
	local home = Build.anchor(job.model, if quick > 0.01 then CFrame.lookAt(p, p + speed) else CFrame.new(p))
	burst(job, home, at, n, if (math.floor(p.X * 7 + p.Z * 13 + at * 31) % 2) == 0 then "veil_puff_a" else "veil_puff_b", props)
end
-- strokes of air that fly along a direction and fade
local function gusts(job: Job, p: Vector3, at: number, n: number, way: Vector3, spread: number, long: number, life: number, clear: number)
	local home = Build.anchor(job.model, CFrame.lookAt(p, p + way))
	home.Size = v3(1, 0.7, 0.5) * long * 0.5 -- not all out of one point, that looks like a fan
	burst(job, home, at, n, "gust_dash", { Name = "Gust", EmissionDirection = FRONT, Orientation = ALONG, Rotation = NumberRange.new(-90), Lifetime = NumberRange.new(life * 0.6, life), Speed = NumberRange.new(way.Magnitude * 0.6, way.Magnitude * 1.2), SpreadAngle = Vector2.new(spread, spread), Drag = 2.4, Size = Build.ns({ 0, long * 0.3 }, { 0.3, long }, { 1, long * 0.8 }), Color = Build.cs(WHITE), LightEmission = 0.1, Transparency = Build.ns({ 0, clear }, { 0.5, clear + 0.1 }, { 1, 1 }) })
end
-- remembers where a point was: past(0) = now, past(1) = `keep` seconds ago
local function memory(job: Job, from: number, stop: number, keep: number, read: () -> Vector3): (number) -> Vector3
	local log: { { t: number, p: Vector3 } } = {}
	Runner.every(job, function(j: Job): boolean?
		if j.t >= from then
			table.insert(log, 1, { t = j.t, p = read() })
			while #log > 2 and log[1].t - log[#log].t > keep * 1.3 do
				table.remove(log)
			end
		end
		return j.t > stop
	end)
	return function(u: number): Vector3
		if #log == 0 then
			return read()
		end
		local want = log[1].t - u * keep
		for i = 2, #log do
			if log[i].t <= want then
				local a, b = log[i - 1], log[i]
				return b.p:Lerp(a.p, if a.t > b.t then (want - b.t) / (a.t - b.t) else 0)
			end
		end
		return log[#log].p
	end
end

------------------------------------------------------------------------------------------------ smoke
local function smoke(job: Job, s: Stage)
	local k, at, dir, side, phone, rng = s.k, s.at, s.dir, s.side, s.phone, s.rng
	local T = Veils.TIMES.smoke
	local VANISH, MEN, FAKE, SHOW, HIT = T.vanish, T.men, T.fake, T.show, T.hit
	local ember = rgb(255, 178, 96)
	-- the ball: out of the hand, on the stones, a short warm crack of powder
	local ball = Build.part(job.model, CFrame.new(at(0.6, 4, 1.2)), v3(0.42, 0.42, 0.42) * k, { Shape = Enum.PartType.Ball, Color = Color3.fromRGB(52, 44, 66), Material = Enum.Material.SmoothPlastic, Transparency = 1 })
	Runner.every(job, function(j: Job): boolean?
		local u = seg(j.t, VANISH - 0.16, VANISH - 0.08)
		ball.Transparency = if j.t < VANISH - 0.18 or u >= 1 then 1 else 0
		ball.CFrame = CFrame.new(at(1.0, 3.6 - 3.4 * u * u, 1.3 - 0.5 * u))
		return u >= 1
	end)
	local spot = at(0.9, 0.3, 0.7)
	burst(job, Build.anchor(job.model, CFrame.new(spot)), VANISH - 0.08, 1, "glow_soft", { Name = "Powder", Lifetime = NumberRange.new(0.14), Speed = NumberRange.new(0), Color = Build.cs(ember), LightEmission = 0.9, Size = Build.ns(1.5 * k, 0.7 * k), Transparency = Build.ns(0.1, 1), ZOffset = 1 })
	burst(job, Build.anchor(job.model, CFrame.new(spot)), VANISH - 0.08, if phone then 7 else 16, "pixel", { Name = "Sparks", Orientation = ALONG, Lifetime = NumberRange.new(0.15, 0.4), Speed = NumberRange.new(8 * k, 22 * k), SpreadAngle = Vector2.new(75, 75), Drag = 2, Acceleration = v3(0, -40 * k, 0), Color = Build.cs({ 0, rgb(255, 240, 200) }, { 1, rgb(255, 130, 40) }), LightEmission = 0.8, Size = Build.ns(0.10 * k, 0.02 * k), Transparency = Build.ns(0) })
	-- the cloud: balls lie half in each other, first low, then as high as his head. It is there before the fist arrives
	local heap = { { 0, 1.0, 0.7, 4.0, 0 }, { -0.4, 2.7, 0.4, 4.3, 0.02 }, { -0.1, 4.2, 0.2, 3.7, 0.04 }, { -1.6, 1.3, 0.6, 3.6, 0.04 }, { 1.4, 0.9, 0.9, 3.0, 0.05 }, { -1.0, 3.6, -0.7, 3.8, 0.05 }, { 0.7, 2.2, -0.9, 3.6, 0.03 }, { -2.2, 2.6, -0.4, 3.2, 0.09 }, { -0.6, 5.3, -0.2, 2.6, 0.10 }, { -2.8, 0.9, 0.9, 3.0, 0.11 }, { 1.9, 0.7, -0.8, 2.8, 0.10 } }
	for i, h in heap do
		if not phone or i % 2 == 1 or i < 5 then
			cloud(job, at(h[1], h[2], h[3]), VANISH - 0.08 + 0.6 * h[5], 1, h[4] * k, if i % 3 == 0 then 1.15 else 0.78, (dir * h[1] * 0.7 + UP * 0.5 + side * h[3]) * k + v3(0.02, 0, 0), { ZOffset = 1.3 + 0.1 * i, SpreadAngle = Vector2.new(4, 4), Size = Build.ns({ 0, h[4] * 0.62 * k }, { 0.25, h[4] * 0.54 * k }, { 1, h[4] * 0.64 * k }) })
		end
	end
	-- on the floor it rolls away in a ring and stays: out of this fog the men will rise
	for i = 0, if phone then 6 else 13 do
		local a = i * 2.4 + 0.4
		local out = dir * math.cos(a) + side * math.sin(a)
		local size = rng:NextNumber(2.0, 3.0)
		cloud(job, at(0, 0.62, 0.3) + out * 1.1 * k, VANISH + 0.02 + 0.012 * i, 1, size * k, rng:NextNumber(1.7, 2.3), out * rng:NextNumber(9, 17) * k, { Acceleration = v3(0, 0.12, 0), SpreadAngle = Vector2.new(5, 5), Size = Build.ns({ 0, size * 0.24 * k }, { 0.2, size * 0.48 * k }, { 1, size * 0.62 * k }) })
	end
	local fogs = { plane(job, "veil_floor", 0, 0), plane(job, "veil_floor", 0, 0.1) }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < VANISH then
			return false
		end
		local open, gone = 1 - (1 - seg(t, VANISH, 1.5)) ^ 2.4, smooth(seg(t, HIT, HIT + 0.42))
		for i, fog in fogs do
			local wide = ((13 + 3 * i) * open + 15 * gone) * k
			fog(CFrame.new(at(1.2, 0.10 + 0.22 * i, 0.2)) * CFrame.Angles(0, (if i == 1 then 0.22 else -0.17) * t + i * 1.9, 0), wide, wide, WHITE, math.min(1, 0.22 + 0.10 * i + 0.8 * gone + 0.8 * (1 - seg(t, VANISH, VANISH + 0.25))))
		end
		return gone >= 1
	end)
	-- the fist goes through: a tunnel with two rolled edges, then his hands drag threads of smoke while he waves
	local cam = workspace.CurrentCamera
	local function curl(p: Vector3, way: Vector3, when: number, size: number, life: number)
		Runner.at(job, when, function()
			local right = if cam then cam.CFrame.RightVector else dir
			burst(job, Build.anchor(job.model, CFrame.new(p)), 0, 1, if way:Dot(right) >= 0 then "veil_curl" else "veil_curl_l", { Name = "Curl", Lifetime = NumberRange.new(life), Speed = NumberRange.new(0), Color = Build.cs(WHITE), LightEmission = 0, Size = Build.ns(size * 0.5 * k, size * 0.62 * k), Transparency = Build.ns({ 0, 0 }, { 0.8, 0.15 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE, ZOffset = 1.6 })
		end)
	end
	curl(at(-0.7, 3.4, 0.9), -dir, VANISH + 0.02, 5.4, 0.85)
	curl(at(-1.6, 2.2, 1.2), -dir, VANISH + 0.12, 3.6, 0.8)
	local right, left = place(limb(s.foe, "RightHand")), place(limb(s.foe, "LeftHand"))
	for i = 0, if phone then 4 else 11 do
		local when = VANISH + 0.05 + 0.065 * i
		Runner.at(job, when, function()
			for q, hand in { right, left } do
				if (i + q) % 2 == 0 then
					cloud(job, hand(), 0, 1, rng:NextNumber(1.0, 1.7) * k, 0.6, (UP * 1.5 + dir * rng:NextNumber(-3, 3)) * k, { ZOffset = 0.8, Transparency = Build.ns({ 0, 0.25 }, { 1, 0.9 }) })
				end
			end
		end)
	end
	-- the men: the pose of the user, taken over live, as pieces of smoke (trunk, head, arms and legs a little further apart than in life: that keeps the outline readable).
	-- They grow out of the fog and never stand quite still. The far arm and leg are darker, the eyes turn to the camera
	local hip = limb(s.me, "LowerTorso")
	type Bone = { a: Limb, b: Limb, wide: number, over: number, spread: number, draw: (Vector3, Vector3, number, Vector3, number, number, number, Color3) -> () }
	type Man = { at: Vector3, face: Vector3, from: number, falls: number, blow: Vector3, bones: { Bone }, eyes: any, veil: any }
	local BONES = { { "LowerTorso", "UpperTorso", 2.45, 0.25, 1 }, { "Head", "Head", 1.65, 0.6, 1 }, { "RightUpperArm", "RightUpperArm", 1.08, 0.4, 1.4 }, { "LeftUpperArm", "LeftUpperArm", 1.08, 0.4, 1.4 }, { "RightLowerArm", "RightHand", 1.02, 0.3, 1.45 }, { "LeftLowerArm", "LeftHand", 1.02, 0.3, 1.45 }, { "RightUpperLeg", "RightUpperLeg", 1.3, 0.4, 1.5 }, { "LeftUpperLeg", "LeftUpperLeg", 1.3, 0.4, 1.5 }, { "RightLowerLeg", "RightFoot", 1.25, 0.15, 1.7 }, { "LeftLowerLeg", "LeftFoot", 1.25, 0.15, 1.7 } }
	local function bones(z: number): { Bone }
		local out: { Bone } = {}
		for i, b in BONES do
			out[i] = { a = limb(s.me, b[1] :: string), b = limb(s.me, b[2] :: string), wide = b[3] :: number, over = b[4] :: number, spread = b[5] :: number, draw = streakCard(job, if i == 1 then "veil_trunk" elseif i == 2 then "veil_head" elseif i % 4 < 2 then "veil_limb_a" else "veil_limb_b", 0, z + (if i == 1 then 0 elseif i == 2 then 0.35 else 0.2)) }
		end
		return out
	end
	local ground = at(0, 0, 0).Y
	local function stand(): CFrame -- the place under the hips of the user, looking at the target
		local h = hip.at().Position
		local p = v3(h.X, ground, h.Z)
		return CFrame.lookAt(p, p + dir)
	end
	local dusk = rgb(148, 138, 186)
	local function limbsOfSmoke(m: Man, t: number, base: CFrame, rise: number, apart: number, clear: number)
		local own = stand()
		local eye: Vector3 = if cam then cam.CFrame.Position else at(0, 3, 20)
		local far = (base.Position - eye).Magnitude
		for i, b in m.bones do
			local lean = math.sin(i * 12.9898) * 43758.5453 % 1
			local function push(p: Vector3): Vector3
				local q = own:PointToObjectSpace(p)
				q = v3(q.X * b.spread, q.Y * rise, q.Z * (0.75 + 0.25 * b.spread))
				local h = q.Y / k
				q += v3(math.sin(t * 4.2 + h * 1.3), 0, math.cos(t * 3.4 + h)) * 0.045 * h * k
				return base:PointToWorldSpace(q) + m.blow * k * apart * (0.35 + 0.65 * lean) + (UP * math.sin(i * 1.7) * 2.2 + side * math.cos(i * 3.2) * 2.4) * k * apart
			end
			local up, low = b.a.at(), b.b.at()
			local head, foot = up * v3(0, b.a.size.Y * 0.5 + b.over * k, 0), low * v3(0, -b.b.size.Y * 0.5 - b.over * k, 0)
			if i == 1 then
				head, foot = b.b.at() * v3(0, b.b.size.Y * 0.5 + 0.35 * k, 0), b.a.at() * v3(0, -b.a.size.Y * 0.5 - 0.35 * k, 0)
			end
			local p0: Vector3, p1: Vector3 = push(head), push(foot)
			local near = math.clamp(0.5 + (far - ((p0 + p1) / 2 - eye).Magnitude) / (1.3 * k), 0, 1)
			b.draw(p0, p1, b.wide * k * (1 + 1.3 * apart), Vector3.zero, 0, 1, clear, if i == 2 then WHITE else dusk:Lerp(WHITE, 0.25 + 0.75 * near))
		end
	end
	local men: { Man } = {}
	local function man(p: Vector3, face: Vector3, from: number, falls: number, blow: Vector3)
		table.insert(men, { at = p, face = face.Unit, from = from, falls = falls, blow = blow, bones = bones(0.2), eyes = streakCard(job, "veil_eyes", 0.25, 1.4), veil = streakCard(job, "veil_thread", 0, 0.1) })
		for i = 0, if phone then 1 else 4 do -- a column of balls carries him up
			cloud(job, p + UP * (0.5 + 0.55 * i) * k + side * rng:NextNumber(-0.5, 0.5) * k, from - 0.08 + 0.055 * i, 1, (2.8 - 0.22 * i) * k, 0.62, UP * 5 * k, { Transparency = Build.ns({ 0, 0.1 }, { 0.5, 0.2 }, { 1, 1 }) })
		end
	end
	man(at(4.9, 0, 0.32), -dir, MEN, FAKE, dir * 9 + UP * 2)
	man(at(7.9, 0, -2.6), -dir + side * 0.45, MEN + 0.16, HIT + 0.10, dir * 13 + UP * 3)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local done = true
		for _, m in men do
			local rise, apart = 1 - (1 - seg(t, m.from, m.from + 0.42)) ^ 3, seg(t, m.falls, m.falls + 0.36)
			local on = t >= m.from and apart < 1
			local base = CFrame.lookAt(m.at, m.at + m.face)
			limbsOfSmoke(m, t, base, math.max(0.04, rise), 1 - (1 - apart) ^ 2, if on then math.clamp(0.02 + 0.9 * (1 - seg(t, m.from, m.from + 0.2)) + apart ^ 1.5, 0, 1) else 1)
			local own = stand()
			local skull = base * own:ToObjectSpace(limb(s.me, "Head").at())
			local eye = if cam then (cam.CFrame.Position - skull.Position).Unit else side
			local spot = skull.Position + skull.LookVector * 0.30 * k + eye * 0.75 * k + UP * 0.02 * k
			local open = (if (t * 1.3) % 1 > 0.94 then 0.2 else 1) * math.clamp(0.5 + 1.2 * skull.LookVector:Dot(eye), 0.5, 1)
			-- the picture lies along the beam, so the beam goes from top to bottom between the eyes
			m.eyes(spot + UP * 0.30 * k * open, spot - UP * 0.30 * k * open, 1.15 * k, Vector3.zero, 0, 1, if on and rise > 0.6 then math.clamp(1 - seg(t, m.from + 0.24, m.from + 0.36) + seg(t, m.falls - 0.02, m.falls + 0.05), 0, 1) else 1, WHITE)
			local neck = skull.Position - UP * 0.75 * k - skull.LookVector * 0.35 * k -- a long thread of smoke blows from his neck, like the scarf of the real one
			m.veil(neck - (skull.LookVector * (2.9 + 0.3 * math.sin(t * 5)) - UP * (0.5 + 0.35 * math.sin(t * 6.3 + 1))) * k * rise, neck, 1.5 * k, UP * 0.12 * math.sin(t * 7) * k, 0, 1, if on then math.clamp(0.05 + 1 - rise + apart * 2, 0, 1) else 1, WHITE)
			done = done and apart >= 1
		end
		return done
	end)
	-- the punch: his chest opens behind the fist, both sides roll up
	local chest = at(4.9, 3.3, 0.45)
	curl(chest + dir * 0.7 * k, dir, FAKE - 0.03, 6.4, 0.95)
	curl(chest + dir * 0.2 * k + UP * 1.0 * k, dir, FAKE + 0.03, 3.8, 0.8)
	for i = 0, if phone then 3 else 8 do
		local a = i * 2.4
		cloud(job, chest + (side * math.cos(a) + UP * math.sin(a)) * 0.6 * k, FAKE + 0.008 * i, 1, rng:NextNumber(1.5, 2.5) * k, rng:NextNumber(0.6, 1.0), (dir * rng:NextNumber(7, 14) + side * math.cos(a) * 5 + UP * math.sin(a) * 5) * k)
	end
	gusts(job, chest - dir * 0.5 * k, FAKE, if phone then 3 else 7, dir * 24 * k, 26, 2.6 * k, 0.28, 0.15)
	-- the real one: smoke runs together behind the man and gets a body
	local home = at(-3.7, 0, -0.5)
	for i = 0, if phone then 5 else 11 do
		local a = i * 2.4
		local from = home + (dir * math.cos(a) * 3.0 + side * math.sin(a) * 1.8 + UP * (0.7 + 0.42 * i)) * k
		cloud(job, from, SHOW - 0.36 + 0.02 * i, 1, rng:NextNumber(1.7, 2.6) * k, 0.62, (home + UP * 2.6 * k - from) * 2.2, { Drag = 0.5, Transparency = Build.ns({ 0, 0.55 }, { 0.3, 0.05 }, { 0.75, 0.1 }, { 1, 1 }) })
	end
	local born: Man = { at = home, face = dir, from = SHOW - 0.1, falls = 9, blow = -dir * 6, bones = bones(0.6), eyes = nil, veil = nil }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < SHOW - 0.1 then
			return false
		end
		local off = seg(t, SHOW + 0.14, SHOW + 0.42)
		limbsOfSmoke(born, t, stand(), 1, 0.55 * off * off, math.clamp(0.02 + 0.9 * (1 - seg(t, SHOW - 0.1, SHOW)) + off, 0, 1))
		return off >= 1
	end)
	-- the palm in the back: a push that empties the whole yard
	local palm = at(2.2, 3.25, 0.3)
	burst(job, Build.anchor(job.model, CFrame.new(palm)), HIT, 1, "glint_star4", { Name = "Hit", Lifetime = NumberRange.new(0.12), Speed = NumberRange.new(0), Rotation = NumberRange.new(12), Color = Build.cs(rgb(255, 236, 206)), LightEmission = 0.9, Size = Build.ns(3.0 * k, 1.2 * k), Transparency = Build.ns(0.05, 0.6), ZOffset = 2 })
	curl(palm + dir * 2.6 * k, dir, HIT + 0.02, 7.4, 0.9)
	local pressed = { plane(job, "ring_wind", 0.2, 1), plane(job, "ring_wind", 0.1, 0.8) }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		for i, r in pressed do
			local u = seg(t, HIT + 0.03 * (i - 1), HIT + 0.34 + 0.05 * i)
			local wide = (1.6 + 9.5 * (1 - (1 - u) ^ 3) * (0.72 + 0.28 * i)) * k
			local mid = palm + dir * (0.8 + 3.2 * u * i) * k
			r(CFrame.fromMatrix(mid, side, dir, side:Cross(dir)), wide, wide, WHITE, if t < HIT or u >= 1 then 1 else 0.05 + 0.95 * u ^ 1.6)
		end
		return t > HIT + 0.6
	end)
	for i = 0, if phone then 7 else 18 do
		local a = i * 2.4
		local out = (dir * (0.55 + 0.8 * math.abs(math.cos(a))) + side * math.sin(a) * 0.9 + UP * rng:NextNumber(0, 0.35)).Unit
		cloud(job, palm + (side * math.sin(a) * 1.4 + UP * (math.cos(a * 1.7) * 1.3 - 0.9)) * k, HIT + 0.006 * (i % 5), 1, rng:NextNumber(1.8, 3.2) * k, rng:NextNumber(0.55, 0.95), out * rng:NextNumber(20, 44) * k, { Drag = 3.4 })
	end
	gusts(job, palm, HIT, if phone then 5 else 14, dir * 46 * k, 20, 4.6 * k, 0.30, 0.1)
	gusts(job, at(1.5, 0.5, 0.3), HIT + 0.02, if phone then 2 else 5, dir * 34 * k, 34, 2.4 * k, 0.32, 0.5)
	ring(job, at(1.8, 0.14, 0.3), HIT + 0.02, "ring_wind", 2 * k, 15 * k, 0.5, WHITE, 0, 0.45)
	-- smoke hangs on the man who flies, dust where he comes down
	local back = place(limb(s.foe, "UpperTorso"))
	for i = 0, if phone then 5 else 12 do
		Runner.at(job, HIT + 0.05 + 0.042 * i, function()
			cloud(job, back() - dir * 0.7 * k, 0, 1, rng:NextNumber(1.2, 2.1) * k * (1 - 0.03 * i), 0.8, (dir * 5 + UP * rng:NextNumber(-1, 2)) * k, { Transparency = Build.ns({ 0, 0.1 }, { 1, 0.8 }) })
		end)
	end
	for i = 0, if phone then 3 else 8 do
		local a = i * 2.4
		Runner.at(job, HIT + 0.56 + 0.02 * i, function()
			local p = back()
			cloud(job, v3(p.X, at(0, 0.4, 0).Y, p.Z), 0, 1, rng:NextNumber(1.1, 2.0) * k, 0.8, (dir * (3 + 5 * math.cos(a)) + side * math.sin(a) * 7) * k, { Color = Build.cs(rgb(232, 214, 200)), Transparency = Build.ns({ 0, 0.25 }, { 1, 0.9 }) })
		end)
	end
	-- the last thread leaves the fingers
	local fingers = place(limb(s.me, "RightHand"))
	local thread = streakCard(job, "veil_thread", 0, 0.6)
	Runner.every(job, function(j: Job): boolean?
		local u = seg(j.t, 3.86, 4.75)
		local p = fingers() + UP * 0.35 * k
		thread(p, p + (UP * (0.3 + 2.9 * u) + dir * 0.25 * math.sin(j.t * 3)) * k, (0.35 + 0.55 * u) * k, dir * 0.05 * k, 0, 1, if u <= 0 then 1 else math.clamp(0.05 + (1 - seg(u, 0, 0.15)) + seg(u, 0.6, 1), 0, 1), WHITE)
		return u >= 1
	end)
	Screen.kick(job, VANISH, 0.5, 0.25, spot, 50 * k)
	Screen.kick(job, FAKE, 0.35, 0.2, chest, 50 * k)
	Screen.kick(job, HIT, 1.2, 0.4, palm, 70 * k)
end

------------------------------------------------------------------------------------------------ wind
local LEAF = { rgb(236, 96, 66), rgb(250, 176, 60), rgb(255, 214, 96), rgb(244, 128, 150), rgb(150, 190, 80), rgb(255, 236, 214) }
local function wind(job: Job, s: Stage)
	local k, at, there, dir, side, phone, rng = s.k, s.at, s.there, s.dir, s.side, s.phone, s.rng
	local T = Veils.TIMES.wind
	local LIFT, OPEN, LANDS = T.lift, T.open, T.lands
	local fist, palmR, palmL = place(limb(s.foe, "RightHand")), place(limb(s.me, "RightHand")), place(limb(s.me, "LeftHand"))
	local body = place(limb(s.foe, "LowerTorso"))
	local BORN = LIFT - 0.22
	-- 1. every punch is led past her: a stroke of air lies along his fist and bends away at her hand
	local trails = memory(job, 0, 1.6, 0.20, fist)
	local home = Build.anchor(job.model, CFrame.new(at(2, 3, 0)))
	local tail = streak(job, home, "gust_band", 0.3, 3)
	local WAYS = { -- where the air of each punch goes: over her head, under her arm, and the third one all the way round and back under his feet
		{ { 0, 2.6, 3.9, 0.9 }, { 0.09, 0.9, 5.7, 1.2 }, { 0.20, -1.5, 5.6, 1.2 }, { 0.34, -2.9, 3.6, 1.0 }, { 0.52, -3.2, 1.6, 0.8 } },
		{ { 0, 2.6, 3.8, 1.0 }, { 0.09, 1.1, 2.2, 1.5 }, { 0.20, -1.3, 1.5, 1.4 }, { 0.32, -3.0, 3.0, 1.1 }, { 0.44, -2.2, 5.6, 0.9 }, { 0.58, 0.2, 6.6, 0.8 } },
		{ { 0, 2.6, 3.9, 1.0 }, { 0.09, 0.7, 5.8, 1.3 }, { 0.18, -1.9, 5.4, 1.4 }, { 0.27, -2.9, 2.6, 1.3 }, { 0.36, -0.9, 0.6, 1.4 }, { 0.46, 2.4, 0.4, 1.5 }, { 0.60, 5.2, 0.5, 0.6 } },
	}
	for i, h in T.punches do
		for q = 1, if phone then 1 else 3 do
			local way = through(at, WAYS[i])
			local line = streak(job, home, "gust_band", 0.15, if phone then 5 else 8)
			local last = WAYS[i][#WAYS[i]][1]
			local off = ({ 0, 0.32, -0.26 })[q] * k
			Runner.every(job, function(j: Job): boolean?
				local t = j.t - h + 0.03 - 0.03 * (q - 1)
				local u = seg(t, 0, last + 0.16)
				line(function(x: number): Vector3
					local w = math.clamp(t - x * (0.24 - 0.04 * q), 0, last)
					return way(w) + (UP * off + side * off * 0.8) * (0.6 + w)
				end, (({ 1.1, 0.6, 0.5 })[q] + 0.18 * i) * k, WHITE, if u <= 0 or u >= 1 then 1 else 0.02 + 0.98 * seg(u, 0.6, 1) ^ 1.3)
				return u >= 1
			end)
		end
	end
	Runner.every(job, function(j: Job): boolean?
		local near = 0
		for _, h in T.punches do
			near = math.max(near, 1 - math.abs(j.t - h - 0.02) / 0.15)
		end
		tail(trails, 0.9 * k, WHITE, 1 - 0.85 * smooth(math.max(0, near)))
		return j.t > 1.7
	end)
	for i, h in T.punches do
		local hand = if i == 2 then palmL else palmR
		Runner.at(job, h, function()
			local p = hand()
			gusts(job, p, 0, if phone then 2 else 4, (side * (if i == 2 then 14 else -14) - dir * 9) * k, 20, 2.0 * k, 0.26, 0.1)
			burst(job, Build.anchor(job.model, CFrame.new(p)), 0, 1, "ring_wind", { Name = "Touch", Lifetime = NumberRange.new(0.26), Speed = NumberRange.new(0), Rotation = NumberRange.new(90 * i), Color = Build.cs(WHITE), LightEmission = 0.3, Size = Build.ns(0.4 * k, (1.0 + 0.25 * i) * k), Transparency = Build.ns(0.1, 1), ZOffset = 1 })
		end)
		gusts(job, at(1, 0.4, 0), h + 0.03, if phone then 2 else 5, (dir * 15 + side * (if i == 2 then 8 else -8)) * k, 30, 2.4 * k, 0.45, 0.35)
	end
	-- 2. the whirl: a hollow funnel, three storeys of eight strips, two layers that lean against each other. The side towards the camera is clear, so the man stays visible
	local function mid(t: number): Vector3
		local b = body()
		local flat = v3(b.X, there.Y, b.Z)
		return there:Lerp(flat, 0.35 * seg(t, LIFT, LIFT + 0.4)) + (dir * math.sin(t * 2.3) + side * math.cos(t * 1.9)) * 0.22 * k + dir * 3.2 * seg(t, OPEN, OPEN + 0.5) * k
	end
	local function radius(h: number, t: number): number -- h 0..1
		local open = 1 - (1 - seg(t, BORN, LIFT + 0.36)) ^ 2
		local loose = seg(t, OPEN - 0.02, OPEN + 0.5)
		return (0.95 + 2.45 * h ^ 1.35 + 0.20 * math.sin(h * 10 - t * 8) + 0.12 * math.sin(h * 23 + t * 11) * h) * (0.35 + 0.65 * open) * (1 + 1.6 * loose * (2 - loose)) * k
	end
	local TALL = 9.6 * k
	local function bow(h: number, t: number): Vector3 -- its axis is never straight
		return (dir * math.sin(t * 3.1 - h * 3.4) + side * 0.7 * math.cos(t * 2.6 - h * 2.8)) * 0.62 * h * k
	end
	local SECTORS, STOREYS = if phone then 6 else 8, if phone then 3 else 5
	type Wall = { draw: any, i: number, j: number, layer: number }
	local walls: { Wall } = {}
	for layer = 1, if phone then 1 else 2 do
		for i = 1, SECTORS do
			for j = 1, STOREYS do
				table.insert(walls, { draw = (strip(home, "gust_wall", 0.12, 0, { TextureSpeed = if layer == 1 then 0.9 else 1.6, Segments = 5 })), i = i, j = j, layer = layer })
			end
		end
	end
	local cam = workspace.CurrentCamera
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if t < BORN then
			return false
		end
		local tall = 1 - (1 - seg(t, BORN, LIFT + 0.30)) ^ 2
		local gone = seg(t, OPEN, OPEN + 0.42)
		local m = mid(t)
		local look = if cam then (cam.CFrame.Position - m) * v3(1, 0, 1) else side
		look = look.Unit
		for _, w in walls do
			local h0, h1 = (w.j - 1) / STOREYS, w.j / STOREYS
			local spin = -(if w.layer == 1 then 5.2 else 7.4) * t - 0.7 * h0 * w.layer
			local a0, a1 = TAU * (w.i - 1) / SECTORS + spin, TAU * w.i / SECTORS + spin
			local function p(a: number, h: number): Vector3
				local r = radius(h, t) * (if w.layer == 1 then 1 else 0.70)
				return m + bow(h, t) + dir * math.cos(a) * r + side * math.sin(a) * r + UP * h * TALL * tall
			end
			local e0, e1, f0, f1 = p(a0, h0), p(a1, h0), p(a0, h1), p(a1, h1)
			local c0, c1 = (e0 + f0) / 2, (e1 + f1) / 2
			local r = radius((h0 + h1) / 2, t)
			local bend = 4 / 3 * math.tan((a1 - a0) / 4) * r
			local x0, x1 = -dir * math.sin(a0) + side * math.cos(a0), -dir * math.sin(a1) + side * math.cos(a1)
			local toward = ((c0 + c1) / 2 - m) * v3(1, 0, 1)
			local front = (toward.Unit):Dot(look)
			local clear = (if front > 0 then 0.04 + 0.24 * front else 0) + 0.12 * (w.layer - 1) + 0.32 * h0 ^ 1.4
			local lit = math.clamp(0.5 + 0.5 * (toward.Unit):Dot((side * 0.6 - dir * 0.8).Unit), 0, 1) -- one side of the funnel lies in the light, the other in the shade
			local tone = rgb(88, 128, 158):Lerp(WHITE, lit):Lerp(rgb(206, 176, 122), 0.85 * (1 - h0) ^ 2.2)
			w.draw(c0, x0, (f0 - e0) * 1.12, c1, x1, (f1 - e1) * 1.12, bend, bend, tone, math.clamp(clear + gone * 1.2 + 0.7 * (1 - seg(t, BORN, BORN + 0.25)), 0, 1))
		end
		return gone >= 1
	end)
	-- the strokes on it come last: long lines that climb around the funnel
	for i = 1, if phone then 4 else 9 do
		local line = streak(job, home, "gust_band", 0.4, if phone then 5 else 7)
		local from, speed, low = BORN + 0.05 + 0.14 * ((i * 5) % 9), 0.95 + 0.25 * (i % 3), 0.05 + 0.07 * (i % 5)
		Runner.every(job, function(j: Job): boolean?
			local t = j.t
			if t < from then
				line(function(): Vector3
					return there
				end, 0, WHITE, 1)
				return false
			end
			local loose = seg(t, OPEN, OPEN + 0.45)
			local cycle = ((t - from) * speed) % 1
			local m = mid(t)
			line(function(x: number): Vector3
				local v = math.max(0, cycle - x * 0.42)
				local h = low + (0.95 - low) * v
				local a = -(i * 2.4 + 13 * v + 2.2 * (t - from))
				local r = radius(h, t) * 1.06
				return m + bow(h, t) + dir * math.cos(a) * r + side * math.sin(a) * r + UP * h * TALL
			end, (0.62 + 0.16 * (i % 3)) * k, WHITE, math.clamp(0.02 + (1 - seg(cycle, 0, 0.12)) + seg(cycle, 0.78, 1) + loose, 0, 1))
			return loose >= 1
		end)
	end
	-- dust at its foot, and the grass strokes that run towards it before it stands
	local skirts = { plane(job, "gust_skirt", 0, 0), plane(job, "gust_skirt", 0, 0.2) }
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local open, gone = 1 - (1 - seg(t, BORN - 0.1, LIFT + 0.4)) ^ 2, seg(t, OPEN, OPEN + 0.55)
		for i, dust in skirts do
			local wide = (4.2 + 1.8 * i) * (0.3 + 0.7 * open) * (1 + 1.2 * gone) * k
			dust(CFrame.new(mid(t) + UP * (0.14 + 0.30 * (i - 1)) * k) * CFrame.Angles(0, (8 - 2.4 * i) * t, 0), wide, wide, WHITE, math.clamp(0.10 + 0.2 * (i - 1) + (1 - open) + gone, 0, 1))
		end
		return gone >= 1
	end)
	for i = 0, if phone then 5 else 13 do
		local a = i * 2.4
		local out = dir * math.cos(a) + side * math.sin(a)
		gusts(job, there + out * 5.4 * k + UP * 0.35 * k, BORN - 0.06 + 0.02 * i, 1, (-out + (dir * -math.sin(a) + side * math.cos(a)) * -0.8) * 20 * k, 6, 2.6 * k, 0.36, 0.15)
	end
	for i = 0, if phone then 6 else 15 do
		burst(job, Build.anchor(job.model, CFrame.new(there + UP * 0.5 * k)), LIFT - 0.05 + 0.085 * i, if phone then 1 else 3, "flip_puff_4x4", { Name = "Dust", Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(4 * k, 9 * k), SpreadAngle = Vector2.new(80, 80), Drag = 2, Acceleration = v3(0, 5 * k, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120), Color = Build.cs(rgb(226, 208, 168)), LightEmission = 0, LightInfluence = 0.5, Size = Build.ns(0.4 * k, 1.5 * k), Transparency = Build.ns({ 0, 0.35 }, { 1, 1 }), FlipbookLayout = GRID, FlipbookMode = ONCE })
	end
	-- 3. leaves and petals: they are what makes air visible. Each lies on the meadow, is pushed by the punches, sucked in, carried up, thrown out ahead and rocks down
	local cardOf: { any } = {}
	local N = if phone then 20 else 72
	for i = 1, N do
		local a = i * 2.39996
		local far = 2.0 + 6.0 * math.sqrt(i / N)
		local start = there + (dir * math.cos(a) * far + side * math.sin(a) * far * 0.72) * k + UP * 0.12 * k
		cardOf[i] = { draw = plane(job, if i % 3 == 0 then "petal" else "leaf", 0, 0.1), start = start, a = a, in_ = BORN + 0.02 * far + 0.4 * rng:NextNumber(), tone = LEAF[(i * 7) % #LEAF + 1], size = rng:NextNumber(0.5, 0.85) * k, up = rng:NextNumber(0.7, 1.5), r = rng:NextNumber(0.85, 1.5), v = rng:NextNumber(0.75, 1.25), phase = rng:NextNumber(0, TAU), fall = nil :: any }
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		for i, l in cardOf do
			local p: Vector3
			local turn = CFrame.identity
			if t < l.in_ then
				local shake = 0
				for _, h in T.punches do
					shake += math.max(0, 1 - math.abs(t - h - 0.12) / 0.14)
				end
				p = l.start + (UP * 0.32 * shake + dir * 0.35 * shake) * k
				turn = CFrame.Angles(0.5 * shake, l.phase + 0.3 * shake, 0.3 * shake)
			elseif t < OPEN + 0.04 * (i % 5) then
				local u = t - l.in_
				local h = math.min(1.06, 0.02 + 0.52 * l.up * math.max(0, u - 0.12) ^ 1.15)
				if h >= 1.05 then
					h = 0.72 + 0.33 * math.abs(((u * 0.8 + l.phase) % 2) - 1)
				end
				local pull = 1 - (1 - seg(u, 0, 0.42)) ^ 2
				local swirl = l.a - (2.2 * u + 5.6 * u * u / (0.6 + u)) * l.v
				local m = mid(t)
				local r = radius(h, t) * l.r
				local o = (l.start - m) * v3(1, 0, 1)
				local rr = o.Magnitude + (r - o.Magnitude) * pull
				p = m + bow(h, t) + (dir * math.cos(swirl) + side * math.sin(swirl)) * rr + UP * (0.15 * k + h * TALL * 0.95)
				turn = CFrame.Angles(t * 7 * l.v + l.phase, t * 5, l.phase + t * 3)
				l.last, l.before = p, l.last
				l.t0 = t
			else
				if not l.fall then -- let go: outwards, mostly ahead, then down in swings
					local m = mid(t)
					local o = ((l.last or l.start) - m) * v3(1, 0, 1)
					o = if o.Magnitude > 0.1 then o.Unit else dir
					l.fall = { p = l.last or l.start, v = (dir * rng:NextNumber(5, 17) + o * rng:NextNumber(4, 9) + side * rng:NextNumber(-3, 3) + UP * rng:NextNumber(1, 6)) * k }
				end
				local u = t - (l.t0 or OPEN)
				local g = (1 - math.exp(-1.7 * u)) / 1.7
				local swing = math.sin(u * 3.4 + l.phase)
				p = l.fall.p + l.fall.v * g + (dir * swing * 0.55 + side * math.cos(u * 2.6 + l.phase) * 0.4 - UP * 2.3 * u * u / (0.45 + u) * (0.8 + 0.3 * l.v)) * k * seg(u, 0, 0.5)
				turn = CFrame.Angles(0.9 * swing, l.phase + u * 0.8, 0.6 * math.cos(u * 3.4 + l.phase))
				if p.Y < there.Y + 0.14 * k then
					p = v3(p.X, there.Y + 0.14 * k, p.Z)
					turn = CFrame.Angles(0, l.phase, 0)
				end
			end
			l.draw(CFrame.new(p) * turn, l.size * 0.72, l.size, l.tone, seg(t, Veils.LIFE.wind - 0.6, Veils.LIFE.wind - 0.05))
		end
		return t > Veils.LIFE.wind
	end)
	-- one of them lies down in her open hand
	local last = plane(job, "leaf", 0, 0.3)
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local u = seg(t, 3.05, 4.25)
		local p = palmR() + UP * 0.34 * k
		local high = 1 - u
		local swing = math.sin(u * 11) * high
		last(CFrame.new(p + (UP * 5.2 * high ^ 1.2 + dir * (1.5 * swing + 0.8 * high) + side * 0.7 * math.cos(u * 9) * high) * k) * CFrame.Angles(0.9 * swing, 0.8 + 2 * high, 0.8 * swing), 0.44 * k, 0.62 * k, LEAF[1], if t < 3.05 then 1 else math.max(1 - seg(t, 3.05, 3.2), seg(t, Veils.LIFE.wind - 0.4, Veils.LIFE.wind)))
		return t > Veils.LIFE.wind
	end)
	-- 4. it opens: everything goes the same way as the man
	local up = there + UP * 4.6 * k
	gusts(job, up, OPEN, if phone then 6 else 16, (dir * 40 - UP * 6) * k, 16, 5.0 * k, 0.42, 0.05)
	gusts(job, there + UP * 1.0 * k, OPEN + 0.05, if phone then 4 else 9, dir * 30 * k, 40, 3.4 * k, 0.5, 0.2)
	ring(job, there + UP * 0.16 * k, OPEN + 0.03, "ring_wind", 3 * k, 15 * k, 0.5, WHITE, 0.1, 0.4)
	Runner.at(job, OPEN + 0.1, function()
		local wake = memory(job, 0, LANDS + 0.2, 0.32, body)
		local w1, w2 = streak(job, home, "gust_band", 0.35, 4), streak(job, home, "gust_band", 0.35, 4)
		Runner.every(job, function(j: Job): boolean?
			local off = math.max(1 - seg(j.t, OPEN + 0.12, OPEN + 0.22), seg(j.t, LANDS - 0.05, LANDS + 0.22))
			w1(function(x: number): Vector3
				return wake(x) + UP * (0.8 + 0.3 * math.sin(x * 5)) * k
			end, 0.9 * k, WHITE, 0.1 + 0.9 * off)
			w2(function(x: number): Vector3
				return wake(x) + (side * 0.8 - UP * 0.5 * math.cos(x * 4)) * k
			end, 0.6 * k, WHITE, 0.2 + 0.8 * off)
			return j.t > LANDS + 0.25
		end)
	end)
	Runner.at(job, LANDS, function()
		local p = body()
		local floor = v3(p.X, there.Y + 0.3 * k, p.Z)
		for i = 0, if phone then 4 else 11 do
			local a = i * 2.4
			cloud(job, floor, 0, 1, rng:NextNumber(1.0, 2.0) * k, 0.8, (dir * (4 + 6 * math.cos(a)) + side * math.sin(a) * 9 + UP) * k, { Color = Build.cs(rgb(238, 220, 178)), Transparency = Build.ns({ 0, 0.2 }, { 1, 0.9 }) })
		end
		ring(job, floor, 0, "ring_wind", 1 * k, 11 * k, 0.5, rgb(255, 246, 222), 0.1, 0.3)
	end)
	Screen.kick(job, LIFT, 0.5, 0.5, there, 60 * k)
	Screen.kick(job, OPEN + 0.02, 0.8, 0.35, there, 60 * k)
	Screen.kick(job, LANDS, 0.7, 0.3, there + dir * 6 * k, 60 * k)
end

------------------------------------------------------------------------------------------------ cloth
local function cloth(job: Job, s: Stage)
	local k, at, dir, side, phone, rng = s.k, s.at, s.dir, s.side, s.phone, s.rng
	local T = Veils.TIMES.cloth
	local CAST, TIGHT, PULL, FREE = T.cast, T.tight, T.pull, T.free
	local gold = rgb(255, 208, 110)
	local handR = place(limb(s.me, "RightHand"))
	local hip, him = place(limb(s.me, "LowerTorso")), place(limb(s.foe, "UpperTorso"))
	local floor = at(0, 0, 0).Y
	-- the silk is a rope of points. `u` = studs from the hand (+ = towards the end that flies, - = the part that lies around her). Every point has a place where it wants
	-- to be; it follows with a delay, and neighbours keep their distance. That gives the lag, the waves and the soft stops
	local STEP = 1.16 * k -- one picture per piece
	local FRONTS, BACKS = 25, 9 -- 25 pieces go out, 9 stay with her
	if phone then
		STEP, FRONTS, BACKS = 1.75 * k, 17, 6
	end
	local WIDE = 1.12 * k
	local TOTAL = FRONTS * STEP -- length in front of the hand while he is held
	local R = 1.22 * k -- around the man
	local points: { Vector3 } = {}
	local first = -BACKS
	local count = FRONTS + BACKS + 1

	-- how much silk is in front of the hand, how far the fold has run, how much is wound round him
	local function front(t: number): number
		return if t < PULL then TOTAL else TOTAL + (4.4 * k - TOTAL) * smooth(seg(t, PULL + 0.06, FREE + 0.12)) ^ 0.9
	end
	local function strain(t: number): number -- 0..1, she pulls and he strains back
		return math.max(seg(t, TIGHT - 0.10, TIGHT) * (1 - 0.55 * smooth(seg(t, 1.12, 1.38))), smooth(seg(t, 1.42, 1.60))) * (1 - 0.35 * smooth(seg(t, 1.68, 1.86)))
	end
	-- rings around her: the silk flies like a halo, low in front of her, high behind her
	local function halo(b: number, t: number): Vector3
		local wild = smooth(seg(t, PULL - 0.1, PULL + 0.35)) * (1 - smooth(seg(t, FREE + 0.1, FREE + 0.9)))
		local turn = 0.55 * t + 7.2 * smooth(seg(t, PULL, FREE + 0.25))
		local r = (1.70 + 0.09 * b / k + 0.75 * wild) * k
		local a = -b / (r * 1.05) + turn - 1.1
		local h = hip()
		local low = math.cos(a) * -dir + math.sin(a) * side
		local toward = math.sin(a) -- + = on the right side of her
		return v3(h.X, floor, h.Z) + low * r + UP * (3.25 - 0.95 * toward * (1 - 0.6 * wild) - 0.075 * b / k * (1 - 0.8 * wild) + 0.22 * math.sin(t * 2.6 - b * 0.55 / k)) * k
	end
	-- where a point u studs in front of the hand lies on the way hand -> man -> round and round him
	local function path(u: number, t: number, hand: Vector3, m: Vector3, wound: number): (Vector3, boolean)
		local to = v3(m.X, 0, m.Z) - v3(hand.X, 0, hand.Z)
		local ahead = to.Unit
		local cross = ahead:Cross(UP) -- to the right
		local touch = v3(m.X, floor + 3.05 * k, m.Z) + cross * R
		local long = (touch - hand).Magnitude
		if u <= long then
			local q = math.max(0, u / long)
			local line = hand:Lerp(touch, q)
			local loose = 1 - strain(t)
			local swing = math.sin(q * math.pi)
			line -= UP * swing * (0.10 + 0.95 * loose) * k
			line += UP * math.sin(q * 9.5 - t * 15) * 0.26 * loose * swing * k + UP * math.sin(t * 90 + q * 6) * 0.035 * strain(t) * swing * k
			return line, false
		end
		local a = (u - long) / R
		local turns = math.max(1, wound / R)
		local h = 3.05 + 0.95 * math.sin(math.clamp(a / turns, 0, 1) * 4.7) - 0.75 * math.clamp(a / turns, 0, 1)
		local r = R * (1 + 0.006 * a)
		return v3(m.X, floor + h * k, m.Z) + ahead * math.sin(a) * r + cross * math.cos(a) * r, true
	end
	local function goal(i: number, t: number): (Vector3, number) -- place, how firmly it is held there
		local hand = handR()
		local f = front(t)
		local u = i * STEP -- counted from the end: the silk slides through the hand when he is spun out
		local x = u - (TOTAL - f)
		if x <= 0 then
			local b = -x
			local p = halo(b, t)
			return hand:Lerp(p, smooth(math.min(1, b / (2.4 * k)))), if b < 0.6 * k then 40 else 11
		end
		local m = him()
		if t < CAST then -- rests: the whole front part is still in the rings
			local p = halo(x + 0.0, t) + UP * 0.35 * k
			return hand:Lerp(p, smooth(math.min(1, x / (2.4 * k)))), 11
		end
		if t < TIGHT + 0.02 then -- the fold runs out, the part behind it is still on its way (a whip)
			local run = TOTAL * (0.02 + 0.98 * smooth(seg(t, CAST, TIGHT)) ^ 0.82)
			if x <= run then
				local p, wound = path(x, t, hand, m, TOTAL)
				return p, if wound then 60 else 34
			end
			local back = 2 * run - x
			if back > 0 then
				local p, wound = path(back, t, hand, m, TOTAL)
				local lift = math.min(1, (x - run) / (1.6 * k))
				if wound then
					local o = (p - m) * v3(1, 0, 1)
					return p + o.Unit * 0.85 * lift * k + UP * 0.9 * lift * k, 30
				end
				return p + UP * (1.15 * lift + 0.35 * math.sin(back * 1.1 / k + t * 9)) * k, 24
			end
			local p = halo(-back, t) + UP * 0.35 * k
			return hand:Lerp(p, smooth(math.min(1, -back / (2.4 * k)))) + UP * 1.1 * k * (1 - math.min(1, -back / (3 * k))), 13
		end
		if t < FREE + 0.02 then
			local p, wound = path(x, t, hand, m, math.max(R, f - 5 * k))
			if wound and t > PULL then
				local o = (p - m) * v3(1, 0, 1)
				p += o.Unit * (0.10 + 0.25 * seg(t, PULL + 0.3, FREE)) * k
			end
			return p, if wound then 46 else 40
		end
		-- free: the end swings up in a wide bow and comes home to her
		local u2 = seg(t, FREE, FREE + 1.1)
		local bow = hand + (dir * (x * (0.95 - 1.15 * u2)) + UP * (x * (0.15 + 1.1 * u2 * (1 - u2) * 2) - 0.3 * x * u2) + side * 0.35 * x * u2) + UP * math.sin(x * 0.9 / k - t * 7) * 0.32 * k
		return bow, 9
	end

	local home = Build.anchor(job.model, CFrame.new(at(3, 3, 0)))
	type Piece = { face: any, back: any }
	local pieces: { Piece } = {}
	for n = 1, count - 1 do
		local ending = n == count - 1
		local props = { Segments = if phone then 4 else 6, LightInfluence = 0 }
		pieces[n] = { face = (strip(home, if ending then "silk_end" else "silk_face", 0, 0.1, props)), back = (strip(home, if ending then "silk_end_back" else "silk_back", 0, 0.1, props)) }
	end
	local tailFace, tailBack = (strip(home, "silk_end", 0, 0.1, { Segments = 6, LightInfluence = 0 })), (strip(home, "silk_end_back", 0, 0.1, { Segments = 6, LightInfluence = 0 }))
	local cam = workspace.CurrentCamera
	local SUN = (UP * 0.8 - dir * 0.35 + side * 0.5).Unit
	local clock = 0
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		if #points == 0 then
			for n = 1, count do
				points[n] = handR() + UP * 0.01 * n -- it shoots out of the hand
			end
			clock = t
		end
		while clock < t do -- small steps, so it looks the same with 30 and with 144 pictures a second
			local dt = math.min(1 / 90, t - clock)
			clock += dt
			if dt < 1e-5 then
				break
			end
			for n = 1, count do
				local g, firm = goal(first + n - 1, clock)
				local p = points[n]:Lerp(g, 1 - math.exp(-firm * dt * 2.2))
				points[n] = v3(p.X, math.max(p.Y, floor + WIDE * 0.6), p.Z) -- silk lies on the ground, not in it
			end
			for _ = 1, 2 do
				for n = 1, count - 1 do
					local d = points[n + 1] - points[n]
					local l = d.Magnitude
					if l > STEP * 1.08 then
						local fix = d * (0.5 * (l - STEP * 1.08) / l)
						points[n] += fix
						points[n + 1] -= fix
					end
				end
			end
		end
		local eye = if cam then cam.CFrame.Position else at(0, 4, 20)
		local off = seg(t, Veils.LIFE.cloth - 0.45, Veils.LIFE.cloth)
		local m = him()
		local wides: { Vector3 }, ways: { Vector3 } = {}, {}
		for n = 1, count do
			local a, b = points[math.max(1, n - 1)], points[math.min(count, n + 1)]
			local way = if (b - a).Magnitude > 1e-3 then (b - a) else dir
			ways[n] = way * (if n == 1 or n == count then 1 else 0.5)
			local x = way.Unit
			local o = (points[n] - m) * v3(1, 0, 1)
			local held = o.Magnitude < R * 1.35
			local want = UP + (if held then Vector3.zero else (dir * math.sin(n * 0.55 + t * 2.4) + side * math.cos(n * 0.43 - t * 2.1)) * 0.55)
			local w = want - x * want:Dot(x)
			w = if w.Magnitude > 0.05 then w.Unit else x:Cross(side).Unit
			wides[n] = w * WIDE * (if held then 0.94 else 1)
		end
		for n, piece in pieces do
			local p0, p1 = points[n], points[n + 1]
			local x = (p1 - p0)
			local flat = x:Cross(wides[n] + wides[n + 1])
			flat = if flat.Magnitude > 1e-4 then flat.Unit else side
			local seen = (eye - (p0 + p1) / 2).Unit
			local toEye = flat:Dot(seen)
			local lit = flat * (if toEye >= 0 then 1 else -1) -- the side that the camera sees
			local sun = math.max(0, lit:Dot(SUN))
			local gleam = math.max(0, lit:Dot((SUN + seen).Unit)) ^ 14
			local bright = 0.56 + 0.34 * sun + 0.22 * gleam
			local tone = Color3.new(math.min(1, bright), math.min(1, bright * 0.99), math.min(1, bright * (0.98 - 0.05 * sun)))
			local c = math.min(1, off)
			local third0, third1 = ways[n].Magnitude / 3, ways[n + 1].Magnitude / 3
			piece.face(p0, ways[n], wides[n], p1, ways[n + 1], wides[n + 1], third0, third1, tone, if toEye >= 0 then c else 1)
			piece.back(p0, ways[n], wides[n], p1, ways[n + 1], wides[n + 1], third0, third1, tone, if toEye >= 0 then 1 else c)
			if n == 1 then -- the other end, with its own fringe
				local q = p0 - ways[1].Unit * STEP
				tailFace(p0, -ways[1], wides[1], q, -ways[1] - UP * 0.4, wides[1], 0.3 * k, 0.3 * k, tone, if toEye >= 0 then c else 1)
				tailBack(p0, -ways[1], wides[1], q, -ways[1] - UP * 0.4, wides[1], 0.3 * k, 0.3 * k, tone, if toEye >= 0 then 1 else c)
			end
		end
		return off >= 1
	end)

	-- the end cracks like a whip when it arrives: a puff of dye out of the cloth and a few golden threads
	local function shake(when: number, n: number, size: number, tone: Color3)
		Runner.at(job, when, function()
			local m = him()
			for i = 1, if phone then math.ceil(n / 2) else n do
				local a = i * 2.4
				local out = dir * math.cos(a) + side * math.sin(a)
				cloud(job, m + out * 1.2 * k + UP * rng:NextNumber(-0.9, 0.7) * k, 0, 1, rng:NextNumber(0.6, 1.1) * size * k, 0.55, out * 6 * k, { Color = Build.cs(tone), Transparency = Build.ns({ 0, 0.5 }, { 1, 0.97 }) })
			end
		end)
	end
	shake(TIGHT, 9, 1.1, rgb(255, 236, 228))
	shake(1.60, 5, 0.9, rgb(255, 236, 228))
	Runner.at(job, TIGHT, function()
		local m = him()
		local spot = Build.anchor(job.model, CFrame.new(m))
		burst(job, spot, 0, if phone then 8 else 20, "pixel", { Name = "Threads", Orientation = ALONG, Lifetime = NumberRange.new(0.25, 0.6), Speed = NumberRange.new(7 * k, 20 * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Acceleration = v3(0, -16 * k, 0), Color = Build.cs(gold), LightEmission = 0.5, Size = Build.ns(0.09 * k, 0.03 * k), Transparency = Build.ns(0, 0.3) })
		ring(job, m - UP * 0.4 * k, 0, "ring_wind", 2 * k, 9 * k, 0.34, rgb(255, 236, 220), 0.2, 0.2)
	end)
	gusts(job, at(1.4, 3.4, 1.4), CAST + 0.02, if phone then 2 else 4, (dir * 30 + UP * 2) * k, 7, 3.0 * k, 0.20, 0.4)
	-- the pull: strokes along the line, then the air that turns with him
	gusts(job, at(4.6, 3.3, 0), PULL + 0.04, if phone then 2 else 4, -dir * 22 * k, 24, 1.8 * k, 0.24, 0.45)
	local lines = {}
	for i = 1, if phone then 2 else 4 do
		lines[i] = streak(job, home, "gust_band", 0.3, 5)
	end
	Runner.every(job, function(j: Job): boolean?
		local t = j.t
		local on = seg(t, PULL + 0.12, PULL + 0.3) * (1 - seg(t, FREE - 0.02, FREE + 0.25))
		local m = him()
		for i, l in lines do
			l(function(x: number): Vector3
				local a = (T.turns * TAU * smooth(seg(t, PULL, FREE + 0.1)) * 1.1 + i * 1.9 - x * 2.6)
				local r = (1.75 + 0.35 * i % 1.1 + 0.4 * x) * k
				return v3(m.X, floor + (0.5 + 1.15 * i) * k, m.Z) + dir * math.cos(a) * r + side * math.sin(a) * r
			end, (0.55 + 0.08 * i) * k, WHITE, 1 - 0.92 * on)
		end
		return t > FREE + 0.4
	end)
	for i = 0, if phone then 5 else 12 do
		Runner.at(job, PULL + 0.16 + 0.055 * i, function()
			local m = him()
			local a = i * 2.4
			cloud(job, v3(m.X, floor + 0.3 * k, m.Z), 0, 1, rng:NextNumber(0.8, 1.3) * k, 0.6, (dir * math.cos(a) + side * math.sin(a)) * 7 * k, { Color = Build.cs(rgb(238, 222, 200)), Transparency = Build.ns({ 0, 0.4 }, { 1, 0.95 }) })
		end)
	end
	-- he sits down in the dyer's powder
	Runner.at(job, T.falls, function()
		local p = him()
		for i = 0, if phone then 6 else 17 do
			local a = i * 2.4
			local tone = ({ rgb(255, 206, 84), rgb(255, 228, 140), rgb(255, 186, 64) })[i % 3 + 1]
			cloud(job, v3(p.X, floor + 0.5 * k, p.Z) + (dir * math.cos(a) + side * math.sin(a)) * 0.7 * k, 0.012 * (i % 6), 1, rng:NextNumber(1.3, 2.6) * k, rng:NextNumber(0.8, 1.2), (dir * math.cos(a) * 7 + side * math.sin(a) * 6 + UP * rng:NextNumber(3, 11)) * k, { Color = Build.cs(tone), Brightness = 1.25, LightEmission = 0.12, Drag = 3 })
		end
	end)
	Screen.kick(job, TIGHT, 0.7, 0.3, at(6, 3, 0), 60 * k)
	Screen.kick(job, PULL + 0.04, 0.6, 0.3, at(6, 3, 0), 60 * k)
	Screen.kick(job, T.falls, 0.8, 0.35, at(9, 1, 0), 60 * k)
end

------------------------------------------------------------------------------------------------
local KINDS: { [string]: (Job, Stage) -> () } = { smoke = smoke, wind = wind, cloth = cloth }
function Veils.build(job: Job, ctx: any, kind: string)
	local k: number = ctx.scale or 1
	local cf: CFrame = ctx.cf or CFrame.identity
	local fwd = v3(cf.LookVector.X, 0, cf.LookVector.Z).Unit
	local here = cf.Position
	local reach: number = Veils.REACH[kind]
	local there: Vector3 = ctx.target or here + fwd * reach * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		fwd = flat.Unit
	end
	there = here + fwd * math.clamp(flat.Magnitude, reach * 0.8 * k, reach * 1.6 * k)
	local side = fwd:Cross(UP)
	local function at(x: number, y: number, z: number): Vector3
		return here + (fwd * x + UP * y + side * z) * k
	end
	setFloor(job, there.Y)
	KINDS[kind](job, { k = k, at = at, there = there, dir = fwd, side = side, phone = not Quality.allows(2), rng = Random.new(ctx.seed or 5), me = limbs(ctx.character, CFrame.lookAt(here, here + fwd), k), foe = limbs(ctx.targetCharacter, CFrame.lookAt(there, here), k), ctx = ctx })
	Sounds.at(job, 0, "veil_" .. kind, Build.anchor(job.model, CFrame.new(at(reach * 0.6, 3, 0))), 1, 160 * k)
end

Veils.tools = { setFloor = setFloor, afloat = afloat, limb = limb, place = place, cloud = cloud, gusts = gusts, memory = memory } -- also used by Forces.luau

return Veils
