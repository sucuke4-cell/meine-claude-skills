-- Transformation 3 as his player sees it: his own camera behind him, the film (Scene.luau), his camera again.
local V3 = Vector3.new
return { scene = true, length = 10.8, people = { { name = "Hero", look = "storm", path = function() return V3(0, 0, -4), 180 end } }, events = { { 0, function(Kit, names) names.Hero.Character:SetAttribute("Aura", string.format("2 2 %.3f", workspace:GetServerTimeNow() - 60)) game:GetService("CollectionService"):AddTag(names.Hero.Character, "Aura") end }, { 0.4, "Hero", 3 } },
	camera = function() return CFrame.lookAt(V3(3, 7.4, -17), V3(0, 4.6, -4)), 70, 1 end }
