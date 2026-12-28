-- StarTide: rain falls on the market square. The umbrella keeper gathers the night, it bursts out of him as a tide of stars, and with his closed umbrella
-- he cuts the rain clouds open. Our own idea, own people, own shapes, own sounds. Bodies: recordings of real people (Takes.luau) and keys.
local V3, CF, A, R, C = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local M = Enum.Material
local SPOT = V3(0, 0, -4)
local TALL = 1.55 -- size of the open umbrella
local COOL, GOLD, RED = C(124, 222, 255), C(255, 208, 138), C(196, 62, 58)

local function part(t: number, a: number, b: number): number return math.clamp((t - a) / (b - a), 0, 1) end
local function soft(u: number): number u = math.clamp(u, 0, 1); return u * u * (3 - 2 * u) end
local function out(u: number, p: number?): number return 1 - (1 - math.clamp(u, 0, 1)) ^ (p or 3) end
local function hash(n: number, m: number?): number local x = math.sin(n * 127.1 + (m or 0) * 311.7) * 43758.5453; return x - math.floor(x) end
local function keys(t: number, l: { any }): any -- numbers or Vector3
	if t <= l[1][1] then return l[1][2] end
	for i = 2, #l do if t < l[i][1] then return l[i - 1][2] + (l[i][2] - l[i - 1][2]) * soft((t - l[i - 1][1]) / (l[i][1] - l[i - 1][1])) end end
	return l[#l][2]
end

-- the moments of the story
local STOP, HANG, PLANT, GATHER, DARK, BURST = 2.9, 3.7, 5.55, 5.9, 8.0, 8.22
local DROP, LAND, PULL, RUN, OFF, CUT, DOWN = 12.3, 12.62, 14.55, 15.0, 16.32, 16.95, 18.25
local OPEN, SHUT, END = 20.6, 20.2, 24.2

-- ---- where he is ------------------------------------------------------------------------------------------------------------------------------------
local HIGH = 5.4
local function hover(t: number): number -- height of his feet
	if t < BURST then return 0 end
	if t < DROP then return HIGH * out((t - BURST) / 1.05, 2.6) + 0.22 * math.sin((t - BURST) * 2.1) * part(t, BURST + 0.8, BURST + 1.6) + 0.5 * soft(part(t, DROP - 0.3, DROP)) end
	if t < LAND then return (HIGH + 0.7) * (1 - part(t, DROP, LAND) ^ 2) end
	if t < OFF then return 0 end
	if t < DOWN then local k = part(t, OFF, DOWN); return 10.4 * 4 * k * (1 - k) * (1 + 0.25 * (1 - k)) end -- the leap
	return 0
end
local function ahead(t: number): number -- how far he has run to the front
	if t < RUN then return 0 end
	return keys(t, { { RUN, 0 }, { RUN + 0.3, 1.2 } }) + 12.5 * part(t, RUN + 0.2, OFF) ^ 1.15 + 6.2 * out(part(t, OFF, DOWN), 1.4)
end
local function me(t: number): Vector3 return SPOT + V3(0, hover(t), -ahead(t)) end -- his feet
local function easy(t: number): Vector3 return (me(t - 0.12) + me(t - 0.06) + me(t) + me(t + 0.06) + me(t + 0.12)) / 5 end -- what the camera follows
local LAST = SPOT + V3(0, 0, -ahead(DOWN))

local scene = {
	name = "StarTide", length = END, set = "Square", skipAfter = 1.5,
	slow = { { at = BURST + 0.34, speed = 0.07, last = 0.75, back = 0.5 }, { at = LAND + 0.13, speed = 0.1, last = 0.4, back = 0.35 }, { at = CUT + 0.05, speed = 0.04, last = 1.0, back = 0.45 } },
	cast = {
		hero = {
			look = { from = "keeper", brolly = false, tail = 10, scarf = C(206, 62, 56), trim = C(236, 176, 62) },
			plan = { stand = { V3(1.2, 0, 9.6), 5 }, { 0, go = { V3(0.2, 0, 1), SPOT }, speed = 5.1, step = 1.95, foot = "l" }, { STOP + 0.05, face = 0, time = 0.4 } },
			moods = { { 0, "calm" }, { STOP + 0.5, "focus" }, { HANG + 0.55, "shock" }, { HANG + 1.2, "focus" }, { GATHER + 0.2, "effort" }, { DARK - 0.05, "shut" }, { BURST, "shout" }, { BURST + 1.5, "effort" }, { BURST + 2.1, "focus" }, { DROP, "shout" }, { LAND + 0.4, "effort" }, { LAND + 1.3, "focus" },
				{ RUN + 0.7, "effort" }, { CUT - 0.12, "shout" }, { CUT + 0.6, "effort" }, { DOWN + 0.3, "tired" }, { DOWN + 1.2, "calm" }, { OPEN + 0.5, "smile" } },
			hands = { { 0, "fist", "loose" }, { HANG + 0.5, "fist", "open" }, { PLANT + 0.1, "open", "open" }, { GATHER + 0.25, "fist", "fist" }, { BURST, "open", "open" }, { DROP, "fist", "open" }, { PULL - 0.35, "open", "open" }, { PULL, "fist", "open" }, { SHUT, "fist", "loose" } },
		},
	},
}
local hero = scene.cast.hero
hero.move = function(t) local p = V3(0, hover(t), -ahead(t)); return if p.Magnitude > 1e-3 then CF(p) else nil end
local function strain(k: number): number return 0.2 + 1.5 * soft(k / 2.0) end
hero.acts = {
	-- tired walk in the rain, hood of the shoulders up
	{ at = 0, into = 0.01, out = 0.5, keys = { { -0.05, lean = 9, nod = -9, l1 = 6, l2 = 4, l3 = 26 }, { 1.4, lean = 10, nod = -11 }, { 2.7, lean = 8, nod = -12 } } },
	-- stands, looks down at the puddle, then at the drops that hang in the air
	{ at = STOP, into = 0.35, out = 0.3, keys = { { 0, lean = 9, nod = -14 }, { 0.6, lean = 15, nod = -20, turn = 7, y = -0.05, l1 = 12, l2 = 16, l3 = 34 }, { 1.2, lean = 6, nod = -2, turn = 3, l1 = 20, l2 = 20, l3 = 52 }, { 1.65, lean = -4, nod = 8, turn = -7, l1 = 48, l2 = 20, l3 = 78, y = -0.04 }, { 2.3, lean = -3, nod = 5, turn = -9, l1 = 56, l2 = 14, l3 = 70 }, { 2.6, lean = 4, nod = 0, turn = -5, l1 = 26, l2 = 20, l3 = 50 } } },
	-- rams the umbrella into the floor
	{ at = PLANT - 0.3, into = 0.12, out = 0.25, keys = { { 0, lean = -4, turn = -14, y = 0.03, l1 = 20, l2 = 26, l3 = 46 }, { 0.16, lean = -9, turn = -20, y = 0.06, nod = 4 }, { 0.3, lean = 21, turn = 12, y = -0.36, nod = -8, rf = { 0.3, 0, -0.2, 12 }, lf = { -0.3, 0, 0.2, 8 }, l1 = -22, l2 = 34, l3 = 40 }, { 0.5, lean = 18, turn = 9, y = -0.3 } } },
	{ at = GATHER - 0.05, take = "gather", into = 0.4, out = 0.05, last = BURST - GATHER + 0.12, pace = 1.0, strain = strain },
	{ at = BURST - 0.02, take = "burst", into = 0.05, out = 0.2, last = LAND - BURST + 0.1, pace = 4.6 / (LAND - BURST + 0.02) },
	{ at = LAND - 0.12, take = "land", into = 0.1, out = 0.45, last = 1.55, pace = 1.12, strain = function(k) return 0.6 * math.exp(-k * 1.5) end },
	{ at = PULL - 0.5, into = 0.3, out = 0.2, keys = { { 0, lean = 6, turn = -4 }, { 0.4, lean = 15, turn = -22, y = -0.22, nod = -2, rf = { 0.2, 0, 0.1, 10 }, lf = { -0.2, 0, -0.3, 4 } }, { 0.62, lean = 4, turn = 10, y = -0.05 }, { 0.9, lean = 22, turn = -12, y = -0.4, nod = 8, rf = { 0.25, 0, 0.7, 16, -20 }, lf = { -0.2, 0, -0.5, 4 } } } },
	{ at = RUN - 0.08, take = "leap", into = 0.18, out = 0.2, last = OFF - RUN + 0.5, pace = 1.0 },
	{ at = CUT - 0.62, take = "cut", from = 0.62, into = 0.32, out = 0.4, last = 1.5, pace = 1.0 }, -- the blow of the recording (1.14 s) falls on CUT - 0.1
	-- comes down softly, stands up, breathes out
	{ at = DOWN - 0.28, into = 0.2, out = 0.4, keys = { { 0, lean = 4, y = 0.02, rf = { 0.2, 0, -0.35, 8, 10 }, lf = { -0.2, 0, 0.25, 8, -20 } }, { 0.28, lean = 14, y = -0.2 }, { 0.46, lean = 30, y = -0.95, nod = -8, rf = { 0.3, 0, -0.55, 12 }, lf = { -0.3, 0, 0.55, 12, -26 }, l1 = 26, l2 = 36, l3 = 40 }, { 0.95, lean = 24, y = -0.78, nod = -14 }, { 1.7, lean = 4, y = -0.06, nod = 2, rf = { 0, 0, 0 }, lf = { 0, 0, 0 }, l1 = 4, l2 = 8, l3 = 16 }, { 2.3, lean = -7, nod = 10, y = 0.03 }, { 2.7, lean = 2, nod = 0, y = -0.03 } } },
	-- opens the umbrella, holds out his hand
	{ at = SHUT, into = 0.4, out = 0.4, keys = { { 0, lean = 0 }, { 0.4, lean = -3, nod = 6, turn = 6 }, { 1.2, lean = -2, nod = 4, turn = 4, side = 3 }, { 4, lean = -1, nod = 7, turn = -3, side = 4 } } },
}
hero.eyes = {
	{ 0, nil }, { STOP - 0.1, function(t) return SPOT + V3(0.3, 0, -1.9) end, 0.7 }, { HANG + 0.55, function(t) return SPOT + V3(-0.9, 5.2, -2.6) end, 0.95 }, { PLANT - 0.35, function() return SPOT + V3(1.6, 0, -1.6) end, 0.6 },
	{ PLANT + 0.35, function(t) return me(t) + V3(0, 3.6, -9) end, 0.6 }, { DARK - 0.1, nil }, { BURST + 1.75, function(t) return me(t) + V3(0, 4.2, -14) end, 0.75 }, { DROP, function(t) return SPOT + V3(0, 0, -3) end, 0.7 },
	{ LAND + 0.7, function(t) return SPOT + V3(-1, 3.6, -13) end, 0.85 }, { PULL - 0.45, function() return SPOT + V3(1.6, 1.5, -1.4) end, 0.5 }, { PULL + 0.12, function(t) return me(t) + V3(0, 5, -16) end, 0.8 },
	{ CUT - 0.3, function(t) return me(t) + V3(0, 24, -14) end, 0.8 }, { DOWN + 0.5, nil }, { DOWN + 1.2, function() return LAST + V3(-4, 26, -16) end, 0.9 }, { OPEN + 1.0, function(t, d) return d:hand("hero", "l").Position + V3(0, 0.5, 0) end, 0.7 }, { END - 1.3, function() return LAST + V3(-6, 24, -20) end, 0.8 },
}

-- ---- the umbrella ------------------------------------------------------------------------------------------------------------------------------------
-- its frame: tip at the origin, +Y from the handle to the tip, handle at -LONG
local LONG = 3.35
local STUCK = CF(SPOT + V3(1.75, -0.5, -1.35)) * A(math.pi - R(7), 0, R(9))
local function byHand(at: Vector3, dir: Vector3, side: Vector3): CFrame -- the handle at `at`, the tip away along dir
	local y = dir.Unit
	local x = side - y * side:Dot(y)
	x = if x.Magnitude > 0.05 then x.Unit else Vector3.xAxis
	return CFrame.fromMatrix(at + y * LONG, x, y, x:Cross(y))
end
-- where the right hand and the point of the umbrella go, seen from him (x right, y up, -z front)
local GRIP = { { PULL, V3(1.5, 2.5, -1.1) }, { PULL + 0.18, V3(1.4, 3.6, -0.5) }, { RUN, V3(1.45, 2.3, 0.75) }, { CUT - 0.34, V3(1.5, 2.5, 0.9) }, { CUT - 0.1, V3(1.35, 2.2, 0.55) }, { CUT, V3(0.95, 3.7, -1.55) }, { CUT + 0.07, V3(0.5, 5.7, -1.0) }, { CUT + 0.2, V3(0.35, 6.3, 0.1) }, { CUT + 0.9, V3(0.6, 5.9, 0.3) }, { DOWN, V3(1.4, 3.0, 0.2) }, { DOWN + 0.3, V3(1.55, 1.9, 0.3) }, { DOWN + 1.5, V3(1.25, 2.6, -0.5) }, { SHUT, V3(1.0, 3.2, -1.1) }, { OPEN, V3(0.75, 4.1, -1.0) } }
local AIM = { { PULL, V3(0.2, -1, -0.1) }, { PULL + 0.1, V3(0.3, -0.5, -0.9) }, { PULL + 0.22, V3(0.9, 0.5, -0.3) }, { RUN, V3(1, 0.16, 0.42) }, { OFF, V3(1, 0.05, 0.6) }, { CUT - 0.34, V3(0.45, -0.35, 1) }, { CUT - 0.1, V3(0.4, -0.9, 0.5) }, { CUT - 0.03, V3(0.3, -0.7, -0.8) }, { CUT + 0.02, V3(0.05, 0.35, -1) }, { CUT + 0.08, V3(-0.12, 1, -0.3) }, { CUT + 0.2, V3(-0.2, 0.95, 0.35) }, { CUT + 0.9, V3(-0.15, 0.9, 0.5) }, { DOWN, V3(0.8, -0.2, 0.6) }, { DOWN + 0.3, V3(0.9, -0.3, 0.45) }, { DOWN + 1.5, V3(0.3, -0.75, -0.5) }, { SHUT, V3(0.1, 0.4, -0.7) }, { OPEN - 0.1, V3(-0.1, 1, -0.1) }, { END, V3(-0.12, 1, 0.12) } }
local function brolly(t: number, base: CFrame): (CFrame, number)
	if t < PULL then
		local shoulder = base * CF(1.2, 5.62 + 0.05 * math.sin(t * 7), 1.2) * A(R(40), 0, R(-4))
		if t < PLANT - 0.32 then return shoulder, 0 end
		if t < PLANT then -- swung over the head and rammed down
			local k = part(t, PLANT - 0.32, PLANT)
			local up = base * CF(1.5, 7.9, -1.2) * A(R(10), 0, R(-10))
			local at = byHand(base * keys(k, { { 0, V3(1.0, 3.4, -0.4) }, { 0.5, V3(1.45, 5.6, -0.9) }, { 1, V3(1.62, 2.75, -1.25) } }), base:VectorToWorldSpace(keys(k, { { 0, V3(0.1, 0.8, 0.6) }, { 0.42, V3(0.5, 0.3, -0.4) }, { 0.7, V3(0.2, -1, -0.2) }, { 1, V3(0.1, -1, -0.08) } })), base.XVector)
			return shoulder:Lerp(at, soft(part(k, 0, 0.3))):Lerp(STUCK, soft(part(k, 0.85, 1))), 0
		end
		local z = 0.05 * math.exp(-(t - PLANT) * 5) * math.sin((t - PLANT) * 60) + (if t > GATHER then 0.012 * soft((t - GATHER) / 1.6) * math.sin(t * 71) else 0) + (if t > LAND then 0.05 * math.exp(-(t - LAND) * 4) * math.sin(t * 58) else 0)
		return STUCK * CF(0, 0, 0) * A(z, 0, z * 0.7), 0
	end
	local f = byHand(base * keys(t, GRIP), base:VectorToWorldSpace(keys(t, AIM)), base.XVector)
	local open = 0
	if t > OPEN then
		local k = part(t, OPEN, OPEN + 0.16)
		open = out(k, 2) * (1 + 0.24 * math.sin(part(t, OPEN + 0.12, OPEN + 0.7) * math.pi * 2.5) * (1 - part(t, OPEN + 0.12, OPEN + 0.7)))
	end
	return f, open
end
hero.reach = function(t, d, base)
	local r, l = nil, nil
	local down = base:VectorToWorldSpace(V3(0.9, -0.6, 0.2))
	if t < PLANT + 0.25 then
		local f = brolly(math.min(t, PLANT), base)
		r = { f * V3(0, -LONG + 0.15, 0), down, 1 - soft(part(t, PLANT + 0.1, PLANT + 0.25)) }
	elseif t > GATHER and t < BURST + 0.05 then -- fists pulled in at the hips, elbows out behind him
		local w = soft(part(t, GATHER + 0.15, GATHER + 0.75)) * (1 - part(t, BURST - 0.02, BURST + 0.04))
		local chest = d.kit and base * CF(0, 0, 0) or base
		local z = 0.05 * strain(t - GATHER) * math.sin(t * 63)
		r = { chest * V3(1.42 + z, 2.35, -0.95), base:VectorToWorldSpace(V3(0.9, 0.35, 0.9)), w }
		l = { chest * V3(-1.42 + z, 2.35, -0.95), base:VectorToWorldSpace(V3(-0.9, 0.35, 0.9)), w }
	elseif t > LAND - 0.1 and t < LAND + 1.1 then -- the fist in the ground
		r = { SPOT + V3(0.85, 0.42, -1.85), down, soft(part(t, LAND - 0.08, LAND + 0.02)) * (1 - soft(part(t, LAND + 0.75, LAND + 1.1))) }
	elseif t > PULL - 0.4 then
		local f = brolly(math.max(t, PULL), base)
		local grip = f * V3(0, -LONG + 0.12, 0)
		if t < PULL then grip = STUCK * V3(0, -LONG + 0.12, 0) end
		r = { grip, down, soft(part(t, PULL - 0.4, PULL - 0.05)) }
		if t > OPEN + 0.7 then l = { base * V3(-1.35, 3.35, -1.75), base:VectorToWorldSpace(V3(-0.6, -1, 0.3)), soft(part(t, OPEN + 0.7, OPEN + 1.4)), base * A(R(80), 0, 0) } end
	end
	return { r = r, l = l }
end

-- ---- how strong the tide is, and how the world answers ---------------------------------------------------------------------------------------------------
local function power(t: number): number
	return keys(t, { { GATHER - 0.1, 0 }, { GATHER + 0.5, 0.3 }, { DARK - 0.15, 0.62 }, { DARK, 0.04 }, { BURST + 0.12, 0 }, { BURST + 0.42, 0.7 }, { BURST + 0.9, 1.2 }, { BURST + 1.4, 1.08 }, { DROP, 0.9 }, { LAND + 0.1, 1.15 }, { LAND + 1, 0.8 }, { RUN, 0.95 }, { OFF, 0.8 }, { OFF + 0.2, 0.42 }, { CUT + 0.4, 0.4 }, { DOWN, 0.75 }, { DOWN + 1.2, 0.5 }, { SHUT + 0.6, 0.06 }, { SHUT + 0.9, 0 } })
end
local function glow(t: number): number -- his outline and his eyes
	return keys(t, { { HANG + 1.0, 0 }, { GATHER, 0.12 }, { DARK - 0.1, 0.75 }, { DARK, 0.25 }, { BURST, 1 }, { DOWN, 1 }, { DOWN + 1, 0.7 }, { SHUT + 0.6, 0 } })
end
-- rain: speed of the drops and how far they have fallen
local RAIN = { { 0, 62 }, { HANG - 0.7, 62 }, { HANG, 0.7 }, { PLANT, 0.5 }, { GATHER + 0.4, -2 }, { DARK - 0.1, -13 }, { DARK, 0 }, { BURST, 0 } }
local fallen = { 0 }
for i = 1, 1200 do fallen[i + 1] = fallen[i] + keys((i - 0.5) / 100, RAIN) / 100 end
local function fell(t: number): number local x = math.clamp(t * 100, 0, 1199); local i = math.floor(x); return fallen[i + 1] + (fallen[i + 2] - fallen[i + 1]) * (x - i) end
local function wet(t: number): number return if t < BURST then 1 elseif t < BURST + 0.12 then 1 - (t - BURST) / 0.12 else 0 end
scene.rain = function(s) return if s < HANG then 1 - part(s, HANG - 0.5, HANG) elseif s > LAND + 2 then 0 else 0 end

scene.lamps = function(s, i, at)
	local off = GATHER + 0.5 + 1.3 * hash(i, 3)
	if s < off - 0.5 then return 1 end
	if s < off then return if hash(math.floor(s * 24), i) > 0.4 then 1 else 0.2 end
	local on = DOWN + 1.1 + 1.3 * hash(i, 8)
	if s < on then return 0 end
	return if hash(math.floor(s * 26), i) > part(s, on, on + 0.5) + 0.15 then 0.2 else part(s, on, on + 0.5)
end
local SKYWAY = V3(-0.36, 0.84, -0.78).Unit -- the way the cut flies
local HOLE = CUT + 0.52
scene.sky = function(s)
	return { cover = keys(s, { { 0, 0.3 }, { GATHER, 0.34 }, { DARK, 0.42 }, { HOLE, 0.4 }, { HOLE + 1.6, -0.12 }, { END, -0.2 } }), stars = keys(s, { { 0, 0.15 }, { HOLE, 0.5 }, { HOLE + 1, 2.6 } }), hole = if s > HOLE then { SKYWAY, 1.5 * out(part(s, HOLE, HOLE + 2.6), 3) } else nil }
end
scene.looks = {
	{ at = 0, fade = 0, look = { Color = { Contrast = 0.09, Saturation = -0.08, TintColor = C(222, 234, 255) }, Lighting = { Brightness = 1.25 } } },
	{ at = HANG - 0.4, fade = 1, look = { Color = { Contrast = 0.12, Saturation = 0.04, TintColor = C(222, 230, 255) }, Lighting = { Brightness = 1.5 } } },
	{ at = GATHER + 0.4, fade = 1.4, look = { Color = { Contrast = 0.16, Saturation = 0.1, TintColor = C(214, 216, 255) }, Lighting = { Brightness = 0.55 } } },
	{ at = DARK - 0.04, fade = 0.06, look = { Color = { Contrast = 0.2, Saturation = -0.3, TintColor = C(120, 124, 170), Brightness = -0.06 }, Lighting = { Brightness = 0.12 } } },
	{ at = BURST, fade = 0.02, look = { Color = { Contrast = 0.12, Saturation = 0.18, TintColor = C(238, 238, 255) }, Lighting = { Brightness = 1.5 } } },
	{ at = HOLE, fade = 0.4, look = { Color = { Contrast = 0.1, Saturation = 0.14, TintColor = C(238, 240, 255) }, Lighting = { Brightness = 2.1 } } },
	{ at = DOWN + 1.2, fade = 1.6, look = { Color = { Contrast = 0.07, Saturation = 0.12, TintColor = C(250, 246, 246) }, Lighting = { Brightness = 1.7 } } },
}
scene.kicks = { { at = PLANT, power = 0.25, half = 0.1 }, { at = BURST + 0.02, power = 1.1, half = 0.3 }, { at = LAND + 0.01, power = 1.2, half = 0.24 }, { at = CUT + 0.02, power = 0.8, half = 0.2 }, { at = HOLE, power = 0.5, half = 0.3 }, { at = DOWN + 0.02, power = 0.2, half = 0.1 } }
scene.rumbles = { { from = GATHER + 0.4, to = DARK, power = 0.24, fadeIn = 1.6, fadeOut = 0.02 }, { from = BURST + 0.1, to = BURST + 1.6, power = 0.28, fadeIn = 0.05, fadeOut = 1.2 } }
scene.flashes = { { at = BURST, len = 0.12, power = 0.6, color = C(214, 230, 255) }, { at = LAND, len = 0.08, power = 0.35, color = C(200, 226, 255) }, { at = CUT + 0.01, len = 0.1, power = 0.6, color = C(228, 244, 255) }, { at = HOLE, len = 0.3, power = 0.45, color = C(214, 220, 255) } }

-- ---- camera ---------------------------------------------------------------------------------------------------------------------------------------------
local function near(x: number, y: number, z: number): any return function(s) return me(s) + V3(x, y, z) end end
local function calm(x: number, y: number, z: number): any return function(s) return easy(s) + V3(x, y, z) end end
local function round(deg: number, far: number, high: number): any return function(s) return me(s) + V3(math.sin(R(deg)) * far, high, -math.cos(R(deg)) * far) end end
scene.shots = {
	{ at = 0, name = "rain", hand = 0.5, keys = { { 0, V3(-12, 6.0, -13.5), V3(1, 3.4, 6), 40 }, { 1, V3(-7.2, 3.4, -13.2), V3(0.3, 3.5, -2.0), 40 } } },
	{ at = 2.35, name = "the puddle", hand = 0.6, keys = { { 0, V3(-2.6, 2.3, -11.2), V3(0.1, 0.9, -4.6), 40, 0, 0.3 }, { 0.45, V3(-2.0, 3.0, -10.6), V3(0.0, 0.35, -5.6), 38, 0, 0.3 }, { 1, V3(-1.3, 3.9, -9.9), V3(0.0, 0.2, -5.8), 38, 0, 0.3 } } },
	{ at = 4.05, name = "drops stand still", hand = 0.6, keys = { { 0, V3(-2.7, 4.5, -8.4), V3(0.15, 4.75, -4.1), 36, 0, 0.55 }, { 1, V3(-1.6, 4.8, -7.7), V3(0.1, 4.95, -4.1), 34, 0, 0.55 } } },
	{ at = PLANT - 0.34, name = "the umbrella", hand = 0.5, ease = "out", keys = { { 0, V3(6.6, 1.5, -11.6), V3(0.8, 3.6, -4.2), 46, 3 }, { 0.5, V3(5.8, 1.2, -11.2), V3(0.7, 2.7, -4.3), 44, 0 }, { 1, V3(5.2, 1.3, -11.4), V3(0.4, 2.8, -4.2), 42, 0 } } },
	{ at = GATHER + 0.75, name = "the night comes", hand = 0.4, keys = { { 0, V3(-11.5, 2.6, -14), V3(0, 4.2, -4), 48, -2 }, { 1, V3(-7.5, 1.6, -13.6), V3(0, 3.2, -4), 44, 1 } } },
	{ at = DARK - 0.42, name = "held", hand = 1.4, ease = "even", keys = { { 0, V3(-0.9, 3.1, -9.7), V3(0, 3.35, -4.8), 33, -4, 0.4 }, { 1, V3(-0.7, 3.1, -9.1), V3(0, 3.4, -4.8), 31, -5, 0.4 } } },
	{ at = BURST - 0.02, name = "the tide breaks loose", hand = 0.3, ease = "out", keys = { { 0, V3(-3.5, 1.5, -14.5), near(0, 3.6, 0), 58, -5 }, { 0.3, V3(-4.6, 1.7, -17.2), near(0, 4.4, 0), 56, -2 }, { 1, V3(-3.0, 4.2, -16.6), near(0, 4.2, 0), 50, 0 } } },
	{ at = 9.55, name = "round him", hand = 0.4, ease = "even", keys = { { 0, round(-46, 11.2, 1.4), near(0, 3.6, 0), 50, 2 }, { 0.5, round(-4, 10.0, 2.0), near(0, 3.7, 0), 48, 0 }, { 1, round(34, 9.6, 3.0), near(0, 3.7, 0), 48, -2 } } },
	{ at = 11.3, name = "his eyes", hand = 0.7, keys = { { 0, near(1.6, 4.3, -5.6), near(0.05, 4.75, 0), 38, 2, 0.35 }, { 1, near(1.1, 4.4, -4.7), near(0.05, 4.85, 0), 36, 0, 0.35 } } },
	{ at = DROP - 0.06, name = "down", hand = 0.3, ease = "out", keys = { { 0, V3(7.4, 1.6, -15.6), V3(0, 6.2, -4), 54, 4 }, { 0.32, V3(6.4, 3.4, -15.0), V3(0, 2.6, -4), 50, 0 }, { 1, V3(4.2, 3.0, -14.2), V3(0, 2.4, -4), 44, 0 } } },
	{ at = 13.55, name = "he stands up", hand = 0.5, keys = { { 0, V3(-3.4, 2.0, -13.0), V3(0.3, 2.9, -4), 44, -2 }, { 1, V3(-2.2, 1.7, -12.4), V3(0.5, 3.9, -4), 44, 0 } } },
	{ at = RUN - 0.06, name = "the run", hand = 1.2, ease = "even", keys = { { 0, function(s) return me(s) + V3(3.0, 1.2, -9.4) end, near(0, 3.4, 0), 56, 4 }, { 1, function(s) return me(s) + V3(2.2, 0.9, -7.6) end, near(0, 3.5, 0), 62, 2 } } },
	{ at = OFF - 0.02, name = "the cut", hand = 0.3, ease = "even", keys = { { 0, function(s) return V3(15.5, 2.2, easy(s).Z - 3.5) end, calm(0, 3.6, -1), 50, -3 }, { 0.55, function(s) return V3(13.0, 6.2, easy(s).Z - 4.5) end, calm(0, 4.0, -1.2), 50, 0 }, { 1, function(s) return V3(12.4, 6.8, easy(s).Z - 4.2) end, calm(0, 4.8, -2.4), 56, 2 } } },
	{ at = CUT + 0.2, name = "the sky opens", hand = 0.4, ease = "soft", keys = { { 0, LAST + V3(4.4, 1.2, 13), LAST + V3(-1.0, 13, 0), 66, 0 }, { 0.35, LAST + V3(4.2, 1.2, 12.5), LAST + V3(-2.5, 14, -6), 70, 0 }, { 1, LAST + V3(3.6, 1.4, 11), LAST + V3(-2.2, 9.5, -6), 64, 0 } } },
	{ at = DOWN + 0.9, name = "it is quiet", hand = 0.5, keys = { { 0, function() return LAST + V3(-7.6, 1.6, -9.6) end, function() return LAST + V3(0.2, 3.0, 0) end, 44, 0, 0.2 }, { 1, function() return LAST + V3(-5.0, 2.4, -9.0) end, function() return LAST + V3(0.2, 4.7, 0) end, 44, 0, 0.2 } } },
	{ at = OPEN + 0.85, name = "star rain", hand = 0.4, keys = { { 0, function() return LAST + V3(-2.6, 4.4, -8.2) end, function() return LAST + V3(0.1, 5.3, 0) end, 42, 0, 0.4 }, { 0.4, function() return LAST + V3(-2.9, 4.2, -9.6) end, function() return LAST + V3(0.1, 5.5, 0) end, 44, 0, 0.3 }, { 1, function() return LAST + V3(-4.6, 2.2, -19) end, function() return LAST + V3(0, 9.4, 4) end, 56, 0, 0 } } },
}
local VIEW = { { 0, V3(0, 0, -1) }, { PLANT - 0.34, V3(0.6, 0, -0.8) }, { GATHER + 0.75, V3(-0.8, 0, -0.6) }, { DARK - 0.42, V3(0, 0, -1) }, { 9.55, V3(-0.6, 0, -0.8) }, { 10.4, V3(0, 0, -1) }, { 11, V3(0.5, 0, -0.85) }, { DROP - 0.06, V3(0.5, 0, -0.9) }, { 13.55, V3(-0.3, 0, -1) }, { RUN - 0.06, V3(0.3, 0, -1) }, { OFF - 0.02, V3(1, 0, 0) }, { CUT + 0.2, V3(0.3, 0, 1) }, { DOWN + 0.9, V3(-0.6, 0, -0.8) } }
local function view(s: number): Vector3 if s >= 9.55 and s < 11.3 then local a = R(keys(s, { { 9.55, -46 }, { 10.42, -4 }, { 11.3, 34 } })); return V3(math.sin(a), 0, -math.cos(a)) end; local v = VIEW[1][2]; for _, k in VIEW do if s >= k[1] then v = k[2] end end return v end

-- ---- what is drawn --------------------------------------------------------------------------------------------------------------------------------------
local function stream(p, d, name, rate, cf, box, o) -- little stars that fly
	p:stream(name, rate, cf, box, function()
		return { Texture = o.pic or "glint_star4", Color = d.kit.Pen.cs({ 0, C(255, 255, 255) }, { 0.4, o.color or COOL }, { 1, o.color or COOL }), Size = d.kit.Pen.ns({ 0, 0 }, { 0.15, o.big or 0.6, (o.big or 0.6) * 0.5 }, { 1, 0 }), Transparency = d.kit.Pen.ns({ 0, 0 }, { 0.8, 0.1 }, { 1, 1 }), Lifetime = NumberRange.new(o.life or 1, (o.life or 1) * 1.7), Speed = NumberRange.new(o.speed or 4, (o.speed or 4) * 2), EmissionDirection = o.dir or Enum.NormalId.Top, SpreadAngle = Vector2.new(o.wide or 20, o.wide or 20), Acceleration = o.acc or Vector3.zero, Drag = o.drag or 0, Rotation = NumberRange.new(0, 45), RotSpeed = NumberRange.new(-60, 60), LightEmission = 1, Brightness = o.bright or 2.2 }
	end)
end
scene.beats = {
	{ name = "body", from = 0, to = END, draw = function(p, k, d, s)
		local e, a = d.easel, d.cast.hero
		local f, open = brolly(s, a.base)
		local g = glow(s)
		if open < 0.2 then
			e:shape("d_brolly", f * CF(0, -1.75, 0) * A(math.pi, 0, 0), 1.18, RED:Lerp(C(40, 26, 80), 0.5 * g), M.Fabric)
			if g > 0.05 then e:shape("d_brolly_rim", f * CF(0, -1.75, 0) * A(math.pi, 0, 0), 1.18, C(190, 240, 255), M.Neon, 1 - g) end
		else e:shape("brolly", f, V3(TALL * open, TALL * (1.12 - 0.12 * open), TALL * open), RED, M.Fabric) end
		d.kit.Tide.figure(e, a.model, g)
		-- the scarf feels what happens
		local w = V3(0, 0, 10 + 6 * math.sin(s * 2.3))
		if s > GATHER and s < DARK then w = V3(16 * math.sin(s * 9), 30 + 24 * part(s, GATHER, DARK), 46 + 20 * math.sin(s * 13)) elseif s >= BURST and s < DROP then w = V3(26 * math.sin(s * 1.7), 120 * math.exp(-(s - BURST) * 0.8) + 46, 70) elseif s >= DROP and s < LAND + 0.2 then w = V3(0, 190, 40) elseif s >= LAND and s < RUN then w = V3(20 * math.sin(s * 2), 34, 60) elseif s >= RUN and s < CUT + 0.3 then w = V3(0, 26, 170) elseif s >= CUT and s < DOWN then w = V3(0, 90, 60) end
		d.kit.Doll.wind(a.model, w)
	end },
	{ name = "rain", from = 0, to = BURST + 0.13, draw = function(p, k, d, s)
		d.kit.Tide.rain(d.easel, V3(0, 0, -9), fell(s), keys(s, RAIN), wet(s))
		if s < HANG - 0.1 then
			for i = 1, 26 do -- rings on the wet floor
				local x = s * 2.4 + hash(i, 1)
				local q, u = math.floor(x), x % 1
				local at = V3(-20 + 40 * hash(i, q), 0, -24 + 30 * hash(i + 31, q))
				d.easel:flat("ring_thin", CF(at + V3(0, 0.1, 0)), 0.3 + 1.7 * u, C(190, 210, 250), 0.35 + 0.65 * u, { glow = 0.6 })
			end
			p:mist("low", 7, CF(SPOT + V3(0, 1, 4)), V3(60, 2, 50), 14, C(120, 134, 176), 4, 0.86)
		end
	end },
	{ name = "the pool", from = STOP + 0.3, to = SHUT + 1.0, draw = function(p, k, d, s)
		if s < RUN + 0.5 then
			local r = keys(s, { { STOP + 0.3, 0 }, { HANG + 0.1, 2.5 }, { GATHER, 2.8 }, { DARK, 3.6 }, { BURST + 0.2, 6.6 }, { DROP, 5.4 }, { LAND + 0.15, 7.4 }, { RUN, 4 }, { RUN + 0.5, 0 } })
			d.kit.Tide.pool(d.easel, d:floor(SPOT + V3(0, 0, -1.5 * (1 - part(s, PLANT, GATHER + 0.6)))), r, k, 1, { bare = s < PLANT })
			d.easel:lamp(SPOT + V3(0, 1.6, -2.4), C(116, 128, 255), 0.9 * part(s, HANG, GATHER), 16)
		elseif s > DOWN then
			d.kit.Tide.pool(d.easel, d:floor(LAST), keys(s, { { DOWN, 0 }, { DOWN + 0.25, 4.6 }, { SHUT, 3.4 }, { SHUT + 1, 0 } }), k, 1)
		end
	end },
	{ name = "plant", from = PLANT - 0.01, to = PLANT + 2, draw = function(p, k, d)
		local at = SPOT + V3(1.7, 0, -1.4)
		p:ring(0, d:floor(at), 5, COOL, 0.4, 0.4); p:cracks(0, d:floor(at), 1.7, COOL, 2); p:sparks("s", 0, at + V3(0, 0.2, 0), 14, 14, COOL, Vector3.yAxis, 60); p:stones("st", 0, d:floor(at), 6, 3, 2, 0.3, d.kit.Stuff.get("stone")); p:drops("dr", 0, CF(at), V3(1, 0.2, 1), 14, 12, COOL, 0.3)
	end },
	{ name = "gather", from = GATHER, to = BURST, draw = function(p, k, d, s)
		local e, Tide = d.easel, d.kit.Tide
		local g = part(s, GATHER + 0.2, DARK - 0.1)
		if s < DARK then
			for i = 0, 2 do -- whole shells of stars fall towards him, faster and faster
				local u = (k * (0.7 + 0.5 * g) + i / 3) % 1
				e:shape("star_shell1", CF(SPOT) * A(0, -k * 2 - 5 * u * u + i * 2, 0), V3(1, 0.62, 1) * (26 * (1 - u) ^ 1.5 + 2.4), if i == 1 then GOLD else COOL, M.Neon, 0.15 + 0.8 * (1 - math.min(1, u * 4)) + 0.6 * (1 - g) * 0.5)
			end
			for i = 1, if s < DARK - 0.45 then 7 else 0 do -- comets that wind in
				local T = 0.95
				local x = (k + i * 0.137) / T
				local u = x % 1
				if k > i * 0.1 then
					local pts = {}
					for j = 0, 8 do
						local v = math.max(0, u - j * 0.028)
						local a = i * 2.4 + math.floor(x) * 1.3 + 5.2 * v ^ 1.4
						local r = 9.5 * (1 - v) ^ 1.25 + 0.7
						pts[j + 1] = SPOT + V3(math.cos(a) * r, 0.6 + 2.4 * v + (2.5 + 7 * hash(i, 4)) * (1 - v), math.sin(a) * r)
					end
					p:tail(pts, 0.34 * math.min(1, u * 5), if i % 3 == 0 then GOLD else C(120, 160, 255))
				end
			end
			for i = 1, 40 do -- stones and drops lose their weight
				local a, r = hash(i, 1) * 6.283, 2 + 9 * hash(i, 2)
				local u = k - 0.25 - 0.9 * hash(i, 3)
				if u > 0 then e:shape("rock" .. (1 + i % 3), CF(SPOT + V3(math.cos(a - u * 0.5) * r, 0.1 + 0.7 * u * u + 0.05 * math.sin(s * 9 + i), math.sin(a - u * 0.5) * r)) * A(u * 1.3, u + i, i), (0.14 + 0.4 * hash(i, 5) ^ 2) * math.min(1, u * 5), C(120, 116, 146), M.Slate) end
			end
			Tide.breaker(e, SPOT, 1 - (k * 1.15) % 1, 9, 0.9 + 0.9 * g, 15, 3)
			p:cracks(0.5, d:floor(SPOT), 5, C(120, 110, 255), 3)
			e:lamp(SPOT + V3(0, 0.8, 2.6), C(120, 130, 255), 0.6 + 1.5 * g, 24); e:lamp(SPOT + V3(-1.8, 0.8, -3), C(150, 120, 255), 0.45 * g, 9)
			local c = d:at("hero", "UpperTorso")
			e:flat("rays_burst", CFrame.lookAt(c - view(s) * 3, c) * A(R(90), 0, s * 1.5), 6 + 5 * g, C(120, 130, 255), 1 - 0.34 * g, { glow = 1 })
		end
	end },
	{ name = "flames", from = GATHER, to = SHUT + 0.9, draw = function(p, k, d, s)
		local base, w = d.cast.hero.base, power(s)
		local run = if s > RUN and s < CUT then part(s, RUN + 0.1, RUN + 0.5) * (1 - part(s, CUT - 0.3, CUT)) else 0
		local up = if s > DROP and s < LAND then 1 else 0
		d.kit.Tide.flames(d.easel, base, k, { power = w * (1 + 0.35 * up), tall = 6.6, r = 1.75, n = 9, turn = 1.5 + 1.4 * run, seed = 4, view = base:VectorToObjectSpace(view(s)), drag = V3(0, 0, 5.5 * run) })
		d.kit.Tide.shell(d.easel, base, k, 7.4, 9.5, math.min(1, w), if s > 11.3 and s < DROP - 0.06 or s > 13.55 and s < RUN - 0.06 then 2.1 else 1)
		d.easel:lamp(base.Position + V3(0, 3, 0) + view(s) * 3.4, C(126, 150, 255), 1.1 * w, 20)
		p:floorlight(d:floor(base.Position), 6.5, C(96, 88, 255), 0.7 * w * (1 - part(hover(s), 2, 9)))
		if w > 0.3 then stream(p, d, "up", if s > 11.3 and s < DROP or s > OFF and s < DOWN then 8 else 20, base * CF(0, 1.5, 0), V3(4, 2, 4), { big = 0.42, life = 0.8, speed = 6, wide = 14 }) else stream(p, d, "up", 0, base, V3(4, 2, 4), {}) end
	end },
	{ name = "burst", from = BURST, to = BURST + 3.4, seed = 34, draw = function(p, k, d, s)
		local e, Tide, spot = d.easel, d.kit.Tide, d:floor(SPOT)
		-- the pillar shoots up, thins and tears
		if k < 0.95 then
			local up, thin = out(k / 0.13, 2), 1 - soft(part(k, 0.3, 0.95))
			local w = 8.6 * (0.45 + 0.55 * out(k / 0.1, 2)) * thin
			Tide.pillar(e, CF(SPOT + V3(0.6, 8 * part(k, 0.3, 0.95) ^ 2, 9)), w, 64 * up, -k * 9, 0)
			Tide.pillar(e, CF(SPOT + V3(0.6, 0, 9)) * A(0, 1.7, 0), w * 1.3, 34 * up, k * 6, 0.12 + 0.88 * part(k, 0.1, 0.5), C(196, 120, 255))
			e:band("glow_soft", { SPOT + V3(0, 0, 7), SPOT + V3(0, 30 * up, 7), SPOT + V3(0, 74 * up, 7) }, w * 2.2, C(130, 140, 255), function(q) return 0.45 + 0.5 * q end, { glow = 1 })
		end
		p:flash("a", 0, SPOT + V3(0, 3.2, 2), 15, C(196, 224, 255))
		Tide.breaker(e, SPOT, k / 1.05, 15, 4.2, 20, 7, view(s))
		Tide.breaker(e, SPOT, (k - 0.16) / 1.0, 10, 2.4, 15, 12, view(s))
		p:ring(0, spot, 40, C(176, 226, 255), 0.7, 3); p:ring(0.1, spot, 27, C(170, 120, 255), 0.6, 2)
		p:cracks(0, spot, 17, C(140, 130, 255), 3.4); p:slabs(0, spot, 6.2, 13, 2.0, 26)
		p:stones("st", 0, spot, 20, 20, 13, 1.1, d.kit.Stuff.get("stone")); p:skirt("dust", 0.1, spot, 30, C(116, 112, 168), 22, { thin = true })
		p:sparks("sp", 0, SPOT + V3(0, 3, 0), 90, 64, C(200, 226, 255)); p:drops("dr", 0, CF(SPOT + V3(0, 4, 0)), V3(20, 8, 20), 90, 46, C(180, 220, 255), 0.6)
		p:lamp(0, SPOT + V3(0, 6, 3), C(150, 170, 255), 2.4, 60, 1.0); e:lamp(me(s) + V3(-2.5, 2.4, -5), C(190, 205, 255), 1.5 * (1 - part(k, 0.6, 1.2)), 16)
	end },
	{ name = "halo", from = BURST + 0.55, to = LAND, draw = function(p, k, d, s) -- the galaxy behind him, and three small worlds round him
		local e, base = d.easel, d.cast.hero.base
		local on = soft(k / 0.6) * (1 - soft(part(s, DROP - 0.35, DROP + 0.1)))
		d.kit.Tide.galaxy(e, base * CF(0, 4.0, 3.4) * A(R(74), 0, R(8 * math.sin(k))), 8.4, -k * 0.55, on)
		for i = 1, 3 do
			local function at(t: number): Vector3 local a = i * 2.09 - t * (1.5 + 0.2 * i); return base * (A(R(({ 16, -20, 8 })[i]), 0, R(({ -12, 10, 22 })[i])) * V3(math.cos(a) * (3.4 + 0.8 * i), 0, math.sin(a) * (3.4 + 0.8 * i)) + V3(0, 3.6, 0)) end
			local function low(q: Vector3): Vector3 local w = (q - base.Position) * V3(1, 0, 1); return q - V3(0, 3.4 * math.clamp(w.Unit:Dot(view(s)) * 1.6 - 0.3, 0, 1), 0) end -- never before his face
			local q, big = low(at(k)), ({ 0.95, 0.62, 0.78 })[i] * on
			if big > 0.05 then
				if i == 1 then e:shape("planet", CF(q) * A(0.3, k * 2, 0.2), big, C(255, 176, 150), M.Neon); e:shape("planet_ring", CF(q) * A(0.5, 0, 0.35), big, GOLD, M.Neon) elseif i == 2 then e:shape("moon", CF(q) * A(0, k, 0), big, C(236, 238, 250), M.Neon) else e:shape("planet", CF(q) * A(-0.4, k * 3, 0.5), big, C(126, 226, 236), M.Neon) end
				local pts = {}
				for j = 0, 7 do pts[j + 1] = low(at(k - j * 0.055)) end
				p:tail(pts, big * 0.8, if i == 1 then GOLD else C(130, 170, 255), { tr = 0.25 })
			end
		end
	end },
	{ name = "landing", from = LAND, to = LAND + 3, seed = 5, draw = function(p, k, d, s)
		local at = SPOT + V3(0.8, 0, -1.7)
		local spot = d:floor(at)
		p:flash("a", 0, at + V3(0, 0.6, 1.5), 5, C(196, 226, 255)); p:ring(0, spot, 30, C(176, 226, 255), 0.6, 2); p:cracks(0, spot, 11, COOL, 2.0); p:slabs(0, spot, 3.4, 9, 1.8, 28)
		d.kit.Tide.breaker(d.easel, at, k / 0.95, 11.5, 2.9, 18, 31, V3(0.5, 0, -0.85))
		p:stones("st", 0, spot, 14, 14, 9, 0.9, d.kit.Stuff.get("stone")); p:skirt("dust", 0.05, spot, 10, C(112, 112, 160), 16, { thin = true }); p:drops("dr", 0, CF(at), V3(3, 0.4, 3), 60, 34, C(180, 220, 255), 0.55); p:sparks("sp", 0, at + V3(0, 0, 1.5), 22, 40, C(200, 226, 255), Vector3.yAxis, 70)
		p:lamp(0, at + V3(2, 2.4, -3.5), C(170, 190, 255), 1.5, 26, 0.9)
	end },
	{ name = "the run", from = RUN + 0.1, to = CUT + 0.9, draw = function(p, k, d, s)
		local pts = {} -- the way he came stands in the air as a band of stars
		for j = 0, 13 do pts[j + 1] = me(math.max(RUN, s - 0.17 - j * 0.045)) + V3(0, 2.6 + 0.25 * math.sin(s * 9 - j), 0) end
		if (pts[1] - pts[14]).Magnitude > 1 then
			p:tail(pts, 2.6, C(112, 96, 255), { tr = 0.55 })
			for x = -1, 1, 2 do local q = {}; for j, v in pts do q[j] = v + V3(x * (0.9 + 0.08 * j), 0.9 * math.sin(s * 7 - j * 0.6 + x), 0) end; p:tail(q, 0.8, if x < 0 then COOL else GOLD) end
		end
		for i, t in { 0.3, 0.62, 0.95, 1.24 } do -- every step throws water
			local at = SPOT + V3(if i % 2 == 0 then 0.6 else -0.6, 0, -ahead(RUN + t))
			local z = s - RUN - t
			if z > 0 then d.kit.Tide.breaker(d.easel, at, z / 0.55, if i == 4 then 9 else 4.4, if i == 4 then 2.6 else 1.5, 9, i); p:ring(t - 0.1, d:floor(at), if i == 4 then 14 else 7, COOL, 0.4, 0.5); p:drops("w" .. i, t - 0.1, CF(at), V3(1, 0.2, 1), 14, 16, C(180, 220, 255), 0.4) end
		end
	end },
	{ name = "sword of tide", from = PULL + 0.05, to = CUT + 0.75, draw = function(p, k, d, s)
		local f = brolly(s, d.cast.hero.base)
		local on = out(k / 0.35, 2) * (1 - part(s, CUT + 0.25, CUT + 0.75))
		d.kit.Tide.blade(d.easel, f * V3(0, -LONG + 0.75, 0), f.YVector, 6.4, 0.95, -k * 7, on)
		d.easel:lamp(f * V3(0, 0.4, 0), COOL, 1.2 * on, 12)
		p:sparks("on", 0, f * V3(0, -1.6, 0), 24, 14, COOL)
	end },
	{ name = "the cut", from = CUT - 0.05, to = CUT + 1.7, seed = 9, draw = function(p, k, d, s)
		local e, Tide = d.easel, d.kit.Tide
		local u = s - CUT
		local from = me(CUT) + V3(0, 4.4, -1)
		if u >= 0 then
			if u < 0.3 then -- the arc the point of the umbrella drew: it stands upright in front of him
				local q = CFrame.fromMatrix(from + V3(0, 0.4, 0.6), V3(0.05, 0.94, 0.34).Unit, V3(1, -0.05, 0).Unit) 
				Tide.slash(e, q * A(0, R(-90 + 70 * out(u / 0.12)), 0), V3(6.4, 7, 6.4) * (0.7 + 0.3 * out(u / 0.1)) * (1 - 0.7 * part(u, 0.14, 0.3)))
			end
			local f = out(u / 0.62, 1.25)
			if u < HOLE - CUT + 0.03 then -- it flies
				local at = from + SKYWAY * (4 + 250 * (u / 0.52) ^ 1.35)
				local big = 5 + 44 * (u / 0.52) ^ 1.1
				Tide.slash(e, CFrame.lookAt(at, at + SKYWAY) * A(0, 0, R(24)), V3(big, big * 1.6, big))
				p:tail({ at, at - SKYWAY * big * 0.8, at - SKYWAY * big * 1.8, at - SKYWAY * big * 3 }, big * 0.7, C(120, 130, 255), { tr = 0.3 })
				e:lamp(at, C(170, 200, 255), 3, 80)
			end
		end
		p:flash("a", 0.05, from + SKYWAY * 7, 6, C(206, 232, 255)); p:sparks("sp", 0.05, from, 60, 60, C(206, 232, 255), SKYWAY, 34); p:lamp(0.05, from, C(170, 200, 255), 4, 60, 0.6)
		p:ring(0.05, d:floor(from), 26, C(176, 210, 255), 0.6, 3); p:skirt("d", 0.08, d:floor(from), 14, C(120, 118, 168), 12, { thin = true })
	end },
	{ name = "the sky", from = HOLE, to = END, draw = function(p, k, d, s)
		local e = d.easel
		local far = SPOT + SKYWAY * 330
		d.kit.Tide.galaxy(e, CFrame.lookAt(far, SPOT) * A(R(62), 0, R(20)), 165 * out(k / 1.9, 2.5), -k * 0.12 - 1, out(k / 1.4, 2), { dim = true })
		e:flat("glow_soft", CFrame.lookAt(far, SPOT) * A(R(90), 0, 0), 330 * out(k / 1.5), C(108, 84, 255), 0.72, { glow = 1 })
		if k < 1.3 then -- the edge of the wound glows and runs outwards
			local r = 60 + 230 * out(k / 1.3, 2)
			e:flat("ring_wave", CFrame.lookAt(SPOT + SKYWAY * 260, SPOT) * A(R(90), 0, 0), r * 1.6, C(190, 226, 255), 0.1 + 0.9 * part(k, 0.1, 1.2), { glow = 1, bright = 2 })
		end
		-- star rain: soft, slow, on the whole square
		local on = part(k, 0.9, 2.4)
		if on > 0 then
			for i = 1, 5 do
				local u = (k * 0.5 + i * 0.23) % 1.6
				if u < 0.55 and i % 2 == math.floor(k) % 2 then local a = SPOT + V3(-60 + 34 * i, 74, -110) + V3(46, -30, 6) * (u / 0.55); p:tail({ a, a - V3(4.6, -3, 0.6), a - V3(10, -6.5, 1.3), a - V3(17, -11, 2.2) }, 1.3 * math.sin(u / 0.55 * math.pi), GOLD) end
			end
			stream(p, d, "fall", 60, CF(LAST + V3(0, 26, 0)), V3(64, 2, 60), { big = 0.5, life = 5, speed = 3.4, dir = Enum.NormalId.Bottom, wide = 12, color = C(190, 224, 255) })
			stream(p, d, "gold", 16, CF(LAST + V3(0, 26, 0)), V3(60, 2, 56), { big = 0.62, life = 5, speed = 3, dir = Enum.NormalId.Bottom, wide = 14, color = GOLD })
		end
	end },
	{ name = "touch down", from = DOWN, to = DOWN + 1.2, draw = function(p, k, d)
		p:ring(0, d:floor(LAST), 13, COOL, 0.6, 0.8); d.kit.Tide.breaker(d.easel, LAST, k / 0.7, 8, 1.9, 13, 44); p:drops("dr", 0, CF(LAST), V3(2, 0.3, 2), 24, 18, C(180, 220, 255), 0.4); p:skirt("d", 0, d:floor(LAST), 6, C(120, 118, 160), 8, { thin = true })
	end },
	{ name = "open", from = OPEN, to = END, draw = function(p, k, d, s)
		local f = brolly(s, d.cast.hero.base)
		p:ring(0, d:floor(LAST), 7, C(214, 226, 255), 0.45, 0.6); p:sparks("a", 0.03, f.Position, 12, 9, COOL, Vector3.yAxis, 80)
		stream(p, d, "tap", 13, f * CF(0, -0.45, 0), V3(4, 0.3, 4), { big = 0.44, life = 0.35, speed = 6, wide = 60, color = GOLD, acc = V3(0, -22, 0) }) -- stars that hop off the cloth
		local h = d:hand("hero", "l").Position
		local on = part(k, 1.7, 2.1)
		if on > 0 then d.easel:shape("star_shell2", CF(h + V3(0, 0.32, 0)) * A(0, k * 2, 0), 0.9 * on, GOLD, M.Neon); d.easel:flat("glint_star4", CFrame.lookAt(h + V3(0, 0.75, 0), h + V3(-2.6, 1.4, -9)) * A(R(90), k * 0.8, 0), 1.2 * on, C(255, 236, 200), 0, { glow = 1, bright = 2.4 }); d.easel:lamp(h + V3(-0.2, 1, -0.8), GOLD, 0.45 * on, 9) end
	end },
}

local function feet(s) return me(s) end
local function mid(s) return me(s) + V3(0, 4, 0) end
scene.sounds = {
	{ 0.02, "water_loop", V3(0, 8, -12), 0.5, 1.5, 3.6 }, { 0.02, "wind_loop", V3(0, 8, -20), 0.25, 0.8, 4 }, { STOP + 0.1, "water_start", feet, 0.3, 1.4 }, { STOP + 0.45, "light_start", feet, 0.35, 0.8 }, { HANG - 0.55, "freeze", mid, 0.4, 1.3 }, { HANG + 0.1, "harp3", mid, 0.45, 1.2 }, { HANG + 0.9, "harp5", mid, 0.4, 1.35 },
	{ PLANT - 0.24, "slash2", mid, 0.6, 0.9 }, { PLANT, "stone_hit", feet, 1, 0.9 }, { PLANT + 0.01, "metal_hit", feet, 0.6, 0.8 },
	{ GATHER + 0.1, "charge", mid, 1.1, 0.75 }, { GATHER + 0.2, "rumble_loop", feet, 1.1, 0.8, 1.8 }, { GATHER + 0.35, "whirl_loop", mid, 0.9, 0.9, 1.65 }, { GATHER + 0.9, "stone_start", feet, 0.6, 0.8 }, { GATHER + 1.3, "charge", mid, 1, 1.2 }, { DARK - 0.1, "blink", mid, 0.4, 0.7 },
	{ BURST, "star_burst", mid, 1.7, 0.62 }, { BURST, "quake", SPOT, 1.5, 0.75 }, { BURST + 0.01, "wave", SPOT, 1.5, 0.8 }, { BURST + 0.02, "pillar", mid, 1.3, 0.8 }, { BURST + 0.05, "stone_break", SPOT, 1, 0.8 }, { BURST + 0.1, "giant_rise", mid, 1, 0.9 }, { BURST + 0.4, "water_break", SPOT, 1.1, 0.7 }, { BURST + 0.7, "whirl_loop", mid, 0.6, 0.6, 3 }, { BURST + 0.75, "harp1", mid, 0.8, 0.7 }, { BURST + 1.5, "harp3", mid, 0.7, 0.9 }, { 10.4, "harp5", mid, 0.6, 0.8 }, { 11.35, "light_start", mid, 0.6, 0.7 }, { 11.6, "eye", mid, 0.6, 0.9 },
	{ DROP - 0.05, "fall", mid, 1.1, 1.3 }, { LAND, "giant_step", SPOT, 1.6, 0.9 }, { LAND, "quake", SPOT, 1.2, 1 }, { LAND + 0.01, "water_hit", SPOT, 1.4, 0.7 }, { LAND + 0.03, "stone_break", SPOT, 1, 0.9 }, { LAND + 0.3, "wave", SPOT, 1, 1.1 }, { LAND + 1.2, "wind_hit", mid, 0.5, 0.8 },
	{ PULL, "metal_start", mid, 0.9, 1 }, { PULL + 0.12, "slash1", mid, 0.7, 0.9 }, { RUN - 0.05, "wind_hit", mid, 1, 1.1 }, { RUN + 0.3, "water_hit", feet, 0.7, 1.3 }, { RUN + 0.62, "water_hit", feet, 0.7, 1.4 }, { RUN + 0.95, "water_hit", feet, 0.8, 1.3 }, { RUN + 1.24, "water_hit", feet, 1, 1 }, { OFF, "giant_rise", mid, 0.9, 1.3 }, { CUT - 0.42, "charge", mid, 0.8, 1.6 },
	{ CUT, "slash_big", mid, 1.7, 0.9 }, { CUT + 0.01, "star_burst", mid, 1.2, 1 }, { CUT + 0.02, "metal_break", mid, 0.6, 0.8 }, { CUT + 0.1, "storm_hit", mid, 0.9, 0.7 }, { HOLE, "storm_break", V3(-10, 60, -60), 1.8, 0.6 }, { HOLE + 0.02, "quake", V3(0, 40, -60), 1.1, 0.6 }, { HOLE + 0.3, "wind_hit", V3(0, 30, -40), 1.1, 0.7 }, { HOLE + 0.6, "light_break", V3(-10, 60, -60), 1.1, 0.7 },
	{ DOWN, "body_fall", feet, 0.6, 1.2 }, { DOWN + 0.01, "water_hit", feet, 0.8, 1.1 }, { DOWN + 0.8, "harp1", mid, 0.7, 1 }, { DOWN + 1.25, "harp2", mid, 0.7, 1 }, { DOWN + 1.7, "harp4", mid, 0.7, 1 }, { SHUT + 0.1, "slash3", mid, 0.3, 1.2 }, { OPEN, "umbrella", mid, 1.2, 1 }, { OPEN + 0.5, "harp5", mid, 0.6, 1.2 }, { OPEN + 1.2, "harp3", mid, 0.6, 1.4 }, { OPEN + 1.75, "coins", mid, 0.25, 1.5 }, { OPEN + 2.0, "heal", mid, 0.6, 1 }, { OPEN + 2.7, "harp1", mid, 0.6, 1.4 },
}
scene.setup = function(d)
	for _, f in d.show.Body.falls(d.cast.hero.way) do if f[1] < 4 then table.insert(d.sounds, { f[1], "water_hit", f[2], 0.16, 1.6 + 0.2 * hash(f[1], 1) }) end end
	for i = 0, 9 do table.insert(d.sounds, { OPEN + 0.3 + i * 0.31 + 0.1 * hash(i, 2), "tick", mid, 0.12, 1.3 + 0.7 * hash(i, 1) }) end
end
return scene
