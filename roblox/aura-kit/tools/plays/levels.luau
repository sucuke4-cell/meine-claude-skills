-- One person, the three levels one after the other, filmed from the front.
local V3 = Vector3.new
return { length = 26, people = { { name = "Hero", look = "storm", path = function() return V3(0, 0, -4), 180 end } }, events = { { 0.4, "Hero", "key" }, { 6, "Hero", "key" }, { 13, "Hero", "key" }, { 24.4, "Hero", 0 } },
	camera = function(t) return CFrame.lookAt(V3(2.5, 4.4, 9.5), V3(0, 3.9, -4)), 66, 1 end }
