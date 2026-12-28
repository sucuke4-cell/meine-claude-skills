--!strict
-- Lightning: pooled jagged bolts made of Beams between Attachments. Build once, re-shape every few frames.
-- Each segment = a thin solid white-hot core + a wider soft coloured glow (glow skipped at quality 0-1). The zigzag comes
-- from the points, so no texture is needed: a bolt texture squeezed into every short segment only looks blurry.
-- Attachments live in an anchor part at the world origin, so Attachment.Position = world position.
local Build = require(script.Parent.Build)
local Quality = require(script.Parent.Quality)
local Textures = require(script.Parent.Textures)

export type Bolt = {
	points: { Attachment },
	beams: { Beam },
	visible: boolean,
}

local Lightning = {}

-- rich = coloured edge on phones too (without it a phone sees only the pale core; use fewer segments then)
-- tip = width at the far end (default: the same everywhere); hot = colour of the thin core (default: nearly white)
function Lightning.new(parent: Instance, segments: number, color: Color3, width: number, tip: number?, hot: Color3?, rich: boolean?): Bolt
	local holder = Build.anchor(parent, CFrame.identity)
	local points: { Attachment } = {}
	local beams: { Beam } = {}
	for i = 0, segments do
		points[i + 1] = Build.attachment(holder)
	end
	local function layer(tint: Color3, w: number, transparency: number, brightness: number, emission: number, z: number, picture: string?)
		local far = (tip or width) / width
		for i = 1, segments do
			table.insert(beams, Build.beam(holder, points[i], points[i + 1], {
				Color = ColorSequence.new(tint),
				Width0 = w * (1 + (far - 1) * (i - 1) / segments),
				Width1 = w * (1 + (far - 1) * i / segments),
				Transparency = NumberSequence.new(transparency),
				Brightness = brightness,
				LightEmission = emission,
				Segments = 1,
				ZOffset = z,
				Texture = picture or "",
				Enabled = false,
			}))
		end
	end
	layer(hot or color:Lerp(Color3.new(1, 1, 1), 0.6), width * 0.35, 0, 2, 1, 0.1)
	if rich or Quality.allows(2) then
		local band = Textures.ids.soft_band or ""
		if band ~= "" then
			layer(color, width * 2.6, 0, 1.25, 0.2, 0, band) -- soft edge; mostly normal blend, so the colour also shows by day
			return { points = points, beams = beams, visible = false }
		end
		layer(color, width, 0.45, 1.2, 0.3, 0) -- mostly normal blend, so its colour also shows on a bright sky
	end
	return { points = points, beams = beams, visible = false }
end

-- Re-shape the bolt from `a` to `b` with sideways jitter (studs), fading out only at both ends.
function Lightning.shape(bolt: Bolt, a: Vector3, b: Vector3, jitter: number, rng: Random)
	local n = #bolt.points - 1
	local dir = b - a
	local side = dir:Cross(Vector3.yAxis)
	if side.Magnitude < 1e-3 then
		side = Vector3.xAxis
	end
	side = side.Unit
	local up = side:Cross(dir).Unit
	for i = 0, n do
		local k = i / n
		local p = a + dir * k
		if i > 0 and i < n then
			local w = math.min(1, math.min(k, 1 - k) * 6) -- zigzag almost to both ends
			p += side * (rng:NextNumber() - 0.5) * 2 * jitter * w + up * (rng:NextNumber() - 0.5) * 2 * jitter * w
		end
		bolt.points[i + 1].Position = p
	end
end

-- A strike that reads as real lightning: a few BIG bends (bend, studs) and small teeth on top (teeth, studs).
-- Teeth alone look like a fuzzy laser. floor = lowest height a point may have (nothing hides in the ground).
-- Returns the points, so side branches can start on them.
function Lightning.strike(bolt: Bolt, a: Vector3, b: Vector3, bend: number, teeth: number, rng: Random, floor: number?): { Vector3 }
	local n = #bolt.points - 1
	local dir = b - a
	local side = dir:Cross(Vector3.yAxis)
	side = if side.Magnitude < 1e-3 then Vector3.xAxis else side.Unit
	local up = side:Cross(dir).Unit
	local bends = math.max(2, math.floor(n / 5))
	local knots: { Vector2 } = {}
	for i = 0, bends do
		local open = if i == 0 or i == bends then 0 else 1
		knots[i + 1] = Vector2.new(rng:NextNumber(-1, 1), rng:NextNumber(-1, 1)) * bend * open
	end
	local out: { Vector3 } = {}
	for i = 0, n do
		local k = i / n
		local x = math.min(k * bends, bends - 1e-3)
		local j = math.floor(x)
		local off = knots[j + 1]:Lerp(knots[j + 2], x - j)
		local free = if i == 0 or i == n then 0 else teeth
		local p = a + dir * k + side * (off.X + rng:NextNumber(-1, 1) * free) + up * (off.Y + rng:NextNumber(-1, 1) * free)
		if floor and p.Y < floor then
			p = Vector3.new(p.X, floor, p.Z)
		end
		bolt.points[i + 1].Position = p
		out[i + 1] = p
	end
	return out
end

function Lightning.show(bolt: Bolt, on: boolean)
	if bolt.visible == on then
		return
	end
	bolt.visible = on
	for _, beam in bolt.beams do
		beam.Enabled = on
	end
end

return Lightning
