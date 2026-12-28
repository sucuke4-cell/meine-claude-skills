-- The panel of the test world: every move with its key. Keyboard: press the key, the mouse aims. Phone: tap a move, it goes for the nearest dummy ahead.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")
local Players = game:GetService("Players")
local Kit = require(ReplicatedStorage:WaitForChild("MoveKit") :: ModuleScript) :: any
local wish = ReplicatedStorage:WaitForChild("MoveKit_Wish") :: RemoteEvent
local tell = ReplicatedStorage:WaitForChild("MoveKit_Tell") :: RemoteEvent
local me = Players.LocalPlayer
local SIGN = { One = "1", Two = "2", Three = "3", Four = "4", Five = "5", Six = "6", Seven = "7", Eight = "8", Nine = "9", Zero = "0", Minus = "-", Equals = "=", LeftBracket = "[", RightBracket = "]", Semicolon = ";", Quote = "'", Comma = ",", Period = ".", BackSlash = "\\" }

-- everybody with a body of 15 parts gets clothes, a face and hands
local function wear(m: Model, look: string)
	local hum = m:WaitForChild("Humanoid", 8) :: Humanoid?
	if hum and hum.RigType == Enum.HumanoidRigType.R15 and m:WaitForChild("Head", 8) then
		task.wait(0.4) -- until the body is complete
		Kit.Doll.dress(m, look)
		Kit.Doll.start()
	end
end
local LOOKS, count = { "red", "green", "ochre" }, 0
local function someone(m: Instance)
	count += 1
	task.spawn(wear, m :: Model, LOOKS[1 + count % 3])
end
for _, m in CollectionService:GetTagged(Kit.Ground.TAG) do
	someone(m)
end
CollectionService:GetInstanceAddedSignal(Kit.Ground.TAG):Connect(someone)
me.CharacterAdded:Connect(function(c)
	wear(c, "keeper")
end)
if me.Character then
	task.spawn(wear, me.Character, "keeper")
end

local function ahead(range: number): Vector3? -- nearest target in front, else a point on the floor
	local root = me.Character and me.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local cam = workspace.CurrentCamera
	if not root or not cam then
		return nil
	end
	local look = Vector3.new(cam.CFrame.LookVector.X, 0, cam.CFrame.LookVector.Z).Unit
	local best, far = nil, range + 5
	for _, m in CollectionService:GetTagged(Kit.Ground.TAG) do
		local r = m:FindFirstChild("HumanoidRootPart") :: BasePart?
		local d = r and Vector3.new(r.Position.X - root.Position.X, 0, r.Position.Z - root.Position.Z)
		if d and d.Magnitude < far and d.Magnitude > 0.1 and d.Unit:Dot(look) > 0.4 then
			best, far = (r :: BasePart).Position, d.Magnitude
		end
	end
	return best or root.Position + look * math.min(range, 26)
end
local function pointed(): Vector3?
	local cam = workspace.CurrentCamera
	if not cam then
		return nil
	end
	local m = UserInputService:GetMouseLocation()
	local ray = cam:ViewportPointToRay(m.X, m.Y)
	local rules = RaycastParams.new()
	rules.FilterType = Enum.RaycastFilterType.Exclude
	local skip: { Instance } = {}
	if me.Character then
		table.insert(skip, me.Character)
	end
	local live = workspace:FindFirstChild("MoveKit_Live")
	if live then
		table.insert(skip, live)
	end
	rules.FilterDescendantsInstances = skip
	local hit = workspace:Raycast(ray.Origin, ray.Direction * 600, rules)
	return if hit then hit.Position else ray.Origin + ray.Direction * 120
end

local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn = "MoveKitPanel", false
local list = Instance.new("ScrollingFrame")
list.Size, list.Position, list.AnchorPoint = UDim2.new(0, 230, 0.62, 0), UDim2.new(1, -10, 0.12, 0), Vector2.new(1, 0)
list.BackgroundColor3, list.BackgroundTransparency, list.BorderSizePixel = Color3.fromRGB(16, 18, 28), 0.25, 0
list.ScrollBarThickness, list.CanvasSize, list.AutomaticCanvasSize = 5, UDim2.new(), Enum.AutomaticSize.Y
list.Parent = gui
local order = Instance.new("UIListLayout")
order.Padding, order.SortOrder = UDim.new(0, 3), Enum.SortOrder.Name
order.Parent = list
local words = Instance.new("TextLabel")
words.Size, words.Position, words.AnchorPoint = UDim2.new(0.6, 0, 0, 40), UDim2.new(0.5, 0, 1, -14), Vector2.new(0.5, 1)
words.BackgroundTransparency, words.TextColor3, words.Font, words.TextSize, words.TextWrapped, words.TextStrokeTransparency = 1, Color3.new(1, 1, 1), Enum.Font.GothamMedium, 18, true, 0.5
words.Parent = gui

local ready: { [string]: number } = {}
local bars: { [string]: Frame } = {}
local letters: { TextLabel } = {}
local function go(name: string, touch: boolean)
	local move = Kit.Moves[name]
	local aim = if touch then ahead(move.range) else pointed()
	if aim then
		wish:FireServer(name, aim)
		words.Text = move.say
	end
end
local keys: { [Enum.KeyCode]: string } = {}
for name, move in Kit.Moves do
	local row = Instance.new("TextButton")
	row.Name, row.Size, row.Text = name, UDim2.new(1, -8, 0, 34), "  " .. string.gsub(name, "(%l)(%u)", "%1 %2")
	row.BackgroundColor3, row.TextColor3, row.Font, row.TextSize, row.BorderSizePixel, row.TextXAlignment = Color3.fromRGB(38, 42, 62), Color3.new(1, 1, 1), Enum.Font.GothamMedium, 15, 0, Enum.TextXAlignment.Left
	row.Parent = list
	local bar = Instance.new("Frame")
	bar.BackgroundColor3, bar.BackgroundTransparency, bar.BorderSizePixel, bar.Size = Color3.fromRGB(110, 150, 255), 0.55, 0, UDim2.new(0, 0, 1, 0)
	bar.Parent = row
	bars[name] = bar
	if move.key then
		local ok, code = pcall(function()
			return (Enum.KeyCode :: any)[move.key]
		end)
		if ok and code then
			keys[code] = name
			local k = Instance.new("TextLabel")
			k.Size, k.Position, k.BackgroundTransparency, k.Text = UDim2.new(0, 30, 1, 0), UDim2.new(1, -32, 0, 0), 1, SIGN[move.key] or move.key
			k.TextColor3, k.Font, k.TextSize = Color3.fromRGB(170, 190, 255), Enum.Font.GothamBold, 15
			k.Parent = row
			table.insert(letters, k)
		end
	end
	row.Activated:Connect(function(input)
		go(name, true) -- the button is where the mouse is, so it always aims ahead
	end)
end
local function fit() -- a phone has no keys, and its jump button needs the lower corner
	local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	list.Size = UDim2.new(0, if touch then 200 else 230, if touch then 0.5 else 0.62, 0)
	words.Text = if touch then "Tap a move." else "Press a key or tap a move."
	for _, k in letters do
		k.Visible = not touch
	end
end
fit()
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(fit)
gui.Parent = me:WaitForChild("PlayerGui")
UserInputService.InputBegan:Connect(function(input, taken)
	local name = keys[input.KeyCode]
	if name and not taken then
		go(name, false)
	end
end)
tell.OnClientEvent:Connect(function(kind: string, ...: any)
	if kind == "cast" then
		local _, name, caster = ...
		if caster == me.Character then
			ready[name] = os.clock() + (Kit.Moves[name].cooldown or 4)
		end
	end
end)
RunService.Heartbeat:Connect(function()
	for name, bar in bars do
		local left = math.max(0, (ready[name] or 0) - os.clock())
		bar.Size = UDim2.new(left / (Kit.Moves[name].cooldown or 4), 0, 1, 0)
	end
end)
