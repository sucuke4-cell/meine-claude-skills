-- Stuff: what things are made of. One row = colour, dark, light, material, how clear, what breaks off, dust. A piece asks for a row by name and
-- never needs to know what it is. Any move may give its own colour; then the row's dark and light follow it.
local C = Color3.fromRGB
local M = Enum.Material
export type Row = { color: Color3, dark: Color3, light: Color3, mat: Enum.Material, tr: number, bit: { string }, dust: Color3, glow: number, wet: boolean?, name: string }
local rows: { [string]: any } = {
	stone = { C(142, 136, 130), C(62, 58, 56), C(205, 200, 190), M.Slate, 0, { "rock1", "rock2", "rock3" }, C(158, 146, 132), 0 },
	earth = { C(112, 84, 58), C(48, 34, 24), C(176, 142, 104), M.Ground, 0, { "rock1", "rock3", "rock2" }, C(150, 122, 92), 0 },
	ice = { C(150, 214, 250), C(34, 88, 150), C(232, 250, 255), M.Glass, 0.18, { "crystal1", "crystal3", "splinter" }, C(214, 240, 255), 0.35 },
	crystal = { C(168, 96, 255), C(54, 18, 110), C(232, 206, 255), M.Glass, 0.12, { "crystal2", "crystal1", "splinter" }, C(206, 170, 255), 0.7 },
	fire = { C(255, 128, 32), C(120, 22, 6), C(255, 226, 150), M.Neon, 0, { "rock2" }, C(70, 56, 52), 1 },
	lava = { C(58, 34, 30), C(26, 14, 14), C(255, 120, 30), M.Basalt, 0, { "rock1", "rock3" }, C(66, 54, 50), 0.9 },
	water = { C(52, 128, 190), C(12, 44, 88), C(226, 246, 255), M.Glass, 0.22, { "blob" }, C(214, 236, 246), 0.12, true },
	slime = { C(96, 214, 74), C(22, 84, 28), C(214, 255, 160), M.Glass, 0.14, { "blob" }, C(150, 230, 120), 0.3, true },
	ink = { C(30, 24, 48), C(8, 6, 16), C(112, 96, 170), M.SmoothPlastic, 0, { "blob" }, C(52, 44, 80), 0.1, true },
	gold = { C(240, 176, 48), C(120, 62, 10), C(255, 236, 160), M.Metal, 0, { "coin" }, C(255, 214, 120), 0.35 },
	melt = { C(255, 178, 40), C(176, 84, 8), C(255, 244, 176), M.Neon, 0, { "coin" }, C(255, 206, 110), 0.9 }, -- gold that still runs
	iron = { C(82, 84, 94), C(30, 31, 38), C(176, 180, 194), M.Metal, 0, { "splinter" }, C(120, 116, 112), 0 },
	light = { C(255, 232, 160), C(150, 104, 26), C(255, 252, 232), M.Neon, 0, { "splinter" }, C(255, 240, 200), 1 },
	shadow = { C(38, 26, 62), C(8, 5, 16), C(150, 92, 255), M.SmoothPlastic, 0.05, { "splinter" }, C(44, 32, 70), 0.45 },
	storm = { C(120, 180, 255), C(18, 34, 96), C(240, 248, 255), M.Neon, 0, { "splinter" }, C(170, 190, 220), 1 },
	bone = { C(222, 210, 184), C(104, 88, 66), C(250, 244, 226), M.SmoothPlastic, 0, { "splinter" }, C(180, 164, 136), 0 },
	wood = { C(126, 84, 50), C(58, 36, 22), C(190, 144, 96), M.Wood, 0, { "splinter" }, C(170, 140, 104), 0 },
	paper = { C(244, 238, 222), C(170, 156, 130), C(255, 252, 244), M.SmoothPlastic, 0, { "paper" }, C(240, 234, 220), 0.1 },
	leaf = { C(92, 158, 62), C(34, 74, 30), C(182, 220, 110), M.SmoothPlastic, 0, { "leaf" }, C(150, 170, 110), 0 },
	flower = { C(255, 142, 186), C(170, 44, 104), C(255, 226, 238), M.SmoothPlastic, 0, { "petal" }, C(255, 214, 232), 0.15 },
	poison = { C(150, 220, 40), C(46, 70, 10), C(226, 255, 130), M.Neon, 0, { "blob" }, C(120, 150, 60), 0.8 },
	frost = { C(190, 232, 255), C(60, 116, 176), C(248, 254, 255), M.Glass, 0.1, { "splinter" }, C(228, 244, 255), 0.5 },
	flesh = { C(196, 142, 116), C(96, 58, 48), C(236, 196, 170), M.SmoothPlastic, 0, { "blob" }, C(150, 122, 100), 0 },
}
local Stuff = { rows = rows }
local BLACK, WHITE = Color3.new(0, 0, 0), Color3.new(1, 1, 1)
local cache: { [string]: Row } = {}
function Stuff.get(name: string?, color: Color3?): Row
	local n = name or "stone"
	local key = n .. (if color then string.format("%.3f%.3f%.3f", color.R, color.G, color.B) else "")
	local got = cache[key]
	if got then
		return got
	end
	local r = rows[n]
	assert(r, "[MoveKit] no stuff called " .. n)
	local row: Row = { color = r[1], dark = r[2], light = r[3], mat = r[4], tr = r[5], bit = r[6], dust = r[7], glow = r[8], wet = r[9], name = n }
	if color then
		row.color, row.dark, row.light = color, color:Lerp(BLACK, 0.68), color:Lerp(WHITE, 0.72)
		row.dust = row.dust:Lerp(color, 0.35)
		if n == "lava" then
			row.color, row.dark, row.light = r[1], r[2], color
		end
	end
	cache[key] = row
	return row
end
function Stuff.names(): { string }
	local o = {}
	for k in rows do
		table.insert(o, k)
	end
	table.sort(o)
	return o
end
return Stuff
