-- Acting: what the caster's (and a victim's) body does. Poses are lists of keys in degrees, laid over the running animation by turning the joints.
-- Works for R15 and R6 (elbows and knees are left out there). Nothing to upload.
-- fwd = arm or leg to the front, out = away from the body, bend = elbow or knee, lean = body forward, turn = to the left, y = height of the hips.
local Num = require(script.Parent.Num)
local Acting = {}
local R = math.rad
-- One key: { t, lean, turn, nod, y, ra = {fwd, out, bend}, la = ..., rl = {fwd, out, bend}, ll = ... }
local P: { [string]: any } = {
	throw = { go = 0.36, stop = 0.95, { 0, 0, 0, 0, 0 }, { 0.2, -10, -38, 4, -0.25, ra = { -52, 34, 70 }, la = { 62, 20, 20 }, rl = { -16, 8, 14 }, ll = { 26, 6, 18 } }, { 0.31, -13, -44, 6, -0.3, ra = { -62, 40, 78 }, la = { 70, 24, 16 }, rl = { -20, 8, 16 }, ll = { 30, 6, 20 } }, { 0.38, 17, 30, -6, -0.4, ra = { 104, 6, 8 }, la = { -34, 26, 40 }, rl = { -30, 6, 20 }, ll = { 34, 4, 40 } }, { 0.52, 22, 38, -8, -0.45, ra = { 72, -14, 14 }, la = { -42, 28, 46 }, rl = { -34, 6, 24 }, ll = { 36, 4, 44 } }, { 0.95, 0, 0, 0, 0 } },
	push = { go = 0.34, stop = 1.0, { 0, 0, 0, 0, 0 }, { 0.24, -8, 0, 6, -0.35, ra = { 36, 14, 112 }, la = { 36, 14, 112 }, rl = { -24, 8, 20 }, ll = { 22, 6, 30 } }, { 0.36, 18, 0, -8, -0.55, ra = { 92, 4, 4 }, la = { 92, 4, 4 }, rl = { -38, 8, 14 }, ll = { 40, 6, 52 } }, { 0.75, 14, 0, -6, -0.5, ra = { 88, 6, 10 }, la = { 88, 6, 10 }, rl = { -36, 8, 14 }, ll = { 38, 6, 50 } }, { 1.0, 0, 0, 0, 0 } },
	hold = { go = 0.5, stop = 3.2, { 0, 0, 0, 0, 0 }, { 0.3, 4, -26, 0, -0.5, ra = { -20, 24, 96 }, la = { 30, 18, 86 }, rl = { -26, 10, 26 }, ll = { 28, 8, 38 } }, { 0.5, 16, 0, -4, -0.6, ra = { 90, 4, 2 }, la = { 86, 0, 8 }, rl = { -40, 9, 14 }, ll = { 42, 7, 54 } }, { 2.8, 19, 0, -5, -0.66, ra = { 91, 4, 6 }, la = { 87, 0, 12 }, rl = { -42, 9, 14 }, ll = { 44, 7, 58 } }, { 3.2, 0, 0, 0, 0 } },
	slam = { go = 0.5, stop = 1.35, { 0, 0, 0, 0, 0 }, { 0.3, -14, 0, 14, 0.15, ra = { 168, 8, 26 }, la = { 168, 8, 26 }, rl = { -10, 6, 8 }, ll = { 12, 6, 12 } }, { 0.42, -17, 0, 16, 0.22, ra = { 176, 8, 32 }, la = { 176, 8, 32 }, rl = { -12, 6, 10 }, ll = { 14, 6, 14 } }, { 0.5, 44, 0, -18, -1.15, ra = { 62, 8, 4 }, la = { 62, 8, 4 }, rl = { 62, 14, 104 }, ll = { 44, 14, 96 } }, { 0.9, 40, 0, -10, -1.1, ra = { 58, 9, 6 }, la = { 58, 9, 6 }, rl = { 60, 14, 102 }, ll = { 42, 14, 94 } }, { 1.35, 0, 0, 0, 0 } },
	stomp = { go = 0.42, stop = 1.0, { 0, 0, 0, 0, 0 }, { 0.3, -8, 0, 4, 0, ra = { -20, 44, 50 }, la = { -20, 44, 50 }, rl = { 88, 10, 96 }, ll = { -4, 4, 6 } }, { 0.42, 14, 0, -10, -0.5, ra = { 20, 52, 30 }, la = { 20, 52, 30 }, rl = { 26, 12, 38 }, ll = { 20, 10, 46 } }, { 0.65, 12, 0, -6, -0.45, ra = { 14, 48, 30 }, la = { 14, 48, 30 }, rl = { 24, 12, 36 }, ll = { 18, 10, 42 } }, { 1.0, 0, 0, 0, 0 } },
	raise = { go = 0.42, stop = 1.5, { 0, 0, 0, 0, 0 }, { 0.26, 24, 0, -16, -0.7, ra = { 30, 20, 40 }, la = { 30, 20, 40 }, rl = { 40, 10, 70 }, ll = { 30, 10, 66 } }, { 0.46, -13, 0, 18, 0.1, ra = { 150, 26, 18 }, la = { 150, 26, 18 }, rl = { -6, 8, 4 }, ll = { 8, 8, 8 } }, { 1.1, -15, 0, 20, 0.12, ra = { 156, 28, 14 }, la = { 156, 28, 14 }, rl = { -6, 8, 4 }, ll = { 8, 8, 8 } }, { 1.5, 0, 0, 0, 0 } },
	point = { go = 0.24, stop = 1.0, { 0, 0, 0, 0, 0 }, { 0.14, -4, -24, 0, 0, ra = { 40, 30, 110 }, la = { -10, 12, 20 } }, { 0.25, 8, 20, -2, -0.1, ra = { 96, 2, 0 }, la = { -24, 18, 34 }, rl = { -14, 4, 8 }, ll = { 16, 4, 14 } }, { 0.7, 7, 18, -2, -0.1, ra = { 94, 2, 2 }, la = { -22, 18, 32 }, rl = { -14, 4, 8 }, ll = { 16, 4, 14 } }, { 1.0, 0, 0, 0, 0 } },
	sweep = { go = 0.3, stop = 0.9, { 0, 0, 0, 0, 0 }, { 0.22, 6, 58, 0, -0.35, ra = { 74, -44, 40 }, la = { -14, 30, 40 }, rl = { 14, 10, 28 }, ll = { -14, 12, 18 } }, { 0.34, 14, -40, 0, -0.45, ra = { 82, 52, 6 }, la = { -30, 36, 46 }, rl = { -24, 12, 18 }, ll = { 30, 10, 40 } }, { 0.5, 12, -56, 0, -0.42, ra = { 66, 78, 14 }, la = { -34, 38, 48 }, rl = { -26, 12, 18 }, ll = { 30, 10, 40 } }, { 0.9, 0, 0, 0, 0 } },
	pull = { go = 0.45, stop = 1.5, { 0, 0, 0, 0, 0 }, { 0.25, 20, 0, -4, -0.3, ra = { 96, 8, 6 }, la = { 90, 8, 10 }, rl = { -20, 8, 14 }, ll = { 30, 6, 34 } }, { 0.55, -24, -14, 10, -0.75, ra = { 36, 18, 104 }, la = { 50, 16, 92 }, rl = { 36, 10, 74 }, ll = { 26, 12, 30 } }, { 1.15, -27, -16, 10, -0.82, ra = { 30, 20, 112 }, la = { 46, 18, 98 }, rl = { 38, 10, 80 }, ll = { 28, 12, 32 } }, { 1.5, 0, 0, 0, 0 } },
	roar = { go = 0.45, stop = 1.9, { 0, 0, 0, 0, 0 }, { 0.32, 22, 0, -22, -0.45, ra = { 40, -18, 100 }, la = { 40, -18, 100 }, rl = { 24, 12, 50 }, ll = { 24, 12, 50 } }, { 0.5, -20, 0, 30, -0.3, ra = { 8, 78, 26 }, la = { 8, 78, 26 }, rl = { -4, 18, 24 }, ll = { 4, 18, 24 } }, { 1.5, -22, 0, 32, -0.34, ra = { 6, 82, 30 }, la = { 6, 82, 30 }, rl = { -4, 18, 26 }, ll = { 4, 18, 26 } }, { 1.9, 0, 0, 0, 0 } },
	float = { go = 0.6, stop = 3.4, { 0, 0, 0, 0, 0 }, { 0.3, 18, 0, -12, -0.7, ra = { 18, 14, 40 }, la = { 18, 14, 40 }, rl = { 40, 8, 74 }, ll = { 40, 8, 74 } }, { 0.8, -8, 0, 10, 4.4, ra = { 20, 52, 30 }, la = { 20, 52, 30 }, rl = { -10, 5, 18 }, ll = { 14, 5, 44 } }, { 2.9, -6, 0, 8, 5.2, ra = { 26, 60, 24 }, la = { 26, 60, 24 }, rl = { -12, 5, 22 }, ll = { 16, 5, 48 } }, { 3.4, 0, 0, 0, 0 } },
	draw = { go = 0.5, stop = 1.3, { 0, 0, 0, 0, 0 }, { 0.3, 24, 50, -6, -0.6, ra = { 38, -46, 60 }, la = { 22, 4, 60 }, rl = { 36, 10, 66 }, ll = { -18, 10, 24 } }, { 0.48, 27, 56, -6, -0.66, ra = { 36, -50, 62 }, la = { 22, 4, 62 }, rl = { 38, 10, 70 }, ll = { -20, 10, 26 } }, { 0.56, 12, -46, 0, -0.5, ra = { 92, 74, 2 }, la = { -20, 24, 60 }, rl = { 34, 10, 52 }, ll = { -34, 10, 14 } }, { 1.0, 10, -48, 0, -0.5, ra = { 84, 80, 6 }, la = { -20, 24, 60 }, rl = { 34, 10, 52 }, ll = { -34, 10, 14 } }, { 1.3, 0, 0, 0, 0 } },
	kick = { go = 0.36, stop = 0.95, { 0, 0, 0, 0, 0 }, { 0.22, -6, -26, 0, -0.2, ra = { -30, 40, 50 }, la = { 40, 30, 50 }, rl = { -34, 6, 82 }, ll = { 6, 6, 20 } }, { 0.36, -22, 16, 14, 0.05, ra = { 40, 52, 30 }, la = { -36, 46, 40 }, rl = { 98, 2, 4 }, ll = { -6, 6, 12 } }, { 0.52, -16, 18, 10, 0, ra = { 34, 50, 34 }, la = { -30, 44, 40 }, rl = { 76, 2, 24 }, ll = { -6, 6, 14 } }, { 0.95, 0, 0, 0, 0 } },
	ride = { go = 0.3, stop = 3, { 0, 0, 0, 0, 0 }, { 0.3, 14, -58, 0, -0.9, ra = { 30, 66, 20 }, la = { 20, 70, 20 }, rl = { 34, 24, 62 }, ll = { 26, 26, 58 } }, { 2.6, 16, -62, 0, -0.95, ra = { 34, 72, 16 }, la = { 14, 62, 24 }, rl = { 36, 24, 66 }, ll = { 28, 26, 60 } }, { 3, 0, 0, 0, 0 } },
}
Acting.poses = P
local LIMBS = { "ra", "la", "rl", "ll" }
local ZERO = { 0, 0, 0 }
-- The pose at time t, with small life in it: nobody ever freezes.
function Acting.at(name: string, t: number, stretch: number?): any
	local list = P[name]
	assert(list, "[MoveKit] no pose called " .. name)
	if stretch and stretch > 0 and t > list.go + 0.12 then -- a longer hold: time runs slower between the blow and the end
		local tail = list.stop - 0.45
		t = if t < tail + stretch then list.go + 0.12 + (t - list.go - 0.12) * (tail - list.go - 0.12) / math.max(0.05, tail + stretch - list.go - 0.12) else t - stretch
	end
	local a, b = list[1], list[#list]
	for i = 2, #list do
		if t < list[i][1] then
			a, b = list[i - 1], list[i]
			break
		end
		a = list[i]
	end
	local span = b[1] - a[1]
	local k = if span > 0 then math.clamp((t - a[1]) / span, 0, 1) else 1
	k = if span < 0.13 then k ^ 1.6 else Num.soft(k) -- the blow itself gets faster and faster
	local out: any = { lean = 0, turn = 0, nod = 0, y = 0, weight = Num.part(t, 0, 0.08) * (1 - Num.part(t, list.stop - 0.12, list.stop)) }
	out.lean, out.turn, out.nod, out.y = Num.mix(a[2], b[2], k), Num.mix(a[3], b[3], k), Num.mix(a[4], b[4], k), Num.mix(a[5], b[5], k)
	local strain = if t > list.go and t < list.stop - 0.3 then 1 else 0.3
	for n, l in LIMBS do
		local u, v = a[l] or ZERO, b[l] or ZERO
		local q = {}
		for i = 1, 3 do
			q[i] = Num.mix(u[i], v[i], k) + strain * math.sin(t * 47 + n * 2 + i) * 0.9
		end
		out[l] = q
	end
	out.lean += math.sin(t * 5) * 1.2
	return out
end
-- What a victim does. kind: "held" kicks and struggles, "duck" shields the face, "hang" is limp.
function Acting.victim(kind: string, t: number, seed: number): any
	local s, c = math.sin, math.cos
	if kind == "held" then
		local tired = 1 - 0.5 * Num.part(t, 0.5, 4)
		return { weight = Num.part(t, 0, 0.15), lean = -8 + 9 * s(t * 7 + seed), turn = 14 * s(t * 5.3 + seed), nod = 12 * s(t * 6), y = 0, ra = { 74 + 38 * tired * s(t * 11 + seed), 52, 40 + 30 * s(t * 13) }, la = { 70 + 40 * tired * s(t * 10.2 + seed + 2), 54, 44 + 30 * c(t * 12) }, rl = { 26 * tired * s(t * 9 + seed), 10, 44 + 26 * s(t * 9.6) }, ll = { -26 * tired * s(t * 9.4 + seed), 10, 44 + 26 * c(t * 9) } }
	elseif kind == "hang" then
		return { weight = Num.part(t, 0, 0.2), lean = 16, turn = 6 * s(t * 2), nod = -30, y = 0, ra = { 10, 14, 16 }, la = { 8, 16, 14 }, rl = { 10 + 6 * s(t * 3), 5, 20 }, ll = { -4 + 6 * c(t * 3), 5, 26 } }
	end
	if kind == "fling" then -- thrown backwards through the air, then on the knees and up again
		local air = 1 - Num.soft(Num.part(t, 0.5, 0.75))
		local w = Num.part(t, 0, 0.07) * (1 - Num.soft(Num.part(t, 0.75, 1.1)))
		return { weight = w, lean = -34 * air + 30 * (1 - air), turn = 24 * s(seed * 9), nod = -26 * air, y = -0.9 * (1 - air), ra = { 96 * air + 30 + 26 * s(t * 17 + seed), 58 * air + 14, 34 }, la = { 88 * air + 34 + 26 * c(t * 15 + seed), 62 * air + 14, 30 }, rl = { 58 + 16 * s(t * 12), 14, 34 + 50 * (1 - air) }, ll = { 34 - 16 * s(t * 12), 14, 26 + 60 * (1 - air) } }
	end
	local k = Num.over(Num.part(t, 0.06, 0.2), 0.08) * (1 - Num.soft(Num.part(t, 0.75 + seed % 1 * 0.3, 1.5)))
	return { weight = k, lean = 26, turn = 18 * (seed % 2 - 0.5), nod = -14, y = -0.55, ra = { 118, -8, 86 }, la = { 104, -4, 94 }, rl = { 40, 8, 62 }, ll = { 10, 10, 50 } }
end
local NAMES = {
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
function Acting.apply(model: Instance, q: any)
	local r, w = Acting.rig(model), q.weight
	if w <= 0.001 then
		return
	end
	local A = CFrame.Angles
	local r6 = r.waist == nil
	local bow = A(R(-q.lean), R(q.turn), 0)
	set(r.hip, CFrame.new(0, q.y, 0) * (if r6 then bow else A(R(-q.lean * 0.35), R(q.turn * 0.45), 0)), w)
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
