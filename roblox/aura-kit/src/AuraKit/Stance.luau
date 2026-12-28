-- Stance: what the body does while the aura rises and burns. Laid over Roblox's own animation by turning the joints (MoveKit/Acting), R15 and R6, nothing to upload.
-- gather = a real recording (bends down, scoops), burst = thrown open; the calm stances are calculated and never stand still.
local Parts = require(script.Parent.Parts)
local Poses = require(script.Parent.Poses) :: any
local Acting, Num = Parts.Acting, Parts.Num
for name, p in Poses do
	Acting.poses["aura_" .. name] = p
end
local Stance = {}
local sin = math.sin
local FIST, OPEN = { "fist", "fist" }, { "open", "open" }

-- He pulls the power out of the floor and tears it open. t = seconds since the change, rise = when it bursts, still = 1 stands .. 0 runs
function Stance.rise(t: number, rise: number, still: number): any
	local pose
	if t < rise then
		pose = Acting.at("aura_gather", 1.45 * Num.part(t, 0, rise) ^ 0.85)
		pose.weight = Num.soft(Num.part(t, 0, 0.16))
		local shake = math.rad(0.4 + 1.6 * Num.part(t, 0, rise)) -- the whole body fights against it
		pose.waist *= CFrame.Angles(shake * sin(t * 61), shake * 0.6 * sin(t * 47), shake * 0.6 * sin(t * 53))
		pose.mood, pose.grab = "effort", FIST
	else
		local k = t - rise
		pose = Acting.at("aura_burst", 0.02 + k)
		pose.weight = 1 - Num.soft(Num.part(k, 0.75, 1.5))
		pose.mood, pose.grab = "shout", OPEN
		pose.pos = Vector3.new(pose.pos.X, math.min(pose.pos.Y, 0), pose.pos.Z) -- the recording jumps, he stays on the floor
	end
	pose.weight *= still
	return pose
end
-- Level 2, standing: broad, fists beside the body, breathing. k = 0..1
function Stance.proud(t: number, k: number): any
	local b = sin(t * 2.1)
	return { mood = "focus", grab = FIST, weight = 0.8 * k, lean = 3 + 1.2 * b, turn = 7 + 1.5 * sin(t * 0.7), nod = -4 - b, y = -0.06,
		ra = { -10 + 2 * b, 21 + 2.2 * b, 30 + 3 * sin(t * 2.1 - 0.5) }, la = { -4 + 2 * sin(t * 2.1 - 0.3), 24 + 2.2 * sin(t * 2.1 - 0.2), 36 + 3 * sin(t * 2.1 - 0.8) }, rl = { -7, 9, 7 }, ll = { 9, 8, 13 } }
end
-- Level 3: he hangs in the air. All limbs swing on one slow wave, each a little later than the one before; right and left never the same.
-- go = 0 stands .. 1 full speed (leans into it, legs trail behind), bank = tilt into a curve in degrees, u = size of the body
function Stance.hover(t: number, k: number, high: number, go: number, bank: number, u: number): any
	local w = t * 2 * math.pi / 5.2
	local function wave(late: number, big: number): number
		return big * sin(w - late * 2 * math.pi)
	end
	local mix = Num.mix
	return { mood = "focus", grab = OPEN, weight = k, tip = 0,
		lean = mix(-5 + wave(0.05, 2.5), 34 + wave(0.05, 2), go), turn = mix(6 + wave(0.1, 4), bank * 0.5, go), nod = mix(6 + wave(0.13, 3), 4, go), y = (high + wave(0, 0.16)) * u,
		ra = { mix(14 + wave(0.16, 6), -40 + wave(0.1, 5), go), mix(40 + wave(0.2, 7), 26 + wave(0.1, 4), go), mix(30 + wave(0.26, 7), 22, go) },
		la = { mix(6 + wave(0.2, 7), -34 + wave(0.16, 5), go), mix(46 + wave(0.24, 6), 31 + wave(0.14, 4), go), mix(24 + wave(0.3, 8), 30, go) },
		rl = { mix(-6 + wave(0.24, 4), -20 + wave(0.2, 6), go), 6, mix(24 + wave(0.3, 7), 34 + wave(0.3, 8), go) },
		ll = { mix(20 + wave(0.28, 4), 4 + wave(0.24, 6), go), 7, mix(58 + wave(0.36, 6), 70 + wave(0.34, 8), go) } }
end
function Stance.play(model: Model, pose: any)
	Acting.apply(model, pose)
end
return Stance
