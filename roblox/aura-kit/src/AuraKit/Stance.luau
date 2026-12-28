-- Stance: what the body does while the aura rises and burns. Laid over Roblox's own animation by turning the joints (MoveKit/Acting), R15 and R6, nothing to upload.
-- The transformations are baked (tools/poses.py); the calm stances are calculated and never stand still.
local Parts = require(script.Parent.Parts)
local Look = require(script.Parent.Look)
local Poses = require(script.Parent.Poses) :: any
local Acting, Num = Parts.Acting, Parts.Num
for name, p in Poses do
	Acting.poses["aura_" .. name] = p
end
local Stance = {}
local sin = math.sin
local FIST, OPEN = { "fist", "fist" }, { "open", "open" }

-- The three transformations (Poses.luau: up1 up2 up3). He never shows effort: slow, chin low, eyes up, still before he strikes. hands / mood = what changes when.
local FACE = {
	{ { 0, "calm" }, { 0.4, "cold" }, { 1.3, "lofty" }, { 1.95, "menace" }, { 3.4, "cold" } },
	{ { 0, "cold" }, { 0.6, "lofty" }, { 2, "menace" }, { 3.2, "shout" }, { 3.6, "menace" }, { 4.8, "cold" } },
	{ { 0, "cold" }, { 0.6, "shut" }, { 1.15, "menace" }, { 3.4, "lofty" }, { 4.7, "menace" }, { 6, "shout" }, { 6.6, "menace" }, { 9, "cold" } },
}
local HAND = {
	{ { 0, { "loose", "loose" } }, { 1, { "open", "loose" } }, { 1.98, FIST } },
	{ { 0, OPEN }, { 2.4, FIST }, { 3.22, OPEN }, { 3.7, FIST } },
	{ { 0, OPEN }, { 4.8, FIST }, { 6, OPEN }, { 8.32, { "fist", "open" } }, { 9.1, OPEN } },
}
local function now(list: { any }, t: number): any
	local out = list[1][2]
	for _, q in list do
		if t >= q[1] then
			out = q[2]
		end
	end
	return out
end
-- t = seconds since the change, still = 1 stands .. 0 runs, own = seconds he has been seen (somebody who comes late glides into the pose)
function Stance.rise(t: number, level: number, still: number, seen: number): any
	local l = Look.level(level)
	local pose = Acting.at("aura_up" .. level, t)
	pose.weight = Num.soft(Num.part(math.min(t, seen), 0, 0.3)) * (1 - Num.soft(Num.part(t, l.over - 0.9, l.over))) * still
	local a, b = l.pull[1], l.rise
	if t > a and t < b then -- the body fights against what it holds
		local shake = math.rad(1.7 * Num.part(t, a, b))
		pose.waist *= CFrame.Angles(shake * sin(t * 61), shake * 0.6 * sin(t * 47), shake * 0.6 * sin(t * 53))
	end
	pose.mood, pose.grab = now(FACE[level], t), now(HAND[level], t)
	return pose
end
-- Level 1 and 2, standing: broad, fists beside the body, breathing. k = 0..1
function Stance.proud(t: number, k: number): any
	local b = sin(t * 2.1)
	return { mood = "cold", grab = FIST, weight = 0.85 * k, lean = 4 + 1.4 * b, turn = 11 + 1.5 * sin(t * 0.7), nod = -13 - b, y = -0.09,
		ra = { -14 + 2 * b, 25 + 2.2 * b, 34 + 3 * sin(t * 2.1 - 0.5) }, la = { -6 + 2 * sin(t * 2.1 - 0.3), 29 + 2.2 * sin(t * 2.1 - 0.2), 40 + 3 * sin(t * 2.1 - 0.8) }, rl = { -9, 11, 8 }, ll = { 12, 10, 17 } }
end
-- Level 3: he hangs in the air. All limbs swing on one slow wave, each a little later than the one before; right and left never the same.
-- go = 0 stands .. 1 full speed (leans into it, legs trail behind), bank = tilt into a curve in degrees, u = size of the body
function Stance.hover(t: number, k: number, high: number, go: number, bank: number, u: number): any
	local w = t * 2 * math.pi / 5.2
	local function wave(late: number, big: number): number
		return big * sin(w - late * 2 * math.pi)
	end
	local mix = Num.mix
	return { mood = "cold", grab = OPEN, weight = k, tip = 0,
		lean = mix(-5 + wave(0.05, 2.5), 34 + wave(0.05, 2), go), turn = mix(6 + wave(0.1, 4), bank * 0.5, go), nod = mix(-9 + wave(0.13, 2.5), 2, go), y = (high + wave(0, 0.16)) * u,
		ra = { mix(14 + wave(0.16, 6), -40 + wave(0.1, 5), go), mix(40 + wave(0.2, 7), 26 + wave(0.1, 4), go), mix(30 + wave(0.26, 7), 22, go) },
		la = { mix(6 + wave(0.2, 7), -34 + wave(0.16, 5), go), mix(46 + wave(0.24, 6), 31 + wave(0.14, 4), go), mix(24 + wave(0.3, 8), 30, go) },
		rl = { mix(-6 + wave(0.24, 4), -20 + wave(0.2, 6), go), 6, mix(24 + wave(0.3, 7), 34 + wave(0.3, 8), go) },
		ll = { mix(20 + wave(0.28, 4), 4 + wave(0.24, 6), go), 7, mix(58 + wave(0.36, 6), 70 + wave(0.34, 8), go) } }
end
function Stance.play(model: Model, pose: any)
	Acting.apply(model, pose)
end
return Stance
