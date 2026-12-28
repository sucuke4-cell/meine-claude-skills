-- The screen half: draws every aura and gives the own one a key (G) and a round button.
-- Tap = next level, at the highest one = off. Hold = off at once. While the transformation is shown as a film, the key, the jump and SKIP end the film.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Players = game:GetService("Players")
local Aura = require(ReplicatedStorage:WaitForChild("AuraKit") :: ModuleScript) :: any
local wish = ReplicatedStorage:WaitForChild("AuraKit_Wish") :: RemoteEvent
Aura.start({ shapes = ReplicatedStorage:WaitForChild("MoveKit_Shapes") }) -- sounds = "rbxassetid://..." once AuraKit.ogg is uploaded (silent until then)

local KEY, HOLD = Enum.KeyCode.G, 0.45
local me = Players.LocalPlayer
local GLOW, DARK = Color3.fromRGB(150, 176, 255), Color3.fromRGB(16, 16, 34)
local function level(): number
	local body = me.Character
	return if body then Aura.Judge.level(body) else 0
end

local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn = "AuraKit", false
local button = Instance.new("TextButton")
button.Name, button.Text, button.AutoButtonColor, button.AnchorPoint = "Aura", "AURA", false, Vector2.new(0.5, 0.5)
button.BackgroundColor3, button.BackgroundTransparency, button.TextColor3 = DARK, 0.25, Color3.new(1, 1, 1)
button.Font, button.TextSize = Enum.Font.GothamBold, 13
local round, edge = Instance.new("UICorner"), Instance.new("UIStroke")
round.CornerRadius = UDim.new(0.5, 0)
round.Parent = button
edge.Color, edge.Thickness, edge.Transparency, edge.ApplyStrokeMode = GLOW, 2, 0.45, Enum.ApplyStrokeMode.Border
edge.Parent = button
local pips: { Frame } = {}
for i = 1, Aura.Judge.most do -- three lights: how strong it burns
	local p, c = Instance.new("Frame"), Instance.new("UICorner")
	p.AnchorPoint, p.Size, p.Position, p.BorderSizePixel = Vector2.new(0.5, 0.5), UDim2.fromOffset(7, 7), UDim2.new(0.5, (i - 2) * 13, 0.76, 0), 0
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = p
	p.Parent = button
	pips[i] = p
end
local hint = Instance.new("TextLabel")
hint.BackgroundTransparency, hint.TextColor3, hint.Font, hint.TextSize, hint.Text = 1, GLOW, Enum.Font.GothamBold, 13, "G"
hint.AnchorPoint, hint.Position, hint.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.24), UDim2.fromOffset(20, 14)
hint.Parent = button
button.Parent = gui
local function fit() -- on a phone above the jump button, else in the lower corner
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	button.Size = if touch then UDim2.fromOffset(66, 66) else UDim2.fromOffset(62, 62)
	button.Position = if touch then UDim2.new(1, -62, 1, -196) else UDim2.new(1, -54, 1, -54)
	hint.Visible = not touch
end
fit()
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(fit)
gui.Parent = me:WaitForChild("PlayerGui")

local function show()
	local n = level()
	for i, p in pips do
		p.BackgroundColor3 = if i <= n then Color3.new(1, 1, 1) else GLOW
		p.BackgroundTransparency = if i <= n then 0 else 0.75
	end
	TweenService:Create(edge, TweenInfo.new(0.25), { Transparency = if n > 0 then 0 else 0.45, Thickness = 2 + n * 0.6 }):Play()
end
local down: number? = nil
local only = false
local function press()
	only = Aura.Scene.on() ~= nil -- while the film runs a tap only ends it
	Aura.Scene.stop()
	down = os.clock()
	TweenService:Create(button, TweenInfo.new(0.1), { BackgroundTransparency = 0 }):Play()
end
local function free()
	if down then
		down = nil
		if not only then
			wish:FireServer((level() + 1) % (Aura.Judge.most + 1))
		end
	end
	TweenService:Create(button, TweenInfo.new(0.2), { BackgroundTransparency = 0.25 }):Play()
end
local function touch(input: InputObject): boolean
	return input.UserInputType == Enum.UserInputType.MouseButton1 or input.UserInputType == Enum.UserInputType.Touch
end
button.InputBegan:Connect(function(input)
	if touch(input) then
		press()
	end
end)
button.InputEnded:Connect(function(input)
	if touch(input) then
		free()
	end
end)
UserInputService.InputBegan:Connect(function(input, taken)
	if input.KeyCode == KEY and not taken then -- not while somebody types in the chat
		press()
	end
end)
UserInputService.InputEnded:Connect(function(input)
	if input.KeyCode == KEY then
		free()
	end
end)
UserInputService.JumpRequest:Connect(function()
	Aura.Scene.stop()
end)
Aura.Scene.changed = function(on: boolean)
	gui.Enabled = not on
end
RunService.Heartbeat:Connect(function()
	if down and os.clock() - down > HOLD then
		down = nil
		if level() > 0 then
			wish:FireServer(0)
		end
	end
end)

local link: RBXScriptConnection? = nil
local function body(c: Model)
	if link then
		link:Disconnect()
	end
	link = c:GetAttributeChangedSignal("Aura"):Connect(show)
	show()
end
me.CharacterAdded:Connect(body)
if me.Character then
	body(me.Character)
end
show()
