-- Doll: dresses any R15 figure in our own clothes: head with a face that shows feelings, hair, jacket, hands with fingers, boots, a scarf that flies.
-- Only on this screen (shapes built in Studio are not copied to other screens), so every client dresses the figures it sees. For test worlds, films, NPCs.
-- Doll.dress(model, "keeper")   Doll.mood(model, "shock", 1)   Doll.hands(model, "fist", "open")
local RunService = game:GetService("RunService")
local Shapes = require(script.Parent.Shapes)
local Skins = require(script.Parent.Skins)
local Num = require(script.Parent.Num)
local Doll = {}
local C, V3, CF, A = Color3.fromRGB, Vector3.new, CFrame.new, CFrame.Angles
local M = Enum.Material
local WHITE = Color3.new(1, 1, 1)
Doll.looks = {
	keeper = { skin = C(236, 190, 154), hair = C(52, 40, 46), style = "a", coat = C(44, 74, 128), trim = C(236, 176, 62), legs = C(58, 58, 76), boots = C(94, 62, 44), eyes = C(52, 110, 150), scarf = C(236, 176, 62), brolly = C(196, 62, 58) },
	red = { skin = C(240, 198, 166), hair = C(120, 72, 44), style = "c", cap = C(70, 62, 66), coat = C(172, 58, 50), trim = C(228, 206, 170), legs = C(66, 60, 64), boots = C(58, 46, 42), eyes = C(86, 62, 44) },
	green = { skin = C(206, 152, 116), hair = C(196, 104, 48), style = "b", coat = C(66, 122, 82), trim = C(232, 214, 160), legs = C(84, 74, 68), boots = C(76, 54, 42), eyes = C(64, 116, 70) },
	ochre = { skin = C(146, 98, 72), hair = C(34, 28, 32), style = "a", coat = C(196, 140, 58), trim = C(92, 62, 48), legs = C(60, 68, 84), boots = C(48, 44, 48), eyes = C(58, 42, 36), scarf = C(92, 128, 158) },
}
-- The classic block figure (look.block): block body, no fingers, no nose, flat face. Clothes: open jacket with piping, shirt, boots, scarf.
(Doll.looks :: any).storm = { block = true, skin = C(240, 200, 170), hair = C(34, 36, 62), streak = C(168, 214, 255), coat = C(226, 226, 236), shirt = C(34, 34, 50), trim = C(58, 92, 190), legs = C(44, 48, 76), boots = C(92, 70, 66), sole = C(224, 222, 228), eyes = C(52, 122, 214), scarf = C(204, 48, 50), brolly = C(196, 52, 54) };
(Doll.looks :: any).rainy = { block = true, skin = C(240, 200, 170), hair = C(46, 34, 36), streak = C(255, 214, 120), coat = C(240, 178, 44), shirt = C(52, 58, 84), trim = C(46, 62, 112), legs = C(52, 62, 96), boots = C(178, 54, 50), sole = C(232, 226, 214), eyes = C(70, 116, 80), scarf = C(66, 108, 190), brolly = C(196, 52, 54) };
(Doll.looks :: any).night = { block = true, skin = C(240, 200, 170), hair = C(222, 224, 238), streak = C(150, 120, 255), coat = C(40, 38, 56), shirt = C(196, 198, 214), trim = C(132, 98, 246), legs = C(30, 30, 42), boots = C(56, 50, 74), sole = C(120, 96, 214), eyes = C(128, 88, 238), scarf = C(112, 76, 220), brolly = C(70, 52, 140) }
type State = any
local all: { [any]: State } = {}

local function piece(d: State, name: string, limb: string, color: Color3, mat: Enum.Material, at: CFrame?, k: number?): any
	local base = d.model:FindFirstChild(limb)
	if not base then
		return nil
	end
	local info: any, p: any = nil, nil
	if string.sub(name, 1, 1) == "@" then
		info = Shapes.load(string.sub(name, 2))
		p = if info.part then info.part:Clone() else Instance.new("Part")
		p.Size = info.size * (k or 1)
	else
		p = Instance.new("Part")
		p.Shape = (Enum.PartType :: any)[name]
	end
	p.Name, p.Color, p.Transparency = name, color, 0
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.Massless, p.CastShadow = false, false, false, false, true, true
	local under, skin = Skins.pick(name, mat, color)
	p.Material, p.MaterialVariant = under, skin
	local w = Instance.new("Weld")
	w.Part0, w.Part1 = base, p
	w.C0 = (at or CFrame.identity) * CF(if info then info.middle * (k or 1) else Vector3.zero)
	p.Parent = d.folder
	w.Parent = p
	return { part = p, weld = w, middle = if info then info.middle * (k or 1) else Vector3.zero }
end

-- How a face looks: brow height, brow tilt (inner end down = +), eye opening, mouth width, mouth opening, teeth, corners up
local MOODS = {
	calm = { 0, 0, 1, 1, 0, 0, 0.1 }, focus = { -0.05, 0.3, 0.78, 0.8, 0, 0, -0.1 }, effort = { -0.07, 0.42, 0.66, 1.15, 0.45, 1, -0.2 }, shout = { -0.05, 0.44, 0.92, 1.05, 1.15, 0.6, 0 },
	shock = { 0.1, -0.22, 1.22, 0.62, 0.95, 0, -0.1 }, pain = { -0.02, -0.3, 0.12, 1.1, 0.8, 1, -0.3 }, shut = { -0.06, 0.24, 0.08, 0.9, 0.2, 1, -0.2 }, smile = { 0.035, -0.12, 0.86, 1.15, 0.3, 1, 0.5 }, tired = { 0.02, -0.18, 0.5, 0.8, 0.25, 0, -0.2 },
	cold = { -0.085, 0.3, 0.52, 0.82, 0, 0, -0.22 }, lofty = { -0.06, 0.34, 0.42, 0.85, 0, 0, 0.12 }, menace = { -0.1, 0.52, 0.66, 0.95, 0, 0, -0.3 }, -- the villain: heavy lids, brows down, mouth shut
}
-- where the flat face sits: height of the eyes, half their distance, size (wide, tall), front of the head
local EX, EY, EW, EH, FRONT = 0.235, -0.02, 0.235, 0.36, -0.615
local LINKS, LONG = 5, 0.42 -- of the scarf (look.tail = more links: a long scarf)

local function ribbons(d: State, l: any)
	for n = 1, 2 do
		local s = { at = CF(if n == 1 then -0.36 else -0.7, 0.62, if n == 1 then 0.6 else 0.66), pts = {}, old = {}, parts = {}, n = n, links = math.max(3, (l.tail or LINKS) - (if l.tail then (n - 1) * 2 else 0)) }
		for i = 1, s.links do
			local last = i == s.links
			s.parts[i] = piece(d, if last then "@h_ribbonend" else "@h_ribbon", "UpperTorso", l.scarf, M.Fabric)
			s.parts[i].part.Size *= V3(1, LONG * (if last then 1.35 else 1.16), 1) -- all links are equally wide: the thin top of each one hides in the one before
		end
		d.strands[n] = s
	end
end
local function block(d: State, l: any)
	local cloth, skin = M.Fabric, M.SmoothPlastic
	piece(d, "@h_head", "Head", l.skin, skin)
	d.hair = piece(d, "@h_hair", "Head", l.hair, skin)
	d.streak = piece(d, "@h_streak", "Head", l.streak or l.hair, skin)
	piece(d, "@h_chest", "UpperTorso", l.coat, cloth)
	piece(d, "@h_shirt", "UpperTorso", l.shirt, cloth)
	d.trims = { piece(d, "@h_trim", "UpperTorso", l.trim, skin), piece(d, "@h_mark", "UpperTorso", l.trim, skin), piece(d, "@h_band", "LowerTorso", l.trim, cloth) }
	piece(d, "@h_hem", "LowerTorso", l.coat, cloth)
	piece(d, "@h_hips", "LowerTorso", l.legs, cloth)
	for s, side in { r = "Right", l = "Left" } do
		piece(d, "@h_uarm", side .. "UpperArm", l.coat, cloth)
		piece(d, "@h_larm", side .. "LowerArm", l.coat, cloth)
		table.insert(d.trims, piece(d, "@h_cuff", side .. "LowerArm", l.trim, cloth))
		piece(d, "@h_hand", side .. "Hand", l.skin, skin)
		piece(d, "@h_uleg", side .. "UpperLeg", l.legs, cloth)
		piece(d, "@h_lleg", side .. "LowerLeg", l.legs, cloth)
		piece(d, "@h_boot", side .. "LowerLeg", l.boots, skin)
		piece(d, "@h_foot", side .. "Foot", l.boots, skin)
		piece(d, "@h_sole", side .. "Foot", l.sole or l.boots, skin)
		d[s .. "white"] = piece(d, "Ball", "Head", C(252, 252, 255), skin)
		d[s .. "iris"] = piece(d, "Ball", "Head", l.eyes, skin)
		d[s .. "dark"] = piece(d, "Ball", "Head", l.eyes:Lerp(C(10, 10, 30), 0.62), skin)
		d[s .. "pupil"] = piece(d, "Ball", "Head", C(14, 12, 24), skin)
		d[s .. "shine"] = piece(d, "Ball", "Head", WHITE, M.Neon)
		d[s .. "spark"] = piece(d, "Ball", "Head", l.eyes:Lerp(WHITE, 0.6), M.Neon)
		d[s .. "lash"] = piece(d, "@h_lash", "Head", C(24, 20, 34), cloth)
		d[s .. "brow"] = piece(d, "@h_brow", "Head", l.hair:Lerp(C(20, 16, 26), 0.4), cloth)
	end
	d.mouth = piece(d, "Ball", "Head", C(96, 34, 40), skin)
	d.teeth = piece(d, "Block", "Head", C(250, 248, 244), skin)
	d.laugh = piece(d, "@d_smile", "Head", C(96, 34, 40), skin)
	d.grin = piece(d, "@d_grin", "Head", C(250, 248, 244), skin)
	if l.scarf then
		piece(d, "@h_scarf", "UpperTorso", l.scarf, cloth)
		ribbons(d, l)
	end
	if l.brolly then
		piece(d, "@d_brolly", "UpperTorso", l.brolly, cloth, CF(-0.1, -0.05, 0.76) * A(0, 0, -0.62), 1)
	end
end
function Doll.dress(model: Model, look: any): State
	Doll.undress(model)
	local l = if type(look) == "table" then look else (Doll.looks :: any)[look or "red"]
	local f = Instance.new("Folder")
	f.Name = "Clothes"
	local d: State = { model = model, folder = f, look = l, mood = table.clone(MOODS.calm), want = MOODS.calm, blink = 1.5, seed = math.random() * 9, strands = {}, hidden = {}, t = 0, hand = { r = "loose", l = "loose" } }
	for _, p in model:GetChildren() do
		if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" then
			d.hidden[p] = p.Transparency;
			(p :: BasePart).Transparency = 1
			for _, x in p:GetChildren() do
				if x:IsA("Decal") then
					x.Transparency = 1
				end
			end
		elseif p:IsA("Accessory") then
			p:Destroy()
		end
	end
	f.Parent = model
	local cloth, leather, skin = M.Fabric, M.Leather, M.SmoothPlastic
	if l.block then
		block(d, l)
		all[model] = d
		Doll.face(d, 0)
		Doll.start()
		return d
	end
	piece(d, "@d_head", "Head", l.skin, skin)
	if l.style == "c" then
		piece(d, "@d_hair_c", "Head", l.cap or l.coat, cloth)
		piece(d, "@d_hair_d", "Head", l.hair, skin)
	else
		piece(d, "@d_hair_" .. l.style, "Head", l.hair, skin)
	end
	piece(d, "@d_chest", "UpperTorso", l.coat, cloth)
	if not l.scarf then
		piece(d, "@d_collar", "UpperTorso", l.coat:Lerp(WHITE, 0.1), cloth)
	end
	piece(d, "@d_hips", "LowerTorso", l.legs, cloth)
	piece(d, "@d_belt", "LowerTorso", l.boots, leather)
	piece(d, "@d_buckle", "LowerTorso", C(226, 178, 84), M.Metal)
	for i = 0, 2 do -- buttons
		local b = piece(d, "Ball", "UpperTorso", C(226, 178, 84), M.Metal, CF(0.12, 0.28 - i * 0.34, -0.55 + 0.012 * i))
		b.part.Size = V3(0.12, 0.12, 0.07)
	end
	for s, side in { r = "Right", l = "Left" } do
		local flip = if s == "l" then -1 else 1
		local inside = CF(-0.17 * flip, 0, 0) -- arms sit close to the body
		piece(d, "@d_uarm" .. (if flip < 0 then "_l" else ""), side .. "UpperArm", l.coat, cloth, inside)
		piece(d, "@d_larm", side .. "LowerArm", l.coat, cloth, inside)
		piece(d, "@d_cuff", side .. "LowerArm", l.trim, cloth, inside)
		-- the left hand is the right one turned round: thumb stays in front, the palm looks to the body
		for _, h in { "hand", "open", "fist" } do
			local p = piece(d, "@d_" .. h .. (if flip < 0 then "_l" else ""), side .. "Hand", l.skin, skin, inside)
			p.part.Transparency = if h == "hand" then 0 else 1
			d[s .. h] = p
		end
		piece(d, "@d_uleg", side .. "UpperLeg", l.legs, cloth)
		piece(d, "@d_lleg", side .. "LowerLeg", l.legs, cloth)
		piece(d, "@d_boot", side .. "LowerLeg", l.boots, leather)
		piece(d, "@d_foot", side .. "Foot", l.boots, leather)
		piece(d, "@d_sole", side .. "Foot", l.boots:Lerp(Color3.new(0, 0, 0), 0.55), skin)
		local x = 0.255 * flip
		d[s .. "white"] = piece(d, "Ball", "Head", C(250, 248, 244), skin, CF(x, 0.05, -0.53))
		d[s .. "iris"] = piece(d, "Ball", "Head", l.eyes, skin, CF(x, 0.05, -0.575))
		d[s .. "pupil"] = piece(d, "Ball", "Head", C(18, 14, 20), skin, CF(x, 0.05, -0.6))
		d[s .. "shine"] = piece(d, "Ball", "Head", WHITE, M.Neon, CF(x, 0.1, -0.61))
		d[s .. "brow"] = piece(d, "@d_brow", "Head", l.hair:Lerp(Color3.new(0, 0, 0), 0.25), skin, CF(x, 0.3, -0.58))
	end
	d.mouth = piece(d, "Ball", "Head", C(92, 30, 34), skin)
	d.teeth = piece(d, "Block", "Head", C(246, 242, 234), skin)
	d.laugh = piece(d, "@d_smile", "Head", C(92, 30, 34), skin) -- shown while the corners are up
	d.grin = piece(d, "@d_grin", "Head", C(246, 242, 234), skin)
	if l.scarf then
		piece(d, "@d_scarf", "UpperTorso", l.scarf, cloth, CF(0, 0.74, 0.02), 1)
		for n = 1, 2 do
			local s = { at = CF(if n == 1 then 0.16 else 0.42, 0.72, 0.56), pts = {}, old = {}, parts = {}, n = n, links = math.max(3, (l.tail or LINKS) - (if l.tail then (n - 1) * 2 else 0)) }
			for i = 1, s.links do
				s.parts[i] = piece(d, "@d_scarfend", "UpperTorso", if i == s.links then l.scarf:Lerp(WHITE, 0.45) elseif i % 2 == 0 then l.scarf:Lerp(WHITE, 0.14) else l.scarf, cloth, nil, 0.92)
				s.parts[i].part.Size *= V3(1, LONG * 1.14, 1)
			end
			d.strands[n] = s
		end
	end
	if l.brolly then
		piece(d, "@d_brolly", "UpperTorso", l.brolly, cloth, CF(-0.1, -0.05, 0.72) * A(0, 0, -0.62), 1)
	end
	all[model] = d
	Doll.face(d, 0)
	Doll.start()
	return d
end
function Doll.undress(model: any)
	local d = all[model]
	if d then
		all[model] = nil
		for p, tr in d.hidden do
			p.Transparency = tr
		end
		d.folder:Destroy()
	end
end
function Doll.get(model: any): State?
	return all[model]
end
function Doll.mood(model: any, name: string, k: number?)
	local d = all[model]
	if d then
		d.want, d.asked = (MOODS :: any)[name] or MOODS.calm, d.t
		d.fast = k or 1
	end
end
function Doll.hands(model: any, r: string, l: string)
	local d = all[model]
	if d then
		for s, want in { r = r, l = l } do
			want = if want == "loose" then "hand" else want
			if d.hand[s] ~= want and not d.look.block then
				d.hand[s] = want
				for _, h in { "hand", "open", "fist" } do
					d[s .. h].part.Transparency = if h == want then 0 else 1
				end
			end
		end
	end
end
function Doll.wind(model: any, v: Vector3?) -- blows into the scarf, studs/s^2 (gravity is 46); nil = calm
	local d = all[model]
	if d then
		d.wind = v
	end
end
-- Every piece of clothing with its place: { shape, where, limb }. For things that lie over the whole figure (a glowing edge, frost ...).
function Doll.pieces(model: any): { any }
	local d = all[model]
	local out = {}
	for _, p in if d then d.folder:GetChildren() else {} do
		local w = p:FindFirstChild("Weld")
		if w and (string.sub(p.Name, 1, 3) == "@d_" or string.sub(p.Name, 1, 3) == "@h_") and p.Transparency < 0.5 then
			local name = string.sub(p.Name, 2)
			table.insert(out, { name = name, at = w.Part0.CFrame * w.C0, part = p })
		end
	end
	return out
end
function Doll.tint(model: any, color: Color3, k: number) -- the whole figure goes towards one colour (0 = its own colours)
	local d = all[model]
	if d and d.tinted ~= k then
		d.tinted, d.own = k, d.own or {}
		for _, p in d.folder:GetChildren() do
			if p:IsA("BasePart") and p.Material ~= M.Neon then
				d.own[p] = d.own[p] or p.Color
				p.Color = d.own[p]:Lerp(color, k)
			end
		end
	end
end
local function put(p: any, size: Vector3, at: CFrame)
	if (p.part.Size - size).Magnitude > 0.002 then
		p.part.Size = size
	end
	p.weld.C0 = at
end
-- Painted face: everything lies flat on the front of the head, one thin layer over the other.
local function flatFace(d: State, up: number, tilt: number, open: number, wide: number, gap: number, teeth: number, corner: number)
	local look = 0.018 * math.sin(d.t * 0.9 + d.seed) + 0.012 * math.sin(d.t * 2.3 + d.seed * 2)
	local o = math.clamp(open, 0.05, 1.18)
	local tall = EH * o
	local mid = EY - EH * 0.16 * (1 - math.min(1, o)) -- the upper lid comes down, the lower one stays
	local shut = o < 0.2
	for _, s in { "r", "l" } do
		local f = if s == "r" then 1 else -1
		local x = EX * f
		local function flat(n: string, w: number, h: number, dx: number, dy: number, layer: number)
			put(d[s .. n], V3(math.max(0.004, w), math.max(0.004, h), 0.03), CF(x + dx, mid + dy, FRONT - 0.004 * layer))
		end
		local k = if shut then 0.01 else 1
		local ih = math.min(tall * 0.96, EH * 0.84)
		flat("white", EW * k, tall * k, 0, 0, 0)
		flat("iris", EW * 0.72 * k, ih * k, look, -0.004, 1)
		flat("dark", EW * 0.66 * k, ih * 0.62 * k, look, ih * 0.15, 2)
		flat("pupil", EW * 0.34 * k, ih * 0.5 * k, look, 0.01, 3)
		flat("shine", EW * 0.24 * k, ih * 0.24 * k, look - 0.045, ih * 0.24, 4)
		flat("spark", EW * 0.3 * k, ih * 0.13 * k, look + 0.02, -ih * 0.3, 4)
		-- upper lid with its lashes: long end outside; closed = a bow that hangs down
		put(d[s .. "lash"], V3(EW * 1.34, 0.125, 0.05), CF(x + 0.012 * f, mid + tall * 0.5 - 0.016, FRONT - 0.02) * A(0, if f > 0 then 0 else math.pi, -tilt * 0.35))
		put(d[s .. "brow"], V3(0.28, 0.1, 0.05), CF(x + 0.01 * f, EY + EH * 0.5 + 0.125 + up * 1.1 + 0.03 * (o - 1), FRONT - 0.016) * A(0, if f > 0 then 0 else math.pi, tilt * 0.95))
	end
	local y = -0.335
	local h = 0.026 + 0.17 * gap
	local happy = math.clamp((corner - 0.15) * 4, 0, 1)
	put(d.mouth, V3(0.2 * wide * (1 - happy) + 0.004, h * (1 - happy) + 0.004, 0.03), CF(0, y - 0.03 * gap + corner * 0.01, FRONT))
	put(d.teeth, V3(0.13 * wide * (1 - happy) + 0.004, math.max(0.004, 0.04 * teeth * math.min(1, gap * 2)) * (1 - happy) + 0.002, 0.03), CF(0, y - 0.03 * gap + h * 0.3, FRONT - 0.006))
	local w = 0.3 * wide * math.max(0.02, happy)
	local t2 = w * (0.3 + 0.8 * gap)
	put(d.laugh, V3(w, t2, 0.04), CF(0, y, FRONT + 0.02 * (1 - happy)))
	put(d.grin, V3(w * 0.78, t2 * 0.42, 0.03), CF(0, y + t2 * 0.2, FRONT - 0.012 + 0.06 * (1 - happy)))
end
-- The power shows on the figure itself: the light streak in the hair, the seams and the eyes burn (block looks only). k = 0..1
function Doll.power(model: any, k: number, color: Color3)
	local d = all[model]
	if not (d and d.trims) then return end
	local l = d.look
	local function burn(p: any, own: Color3, light: Color3, mat: any)
		p.part.Material = if k > 0.25 then M.Neon else mat
		p.part.Color = own:Lerp(light, k)
	end
	burn(d.streak, l.streak or l.hair, color:Lerp(WHITE, 0.45), M.SmoothPlastic)
	for i, p in d.trims do burn(p, l.trim, color, if i <= 2 then M.SmoothPlastic else M.Fabric) end
	for _, s in { "r", "l" } do
		burn(d[s .. "iris"], l.eyes, color:Lerp(WHITE, 0.25), M.SmoothPlastic)
		d[s .. "dark"].part.Color = l.eyes:Lerp(C(10, 10, 30), 0.62):Lerp(color, 0.75 * k)
		d[s .. "pupil"].part.Color = C(14, 12, 24):Lerp(WHITE, 0.9 * k)
	end
end
function Doll.face(d: State, dt: number)
	local k = 1 - math.exp(-dt * 16 * (d.fast or 1))
	for i = 1, 7 do
		d.mood[i] += (d.want[i] - d.mood[i]) * (if dt == 0 then 1 else k)
	end
	local up, tilt, open, wide, gap, teeth, corner = table.unpack(d.mood)
	d.blink -= dt
	local lid = 1
	if d.blink < 0 then
		lid = math.abs(d.blink + 0.09) / 0.09
		if d.blink < -0.18 then
			d.blink, lid = 2.4 + 2.6 * Num.hash(d.t * 10, d.seed), 1
		end
	end
	open = math.max(0.06, open * math.clamp(lid, 0, 1))
	if d.look.block then
		flatFace(d, up, tilt, open, wide, gap, teeth, corner)
		return
	end
	-- the eyes wander a little, both the same way
	local look = 0.035 * math.sin(d.t * 0.9 + d.seed) + 0.02 * math.sin(d.t * 2.3 + d.seed * 2)
	for _, s in { "r", "l" } do
		local x = if s == "r" then 0.255 else -0.255
		put(d[s .. "white"], V3(0.27, 0.32 * open, 0.13), CF(x, 0.05, -0.53))
		put(d[s .. "iris"], V3(0.17, 0.225 * math.min(open, 1.05), 0.09), CF(x + look, 0.045, -0.565))
		put(d[s .. "pupil"], V3(0.095, 0.135 * math.min(open, 1.05), 0.06), CF(x + look, 0.045, -0.598))
		put(d[s .. "shine"], V3(0.05, 0.055 * math.min(open, 1), 0.03), CF(x + look + 0.035, 0.045 + 0.055 * open, -0.622))
		-- the thick end of the brow points to the nose on both sides
		put(d[s .. "brow"], V3(0.33, 0.1, 0.1), CF(x, 0.27 + up + 0.03 * (open - 1), -0.585) * A(0, if s == "r" then 0 else math.pi, tilt * 1))
	end
	local h = 0.034 + 0.2 * gap
	local happy = math.clamp((corner - 0.15) * 4, 0, 1)
	put(d.mouth, V3(0.26 * wide * (1 - happy) + 0.01, h * (1 - happy) + 0.005, 0.07), CF(0, -0.31 - 0.03 * gap + corner * 0.01, -0.585 + 0.08 * happy))
	put(d.teeth, V3(0.17 * wide * (1 - happy) + 0.01, math.max(0.02, 0.05 * teeth * math.min(1, gap * 2)) * (1 - happy) + 0.003, 0.05), CF(0, -0.31 - 0.03 * gap + h * 0.32, -0.598 + 0.1 * happy))
	local w = 0.36 * wide * math.max(0.05, happy)
	local tall = w * (0.34 + 0.9 * gap)
	put(d.laugh, V3(w, tall, 0.07), CF(0, -0.31, -0.575 + 0.12 * (1 - happy)))
	put(d.grin, V3(w * 0.78, tall * 0.42, 0.05), CF(0, -0.31 + tall * 0.2, -0.592 + 0.14 * (1 - happy)))
end
-- The scarf: points on a string with air and weight, held away from the back.
local function fly(d: State, dt: number)
	local chest = d.model:FindFirstChild("UpperTorso")
	local wind = V3(math.sin(d.t * 1.7 + d.seed) * 3, 0, 3 + 3 * math.sin(d.t * 2.6))
	if d.wind then wind += d.wind * (1 + 0.35 * math.sin(d.t * 11 + d.seed)) end
	for _, s in d.strands do
		local LINKS = s.links
		local top = chest.CFrame * s.at
		if #s.pts == 0 or (s.pts[1] - top.Position).Magnitude > 7 then
			for i = 0, LINKS do
				s.pts[i + 1] = top.Position - V3(0, i * LONG, 0)
				s.old[i + 1] = s.pts[i + 1]
			end
		end
		local steps = math.max(1, math.ceil(dt * 60))
		local h = dt / steps
		for _ = 1, steps do
			for i = 2, LINKS + 1 do
				local p = s.pts[i]
				local v = (p - s.old[i]) * (1 - 2.4 * h)
				s.old[i] = p
				s.pts[i] = p + v + (V3(0, -46, 0) + (if d.wind then V3(math.sin(d.t * 9 - i * 0.9 + s.n), math.sin(d.t * 12 - i * 1.1), math.cos(d.t * 8 - i)) * (0.35 * d.wind.Magnitude) else Vector3.zero) + chest.CFrame:VectorToWorldSpace(V3(0, 0, 5)) + wind * (1 + s.n * 0.3)) * h * h
			end
			s.pts[1] = top.Position
			for _ = 1, 4 do
				for i = 1, LINKS do
					local a, b = s.pts[i], s.pts[i + 1]
					local w = b - a
					local fix = w * (1 - LONG / math.max(w.Magnitude, 0.01))
					if i == 1 then
						s.pts[2] = b - fix
					else
						s.pts[i], s.pts[i + 1] = a + fix * 0.5, b - fix * 0.5
					end
				end
				for i = 2, LINKS + 1 do -- not through the back or the floor
					local q = chest.CFrame:PointToObjectSpace(s.pts[i])
					if q.Z < 0.66 and math.abs(q.X) < 1.2 and q.Y > -2.2 then
						s.pts[i] = chest.CFrame * V3(q.X, q.Y, 0.66)
					end
				end
			end
		end
		local side = chest.CFrame.XVector
		for i = 1, LINKS do
			local a, b = s.pts[i], s.pts[i + 1]
			local y = (a - b).Unit
			local z = side:Cross(y)
			z = if z.Magnitude > 0.05 then z.Unit else chest.CFrame.ZVector
			local x = y:Cross(z).Unit
			side = x
			s.parts[i].weld.C0 = chest.CFrame:Inverse() * CFrame.fromMatrix((a + b) / 2, x, y, z)
		end
	end
end
function Doll.step(dt: number)
	for m, d in all do
		if not m.Parent then
			all[m] = nil
			continue
		end
		d.t += dt
		if d.asked and d.t - d.asked > 0.12 then
			d.want, d.asked, d.fast = MOODS.calm, nil, 0.35
			Doll.hands(m, "loose", "loose")
		end
		Doll.face(d, dt)
		if #d.strands > 0 and m:FindFirstChild("UpperTorso") then
			fly(d, dt)
		end
	end
end
local going = false
function Doll.start()
	if not going then
		going = true
		RunService.Heartbeat:Connect(Doll.step)
	end
end
return Doll
