-- Square: the stage for the test world and for films: a small town square at night, built from parts by this script. Middle at (0, 0, -6), free to fight in up to
-- 40 studs around. Nothing here belongs to the moves; a game brings its own places. Square.build(parent) returns the folder, Square.air() sets sky and light.
local Lighting = game:GetService("Lighting")
local Square = {}
local V3, CF, C = Vector3.new, CFrame.new, Color3.fromRGB
local M = Enum.Material
local R = math.rad
local function A(x: number, y: number, z: number): CFrame
	return CFrame.Angles(R(x), R(y), R(z))
end
local home: Instance
local lampCount = 0
local rng = Random.new(11)
local SKIN = { [M.Slate] = "stone", [M.Cobblestone] = "cobble", [M.Brick] = "brick", [M.CeramicTiles] = "rooftile", [M.Plaster] = "plaster", [M.Wood] = "wood", [M.WoodPlanks] = "planks", [M.Metal] = "iron", [M.Fabric] = "cloth", [M.Grass] = "leaf", [M.Ground] = "earth" }
local function part(cf: CFrame, size: Vector3, color: Color3, mat: Enum.Material, shape: string?, solid: boolean?): BasePart
	local p: any
	if shape == "Wedge" then
		p = Instance.new("WedgePart")
	else
		p = Instance.new("Part")
		if shape then
			p.Shape = (Enum.PartType :: any)[shape]
		end
	end
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, solid ~= false, false, solid ~= false
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	p.Size, p.CFrame, p.Color, p.Material = size, cf, color, mat
	if SKIN[mat] then
		p.MaterialVariant = "MK_" .. SKIN[mat]
	end
	p.CastShadow = mat ~= M.Neon
	p.Parent = home
	return p
end
local function tone(c: Color3, by: number): Color3 -- the same colour, never exactly twice
	local k = 1 + (rng:NextNumber() - 0.5) * by
	return Color3.new(math.clamp(c.R * k, 0, 1), math.clamp(c.G * k, 0, 1), math.clamp(c.B * k, 0, 1))
end
local function light(at: BasePart, color: Color3, bright: number, range: number, shadows: boolean?)
	local l = Instance.new("PointLight")
	l.Color, l.Brightness, l.Range, l.Shadows = color, bright, range, shadows == true
	l.Parent = at
	lampCount += 1
end
local TIMBER, IRON, PALE = C(74, 50, 36), C(44, 46, 54), C(168, 162, 152)
local GLOW = C(255, 164, 84) -- Neon turns paler in Roblox: this one looks like candle light

local function window(f: CFrame, w: number, h: number, lit: boolean, shutter: Color3?, box: boolean?)
	part(f * CF(0, 0, 0.02), V3(w, h, 0.14), if lit then GLOW else C(34, 44, 66), if lit then M.Neon else M.Glass, nil, false)
	for s = -1, 1, 2 do
		part(f * CF(s * (w / 2 + 0.12), 0, -0.1), V3(0.26, h + 0.5, 0.36), TIMBER, M.Wood, nil, false)
		if shutter then
			part(f * CF(s * (w * 0.75 + 0.36), 0, -0.14) * A(0, s * 8, 0), V3(w * 0.5, h + 0.2, 0.14), shutter, M.WoodPlanks, nil, false)
		end
	end
	part(f * CF(0, h / 2 + 0.14, -0.1), V3(w + 0.5, 0.28, 0.4), TIMBER, M.Wood, nil, false)
	part(f * CF(0, -h / 2 - 0.16, -0.24), V3(w + 0.8, 0.26, 0.7), PALE, M.Slate, nil, false)
	part(f * CF(0, 0, -0.1), V3(0.12, h, 0.12), TIMBER, M.Wood, nil, false)
	part(f * CF(0, h * 0.12, -0.1), V3(w, 0.12, 0.12), TIMBER, M.Wood, nil, false)
	if box then
		part(f * CF(0, -h / 2 - 0.05, -0.75), V3(w + 0.3, 0.5, 0.6), TIMBER, M.WoodPlanks, nil, false)
		for i = -2, 2 do
			part(f * CF(i * w / 5, -h / 2 + 0.38 + 0.08 * (i % 2), -0.75), V3(0.62, 0.55, 0.62), tone(C(66, 104, 58), 0.4), M.Grass, "Ball", false)
			part(f * CF(i * w / 5 + 0.1, -h / 2 + 0.66 + 0.1 * (i % 2), -0.9), V3(0.26, 0.26, 0.26), if i % 2 == 0 then C(222, 88, 84) else C(240, 190, 92), M.SmoothPlastic, "Ball", false)
		end
	end
end
local function lantern(f: CFrame, k: number, bright: number) -- hangs from f
	part(f * CF(0, -0.12 * k, 0), V3(0.1, 0.3, 0.1) * k, IRON, M.Metal, nil, false)
	part(f * CF(0, -0.36 * k, 0), V3(1, 0.16, 1) * k, IRON, M.Metal, nil, false)
	part(f * CF(0, -0.24 * k, 0), V3(0.6, 0.16, 0.6) * k, IRON, M.Metal, nil, false)
	local g = part(f * CF(0, -0.92 * k, 0), V3(0.62, 0.92, 0.62) * k, GLOW, M.Neon, nil, false)
	for x = -1, 1, 2 do
		for z = -1, 1, 2 do
			part(f * CF(x * 0.37 * k, -0.92 * k, z * 0.37 * k), V3(0.1, 1, 0.1) * k, IRON, M.Metal, nil, false)
		end
	end
	part(f * CF(0, -1.46 * k, 0), V3(0.9, 0.14, 0.9) * k, IRON, M.Metal, nil, false)
	g.Name = "LampGlass" -- scenes find it by its lamp and may dim it
	light(g, C(255, 176, 92), bright, 34)
end
local function post(at: Vector3, turn: number)
	local f = CF(at) * A(0, turn, 0)
	part(f * CF(0, 0.5, 0), V3(2, 1, 2), PALE, M.Slate)
	part(f * CF(0, 1.3, 0) * A(0, 0, 90), V3(0.7, 1.2, 1.2), IRON, M.Metal, "Cylinder")
	part(f * CF(0, 6.4, 0) * A(0, 0, 90), V3(10.6, 0.42, 0.42), IRON, M.Metal, "Cylinder")
	for _, y in { 2, 6, 10.6 } do
		part(f * CF(0, y, 0) * A(0, 0, 90), V3(0.24, 0.72, 0.72), IRON, M.Metal, "Cylinder", false)
	end
	part(f * CF(0, 11.4, -1) * A(0, 0, 0), V3(0.24, 0.24, 2.6), IRON, M.Metal, nil, false)
	part(f * CF(0, 10.6, -0.8) * A(45, 0, 0), V3(0.18, 0.18, 1.9), IRON, M.Metal, nil, false)
	lantern(f * CF(0, 11.3, -2.1), 1.25, 0.75)
end
-- A timber house. f = middle of its front at the ground, looking to -Z (towards the square).
local function house(f: CFrame, w: number, d: number, floors: number, wall: Color3, roof: Color3, o: any)
	local H = 9.5
	part(f * CF(0, 1, d / 2), V3(w + 0.6, 2, d + 0.6), PALE, M.Slate)
	local first = if o.stone then M.Brick else M.Plaster
	part(f * CF(0, H / 2 + 0.5, d / 2), V3(w, H, d), if o.stone then C(150, 112, 94) else wall, first)
	for n = 1, floors - 1 do -- every floor stands out a little further
		local out = n * 0.7
		part(f * CF(0, H * (n + 0.5) + 0.5, d / 2 - out / 2), V3(w + out * 0.6, H, d + out), tone(wall, 0.05), M.Plaster)
	end
	local top = H * floors + 0.5
	local out = (floors - 1) * 0.7
	for n = 0, floors - 1 do
		local o2 = n * 0.7
		local face = f * CF(0, H * n + 0.5, -o2 - 0.08)
		local W = w + o2 * 0.6
		if n > 0 or not o.stone then
			local posts = math.max(2, math.floor(W / 6))
			for i = 0, posts do
				part(face * CF(-W / 2 + 0.3 + (W - 0.6) * i / posts, H / 2, 0), V3(0.62, H, 0.5), tone(TIMBER, 0.2), M.Wood, nil, false)
			end
			part(face * CF(0, H * 0.36, 0), V3(W, 0.46, 0.42), tone(TIMBER, 0.2), M.Wood, nil, false)
			for s = -1, 1, 2 do -- struts lean to the corners
				part(face * CF(s * (W / 2 - 1.75), H * 0.18, 0) * A(0, 0, s * 38), V3(0.42, H * 0.42, 0.4), tone(TIMBER, 0.2), M.Wood, nil, false)
				part(face * CF(s * (W / 2 - 1.75), H * 0.7, 0) * A(0, 0, s * -28), V3(0.42, H * 0.62, 0.4), tone(TIMBER, 0.2), M.Wood, nil, false)
			end
		end
		part(face * CF(0, 0.05, -0.12), V3(W + 0.4, 0.8, 0.8), tone(TIMBER, 0.2), M.Wood, nil, false)
		if n > 0 then
			for i = 0, math.floor(W / 2.4) do -- ends of the floor beams
				part(face * CF(-W / 2 + 0.6 + i * 2.4, -0.55, 0.05), V3(0.55, 0.5, 0.9), TIMBER, M.Wood, nil, false)
			end
		end
		local count = math.max(1, math.floor(W / 7))
		for i = 1, count do
			local x = (i - (count + 1) / 2) * W / count
			if n > 0 or not o.door or math.abs(x - o.door) > 3 then
				window(face * CF(x, H * 0.58, 0.05), 2.5, 3.5, rng:NextNumber() < (o.lit or 0.6), if n > 0 then o.shutter else nil, n == 1)
			end
		end
		for s = -1, 1, 2 do -- the sides get beams and a window too
			local side = f * CF(s * (W / 2 + 0.05), H * n + 0.5, d / 2)
			if n > 0 then
				for z = -1, 1 do
					part(side * CF(0, H / 2, z * (d / 2 - 0.5)), V3(0.4, H, 0.6), TIMBER, M.Wood, nil, false)
				end
				part(side * CF(0, H * 0.36, 0), V3(0.4, 0.46, d), TIMBER, M.Wood, nil, false)
			end
			window(side * CF(0, H * 0.58, -d * 0.25) * A(0, if s > 0 then -90 else 90, 0), 2.2, 3.2, rng:NextNumber() < 0.5, nil, false)
		end
	end
	if o.door then
		local g = f * CF(o.door, 0, -0.1)
		part(g * CF(0, 0.45, -1.2), V3(5, 0.9, 2.4), PALE, M.Slate)
		part(g * CF(0, 4.4, 0), V3(3.4, 7, 0.4), o.shutter or C(70, 96, 92), M.WoodPlanks, nil, false)
		for s = -1, 1, 2 do
			part(g * CF(s * 1.95, 4.4, -0.1), V3(0.6, 7.2, 0.7), TIMBER, M.Wood, nil, false)
		end
		part(g * CF(0, 8.2, -0.1), V3(4.8, 0.7, 0.9), TIMBER, M.Wood, nil, false)
		part(g * CF(1.1, 4.2, -0.3), V3(0.3, 0.3, 0.3), C(214, 168, 74), M.Metal, "Ball", false)
		lantern(g * CF(-2.9, 8.6, -0.9), 0.8, 0.55)
		part(g * CF(-2.9, 8.7, -0.4), V3(0.14, 0.14, 1.2), IRON, M.Metal, nil, false)
	end
	if o.awning then
		for i = 0, 7 do
			part(f * CF(-w / 2 + (i + 0.5) * w / 8, 8.7, -2) * A(-22, 0, 0), V3(w / 8, 0.16, 4.4), if i % 2 == 0 then o.awning else C(226, 216, 196), M.Fabric, nil, false)
			part(f * CF(-w / 2 + (i + 0.5) * w / 8, 7.45, -4.05), V3(w / 8 * 0.96, 0.9, 0.12), if i % 2 == 0 then o.awning else C(226, 216, 196), M.Fabric, nil, false)
		end
	end
	if o.sign then
		part(f * CF(w / 2 - 1.6, 11.6, -2.2), V3(0.16, 0.16, 4), IRON, M.Metal, nil, false)
		part(f * CF(w / 2 - 1.6, 10, -2.6), V3(0.24, 2.4, 2.4), TIMBER, M.Wood, "Cylinder", false)
		part(f * CF(w / 2 - 1.6, 10, -2.6), V3(0.34, 1.7, 1.7), o.sign, M.SmoothPlastic, "Cylinder", false)
	end
	-- steep roof, ridge from left to right
	local depth, rise = d + out + 3, (d + out + 3) * 0.62
	local mid = f * CF(0, top, d / 2 - out / 2)
	local long, slope = math.sqrt((depth / 2) ^ 2 + rise ^ 2), math.deg(math.atan2(rise, depth / 2))
	local W = w + out * 0.6 + 2.4
	for s = -1, 1, 2 do
		part(mid * CF(0, rise / 2, s * depth / 4) * A(s * slope, 0, 0), V3(W, 0.5, long + 0.6), tone(roof, 0.12), M.CeramicTiles)
		part(mid * CF(0, -0.1, s * (depth / 2 + 0.1)), V3(W, 0.5, 0.5), TIMBER, M.Wood, nil, false)
		for e = -1, 1, 2 do -- boards along the gable
			part(mid * CF(e * W / 2, rise / 2 - 0.2, s * depth / 4) * A(s * slope, 0, 0), V3(0.4, 0.9, long + 0.8), TIMBER, M.Wood, nil, false)
			part(mid * CF(e * (w + out * 0.6) / 2 - e * 0.2, rise * 0.46, s * (depth - 3) / 4) * (if s > 0 then A(0, 180, 0) else CFrame.identity), V3(0.4, rise * 0.92, (depth - 3) / 2), wall, M.Plaster, "Wedge", false)
		end
	end
	part(mid * CF(0, rise + 0.25, 0), V3(W, 0.6, 0.9), tone(roof, 0.1), M.CeramicTiles, nil, false)
	local cx = o.chimney or w * 0.28
	part(mid * CF(cx, rise * 0.8, depth * 0.16), V3(2.4, rise * 1.1, 2.4), C(134, 92, 78), M.Brick)
	part(mid * CF(cx, rise * 1.37, depth * 0.16), V3(3, 0.6, 3), PALE, M.Slate)
	if o.dormer then
		local g = mid * CF(0, rise * 0.42, -depth * 0.36)
		part(g * CF(0, 0, 1.6), V3(5, 5, 5), wall, M.Plaster, nil, false)
		window(g * CF(0, 0, -0.95), 2.2, 2.6, true, nil, false)
		for s = -1, 1, 2 do
			part(g * CF(s * 1.55, 3.35, 1.4) * A(0, 0, -s * 40), V3(4.4, 0.4, 6.4), roof, M.CeramicTiles, nil, false)
		end
	end
end
local function tower(f: CFrame)
	local stone, dark = C(150, 146, 142), C(112, 108, 108)
	part(f * CF(0, 3, 0), V3(19, 6, 19), dark, M.Slate)
	part(f * CF(0, 26, 0), V3(15, 46, 15), stone, M.Slate)
	for _, y in { 6.4, 20, 34, 48 } do
		part(f * CF(0, y, 0), V3(16.4, 1.1, 16.4), dark, M.Slate, nil, false)
	end
	for x = -1, 1, 2 do
		for z = -1, 1, 2 do
			for i = 0, 10 do -- corner stones, long and short in turn
				part(f * CF(x * 7.3, 8 + i * 3.8, z * 7.3), V3(if i % 2 == 0 then 2.6 else 1.8, 1.8, if i % 2 == 0 then 1.8 else 2.6), tone(PALE, 0.12), M.Slate, nil, false)
			end
			part(f * CF(x * 6.6, 60.5, z * 6.6), V3(2, 10, 2), stone, M.Slate, nil, false)
		end
	end
	part(f * CF(0, 4.6, -9.6), V3(5.4, 9.2, 0.6), C(70, 52, 40), M.WoodPlanks, nil, false)
	part(f * CF(0, 9.2, -9.6) * A(0, 90, 0), V3(0.6, 5.4, 5.4), C(70, 52, 40), M.WoodPlanks, "Cylinder", false)
	for i = 0, 8 do
		local a = i * 22.5
		part(f * CF(0, 9.2, -9.7) * A(0, 0, a - 90) * CF(0, 3.3, 0), V3(1.35, 1.1, 0.9), tone(PALE, 0.15), M.Slate, nil, false)
	end
	for i, y in { 15, 28 } do
		window(f * CF(0, y, -7.6), 2.4, 5, i == 1, nil, false)
	end
	-- the clock: ten past ten
	local g = f * CF(0, 41, -7.9)
	part(g * A(0, 90, 0), V3(0.7, 11.4, 11.4), dark, M.Slate, "Cylinder", false)
	part(g * CF(0, 0, -0.25) * A(0, 90, 0), V3(0.7, 10.2, 10.2), C(206, 160, 92), M.Neon, "Cylinder", false)
	for i = 0, 11 do
		part(g * CF(0, 0, -0.68) * A(0, 0, i * 30) * CF(0, 4.3, 0), V3(if i % 3 == 0 then 0.5 else 0.24, if i % 3 == 0 then 1.2 else 0.8, 0.12), C(50, 36, 30), M.SmoothPlastic, nil, false)
	end
	part(g * CF(0, 0, -0.74) * A(0, 0, 54) * CF(0, 1.3, 0), V3(0.5, 3.4, 0.14), C(44, 32, 28), M.Metal, nil, false) -- short hand
	part(g * CF(0, 0, -0.8) * A(0, 0, -60) * CF(0, 1.9, 0), V3(0.34, 4.8, 0.14), C(44, 32, 28), M.Metal, nil, false)
	part(g * CF(0, 0, -0.8) * A(0, 90, 0), V3(0.3, 0.8, 0.8), C(44, 32, 28), M.Metal, "Cylinder", false)
	part(f * CF(0, 49.4, 0), V3(18, 1.4, 18), dark, M.Slate, nil, false)
	part(f * CF(0, 66, 0), V3(17.4, 1.2, 17.4), dark, M.Slate, nil, false)
	part(f * CF(0, 58.4, 0), V3(5, 5, 5), C(196, 148, 62), M.Metal, "Ball", false) -- the bell
	part(f * CF(0, 56.2, 0) * A(0, 0, 90), V3(1.6, 6.2, 6.2), C(196, 148, 62), M.Metal, "Cylinder", false)
	for i = 0, 6 do -- a pointed roof in rings
		local w = 16.4 * (1 - i / 7.4)
		part(f * CF(0, 68 + i * 3, 0), V3(w, 3.1, w), C(84, 96, 122), M.CeramicTiles, nil, false)
	end
	part(f * CF(0, 91, 0), V3(0.3, 7, 0.3), IRON, M.Metal, nil, false)
	part(f * CF(1, 93, 0), V3(2.6, 1.2, 0.14), C(196, 148, 62), M.Metal, nil, false)
end
local function barrel(at: CFrame)
	part(at * CF(0, 1.5, 0) * A(0, 0, 90), V3(3, 2.3, 2.3), C(120, 82, 52), M.WoodPlanks, "Cylinder")
	part(at * CF(0, 1.5, 0) * A(0, 0, 90), V3(1.9, 2.6, 2.6), C(130, 90, 56), M.WoodPlanks, "Cylinder", false)
	for _, y in { 0.45, 2.5 } do
		part(at * CF(0, y, 0) * A(0, 0, 90), V3(0.22, 2.56, 2.56), IRON, M.Metal, "Cylinder", false)
	end
end
local function crate(at: CFrame, s: number)
	part(at * CF(0, s / 2, 0), V3(s, s, s) * 0.96, C(138, 102, 66), M.WoodPlanks)
	for x = -1, 1, 2 do
		for z = -1, 1, 2 do
			part(at * CF(x * s * 0.46, s / 2, z * s * 0.46), V3(0.12, 1, 0.12) * s, C(104, 74, 48), M.Wood, nil, false)
		end
		for y = 0, 1 do
			part(at * CF(0, s * (0.06 + 0.88 * y), x * s * 0.47), V3(1, 0.12, 0.1) * s, C(104, 74, 48), M.Wood, nil, false)
			part(at * CF(x * s * 0.47, s * (0.06 + 0.88 * y), 0), V3(0.1, 0.12, 1) * s, C(104, 74, 48), M.Wood, nil, false)
		end
	end
end
local function bench(f: CFrame)
	for s = -1, 1, 2 do
		part(f * CF(s * 2.4, 0.8, 0), V3(0.3, 1.6, 1.7), IRON, M.Metal)
		part(f * CF(s * 2.4, 2.3, 0.8) * A(10, 0, 0), V3(0.24, 2, 0.24), IRON, M.Metal, nil, false)
	end
	for i = -1, 1 do
		part(f * CF(0, 1.66, i * 0.55), V3(6, 0.2, 0.46), C(126, 88, 58), M.Wood, nil, i == 0)
	end
	for i = 0, 1 do
		part(f * CF(0, 2.35 + i * 0.7, 0.72 + i * 0.12) * A(10, 0, 0), V3(6, 0.5, 0.18), C(126, 88, 58), M.Wood, nil, false)
	end
end
local function tub(at: Vector3, k: number) -- a shrub in a tub
	part(CF(at + V3(0, 0.9, 0)), V3(2.4, 1.8, 2.4), C(150, 118, 92), M.WoodPlanks)
	part(CF(at + V3(0, 1.7, 0)), V3(2.7, 0.3, 2.7), TIMBER, M.Wood, nil, false)
	for i = 0, 6 do
		local a = i * 2.4
		part(CF(at + V3(math.cos(a) * 0.7, 2.6 + 0.55 * i * k * 0.6, math.sin(a) * 0.7)), V3(2.3, 2, 2.3) * (1 - i * 0.07), tone(C(58, 92, 54), 0.35), M.Grass, "Ball", false)
	end
end

function Square.build(parent: Instance): Instance
	local f = Instance.new("Folder")
	f.Name = "Square"
	home, lampCount = f, 0
	part(CF(0, -4, 0), V3(420, 8, 420), C(150, 146, 152), M.Cobblestone).Name = "Floor"
	-- pavement around the square, with a kerb
	for i, s in { { 0, -57, 150, 26 }, { 0, 74, 150, 26 }, { -62, 8, 26, 106 }, { 62, 8, 26, 106 } } do
		part(CF(s[1], 0.25, s[2]), V3(s[3], 0.5, s[4]), PALE, M.Slate)
		local along = i <= 2
		local edge = if i == 1 then CF(0, 0.3, s[2] + 13.2) elseif i == 2 then CF(0, 0.3, s[2] - 13.2) elseif i == 3 then CF(s[1] + 13.2, 0.3, s[2]) else CF(s[1] - 13.2, 0.3, s[2])
		for k = -8, 8 do
			if (along and math.abs(k) <= 6) or (not along and math.abs(k) <= 6) then
				part(edge * (if along then CF(k * 7.6, 0, 0) else CF(0, 0, k * 7.9)), if along then V3(7.4, 0.62, 0.9) else V3(0.9, 0.62, 7.7), tone(PALE, 0.16), M.Slate, nil, false)
			end
		end
	end
	local cream, rose, sage, blue, ochre = C(226, 210, 178), C(206, 164, 146), C(170, 182, 158), C(158, 172, 190), C(214, 178, 120)
	local red, slate, brown = C(150, 78, 64), C(88, 98, 122), C(126, 88, 72)
	-- north side with the tower in the middle
	tower(CF(0, 0.5, -80) * A(0, 180, 0))
	house(CF(-25, 0.5, -70) * A(0, 180, 0), 24, 18, 2, cream, red, { door = 6, awning = C(184, 62, 56), sign = C(232, 190, 90), shutter = C(72, 104, 98), stone = true, dormer = true })
	house(CF(-52, 0.5, -70) * A(0, 180, 0), 22, 18, 3, sage, slate, { door = -5, shutter = C(150, 78, 64), chimney = -6 })
	house(CF(25, 0.5, -70) * A(0, 180, 0), 24, 18, 3, rose, slate, { door = -6, shutter = C(66, 92, 118), sign = C(120, 190, 210), stone = true })
	house(CF(52, 0.5, -70) * A(0, 180, 0), 22, 18, 2, ochre, brown, { door = 5, awning = C(60, 112, 120), shutter = C(96, 66, 52), dormer = true, chimney = -6 })
	-- west and east
	local w1 = { { blue, red, 2, C(104, 66, 58) }, { cream, slate, 3, C(66, 96, 120) }, { ochre, brown, 2, C(78, 102, 72) }, { rose, slate, 2, C(80, 92, 116) } }
	local e1 = { { ochre, slate, 3, C(66, 100, 92) }, { sage, red, 2, C(120, 74, 60) }, { cream, brown, 3, C(70, 88, 122) }, { blue, red, 2, C(104, 66, 58) } }
	for i = 1, 4 do
		local z = -38 + (i - 1) * 25
		house(CF(-76, 0.5, z) * A(0, -90, 0), 23, 16, w1[i][3], w1[i][1], w1[i][2], { door = if i % 2 == 0 then 5 else -5, shutter = w1[i][4], stone = i == 2, dormer = i == 3, awning = if i == 1 then C(196, 142, 60) else nil })
		house(CF(76, 0.5, z) * A(0, 90, 0), 23, 16, e1[i][3], e1[i][1], e1[i][2], { door = if i % 2 == 0 then -5 else 5, shutter = e1[i][4], stone = i == 3, dormer = i == 2, sign = if i == 2 then C(206, 96, 90) else nil })
	end
	-- south, behind the camera
	house(CF(-34, 0.5, 74), 26, 18, 2, rose, slate, { door = 5, shutter = C(72, 104, 98) })
	house(CF(0, 0.5, 74), 26, 18, 3, cream, red, { door = -5, shutter = C(66, 92, 118) })
	house(CF(34, 0.5, 74), 26, 18, 2, sage, brown, { door = 5, shutter = C(150, 78, 64) })
	-- the rest of the town: plain houses further back, only their roofs and lights are seen
	for i = 0, 43 do
		local a = i * 8.2 + 4 * rng:NextNumber()
		local far = 122 + 36 * rng:NextNumber()
		local at = CF(math.cos(R(a)) * far * 1.05, 0, math.sin(R(a)) * far) * A(0, -a + 90 + 30 * (rng:NextNumber() - 0.5), 0)
		local w, h, d = 18 + 10 * rng:NextNumber(), 16 + 20 * rng:NextNumber(), 16
		part(at * CF(0, h / 2, 0), V3(w, h, d), tone(cream, 0.5), M.Plaster, nil, false)
		for s = -1, 1, 2 do
			part(at * CF(0, h + 4.4, s * d * 0.27) * A(s * 46, 0, 0), V3(w + 2, 0.6, 13), tone(if i % 3 == 0 then red else slate, 0.3), M.CeramicTiles, nil, false)
		end
		part(at * CF(w * 0.3, h + 8, 2), V3(2.2, 9, 2.2), C(110, 80, 70), M.Brick, nil, false)
		for x = -1, 1 do
			for y = 0, 1 do
				if rng:NextNumber() < 0.5 then
					for s = -1, 1, 2 do
						part(at * CF(x * w * 0.3, h * (0.42 + 0.38 * y), s * (d / 2 + 0.05)), V3(2.1, 3, 0.2), GLOW, M.Neon, nil, false)
					end
				end
			end
		end
	end
	-- lamps, at the kerb
	for _, l in { { -20, -46.5, 180 }, { 20, -46.5, 180 }, { -51, -30, 270 }, { 51, -30, 90 }, { -51, 8, 270 }, { 51, 8, 90 }, { -51, 44, 270 }, { 51, 44, 90 } } do
		post(V3(l[1], 0.4, l[2]), l[3])
	end
	-- small things
	barrel(CF(-37, 0.5, -52)); barrel(CF(-34.4, 0.5, -53.6)); barrel(CF(60, 0.5, 20)); barrel(CF(-60, 0.5, -20))
	crate(CF(-40.6, 0.5, -53) * A(0, 12, 0), 3); crate(CF(-40.2, 3.5, -53) * A(0, -14, 0), 2.2); crate(CF(37, 0.5, -53) * A(0, -20, 0), 2.8); crate(CF(61, 0.5, 23.6) * A(0, 30, 0), 2.6); crate(CF(-61, 0.5, 31) * A(0, 8, 0), 3)
	bench(CF(-34, 0.5, -47.6) * A(0, 0, 0)); bench(CF(35, 0.5, -47.6)); bench(CF(-54, 0.5, -12) * A(0, -90, 0)); bench(CF(54, 0.5, 26) * A(0, 90, 0)); bench(CF(54, 0.5, -10) * A(0, 90, 0))
	for _, t in { { -12.5, -66 }, { 12.5, -66 }, { -57, -45 }, { 57, -45 }, { -70, 24 }, { 70, -1 } } do
		tub(V3(t[1], 0.5, t[2]), 0.8)
	end
	f.Parent = parent
	return f
end
function Square.air(hour: string?)
	local night = hour ~= "day"
	-- the moon stands behind the player, high on the left: it lights the fronts of the houses and the back of the own figure
	Lighting.ClockTime, Lighting.GeographicLatitude = if night then 22.5 else 15.5, if night then 80 else 24
	Lighting.Brightness, Lighting.ExposureCompensation = 2.6, if night then 0.45 else 0.1
	Lighting.Ambient, Lighting.OutdoorAmbient = if night then C(104, 112, 150) else C(70, 70, 78), if night then C(120, 132, 184) else C(126, 130, 140)
	Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale, Lighting.ShadowSoftness = 1, 1, 0.25
	local function effect(class: string): any
		local e = Lighting:FindFirstChild("Square" .. class) or Instance.new(class)
		e.Name = "Square" .. class
		e.Parent = Lighting
		return e
	end
	local a = effect("Atmosphere")
	a.Density, a.Offset, a.Color, a.Decay, a.Glare, a.Haze = 0.32, 0.1, if night then C(84, 96, 140) else C(196, 212, 230), if night then C(40, 44, 72) else C(150, 160, 180), 0, 1.4
	local b = effect("BloomEffect")
	b.Intensity, b.Size, b.Threshold = 0.5, 30, 1.1
	local c = effect("ColorCorrectionEffect")
	c.Contrast, c.Saturation, c.TintColor = 0.08, 0.08, if night then C(244, 246, 255) else C(255, 250, 242)
	local s = effect("SunRaysEffect")
	s.Intensity, s.Spread = 0.05, 0.6
end
return Square
