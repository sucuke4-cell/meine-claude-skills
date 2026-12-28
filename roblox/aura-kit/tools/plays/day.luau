-- By day: a normal avatar on every level, an old body with six parts, a giant.
local V3, C = Vector3.new, Color3.fromRGB
local function stand(x, z) return function() return V3(x, 0, z), 180 end end
return { day = true, length = 12, me = "One", people = {
	{ name = "One", shirt = C(92, 150, 84), path = stand(-13, -4) }, { name = "Two", shirt = C(60, 66, 120), path = stand(-4.5, -5) }, { name = "Three", look = "storm", path = stand(5, -5) },
	{ name = "Old", r6 = true, shirt = C(196, 74, 64), path = stand(14, -4) }, { name = "Giant", player = false, size = 2.4, shirt = C(70, 60, 90), path = stand(3, -30) } },
	events = { { 0.2, "One", 1 }, { 0.2, "Two", 2 }, { 0.2, "Three", 3 }, { 0.2, "Old", 2 }, { 0.2, "Giant", 3 } },
	camera = function(t) return CFrame.lookAt(V3(0.5, 5, 13), V3(0.5, 5.2, -5)), 74, 1 end }
