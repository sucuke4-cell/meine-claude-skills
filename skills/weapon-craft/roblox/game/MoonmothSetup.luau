-- Once, in Studio (not while playing): import Moonmoth.glb, click the model in the Explorer, then type into the command bar:
--   require(game.ReplicatedStorage.Moonmoth.MoonmothSetup)()
-- It builds a finished Tool out of the model and puts it into StarterPack.
return function(scale: number?)
	local LivingRig, Moonmoth = require(script.Parent.LivingRig), require(script.Parent.Moonmoth)
	local model = game:GetService("Selection"):Get()[1]
	assert(model and model:IsA("Model"), "Click the imported Moonmoth model first")
	model = model:Clone()
	model.Parent = workspace
	local rig = LivingRig.new(model, Moonmoth.DATA)
	model:ScaleTo(model:GetScale() * (scale or .62) / rig.k) -- 1 = 7 studs long, .62 fits a player
	rig = LivingRig.new(model, Moonmoth.DATA)
	local tool, handle = Instance.new("Tool"), Instance.new("Part")
	tool.Name, tool.RequiresHandle, tool.CanBeDropped = "Moonmoth", true, false
	handle.Name, handle.Size, handle.Transparency, handle.CanCollide = "Handle", Vector3.new(.4, .4, 1), 1, false
	handle.CFrame, handle.Massless = rig.base.CFrame * rig.frame, true
	tool.Grip = (CFrame.Angles(math.pi / 2, 0, 0) * Moonmoth.GRIP):Inverse()
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") then
			p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.Massless = false, false, false, false, true
			local w = Instance.new("WeldConstraint")
			w.Part0, w.Part1, w.Parent = handle, p, handle
		end
	end
	handle.Parent = tool
	model.Parent = tool
	tool:AddTag("Moonmoth")
	tool.Parent = game:GetService("StarterPack")
	print("Moonmoth is ready in StarterPack. Press Play, hold the mouse button and let go.")
end
