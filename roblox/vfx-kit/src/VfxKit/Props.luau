--!strict
-- Props: finished 3D models for cutscenes (made here, imported once in Studio as ReplicatedStorage.VfxAssets.<Name>).
-- Three marker cubes inside (MarkO, MarkX, MarkZ: 20 studs apart) tell where the model's own zero point is, how it is turned and how big it came in,
-- so the import settings do not matter. All positions below are in the model's own axes.
--   local asset = Props.find("StarPull"); if asset then local set = Props.open(asset, job.model, worldCFrame) ... end
--   set:show("Room")                   everything whose name starts with "Room" stands at its place
--   set:move("RoomGearA", cf)          cf = change in the model's axes (CFrame.identity = place it was built)
--   local figure = Props.figure(set)   the block figure "Boy_<Limb>_<n>" with faces "Pic_face_<name>"; figure:pose({...})
-- Meshes called "Pic_<name>" only carry a picture: Props.open hands it to Textures under that name. Meshes called "Star..." glow (Neon).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Textures = require(script.Parent.Textures)

local Props = {}
local Set = {}
Set.__index = Set
local Figure = {}
Figure.__index = Figure

type Piece = { part: BasePart, rest: CFrame, size: Vector3 }
export type Set = typeof(setmetatable({} :: { model: Instance, world: CFrame, pieces: { [string]: Piece }, parent: Instance, loose: { BasePart } }, Set))
export type Pose = {
	pos: Vector3?, -- feet
	rot: Vector3?, hip: Vector3?, head: Vector3?, -- turns in radians
	armR: Vector3?, armL: Vector3?, legR: Vector3?, legL: Vector3?,
	drop: number?, size: number?, stretch: number?, face: string?,
}
type Limb = { name: string, pieces: { Piece }, pivot: Vector3 }
export type Figure = typeof(setmetatable({} :: { set: Set, limbs: { Limb }, face: Part, faces: { [string]: Decal }, at: { [string]: CFrame }, scale: Vector3 }, Figure))

local AWAY = CFrame.new(0, 60000, 0)

function Props.find(name: string): Instance?
	local folder = ReplicatedStorage:FindFirstChild("VfxAssets")
	return folder and folder:FindFirstChild(name)
end

-- The picture of an imported mesh, wherever the importer put it.
local function picture(p: BasePart): string
	local s = p:FindFirstChildOfClass("SurfaceAppearance")
	if s and (s :: any).ColorMap ~= "" then
		return (s :: any).ColorMap
	end
	return if p:IsA("MeshPart") then p.TextureID else ""
end

function Props.open(asset: Instance, parent: Instance, world: CFrame): Set?
	local model = asset:Clone()
	local found: { [string]: BasePart } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			if string.sub(d.Name, 1, 4) == "Pic_" then
				Textures.offer(string.sub(d.Name, 5), picture(d))
				d.Transparency = 1
			elseif string.sub(d.Name, 1, 4) == "Mark" then
				d.Transparency = 1
			elseif string.sub(d.Name, 1, 4) == "Star" then
				d.Material, d.CastShadow = Enum.Material.Neon, false
				local s = d:FindFirstChildOfClass("SurfaceAppearance")
				if s then
					s:Destroy()
				end
			end
			found[d.Name] = d
		end
	end
	local o, x, z = found.MarkO, found.MarkX, found.MarkZ
	if not o or not x or not z then
		warn("[VfxKit] model without markers: " .. asset.Name)
		model:Destroy()
		return nil
	end
	local dx, dz = x.Position - o.Position, z.Position - o.Position
	local k = 20 / dx.Magnitude
	local vx, vz = dx.Unit, dz.Unit
	local zero = CFrame.fromMatrix(o.Position + vz:Cross(vx) * (3 / k), vx, vz:Cross(vx), vz) -- MarkO sits 3 studs under the zero point
	local pieces: { [string]: Piece } = {}
	for name, part in found do
		local rel = zero:ToObjectSpace(part.CFrame)
		local size = part.Size * k
		part.Size = size
		pieces[name] = { part = part, rest = CFrame.new(rel.Position * k) * rel.Rotation, size = size }
		part.CFrame = AWAY
	end
	model.Parent = parent
	return setmetatable({ model = model, world = world, pieces = pieces, parent = parent, loose = {} }, Set)
end

function Set.move(self: Set, prefix: string, change: CFrame)
	for name, p in self.pieces do
		if string.sub(name, 1, #prefix) == prefix then
			p.part.CFrame = self.world * change * p.rest
		end
	end
end

function Set.show(self: Set, prefix: string)
	self:move(prefix, CFrame.identity)
end

-- Everything away, copies too: call it at every cut, then show what the next shot needs.
function Set.clear(self: Set)
	for _, p in self.pieces do
		p.part.CFrame = AWAY
	end
	for _, p in self.loose do
		p.CFrame = AWAY
	end
end

function Set.paint(self: Set, prefix: string, color: Color3)
	for name, p in self.pieces do
		if string.sub(name, 1, #prefix) == prefix then
			p.part.Color = color
		end
	end
end

function Set.fade(self: Set, prefix: string, tr: number)
	for name, p in self.pieces do
		if string.sub(name, 1, #prefix) == prefix and p.part.Transparency ~= tr then
			p.part.Transparency = tr
		end
	end
end

-- n copies of a loose thing; returns a function that puts copy i at a place (axes of the set), or away when cf is nil.
-- The copy turns and grows around its own middle; about = true: around the zero point of the model (star clouds).
function Set.copies(self: Set, names: { string }, n: number, about: boolean?): ((i: number, cf: CFrame?, scale: number?, tr: number?) -> (), { BasePart })
	local list: { Piece } = {}
	local parts: { BasePart } = {}
	for i = 1, n do
		local p = self.pieces[names[(i - 1) % #names + 1]]
		local c = p.part:Clone()
		c.Parent = self.model
		list[i] = { part = c, rest = if about then p.rest else p.rest.Rotation, size = p.size }
		parts[i] = c
		table.insert(self.loose, c)
	end
	return function(i: number, cf: CFrame?, scale: number?, tr: number?)
		local p = list[i]
		if not cf or (tr and tr >= 0.98) then
			p.part.CFrame = AWAY
			return
		end
		local k = scale or 1
		local size = p.size * k
		if p.part.Size ~= size then
			p.part.Size = size
		end
		if tr and p.part.Transparency ~= tr then
			p.part.Transparency = tr
		end
		p.part.CFrame = self.world * cf * CFrame.new(p.rest.Position * k) * p.rest.Rotation
	end, parts
end

local PIVOT: { [string]: Vector3 } = {
	Torso = Vector3.new(0, 2, 0), Head = Vector3.new(0, 4, 0), RightArm = Vector3.new(1.5, 3.75, 0), LeftArm = Vector3.new(-1.5, 3.75, 0),
	RightLeg = Vector3.new(0.5, 2, 0), LeftLeg = Vector3.new(-0.5, 2, 0),
}

-- twin = true: a second figure made of copies (for its picture in still water, see Figure.mirror).
function Props.figure(set: Set, twin: boolean?): Figure
	local limbs: { Limb } = {}
	for name, pivot in PIVOT do
		local list = {}
		for n, p in set.pieces do
			if string.sub(n, 1, #name + 5) == "Boy_" .. name .. "_" then
				if twin then
					local c = p.part:Clone()
					c.CastShadow = false
					c.Parent = set.model
					table.insert(set.loose, c)
					p = { part = c, rest = p.rest, size = p.size }
				end
				table.insert(list, p)
			end
		end
		table.insert(limbs, { name = name, pieces = list, pivot = pivot })
	end
	-- the face: one thin clear part with every look on it, only one is visible (so no look has to load later)
	local face = Instance.new("Part")
	face.Name = "Face"
	face.Anchored, face.CanCollide, face.CanQuery, face.CanTouch, face.CastShadow = true, false, false, false, false
	face.Transparency = 1
	face.CFrame = AWAY
	local faces: { [string]: Decal } = {}
	for n in set.pieces do
		local look = string.match(n, "^Pic_face_(.+)$")
		if look then
			local d = Instance.new("Decal")
			d.Name = look
			d.Texture = Textures.get("face_" .. look)
			d.Face = Enum.NormalId.Front
			d.Transparency = 1
			d.Parent = face
			faces[look] = d
		end
	end
	table.insert(set.loose, face)
	face.Parent = set.model
	return setmetatable({ set = set, limbs = limbs, face = face, faces = faces, at = {}, scale = Vector3.one }, Figure)
end

function Figure.pose(self: Figure, p: Pose)
	local size, long = p.size or 1, p.stretch or 1
	local k = Vector3.new(size, size * long, size)
	local function turn(v: Vector3?): CFrame
		return if v then CFrame.Angles(v.X, v.Y, v.Z) else CFrame.identity
	end
	local function look(v: Vector3?): CFrame
		return if v then CFrame.fromEulerAnglesYXZ(v.X, v.Y, v.Z) else CFrame.identity
	end
	local root = CFrame.new(p.pos or Vector3.zero) * look(p.rot)
	local body = root * CFrame.new(Vector3.new(0, 2 + (p.drop or 0), 0) * k) * turn(p.hip)
	local chin = if p.head then math.max(0, -p.head.X) else 0 -- looking down: the chin goes over the scarf, not into it
	local at = self.at
	at.Torso = body
	at.Head = body * CFrame.new(Vector3.new(0, 2 + 0.26 * chin, -0.42 * chin) * k) * look(p.head)
	at.RightArm = body * CFrame.new(Vector3.new(1.5, 1.75, 0) * k) * turn(p.armR)
	at.LeftArm = body * CFrame.new(Vector3.new(-1.5, 1.75, 0) * k) * turn(p.armL)
	at.RightLeg = root * CFrame.new(Vector3.new(0.5, 2, 0) * k) * turn(p.legR)
	at.LeftLeg = root * CFrame.new(Vector3.new(-0.5, 2, 0) * k) * turn(p.legL)
	self:place(k, p.face)
end

function Figure.place(self: Figure, k: Vector3, look: string?)
	local at = self.at
	local world = self.set.world
	local function put(piece: Piece, cf: CFrame, pivot: Vector3)
		if self.scale ~= k then
			local own = piece.rest:VectorToObjectSpace(k) -- the import may have turned the mesh inside its part
			piece.part.Size = piece.size * Vector3.new(math.abs(own.X), math.abs(own.Y), math.abs(own.Z))
		end
		piece.part.CFrame = world * cf * CFrame.new((piece.rest.Position - pivot) * k) * piece.rest.Rotation
	end
	for _, l in self.limbs do
		for _, piece in l.pieces do
			put(piece, at[l.name], l.pivot)
		end
	end
	self.face.Size = Vector3.new(1.06 * k.X, 1.06 * k.Y, 0.02)
	self.face.CFrame = world * at.Head * CFrame.new(Vector3.new(0, 0.6, -0.604) * k)
	for name, d in self.faces do
		d.Transparency = if name == (look or "calm") then 0 else 1
	end
	self.scale = k
end

-- Arm turn that points from the shoulder to a place (axes of the set). Pose the figure once before, so that the shoulders are where they will be.
function Figure.reach(self: Figure, right: boolean, to: Vector3): Vector3
	local d = self.at.Torso:PointToObjectSpace(to) - Vector3.new(if right then 1.5 else -1.5, 1.75, 0)
	d = d.Unit
	return Vector3.new(math.atan2(-d.Z, -d.Y), 0, math.asin(math.clamp(d.X, -1, 1)))
end

function Figure.hand(self: Figure, right: boolean): Vector3
	return (if right then self.at.RightArm else self.at.LeftArm) * Vector3.new(0, -1.75, 0)
end

-- A place seen in still water at height y. Good for everything whose left and right half look the same (figures, slices of a whale).
function Props.mirror(cf: CFrame, y: number): CFrame
	local px, py, pz, a, b, c, d, e, f, g, h, i = cf:GetComponents()
	return CFrame.new(px, 2 * y - py, pz, -a, b, c, d, -e, -f, -g, h, i)
end

-- This figure becomes the picture of another one in still water.
function Figure.mirror(self: Figure, of: Figure, y: number, look: string?)
	for name, cf in of.at do
		self.at[name] = Props.mirror(cf, y)
	end
	self:place(of.scale, look)
end

function Figure.hide(self: Figure)
	self:pose({ pos = Vector3.new(0, 60000, 0) })
end

return Props
