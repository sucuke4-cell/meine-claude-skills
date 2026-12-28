-- Camera: turns a shot written with a few keys into a moving camera. Everything is calculated from the time.
-- shot = { at = 3.2, name = "boots", keys = { { 0, eye, look, angle, roll, blur }, { 1, eye, look, angle } }, ease = "soft", hand = 1, ride = "keeper" }
--   eye and look: a Vector3, or function(s, d) -> Vector3 (s = story second, d = the show: d:at("keeper", "Head")). ride: both count from where that person stands.
--   ease: soft (starts and stops gently) | even | out (whips in, settles) | into (pulls away) | keys keep their own speed between them.
--   hand: how much the cameraman breathes, 0 = tripod. blur: 0..1, everything far from the looked-at point goes soft.
local V3 = Vector3.new
local Camera = {}
local function soft(u: number): number return u * u * u * (10 + u * (6 * u - 15)) end
local EASE = {
	soft = function(u) return 0.35 * u + 0.65 * soft(u) end,
	even = function(u) return u end,
	out = function(u) return 1 - (1 - u) ^ 4 end,
	into = function(u) return u ^ 2.6 end,
}
Camera.ease = EASE
local function val(x: any, s: number, d: any, ride: Vector3): Vector3
	return if type(x) == "function" then x(s, d) else x + ride
end
local function curve(a: any, b: any, c: any, e: any, k: number): any -- one smooth way through four points
	local k2, k3 = k * k, k * k * k
	return (b * 2 + (c - a) * k + (a * 2 - b * 5 + c * 4 - e) * k2 + (b * 3 - a - c * 3 + e) * k3) * 0.5
end
function Camera.view(shot: any, u: number, s: number, screen: number, d: any): (CFrame, number, number, number)
	local keys, n = shot.keys, #shot.keys
	local x = (EASE[shot.ease or "soft"] or EASE.soft)(math.clamp(u, 0, 1))
	local ride = if shot.ride then d:place(shot.ride) else Vector3.zero
	local i = 1
	while i < n - 1 and x > keys[i + 1][1] do i += 1 end
	local a, b = keys[i], keys[math.min(n, i + 1)]
	local k = if b[1] > a[1] then math.clamp((x - a[1]) / (b[1] - a[1]), 0, 1) else 0
	local p, q = keys[math.max(1, i - 1)], keys[math.min(n, i + 2)]
	local eye = curve(val(p[2], s, d, ride), val(a[2], s, d, ride), val(b[2], s, d, ride), val(q[2], s, d, ride), k)
	local look = curve(val(p[3], s, d, ride), val(a[3], s, d, ride), val(b[3], s, d, ride), val(q[3], s, d, ride), k)
	local kk = k * k * (3 - 2 * k)
	local function num(j: number, other: number): number local v = a[j] or other; return v + ((b[j] or v) - v) * kk end
	local fov, roll, blur = num(4, 55), num(5, 0), num(6, 0)
	local far = (look - eye).Magnitude
	-- a hand, not a machine: two slow waves, bigger the longer the lens is not used
	local h = (shot.hand or 0.6) * far * 0.0035
	local t = screen + (shot.seed or 0)
	eye += V3(math.sin(t * 1.3) + 0.5 * math.sin(t * 2.9 + 1), 0.8 * math.sin(t * 1.7 + 2) + 0.4 * math.sin(t * 3.3), 0) * h * 0.5
	look += V3(math.sin(t * 1.1 + 4) + 0.4 * math.sin(t * 2.7), 0.8 * math.sin(t * 1.5 + 1) + 0.4 * math.sin(t * 3.1 + 2), 0) * h
	local dir = look - eye
	local up = if math.abs(dir.Unit.Y) > 0.985 then V3(0, 0, -1) else Vector3.yAxis
	return CFrame.lookAt(eye, look, up) * CFrame.Angles(0, 0, math.rad(roll + (shot.hand or 0.6) * 0.25 * math.sin(t * 0.9))), fov, blur, far
end
return Camera
