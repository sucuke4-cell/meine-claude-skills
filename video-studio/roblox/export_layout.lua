-- Roblox Studio (Edit) → JSON layout for three.js (skill fight-choreo §9, decision 2026-12-18).
-- Exports every BasePart under workspace.FightScene (except FX) with size, position, rotation (3x3, column order X,Y,Z axes),
-- colour, material, shape, transparency, lights/fire, and the attribute "Blender" (name of a GLB that replaces the part in three.js).
-- Units stay in studs; three.js scales them. Run with execute_luau and save the returned string as episodes/<ep>/layout.json.
local HttpService = game:GetService("HttpService")
local root = workspace:FindFirstChild("FightScene")
assert(root, "workspace.FightScene missing — run build_fight_scene.lua first")

local function c3(c) return {math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5)} end
local function r3(x) return math.floor(x * 1000 + 0.5) / 1000 end

local out = {unit = "stud", parts = {}, lighting = {}}
for _, p in root:GetDescendants() do
	if p:IsA("BasePart") and not p:IsDescendantOf(root.FX) then
		local cf = p.CFrame
		local rx, ry, rz = cf.RightVector, cf.UpVector, -cf.LookVector -- local X, Y, Z axes in world space
		local e = {
			name = p.Name, group = p.Parent.Name, class = p.ClassName,
			shape = p:IsA("Part") and p.Shape.Name or p.ClassName,
			size = {r3(p.Size.X), r3(p.Size.Y), r3(p.Size.Z)},
			pos = {r3(cf.X), r3(cf.Y), r3(cf.Z)},
			rot = {r3(rx.X), r3(rx.Y), r3(rx.Z), r3(ry.X), r3(ry.Y), r3(ry.Z), r3(rz.X), r3(rz.Y), r3(rz.Z)},
			color = c3(p.Color), material = p.Material.Name, transparency = r3(p.Transparency),
			bone = p:GetAttribute("Bone"), blender = p:GetAttribute("Blender"),
		}
		local l = p:FindFirstChildWhichIsA("PointLight")
		if l then e.light = {color = c3(l.Color), range = l.Range, brightness = l.Brightness} end
		if p:FindFirstChildWhichIsA("Fire") then e.fire = true end
		table.insert(out.parts, e)
	end
end
local L = game:GetService("Lighting")
out.lighting = {clock = L.ClockTime, ambient = c3(L.Ambient), outdoor = c3(L.OutdoorAmbient), fog = c3(L.FogColor), fogStart = L.FogStart, fogEnd = L.FogEnd, brightness = L.Brightness}
return HttpService:JSONEncode(out)
