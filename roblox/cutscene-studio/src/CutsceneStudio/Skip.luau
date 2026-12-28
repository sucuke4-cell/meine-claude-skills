-- Skip: hold a button (finger, key, gamepad) for a moment to leave the scene. Small, in the corner, and it goes away with the scene.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local HOLD = 0.7
return function(scene: any, after: number?): () -> ()
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.DisplayOrder, gui.ResetOnSpawn = "CutsceneSkip", 600, false
	local b = Instance.new("TextButton")
	b.AnchorPoint, b.Position, b.Size = Vector2.new(1, 1), UDim2.new(1, -20, 1, -20), UDim2.fromOffset(132, 44) -- big enough for a thumb
	b.Text, b.Font, b.TextSize, b.AutoButtonColor = "Hold to skip", Enum.Font.GothamMedium, 16, false
	b.TextColor3, b.BackgroundColor3, b.BackgroundTransparency, b.ZIndex = Color3.new(1, 1, 1), Color3.fromRGB(18, 20, 30), 0.45, 2
	local round = Instance.new("UICorner")
	round.CornerRadius, round.Parent = UDim.new(0, 10), b
	local fill = Instance.new("Frame")
	fill.BackgroundColor3, fill.BackgroundTransparency, fill.BorderSizePixel, fill.Size = Color3.new(1, 1, 1), 0.7, 0, UDim2.fromScale(0, 1)
	round:Clone().Parent = fill
	fill.Parent, b.Parent = b, gui
	gui.Enabled = false
	gui.Parent = (Players.LocalPlayer :: any):WaitForChild("PlayerGui")
	local down, held, age = false, 0, 0
	local links: { RBXScriptConnection } = {}
	local function set(on: boolean) return function() down = on end end
	table.insert(links, b.MouseButton1Down:Connect(set(true)))
	table.insert(links, b.MouseButton1Up:Connect(set(false)))
	table.insert(links, b.MouseLeave:Connect(set(false)))
	local KEYS = { [Enum.KeyCode.Space] = true, [Enum.KeyCode.ButtonB] = true }
	table.insert(links, UserInputService.InputBegan:Connect(function(i) if KEYS[i.KeyCode] then down = true end end))
	table.insert(links, UserInputService.InputEnded:Connect(function(i) if KEYS[i.KeyCode] then down = false end end))
	table.insert(links, RunService.Heartbeat:Connect(function(dt)
		age += dt
		gui.Enabled = age > (after or 1)
		held = if down and gui.Enabled then held + dt else math.max(0, held - dt * 3)
		fill.Size = UDim2.fromScale(math.min(1, held / HOLD), 1)
		if held >= HOLD then scene:skip() end
	end))
	return function()
		for _, l in links do l:Disconnect() end
		gui:Destroy()
	end
end
