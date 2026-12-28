-- The server half. A player's computer may only WISH for a level; here it is decided. For monsters and bosses: Judge.set(body, 1..3) from any server script.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Aura = require(ReplicatedStorage:WaitForChild("AuraKit") :: ModuleScript) :: any
local wish = ReplicatedStorage:FindFirstChild("AuraKit_Wish") or Instance.new("RemoteEvent")
wish.Name = "AuraKit_Wish"
wish.Parent = ReplicatedStorage
-- Who may have which level? Everybody everything, until you write a rule here, for example:
-- Aura.Judge.allowed = function(player, level) return level <= (player:GetAttribute("AuraLevel") or 1) end
Aura.Judge.serve(wish)
