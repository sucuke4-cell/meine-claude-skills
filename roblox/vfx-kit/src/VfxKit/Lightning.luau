--!strict
-- Lightning: pooled jagged bolts made of Beams between Attachments. Build once, re-shape every few frames.
-- Each segment = a thin solid white-hot core + a wider soft coloured glow (glow skipped at quality 0-1). The zigzag comes
-- from the points, so no texture is needed: a bolt texture squeezed into every short segment only looks blurry.
-- Attachments live in an anchor part at the world origin, so Attachment.Position = world position.
local Build = require(script.Parent.Build)
local Quality = require(script.Parent.Quality)

export type Bolt = {
	points: { Attachment },
	beams: { Beam },
	visible: boolean,
}

local Lightning = {}

function Lightning.new(parent: Instance, segments: number, color: Color3, width: number): Bolt
	local holder = Build.anchor(parent, CFrame.identity)
	local points: { Attachment } = {}
	local beams: { Beam } = {}
	for i = 0, segments do
		points[i + 1] = Build.attachment(holder)
	end
	local function layer(tint: Color3, w: number, transparency: number, brightness: number, emission: number, z: number)
		for i = 1, segments do
			table.insert(beams, Build.beam(holder, points[i], points[i + 1], {
				Color = ColorSequence.new(tint),
				Width0 = w,
				Width1 = w,
				Transparency = NumberSequence.new(transparency),
				Brightness = brightness,
				LightEmission = emission,
				Segments = 1,
				ZOffset = z,
				Enabled = false,
			}))
		end
	end
	layer(color:Lerp(Color3.new(1, 1, 1), 0.6), width * 0.35, 0, 2, 1, 0.1)
	if Quality.allows(2) then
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
