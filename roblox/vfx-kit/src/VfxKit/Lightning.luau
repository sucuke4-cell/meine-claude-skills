--!strict
-- Lightning: pooled jagged bolts made of Beams between Attachments. Build once, re-shape every few frames.
-- Attachments live in an anchor part at the world origin, so Attachment.Position = world position.
local Build = require(script.Parent.Build)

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
	for i = 1, segments do
		beams[i] = Build.beam(holder, points[i], points[i + 1], {
			TextureName = "lightning_strip",
			TextureMode = Enum.TextureMode.Stretch,
			Color = ColorSequence.new(color),
			Width0 = width,
			Width1 = width * 0.85,
			Transparency = NumberSequence.new(0),
			Brightness = 2,
			Segments = 2,
			Enabled = false,
		})
	end
	return { points = points, beams = beams, visible = false }
end

-- Re-shape the bolt from `a` to `b` with sideways jitter (studs), stronger in the middle.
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
			local w = math.sin(k * math.pi)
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
