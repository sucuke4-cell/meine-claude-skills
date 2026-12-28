--[[
look_lab.luau  (Studio Edit datamodel; Studio MCP execute_luau, or the command bar)

Builds the Look Lab: one standard test scene for judging presets side by side. Run it in a
NEW Baseplate place, never in a game. It contains buildings (plaster, brick, glass), an open
room with a ceiling lamp, terrain grass and water, trees, three figures with different skin
tones, chrome/gold/plastic/glass/neon/fabric spheres, a street lamp tagged NightLight, a
neon sign, a 24-patch color chart, and pillars running into the distance to show fog.
It changes no lighting. Rerunning rebuilds it. Returns the five saved cameras as JSON
(also stored as attributes on the LookLab model) for screen_capture.
]]

local HttpService = game:GetService("HttpService")

local function finish(result)
	local text = HttpService:JSONEncode(result)
	print(text) -- the command bar shows printed output, not return values
	return text
end

if game.PlaceId ~= 0 then
	return finish({ built = false, reason = "This place is published (PlaceId " .. game.PlaceId .. "). The Look Lab clears terrain and adds a test scene, so build it in a new Baseplate place, never in a game." })
end

local old = workspace:FindFirstChild("LookLab")
if old then
	old:Destroy()
end
local lab = Instance.new("Model")
lab.Name = "LookLab"

local function rgb(r, g, b)
	return Color3.fromRGB(r, g, b)
end

local function folder(name)
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = lab
	return f
end

local function block(parent, name, size, cf, color, material)
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.Parent = parent
	return p
end

local function ball(parent, name, diameter, position, color, material)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball -- set the shape before the size
	p.Name = name
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = Vector3.new(diameter, diameter, diameter)
	p.Position = position
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.Parent = parent
	return p
end

local function post(parent, name, diameter, height, base, color, material)
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder -- a cylinder's axis is X, so turn it upright
	p.Name = name
	p.Anchored = true
	p.Size = Vector3.new(height, diameter, diameter)
	p.CFrame = CFrame.new(base + Vector3.new(0, height / 2, 0)) * CFrame.Angles(0, 0, math.rad(90))
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.Parent = parent
	return p
end

-- Ground: a concrete slab on the right, terrain grass and a pond on the left.
local ground = folder("Ground")
block(ground, "Floor", Vector3.new(110, 1, 160), CFrame.new(25, 0, 0), rgb(150, 150, 150), Enum.Material.Concrete)
local terrain = workspace.Terrain
terrain:FillBlock(CFrame.new(-55, 6, 0), Vector3.new(52, 16, 164), Enum.Material.Air)
terrain:FillBlock(CFrame.new(-55, -0.5, 0), Vector3.new(50, 2, 160), Enum.Material.Grass)
terrain:FillBlock(CFrame.new(-55, -0.5, -45), Vector3.new(26, 2, 26), Enum.Material.Water)

-- Buildings along the back.
local buildings = folder("Buildings")
block(buildings, "PlasterTower", Vector3.new(20, 50, 20), CFrame.new(40, 25.5, -50), rgb(232, 226, 214), Enum.Material.Plaster)
for row = 0, 3 do
	for col = 0, 1 do
		block(buildings, "Window", Vector3.new(4, 5, 0.3), CFrame.new(36 + col * 8, 10 + row * 10, -39.9), rgb(40, 50, 60), Enum.Material.Glass)
	end
end
block(buildings, "BrickHouse", Vector3.new(24, 14, 18), CFrame.new(8, 7.5, -45), rgb(150, 72, 56), Enum.Material.Brick)
block(buildings, "BrickHouseRoof", Vector3.new(26, 1.5, 20), CFrame.new(8, 15.25, -45), rgb(70, 70, 78), Enum.Material.Slate)
block(buildings, "Door", Vector3.new(4, 7, 0.3), CFrame.new(2, 4, -35.9), rgb(90, 60, 40), Enum.Material.Wood)
local glassTower = block(buildings, "GlassTower", Vector3.new(14, 36, 14), CFrame.new(-16, 18.5, -50), rgb(60, 80, 100), Enum.Material.Glass)
glassTower.Transparency = 0.25
glassTower.Reflectance = 0.1

local sign = block(buildings, "NeonSign", Vector3.new(10, 2, 0.4), CFrame.new(12, 11, -35.8), rgb(0, 220, 255), Enum.Material.Neon)
local signLight = Instance.new("SurfaceLight")
signLight.Face = Enum.NormalId.Back -- the +Z face, toward the cameras
signLight.Color = sign.Color
signLight.Range = 16
signLight.Brightness = 2
signLight.Angle = 80
signLight.Shadows = false
signLight.Parent = sign

-- An open room (front side open toward +Z) to judge indoor darkness and a lamp.
local room = folder("Room")
local wall = rgb(214, 200, 178)
block(room, "BackWall", Vector3.new(20, 12, 1), CFrame.new(50, 6.5, 7.5), wall, Enum.Material.Plaster)
block(room, "LeftWall", Vector3.new(1, 12, 16), CFrame.new(40.5, 6.5, 15), wall, Enum.Material.Plaster)
block(room, "RightWall", Vector3.new(1, 12, 16), CFrame.new(59.5, 6.5, 15), wall, Enum.Material.Plaster)
block(room, "Roof", Vector3.new(20, 1, 16), CFrame.new(50, 13, 15), rgb(120, 112, 104), Enum.Material.Concrete)
block(room, "WoodFloor", Vector3.new(18, 0.2, 15), CFrame.new(50, 0.6, 15.5), rgb(150, 105, 70), Enum.Material.WoodPlanks)
block(room, "Table", Vector3.new(6, 2.6, 3), CFrame.new(50, 1.8, 12), rgb(110, 75, 50), Enum.Material.Wood)
local bulb = ball(room, "LampBulb", 1, Vector3.new(50, 11.8, 13), rgb(255, 214, 160), Enum.Material.Neon)
local lamp = Instance.new("PointLight")
lamp.Range = 22
lamp.Brightness = 1.4
lamp.Color = rgb(255, 200, 140)
lamp.Shadows = true
lamp.Parent = bulb

-- Trees and bushes on the grass.
local plants = folder("Plants")
for _, spot in { Vector3.new(-60, 0.5, 25), Vector3.new(-45, 0.5, 42), Vector3.new(-68, 0.5, -12) } do
	post(plants, "Trunk", 1.6, 10, spot, rgb(96, 70, 48), Enum.Material.Wood)
	ball(plants, "Crown", 12, spot + Vector3.new(0, 13, 0), rgb(70, 120, 50), Enum.Material.LeafyGrass)
	ball(plants, "Crown", 8, spot + Vector3.new(3, 10, 2), rgb(84, 134, 58), Enum.Material.LeafyGrass)
end
for _, spot in { Vector3.new(-50, 2, 10), Vector3.new(-38, 2, 22), Vector3.new(-36, 2, -20) } do
	ball(plants, "Bush", 4, spot, rgb(60, 110, 46), Enum.Material.LeafyGrass)
end

-- Three figures: skin tones are the quickest way to spot a grade that goes grey or green.
local people = folder("Figures")
local looks = {
	{ x = -6, skin = rgb(241, 194, 160), shirt = rgb(240, 240, 240) },
	{ x = 0, skin = rgb(198, 134, 66), shirt = rgb(200, 40, 40) },
	{ x = 6, skin = rgb(107, 66, 38), shirt = rgb(40, 90, 200) },
}
for i, f in looks do
	local m = Instance.new("Model")
	m.Name = "Figure" .. i
	local pants = rgb(50, 50, 60)
	block(m, "LeftLeg", Vector3.new(1, 2, 1), CFrame.new(f.x - 0.5, 1.5, 22), pants, Enum.Material.Fabric)
	block(m, "RightLeg", Vector3.new(1, 2, 1), CFrame.new(f.x + 0.5, 1.5, 22), pants, Enum.Material.Fabric)
	block(m, "Torso", Vector3.new(2, 2, 1), CFrame.new(f.x, 3.5, 22), f.shirt, Enum.Material.Fabric)
	block(m, "LeftArm", Vector3.new(1, 2, 1), CFrame.new(f.x - 1.5, 3.5, 22), f.skin)
	block(m, "RightArm", Vector3.new(1, 2, 1), CFrame.new(f.x + 1.5, 3.5, 22), f.skin)
	block(m, "Head", Vector3.new(1.2, 1.2, 1.2), CFrame.new(f.x, 5.1, 22), f.skin)
	m.Parent = people
end

-- Material spheres: reflections, glass, glow.
local spheres = folder("Spheres")
local mats = {
	{ "Chrome", rgb(210, 210, 215), Enum.Material.Metal, 0.6, 0 },
	{ "Gold", rgb(212, 175, 55), Enum.Material.Metal, 0.25, 0 },
	{ "Plastic", rgb(240, 240, 240), Enum.Material.SmoothPlastic, 0, 0 },
	{ "Glass", rgb(200, 230, 255), Enum.Material.Glass, 0, 0.4 },
	{ "Neon", rgb(255, 60, 170), Enum.Material.Neon, 0, 0 },
	{ "Fabric", rgb(40, 40, 45), Enum.Material.Fabric, 0, 0 },
}
for i, m in mats do
	local s = ball(spheres, m[1], 4, Vector3.new(-26 + (i - 1) * 5.5, 2.5, 30), m[2], m[3])
	s.Reflectance = m[4]
	s.Transparency = m[5]
end

-- Street lamp, tagged so the optional day/night script switches it.
local street = folder("StreetLamp")
post(street, "Pole", 0.5, 12, Vector3.new(20, 0.5, 8), rgb(40, 42, 46), Enum.Material.Metal)
local head = ball(street, "LampHead", 1.2, Vector3.new(20, 12.8, 8), rgb(255, 214, 160), Enum.Material.Neon)
local streetLight = Instance.new("PointLight")
streetLight.Range = 30
streetLight.Brightness = 2
streetLight.Color = rgb(255, 200, 140)
streetLight.Shadows = true
streetLight.Parent = head
head:AddTag("NightLight")

-- 24-patch color chart (classic checker values) facing the street camera.
local chart = folder("ColorChart")
block(chart, "Backing", Vector3.new(27.2, 18.4, 0.4), CFrame.new(25, 10, -12), rgb(20, 20, 20), Enum.Material.SmoothPlastic)
local patches = {
	{ 115, 82, 68 }, { 194, 150, 130 }, { 98, 122, 157 }, { 87, 108, 67 }, { 133, 128, 177 }, { 103, 189, 170 },
	{ 214, 126, 44 }, { 80, 91, 166 }, { 193, 90, 99 }, { 94, 60, 108 }, { 157, 188, 64 }, { 224, 163, 46 },
	{ 56, 61, 150 }, { 70, 148, 73 }, { 175, 54, 60 }, { 231, 199, 31 }, { 187, 86, 149 }, { 8, 133, 161 },
	{ 243, 243, 242 }, { 200, 200, 200 }, { 160, 160, 160 }, { 122, 122, 121 }, { 85, 85, 85 }, { 52, 52, 52 },
}
for i, c in patches do
	local row = math.floor((i - 1) / 6)
	local col = (i - 1) % 6
	block(chart, "Patch" .. i, Vector3.new(4, 4, 0.2), CFrame.new(12 + 2 + col * 4.4, 18.6 - 2 - row * 4.4, -11.7), rgb(c[1], c[2], c[3]))
end

-- Pillars receding into the distance: how fast the atmosphere swallows things.
local depth = folder("DistancePillars")
for i, z in { -80, -130, -190, -260, -340, -430, -530, -650 } do
	block(depth, "Pillar" .. i, Vector3.new(4, 30, 4), CFrame.new(-10 + i * 3, 15, z), rgb(235, 235, 235), Enum.Material.Concrete)
end

-- Saved cameras.
local cameras = {
	wide = { pos = Vector3.new(70, 45, 85), look = Vector3.new(5, 6, -15) },
	street = { pos = Vector3.new(12, 5.5, 50), look = Vector3.new(12, 8, -40) },
	interior = { pos = Vector3.new(50, 6, 42), look = Vector3.new(50, 5, 10) },
	closeup = { pos = Vector3.new(-10, 5, 46), look = Vector3.new(-9, 3, 24) },
	horizon = { pos = Vector3.new(0, 6, 70), look = Vector3.new(-10, 25, -400) },
}
local out = {}
for name, c in cameras do
	lab:SetAttribute("Cam_" .. name .. "_Pos", c.pos)
	lab:SetAttribute("Cam_" .. name .. "_LookAt", c.look)
	out[name] = { position = { c.pos.X, c.pos.Y, c.pos.Z }, lookAt = { c.look.X, c.look.Y, c.look.Z } }
end
lab:SetAttribute("Cameras", "wide,street,interior,closeup,horizon")
lab.Parent = workspace

return finish({ built = "LookLab", cameras = out })
