--!strict
-- VfxShowcase (LocalScript in StarterPlayer.StarterPlayerScripts): a small test panel for every VfxKit effect.
-- Buttons play bursts on your character and toggle auras; quality 0-3; "Stop all". Press Play in Studio to use it.
-- Also listens for effects the server replicates (VfxKitNet), so 2-player tests show the other player's effects.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local effectsFolder = ReplicatedStorage:WaitForChild("VfxEffects")
for _, m in effectsFolder:GetChildren() do
	if m:IsA("ModuleScript") then
		VfxKit.register(m.Name, require(m) :: any)
	end
end
-- Replication is optional: only listen if a server script created the remote (see VfxServer.server.luau).
-- task.spawn so a missing server never blocks this panel.
task.spawn(function()
	local netModule = ReplicatedStorage:FindFirstChild("VfxKitNet")
	if netModule and netModule:IsA("ModuleScript") and ReplicatedStorage:WaitForChild("VfxKit_Play", 10) then
		(require(netModule) :: any).listen(VfxKit)
	end
end)

local player = Players.LocalPlayer
local auras: { [string]: any } = {}

local gui = Instance.new("ScreenGui")
gui.Name = "VfxShowcase"
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local panel = Instance.new("Frame")
panel.Size = UDim2.fromOffset(230, 0)
panel.AutomaticSize = Enum.AutomaticSize.Y
panel.Position = UDim2.fromOffset(12, 80)
panel.BackgroundColor3 = Color3.fromRGB(20, 22, 32)
panel.BackgroundTransparency = 0.15
panel.Parent = gui
local corner = Instance.new("UICorner")
corner.CornerRadius = UDim.new(0, 10)
corner.Parent = panel
local pad = Instance.new("UIPadding")
pad.PaddingTop, pad.PaddingBottom, pad.PaddingLeft, pad.PaddingRight =
	UDim.new(0, 8), UDim.new(0, 8), UDim.new(0, 8), UDim.new(0, 8)
pad.Parent = panel
local list = Instance.new("UIListLayout")
list.Padding = UDim.new(0, 6)
list.SortOrder = Enum.SortOrder.LayoutOrder
list.Parent = panel

local order = 0
local function button(text: string, color: Color3, onClick: (TextButton) -> ()): TextButton
	order += 1
	local b = Instance.new("TextButton")
	b.Size = UDim2.new(1, 0, 0, 34)
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextSize = 15
	b.Text = text
	b.LayoutOrder = order
	b.AutoButtonColor = true
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, 8)
	c.Parent = b
	b.Parent = panel
	b.Activated:Connect(function()
		onClick(b)
	end)
	return b
end

local LABELS = {
	BrainrotAura = "1  Rainbow Party Aura",
	CosmicAura = "2  Celestial Orrery Aura",
	SwordCombo = "3  Tide Cutter Combo",
	FrostSpecial = "4  Frost Uppercut",
	Transformation = "5  Storm Ascension",
	StormAura = "   Storm Aura (loop)",
}
for _, name in VfxKit.names() do
	local label = LABELS[name] or name
	local isAura = name:find("Aura") ~= nil
	button(label, if isAura then Color3.fromRGB(82, 60, 170) else Color3.fromRGB(30, 120, 140), function(b: TextButton)
		local character = player.Character
		if isAura then
			if auras[name] then
				auras[name]:stop()
				auras[name] = nil
				b.Text = label
			else
				auras[name] = VfxKit.play(name, { character = character })
				b.Text = label .. "  (on)"
			end
		else
			VfxKit.play(name, { character = character })
		end
	end)
end

local qualityButton: TextButton
qualityButton = button("Quality: " .. VfxKit.Quality.level, Color3.fromRGB(60, 64, 80), function()
	VfxKit.setQuality((VfxKit.Quality.level + 1) % 4)
	qualityButton.Text = "Quality: " .. VfxKit.Quality.level
end)
button("Stop all", Color3.fromRGB(150, 50, 60), function()
	VfxKit.stopAll()
	table.clear(auras)
	for _, child in panel:GetChildren() do
		if child:IsA("TextButton") then
			child.Text = child.Text:gsub("  %(on%)$", "")
		end
	end
end)
