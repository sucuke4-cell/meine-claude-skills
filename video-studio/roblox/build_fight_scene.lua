-- Builds the night arena + two R6 block fighters for FightDirector.lua (run in Roblox Studio, Edit datamodel).
-- Final values after the 2026-12-18 stills review (brighter key/rim lights, no default moon, no blown-out faces).
local C = Vector3.new(0, 0, -100)
local old = workspace:FindFirstChild("FightScene"); if old then old:Destroy() end
local root = Instance.new("Folder"); root.Name = "FightScene"

local function P(parent, name, size, cf, color, mat, shape)
	local p = Instance.new("Part")
	p.Name = name; p.Anchored = true; p.CanCollide = false; p.CastShadow = true
	p.Size = size; p.CFrame = cf; p.Color = color; p.Material = mat or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then p.Shape = shape end
	p.Parent = parent
	return p
end

-- ARENA (floor top = y 1.05)
local arena = Instance.new("Model"); arena.Name = "Arena"; arena.Parent = root
P(arena, "Floor", Vector3.new(1, 76, 76), CFrame.new(C + Vector3.new(0, 0.5, 0)) * CFrame.Angles(0, 0, math.rad(90)), Color3.fromRGB(58, 60, 68), Enum.Material.Slate, Enum.PartType.Cylinder)
P(arena, "InnerRing", Vector3.new(0.06, 34, 34), CFrame.new(C + Vector3.new(0, 1.0, 0)) * CFrame.Angles(0, 0, math.rad(90)), Color3.fromRGB(120, 25, 30), Enum.Material.Slate, Enum.PartType.Cylinder)
P(arena, "InnerFloor", Vector3.new(0.08, 32, 32), CFrame.new(C + Vector3.new(0, 1.01, 0)) * CFrame.Angles(0, 0, math.rad(90)), Color3.fromRGB(70, 72, 80), Enum.Material.Slate, Enum.PartType.Cylinder)
for i = 0, 9 do
	local a = i / 10 * math.pi * 2
	local pos = C + Vector3.new(math.cos(a) * 31, 0, math.sin(a) * 31)
	P(arena, "Pillar", Vector3.new(3, 16, 3), CFrame.new(pos + Vector3.new(0, 9, 0)), Color3.fromRGB(80, 78, 84), Enum.Material.Cobblestone)
	P(arena, "PillarTop", Vector3.new(3.8, 1, 3.8), CFrame.new(pos + Vector3.new(0, 17.5, 0)), Color3.fromRGB(60, 58, 64), Enum.Material.Slate)
	local bowl = P(arena, "Torch", Vector3.new(2, 0.8, 2), CFrame.new(pos + Vector3.new(0, 18.4, 0)), Color3.fromRGB(40, 30, 25), Enum.Material.Metal)
	local f = Instance.new("Fire"); f.Size = 6; f.Heat = 12; f.Color = Color3.fromRGB(255, 120, 40); f.SecondaryColor = Color3.fromRGB(255, 60, 20); f.Parent = bowl
	local l = Instance.new("PointLight"); l.Range = 28; l.Brightness = 2.2; l.Color = Color3.fromRGB(255, 140, 70); l.Shadows = true; l.Parent = bowl
end
for i = 0, 39 do
	local a = (i + 0.5) / 40 * math.pi * 2
	local pos = C + Vector3.new(math.cos(a) * 37.5, 1.75, math.sin(a) * 37.5)
	P(arena, "Wall", Vector3.new(6.2, 2.5, 1.2), CFrame.lookAt(pos, Vector3.new(C.X, 1.75, C.Z)), Color3.fromRGB(70, 68, 74), Enum.Material.Brick)
end
local moon = P(arena, "Moon", Vector3.new(38, 38, 38), CFrame.new(C + Vector3.new(-150, 75, -330)), Color3.fromRGB(255, 95, 80), Enum.Material.Neon, Enum.PartType.Ball)
moon.CastShadow = false
local rng = Random.new(7)
for i = 1, 26 do
	local a = rng:NextNumber(0, math.pi * 2); local r = rng:NextNumber(17, 34)
	local s = rng:NextNumber(0.4, 1.4)
	P(arena, "Rubble", Vector3.new(s, s * 0.6, s * 0.9), CFrame.new(C + Vector3.new(math.cos(a) * r, 1 + s * 0.3, math.sin(a) * r)) * CFrame.Angles(rng:NextNumber(-0.4, 0.4), rng:NextNumber(0, 6), 0), Color3.fromRGB(75, 72, 78), Enum.Material.Slate)
end
local function lightPart(name, pos, color, bright, range)
	local p = Instance.new("Part"); p.Name = name; p.Anchored = true; p.CanCollide = false; p.Transparency = 1; p.Size = Vector3.one; p.CastShadow = false
	p.Position = pos; p.Parent = arena
	local l = Instance.new("PointLight"); l.Color = color; l.Brightness = bright; l.Range = range; l.Shadows = true; l.Parent = p
end
lightPart("KeyLight", C + Vector3.new(-6, 16, 10), Color3.fromRGB(255, 205, 160), 2.2, 45)
lightPart("RimLight", C + Vector3.new(8, 12, -14), Color3.fromRGB(110, 150, 255), 2.8, 40)
lightPart("FillLight", C + Vector3.new(0, 5, 14), Color3.fromRGB(200, 200, 230), 0.7, 30)

-- FIGHTERS: R6 blocks in rest pose; extra parts carry attribute Bone = body part they follow
local function fighter(name, x, ry, c)
	local m = Instance.new("Model"); m.Name = name
	local base = CFrame.new(C + Vector3.new(x, 3, 0)) * CFrame.Angles(0, ry, 0)
	P(m, "Torso", Vector3.new(2, 2, 1), base, c.top)
	P(m, "Head", Vector3.new(1.2, 1.2, 1.2), base * CFrame.new(0, 1.6, 0), c.skin)
	P(m, "RArm", Vector3.new(1, 2, 1), base * CFrame.new(1.5, 0, 0), c.sleeve)
	P(m, "LArm", Vector3.new(1, 2, 1), base * CFrame.new(-1.5, 0, 0), c.sleeve)
	P(m, "RLeg", Vector3.new(1, 2, 1), base * CFrame.new(0.5, -2, 0), c.pants)
	P(m, "LLeg", Vector3.new(1, 2, 1), base * CFrame.new(-0.5, -2, 0), c.pants)
	local function acc(bone, nm, size, off, col, mat)
		local p = P(m, nm, size, base * off, col, mat); p:SetAttribute("Bone", bone); p.CastShadow = false; return p
	end
	acc("RArm", "RHand", Vector3.new(1.04, 0.34, 1.04), CFrame.new(1.5, -0.85, 0), c.hand)
	acc("LArm", "LHand", Vector3.new(1.04, 0.34, 1.04), CFrame.new(-1.5, -0.85, 0), c.hand)
	acc("RLeg", "RShoe", Vector3.new(1.06, 0.4, 1.12), CFrame.new(0.5, -2.82, -0.04), c.shoe)
	acc("LLeg", "LShoe", Vector3.new(1.06, 0.4, 1.12), CFrame.new(-0.5, -2.82, -0.04), c.shoe)
	acc("Head", "EyeR", Vector3.new(0.26, 0.12, 0.05), CFrame.new(0.27, 1.68, -0.61), c.eye, Enum.Material.Neon)
	acc("Head", "EyeL", Vector3.new(0.26, 0.12, 0.05), CFrame.new(-0.27, 1.68, -0.61), c.eye, Enum.Material.Neon)
	c.extra(acc)
	m.Parent = root
end

fighter("Hero", -5, -math.pi / 2, {
	top = Color3.fromRGB(32, 34, 40), sleeve = Color3.fromRGB(32, 34, 40), pants = Color3.fromRGB(45, 48, 60),
	skin = Color3.fromRGB(176, 122, 90), hand = Color3.fromRGB(176, 122, 90), shoe = Color3.fromRGB(230, 230, 235),
	eye = Color3.fromRGB(80, 190, 255),
	extra = function(acc)
		acc("Head", "HoodTop", Vector3.new(1.45, 0.3, 1.45), CFrame.new(0, 2.32, 0.05), Color3.fromRGB(26, 28, 34))
		acc("Head", "HoodBack", Vector3.new(1.45, 1.35, 0.3), CFrame.new(0, 1.62, 0.72), Color3.fromRGB(26, 28, 34))
		acc("Head", "HoodR", Vector3.new(0.18, 1.2, 1.3), CFrame.new(0.68, 1.65, 0.05), Color3.fromRGB(26, 28, 34))
		acc("Head", "HoodL", Vector3.new(0.18, 1.2, 1.3), CFrame.new(-0.68, 1.65, 0.05), Color3.fromRGB(26, 28, 34))
		acc("Torso", "Scarf", Vector3.new(2.1, 0.4, 1.15), CFrame.new(0, 0.85, 0), Color3.fromRGB(40, 130, 255), Enum.Material.Neon)
		acc("Torso", "ScarfTail", Vector3.new(0.45, 1.3, 0.15), CFrame.new(0.5, 0.2, 0.6) * CFrame.Angles(0.25, 0, 0.1), Color3.fromRGB(40, 130, 255), Enum.Material.Neon)
		acc("Torso", "Pocket", Vector3.new(1.3, 0.55, 0.1), CFrame.new(0, -0.55, -0.52), Color3.fromRGB(26, 28, 34))
		acc("Torso", "Stripe", Vector3.new(0.12, 1.5, 0.08), CFrame.new(0, 0.05, -0.53), Color3.fromRGB(70, 150, 255), Enum.Material.Neon)
	end,
})
fighter("Rival", 5, math.pi / 2, {
	top = Color3.fromRGB(150, 28, 32), sleeve = Color3.fromRGB(150, 28, 32), pants = Color3.fromRGB(28, 26, 30),
	skin = Color3.fromRGB(205, 158, 128), hand = Color3.fromRGB(25, 22, 24), shoe = Color3.fromRGB(40, 36, 38),
	eye = Color3.fromRGB(255, 60, 50),
	extra = function(acc)
		acc("Torso", "Belt", Vector3.new(2.06, 0.32, 1.06), CFrame.new(0, -0.82, 0), Color3.fromRGB(20, 18, 20))
		acc("Torso", "PadR", Vector3.new(1.3, 0.45, 1.3), CFrame.new(1.45, 1.05, 0), Color3.fromRGB(90, 20, 24), Enum.Material.Metal)
		acc("Torso", "PadL", Vector3.new(1.3, 0.45, 1.3), CFrame.new(-1.45, 1.05, 0), Color3.fromRGB(90, 20, 24), Enum.Material.Metal)
		acc("Torso", "Collar", Vector3.new(2.1, 0.3, 1.12), CFrame.new(0, 0.9, 0), Color3.fromRGB(20, 18, 20))
		acc("Head", "Band", Vector3.new(1.26, 0.22, 1.26), CFrame.new(0, 1.95, 0), Color3.fromRGB(240, 240, 240))
		acc("Head", "BandTail1", Vector3.new(0.2, 0.8, 0.08), CFrame.new(0.15, 1.6, 0.68) * CFrame.Angles(0.5, 0, 0.2), Color3.fromRGB(240, 240, 240))
		acc("Head", "BandTail2", Vector3.new(0.2, 0.7, 0.08), CFrame.new(-0.15, 1.6, 0.7) * CFrame.Angles(0.6, 0, -0.25), Color3.fromRGB(240, 240, 240))
		acc("Head", "Hair", Vector3.new(1.3, 0.35, 1.3), CFrame.new(0, 2.25, 0.02), Color3.fromRGB(20, 18, 22))
		acc("Head", "HairSpike1", Vector3.new(0.4, 0.6, 0.4), CFrame.new(0.3, 2.5, 0.1) * CFrame.Angles(0, 0, -0.4), Color3.fromRGB(20, 18, 22))
		acc("Head", "HairSpike2", Vector3.new(0.4, 0.7, 0.4), CFrame.new(-0.2, 2.55, 0.2) * CFrame.Angles(0.2, 0, 0.3), Color3.fromRGB(20, 18, 22))
		acc("Torso", "Scar", Vector3.new(0.9, 0.12, 0.06), CFrame.new(0.25, 0.3, -0.52) * CFrame.Angles(0, 0, 0.6), Color3.fromRGB(110, 20, 24))
	end,
})
local fx = Instance.new("Folder"); fx.Name = "FX"; fx.Parent = root
root.Parent = workspace

-- LIGHTING: night, blue haze, red moon; default Bloom/SunRays/DoF off (they blew faces out)
local L = game:GetService("Lighting")
L.ClockTime = 0; L.Brightness = 1.5; L.ExposureCompensation = 0.15
L.Ambient = Color3.fromRGB(95, 100, 135); L.OutdoorAmbient = Color3.fromRGB(100, 105, 145)
L.FogColor = Color3.fromRGB(20, 22, 40); L.FogStart = 60; L.FogEnd = 260
for _, n in {"Bloom", "SunRays", "DepthOfField"} do local e = L:FindFirstChild(n); if e then e.Enabled = false end end
local sky = L:FindFirstChildOfClass("Sky"); if sky then sky.CelestialBodiesShown = false end
local atm = L:FindFirstChildOfClass("Atmosphere")
if atm then atm.Density = 0.3; atm.Haze = 0.6; atm.Color = Color3.fromRGB(60, 70, 110) end
for _, n in {"FightBloom", "FightCC", "FightImpactCC"} do local e = L:FindFirstChild(n); if e then e:Destroy() end end
local bloom = Instance.new("BloomEffect"); bloom.Name = "FightBloom"; bloom.Intensity = 0.35; bloom.Size = 20; bloom.Threshold = 2.2; bloom.Parent = L
local cc = Instance.new("ColorCorrectionEffect"); cc.Name = "FightCC"; cc.Contrast = 0.12; cc.Saturation = 0.1; cc.Parent = L
local icc = Instance.new("ColorCorrectionEffect"); icc.Name = "FightImpactCC"; icc.Enabled = false; icc.Saturation = -1; icc.Contrast = 1.2; icc.TintColor = Color3.fromRGB(255, 50, 50); icc.Parent = L
return "FightScene built"
