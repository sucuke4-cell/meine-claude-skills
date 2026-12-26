--!strict
-- SceneKit / Pool: all parts of a scene exist before it starts. During the scene they only move and change colour, no Instance.new, no Destroy.
-- Moves are collected and sent once per frame with BulkMoveTo. A parked part costs nothing: it is not sent again until it comes back.
local Pool = {}
Pool.__index = Pool

export type Pool = typeof(setmetatable({} :: {
	folder: Folder,
	park: CFrame,
	parts: { BasePart },
	frames: { CFrame },
	count: number,
	parked: { [BasePart]: boolean },
	shade: { [BasePart]: Color3 },
}, Pool))

function Pool.new(parent: Instance, name: string?): Pool
	local folder = Instance.new("Folder")
	folder.Name = name or "ScenePool"
	folder.Parent = parent
	return setmetatable({ folder = folder, park = CFrame.new(0, 20000, 0), parts = {}, frames = {}, count = 0, parked = {}, shade = {} }, Pool)
end
-- n copies of a template, parked far away
function Pool.fill(self: Pool, template: BasePart, n: number): { BasePart }
	local list: { BasePart } = table.create(n) :: any
	for i = 1, n do
		local p = template:Clone()
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CFrame = self.park
		p.Parent = self.folder
		self.parked[p] = true
		list[i] = p
	end
	return list
end
-- cf = nil parks the part
function Pool.move(self: Pool, part: BasePart, cf: CFrame?)
	if not cf then
		if self.parked[part] then return end
		self.parked[part] = true
	else
		self.parked[part] = nil
	end
	local n = self.count + 1
	self.count = n
	self.parts[n], self.frames[n] = part, cf or self.park
end
-- writes the colour only when the eye could see the difference
function Pool.tint(self: Pool, part: BasePart, c: Color3)
	local old = self.shade[part]
	if old and math.abs(old.R - c.R) + math.abs(old.G - c.G) + math.abs(old.B - c.B) < 0.02 then return end
	self.shade[part] = c
	part.Color = c
end
function Pool.flush(self: Pool)
	if self.count == 0 then return end
	for i = #self.parts, self.count + 1, -1 do self.parts[i] = nil; self.frames[i] = nil end
	workspace:BulkMoveTo(self.parts, self.frames, Enum.BulkMoveMode.FireCFrameChanged)
	self.count = 0
end
function Pool.destroy(self: Pool)
	self.folder:Destroy()
	table.clear(self.parts); table.clear(self.frames); table.clear(self.parked); table.clear(self.shade)
	self.count = 0
end

return Pool
