--!strict
-- VfxShowcase (LocalScript in StarterPlayer.StarterPlayerScripts): a small test panel for every VfxKit effect.
-- Buttons play bursts on your character and toggle auras; quality 0-3; "Stop all". Press Play in Studio to use it.
-- Also listens for effects the server replicates (VfxKitNet), so 2-player tests show the other player's effects.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local VfxKit = require(ReplicatedStorage:WaitForChild("VfxKit"))
local effectsFolder = ReplicatedStorage:WaitForChild("VfxEffects")
for _, m in effectsFolder:GetChildren() do
	if m:IsA("ModuleScript") then
		VfxKit.register(m.Name, require(m) :: any)
	end
end
VfxKit.Anims.preload()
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

-- Button grid that never covers the character: 4 columns at the top on touch devices (thumbstick and jump button are
-- at the bottom), 2 columns bottom right on PC (the chat is top left). It is scaled down so it always fits the screen.
local CELL, GAP, PAD = Vector2.new(168, 36), 6, 8
local panel = Instance.new("Frame")
panel.AutomaticSize = Enum.AutomaticSize.Y
panel.BackgroundColor3 = Color3.fromRGB(20, 22, 32)
panel.BackgroundTransparency = 0.15
panel.Parent = gui
local corner = Instance.new("UICorner")
corner.CornerRadius = UDim.new(0, 10)
corner.Parent = panel
local pad = Instance.new("UIPadding")
pad.PaddingTop, pad.PaddingBottom, pad.PaddingLeft, pad.PaddingRight =
	UDim.new(0, PAD), UDim.new(0, PAD), UDim.new(0, PAD), UDim.new(0, PAD)
pad.Parent = panel
local grid = Instance.new("UIGridLayout")
grid.CellSize = UDim2.fromOffset(CELL.X, CELL.Y)
grid.CellPadding = UDim2.fromOffset(GAP, GAP)
grid.SortOrder = Enum.SortOrder.LayoutOrder
grid.Parent = panel
local uiScale = Instance.new("UIScale")
uiScale.Parent = panel

local function layout()
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local columns = if touch then 4 else 2
	local width = CELL.X * columns + GAP * (columns - 1) + PAD * 2
	grid.FillDirectionMaxCells = columns
	panel.Size = UDim2.fromOffset(width, 0)
	panel.AnchorPoint = if touch then Vector2.new(0.5, 0) else Vector2.new(1, 1)
	panel.Position = if touch then UDim2.new(0.5, 0, 0, 4) else UDim2.new(1, -8, 1, -8)
	uiScale.Scale = math.clamp((gui.AbsoluteSize.X * (if touch then 1 else 0.38) - 16) / width, 0.4, 1)
end
layout()
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(layout)

local order = 0
local function button(text: string, color: Color3, onClick: (TextButton) -> ()): TextButton
	order += 1
	local b = Instance.new("TextButton")
	b.BackgroundColor3 = color
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Font = Enum.Font.GothamBold
	b.TextSize = 13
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
	IceSlam = "6  Ice Slam",
	LastMinute = "7  Last Minute (film)",
	StarPull = "8  Star Pull (film)",
	StarEye = "9  The Star That Looked Back (51 s film)",
	StormAura = "Storm Aura (loop)",
	StarTideAura = "Star Tide (loop)",
	FireBreath = "Fire Breath",
	FrostBreath = "Frost Breath",
	StormBreath = "Storm Breath",
}
local auraButtons: { [string]: TextButton } = {}

-- Remember a running aura and show "(on)" on its button; handle = nil means it is off.
local function setAura(name: string, handle: any)
	auras[name] = handle
	local b = auraButtons[name]
	if b then
		b.Text = (LABELS[name] or name) .. (if handle then "  (on)" else "")
	end
end

for _, name in VfxKit.names() do
	local label = LABELS[name] or name
	local isAura = name:find("Aura") ~= nil
	local made = button(label, if isAura then Color3.fromRGB(82, 60, 170) else Color3.fromRGB(30, 120, 140), function(_b: TextButton)
		local character = player.Character
		if isAura then
			if auras[name] then
				auras[name]:stop()
				setAura(name, nil)
			else
				setAura(name, VfxKit.play(name, { character = character }))
			end
		else
			VfxKit.perform(name, {
				character = character,
				onAura = function(handle: any) -- Storm Ascension ends in the Storm Aura: its button can switch it off
					if auras.StormAura then
						auras.StormAura:stop()
					end
					setAura("StormAura", handle)
				end,
			})
		end
	end)
	if isAura then
		auraButtons[name] = made
	end
end

local qualityButton: TextButton
qualityButton = button("Quality: " .. VfxKit.Quality.level, Color3.fromRGB(60, 64, 80), function()
	VfxKit.setQuality((VfxKit.Quality.level + 1) % 4)
	qualityButton.Text = "Quality: " .. VfxKit.Quality.level
end)
button("Stop all", Color3.fromRGB(150, 50, 60), function()
	VfxKit.stopAll()
	for name in auraButtons do
		setAura(name, nil)
	end
end)
