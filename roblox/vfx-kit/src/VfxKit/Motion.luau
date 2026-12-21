--!strict
-- Motion: easing, curves and per-frame movers that run on the job clock (no extra connections).
local Runner = require(script.Parent.Runner)
local Build = require(script.Parent.Build)
type Job = Runner.Job

local Motion = {}

-- Easing (t in 0..1)
function Motion.linear(t: number): number
	return t
end
function Motion.outCubic(t: number): number
	return 1 - (1 - t) ^ 3
end
function Motion.inCubic(t: number): number
	return t ^ 3
end
function Motion.inOutSine(t: number): number
	return -(math.cos(math.pi * t) - 1) / 2
end
function Motion.outBack(t: number): number
	local c1, c3 = 1.70158, 2.70158
	return 1 + c3 * (t - 1) ^ 3 + c1 * (t - 1) ^ 2
end
function Motion.outElastic(t: number): number
	if t == 0 or t == 1 then
		return t
	end
	return 2 ^ (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi) / 3) + 1
end

function Motion.lerp(a: number, b: number, t: number): number
	return a + (b - a) * t
end

-- Quadratic Bezier point.
function Motion.bezier(p0: Vector3, p1: Vector3, p2: Vector3, t: number): Vector3
	local u = 1 - t
	return p0 * (u * u) + p1 * (2 * u * t) + p2 * (t * t)
end

-- Animate any numeric property set over `dur` seconds starting at job time `start`.
-- apply(k) receives the eased progress 0..1.
function Motion.animate(job: Job, start: number, dur: number, ease: (number) -> number, apply: (number) -> ())
	Runner.every(job, function(j: Job, _dt: number): boolean?
		if j.t < start then
			return false
		end
		local k = math.clamp((j.t - start) / dur, 0, 1)
		apply(ease(k))
		return k >= 1
	end)
end

-- Grow a part from size a to size b (and optionally fade) — rings, shockwaves, spheres.
function Motion.grow(job: Job, part: BasePart, start: number, dur: number, a: Vector3, b: Vector3, fadeFrom: number?, fadeTo: number?)
	local cf = part.CFrame
	Motion.animate(job, start, dur, Motion.outCubic, function(k: number)
		part.Size = a:Lerp(b, k)
		part.CFrame = cf
		if fadeFrom and fadeTo then
			part.Transparency = Motion.lerp(fadeFrom, fadeTo, k)
		end
	end)
end

-- Grow a flat card (Build.card) from size a to b and fade it: shockwaves, ground rings, slash reveals.
function Motion.growCard(job: Job, card: BasePart, start: number, dur: number, a: Vector2, b: Vector2,
	fadeFrom: number?, fadeTo: number?, ease: ((number) -> number)?)
	Motion.animate(job, start, dur, ease or Motion.outCubic, function(k: number)
		local tr = if fadeFrom and fadeTo then Motion.lerp(fadeFrom, fadeTo, k) else nil
		Build.cardSet(card, a:Lerp(b, k), nil, tr)
	end)
end

-- Keep `part` orbiting around a moving centre: getCenter() -> CFrame. Runs until the job ends.
function Motion.orbit(job: Job, part: BasePart, getCenter: () -> CFrame, radius: number, height: number, speed: number, phase: number, bob: number?)
	Runner.every(job, function(j: Job, _dt: number): boolean?
		local a = j.t * speed + phase
		local c = getCenter()
		local y = height + (bob or 0) * math.sin(j.t * 2 + phase)
		part.CFrame = c * CFrame.new(math.cos(a) * radius, y, math.sin(a) * radius) * CFrame.Angles(0, -a, 0)
		return false
	end)
end

-- Spin a part around its own axis (degrees per second) while following an anchor CFrame.
function Motion.spin(job: Job, part: BasePart, getCenter: () -> CFrame, offset: CFrame, degPerSec: number)
	Runner.every(job, function(j: Job, _dt: number): boolean?
		part.CFrame = getCenter() * offset * CFrame.Angles(0, math.rad(j.t * degPerSec), 0)
		return false
	end)
end

return Motion
