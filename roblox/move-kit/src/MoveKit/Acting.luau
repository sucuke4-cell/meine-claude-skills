-- Acting: what the caster's (and a victim's) body does, laid over the running animation by turning the joints. Works for R15 and R6. Nothing to upload.
-- Whole-body poses (throw push point raise slam kick duck getup = real people, the others set by hand) are baked in Recorded.luau by tools/acting.py;
-- the feet stay where they stand: the legs are solved for every body size. Loose poses (held, hang, fling) are angles in degrees:
-- fwd = arm or leg to the front, out = away from the body, bend = elbow or knee, lean = body forward, turn = to the left, y = height of the hips.
local Num = require(script.Parent.Num)
local Recorded = require(script.Parent.Recorded)
local Doll = require(script.Parent.Doll)
local Acting = {}
local OPEN = { "open", "open" }
local R = math.rad
local V3, CF, A = Vector3.new, CFrame.new, CFrame.Angles
Acting.poses = Recorded
-- One picture = 36 numbers of two letters each: hips 3, turns of hips waist neck arms wrists 21, elbows 2, feet 2 x 5 (place, yaw, pitch).
local function digit(c: number): number
	return c - 35 - (if c > 92 then 1 else 0) - (if c > 96 then 1 else 0)
end
local function spin(x: number, y: number, z: number): CFrame
	local v = V3(x, y, z)
	local m = v.Magnitude
	return if m < 1e-4 then CFrame.identity else CFrame.fromAxisAngle(v / m, m)
end
local function picture(p: any, i: number): any
	local list = p.list
	if not list then
		list = {}
		p.list = list
	end
	local f = list[i]
	if f then
		return f
	end
	local n: { number } = {}
	for k = 0, 35 do
		local at = (i * 36 + k) * 2 + 1
		local x, y = string.byte(p.data, at, at + 1)
		n[k + 1] = (digit(x) * 90 + digit(y) - 4045) / 700
	end
	f = { pos = V3(n[1], n[2], n[3]), hip = spin(n[4], n[5], n[6]), waist = spin(n[7], n[8], n[9]), neck = spin(n[10], n[11], n[12]), ra = spin(n[13], n[14], n[15]), la = spin(n[16], n[17], n[18]), rw = spin(n[19], n[20], n[21]), lw = spin(n[22], n[23], n[24]) }
	f.re, f.le = n[25], n[26]
	f.rf, f.lf = V3(n[27], n[28], n[29]), V3(n[32], n[33], n[34])
	f.ry, f.rp, f.ly, f.lp = n[30], n[31], n[35], n[36]
	list[i] = f
	return f
end
local TURNS, PLACES, NUMBERS = { "hip", "waist", "neck", "ra", "la", "rw", "lw" }, { "pos", "rf", "lf" }, { "re", "le", "ry", "rp", "ly", "lp" }
-- The pose at time t, with small life in it: nobody ever freezes.
function Acting.at(name: string, t: number, stretch: number?): any
	local list = Recorded[name]
	assert(list, "[MoveKit] no pose called " .. name)
	if stretch and stretch > 0 and t > list.go + 0.12 then -- a longer hold: time runs slower between the blow and the end
		local tail = list.stop - 0.45
		t = if t < tail + stretch then list.go + 0.12 + (t - list.go - 0.12) * (tail - list.go - 0.12) / math.max(0.05, tail + stretch - list.go - 0.12) else t - stretch
	end
	local x = math.clamp(t * 30, 0, list.count - 1.001)
	local i = math.floor(x)
	local a, b, k = picture(list, i), picture(list, i + 1), x - i
	local out: any = { full = true, weight = Num.soft(Num.part(t, 0, 0.13)) * (1 - Num.soft(Num.part(t, list.stop - 0.26, list.stop))) }
	for _, n in TURNS do
		out[n] = a[n]:Lerp(b[n], k)
	end
	for _, n in PLACES do
		out[n] = a[n]:Lerp(b[n], k)
	end
	for _, n in NUMBERS do
		out[n] = Num.mix(a[n], b[n], k)
	end
	-- muscles under load tremble a little
	local strain = R(if t > list.go and t < list.stop - 0.3 then 1.1 else 0.3)
	out.ra *= A(strain * math.sin(t * 47), 0, strain * math.sin(t * 53 + 1))
	out.la *= A(strain * math.sin(t * 49 + 2), 0, strain * math.sin(t * 44 + 3))
	out.waist *= A(R(0.8) * math.sin(t * 5), 0, 0)
	out.name, out.grab = name, list.hands
	for _, m in list.mood do
		if t >= m[1] then
			out.mood = m[2]
		end
	end
	if out.weight < 0.5 then
		out.grab = nil
	end
	return out
end
-- Two bones that reach from the hip joint to the ankle (both in the space of the hips). Gives the turn of the thigh and the bend of the knee.
function Acting.leg(from: Vector3, to: Vector3, front: Vector3, l1: number, l2: number): (CFrame, number)
	local d = to - from
	local far = math.clamp(d.Magnitude, math.abs(l1 - l2) + 0.02, (l1 + l2) * 0.9995)
	local down = if d.Magnitude > 0.01 then d.Unit else V3(0, -1, 0)
	local c1 = math.clamp((l1 * l1 + far * far - l2 * l2) / (2 * l1 * far), -1, 1)
	local c2 = math.clamp((l1 * l1 + l2 * l2 - far * far) / (2 * l1 * l2), -1, 1)
	local side = down:Cross(front)
	side = if side.Magnitude > 0.05 then side.Unit else Vector3.xAxis
	local up = -down
	return CFrame.fromMatrix(Vector3.zero, side, up, side:Cross(up)) * A(math.acos(c1), 0, 0), math.pi - math.acos(c2)
end
-- What a victim does. kind: "held" kicks and struggles, "duck" shields the face, "hang" is limp.
function Acting.victim(kind: string, t: number, seed: number): any
	local s, c = math.sin, math.cos
	if kind == "held" then
		local tired = 1 - 0.5 * Num.part(t, 0.5, 4)
		return { mood = if t % 1.6 < 1 then "effort" else "shock", grab = OPEN, weight = Num.part(t, 0, 0.15), lean = -8 + 9 * s(t * 7 + seed), turn = 14 * s(t * 5.3 + seed), nod = 12 * s(t * 6), y = 0, ra = { 74 + 38 * tired * s(t * 11 + seed), 52, 40 + 30 * s(t * 13) }, la = { 70 + 40 * tired * s(t * 10.2 + seed + 2), 54, 44 + 30 * c(t * 12) }, rl = { 26 * tired * s(t * 9 + seed), 10, 44 + 26 * s(t * 9.6) }, ll = { -26 * tired * s(t * 9.4 + seed), 10, 44 + 26 * c(t * 9) } }
	elseif kind == "hang" then
		return { mood = "pain", weight = Num.part(t, 0, 0.2), lean = 16, turn = 6 * s(t * 2), nod = -30, y = 0, ra = { 10, 14, 16 }, la = { 8, 16, 14 }, rl = { 10 + 6 * s(t * 3), 5, 20 }, ll = { -4 + 6 * c(t * 3), 5, 26 } }
	end
	if kind == "fling" then -- thrown backwards through the air
		-- the hips are hit first: they fold round the blow, then the body opens, tips onto its back, arms wheel, legs run on air; never the same twice
		local fold = 1 - Num.soft(Num.part(t, 0.06, 0.3))
		local v = 0.85 + 0.3 * (seed * 7.3 % 1)
		local w = t * 13 * v + seed
		local wide = 0.75 + 0.25 * s(t * 5 + seed)
		return { mood = "shock", grab = OPEN, weight = Num.soft(Num.part(t, 0, 0.08)), lean = 38 * fold - 30 * (1 - fold), turn = 20 * s(seed * 9) + 16 * s(t * 6.1 + seed), nod = 26 * fold - 20 * (1 - fold) + 6 * s(w * 0.7), y = 0, tip = 52 * Num.soft(Num.part(t, 0.12, 0.85)), ra = { 96 + 52 * s(w), 48 + 30 * wide, 34 + 24 * s(w - 0.9) }, la = { 96 + 52 * s(w + 2.4), 52 + 30 * wide, 34 + 24 * s(w + 1.5) }, rl = { 40 + 30 * s(w * 0.8 + 1), 12, 46 + 30 * s(w * 0.8 + 2.2) }, ll = { 40 - 30 * s(w * 0.8 + 1), 14, 46 - 30 * s(w * 0.8 + 2.2) } }
	elseif kind == "land" then -- on the back, shaken, then up again as people really get up
		local pose = Acting.at("getup", math.max(0, t - 0.12) * (0.94 + 0.12 * (seed % 1)))
		if t < 0.6 then
			pose.weight = Num.soft(Num.part(t, 0.1, 0.24)) -- out of the flight into the fall, never through standing
		end
		return pose
	end
	return Acting.at("duck", t * (0.94 + 0.12 * (seed % 1)))
end
local NAMES = {
	rw = { "RightWrist" }, lw = { "LeftWrist" }, rt = { "RightAnkle" }, lt = { "LeftAnkle" },
	hip = { "Root", "RootJoint" }, waist = { "Waist" }, neck = { "Neck" }, ra = { "RightShoulder", "Right Shoulder" }, la = { "LeftShoulder", "Left Shoulder" }, re = { "RightElbow" }, le = { "LeftElbow" },
	rl = { "RightHip", "Right Hip" }, ll = { "LeftHip", "Left Hip" }, rk = { "RightKnee" }, lk = { "LeftKnee" },
}
local rigs: { [Instance]: any } = setmetatable({}, { __mode = "k" }) :: any
function Acting.rig(model: Instance): any
	local r = rigs[model]
	if r and r.hip and r.hip.Parent then
		return r
	end
	r = {}
	for _, d in model:GetDescendants() do
		if d.ClassName == "Motor6D" or d.ClassName == "AnimationConstraint" then
			for key, list in NAMES do
				if table.find(list, d.Name) then
					r[key] = d
				end
			end
		end
	end
	rigs[model] = r
	return r
end
-- Turns a joint so that its lower part is turned by `want` as seen from the upper part, whatever way the joint itself was built (R15 or R6).
local function set(j: any, want: CFrame, w: number)
	if j then
		local c = if j.ClassName == "Motor6D" then j.C0.Rotation else CFrame.identity
		j.Transform = j.Transform:Lerp(c:Inverse() * want * c, w)
	end
end
-- Where a joint sits in its upper and in its lower part (their places without turns).
local function ends(j: any): (Vector3, Vector3)
	if j.ClassName == "Motor6D" then
		return j.C0.Position, j.C1.Position
	end
	return j.Attachment0.Position, j.Attachment1.Position
end
local function legs(r: any): any
	local m = r.legs
	if not m then
		m = {}
		local r0, r1 = ends(r.hip)
		m.hip = r0 - r1 -- middle of the lower torso, seen from the root
		for _, s in { "r", "l" } do
			local h0, h1 = ends(r[s .. "l"])
			local k0, k1 = ends(r[s .. "k"])
			local a0, a1 = ends(r[s .. "t"])
			local foot = r[s .. "t"].Part1 or (r[s .. "t"].Attachment1 and r[s .. "t"].Attachment1.Parent)
			m[s] = { at = h0, l1 = (k0 - h1).Magnitude, l2 = (a0 - k1).Magnitude, sole = if foot then a1.Y + foot.Size.Y / 2 else 0.25 }
		end
		m.floor = m.hip.Y + m.r.at.Y - m.r.l1 - m.r.l2 -- the ankle of a straight leg
		r.legs = m
	end
	return m
end
local function full(r: any, q: any, w: number)
	local r6 = r.waist == nil
	if r6 or not (r.rk and r.lk and r.rt and r.lt and r.rl and r.ll) then -- no knees: legs show at their feet, elbows go into the shoulders
		local tall = 1.95
		local hip = CF(q.pos.X, if q.pos.Y > 0 then q.pos.Y * tall else q.pos.Y * 0.6, q.pos.Z) * q.hip * CFrame.identity:Lerp(q.waist, if r6 then 0.85 else 0)
		set(r.hip, hip, w)
		set(r.waist, q.waist, w)
		set(r.neck, q.neck, w)
		for s, m in { r = 1, l = -1 } do
			local bend = q[s .. "e"]
			set(r[s .. "a"], if r6 then q[s .. "a"] * A(bend * 0.4, 0, 0) else q[s .. "a"], w)
			set(r[s .. "e"], A(bend, 0, 0), w)
			local d = q[s .. "f"] * tall - V3(0, tall, 0) - q.pos * tall * V3(1, 0.2, 1)
			local turn = Acting.leg(Vector3.zero, hip.Rotation:Inverse() * d, hip.Rotation:Inverse() * V3(0, 0, -1), tall / 2, tall / 2)
			set(r[s .. "l"], hip.Rotation:Inverse() * CFrame.identity:Lerp(hip.Rotation * turn, 0.85), w)
		end
		return
	end
	local m = legs(r)
	local long = m.r.l1 + m.r.l2
	local hip = CF(q.pos * long) * q.hip
	set(r.hip, hip, w)
	set(r.waist, q.waist, w)
	set(r.neck, q.neck, w)
	local back = hip:Inverse()
	for s, side in { r = 1, l = -1 } do
		set(r[s .. "a"], q[s .. "a"], w)
		set(r[s .. "e"], A(q[s .. "e"], 0, 0), w)
		set(r[s .. "w"], q[s .. "w"], w)
		local l = m[s]
		-- in the space of the lower torso as it stands without a turn; the foot takes a real step when the pose begins and ends
		local step = 0.5 * w * (1 - w) * math.min(1, V3(q[s .. "f"].X, 0, q[s .. "f"].Z).Magnitude * 2)
		local ankle = V3(l.at.X, m.floor - m.hip.Y, l.at.Z) + (q[s .. "f"] + V3(0, step, 0)) * long
		local yaw = A(0, q[s .. "y"], 0)
		local thigh, bend = Acting.leg(l.at, back * ankle, back:VectorToWorldSpace(yaw * V3(0, 0, -1)), l.l1, l.l2)
		set(r[s .. "l"], thigh, w)
		set(r[s .. "k"], A(-bend, 0, 0), w)
		set(r[s .. "t"], (hip.Rotation * thigh * A(-bend, 0, 0)):Inverse() * yaw * A(q[s .. "p"], 0, 0), w)
	end
end
function Acting.apply(model: Instance, q: any)
	local r, w = Acting.rig(model), q.weight
	local doll = Doll.get(model)
	if doll and w > 0.05 then
		Doll.mood(model, q.mood or "focus")
		if q.grab then
			Doll.hands(model, q.grab[1], q.grab[2])
		end
	end
	if w <= 0.001 or not r.hip then
		return
	end
	if q.full then
		full(r, q, w)
		return
	end
	local r6 = r.waist == nil
	local bow = A(R(-q.lean), R(q.turn), 0)
	set(r.hip, CFrame.new(0, q.y, 0) * A(R(q.tip or 0), 0, 0) * (if r6 then bow else A(R(-q.lean * 0.35), R(q.turn * 0.45), 0)), w)
	set(r.waist, A(R(-q.lean * 0.65), R(q.turn * 0.55), 0), w)
	set(r.neck, A(R(q.nod + q.lean * 0.6), R(-q.turn * 0.85), 0), w) -- the head stays on the target
	for side, s in { r = 1, l = -1 } do
		local a, l = q[side .. "a"], q[side .. "l"]
		-- without an elbow half of its bend goes into the shoulder
		set(r[side .. "a"], A(R(a[1] + (if r6 then a[3] * 0.35 else 0)), 0, R(a[2] * s)), w)
		set(r[side .. "e"], A(R(a[3]), 0, 0), w)
		set(r[side .. "l"], A(R(l[1] + q.lean * 0.35), R(-q.turn * 0.3), R(l[2] * s)), w)
		set(r[side .. "k"], A(R(-l[3]), 0, 0), w)
	end
end
return Acting
