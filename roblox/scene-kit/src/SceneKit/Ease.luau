--!strict
-- SceneKit / Ease: curves, windows and repeatable randomness. Pure functions: the same input gives the same picture on every run.
local Ease = {}

local function sat(u: number): number return math.clamp(u, 0, 1) end
Ease.sat = sat

-- 0..1 position of t between a and b (a jump when b <= a)
function Ease.span(t: number, a: number, b: number): number
	if b <= a then return if t >= b then 1 else 0 end
	return sat((t - a) / (b - a))
end
function Ease.smooth(u: number): number u = sat(u); return u * u * (3 - 2 * u) end
function Ease.soft(u: number): number u = sat(u); return u ^ 3 * (10 + u * (6 * u - 15)) end -- starts and stops without a jerk: cameras
function Ease.out(u: number, power: number?): number return 1 - (1 - sat(u)) ^ (power or 3) end -- fast start, soft landing: hits, bursts
function Ease.into(u: number, power: number?): number return sat(u) ^ (power or 3) end -- slow start, fast end: suction, falls
function Ease.over(u: number, amount: number?): number -- shoots past 1 and settles: doors, plates locking in
	local k, v = amount or 1.6, sat(u) - 1
	return 1 + v * v * ((k + 1) * v + k)
end
function Ease.ramp(t: number, a: number, b: number): number return Ease.smooth(Ease.span(t, a, b)) end
-- 0 outside a..b, fades in and out inside it
function Ease.window(t: number, a: number, b: number, fadeIn: number, fadeOut: number): number
	if t < a or t >= b then return 0 end
	return math.min(Ease.ramp(t, a, a + fadeIn), 1 - Ease.ramp(t, b - fadeOut, b))
end
-- 1 at time a, halves every `half` seconds: shake, light after an impact
function Ease.decay(t: number, a: number, half: number): number return if t < a then 0 else 0.5 ^ ((t - a) / half) end

-- 0..1, repeatable for the same numbers
function Ease.hash(a: number, b: number?): number
	local x = math.sin(a * 12.9898 + (b or 0) * 78.233) * 43758.5453
	return x - math.floor(x)
end
-- -1..1, smooth over time; a different seed gives an independent curve
function Ease.wave(x: number, seed: number): number return math.clamp(math.noise(x, seed * 9.17 + 0.31, 0.53) * 2, -1, 1) end

return Ease
