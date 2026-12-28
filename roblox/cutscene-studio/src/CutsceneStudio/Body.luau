-- Body: an R15 figure as a puppet. Every limb is placed by calculation from the time alone, so a moment looks the same however often it is played,
-- feet stand where they stepped, hands really touch what they hold. No animation has to be uploaded.
-- A pose is a list of simple words (degrees and studs):
--   lean forward, turn to the left, side = tilt to his right, nod up, y = hips up, x / z = hips aside / back
--   r, l = arms { front, out, bend of the elbow, twist }      rf, lf = feet { x, up, z (front is minus), toes out, tip (+ = toes up) } from where they stand
local V3, CF, A, R = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local Body = {}
Body.__index = Body
local ORDER = { "Root", "Waist", "Neck", "RightShoulder", "RightElbow", "RightWrist", "LeftShoulder", "LeftElbow", "LeftWrist", "RightHip", "RightKnee", "RightAnkle", "LeftHip", "LeftKnee", "LeftAnkle" }
local WORDS = { "lean", "turn", "side", "nod", "y", "x", "z", "r1", "r2", "r3", "r4", "l1", "l2", "l3", "l4", "rf1", "rf2", "rf3", "rf4", "rf5", "lf1", "lf2", "lf3", "lf4", "lf5" }
local REST = { r1 = 3, r2 = 5, r3 = 10, l1 = 2, l2 = 5, l3 = 12 }
-- a body does not move all at once: hips and feet lead, the chest follows, then head and arms (seconds)
local LATE = { turn = 0.02, side = 0.02, nod = 0.06, r1 = 0.05, r2 = 0.05, r3 = 0.08, r4 = 0.05, l1 = 0.06, l2 = 0.06, l3 = 0.09, l4 = 0.06 }

function Body.new(model: any): any
	local b = { model = model, joints = {}, parts = {}, cf = {}, held = {} }
	for _, d in model:GetDescendants() do
		if (d.ClassName == "Motor6D" or d.ClassName == "AnimationConstraint") and table.find(ORDER, d.Name) then
			local m = d.ClassName == "Motor6D"
			b.joints[d.Name] = { j = d, a = if m then d.Part0 else d.Attachment0.Parent, b = if m then d.Part1 else d.Attachment1.Parent, c0 = if m then d.C0 else d.Attachment0.CFrame, c1 = if m then d.C1 else d.Attachment1.CFrame }
			d.Enabled = false -- from now on the puppet player holds the limb
		end
	end
	for _, n in ORDER do
		local j = b.joints[n]
		assert(j, "[CutsceneStudio] the figure needs an R15 body, joint missing: " .. n)
		j.b.Anchored = true
		table.insert(b.parts, j.b)
	end
	b.root = b.joints.Root.a
	b.root.Anchored = true
	local J = b.joints
	b.thigh, b.shank = (J.RightKnee.c0.Position - J.RightHip.c1.Position).Magnitude, (J.RightAnkle.c0.Position - J.RightKnee.c1.Position).Magnitude
	b.leg = b.thigh + b.shank
	b.hipx = math.abs(J.RightHip.c0.X)
	local foot = J.RightAnkle.b
	b.sole = J.RightAnkle.c1.Y + foot.Size.Y / 2
	b.high = b.leg + b.sole - (J.Root.c0.Y - J.Root.c1.Y) - J.RightHip.c0.Y -- from the floor to the middle of the root part
	return setmetatable(b, Body)
end

local function flat(key: any, before: any?): any
	local o = {}
	for _, w in WORDS do
		local group, n = string.match(w, "^(%a+)(%d)$")
		local v: any = nil
		v = key[w] -- r1 = 40 or the whole arm at once: r = { 40, 10, 20 }
		if group and v == nil then v = key[group] and key[group][tonumber(n)] end
		o[w] = v or (if key.fresh or not before then REST[w] or 0 else before[w])
	end
	return o
end
-- keys = { { t, word = value ... } ... }: a word left out keeps its last value, fresh = true starts from standing. Rounded curves that never swing past a key.
function Body.score(keys: any): any
	local list, last = {}, nil
	for _, k in keys do
		last = flat(k, last)
		table.insert(list, { t = k[1], v = last })
	end
	local slope = {}
	for i = 1, #list do
		slope[i] = {}
		for _, w in WORDS do
			local a, b, c = list[math.max(1, i - 1)], list[i], list[math.min(#list, i + 1)]
			local d0, d1 = (b.v[w] - a.v[w]) / math.max(b.t - a.t, 1e-6), (c.v[w] - b.v[w]) / math.max(c.t - b.t, 1e-6)
			slope[i][w] = if i == 1 or i == #list or d0 * d1 <= 0 then 0 else 2 * d0 * d1 / (d0 + d1)
		end
	end
	return { list = list, slope = slope, first = list[1].t, last = list[#list].t }
end
function Body.read(score: any, t: number, w: string): number
	local list = score.list
	t -= LATE[w] or 0
	if t <= list[1].t then return list[1].v[w] end
	for i = 2, #list do
		local b = list[i]
		if t < b.t then
			local a = list[i - 1]
			local h = b.t - a.t
			local u = (t - a.t) / h
			local u2, u3 = u * u, u * u * u
			return (2 * u3 - 3 * u2 + 1) * a.v[w] + (u3 - 2 * u2 + u) * h * score.slope[i - 1][w] + (3 * u2 - 2 * u3) * b.v[w] + (u3 - u2) * h * score.slope[i][w]
		end
	end
	return list[#list].v[w]
end
function Body.still(t: number, seed: number): any -- standing: breath, weight, small looks; nobody ever freezes
	local o = {}
	for _, w in WORDS do o[w] = REST[w] or 0 end
	local s = t + seed * 3.7
	local breath = math.sin(s * 1.9)
	o.lean, o.turn, o.nod, o.side = 1.2 * breath, 2 * math.sin(s * 0.55), 1.5 * math.sin(s * 0.8), 1.2 * math.sin(s * 0.43)
	o.r1 += 2 * math.sin(s * 1.9 - 0.4); o.l1 += 2 * math.sin(s * 1.9 - 0.7)
	o.x, o.y = 0.05 * math.sin(s * 0.43), 0.012 * breath - 0.02
	return o
end
function Body.blend(a: any, b: any, w: number): any
	if w <= 0 then return a elseif w >= 1 then return b end
	local o = {}
	for _, k in WORDS do o[k] = a[k] + (b[k] - a[k]) * w end
	return o
end

-- ---- recorded acting: Takes.luau, played by an act { at, take = "land", into, out, pace } ---------------------------------------------------------------
-- One picture = 36 numbers of two letters each: hips 3, turns of hips waist neck arms wrists 21, elbows 2, feet 2 x 5 (place, yaw, pitch). One leg = 1.
local function digit(c: number): number return c - 35 - (if c > 92 then 1 else 0) - (if c > 96 then 1 else 0) end
local function spin(x: number, y: number, z: number): CFrame
	local v = V3(x, y, z)
	local m = v.Magnitude
	return if m < 1e-4 then CFrame.identity else CFrame.fromAxisAngle(v / m, m)
end
local function picture(p: any, i: number): any
	p.list = p.list or {}
	local f = p.list[i]
	if not f then
		local n: { number } = {}
		for k = 0, 35 do
			local at = (i * 36 + k) * 2 + 1
			local x, y = string.byte(p.data, at, at + 1)
			n[k + 1] = (digit(x) * 90 + digit(y) - 4045) / 700
		end
		f = { pos = V3(n[1], n[2], n[3]), hip = spin(n[4], n[5], n[6]), waist = spin(n[7], n[8], n[9]), neck = spin(n[10], n[11], n[12]), ra = spin(n[13], n[14], n[15]), la = spin(n[16], n[17], n[18]), rw = spin(n[19], n[20], n[21]), lw = spin(n[22], n[23], n[24]),
			re = n[25], le = n[26], rf = V3(n[27], n[28], n[29]), ry = n[30], rp = n[31], lf = V3(n[32], n[33], n[34]), ly = n[35], lp = n[36] }
		p.list[i] = f
	end
	return f
end
local TURNS, SPOTS, NUMBERS = { "hip", "waist", "neck", "ra", "la", "rw", "lw" }, { "pos", "rf", "lf" }, { "re", "le", "ry", "rp", "ly", "lp" }
function Body.mix(a: any, b: any, k: number): any -- from one recorded pose to another
	if not a or k >= 1 then return b elseif not b or k <= 0 then return a end
	local o = {}
	for _, n in TURNS do o[n] = a[n]:Lerp(b[n], k) end
	for _, n in SPOTS do o[n] = a[n]:Lerp(b[n], k) end
	for _, n in NUMBERS do o[n] = a[n] + (b[n] - a[n]) * k end
	return o
end
function Body.take(p: any, t: number): any -- the pose of a recording at second t, between two pictures
	local x = math.clamp(t * 30, 0, p.count - 1.001)
	local i = math.floor(x)
	return Body.mix(picture(p, i), picture(p, i + 1), math.max(1e-4, x - i))
end
function Body.way(p: any, t: number): number -- how far a recording that travels has come, in legs
	if not p.way then return 0 end
	local x = math.clamp(t * 30, 0, p.count - 1.001)
	local i = math.floor(x)
	return p.way[i + 1] + (p.way[i + 2] - p.way[i + 1]) * (x - i)
end

-- ---- where he walks -------------------------------------------------------------------------------------------------------------------------------
-- plan = { stand = { Vector3, degrees }, { at, go = { Vector3, ... }, speed = 3.4, step = 1.6 }, { at, face = degrees, time = 0.6 }, ... } -> place(t), feet(t)
local function level(v: Vector3): number return math.atan2(-v.X, -v.Z) end
local function near(a: number, b: number): number return a + ((b - a + math.pi) % (2 * math.pi) - math.pi) end -- the short way round
local function soft(u: number): number u = math.clamp(u, 0, 1); return u * u * (3 - 2 * u) end
function Body.walk(b: any, plan: any): any
	local at, yaw = plan.stand[1], R(plan.stand[2] or 0)
	local way = { legs = {}, steps = { r = {}, l = {} }, start = { at = at, yaw = yaw } }
	local side = { r = 1, l = -1 }
	local function spot(p: Vector3, y: number, s: string): Vector3 return (CF(p) * A(0, y, 0) * V3(b.hipx * side[s], 0, 0)) end
	for s in side do table.insert(way.steps[s], { t0 = -1, t1 = -1, a = spot(at, yaw, s), b = spot(at, yaw, s), ya = yaw, yb = yaw, quiet = true }) end
	local function step(s: string, t0: number, t1: number, p: Vector3, y: number, lift: number, still: boolean?)
		local list = way.steps[s]
		local last = list[#list]
		table.insert(list, { t0 = t0, t1 = t1, a = last.b, b = spot(p, y, s), ya = last.yb, yb = near(last.yb, y), lift = lift, turn = still })
	end
	for _, e in ipairs(plan) do
		local begin: number = e[1]
		if e.go then
			local pts, long = { at }, { 0 }
			for _, p in e.go do
				table.insert(pts, p)
				table.insert(long, long[#long] + (p - pts[#pts - 1]).Magnitude)
			end
			local D = long[#long]
			local n = math.max(1, math.round(D / (e.step or 1.6)))
			local L = D / n
			local speed = e.speed or 3.4
			local soften = math.min(0.35, D / speed / 3) -- seconds to get going and to stop
			local T = D / speed + soften
			local function gone(t: number): number -- studs walked after t seconds
				if t <= 0 then return 0 elseif t >= T then return D end
				if t < soften then return speed * t * t / (2 * soften) elseif t > T - soften then return D - speed * (T - t) ^ 2 / (2 * soften) end
				return speed * (t - soften / 2)
			end
			local function when(d: number): number
				local lo, hi = 0, T
				for _ = 1, 30 do
					local m = (lo + hi) / 2
					if gone(m) < d then lo = m else hi = m end
				end
				return lo
			end
			local function place(d: number): (Vector3, number)
				for i = 2, #pts do
					if d <= long[i] or i == #pts then
						local k = math.clamp((d - long[i - 1]) / math.max(1e-6, long[i] - long[i - 1]), 0, 1)
						local dir = level(pts[i] - pts[i - 1])
						if i > 2 and d - long[i - 1] < 1 then -- the second half of a corner
							local before = level(pts[i - 1] - pts[i - 2])
							dir = before + (near(before, dir) - before) * (0.5 + 0.5 * soft(d - long[i - 1]))
						end
						if i < #pts and long[i] - d < 1 then -- the first half of the next one
							dir += (near(dir, level(pts[i + 1] - pts[i])) - dir) * 0.5 * soft(1 - (long[i] - d))
						end
						return pts[i - 1]:Lerp(pts[i], k), dir
					end
				end
				return pts[#pts], yaw
			end
			local first = select(2, place(0.01))
			local foot = e.foot or "r"
			for j = 1, n + 1 do
				local d0, d1 = math.max(0, (j - 1) * L - L / 2), math.min(D, (j - 1) * L + L / 2)
				local p, y = place(math.min(D, j * L))
				step(foot, begin + when(d0) + (if j == 1 then 0.02 else 0), begin + (if j == n + 1 then T + 0.06 else when(d1)), p, y, e.lift or 0.34)
				foot = if foot == "r" then "l" else "r"
			end
			table.insert(way.legs, { t0 = begin, t1 = begin + T, gone = gone, place = place, L = L, D = D, foot = e.foot or "r", yaw0 = yaw, turn = near(yaw, first) - yaw, swing = e.swing or 1 })
			at, yaw = place(D)
		elseif e.face then
			local y, T = near(yaw, R(e.face)), e.time or 0.6
			local lead = if y > yaw then "l" else "r"
			step(lead, begin, begin + T * 0.6, at, y, 0.22, true)
			step(if lead == "r" then "l" else "r", begin + T * 0.5, begin + T * 1.1, at, y, 0.22, true)
			table.insert(way.legs, { t0 = begin, t1 = begin + T, from = yaw, to = y, at = at })
			yaw = y
		end
	end
	return way
end
-- place on the floor, direction, and how much he is walking (0..1) with the phase of his steps
function Body.where(way: any, t: number): (Vector3, number, number, number)
	local at, yaw, w, phase = way.start.at, way.start.yaw, 0, 0
	for _, g in way.legs do
		if t < g.t0 then break end
		if g.gone then
			local d = g.gone(t - g.t0)
			local y
			at, y = g.place(d)
			yaw = y - g.turn * (1 - soft(d / 1.2)) -- turns into the first step
			if t < g.t1 then
				w = math.min(1, (t - g.t0) / 0.25, (g.t1 - t) / 0.3) * g.swing
				phase = d / g.L * math.pi * (if g.foot == "r" then 1 else 1) + (if g.foot == "r" then 0 else math.pi)
			end
		else
			at, yaw = g.at, g.from + (g.to - g.from) * soft((t - g.t0) / (g.t1 - g.t0))
		end
	end
	return at, yaw, w, phase
end
local function footAt(list: any, t: number): (Vector3, number, number, number)
	local s = list[1]
	for _, q in list do if t >= q.t0 then s = q end end
	if s.quiet or t >= s.t1 then return s.b, s.yb, 0, 0 end
	local k = (t - s.t0) / (s.t1 - s.t0)
	local up = math.sin(math.pi * k ^ 0.85) * s.lift
	local go = soft(k)
	-- the heel leaves first and lands first
	local tip = if s.turn then -12 * math.sin(math.pi * k) else (if k < 0.4 then -34 * math.sin(math.pi * k / 0.8) else -34 * (1 - (k - 0.4) / 0.25)) * (if k < 0.65 then 1 else 0) + (if k > 0.6 then 18 * math.sin(math.pi * math.min(1, (k - 0.6) / 0.4)) else 0)
	return s.a:Lerp(s.b, go) + V3(0, up, 0), s.ya + (s.yb - s.ya) * go, tip, k
end
function Body.falls(way: any): { any } -- every moment a foot comes down: { time, place }
	local out = {}
	for _, list in way.steps do for i = 2, #list do table.insert(out, { list[i].t1, list[i].b }) end end
	table.sort(out, function(a, b) return a[1] < b[1] end)
	return out
end

-- ---- putting it together --------------------------------------------------------------------------------------------------------------------------
local function twist(j: any, want: CFrame): CFrame local c = j.c0.Rotation; return c:Inverse() * want * c end
local function two(from: Vector3, to: Vector3, front: Vector3, l1: number, l2: number): (CFrame, number) -- two bones from a joint to a point, the middle joint to the front
	local d = to - from
	local far = math.clamp(d.Magnitude, math.abs(l1 - l2) + 0.03, (l1 + l2) * 0.9995)
	local down = if d.Magnitude > 0.01 then d.Unit else V3(0, -1, 0)
	local side = down:Cross(front)
	side = if side.Magnitude > 0.05 then side.Unit else Vector3.xAxis
	local a = math.acos(math.clamp((l1 * l1 + far * far - l2 * l2) / (2 * l1 * far), -1, 1))
	return CFrame.fromMatrix(Vector3.zero, side, -down, side:Cross(-down)) * A(a, 0, 0), math.pi - math.acos(math.clamp((l1 * l1 + l2 * l2 - far * far) / (2 * l1 * l2), -1, 1))
end
-- at = middle between the feet on the floor. o.way + o.t = planted feet; o.look = point the eyes seek, o.lookw 0..1; o.reach = { r = { point, elbow direction, weight, palm (CFrame) }, l = ... }
function Body.put(b: any, base: CFrame, q: any, o: any)
	local J, cf = b.joints, b.cf
	local root = base * CF(0, b.high, 0)
	cf[b.root] = root
	local hip = CF(q.x, q.y, q.z) * A(R(-q.lean * 0.35), R(q.turn * 0.4), R(-q.side * 0.45))
	local want: any = { Root = hip, Waist = A(R(-q.lean * 0.65), R(q.turn * 0.6), R(-q.side * 0.55)), Neck = A(R(q.nod + q.lean * 0.55), R(-q.turn * 0.85), R(q.side * 0.6)) }
	want.RightShoulder, want.LeftShoulder = A(R(q.r1), 0, R(q.r2)) * A(0, R(q.r4), 0), A(R(q.l1), 0, R(-q.l2)) * A(0, R(-q.l4), 0)
	want.RightElbow, want.LeftElbow = A(R(math.max(0, q.r3)), 0, 0), A(R(math.max(0, q.l3)), 0, 0)
	want.RightWrist, want.LeftWrist = CFrame.identity, CFrame.identity
	local take, tw = o.take, o.takew or 0
	if take and tw > 0 then -- a recording lies over the words
		want.Root = want.Root:Lerp(CF(take.pos * b.leg) * take.hip, tw)
		for n, k in { Waist = "waist", Neck = "neck", RightShoulder = "ra", LeftShoulder = "la", RightWrist = "rw", LeftWrist = "lw" } do want[n] = want[n]:Lerp(take[k], tw) end
		want.RightElbow, want.LeftElbow = want.RightElbow:Lerp(A(math.max(0, take.re), 0, 0), tw), want.LeftElbow:Lerp(A(math.max(0, take.le), 0, 0), tw)
	end
	local function place(n: string)
		local j = J[n]
		cf[j.b] = cf[j.a] * j.c0 * twist(j, want[n] or CFrame.identity) * j.c1:Inverse()
	end
	place("Root"); place("Waist")
	-- the head seeks its point, the chest gives a little
	if o.look and (o.lookw or 1) > 0 then
		local chest = cf[J.Neck.a]
		local d = chest:PointToObjectSpace(o.look) - J.Neck.c0.Position - V3(0, 0.6, 0)
		local yaw, pitch = math.clamp(math.atan2(-d.X, -d.Z), R(-72), R(72)), math.clamp(math.atan2(d.Y, math.sqrt(d.X ^ 2 + d.Z ^ 2)), R(-42), R(52))
		want.Neck = want.Neck:Lerp(A(0, yaw, 0) * A(pitch, 0, 0), o.lookw or 1)
	end
	place("Neck")
	for s, n in { r = "Right", l = "Left" } do
		local sh, el, wr = J[n .. "Shoulder"], J[n .. "Elbow"], J[n .. "Wrist"]
		local reach = o.reach and o.reach[s]
		if reach and reach[3] > 0 then
			local U = cf[sh.a] * sh.c0.Rotation
			local from = cf[sh.a] * sh.c0.Position
			local l1, l2 = (el.c0.Position - sh.c1.Position).Magnitude, (wr.c0.Position - el.c1.Position).Magnitude + wr.c1.Y + 0.02
			local turn, bend = two(Vector3.zero, U:VectorToObjectSpace(reach[1] - from), U:VectorToObjectSpace(reach[2] or V3(0, -1, 0)), l1, l2)
			turn = turn * A(0, math.pi, 0) -- an elbow bends the other way than a knee
			want[n .. "Shoulder"] = want[n .. "Shoulder"]:Lerp(turn, reach[3])
			want[n .. "Elbow"] = want[n .. "Elbow"]:Lerp(A(bend, 0, 0), reach[3])
		end
		place(n .. "Shoulder"); place(n .. "Elbow")
		if reach and reach[4] and reach[3] > 0 then
			want[n .. "Wrist"] = want[n .. "Wrist"]:Lerp(cf[wr.a].Rotation:Inverse() * reach[4].Rotation, reach[3])
		end
		place(n .. "Wrist")
		-- legs: from the hip to the foot on the floor
		local h, a = J[n .. "Hip"], J[n .. "Ankle"]
		local f, x = if s == "r" then "rf" else "lf", if s == "r" then 1 else -1
		local spot, yaw, tip = base * V3(b.hipx * x, 0, 0), math.atan2(-base.LookVector.X, -base.LookVector.Z), 0
		if o.way then spot, yaw, tip = footAt(o.way.steps[s], o.t) end
		if o.slide then spot, yaw = o.slide * spot, yaw end
		spot += base:VectorToWorldSpace(V3(q[f .. "1"], q[f .. "2"], q[f .. "3"]))
		local foot = CF(spot) * A(0, yaw - R(q[f .. "4"]) * x, 0) * A(R(tip + q[f .. "5"]), 0, 0)
		if o.lift then foot = CF(o.lift) * foot end
		-- the foot turns over its toes or its heel, never through the floor
		local pitch = tip + q[f .. "5"]
		local ankle = foot * V3(0, b.sole, 0) + V3(0, math.abs(math.sin(R(pitch))) * 0.42, 0)
		if take and tw > 0 then
			local f = if s == "r" then take.rf else take.lf
			local ry, rp = if s == "r" then take.ry else take.ly, if s == "r" then take.rp else take.lp
			ankle = ankle:Lerp(base * (V3(b.hipx * x, b.sole, 0) + f * b.leg), tw)
			foot = CF(foot.Position) * foot.Rotation:Lerp(base.Rotation * A(0, ry, 0) * A(rp, 0, 0), tw)
			local front = CFrame.Angles(0, yaw, 0):Lerp(base.Rotation * A(0, ry, 0), tw).LookVector
			yaw = math.atan2(-front.X, -front.Z)
		end
		local body = cf[h.a]
		local from = body * h.c0.Position
		local turn, bend = two(Vector3.zero, body:VectorToObjectSpace(ankle - from), body:VectorToObjectSpace(CFrame.Angles(0, yaw, 0) * V3(x * 0.12, 0, -1)), b.thigh, b.shank)
		want[n .. "Hip"], want[n .. "Knee"] = turn, A(-bend, 0, 0)
		place(n .. "Hip"); place(n .. "Knee")
		want[n .. "Ankle"] = cf[a.a].Rotation:Inverse() * foot.Rotation
		place(n .. "Ankle")
	end
	local frames = table.create(#b.parts)
	for i, p in b.parts do frames[i] = cf[p] end
	workspace:BulkMoveTo(b.parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	b.root.CFrame = root
end
function Body.hand(b: any, s: string): CFrame return b.cf[b.joints[(if s == "r" then "Right" else "Left") .. "Wrist"].b] end
function Body.limb(b: any, name: string): CFrame
	if name == "HumanoidRootPart" then return b.cf[b.root] end
	for p, c in b.cf do if p.Name == name then return c end end
	error("[CutsceneStudio] no limb called " .. name)
end
return Body
