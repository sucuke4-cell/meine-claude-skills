-- MoonCatch: the moon falls on the market square, and the umbrella keeper catches it on the tip of his umbrella.
-- Our own idea, own people, own shapes, own sounds. Story time in seconds, studs, the square lies round (0, 0, -6).
local V3, CF, A, R, C = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local M = Enum.Material
local SPOT = V3(0, 0, -4) -- here he catches it
local BIG = 46 -- the moon, studs across
local TALL = 1.55 -- size of the umbrella
local MOON, COOL = C(236, 238, 250), C(150, 184, 255)

local function part(t: number, a: number, b: number): number return math.clamp((t - a) / (b - a), 0, 1) end
local function soft(u: number): number return u * u * (3 - 2 * u) end
local function out(u: number, p: number?): number return 1 - (1 - math.clamp(u, 0, 1)) ^ (p or 3) end
local function hash(n: number, m: number?): number local x = math.sin(n * 127.1 + (m or 0) * 311.7) * 43758.5453; return x - math.floor(x) end
local function keys(t: number, l: { { number } }): number
	if t <= l[1][1] then return l[1][2] end
	for i = 2, #l do if t < l[i][1] then return l[i - 1][2] + (l[i][2] - l[i - 1][2]) * soft((t - l[i - 1][1]) / (l[i][1] - l[i - 1][1])) end end
	return l[#l][2]
end

-- the moments of the story
local STOP, LOOK, TAKE, OPEN, HIT, SPIN, PUSH, SHUT, BONK, CATCH, END = 3.6, 5.6, 10.2, 11.5, 14.0, 17.0, 20.0, 24.6, 26.4, 27.1, 30.2

-- how far he goes down under the load, and how high he jumps when he throws it back
local function sink(t: number): number return keys(t, { { HIT, 0 }, { HIT + 0.1, -0.62 }, { HIT + 0.5, -0.5 }, { SPIN, -0.42 }, { PUSH - 0.75, -0.3 }, { PUSH - 0.12, -0.8 }, { PUSH + 0.12, 0.02 } }) end
local function jump(t: number): number local k = t - PUSH - 0.06; return if k > 0 and k < 0.62 then 22 * k - 0.5 * 71 * k * k else 0 end
-- the umbrella: where its tip is, how open it is
local function tip(t: number): Vector3
	local tremble = (if t > HIT and t < PUSH then 0.05 else 0)
	return SPOT + V3(0.95 + tremble * math.sin(t * 43), 8.95 + sink(t) + jump(t) + tremble * math.sin(t * 51 + 1), -0.62 + tremble * math.sin(t * 38 + 2))
end
local function moonAt(t: number): (Vector3, CFrame)
	local r = BIG / 2
	if t < HIT then -- from behind the roofs, always faster, at last straight down
		local k = part(t, 0, HIT)
		local far = keys(t, { { 0, 620 }, { 5, 560 }, { 7.1, 360 }, { 9.7, 176 }, { 11.05, 118 }, { 12.45, 62 } })
		if t > 12.45 then far = 62 * (1 - part(t, 12.45, HIT) ^ 1.7) end
		local up = R(keys(t, { { 0, 34 }, { 7.1, 32 }, { 9.7, 40 }, { 11.05, 54 }, { 12.45, 76 }, { HIT, 90 } }))
		local side = V3(-0.42, 0, -0.91)
		return tip(HIT) + V3(0, r * 0.985, 0) + (side * math.cos(up) + V3(0, math.sin(up), 0)) * far, A(R(-26 * (1 - k)), 0.5 + 1.1 * k, R(9 * (1 - k)))
	end
	local spin = 1.6 + 0.10 * (t - HIT) + (if t > SPIN then 0.9 * (t - SPIN) ^ 2 * 0.9 else 0)
	if t < PUSH + 0.12 then return tip(t) + V3(0, r * 0.985 - 0.25 * math.exp(-(t - HIT) * 6), 0), A(R(4 * math.sin(t * 2)), spin, R(3 * math.sin(t * 1.7))) end
	local k = t - PUSH - 0.12 -- back up, and it stays there as the moon it was
	local far = 720 * (1 - math.exp(-k * 0.62)) * math.min(1, 0.35 + k * 0.8)
	local up = R(90 - 48 * soft(part(k, 0.1, 2.6)))
	return tip(PUSH + 0.12) + V3(0, r * 0.985, 0) + (V3(-0.42, 0, -0.91) * math.cos(up) + V3(0, math.sin(up), 0)) * far, A(0, spin, 0)
end

local scene = {
	name = "MoonCatch", length = END, set = "Square", skipAfter = 1.5,
	slow = { { at = HIT + 0.1, speed = 0.04, last = 1.5, back = 0.5 }, { at = PUSH + 0.16, speed = 0.12, last = 0.7, back = 0.35 } },
	cast = {
		keeper = {
			look = { from = "keeper", brolly = false }, -- he carries it in his hand
			plan = { stand = { V3(23, 0, 13), 60 }, { 0, go = { V3(9, 0, 4), V3(0.6, 0, -3.4) }, speed = 7.4, step = 2.05, foot = "l" }, { LOOK + 0.5, face = 12, time = 0.7 }, { TAKE - 0.1, face = 0, time = 0.6 } },
			moods = { { 0, "smile" }, { STOP + 0.2, "calm" }, { LOOK - 0.7, "focus" }, { LOOK + 0.35, "shock" }, { TAKE, "focus" }, { OPEN + 0.1, "effort" }, { HIT, "shout" }, { HIT + 0.6, "effort" }, { SPIN - 0.4, "focus" }, { SPIN + 0.1, "smile" }, { PUSH - 0.7, "effort" }, { PUSH, "shout" }, { PUSH + 1, "calm" }, { SHUT + 0.2, "tired" }, { SHUT + 1.1, "smile" }, { BONK, "shut" }, { BONK + 0.28, "shock" }, { CATCH + 0.5, "smile" } },
			hands = { { 0, "fist", "loose" }, { STOP, "fist", "open" }, { TAKE, "fist", "open" }, { OPEN - 0.3, "fist", "fist" }, { PUSH + 0.9, "fist", "loose" }, { CATCH - 0.35, "fist", "open" } },
		},
	},
}
scene.cast.keeper.eyes = {
	{ 0, nil }, { STOP - 0.15, function(t, d) return d:place("keeper") + V3(0.4, 0, -1.6) end, 0.8 },
	{ LOOK, function(t) return (moonAt(t)) end, 1 }, { TAKE + 0.15, function(t, d) return d:hand("keeper", "r").Position end, 0.7 },
	{ OPEN + 0.25, function(t) return tip(t) + V3(0, 6, -1) end, 1 }, { PUSH + 0.7, function(t) return (moonAt(t)) end, 1 },
	{ SHUT, function(t, d) return d:place("keeper") + V3(0, 4, -20) end, 0.5 },
	{ BONK + 0.12, function(t) return SPOT + V3(0.3, 3, -2) end, 0.9 }, { CATCH, function(t, d) return d:hand("keeper", "l").Position + V3(0, 0.5, 0) end, 0.7 },
}
-- everything the body does, in keys: seconds after `at`
scene.cast.keeper.acts = {
	{ at = 0, into = 0.01, out = 0.5, keys = { { -0.05 }, { 3.1 } } },
	-- stops, looks at his boots
	{ at = STOP, out = 0.4, keys = { { 0, lean = 4 }, { 0.5, lean = 15, nod = -6, turn = 8, l1 = 16, l2 = 18, l3 = 44, y = -0.08 }, { 1.7, lean = 17, turn = 11, l1 = 20, l2 = 21, l3 = 52 } } },
	-- looks up, and takes a step back
	{ at = LOOK, into = 0.3, out = 0.5, keys = { { 0, lean = 6 }, { 0.5, lean = -9, l1 = 24, l2 = 34, l3 = 58, y = -0.1 }, { 1.0, lean = -13, l1 = 30, l2 = 42, l3 = 74, lf = { 0, 0, 0.5, 8 }, y = -0.16 }, { 3.2, lean = -14, l1 = 34, l2 = 44, l3 = 82, y = -0.18 } } },
	-- takes the umbrella from the shoulder, plants his feet, thrusts it up
	{ at = TAKE, into = 0.25, out = 0.2, keys = { { 0, lean = 2 }, { 0.45, lean = 12, turn = -16, y = -0.16, rf = { 0.22, 0, 0.1, 14 }, lf = { -0.1, 0, 0, 6 } }, { 0.95, lean = 15, turn = 6, y = -0.34, rf = { 0.42, 0, 0.42, 20 }, lf = { -0.42, 0, -0.42, 12 } }, { 1.3, lean = -4, turn = 0, y = -0.1, nod = 8 }, { 2.6, lean = -5, y = -0.16, nod = 10 }, { 3.8, lean = -6, y = -0.24 } } },
	-- the load
	{ at = HIT, into = 0.01, out = 0.12, keys = { { 0, lean = -5, y = -0.2, nod = 8, rf = { 0.42, 0, 0.42, 20 }, lf = { -0.42, 0, -0.42, 12 } }, { 0.1, lean = 9, y = -0.86, side = 4, nod = 2 }, { 0.5, lean = 5, y = -0.72, side = -3 }, { 1.4, lean = 7, y = -0.76, side = 3, turn = 4 }, { 2.2, lean = 4, y = -0.66, side = -3, turn = -4 }, { 3.0, lean = 2, y = -0.62, side = 0, turn = 0 }, { 4.2, lean = 0, y = -0.58, side = 3 }, { 5.25, lean = 2, y = -0.52 }, { 5.88, lean = 12, y = -1.02 }, { 6.12, lean = -8, y = 0.04, nod = 16 } } },
	-- off the ground, and down again on both feet
	{ at = PUSH + 0.06, into = 0.01, out = 0.5, keys = { { 0, lean = -8, nod = 16, y = 0.04, rf = { 0.42, 0, 0.42, 10, -30 }, lf = { -0.42, 0, -0.42, 10, -30 } }, { 0.25, lean = -12, rf = { 0.3, 0.25, 0.5, 10, -44 }, lf = { -0.2, 0.7, 0.1, 10, -30 } }, { 0.55, lean = -4, rf = { 0.4, 0, 0.3, 14, 0 }, lf = { -0.4, 0, -0.3, 10, 0 } }, { 0.7, lean = 16, y = -0.6, nod = 0 }, { 1.2, lean = 2, y = -0.12 }, { 2.4, lean = -10, y = -0.08, nod = 8 }, { 3.8, lean = -8, y = -0.06 } } },
	-- shuts the umbrella, breathes out, lays it on the shoulder
	{ at = SHUT, into = 0.4, out = 0.3, keys = { { 0, lean = 0 }, { 0.5, lean = 12, nod = -10, y = -0.06 }, { 1.0, lean = -5, nod = 8, y = 0.02 }, { 1.7, lean = 0, nod = 0 } } },
	-- tock
	{ at = BONK, into = 0.02, out = 0.4, keys = { { 0, lean = 4, nod = -4 }, { 0.09, lean = 13, nod = -24, y = -0.2 }, { 0.32, lean = 4, nod = 2, y = -0.06 }, { 0.7, lean = 5, y = -0.1 }, { 1.4, lean = 3, nod = 3, side = 3 }, { 3.6, lean = 2, nod = 5, side = 5, y = -0.03 } } },
}
-- hands: the right one never leaves the umbrella
local function shaft(t: number, base: CFrame): (CFrame, number) -- the umbrella's own frame (tip at the origin, handle down) and how open it is
	local up = CF(tip(t))
	local bob = 0.05 * math.sin(t * 7)
	local shoulder = base * CF(1.2, 5.62 + bob, 1.2) * A(R(40), 0, R(-4))
	local front = base * CF(0.5, 5.4, -1.7) * A(R(-24), 0, R(-16))
	local open = if t < 20 then 0.1 + 0.9 * (1 + 0.28 * math.sin(part(t, OPEN + 0.3, OPEN + 0.75) * math.pi * 2) * (1 - part(t, OPEN + 0.3, OPEN + 0.75))) * out(part(t, OPEN + 0.22, OPEN + 0.42)) else 1 - 0.9 * soft(part(t, SHUT + 0.2, SHUT + 0.55))
	local f
	if t < OPEN then f = shoulder:Lerp(front, soft(part(t, TAKE + 0.1, TAKE + 0.8)))
	elseif t < SHUT then f = front:Lerp(up, soft(part(t, OPEN - 0.05, OPEN + 0.3)))
	else f = up:Lerp(front, soft(part(t, SHUT + 0.05, SHUT + 0.6))):Lerp(shoulder, soft(part(t, SHUT + 0.8, SHUT + 1.4))) end
	local spin = if t > SPIN then 0.9 * (math.min(t, PUSH + 0.6) - SPIN) ^ 2 * 0.9 else 0
	return f * A(0, spin, 0), open
end
scene.cast.keeper.reach = function(t, d, base)
	local f = shaft(t, base)
	local two = soft(part(t, TAKE + 0.45, TAKE + 0.85)) * (1 - soft(part(t, SHUT + 0.7, SHUT + 1.0)))
	local low, high = f * V3(0, -2.12 * TALL, 0), f * V3(0, -1.72 * TALL, 0)
	local l: any = { high, base:VectorToWorldSpace(V3(-0.9, -0.5, 0.2)), two }
	if t > SPIN - 0.1 and t < PUSH - 0.35 then -- one hand is enough: the other goes to the hip
		local k = soft(part(t, SPIN - 0.1, SPIN + 0.45)) * (1 - soft(part(t, PUSH - 0.85, PUSH - 0.4)))
		local hip = base * V3(-1.12, 2.55 + sink(t), 0.05)
		l = { (l[1] :: Vector3):Lerp(hip, k) + base:VectorToWorldSpace(V3(-1.1, 0, -0.5)) * math.sin(math.pi * k), base:VectorToWorldSpace(V3(-1, 0, 0.5)), 1 }
	end
	if t > CATCH - 0.5 then -- the open hand under the pebble
		l = { base * V3(-0.62, 2.95, -1.55), base:VectorToWorldSpace(V3(-0.6, -1, 0.3)), soft(part(t, CATCH - 0.5, CATCH - 0.05)) }
	end
	return { r = { low, base:VectorToWorldSpace(V3(0.9, -0.6, 0.2)), 1 }, l = l }
end
scene.cast.keeper.move = function(t) return if jump(t) > 0 then CF(0, jump(t), 0) else nil end

-- the small moon that is left over
local PEB = 0.62
local function pebble(t: number, d: any): Vector3?
	if t < BONK - 1.1 then return nil end
	local head = SPOT + V3(-0.05, 5.75, -0.5)
	if t < BONK then return head + V3(0, 60 * (BONK - t) + 0.5 * 40 * (BONK - t) ^ 2 * 0.4, 0) end
	local hand = d:hand("keeper", "l").Position + V3(0, 0.42, 0)
	if t < CATCH then
		local k = part(t, BONK, CATCH)
		return head:Lerp(hand, k) + V3(-0.5 * math.sin(k * math.pi), 2.6 * 4 * k * (1 - k), -0.9 * math.sin(k * math.pi))
	end
	local b = t - CATCH
	return hand + V3(0, 0.26 * math.abs(math.sin(math.min(b, 0.6) / 0.3 * math.pi)) * (1 - math.min(1, b / 0.6)), 0)
end

local function lampOut(i: number, at: Vector3): number return 10.6 + 1.7 * hash(i, 3) end
scene.lamps = function(s, i, at)
	local off = lampOut(i, at)
	if s < off - 1.2 then return 1 end
	if s < off then return if hash(math.floor(s * 22), i) > 0.35 then 1 else 0.25 end
	local on = 23.0 + 1.5 * hash(i, 8)
	if s < on then return 0 end
	local k = part(s, on, on + 0.5)
	return if hash(math.floor(s * 26), i) > k + 0.15 then 0.2 else k
end
scene.sky = function(s)
	local dir = ((moonAt(math.max(s, PUSH + 0.8))) - SPOT)
	return { cover = keys(s, { { 0, -0.02 }, { 9, 0.12 }, { HIT, 0.22 } }), stars = keys(s, { { 0, 1 }, { 21, 1 }, { 24, 2.2 } }), hole = if s > PUSH + 0.9 then { dir, 1.35 * out(part(s, PUSH + 0.9, PUSH + 3.4), 3) } else nil }
end
scene.looks = {
	{ at = 0, fade = 0, look = { Color = { Contrast = 0.06, Saturation = 0.06, TintColor = C(255, 250, 244) }, Lighting = { Brightness = 1.6 } } },
	{ at = STOP + 0.4, fade = 3, look = { Color = { Contrast = 0.09, Saturation = -0.02, TintColor = C(232, 240, 255) }, Lighting = { Brightness = 2.6 } } },
	{ at = 9.6, fade = 2.4, look = { Color = { Contrast = 0.12, Saturation = -0.08, TintColor = C(218, 230, 255) }, Lighting = { Brightness = 1.9 } } },
	{ at = PUSH + 0.3, fade = 1.6, look = { Color = { Contrast = 0.07, Saturation = 0.05, TintColor = C(240, 244, 255) }, Lighting = { Brightness = 1.9 } } },
	{ at = 23.6, fade = 2, look = { Color = { Contrast = 0.06, Saturation = 0.1, TintColor = C(255, 249, 240) }, Lighting = { Brightness = 1.6 } } },
}
scene.kicks = { { at = HIT + 0.02, power = 1.1, half = 0.3 }, { at = PUSH + 0.1, power = 0.7, half = 0.22 }, { at = PUSH + 0.68, power = 0.3, half = 0.12 } }
scene.rumbles = { { from = 9.6, to = HIT, power = 0.3, fadeIn = 4, fadeOut = 0.05 }, { from = HIT + 0.3, to = PUSH, power = 0.2, fadeIn = 0.5, fadeOut = 0.3 } }
scene.flashes = { { at = HIT + 0.01, len = 0.16, power = 0.7, color = C(226, 236, 255) } }

scene.shots = {
	{ at = 0, name = "the square", hand = 0.5, keys = { { 0, V3(33, 17, 34), V3(4, 4, -4), 50 }, { 1, V3(20, 5.4, 22), V3(5, 4.2, 0), 46 } } },
	{ at = 3.45, name = "boots", hand = 0.8, keys = { { 0, V3(-3.6, 0.7, -8.0), V3(0.5, 0.8, -3.2), 34, 0, 0.45 }, { 0.55, V3(-3.3, 0.75, -7.8), V3(0.4, 0.85, -3.3), 34, 0, 0.45 }, { 1, V3(-3.0, 1.0, -7.5), V3(0.35, 1.7, -3.4), 34, 0, 0.45 } } },
	{ at = 5.45, name = "his face", hand = 0.8, keys = { { 0, V3(-1.1, 4.1, -8.6), V3(0.35, 4.9, -3.6), 34, 0, 0.6 }, { 1, V3(-0.8, 3.7, -7.4), V3(0.3, 5.0, -3.6), 33, 0, 0.6 } } },
	{ at = 7.1, name = "the moon", hand = 0.9, keys = { { 0, V3(4.6, 1.6, 7.4), V3(-6, 17, -40), 62 }, { 1, V3(3.8, 1.4, 6.2), V3(-4, 20, -36), 66 } } },
	{ at = 9.7, name = "over the roofs", hand = 0.4, keys = { { 0, V3(82, 46, 70), V3(-8, 62, -26), 64 }, { 1, V3(74, 40, 66), V3(-4, 52, -18), 64 } } },
	{ at = 11.05, name = "the umbrella", hand = 1.1, ease = "out", keys = { { 0, V3(-3.8, 2.4, -11.6), V3(0.2, 5.0, -4), 48, 3 }, { 1, V3(-3.0, 1.9, -10.2), V3(0.1, 7.0, -4.2), 54, 0 } } },
	{ at = 12.45, name = "from above", hand = 0.3, ease = "into", keys = { { 0, V3(3, 30, -13), V3(0, 5, -4), 58 }, { 1, V3(1.2, 17, -8.5), V3(0, 7, -4.2), 58 } } },
	{ at = 13.45, name = "the hit", hand = 0.2, ease = "even", keys = { { 0, V3(-28, 3.2, 21), V3(0, 13, -4), 64 }, { 0.32, V3(-20, 2.6, 25), V3(0, 12.4, -4), 62 }, { 0.75, V3(17, 3.8, 25), V3(0, 11, -4), 60 }, { 1, V3(23, 5.2, 21), V3(0, 11, -4), 62 } } },
	{ at = 15.6, name = "under the load", hand = 1.2, keys = { { 0, V3(-5.4, 2.0, -9.4), V3(0.1, 4.9, -4), 46, -3 }, { 1, V3(-2.2, 1.7, -10.8), V3(0.1, 5.9, -4), 50, 2 } } },
	{ at = 17.5, name = "he turns it", hand = 0.6, keys = { { 0, V3(27, 6, 19), V3(0, 18, -5), 62 }, { 1, V3(18, 3.4, 27), V3(0, 19, -5), 64 } } },
	{ at = 19.25, name = "the throw", hand = 0.5, ease = "even", keys = { { 0, V3(-7.5, 1.5, -13), V3(0, 5.6, -4), 58 }, { 0.6, V3(-7.8, 1.4, -13.4), V3(0, 8, -4), 62 }, { 1, V3(-8.6, 1.2, -14.6), function(s) return tip(PUSH) + ((moonAt(s)) - tip(PUSH)).Unit * 13 end, 70 } } },
	{ at = 21.0, name = "back to the sky", hand = 0.4, keys = { { 0, V3(9, 2.2, 27), V3(-9, 36, -30), 68 }, { 1, V3(6, 3.6, 24), V3(-16, 34, -44), 62 } } },
	{ at = 24.3, name = "quiet", hand = 0.6, keys = { { 0, V3(-7.6, 3.8, -14.2), V3(0.2, 5.0, -4), 42, 0, 0.35 }, { 1, V3(-4.8, 4.3, -11.6), V3(0.1, 4.6, -4), 38, 0, 0.4 } } },
	{ at = 27.55, name = "what is left", hand = 0.8, keys = { { 0, V3(-4.4, 3.9, -10.4), V3(-0.25, 4.25, -4.6), 36, 0, 0.55 }, { 1, V3(-2.9, 4.1, -9.6), V3(-0.2, 4.4, -4.6), 33, 0, 0.55 } } },
}

scene.beats = {
	{ name = "umbrella", from = 0, to = END, draw = function(p, k, d, s)
		local a = d.cast.keeper
		local base = a.base
		local f, open = shaft(s, base)
		local e = d.easel
		if open < 0.2 then e:shape("d_brolly", f * CF(0, -1.75, 0) * A(math.pi, 0, 0), 1.18, C(196, 62, 58), M.Fabric) else e:shape("brolly", f, V3(TALL * open, TALL * (1.12 - 0.12 * open), TALL * open), C(196, 62, 58), M.Fabric) end
	end },
	{ name = "moon", from = 0, to = END, draw = function(p, k, d, s)
		local at, turn = moonAt(s)
		local far = (at - SPOT).Magnitude
		d.easel:shape("moon", CF(at) * turn, BIG, MOON, M.Plaster)
		-- its own light: the same shape once more, a hair bigger, as a thin glowing skin; clearer the nearer it comes
		d.easel:shape("moon", CF(at) * turn, BIG * 1.004, C(206, 220, 255), M.Neon, 0.66 + 0.24 * (1 - part(far, 60, 420)))
		local look = CFrame.lookAt(at, SPOT) * A(R(90), 0, 0)
		d.easel:flat("glow_soft", look * CF(0, BIG * 0.6, 0), BIG * (2.5 + 1.2 * part(far, 100, 500)), C(150, 180, 255), 0.72)
		if s > 9 and s < PUSH + 0.6 then
			local on = part(s, 9, 11)
			d.easel:lamp(at + V3(-22, -BIG * 0.62, 26), COOL, 0.8 * on, 60)
			d.easel:lamp(at + V3(24, -BIG * 0.6, -24), COOL, 0.6 * on, 60)
		end
	end },
	{ name = "its shadow", from = 9.7, to = HIT, draw = function(p, k, d, s) p:shade(SPOT, 4 + 24 * part(k, 0, 4), 0.55 * part(k, 0, 3.4)) end },
	-- small things forget their weight
	{ name = "light things", from = STOP + 0.1, to = HIT, draw = function(p, k, d, s)
		for i = 1, 54 do
			local a, r = hash(i, 1) * 6.283, if i < 20 then 1.1 + 1.9 * hash(i, 2) else 3 + 26 * hash(i, 2) ^ 0.7
			local t0 = 0.3 + (if i < 20 then 0.8 else 1.6) * hash(i, 3) + r * 0.05
			local u = k - t0
			if u > 0 then
				local h = 0.35 * u + 0.16 * u * u * (0.5 + hash(i, 4)) + 0.05 * math.sin(s * 2 + i)
				local big = 0.12 + 0.22 * hash(i, 5) * (if i < 20 then 0.9 else 1.7)
				local pos = SPOT + V3(math.cos(a) * r, 0.05 + h, math.sin(a) * r)
				d.easel:shape("rock" .. (1 + i % 3), CF(pos) * A(u * (hash(i, 6) - 0.3), u * hash(i, 7) * 1.5, i), big * math.min(1, u * 5), C(158, 154, 166), M.Slate)
			end
		end
	end },
	{ name = "wind", from = 9.4, to = HIT, draw = function(p, k, d, s)
		p:mist("low", 16, CF(SPOT + V3(0, 1.5, 0)), V3(70, 2, 60), 13, C(128, 140, 176), 9, 0.8)
		p:embers("up", 22, CF(SPOT + V3(0, 1, 0)), V3(46, 1, 46), C(190, 210, 255), 12)
	end },
	{ name = "fire edge", from = 11.6, to = HIT, draw = function(p, k, d, s) -- the air in front of it glows
		local at = moonAt(s)
		local low = at - V3(0, BIG * 0.5, 0) -- its lowest point
		p:sparks("rub", 0, low, 1, 30, COOL)
		d.easel:lamp(low - V3(0, 9, 0), COOL, 0.9 * part(k, 0, 2), 50)
	end },
	{ name = "open", from = OPEN + 0.24, to = OPEN + 1.4, draw = function(p, k, d, s)
		p:ring(0, d:floor(SPOT), 9, C(214, 226, 255), 0.4, 1)
		p:skirt("puff", 0, d:floor(SPOT), 4, C(150, 154, 176), 8, { thin = true })
		p:drops("wet", 0, CF(tip(s)), V3(3, 0.4, 3), 26, 20, C(190, 214, 255), 0.5)
	end },
	{ name = "hit", from = HIT, to = HIT + 6, seed = 21, draw = function(p, k, d, s)
		local top = tip(HIT)
		p:flash("a", 0, top + V3(0, 0.4, 0), 26, C(214, 228, 255))
		p:ring(0, d:floor(SPOT), 44, C(206, 222, 255), 0.75, 3)
		p:ring(0.09, d:floor(SPOT), 30, COOL, 0.6, 2)
		p:cracks(0, d:floor(SPOT), 21, C(170, 200, 255), 5.6)
		p:slabs(0, d:floor(SPOT), 12.5, 17, 3.6, 32)
		p:stones("st", 0, d:floor(SPOT), 22, 24, 13, 1.5, d.kit.Stuff.get("stone"))
		p:skirt("dust", 0.13, d:floor(SPOT), 40, C(150, 156, 182), 26, { thin = true })
		p:sparks("sp", 0, top, 60, 58, C(222, 234, 255))
		p:lamp(0, SPOT + V3(0, 4, 0), COOL, 3, 60, 0.6)
		-- chips of the moon fly off all round
		for i = 1, 26 do
			local a, v = i / 26 * 6.283 + hash(i, 1), 20 + 26 * hash(i, 2)
			local u = k
			local pos = top + V3(math.cos(a) * (3 + v * u), 1 + (6 + 20 * hash(i, 3)) * u - 45 * u * u, math.sin(a) * (3 + v * u))
			if pos.Y > 0.3 then d.easel:shape("rock" .. (1 + i % 3), CF(pos) * A(u * 9 + i, u * 6, i), 0.5 + 0.9 * hash(i, 4), MOON, M.Slate) end
		end
	end },
	{ name = "rub", from = HIT + 0.35, to = PUSH + 0.1, draw = function(p, k, d, s) -- it grinds on the tip
		local at = tip(s)
		p:stream("spark", if s > SPIN then 60 else 26, CF(at), V3(0.4, 0.2, 0.4), function()
			return { Texture = "glint_star4", Color = d.kit.Pen.cs({ 0, C(236, 242, 255) }, { 1, COOL }), Size = d.kit.Pen.ns({ 0, 0.5 }, { 1, 0 }), Transparency = d.kit.Pen.ns({ 0, 0 }, { 1, 0.4 }), Lifetime = NumberRange.new(0.25, 0.6), Speed = NumberRange.new(9, 22), SpreadAngle = Vector2.new(80, 80), Acceleration = V3(0, -40, 0), LightEmission = 1, Brightness = 2.4 }
		end)
		d.easel:lamp(at + V3(0, -1.5, -4), COOL, 0.7 + 0.3 * math.sin(s * 31), 20)
	end },
	{ name = "whirl", from = SPIN + 0.4, to = PUSH + 0.3, draw = function(p, k, d, s) -- he turns it, the wind goes round
		local on = part(k, 0, 1.6)
		for i = 1, 3 do -- three discs of wind at different speeds
			d.easel:flat("swirl_ring", CF(tip(s) + V3(0, 6 + i * 7, 0)) * A(R(6 * math.sin(s + i)), -s * (4 + 5 * on) * (1 + i * 0.15) - i, 0), 60 + i * 7, C(196, 214, 255), 1 - 0.42 * on)
		end
	end },
	{ name = "throw", from = PUSH + 0.1, to = PUSH + 2.6, draw = function(p, k, d, s)
		p:ring(0, d:floor(SPOT), 36, C(214, 228, 255), 0.6, 2)
		p:skirt("dust", 0, d:floor(SPOT), 11, C(178, 186, 214), 14, { thin = true })
		p:sparks("sp", 0, tip(PUSH + 0.1), 70, 70, C(222, 234, 255), Vector3.yAxis, 40)
		p:lamp(0, tip(PUSH), COOL, 2.6, 60, 0.5)
	end },
	{ name = "landing", from = PUSH + 0.68, to = PUSH + 2, draw = function(p, k, d) p:skirt("d", 0, d:floor(SPOT), 7, C(140, 144, 166), 8, { thin = true }) end },
	{ name = "moon dust", from = HIT + 0.6, to = END, draw = function(p, k, d, s)
		p:stream("snow", if s < PUSH then 16 else 44, CF(SPOT + V3(0, 26, 0)), V3(60, 2, 60), function()
			return { Texture = "glow_soft", Color = d.kit.Pen.cs({ 0, C(224, 232, 255) }, { 1, C(224, 232, 255) }), Size = d.kit.Pen.ns({ 0, 0 }, { 0.1, 0.34 }, { 0.9, 0.26 }, { 1, 0 }), Transparency = d.kit.Pen.ns({ 0, 0.2 }, { 1, 0.35 }), Lifetime = NumberRange.new(6, 9), Speed = NumberRange.new(2.4, 4.2), EmissionDirection = Enum.NormalId.Bottom, SpreadAngle = Vector2.new(24, 24), LightEmission = 0.8, Brightness = 1.5 }
		end)
	end },
	{ name = "pebble", from = BONK - 1.1, to = END, draw = function(p, k, d, s)
		local at = pebble(s, d)
		if at then
			d.easel:shape("moon", CF(at) * A(s * 5 * (1 - part(s, CATCH, CATCH + 0.6)) + 0.4, s * 0.7, 0.3), PEB, C(246, 246, 255), M.Plaster)
			d.easel:shape("moon", CF(at) * A(s * 5 * (1 - part(s, CATCH, CATCH + 0.6)) + 0.4, s * 0.7, 0.3), PEB * 1.02, C(206, 220, 255), M.Neon, 0.8)
			d.easel:lamp(at + V3(0.2, 0.9, -0.9), C(190, 210, 255), 0.32 * part(s, CATCH - 0.1, CATCH + 0.5), 8)
			if s > CATCH then d.easel:flat("glow_soft", CF(at) * A(R(90), 0, 0), 1.9, C(170, 200, 255), 0.82) end
		end
	end },
	{ name = "tock", from = BONK, to = BONK + 0.6, draw = function(p, k, d, s) p:sparks("st", 0, SPOT + V3(0, 5.8, -0.5), 9, 12, C(255, 244, 200)) end },
}

local function feet(s, d) return d:place("keeper") end
local function mid() return SPOT + V3(0, 6, 0) end
scene.sounds = {
	{ 0.05, "wind_loop", V3(0, 8, -20), 0.5, 0.9, 5 }, { 3.9, "ice_start", feet, 0.35, 1.5 }, { 4.6, "harp2", feet, 0.7, 0.8 }, { LOOK + 0.35, "hurt", feet, 0.25, 1.3 },
	{ 6.9, "rumble_loop", V3(0, 20, -40), 0.9, 0.8, 7 }, { 7.2, "gate", V3(-6, 40, -60), 1, 0.7 }, { 9.6, "wind_loop", mid, 1.3, 1.2, 4.3 }, { 10.3, "fall", V3(0, 40, -20), 1.4, 0.6 },
	{ TAKE + 0.15, "leaf_start", feet, 0.9, 1 }, { OPEN + 0.22, "umbrella", mid, 1.5, 0.92 }, { OPEN + 0.5, "metal_break", mid, 0.35, 1.3 }, { 12.5, "fall", V3(0, 30, -4), 1.6, 0.85 },
	{ HIT, "quake", SPOT, 1.5, 0.8 }, { HIT, "star_burst", mid, 1.4, 0.7 }, { HIT + 0.01, "giant_step", SPOT, 1.5, 0.85 }, { HIT + 0.02, "umbrella", mid, 1.1, 0.7 }, { HIT + 0.12, "stone_break", SPOT, 1.2, 0.8 },
	{ HIT + 0.4, "stone_start", mid, 0.8, 0.8 }, { HIT + 1.7, "wood_break", mid, 0.6, 1.2 }, { HIT + 2.4, "stone_start", mid, 0.7, 0.9 }, { SPIN + 0.3, "whirl_loop", mid, 1.4, 0.8, 2.9 }, { SPIN + 0.5, "spin", mid, 1.2, 0.8 }, { SPIN + 1.7, "spin", mid, 1.4, 1 },
	{ PUSH - 0.75, "charge", mid, 1, 0.9 }, { PUSH + 0.08, "giant_rise", mid, 1.4, 1.05 }, { PUSH + 0.1, "slash_big", mid, 1.3, 0.8 }, { PUSH + 0.68, "body_fall", feet, 0.8, 1.1 }, { PUSH + 1.2, "wind_hit", V3(-20, 40, -30), 1.4, 0.8 }, { 22.7, "light_break", V3(-40, 60, -60), 1.5, 0.8 }, { 23.2, "harp1", V3(20, 10, 0), 0.8, 1 }, { 23.7, "harp3", V3(-20, 10, 0), 0.8, 1 }, { 24.1, "harp5", V3(0, 10, -20), 0.8, 1 },
	{ SHUT + 0.3, "umbrella", mid, 0.7, 1.25 }, { SHUT + 0.9, "leaf_start", feet, 0.5, 0.8 }, { BONK - 0.55, "fall", mid, 0.25, 2 }, { BONK, "wood_hit", mid, 0.7, 1.9 }, { BONK + 0.02, "harp4", mid, 0.6, 1.5 }, { CATCH, "coins", mid, 0.35, 1.3 }, { CATCH + 0.9, "heal", mid, 0.6, 1 },
}
scene.setup = function(d)
	for _, f in d.show.Body.falls(d.cast.keeper.way) do
		if f[1] < 11 then table.insert(d.sounds, { f[1], "wood_hit", f[2], 0.16, 0.72 + 0.1 * hash(f[1], 1) }) end
	end
end
return scene
