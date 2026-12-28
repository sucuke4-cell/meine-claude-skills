-- As in the game: the camera of the player behind him. Level 2 runs, turns, jumps and lands, then level 3 glides over the square and goes out.
local V3 = Vector3.new
local SPEED = 16
-- way over the floor: seconds, x, z (smooth curve through the points), y = jumps
local W = { { 0, 0, 34 }, { 1.9, 0, 34 }, { 2.3, 0.3, 32 }, { 3.5, 3, 13 }, { 4.7, -3, -5 }, { 5.6, -16, -14 }, { 6.6, -30, -8 }, { 7.6, -34, 7 }, { 8.6, -25, 20 }, { 9.7, -8, 24 }, { 10.6, 2, 24 }, { 15.4, 2, 24 }, { 15.9, 4, 23 }, { 17.2, 22, 14 }, { 18.4, 30, -2 }, { 19.6, 20, -16 }, { 20.8, 2, -20 }, { 21.5, -4, -20 }, { 30, -4, -20 } }
local function spot(t)
	local i = 1 while i < #W - 1 and t >= W[i + 1][1] do i += 1 end
	local a, b = W[i], W[i + 1] local p, q = W[math.max(1, i - 1)], W[math.min(#W, i + 2)]
	local u = math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1)
	local function f(k) local m0 = if a[1] == p[1] then 0 else (b[k] - p[k]) / (b[1] - p[1]) local m1 = if q[1] == b[1] then 0 else (q[k] - a[k]) / (q[1] - a[1]) if math.abs(b[k] - a[k]) < 1e-6 then m0, m1 = 0, 0 end local d = b[1] - a[1]
		return (2 * u ^ 3 - 3 * u * u + 1) * a[k] + (u ^ 3 - 2 * u * u + u) * m0 * d + (-2 * u ^ 3 + 3 * u * u) * b[k] + (u ^ 3 - u * u) * m1 * d end
	return f(2), f(3)
end
local JUMPS = { { 3.9, 50 }, { 8.3, 72 } }
local yaw
return { length = 24.5, people = { { name = "Hero", look = "storm", path = function(t)
		local x, z = spot(t) local x2, z2 = spot(t + 0.06)
		local dx, dz = x2 - x, z2 - z
		if dx * dx + dz * dz > 0.02 then local want = math.deg(math.atan2(-dx, -dz)) yaw = yaw or want local d = (want - yaw + 180) % 360 - 180 yaw += d * 0.16 end
		local y = 0 for _, j in JUMPS do local k = t - j[1] if k > 0 then y = math.max(y, j[2] * k - 98 * k * k) end end
		return V3(x, y, z), yaw or 0
	end } },
	events = { { -1, function(Kit, names) Kit.Judge.set(names.Hero.Character, 2, 9) end }, { 11, function(Kit, names) Kit.Judge.set(names.Hero.Character, 3, 4) end }, { 23, "Hero", 0 } },
	camera = function(t, names, Kit)
		local root = names.Hero.root.Position
		local c = names.cam or { a = 0 } names.cam = c
		local want = yaw or 0 local d = (want - c.a + 180) % 360 - 180 c.a += d * 0.045
		c.y = (c.y or 3) + (root.Y - (c.y or 3)) * 0.25
		local r = math.rad(c.a) local look = V3(root.X, c.y + 1.5, root.Z)
		return CFrame.lookAt(look + V3(math.sin(r) * 13, 4.2, math.cos(r) * 13), look), 70, 1
	end }
