--!strict
-- Delete: the target is deleted like a file (movement: DeleteMoves.luau, pictures: tools/delete_textures.py).
--   file = one finger marks the target: a frame snaps shut round it, a window asks, YES. The bar runs in jerks, the target comes apart into blocks, so does the floor under it;
--          every lag sets the target back. 99 % hangs. Two taps, everything falls into one point, nothing is left, a cursor blinks. UNDO: all blocks fly home. One is missing and falls on its head.
-- ctx.cf = feet of the user, LookVector = towards the target. ctx.target = feet of the target (default: Delete.REACH in front). ctx.character / ctx.targetCharacter = both people.
-- ctx.paint = colour of every small piece of a limb (default: colour of the part). ctx.ground = colour of the floor, or a function(place) that gives it.
-- The blocks follow the real limbs. From TIMES.yes to TIMES.back the target itself is not seen (LocalTransparencyModifier, given back in every case).
-- What the game does itself: play both movements, hold the target, set it back at the moments of Delete.LAG, damage at TIMES.gone.
-- Nothing of the real map is changed: the hole is laid on the floor. Light on purpose: plain parts in one table; a phone gets bigger and fewer blocks.
local Build = require(script.Parent.Build)
local Motion = require(script.Parent.Motion)
local Runner = require(script.Parent.Runner)
local Quality = require(script.Parent.Quality)
local Screen = require(script.Parent.Screen)
local Sounds = require(script.Parent.Sounds)
local Wonders = require(script.Parent.Wonders)
local Marvels = require(script.Parent.Marvels)
type Job = Runner.Job

local rgb = Color3.fromRGB
local v3 = Vector3.new
local UP = Vector3.yAxis
local WHITE = rgb(255, 255, 255)
local GRID = Enum.ParticleFlipbookLayout.Grid4x4
local seg, smooth, plane = Wonders.tools.seg, Wonders.tools.smooth, Wonders.tools.plane
local burst, limbs = Marvels.tools.burst, Marvels.tools.limbs

local Delete = {}
Delete.LIFE = 6.3
Delete.REACH = 9.6
-- moments for the game: marked, the window asks, YES, 99 % hangs, everything into one point, undo, the target is itself again, the last block hits its head
Delete.TIMES = { click = 0.62, ask = 0.95, yes = 1.42, hang = 2.95, gone = 3.42, undo = 4.10, back = 4.66, bonk = 5.34 }
-- the lag: at this time the target is so many studs further back (the same table stands in tools/preview/bodies10.py)
Delete.LAG = { { 1.86, 1.75 }, { 2.26, 1.45 }, { 2.62, 1.3 } }
-- the bar: time, how much is deleted. It runs in jerks, never evenly
local BAR = { { 1.50, 0 }, { 1.70, 0.13 }, { 1.86, 0.14 }, { 1.94, 0.32 }, { 2.12, 0.36 }, { 2.26, 0.37 }, { 2.34, 0.56 }, { 2.50, 0.60 }, { 2.62, 0.61 }, { 2.70, 0.80 }, { 2.84, 0.86 }, { 2.95, 0.99 } }
local GREEN, SKY, VIOLET, DARK, AMBER = rgb(90, 255, 176), rgb(74, 216, 255), rgb(176, 122, 255), rgb(5, 12, 16), rgb(255, 192, 74)

function Delete.progress(t: number): number -- 0 to 0.99
	for i = 2, #BAR do
		if t < BAR[i][1] then
			return BAR[i - 1][2] + (BAR[i][2] - BAR[i - 1][2]) * seg(t, BAR[i - 1][1], BAR[i][1])
		end
	end
	return 0.99
end
local progress = Delete.progress
-- short jolts of the picture: 1 in the moment of a jerk, then down in steps
local JOLT = { 0.62, 0.95, 1.46, 1.86, 2.26, 2.62, 2.95, 3.18, 3.42, 4.10 }
local function jolt(t: number): number
	local q = 0
	for _, a in JOLT do
		if t >= a and t < a + 0.16 then
			q = math.max(q, 1 - math.floor((t - a) * 24) / 4)
		end
	end
	return q
end

local function block(parent: Instance, color: Color3, neon: boolean?): BasePart
	local p: any = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Massless = true, false, false, false, false, true
	p.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	p.Color, p.Size, p.CFrame, p.Transparency = color, v3(0.1, 0.1, 0.1), CFrame.new(0, -60, 0), 1
	p.Parent = parent
	return p
end
local function show(p: BasePart, cf: CFrame, size: Vector3)
	if size.X < 0.02 or size.Y < 0.02 or size.Z < 0.02 then
		p.Transparency = 1
		return
	end
	p.Transparency, p.CFrame, p.Size = 0, cf, size
end

type Voxel = { part: BasePart, limb: any, at: Vector3, size: Vector3, color: Color3, order: number, r: Vector3, slice: number, from: CFrame?, lit: Color3?, last: boolean, off: number }

function Delete.build(job: Job, ctx: any)
	local k: number = ctx.scale or 1
	local rng = Random.new(ctx.seed or 5)
	local phone = not Quality.allows(2)
	local base: CFrame = ctx.cf or CFrame.identity
	local here = base.Position
	local dir = v3(base.LookVector.X, 0, base.LookVector.Z)
	dir = if dir.Magnitude > 0.05 then dir.Unit else -Vector3.zAxis
	local there: Vector3 = ctx.target or here + dir * Delete.REACH * k
	local flat = v3(there.X - here.X, 0, there.Z - here.Z)
	if flat.Magnitude > 0.1 then
		dir = flat.Unit
	end
	local side = dir:Cross(UP)
	local floor = here.Y
	there = v3(there.X, floor, there.Z)
	local T = Delete.TIMES
	local CLICK, ASK, YES, HANG, GONE, UNDO, BACK, BONK = T.click, T.ask, T.yes, T.hang, T.gone, T.undo, T.back, T.bonk
	local me = limbs(ctx.character, CFrame.lookAt(here, here + dir), k)
	local foe = limbs(ctx.targetCharacter, CFrame.lookAt(there, here), k)
	local finger, chest, crown = me[1], foe[1], foe[1]
	for _, limb in me do
		if limb.name == "RightHand" or limb.name == "Right Arm" then
			finger = limb
		end
	end
	for _, limb in foe do
		if limb.name == "UpperTorso" or limb.name == "Torso" then
			chest = limb
		elseif limb.name == "Head" then
			crown = limb
		end
	end
	local model = Instance.new("Model")
	model.Name = "Blocks"
	model.Parent = job.model
	local function place(x: number, y: number, z: number): Vector3 -- from the feet of the target: on, up, to the right
		return there + (dir * x + UP * y + side * z) * k
	end
	local heart = place(-0.8, 3.1, 0) -- where everything falls into
	local function eye(p: Vector3): Vector3 -- level direction from a place to the viewer
		local camera = workspace.CurrentCamera
		local d = if camera then camera.CFrame.Position - p else side
		d = v3(d.X, 0, d.Z)
		return if d.Magnitude > 0.1 then d.Unit else side
	end
	local function card(p: Vector3, n: Vector3): CFrame -- an upright picture that looks along n
		return CFrame.fromMatrix(p, UP:Cross(n), n, -UP)
	end

	-- ---- the frame: eight corners and marching dashes, like a marked file
	local HALF = v3(3.1, 2.95, 1.75) * k
	local mid = place(-0.6, 3.0, 0)
	local corners: { { part: BasePart, at: Vector3 } } = {}
	local dashes: { { part: BasePart, axis: number, a: number, b: number, i: number } } = {}
	local PER = if phone then 1 else 5
	for _, x in { -1, 1 } do
		for _, y in { -1, 1 } do
			for _, z in { -1, 1 } do
				table.insert(corners, { part = block(model, rgb(234, 255, 246), true), at = v3(x, y, z) })
			end
			for axis = 1, 3 do
				for i = 1, PER do
					table.insert(dashes, { part = block(model, GREEN, true), axis = axis, a = x, b = y, i = i })
				end
			end
		end
	end
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < CLICK - 0.10 then
			return false
		end
		local shut = Motion.outBack(seg(t, CLICK - 0.10, CLICK + 0.10))
		local fall = seg(t, GONE, GONE + 0.13)
		local s = (1.9 - 0.9 * shut) * (1 - fall ^ 2)
		local c = mid:Lerp(heart, fall)
		local j = jolt(t) * 0.22 * k
		local off = v3(math.sin(math.floor(t * 24) * 7.3), math.sin(math.floor(t * 24) * 3.1), 0) * j
		local function at(p: Vector3): Vector3
			return c + (dir * p.X * HALF.X + UP * p.Y * HALF.Y + side * p.Z * HALF.Z) * s + dir * off.X + UP * off.Y * 0.5
		end
		local gone = fall >= 1
		local rot = CFrame.lookAt(Vector3.zero, dir)
		for _, one in corners do
			local q = if gone then 0 else 0.30 * k * (1 + 0.5 * jolt(t))
			show(one.part, CFrame.new(at(one.at)) * rot, v3(q, q, q))
		end
		for _, one in dashes do
			local u = if PER == 1 then 0 else ((one.i - 1 + (t * 1.6) % 1) / PER * 1.96 - 0.98)
			local p = if one.axis == 1 then v3(u, one.a, one.b) elseif one.axis == 2 then v3(one.a, u, one.b) else v3(one.a, one.b, u)
			local long = (if one.axis == 1 then HALF.X elseif one.axis == 2 then HALF.Y else HALF.Z) * 2 / PER * (if PER == 1 then 1 else 0.58) * s * (if PER == 1 then 1 else math.min(1, (1 - math.abs(u)) * 4 + 0.15))
			local w = if gone then 0 else 0.065 * k
			show(one.part, CFrame.new(at(p)) * rot, if one.axis == 1 then v3(w, w, long) elseif one.axis == 2 then v3(w, long, w) else v3(long, w, w))
		end
		return gone
	end)

	-- ---- the window
	local WIDE, TALL = 4.3 * k, 2.69 * k
	local stand = here + (dir * 3.45 + UP * 4.75 - side * 0.35) * k
	local faces: { [string]: (CFrame, number, number, Color3, number) -> () } = { ask = plane(job, "del_ask", 0, 0.3), run = plane(job, "del_run", 0, 0.3), hang = plane(job, "del_hang", 0, 0.3), undo = plane(job, "del_undo", 0, 0.3) }
	local echo = { plane(job, "del_ring", 1, 0.2), plane(job, "del_ring", 1, 0.2) }
	local cells: { BasePart } = {}
	local CELLS = 14
	for i = 1, CELLS do
		cells[i] = block(model, GREEN, true)
	end
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < ASK - 0.02 then
			return false
		end
		local open = if t < GONE + 0.2 then Motion.outBack(seg(t, ASK, ASK + 0.16)) * (1 - seg(t, GONE + 0.04, GONE + 0.14)) else Motion.outBack(seg(t, UNDO, UNDO + 0.16)) * (1 - seg(t, 5.92, 6.04))
		local wideNow = if t < GONE + 0.2 then smooth(seg(t, ASK - 0.02, ASK + 0.07)) * (1 - seg(t, GONE + 0.12, GONE + 0.18)) else smooth(seg(t, UNDO - 0.02, UNDO + 0.07)) * (1 - seg(t, 6.02, 6.08))
		local n = eye(stand)
		local right = UP:Cross(n)
		local press = math.max(0, 1 - math.abs(t - YES) / 0.07) + 0.7 * math.max(0, 1 - math.abs(t - 3.18) / 0.06) + math.max(0, 1 - math.abs(t - GONE) / 0.06)
		local shake = jolt(t)
		local p = stand + UP * 0.07 * math.sin(t * 2.4) * k - n * 0.28 * press * k + right * 0.16 * shake * k * math.sin(math.floor(t * 24) * 5.1)
		local which = if t < YES + 0.04 then "ask" elseif t < HANG then "run" elseif t < GONE + 0.2 then "hang" else "undo"
		local cf = card(p, n)
		local w, h = WIDE * wideNow, math.max(0.05 * k, TALL * open)
		for name, face in faces do
			face(cf, w, h, WHITE, if name == which and wideNow > 0.02 then 0 else 1)
		end
		for i, face in echo do -- two coloured pictures of light slip out when it jerks
			local s = if i == 1 then -1 else 1
			face(cf + (right * 0.34 * s + UP * 0.10 * s) * shake * k - n * 0.06 * k, w, h, if i == 1 then SKY else rgb(255, 90, 190), if shake > 0.1 and wideNow > 0.5 then 0.35 else 1)
		end
		local full = if t > YES + 0.04 and t < GONE + 0.04 then progress(t) * CELLS else 0
		for i, cell in cells do
			local on = i <= math.floor(full + 0.02) or (i == CELLS and t > HANG and t < GONE and math.floor(t * 9) % 2 == 0)
			local x = (-0.415 + 0.83 * (i - 0.5) / CELLS) * w
			show(cell, CFrame.fromMatrix(p + right * x - UP * 0.111 * h + n * 0.05 * k, right, UP), if on then v3(0.83 * w / CELLS * 0.80, 0.155 * h, 0.05 * k) else Vector3.zero)
			cell.Color = if t < HANG then GREEN else AMBER
		end
		return t > 6.1
	end)

	-- ---- the pointer
	local arrow = plane(job, "del_cursor", 0.3, 0.9)
	local bar = plane(job, "del_ghost", 0.6, 0.8)
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < 0.24 then
			return false
		end
		local n = eye(mid)
		local right = UP:Cross(n)
		local hand = finger.at().Position + n * 0.9 * k
		local target = mid + (UP * 1.9 - dir * 2.0) * k + n * 2.1 * k
		local yes = stand - right * 0.92 * k - UP * 0.72 * k + n * 0.3 * k
		local idle = stand + right * 2.5 * k - UP * 0.9 * k + n * 0.3 * k
		local p = hand:Lerp(target, Motion.outCubic(seg(t, 0.28, CLICK - 0.05)))
		p = p:Lerp(stand + UP * 1.8 * k + n * 0.3 * k, smooth(seg(t, CLICK + 0.10, ASK)))
		p = p:Lerp(yes, smooth(seg(t, ASK + 0.14, YES - 0.05)))
		p = p:Lerp(idle, smooth(seg(t, YES + 0.10, YES + 0.40)))
		p = p:Lerp(yes + right * 0.9 * k + UP * 0.4 * k, smooth(seg(t, 3.0, 3.14)))
		local click = 0
		for _, at in { CLICK, YES, 3.18, GONE } do
			click = math.max(click, 1 - math.abs(t - at) / 0.07)
		end
		local size = 1.35 * k * smooth(seg(t, 0.24, 0.32)) * (1 - 0.24 * click)
		local wait = if t > YES + 0.45 and t < HANG then math.floor((t - YES) * 8) * 45 else 0
		-- while it has to wait it turns in steps like a clock
		arrow(card(p + (right * 0.36 - UP * 0.42) * size, n) * CFrame.Angles(0, math.rad(-wait), 0), size, size, WHITE, if t > GONE + 0.12 then 1 else 0)
		-- nothing is left: a line of light, then only a small blinking bar
		local q = seg(t, GONE + 0.10, GONE + 0.24)
		local line = t > GONE + 0.10 and t < UNDO
		local blink = t < GONE + 0.24 or math.floor((t - GONE - 0.24) * 7) % 2 == 1
		bar(card(heart, n), (if q < 1 then 13 * (1 - q) ^ 2 + 0.22 else 0.22) * k, (if q < 1 then 0.16 + 0.6 * q else 0.76) * k, rgb(214, 255, 238), if line and blink then 0 else 1)
		return t > UNDO
	end)

	-- ---- the target in blocks
	local paint: ((string, number, number, number) -> Color3)? = ctx.paint
	local coat: { [string]: Color3 } = {}
	if ctx.targetCharacter then
		for _, p in (ctx.targetCharacter :: Model):GetChildren() do
			if p:IsA("BasePart") then
				coat[p.Name] = p.Color
			end
		end
	end
	local function letgo(order: number): number -- the moment at which the bar reaches a block
		local lo = YES
		while progress(lo) < order and lo < HANG do
			lo += 1 / 60
		end
		return lo
	end
	local voxels: { Voxel } = {}
	for li, limb in foe do
		local cell = (if phone then 0.62 else (if limb == crown then 0.32 else 0.40)) * k
		local z = limb.size
		local nx, ny, nz = math.max(1, math.round(z.X / cell)), math.max(1, math.round(z.Y / cell)), math.max(1, math.round(z.Z / cell))
		for x = 1, nx do
			for y = 1, ny do
				for w = 1, nz do
					if x > 1 and x < nx and y > 1 and y < ny and w > 1 and w < nz then
						continue
					end
					local u = v3((x - 0.5) / nx - 0.5, (y - 0.5) / ny - 0.5, (w - 0.5) / nz - 0.5)
					local own = if paint then paint(limb.name, u.X, u.Y, u.Z) else (coat[limb.name] or rgb(168, 58, 52))
					local a = limb.at() * (u * z)
					local order = math.min(0.96, 0.05 + 0.62 * math.clamp((a.Y - floor) / (5.6 * k), 0, 1) * 0.55 + 0.30 * seg((a - there):Dot(-dir), -1 * k, 1.6 * k) + 0.26 * rng:NextNumber())
					local r = v3(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1), rng:NextNumber(-1, 1))
					table.insert(voxels, { part = block(model, own), limb = limb, at = u * z, size = v3(z.X / nx, z.Y / ny, z.Z / nz), color = own, order = order, off = letgo(order), r = r, slice = li + y, from = nil, lit = if rng:NextNumber() < 0.36 then ({ GREEN, GREEN, SKY, VIOLET })[rng:NextInteger(1, 4)] else nil, last = false })
				end
			end
		end
	end
	do -- the block that is left at 99 %, and missing at the end: the one nearest to the middle of the chest
		local best, far = voxels[1], math.huge
		for _, one in voxels do
			if one.limb == chest then
				local d = (one.at - v3(0, 0.2, -0.5) * k).Magnitude
				if d < far then
					best, far = one, d
				end
			end
		end
		best.last, best.lit = true, nil
	end
	local character: Model? = ctx.targetCharacter
	local real: { BasePart } = {}
	if character then
		for _, p in character:GetDescendants() do
			if p:IsA("BasePart") then
				table.insert(real, p)
			end
		end
	end
	local function hide(v: number)
		for _, p in real do
			p.LocalTransparencyModifier = v
		end
	end
	Runner.onCleanup(job, function()
		hide(0)
	end)
	local hidden = false
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < YES + 0.04 then
			return false
		end
		local want = t < BACK
		if want ~= hidden then
			hidden = want
			hide(if want then 1 else 0)
		end
		local p = progress(t)
		local tick24 = math.floor(t * 24)
		local slip = jolt(t)
		local age0 = math.floor(math.min(t, HANG) * 18) / 18 -- loose blocks move in small steps, not evenly: it is a machine that does this
		local suck = seg(t, GONE - 0.02, GONE + 0.12) ^ 2
		local waiting = smooth(seg(t, HANG, HANG + 0.15)) -- all others step back, so that the last one is seen
		for i, one in voxels do
			local home = one.limb.at() * CFrame.new(one.at)
			local part = one.part
			if t < GONE + 0.13 then
				if one.last then
					if t < HANG then
						show(part, home, one.size * 0.98)
						one.from = home
					else -- the last one: it hangs in the air and trembles
						local from: CFrame = one.from or home
						local spot: Vector3 = from.Position:Lerp(heart + eye(heart) * 1.7 * k, smooth(seg(t, HANG, HANG + 0.2)))
						local beat = 1 + 0.35 * math.abs(math.sin((t - HANG) * 11))
						show(part, CFrame.new(spot:Lerp(heart, suck)) * CFrame.Angles(0, (t - HANG) * 3, 0), one.size * 2 * beat * (1 - suck))
						part.Color = if tick24 % 4 < 2 then one.color else AMBER
					end
					continue
				end
				if p < one.order then
					local s = if slip > 0 then math.sin(one.slice * 2.7 + tick24 * 1.9) else 0
					show(part, home + dir * (if math.abs(s) > 0.45 then s * 0.62 * slip * k else 0), one.size * 0.98)
					one.from = home
					part.Color = if p > one.order - 0.05 and one.lit then one.lit else one.color
				else
					local from: CFrame = one.from or home
					local a = math.max(0, age0 - one.off)
					local far = 1 - math.exp(-a * 2.3)
					local away = dir * (1.1 + 1.9 * one.r.X) + UP * (0.5 + 2.2 * one.r.Y) + side * (1.7 * one.r.Z)
					local q = from.Position + away * far * k
					q = v3(q.X, math.max(q.Y, floor + 0.25 * k), q.Z)
					if t > HANG then -- it hangs: only a tremble
						q += v3(math.sin(i * 5.1 + tick24), math.sin(i * 3.7 + tick24 * 1.7), 0) * 0.05 * k
					end
					local middle: Vector3 = q:Lerp(heart, suck)
					local cf = CFrame.new(middle) * (from.Rotation * CFrame.Angles(one.r.X * 2.6 * far, one.r.Y * 3 * far, one.r.Z * 2.6 * far))
					show(part, cf, one.size * (1 - 0.36 * far) * (1 - 0.5 * waiting) * (1 - 0.8 * suck))
					if one.lit then
						part.Color = one.lit
						part.Material = Enum.Material.Neon
					end
				end
			elseif t < UNDO then
				part.Transparency = 1
			elseif t < BACK then -- all of it again, backwards and in a hurry
				if one.last then
					part.Transparency = 1
					continue
				end
				local at = UNDO + 0.02 + 0.20 * one.order
				local u = seg(t, at, at + 0.26)
				local q = Motion.outBack(u)
				local out = (dir * one.r.X * 3 + UP * (0.8 + one.r.Y) * 2 + side * one.r.Z * 2.4) * k * 4 * u * (1 - u)
				show(part, CFrame.new(heart:Lerp(home.Position, q) + out) * home.Rotation * CFrame.Angles(one.r.X * 5 * (1 - u), one.r.Y * 5 * (1 - u), 0), one.size * 0.98 * math.min(1, u * 2.4))
				part.Color = if u < 0.72 and one.lit then one.lit else one.color
				part.Material = if u < 0.72 and one.lit then Enum.Material.Neon else Enum.Material.SmoothPlastic
			elseif one.last then -- 2047 of 2048
				local head = crown.at().Position + UP * (crown.size.Y / 2 + 0.2 * k)
				local size = one.size * 1.5
				if t < BONK then
					local a = math.max(0, t - 4.86)
					local left = BONK - 4.86
					show(part, CFrame.new(head + UP * 7.5 * k * (1 - (a / left) ^ 2)) * CFrame.Angles(a * 7, a * 5, 0), if t > 4.86 then size else Vector3.zero)
					one.from = CFrame.new(head)
				else -- off the head, two hops, it lies there
					local from = (one.from or CFrame.new(head)).Position
					local a = t - BONK
					local high = from.Y - floor - size.Y / 2
					local down = 0.40
					local y = if a < down then high * (1 - (a / down) ^ 2) + 5.2 * a * (1 - a / down) * k else 0.55 * k * math.max(0, math.sin(math.min(1, (a - down) / 0.22) * math.pi))
					local x = 2.4 * k * (1 - math.exp(-a * 3))
					show(part, CFrame.new(v3(from.X, floor + size.Y / 2 + y, from.Z) - dir * x + side * x * 0.5) * CFrame.Angles(0, 0.6 * smooth(seg(a, 0, 0.62)), 0) * CFrame.Angles(math.rad(360) * smooth(seg(a, 0, 0.62)), 0, 0), size)
				end
			else
				part.Transparency = 1
			end
		end
		return false
	end)

	-- ---- the floor under it: tiles let go, below them is nothing
	local CELL, OUT = (if phone then 1.5 else 1.0) * k, if phone then 3.6 else 6.3
	local ground: any = ctx.ground
	local function soil(p: Vector3): Color3
		if type(ground) == "function" then
			return (ground :: any)(p)
		end
		return ground or rgb(111, 174, 82)
	end
	local net = Instance.new("Model")
	net.Name = "Floor"
	net.Parent = job.model
	local tiles: { { up: BasePart, hole: BasePart, line: BasePart?, p: Vector3, order: number, r: Vector3, flies: boolean } } = {}
	local reach = math.ceil(OUT * k / CELL)
	for x = -reach, reach do
		for z = -reach, reach do
			local d = math.sqrt(x * x + z * z) * CELL / (OUT * k)
			local order = d * 0.86 + rng:NextNumber(-0.10, 0.14)
			if order > 0.98 then
				continue
			end
			local p = place(-0.4, 0, 0) + dir * x * CELL + side * z * CELL
			table.insert(tiles, { up = block(net, soil(p)), hole = block(net, DARK), line = if (x + z) % 2 == 0 and not phone then block(net, GREEN, true) else nil, p = p, order = math.max(0.06, order), r = v3(rng:NextNumber(-1, 1), rng:NextNumber(0, 1), rng:NextNumber(-1, 1)), flies = rng:NextNumber() < (if phone then 0.9 else 0.7) })
		end
	end
	local face = CFrame.lookAt(Vector3.zero, dir)
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < YES + 0.04 then
			return false
		end
		local viewer = eye(there)
		local p = if t < GONE then progress(t) else 1
		local suck = seg(t, GONE - 0.02, GONE + 0.12) ^ 2
		for i, one in tiles do
			local home = UNDO + 0.04 + 0.26 * (1 - one.order)
			local back = seg(t, home, home + 0.22)
			local low = 1 - 0.8 * math.clamp((one.p - there):Dot(viewer) / (2.5 * k), 0, 1) -- tiles in front of him stay low, so he is seen
			local open = if t < UNDO then smooth(seg(p, one.order, one.order + 0.06)) else 1 - (if back >= 1 then 1 else 0)
			show(one.hole, CFrame.new(one.p + UP * 0.03 * k) * face, v3(CELL * 1.01, 0.07 * k, CELL * 1.01) * (if open > 0.02 then 1 else 0))
			local line = one.line
			if line then
				local glow = if t > GONE + 0.12 and t < UNDO then 0.5 + 0.5 * math.sin(t * 9 + i) else 1
				show(line, CFrame.new(one.p + UP * 0.05 * k + dir * CELL * 0.5) * face, v3(CELL, 0.05 * k, 0.035 * k * glow) * (if open > 0.5 then 1 else 0))
			end
			if t >= UNDO then -- it comes back from above and clicks into its place
				if one.flies and low > 0.55 and back < 1 and back > 0 then
					local q = 1 - back ^ 2
					show(one.up, CFrame.new(one.p + UP * (2.4 * low * q - CELL / k * 0.32) * k) * face * CFrame.Angles(one.r.X * q, 0, one.r.Z * q), v3(CELL * 0.97, CELL * 0.8, CELL * 0.97) * (0.4 + 0.6 * back))
				else
					one.up.Transparency = 1
				end
			elseif open < 0.02 or not one.flies then
				one.up.Transparency = 1
			else
				local a = math.max(0, p - one.order)
				local high = (0.35 + 4.4 * low * one.r.Y ^ 1.6) * (1 - math.exp(-a * 3.4)) * k
				local s = CELL * (0.94 - 0.42 * math.min(1, a * 1.5) * (0.5 + 0.5 * math.abs(one.r.X))) * (1 - suck)
				local q = one.p + UP * (high - CELL * 0.3) + (dir * one.r.X + side * one.r.Z) * 0.8 * math.min(1, a * 2) * k
				show(one.up, CFrame.new(q:Lerp(heart, suck)) * face * CFrame.Angles(one.r.X * 1.6 * a, one.r.Z * 1.4 * a, one.r.Y * 1.1 * a), v3(s, s * 0.85, s))
			end
		end
		return t > BACK + 0.1
	end)

	-- ---- behind it: pieces of the sky are missing, and lines of code stand there
	local holes: { { part: BasePart, p: Vector3, s: number, order: number } } = {}
	for i = 1, if phone then 5 else 16 do
		local s = rng:NextNumber(0.7, 2.1) * k
		table.insert(holes, { part = block(net, DARK), p = place(rng:NextNumber(-4.5, 6.5), rng:NextNumber(1.6, 9.5), 0) , s = s, order = 0.2 + 0.74 * i / 16 })
	end
	local code = { plane(job, "del_code", 1, -0.4), plane(job, "del_code", 1, -0.5) }
	Runner.every(job, function(jb: Job): boolean?
		local t = jb.t
		if t < YES then
			return false
		end
		local p = if t < GONE then progress(t) else 1
		local gone = smooth(seg(t, UNDO + 0.05, UNDO + 0.35))
		local n = eye(mid)
		for i, one in holes do
			local q = (if p > one.order then 1 else 0) * (1 - (if gone >= i / #holes then 1 else 0))
			local pop = 1 + 0.35 * math.max(0, 1 - (p - one.order) * 9)
			show(one.part, CFrame.new(one.p - n * (3.4 + 0.22 * i) * k) * face, v3(one.s, one.s, one.s) * q * pop)
		end
		for i, one in code do
			local clear = 1 - 0.62 * smooth(seg(p, 0.15 * i, 0.5 + 0.2 * i)) * (1 - gone) * (0.75 + 0.25 * math.sin(math.floor(t * 12) * 2.1 + i))
			one(card(mid + (dir * (2.6 * i - 3) + UP * (1.4 + 0.9 * i + (math.floor(t * 8) % 4) * 0.07)) * k - n * (3.0 + 1.6 * i) * k, n), 9.5 * k, 9.5 * k, if i == 1 then GREEN else SKY, clear)
		end
		return gone >= 1
	end)

	-- ---- squares of light
	local function squares(at: number, p: Vector3, n: number, size: number, speed: number, life: number, color: Color3)
		burst(job, Build.anchor(job.model, CFrame.lookAt(p, p + UP, dir)), at, if phone then math.ceil(n / 3) else n, "del_ghost", { Name = "Squares", Lifetime = NumberRange.new(life * 0.5, life), Speed = NumberRange.new(speed * 0.3 * k, speed * k), SpreadAngle = Vector2.new(180, 180), Drag = 3, Color = Build.cs(color), LightEmission = 0.8, Size = Build.ns({ 0, size * k }, { 0.6, size * 0.7 * k }, { 1, 0 }), Transparency = Build.ns({ 0, 0 }, { 0.8, 0.15 }, { 1, 1 }) })
	end
	local function wave(at: number, p: Vector3, size: number, life: number, color: Color3) -- a square ring, not a round one
		burst(job, Build.anchor(job.model, CFrame.new(p)), at, 1, "del_ring", { Name = "Wave", Lifetime = NumberRange.new(life), Speed = NumberRange.new(0), Color = Build.cs(color), LightEmission = 1, Size = Build.ns({ 0, size * 0.2 * k }, { 0.4, size * 0.75 * k }, { 1, size * k }), Transparency = Build.ns({ 0, 0.25 }, { 1, 1 }), ZOffset = 0.5 })
	end
	local function crumbs(at: number, p: Vector3, size: number, color: Color3)
		burst(job, Build.anchor(job.model, CFrame.new(p)), at, 1, "del_bits", { Name = "Crumbs", Lifetime = NumberRange.new(0.5), Speed = NumberRange.new(0), Rotation = NumberRange.new(rng:NextInteger(0, 3) * 90), Color = Build.cs(color), LightEmission = 0.9, Size = Build.ns(size * k), Transparency = Build.ns(0.25), FlipbookLayout = GRID, FlipbookMode = Enum.ParticleFlipbookMode.OneShot, ZOffset = 1 })
	end
	wave(CLICK, mid + side * 1.8 * k - dir * 2 * k + UP * 1.9 * k, 2.6, 0.22, GREEN)
	wave(CLICK + 0.02, mid, 9, 0.30, GREEN)
	squares(CLICK + 0.02, mid, 16, 0.22, 16, 0.5, GREEN)
	squares(YES, stand - dir * 0.9 * k - UP * 0.7 * k, 14, 0.16, 9, 0.4, GREEN)
	for i, one in Delete.LAG do
		local p = place(-2.4 - 0.3 * i, 3.2, -1)
		crumbs(one[1], p, 2.6, if i == 2 then SKY else GREEN)
		squares(one[1], p, 14, 0.26, 12, 0.6, if i == 2 then VIOLET else GREEN)
	end
	wave(3.18, stand, 5, 0.2, AMBER)
	squares(GONE + 0.12, heart, 26, 0.24, 30, 0.45, rgb(200, 255, 232))
	wave(GONE + 0.12, heart, 15, 0.32, GREEN)
	wave(UNDO + 0.02, heart, 17, 0.36, SKY)
	squares(UNDO + 0.02, heart, 34, 0.30, 24, 0.7, SKY)
	crumbs(BACK, place(0.2, 4.4, -1.4), 3.2, SKY)
	squares(BACK + 0.10, place(0.2, 0.3, 0), 14, 0.2, 10, 0.45, WHITE)
	Runner.at(job, BONK, function()
		local p = crown.at().Position + UP * 0.8 * k
		wave(0, p, 2.6, 0.2, WHITE)
		squares(0, p, 8, 0.2, 9, 0.4, AMBER)
	end)
	Screen.kick(job, CLICK, 0.35, 0.12, there, 60 * k)
	Screen.kick(job, YES, 0.3, 0.10, there, 60 * k)
	for _, one in Delete.LAG do
		Screen.kick(job, one[1], 0.55, 0.14, there, 60 * k)
	end
	Screen.kick(job, GONE + 0.10, 1.1, 0.2, there, 80 * k)
	Screen.kick(job, BACK + 0.10, 0.7, 0.2, there, 60 * k)
	Sounds.at(job, 0, "delete_file", Build.anchor(job.model, CFrame.new(here:Lerp(there, 0.5) + UP * 4 * k)), 1, 150 * k)
end

return Delete
