-- Under the magnifier: gathering, the change of level, going out. Close.
local V3 = Vector3.new
return { length = 16, people = { { name = "Hero", look = "storm", path = function() return V3(0, 0, -4), 180 end } }, events = { { 0.3, "Hero", 3 }, { 7, "Hero", 1 }, { 10, "Hero", 0 }, { 13, "Hero", 2 } },
	camera = function(t) return CFrame.lookAt(V3(3.2, 3, 5.4), V3(0, 3.9, -4)), 64, 1 end }
