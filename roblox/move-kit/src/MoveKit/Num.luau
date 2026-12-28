-- Num: small maths that everything shares. All of it is a pure function, so every screen gets the same picture from (time, seed).
local Num = {}
local clamp = math.clamp

function Num.hash(a: number, b: number?): number -- 0..1, always the same for the same input
	local x = math.sin(a * 127.1 + (b or 0) * 311.7 + 7.3) * 43758.5453
	return x - math.floor(x)
end
function Num.spread(a: number, b: number?, by: number): number -- 1 +- by
	return 1 + (Num.hash(a, b) * 2 - 1) * by
end
function Num.part(t: number, a: number, b: number): number -- how far t is between a and b, 0..1
	return if b <= a then (if t >= b then 1 else 0) else clamp((t - a) / (b - a), 0, 1)
end
function Num.mix(a: any, b: any, k: number): any
	return a + (b - a) * k
end
function Num.out(k: number, p: number?): number -- quick start, long braking
	return 1 - (1 - clamp(k, 0, 1)) ^ (p or 3)
end
function Num.into(k: number, p: number?): number
	return clamp(k, 0, 1) ^ (p or 3)
end
function Num.soft(k: number): number
	k = clamp(k, 0, 1)
	return k * k * (3 - 2 * k)
end
function Num.over(k: number, by: number?): number -- goes a little too far once and comes back
	k = clamp(k, 0, 1)
	local c = (by or 0.1) * 17
	return 1 + (c + 1) * (k - 1) ^ 3 + c * (k - 1) ^ 2
end
function Num.keys(t: number, list: { { number } }): number -- { {time, value}, ... }
	local n = #list
	if t <= list[1][1] then
		return list[1][2]
	end
	for i = 2, n do
		local a, b = list[i - 1], list[i]
		if t < b[1] then
			return a[2] + (b[2] - a[2]) * Num.soft((t - a[1]) / (b[1] - a[1]))
		end
	end
	return list[n][2]
end
function Num.ring(i: number, n: number, seed: number, loose: number?): number -- angle of the i-th of n, never evenly spread
	return (i - 1 + (Num.hash(i, seed) - 0.5) * (loose or 0.6)) / n * 2 * math.pi
end
function Num.dir(a: number): Vector3
	return Vector3.new(math.cos(a), 0, math.sin(a))
end
function Num.flat(v: Vector3, other: Vector3?): Vector3 -- level direction, never zero
	local f = Vector3.new(v.X, 0, v.Z)
	return if f.Magnitude > 1e-3 then f.Unit else (other or Vector3.new(0, 0, -1))
end
function Num.face(p: Vector3, dir: Vector3, up: Vector3?): CFrame -- looks along dir, also straight up or down
	local d = if dir.Magnitude > 1e-4 then dir.Unit else Vector3.new(0, 0, -1)
	return CFrame.lookAt(p, p + d, up or (if math.abs(d.Y) > 0.98 then Vector3.xAxis else Vector3.yAxis))
end
function Num.curve(a: Vector3, b: Vector3, c: Vector3, k: number): Vector3
	local u = 1 - k
	return a * (u * u) + b * (2 * u * k) + c * (k * k)
end
return Num
