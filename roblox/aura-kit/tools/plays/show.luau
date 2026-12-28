-- First part of the film: the three levels, each with its own shot. The rest comes from run.luau and day.luau (see README).
local V3 = Vector3.new
local function soft(u) u = math.clamp(u, 0, 1) return u * u * (3 - 2 * u) end
local MID = V3(0, 0, -4)
-- start, end: angle, distance, height of the camera, height it looks at, fov
local S = { { 0, { 24, 9.4, 2.6, 3.7, 58 }, { 8, 8, 2.2, 4, 58 } }, { 4.2, { -34, 12, 1.5, 4, 62 }, { -8, 10.8, 2.4, 4.5, 62 } }, { 9, { 30, 12.5, 1.1, 3.6, 62 }, { 6, 15.5, 1.7, 6, 64 } } }
local END = 15
return { length = END, people = { { name = "Hero", look = "storm", path = function() return MID, 180 end } }, events = { { 0.3, "Hero", 1 }, { 4.5, "Hero", 2 }, { 9.3, "Hero", 3 } },
	camera = function(t) local i = 1 while S[i + 1] and t >= S[i + 1][1] do i += 1 end
		local a, b = S[i][2], S[i][3] local u = soft((t - S[i][1]) / ((S[i + 1] and S[i + 1][1] or END) - S[i][1])) local q = {} for k = 1, 5 do q[k] = a[k] + (b[k] - a[k]) * u end
		local r = math.rad(q[1]) return CFrame.lookAt(MID + V3(math.sin(r) * q[2], q[3], math.cos(r) * q[2]), MID + V3(0, q[4], 0)), q[5], i end }
