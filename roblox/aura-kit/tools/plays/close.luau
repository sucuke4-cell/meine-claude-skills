-- The levels as they burn, close, from the front and from behind (the camera of the player).
local V3 = Vector3.new
local function at(a, far, up, look, fov) return function(t) local r = math.rad(a) return CFrame.lookAt(V3(math.sin(r) * far, up, -4 + math.cos(r) * far), V3(0, look, -4)), fov end end
local SHOT = { { 0, at(12, 8.5, 3.4, 4.2, 62) }, { 4, at(200, 12.5, 6.4, 4.2, 70) }, { 8, at(14, 10, 3, 4.6, 66) }, { 12, at(200, 12.5, 6.4, 4.2, 70) }, { 16, at(16, 11, 2.6, 5.4, 70) }, { 20, at(200, 12.5, 7.4, 5.4, 70) } }
return { length = 24, people = { { name = "Hero", look = "storm", path = function() return V3(0, 0, -4), 180 end } }, events = { { -1, function(Kit, names) Kit.Judge.set(names.Hero.Character, 1, 1.4) end }, { 7, function(Kit, names) Kit.Judge.set(names.Hero.Character, 2, 2.2) end }, { 14, function(Kit, names) Kit.Judge.set(names.Hero.Character, 3, 5) end } },
	camera = function(t) local s for i, q in SHOT do if t >= q[1] then s = i end end local cf, fov = SHOT[s][2](t) return cf, fov, s end }
