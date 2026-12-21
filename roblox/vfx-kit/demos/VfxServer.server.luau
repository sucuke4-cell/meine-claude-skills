--!strict
-- VfxServer (Script in ServerScriptService), optional: lets the showcase replicate effects to other players.
-- A client asks with the "VfxKit_Request" RemoteEvent; the server checks the name and rate (VfxKitNet) and sends
-- the effect to nearby players. In a real game the SERVER decides when an ability fires (after its own checks).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Net = require(ReplicatedStorage:WaitForChild("VfxKitNet")) :: any

local request = Instance.new("RemoteEvent")
request.Name = "VfxKit_Request"
request.Parent = ReplicatedStorage

request.OnServerEvent:Connect(function(player: Player, name: any)
	if typeof(name) == "string" then
		Net.fire(player, name, nil)
	end
end)
