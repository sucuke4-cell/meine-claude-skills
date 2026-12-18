-- FightDirector: 15 s R6 fight, posed + filmed by script (skill fight-choreo rules)
-- Roblox Studio: put this ModuleScript in ReplicatedStorage. Build the arena + fighters first (build_fight_scene.lua, Edit).
-- Playtest, then on the Client: local M = require(ReplicatedStorage.FightDirector); M.Setup(); M.Preview(t) for stills; M.Play() to run.
-- M.Events = {name, realTimeSincePlay} for every sound cue (use it to place earshot SFX in the recorded video).
local M = {}
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local C = Vector3.new(0, 0, -100)
local FLOOR = 1.05
local PI = math.pi
local function v(x, y, z) return {x or 0, y or 0, z or 0} end

-- angles in radians. arms/legs {x = forward raise, y, z = sideways (right +, left - = outward)}; lean forward +, tw = waist twist
local POSES = {
	stance = {lean = 0.18, tw = 0.25, nod = -0.1, hy = 0, rs = v(1.9, 0, -0.35), ls = v(1.6, 0, 0.35), rh = v(-0.35, 0, 0.18), lh = v(0.4, 0, -0.18)},
	guard = {lean = 0.12, tw = 0, nod = -0.25, hy = 0, rs = v(2.15, 0, -0.75), ls = v(2.05, 0, 0.75), rh = v(-0.3, 0, 0.2), lh = v(0.35, 0, -0.2)},
	windR = {lean = 0.05, tw = 0.7, nod = 0, hy = -0.3, rs = v(-0.7, 0, 0.5), ls = v(1.7, 0, 0.4), rh = v(-0.4, 0, 0.2), lh = v(0.45, 0, -0.2)},
	punchR = {lean = 0.38, tw = -0.45, nod = 0.05, hy = 0.2, rs = v(1.62, 0, -0.1), ls = v(1.8, 0, 0.5), rh = v(-0.55, 0, 0.12), lh = v(0.6, 0, -0.12)},
	windL = {lean = 0.05, tw = -0.6, nod = 0, hy = 0.3, rs = v(1.8, 0, -0.4), ls = v(-0.7, 0, -0.5), rh = v(-0.4, 0, 0.2), lh = v(0.45, 0, -0.2)},
	punchL = {lean = 0.38, tw = 0.45, nod = 0.05, hy = -0.2, rs = v(1.8, 0, -0.5), ls = v(1.62, 0, 0.1), rh = v(-0.55, 0, 0.12), lh = v(0.6, 0, -0.12)},
	dodge = {lean = -0.6, tw = 0.1, nod = 0.3, hy = 0, rs = v(1.3, 0, 0.6), ls = v(1.3, 0, -0.6), rh = v(0.45, 0, 0.2), lh = v(-0.35, 0, -0.2)},
	kickWind = {lean = 0.1, tw = 0.9, nod = 0, hy = -0.4, rs = v(0.6, 0, 1.0), ls = v(1.4, 0, -0.6), rh = v(-0.3, 0, 0.3), lh = v(0.1, 0, -0.1)},
	kick = {lean = -0.35, tw = -0.2, nod = -0.1, hy = 0.2, rs = v(0.4, 0, 1.3), ls = v(1.2, 0, -1.0), rh = v(1.5, 0, 0.9), lh = v(-0.1, 0, -0.1)},
	hurt = {lean = -0.55, tw = 0.2, nod = 0.5, hy = 0, rs = v(0.9, 0, 0.9), ls = v(0.7, 0, -1.0), rh = v(0.5, 0, 0.3), lh = v(-0.2, 0, -0.25)},
	hurtS = {lean = -0.3, tw = 0.3, nod = 0.35, hy = 0.2, rs = v(1.4, 0, 0.4), ls = v(1.3, 0, -0.4), rh = v(-0.2, 0, 0.15), lh = v(0.25, 0, -0.15)},
	land = {lean = 0.75, tw = 0.1, nod = -0.45, hy = 0, rs = v(0.5, 0, 0.25), ls = v(-0.5, 0, -0.6), rh = v(1.1, 0, 0.15), lh = v(-0.8, 0, -0.1)},
	dash = {lean = 0.7, tw = 0, nod = -0.5, hy = 0, rs = v(-1.0, 0, 0.25), ls = v(-1.0, 0, -0.25), rh = v(0.8, 0, 0.05), lh = v(-0.8, 0, -0.05)},
	low = {lean = 0.55, tw = 0.6, nod = -0.4, hy = -0.2, rs = v(-0.5, 0, 0.4), ls = v(1.6, 0, 0.3), rh = v(-0.6, 0, 0.25), lh = v(0.7, 0, -0.25)},
	upper = {lean = -0.2, tw = -0.4, nod = 0.4, hy = 0, rs = v(3.0, 0, -0.15), ls = v(1.2, 0, 0.5), rh = v(-0.4, 0, 0.1), lh = v(0.5, 0, -0.1)},
	launched = {lean = -0.6, tw = 0, nod = 0.6, hy = 0, rs = v(2.5, 0, 0.7), ls = v(2.5, 0, -0.7), rh = v(0.4, 0, 0.25), lh = v(-0.1, 0, -0.25)},
	tuck = {lean = 0.5, tw = 0, nod = -0.3, hy = 0, rs = v(1.3, 0, 0.5), ls = v(1.3, 0, -0.5), rh = v(1.7, 0, 0.1), lh = v(1.5, 0, -0.1)},
	axeUp = {lean = -0.25, tw = 0, nod = 0.1, hy = 0, rs = v(1.0, 0, 1.0), ls = v(1.0, 0, -1.0), rh = v(2.8, 0, 0), lh = v(-0.3, 0, 0)},
	axeDown = {lean = 0.35, tw = 0, nod = -0.3, hy = 0, rs = v(0.6, 0, 1.2), ls = v(0.6, 0, -1.2), rh = v(0.3, 0, 0), lh = v(-0.6, 0, 0)},
	lying = {lean = -0.1, tw = 0, nod = 0.2, hy = 0.3, rs = v(0.2, 0, 1.2), ls = v(0.3, 0, -1.1), rh = v(0.1, 0, 0.2), lh = v(0.3, 0, -0.2)},
	kneel = {lean = 0.6, tw = 0.15, nod = -0.7, hy = 0.2, rs = v(0.7, 0, 0.35), ls = v(0.5, 0, -0.45), rh = v(1.35, 0, 0.2), lh = v(1.15, 0, -0.25)},
	ready = {lean = 0.05, tw = 0.15, nod = 0, hy = 0, rs = v(0.25, 0, 0.35), ls = v(0.2, 0, -0.3), rh = v(-0.15, 0, 0.15), lh = v(0.15, 0, -0.15)},
	smirk = {lean = 0.1, tw = 0.25, nod = 0.15, hy = -0.25, rs = v(1.7, 0, -0.35), ls = v(1.4, 0, 0.35), rh = v(-0.35, 0, 0.18), lh = v(0.4, 0, -0.18)},
}

local HR, RR = -PI / 2, PI / 2
local KEYS = {
	Hero = {
		{t = 0, p = "stance", x = -5, ry = HR}, {t = 2.3, p = "stance", x = -5}, {t = 2.45, p = "guard", x = -4.8},
		{t = 2.62, p = "guard", x = -5.2, e = "snap"}, {t = 3.0, p = "guard", x = -5.1}, {t = 3.15, p = "stance", x = -5.0},
		{t = 3.3, p = "dodge", x = -5.6, e = "snap"}, {t = 3.6, p = "stance", x = -4.6}, {t = 3.68, p = "windR", x = -4.3},
		{t = 3.8, p = "punchR", x = -3.7, e = "snap"}, {t = 4.2, p = "stance", x = -3.9}, {t = 4.8, p = "stance", x = -3.9},
		{t = 4.9, p = "hurt", x = -4.6, e = "snap"}, {t = 5.45, p = "hurt", x = -10.5, arc = 2.2}, {t = 5.7, p = "land", x = -12.0, e = "snap"},
		{t = 6.2, p = "land", x = -12.6}, {t = 7.0, p = "land", x = -12.6}, {t = 7.35, p = "stance", x = -12.2},
		{t = 7.55, p = "dash", x = -10.5}, {t = 7.95, p = "dash", x = -4.0}, {t = 8.02, p = "punchL", x = -3.4, e = "snap"},
		{t = 8.15, p = "windR", x = -3.3}, {t = 8.27, p = "punchR", x = -3.0, e = "snap"}, {t = 8.4, p = "windL", x = -3.0},
		{t = 8.52, p = "punchL", x = -2.7, e = "snap"}, {t = 8.85, p = "low", x = -2.4}, {t = 9.02, p = "upper", x = -1.8, e = "snap"},
		{t = 9.35, p = "upper", x = -1.7}, {t = 9.5, p = "low", x = -1.6}, {t = 9.75, p = "tuck", x = -1.2, air = 5, rx = -PI},
		{t = 10.15, p = "tuck", x = -0.6, air = 10.5, rx = -2 * PI}, {t = 10.35, p = "axeUp", x = -0.4, air = 11.8},
		{t = 10.5, p = "axeDown", x = -0.2, air = 11.2, e = "snap"}, {t = 10.95, p = "land", x = -1.4, air = 0, e = "snap"},
		{t = 11.6, p = "land", x = -1.4}, {t = 12.2, p = "ready", x = -1.4}, {t = 13.2, p = "ready", x = -1.4},
	},
	Rival = { -- all x get +1.2 in Setup (spacing fix found in the stills)
		{t = 0, p = "stance", x = 5, ry = RR}, {t = 1.8, p = "stance", x = 5}, {t = 2.25, p = "dash", x = 0.5},
		{t = 2.42, p = "windR", x = -1.2}, {t = 2.6, p = "punchR", x = -2.0, e = "snap"}, {t = 2.95, p = "stance", x = -1.7},
		{t = 3.12, p = "windL", x = -1.8}, {t = 3.3, p = "punchL", x = -2.4, e = "snap"}, {t = 3.65, p = "stance", x = -2.2},
		{t = 3.8, p = "stance", x = -2.2}, {t = 3.9, p = "hurtS", x = -1.3, e = "snap"}, {t = 4.25, p = "stance", x = -0.9},
		{t = 4.55, p = "kickWind", x = -1.9}, {t = 4.85, p = "kick", x = -2.7, e = "snap"}, {t = 5.3, p = "kick", x = -2.5},
		{t = 5.6, p = "stance", x = -1.4}, {t = 6.0, p = "smirk", x = -1.4}, {t = 7.0, p = "smirk", x = -1.4},
		{t = 7.5, p = "stance", x = -1.4}, {t = 7.95, p = "guard", x = -1.4}, {t = 8.05, p = "hurtS", x = -1.0, e = "snap"},
		{t = 8.2, p = "guard", x = -0.9}, {t = 8.3, p = "hurtS", x = -0.6, e = "snap"}, {t = 8.45, p = "guard", x = -0.5},
		{t = 8.55, p = "hurt", x = -0.2, e = "snap"}, {t = 8.95, p = "hurtS", x = -0.2}, {t = 9.05, p = "launched", x = 0.0, air = 1.0, e = "snap"},
		{t = 9.6, p = "launched", x = 0.3, air = 8, rx = 0.6}, {t = 10.35, p = "launched", x = 0.5, air = 11.5, rx = 1.2},
		{t = 10.5, p = "launched", x = 0.5, air = 11.2}, {t = 10.55, p = "hurt", x = 0.6, air = 10.5, rx = 1.4, e = "snap"},
		{t = 10.8, p = "lying", x = 1.0, air = 0, rx = PI / 2, e = "snap"}, {t = 11.5, p = "lying", x = 1.0},
		{t = 12.4, p = "kneel", x = 1.6, rx = 0}, {t = 13.2, p = "kneel", x = 1.6},
	},
}
local END_T = 13.2
local SLOW0, SLOW1, SLOW_RATE = 9.55, 10.6, 0.45

local HITS = {
	{t = 2.6, tgt = "Hero", hold = 0.07, n = 18},
	{t = 3.8, tgt = "Rival", hold = 0.08, n = 22},
	{t = 4.85, tgt = "Hero", hold = 0.14, n = 40, flash = 0.45, shake = 0.5},
	{t = 8.02, tgt = "Rival", hold = 0.06, n = 16},
	{t = 8.27, tgt = "Rival", hold = 0.06, n = 16},
	{t = 8.52, tgt = "Rival", hold = 0.09, n = 24, shake = 0.25},
	{t = 9.02, tgt = "Rival", hold = 0.16, n = 45, red = true, flash = 0.3, shake = 0.6},
	{t = 10.5, tgt = "Rival", hold = 0.12, n = 45, flash = 0.5, shake = 0.5},
	{t = 10.8, tgt = "Rival", hold = 0.1, n = 30, ring = true, flash = 0.4, shake = 0.9, ground = true},
}
local SOUNDS = {
	{t = 2.25, name = "dash"}, {t = 2.45, name = "whoosh"}, {t = 2.6, name = "block"}, {t = 3.15, name = "whoosh"},
	{t = 3.72, name = "whoosh"}, {t = 3.8, name = "punch"}, {t = 4.6, name = "whoosh_big"}, {t = 4.85, name = "kick_hit"},
	{t = 5.7, name = "body_land"}, {t = 7.55, name = "dash"}, {t = 8.02, name = "punch"}, {t = 8.27, name = "punch"},
	{t = 8.52, name = "punch"}, {t = 9.02, name = "uppercut"}, {t = 9.6, name = "jump"}, {t = 10.38, name = "whoosh_big"},
	{t = 10.5, name = "kick_hit"}, {t = 10.8, name = "slam"}, {t = 10.95, name = "land"},
}

local function ease(u, e)
	if e == "snap" then return 1 - (1 - u) ^ 4 elseif e == "lin" then return u end
	return u * u * (3 - 2 * u)
end
local function lerp(a, b, u) return a + (b - a) * u end

local function prep(keys)
	local prev = {x = 0, z = 0, air = 0, ry = 0, rx = 0}
	for i = 1, #keys do
		local k = keys[i]
		for _, f in {"x", "z", "air", "ry", "rx"} do if k[f] == nil then k[f] = prev[f] end end
		k.arc = k.arc or 0
		prev = k
	end
end

local function sample(keys, t)
	if t <= keys[1].t then return keys[1], keys[1], 0 end
	for i = 1, #keys - 1 do
		local a, b = keys[i], keys[i + 1]
		if t < b.t then return a, b, (t - a.t) / (b.t - a.t) end
	end
	return keys[#keys], keys[#keys], 0
end

local function blendPose(pa, pb, u)
	local o = {}
	for _, f in {"lean", "tw", "nod", "hy"} do o[f] = lerp(pa[f], pb[f], u) end
	for _, f in {"rs", "ls", "rh", "lh"} do o[f] = {lerp(pa[f][1], pb[f][1], u), lerp(pa[f][2], pb[f][2], u), lerp(pa[f][3], pb[f][3], u)} end
	return o
end

local BODY = {"Torso", "Head", "RArm", "LArm", "RLeg", "LLeg"}
local fighters = {}

local function bodyCFs(s, P)
	local F = CFrame.new(C.X + s.x, 0, C.Z + s.z) * CFrame.Angles(0, s.ry, 0) * CFrame.Angles(s.rx, 0, 0)
	local W = F * CFrame.Angles(0, P.tw, 0) * CFrame.Angles(-P.lean, 0, 0)
	local T = W * CFrame.new(0, 1, 0)
	local out = {}
	out.Torso = T
	out.Head = T * CFrame.new(0, 1, 0) * CFrame.Angles(-P.nod, P.hy, 0) * CFrame.new(0, 0.6, 0)
	out.RArm = T * CFrame.new(1, 0.5, 0) * CFrame.Angles(P.rs[1], P.rs[2], P.rs[3]) * CFrame.new(0.5, -0.5, 0)
	out.LArm = T * CFrame.new(-1, 0.5, 0) * CFrame.Angles(P.ls[1], P.ls[2], P.ls[3]) * CFrame.new(-0.5, -0.5, 0)
	out.RLeg = F * CFrame.new(0.5, 0, 0) * CFrame.Angles(P.rh[1], P.rh[2], P.rh[3]) * CFrame.new(0, -1, 0)
	out.LLeg = F * CFrame.new(-0.5, 0, 0) * CFrame.Angles(P.lh[1], P.lh[2], P.lh[3]) * CFrame.new(0, -1, 0)
	return out
end

local function minY(cf, size)
	local hx, hy, hz = size.X / 2, size.Y / 2, size.Z / 2
	local m = math.huge
	for _, sx in {-1, 1} do for _, sy in {-1, 1} do for _, sz in {-1, 1} do
		local p = cf * Vector3.new(sx * hx, sy * hy, sz * hz)
		if p.Y < m then m = p.Y end
	end end end
	return m
end

-- poses every body part, then plants the lowest corner on the floor (+ air height)
local function poseFighter(f, t)
	local a, b, u = sample(f.keys, t)
	local eu = ease(u, b.e)
	local P = blendPose(POSES[a.p], POSES[b.p], eu)
	local s = {x = lerp(a.x, b.x, eu), z = lerp(a.z, b.z, eu), ry = lerp(a.ry, b.ry, eu), rx = lerp(a.rx, b.rx, eu)}
	local air = lerp(a.air, b.air, eu) + math.sin(PI * u) * b.arc
	local cfs = bodyCFs(s, P)
	local m = math.huge
	for _, n in BODY do m = math.min(m, minY(cfs[n], f.parts[n].Size)) end
	local lift = CFrame.new(0, FLOOR - m + air, 0)
	local list, cfl = {}, {}
	for _, n in BODY do
		local cf = lift * cfs[n]; f.cur[n] = cf
		table.insert(list, f.parts[n]); table.insert(cfl, cf)
	end
	for _, acc in f.acc do
		table.insert(list, acc.part); table.insert(cfl, f.cur[acc.bone] * acc.off)
	end
	workspace:BulkMoveTo(list, cfl, Enum.BulkMoveMode.FireCFrameChanged)
end

-- camera shots (scene time): {from, to, fn(u, S) -> pos, look, fov, roll}
local SHOTS = {
	{0, 1.8, function(u, S) return C + Vector3.new(lerp(-3, 3, u), lerp(3.2, 3.6, u), lerp(17, 14, u)), S.mid + Vector3.new(0, 0.5, 0), 55, 0.14 end},
	{1.8, 2.25, function(u, S) return S.Hh + Vector3.new(3.4, 0.25, 1.6), S.Hh, 40, -0.12 end},
	{2.25, 3.0, function(u, S) return S.mid + Vector3.new(u * 1.5, 2.2, 11.5), S.mid, 55, 0.1 end},
	{3.0, 3.55, function(u, S) return S.mid + Vector3.new(-1, -1.2, 9.5), S.mid + Vector3.new(0, 0.3, 0), 56, -0.18 end},
	{3.55, 4.4, function(u, S) return S.H + Vector3.new(-4.6, 2.2, 3.8), S.R, 52, 0.06 end},
	{4.4, 5.15, function(u, S) return S.mid + Vector3.new(0.5, -1.3, 12), S.mid + Vector3.new(0, 0.6, 0), 58, 0.2 end},
	{5.15, 6.0, function(u, S) return S.H + Vector3.new(1.5, 0.8, 9), S.H, 55, -0.1 end},
	{6.0, 7.0, function(u, S) return S.Rh + Vector3.new(-3.4, -0.9, 2.0 + u * 0.4), S.Rh, 42, 0.15 end},
	{7.0, 7.95, function(u, S) return S.H + Vector3.new(-3.5, 1.2, 4.5), S.H + Vector3.new(4, 0, 0), 58, 0.12 end},
	{7.95, 8.85, function(u, S) local a = lerp(1.1, 1.9, u); return S.R + Vector3.new(math.cos(a) * 6.5, 1.6, math.sin(a) * 6.5), S.mid, 55, -0.08 end},
	{8.85, 9.55, function(u, S) return S.mid + Vector3.new(1.5, -1.3, 9.5), S.mid + Vector3.new(0, 2.2, 0), 60, -0.2 end},
	{9.55, 10.6, function(u, S) local m = (S.H + S.R) / 2; return m + Vector3.new(1.5, -6, 13), m, 58, 0.1 end},
	{10.6, 11.4, function(u, S) return S.R + Vector3.new(7, 11, 12), S.R + Vector3.new(-1, 0, 0), 55, 0 end},
	{11.4, 12.2, function(u, S) return S.H + Vector3.new(-8, -0.6, 3.6), S.H + Vector3.new(4, -0.8, 0), 52, 0.08 end},
	{12.2, 99, function(u, S) return S.mid + Vector3.new(0, 0.5, lerp(10, 7.5, math.min(u, 1))), S.mid + Vector3.new(0, -0.3, 0), 52, 0.05 end},
}

local fx = {}
local function setupFX()
	local folder = workspace.FightScene.FX
	folder:ClearAllChildren()
	local function emitterPart(name)
		local p = Instance.new("Part"); p.Name = name; p.Anchored = true; p.CanCollide = false; p.Transparency = 1; p.Size = Vector3.new(0.2, 0.2, 0.2); p.Parent = folder
		return p
	end
	local sp = emitterPart("Spark")
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"; e.LightEmission = 1; e.Rate = 0; e.Enabled = false
	e.Color = ColorSequence.new(Color3.fromRGB(255, 255, 255), Color3.fromRGB(255, 150, 40))
	e.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0)})
	e.Speed = NumberRange.new(22, 45); e.Lifetime = NumberRange.new(0.12, 0.3); e.SpreadAngle = Vector2.new(180, 180); e.Drag = 6
	e.Parent = sp
	fx.spark = sp; fx.sparkE = e
	local dp = emitterPart("Dust")
	local d = Instance.new("ParticleEmitter")
	d.Texture = "rbxasset://textures/particles/smoke_main.dds"; d.Rate = 0; d.Enabled = false
	d.Color = ColorSequence.new(Color3.fromRGB(150, 145, 150)); d.Transparency = NumberSequence.new({NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, 1)})
	d.Size = NumberSequence.new({NumberSequenceKeypoint.new(0, 2), NumberSequenceKeypoint.new(1, 7)})
	d.Speed = NumberRange.new(8, 18); d.Lifetime = NumberRange.new(0.7, 1.3); d.SpreadAngle = Vector2.new(85, 85); d.Drag = 3
	d.Parent = dp
	fx.dust = dp; fx.dustE = d
	local burst = Instance.new("Part"); burst.Name = "Burst"; burst.Shape = Enum.PartType.Ball; burst.Material = Enum.Material.Neon
	burst.Color = Color3.fromRGB(255, 240, 200); burst.Anchored = true; burst.CanCollide = false; burst.CastShadow = false; burst.Transparency = 1; burst.Parent = folder
	fx.burst = burst
	local ring = Instance.new("Part"); ring.Name = "Ring"; ring.Shape = Enum.PartType.Cylinder; ring.Material = Enum.Material.Neon
	ring.Color = Color3.fromRGB(255, 255, 255); ring.Anchored = true; ring.CanCollide = false; ring.CastShadow = false; ring.Transparency = 1; ring.Parent = folder
	fx.ring = ring
	local gui = Instance.new("ScreenGui"); gui.Name = "FightGui"; gui.IgnoreGuiInset = true; gui.ResetOnSpawn = false
	local fr = Instance.new("Frame"); fr.Size = UDim2.fromScale(1, 1); fr.BackgroundColor3 = Color3.new(1, 1, 1); fr.BackgroundTransparency = 1; fr.BorderSizePixel = 0; fr.Parent = gui
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	fx.flash = fr
	fx.cc = Lighting:FindFirstChild("FightImpactCC")
	-- soft light that travels with the camera; dimmer when close (faces blew out white otherwise)
	local cl = emitterPart("CamLight")
	local pl = Instance.new("PointLight"); pl.Color = Color3.fromRGB(235, 225, 255); pl.Range = 30; pl.Brightness = 1.4; pl.Shadows = false; pl.Parent = cl
	fx.camLight = cl; fx.camLightL = pl
end

M.Events = {}
M.Running = false

function M.Setup()
	for _, name in {"Hero", "Rival"} do
		local model = workspace.FightScene:FindFirstChild(name)
		local f = {keys = KEYS[name], parts = {}, acc = {}, cur = {}}
		for _, n in BODY do f.parts[n] = model:FindFirstChild(n) end
		for _, p in model:GetChildren() do
			local bone = p:GetAttribute("Bone")
			if bone then table.insert(f.acc, {part = p, bone = bone, off = f.parts[bone].CFrame:ToObjectSpace(p.CFrame)}) end
		end
		if name == "Rival" and not M._shifted then for i = 1, #f.keys do if f.keys[i].x then f.keys[i].x += 1.2 end end M._shifted = true end
		prep(f.keys)
		fighters[name] = f
	end
	setupFX()
	local plr = Players.LocalPlayer
	local char = plr.Character
	if char and char:FindFirstChild("HumanoidRootPart") then char.HumanoidRootPart.Anchored = true; char:PivotTo(CFrame.new(0, 500, 300)) end
	pcall(function() game:GetService("StarterGui"):SetCoreGuiEnabled(Enum.CoreGuiType.All, false) end)
	pcall(function() game:GetService("StarterGui"):SetCore("TopbarEnabled", false) end)
	local cam = workspace.CurrentCamera
	cam.CameraType = Enum.CameraType.Scriptable
	-- the default camera scripts overwrite the camera otherwise
	pcall(function() RunService:UnbindFromRenderStep("FightCam") end)
	RunService:BindToRenderStep("FightCam", Enum.RenderPriority.Last.Value, function()
		if M.camCF then local c = workspace.CurrentCamera; c.CameraType = Enum.CameraType.Scriptable; c.CFrame = M.camCF; c.FieldOfView = M.camFov end
	end)
	M.Render(0, 0)
end

local shake = 0
function M.Render(t, dt)
	for _, f in fighters do poseFighter(f, t) end
	local S = {}
	S.H = fighters.Hero.cur.Torso.Position; S.R = fighters.Rival.cur.Torso.Position
	S.Hh = fighters.Hero.cur.Head.Position; S.Rh = fighters.Rival.cur.Head.Position
	S.mid = (S.H + S.R) / 2
	local shot = SHOTS[#SHOTS]
	for _, sh in SHOTS do if t >= sh[1] and t < sh[2] then shot = sh break end end
	local u = math.clamp((t - shot[1]) / math.max(shot[2] - shot[1], 0.01), 0, 1)
	local pos, look, fov, roll = shot[3](u, S)
	shake = math.max(0, shake - dt * 2.2)
	if shake > 0 then pos += Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * shake end
	if pos.Y < FLOOR + 0.4 then pos = Vector3.new(pos.X, FLOOR + 0.4, pos.Z) end
	M.camCF = CFrame.lookAt(pos, look) * CFrame.Angles(0, 0, roll); M.camFov = fov
	if fx.camLight then
		local dist = (look - pos).Magnitude
		fx.camLight.CFrame = CFrame.new(pos + Vector3.new(0, 1.5, 0))
		fx.camLightL.Brightness = math.clamp((dist - 1) * 0.16, 0.35, 1.8)
	end
	local cam = workspace.CurrentCamera
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = fov
	cam.CFrame = M.camCF
end

local function fireHit(h)
	local tgt = fighters[h.tgt].cur.Torso.Position
	local other = h.tgt == "Hero" and fighters.Rival.cur.Torso.Position or fighters.Hero.cur.Torso.Position
	local at = tgt + (other - tgt).Unit * 0.9
	if h.ground then at = Vector3.new(tgt.X, FLOOR + 0.3, tgt.Z) end
	fx.spark.CFrame = CFrame.new(at); fx.sparkE:Emit(h.n)
	local b = fx.burst; b.CFrame = CFrame.new(at)
	task.spawn(function()
		for i = 0, 6 do local k = i / 6; b.Size = Vector3.one * lerp(0.6, h.n > 30 and 4.5 or 2.6, k); b.Transparency = lerp(0.05, 1, k); task.wait() end
		b.Transparency = 1
	end)
	if h.flash then
		fx.flash.BackgroundTransparency = 1 - h.flash
		task.delay(0.07, function() fx.flash.BackgroundTransparency = 1 end)
	end
	if h.red and fx.cc then fx.cc.Enabled = true; task.delay(h.hold + 0.04, function() fx.cc.Enabled = false end) end
	if h.ring then
		local r = fx.ring
		task.spawn(function()
			for i = 0, 14 do local k = i / 14; local d = lerp(2, 28, k)
				r.Size = Vector3.new(0.25, d, d); r.CFrame = CFrame.new(Vector3.new(at.X, FLOOR + 0.15, at.Z)) * CFrame.Angles(0, 0, PI / 2)
				r.Transparency = lerp(0.1, 1, k); task.wait() end
			r.Transparency = 1
		end)
		fx.dust.CFrame = CFrame.new(Vector3.new(at.X, FLOOR + 0.3, at.Z)); fx.dustE:Emit(45)
	end
	shake = math.max(shake, h.shake or 0.12)
end

-- real-time playback: hit-stop holds + slow motion between SLOW0 and SLOW1
function M.Play()
	M.Events = {}
	M.Running = true
	local real, st, hold = 0, 0, 0
	local hi, si = 1, 1
	local conn
	conn = RunService.RenderStepped:Connect(function(dt)
		real += dt
		if hold > 0 then
			hold -= dt
		else
			local rate = (st >= SLOW0 and st < SLOW1) and SLOW_RATE or 1
			local nst = st + dt * rate
			while si <= #SOUNDS and SOUNDS[si].t <= nst do table.insert(M.Events, {SOUNDS[si].name, real}); si += 1 end
			if hi <= #HITS and HITS[hi].t <= nst then
				nst = HITS[hi].t; hold = HITS[hi].hold; fireHit(HITS[hi]); hi += 1
			end
			st = nst
		end
		M.Render(math.min(st, END_T), dt)
		if st >= END_T then
			table.insert(M.Events, {"END", real})
			conn:Disconnect(); M.Running = false
		end
	end)
end

M.Preview = function(t) M.Render(t, 0) end
return M
