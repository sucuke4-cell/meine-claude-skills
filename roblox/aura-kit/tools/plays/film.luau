-- The whole game in one go, exactly as the player sees it: transformation 1, he runs, transformation 2, he runs and jumps, transformation 3, he glides over the square, off.
local V3 = Vector3.new
local SPEED = 16
-- way over the floor: seconds, x, z (smooth curve through the points), y = jumps
local W = { { 0, 0, -18 }, { 5.3, 0, -18 }, { 5.9, -2, -13 }, { 6.9, -4, 0 }, { 7.6, -2, 9 }, { 13.6, -2, 9 }, { 14.2, 0, 15 }, { 15.4, 13, 24 }, { 16.5, 28, 14 }, { 17.7, 30, -6 }, { 18.9, 16, -20 }, { 20, 2, -20 }, { 20.8, 0, -11 }, { 21.3, 0, -5 }, { 31.4, 0, -5 }, { 32, 2, 1 }, { 33.2, 13, 17 }, { 34.4, 29, 10 }, { 35.6, 30, -9 }, { 36.8, 14, -19 }, { 37.7, 5, -16 }, { 50, 5, -16 } }
local function spot(t)
	local i = 1 while i < #W - 1 and t >= W[i + 1][1] do i += 1 end
	local a, b = W[i], W[i + 1] local p, q = W[math.max(1, i - 1)], W[math.min(#W, i + 2)]
	local u = math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
	local function f(k) local m0 = if a[1] == p[1] then 0 else (b[k] - p[k]) / (b[1] - p[1]) local m1 = if q[1] == b[1] then 0 else (q[k] - a[k]) / (q[1] - a[1]) if math.abs(b[k] - a[k]) < 1e-6 then m0, m1 = 0, 0 end local d = b[1] - a[1]
		return (2 * u ^ 3 - 3 * u * u + 1) * a[k] + (u ^ 3 - 2 * u * u + u) * m0 * d + (-2 * u ^ 3 + 3 * u * u) * b[k] + (u ^ 3 - u * u) * m1 * d end
	return f(2), f(3)
end
local JUMPS = { { 15.9, 50 }, { 18, 72 } }
local yaw = 180
return { scene = true, length = 40, people = { { name = "Hero", look = "storm", path = function(t)
		local x, z = spot(t) local x2, z2 = spot(t + 0.06)
		local dx, dz = x2 - x, z2 - z
		if dx * dx + dz * dz > 0.02 then local want = math.deg(math.atan2(-dx, -dz)) yaw = yaw or want local d = (want - yaw + 180) % 360 - 180 yaw += d * 0.16 end
		local y = 0 for _, j in JUMPS do local k = t - j[1] if k > 0 then y = math.max(y, j[2] * k - 98 * k * k) end end
		return V3(x, y, z), yaw or 0
	end } },
	events = { { 0.8, "Hero", "key" }, { 8.1, "Hero", "key" }, { 21.7, "Hero", "key" }, { 38.2, "Hero", 0 } },
	camera = function(t, names, Kit)
		local root = names.Hero.root.Position
		local c = names.cam or { a = 180 } names.cam = c
		local want = yaw or 0 local d = (want - c.a + 180) % 360 - 180 c.a += d * 0.045
		c.y = (c.y or 3) + (root.Y - (c.y or 3)) * 0.25
		local r = math.rad(c.a) local look = V3(root.X, c.y + 1.5, root.Z)
		return CFrame.lookAt(look + V3(math.sin(r) * 13, 4.2, math.cos(r) * 13), look), 70, 1
	end }
