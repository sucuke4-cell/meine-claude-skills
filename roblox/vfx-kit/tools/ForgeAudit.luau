--!strict
-- ForgeAudit: read-only scan of the open Studio place for anything VFX Forge (or other VFX tools) left in it.
-- Run it in the Studio command bar or through the Studio MCP (Edit mode). It changes nothing.
-- It does NOT read plugin internals (plugins are not reachable from place scripts); it lists what the
-- plugin has put into the place: folders, modules, effect templates and their attributes.
local KEYWORDS = { "forge", "vfx", "effect", "aura", "fx" }
local ROOTS = {
	game:GetService("ReplicatedStorage"), game:GetService("ServerStorage"), game:GetService("ServerScriptService"),
	game:GetService("StarterPlayer"), game:GetService("Workspace"), game:GetService("Lighting"),
}

local function matches(text: string): boolean
	local low = string.lower(text)
	for _, k in KEYWORDS do
		if string.find(low, k, 1, true) then
			return true
		end
	end
	return false
end

local lines: { string } = {}
local counts = { emitters = 0, beams = 0, trails = 0, meshes = 0, modules = 0 }
for _, root in ROOTS do
	for _, inst in root:GetDescendants() do
		if inst:IsA("ParticleEmitter") then counts.emitters += 1 end
		if inst:IsA("Beam") then counts.beams += 1 end
		if inst:IsA("Trail") then counts.trails += 1 end
		if inst:IsA("MeshPart") then counts.meshes += 1 end
		local attrs = inst:GetAttributes()
		local attrNames: { string } = {}
		for name: string in attrs do
			table.insert(attrNames, name)
		end
		local hit = matches(inst.Name) or matches(table.concat(attrNames, " "))
		if hit and (inst:IsA("Folder") or inst:IsA("Model") or inst:IsA("LuaSourceContainer") or #attrNames > 0) then
			if inst:IsA("ModuleScript") then counts.modules += 1 end
			table.insert(lines, string.format("%s [%s] attrs={%s}", inst:GetFullName(), inst.ClassName, table.concat(attrNames, ",")))
		end
	end
end
table.sort(lines)
print(string.format("ForgeAudit: %d matches | emitters %d, beams %d, trails %d, meshparts %d, VFX modules %d",
	#lines, counts.emitters, counts.beams, counts.trails, counts.meshes, counts.modules))
for i = 1, math.min(#lines, 300) do
	print(lines[i])
end
if #lines > 300 then
	print(string.format("... %d more", #lines - 300))
end
