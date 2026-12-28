-- StarTide: shows our own aura "Star Tide" (VfxKit). He lifts his hand, five stars fall, the night opens under his feet. He walks and runs with it, then closes his hand and it is gone.
-- Story time in seconds.
local V3 = Vector3.new
local CALL, BURST, UP, WALK, RUN, HALT, SHUT, END = 1.2, 1.98, 2.9, 6.0, 8.2, 10.6, 13.0, 15.4
local SPOT = V3(0, 0, -4)
-- the camera stays beside him while he moves
local function near(x: number, y: number, z: number): (number, any) -> Vector3
	return function(t, d)
		local sum = V3(0, 0, 0)
		for i = -5, 5 do sum += d:place("hero", t + i * 0.1) end -- the middle of a whole second: a heavy camera does not start and stop with him
		return sum / 11 + V3(x, y, z)
	end
end
local scene = {
	name = "StarTide", length = END, set = "Square",
	slow = { { at = BURST - 0.12, speed = 0.3, last = 0.55, back = 0.35 } },
	cast = {
		hero = {
			look = { from = "keeper", brolly = false },
			plan = { stand = { SPOT, 0 }, { WALK, go = { V3(4, 0, -12), V3(3, 0, -18) }, speed = 6, step = 2 }, { RUN, go = { V3(-6, 0, -20), V3(-13, 0, -12), V3(-9, 0, -4) }, speed = 14, step = 3 }, { HALT, face = 0, time = 0.6 } },
			moods = { { 0, "calm" }, { CALL, "focus" }, { UP, "smile" }, { SHUT - 0.3, "calm" }, { SHUT + 0.6, "smile" } },
			hands = { { 0, "loose", "loose" }, { CALL, "loose", "fist" }, { BURST, "loose", "open" }, { UP + 1.6, "loose", "loose" }, { SHUT, "loose", "fist" }, { SHUT + 1.4, "loose", "loose" } },
			acts = {
				{ at = CALL - 0.5, out = 0.5, keys = { { 0 }, { 0.6, lean = 6, nod = -8, r1 = 30, r2 = 14, r3 = 60, y = -0.12 }, { 1.2, lean = -8, nod = 16, r1 = 172, r2 = 12, r3 = 8, y = 0.02 }, { 1.36, lean = 4, nod = 4, y = -0.34, r1 = 160, r2 = 20, r3 = 20 }, { 2.1, lean = -4, nod = 12, r1 = 92, r2 = 46, r3 = 16, l1 = 10, l2 = 40, l3 = 24, y = -0.05 }, { 3.4, lean = -3, nod = 6, r1 = 60, r2 = 38, r3 = 34, l1 = 8, l2 = 34, l3 = 26 } } },
				{ at = SHUT - 0.5, out = 0.5, keys = { { 0 }, { 0.5, lean = -2, r1 = 96, r2 = 6, r3 = 70 }, { 0.75, lean = 3, nod = -6, r1 = 92, r2 = -4, r3 = 86, y = -0.06 }, { 1.7, lean = 2, nod = -8, r1 = 88, r2 = -4, r3 = 90 } } },
			},
		},
	},
	effects = {
		{ at = CALL + 0.02, to = SHUT, name = "StarTideAura", who = "hero", seed = 7 },
	},
	shots = {
		{ at = 0, name = "he looks up", keys = { { 0, V3(3.4, 4.7, -13.5), V3(0, 4.9, -4), 42 }, { 1, V3(2.2, 4.1, -12), V3(0, 5.7, -4), 44 } } },
		{ at = CALL + 0.1, name = "five stars fall", ease = "even", keys = { { 0, V3(-9.5, 1.3, -15), V3(0, 7.4, -4), 64 }, { 1, V3(-8, 1.6, -14), V3(0, 5, -4), 62 } } },
		{ at = BURST + 0.22, name = "the lake opens", ease = "out", keys = { { 0, V3(8, 15, -15), V3(0, 0.6, -4), 54 }, { 1, V3(-9, 10.5, -15.5), V3(0, 3.8, -4), 56 } } },
		{ at = 3.7, name = "umbrella of stars", keys = { { 0, V3(-10, 1.8, -14), V3(0, 5.9, -4), 54 }, { 1, V3(7, 2.8, -16), V3(0, 5.4, -4), 52 } } },
		{ at = WALK, name = "walk", hand = 0.5, keys = { { 0, near(9.5, 3.2, -11), near(0.4, 4.9, 0), 52 }, { 1, near(11.5, 2.4, -9), near(0.4, 4.9, 0), 52 } } },
		{ at = RUN, name = "run", hand = 0.8, keys = { { 0, near(-3, 6.5, -16), near(0, 4.4, 0), 54 }, { 1, near(-12.5, 4.5, -10), near(0, 4.8, 0), 54 } } },
		{ at = HALT + 0.15, name = "under the umbrella", ease = "soft", keys = { { 0, V3(-1.6, 0.8, -10.6), V3(-8.8, 6.6, -4), 66 }, { 1, V3(-4.6, 0.9, -12.2), V3(-9, 6.3, -4), 62 } } },
		{ at = SHUT - 0.75, name = "gone", keys = { { 0, V3(-4, 3.6, -17), V3(-9, 5.6, -4), 54 }, { 1, V3(-7.4, 4.3, -13), V3(-9, 4.7, -4), 44 } } },
	},
	looks = { { at = 0, fade = 0, look = { Color = { Contrast = 0.06, Saturation = 0.06 }, Lighting = { Brightness = 1.6 } } } },
	kicks = { { at = BURST, power = 0.7, half = 0.25 }, { at = UP - 0.15, power = 0.25, half = 0.16 } },
	sounds = {
		{ 0, "wind_loop", V3(0, 8, -20), 0.35, 1, 6 }, { 0.8, "leaf_start", SPOT, 0.4, 1.1 }, { CALL, "charge", SPOT, 0.5, 1.15 },
		-- the falling stars: a small whistle, then water and glass
		{ CALL + 0.05, "fall", V3(6, 14, 0), 0.4, 1.9 }, { 1.66, "water_hit", V3(3, 0, -4), 0.35, 1.5 }, { 1.67, "harp1", V3(3, 1, -4), 0.35, 1.2 }, { 1.76, "harp2", V3(-3, 1, -1), 0.35, 1.2 }, { 1.86, "harp3", V3(-2, 1, -7), 0.35, 1.2 }, { 1.96, "harp4", V3(4, 1, -2), 0.35, 1.2 },
		{ BURST, "star_burst", SPOT, 1.1, 0.85 }, { BURST, "quake", SPOT, 0.55, 1.2 }, { BURST + 0.02, "water_break", SPOT, 0.9, 0.75 }, { BURST + 0.15, "wave", SPOT, 0.8, 0.9 },
		{ 2.3, "whirl_loop", V3(0, 4, -4), 0.4, 1.1, 3.4 }, { UP - 0.16, "umbrella", V3(0, 9, -4), 1, 1.1 }, { UP - 0.1, "light_start", V3(0, 9, -4), 0.5, 1.1 }, { UP + 0.25, "harp5", V3(0, 9, -4), 0.5, 1 },
		{ 5.3, "fall", V3(-3, 14, -1), 0.3, 2.1 }, { 5.67, "water_hit", V3(-1, 0, -1), 0.4, 1.4 }, { 5.68, "harp3", V3(-1, 1, -1), 0.45, 1.3 },
		{ RUN, "wind_hit", V3(3, 4, -18), 0.6, 1.1 }, { RUN + 0.1, "whirl_loop", V3(-6, 4, -16), 0.45, 1.3, 2.3 }, { 10.31, "water_hit", V3(-15, 0, -6), 0.45, 1.3 }, { 10.32, "harp4", V3(-15, 1, -6), 0.45, 1.1 },
		{ SHUT, "umbrella", V3(-9, 9, -4), 0.8, 0.85 }, { SHUT + 0.1, "drain", V3(-9, 1, -4), 0.7, 1.1 }, { SHUT + 0.92, "light_hit", V3(-9, 1, -4), 0.5, 1.4 }, { SHUT + 0.94, "harp5", V3(-9, 2, -4), 0.6, 1.5 },
	},
}
scene.setup = function(d)
	for i, f in d.show.Body.falls(d.cast.hero.way) do table.insert(d.sounds, { f[1], "water_hit", f[2], 0.16, 1.5 + 0.12 * (i % 3) }) end -- every step lands in the lake
end
return scene
