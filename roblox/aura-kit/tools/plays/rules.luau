-- Only the bodies for tests.luau.
local V3 = Vector3.new
return { set = false, length = 1, me = "Me", events = {}, camera = function() return CFrame.new(0, 5, 20), 70, 1 end,
	people = { { name = "Me", path = function() return V3(0, 0, 0), 0 end }, { name = "You", r6 = true, path = function() return V3(-8, 0, 0), 0 end }, { name = "Mob", player = false, path = function() return V3(0, 0, -14), 0 end } } }
