-- SkyGate on a small stage (grass, a block figure as the hero): only for the storyboard (tools/run.py fills in GATE), in a game the real map and player are there.
return { new = function(kit, origin, onEnd)
	local gate = GATE
	local function put(size, cf, color, material) local p = Instance.new("Part"); p.Size, p.CFrame, p.Color, p.Material = size, origin * cf, color, material or Enum.Material.Grass; p.Parent = workspace end
	local C, V, CF = Color3.fromRGB, Vector3.new, CFrame.new
	put(V(400, 1, 400), CF(0, -.5, 0), C(74, 104, 70))
	for i = 1, 26 do local a, r = i * 2.4, 34 + i * 3.4; put(V(9 + i % 5 * 3, 6 + i * 7 % 17, 9), CF(math.cos(a) * r, 2, 20 + math.abs(math.sin(a)) * r) * CFrame.Angles(0, i, 0), C(58, 76, 78)) end
	local x, z = 0, -22; local shirt, skin, legs = C(196, 78, 62), C(234, 184, 146), C(52, 58, 84)
	put(V(2, 2, 1), CF(x, 3, z), shirt); put(V(1.2, 1.2, 1.2), CF(x, 4.6, z), skin); put(V(1.34, .5, 1.34), CF(x, 5.1, z), C(70, 44, 32))
	for s = -1, 1, 2 do put(V(1, 2, 1), CF(x + 1.5 * s, 3, z) * CFrame.Angles(.08 * s, 0, .06 * s), shirt); put(V(1, 2, 1), CF(x + .5 * s, 1, z), legs) end
	return gate.new(kit, origin, onEnd)
end }
