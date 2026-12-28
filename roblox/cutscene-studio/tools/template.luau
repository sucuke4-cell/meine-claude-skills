-- NAME: write here in one sentence what happens and what the player feels.
-- Story time in seconds. The tools: python tools/studio.py check | still | board | film | place NAME
local V3, C = Vector3.new, Color3.fromRGB
local STOP, HIT, END = 2.4, 4.6, 8 -- the moments of the story: everything below hangs on them
local SPOT = V3(0, 0, -4)

local scene = {
	name = "NAME", length = END, set = "Square",
	slow = { { at = HIT + 0.05, speed = 0.08, last = 0.8, back = 0.3 } }, -- the blow is stretched
	cast = {
		hero = {
			look = "keeper",
			plan = { stand = { V3(12, 0, 6), 50 }, { 0, go = { V3(0, 0, -4) }, speed = 7, step = 2 }, { STOP, face = 0, time = 0.5 } },
			moods = { { 0, "calm" }, { STOP, "focus" }, { HIT, "shout" }, { HIT + 1, "smile" } },
			hands = { { 0, "loose", "loose" }, { STOP, "fist", "fist" } },
			eyes = { { STOP, function() return SPOT + V3(0, 9, -12) end } },
			-- lean, turn, side, nod in degrees, y in studs, r1 l1 = arm forward, r2 l2 = outward, r3 l3 = elbow, rf lf = { x, up, z, toes out }
			acts = { { at = STOP + 0.8, out = 0.6, keys = { { 0 }, { 0.7, lean = 14, turn = -22, y = -0.4, r1 = -40, r3 = 90 }, { 1.4, lean = -8, turn = 18, y = 0, r1 = 168, r3 = 6 }, { 2.2, lean = -4, r1 = 160 } } } },
		},
	},
	shots = {
		{ at = 0, name = "he comes", keys = { { 0, V3(18, 9, 22), V3(3, 4, -2), 50 }, { 1, V3(10, 4, 14), V3(0, 4, -4), 46 } } },
		{ at = STOP + 0.4, name = "his face", hand = 0.8, keys = { { 0, V3(-2.4, 4.4, -11), V3(0, 4.8, -4), 36, 0, 0.5 }, { 1, V3(-1.6, 4.0, -9.8), V3(0, 5, -4), 34, 0, 0.5 } } },
		{ at = HIT - 0.35, name = "the blow", ease = "even", keys = { { 0, V3(-14, 2.4, 12), V3(0, 7, -4), 62 }, { 1, V3(12, 3.4, 13), V3(0, 6, -4), 60 } } },
	},
	looks = { { at = 0, fade = 0, look = { Color = { Contrast = 0.06, Saturation = 0.05 }, Lighting = { Brightness = 1.8 } } } },
	kicks = { { at = HIT, power = 0.8, half = 0.25 } },
	flashes = { { at = HIT, len = 0.12, power = 0.5, color = C(255, 240, 214) } },
	beats = { -- p = pen of MoveKit, k = seconds since `from`, d = the show: d:hand("hero", "r"), d:at("hero", "Head"), d:floor(point)
		{ name = "blow", from = HIT, to = HIT + 2.5, draw = function(p, _, d)
			local fist = d:hand("hero", "r").Position
			p:flash("a", 0, fist, 9, C(255, 214, 140))
			p:ring(0, d:floor(SPOT), 24, C(255, 220, 160), 0.6, 2)
			p:sparks("s", 0, fist, 40, 40, C(255, 220, 150))
			p:skirt("d", 0.03, d:floor(SPOT), 12, C(150, 146, 160), 16, { thin = true })
			p:lamp(0, fist, C(255, 200, 120), 3, 40, 0.6)
		end },
	},
	-- { second, sound of MoveKit, place, loud, speed, how long a loop lasts }
	sounds = { { 0, "wind_loop", V3(0, 8, -20), 0.5, 1, 4 }, { STOP + 0.9, "charge", SPOT, 0.8, 1 }, { HIT, "quake", SPOT, 1.2, 1 }, { HIT, "star_burst", SPOT, 1, 1 }, { HIT + 1.4, "harp1", SPOT, 0.5, 1 } },
}
return scene
