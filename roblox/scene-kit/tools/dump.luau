local scene = make()
for _, t in TIMES do
	scene:seek(t)
	local cf, fov = scene.view, scene.fov
	local o = { string.format('{"t":%.3f,"fov":%.2f,"cam":[%s],"parts":[', t, fov, table.concat({ cf:GetComponents() }, ",")) }
	local first = true
	for _, p in M.workspace:GetDescendants() do
		if p.ClassName == "Part" and p.CFrame.Position.Y < 9000 then
			local c, s = p.Color, p.Size
			table.insert(o, string.format('%s{"cf":[%s],"size":[%g,%g,%g],"color":[%g,%g,%g],"mat":"%s"}', if first then "" else ",", table.concat({ p.CFrame:GetComponents() }, ","), s.X, s.Y, s.Z, c.R, c.G, c.B, p.Material.Name))
			first = false
		end
	end
	print(table.concat(o) .. "]}")
end
