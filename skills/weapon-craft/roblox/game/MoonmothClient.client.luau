-- StarterPlayerScripts. Hold the mouse (or finger) = gather moonlight, let go = cut. Shows the swords of all players.
local Players, Storage, Tags = game:GetService("Players"), game:GetService("ReplicatedStorage"), game:GetService("CollectionService")
local folder = Storage:WaitForChild("Moonmoth")
local Moonmoth = require(folder:WaitForChild("Moonmoth"))
local event = Storage:WaitForChild("MoonmothEvent") :: RemoteEvent
local me = Players.LocalPlayer
-- sounds: put your own ids here after uploading them. Empty = silent, nothing breaks
local SOUNDS = { equip = "", flap_a = "", flap_b = "", charge = "", slash = "", burst = "", hit = "" }
local live: { [Instance]: any } = {}

local function show(tool: Instance)
	if live[tool] or not tool:IsDescendantOf(workspace) then return end
	local ok, moth = pcall(Moonmoth.attach, tool, { fx = Storage:FindFirstChild("MoonmothFX"), sounds = SOUNDS })
	if not ok then warn("Moonmoth:", moth); return end
	live[tool] = moth
	moth:equip()
end
local function hide(tool: Instance)
	if live[tool] then live[tool]:destroy(); live[tool] = nil end
end
local function watch(tool: Instance)
	tool.AncestryChanged:Connect(function() if tool:IsDescendantOf(workspace) then show(tool) else hide(tool) end end)
	show(tool)
	if tool:IsA("Tool") then
		tool.Activated:Connect(function()
			if me.Character and tool.Parent == me.Character then event:FireServer("charge") end
		end)
		tool.Deactivated:Connect(function()
			local cam = workspace.CurrentCamera
			if me.Character and tool.Parent == me.Character and cam then event:FireServer("slash", cam.CFrame.LookVector) end
		end)
	end
end
for _, t in Tags:GetTagged("Moonmoth") do task.spawn(watch, t) end
Tags:GetInstanceAddedSignal("Moonmoth"):Connect(watch)
Tags:GetInstanceRemovedSignal("Moonmoth"):Connect(hide)

event.OnClientEvent:Connect(function(player: Player, what: string, a: any, studs: number?)
	local tool = player.Character and player.Character:FindFirstChildOfClass("Tool")
	local moth = tool and live[tool]
	if not moth then return end
	if what == "charge" then moth:charge(true)
	elseif what == "cancel" then moth:charge(false)
	elseif what == "slash" then moth:slash()
	elseif what == "wave" then moth:slash(); moth:wave(a, studs or 42)
	elseif what == "hit" then moth:hit(a) end
end)
