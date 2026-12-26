--!nonstrict
-- LivingRig: makes the bones of ANY weapon move softly. No animation files, no textures, no uploads: only numbers.
-- It works out by itself how Studio turned, moved or scaled the model on import (three known bones are enough), and it
-- calculates every bone itself, so it never has to read positions back from the engine.
--
--   local rig = LivingRig.new(model, { ref = { ForeUF1 = Vector3.new(...), ... }, tips = { TailUF5 = Vector3.new(...) } })
--   rig:turn("ForeUF1", CFrame.fromAxisAngle(axis, angle))   rotation in the axes of the weapon, parents carry their children
--   rig:spring("tail", goal, hz, damping, push, dt)          one soft number
--   rig:chain({"TailUF1", ...}, { side = Vector3.new(1,0,0) }, wind, dt)   hanging parts: weights on soft springs that drag through the air
--   rig:apply()                                              writes Bone.Transform (call once per frame)
-- Weapon numbers = numbers of the GLB file: x to the side, y up, -z along the blade / barrel.
local LivingRig = {}
LivingRig.__index = LivingRig
local ID, TAU = CFrame.identity, 2 * math.pi

local function basis(a: Vector3, b: Vector3): CFrame -- a frame from two directions
	local x = a.Unit
	local z = x:Cross(b).Unit
	return CFrame.fromMatrix(Vector3.zero, x, z:Cross(x), z)
end

function LivingRig.new(model: Instance, data: { ref: { [string]: Vector3 }, tips: { [string]: Vector3 } })
	local self = setmetatable({ bones = {}, order = {}, x = {}, link = {}, data = data }, LivingRig)
	for _, d in model:GetDescendants() do
		if d:IsA("Bone") then
			local b = self.bones[d.Name]
			if b then
				table.insert(b.all, d) -- some imports copy the skeleton into every mesh: move all copies the same way
			else
				local up, chain = d.Parent, d.CFrame
				local parent = if up and up:IsA("Bone") then up.Name else nil
				while up and up:IsA("Bone") do chain = up.CFrame * chain; up = up.Parent end
				assert(up and up:IsA("BasePart"), `LivingRig: bone {d.Name} is not inside a part`)
				self.base = self.base or up
				self.bones[d.Name] = { name = d.Name, all = { d }, parent = parent, rest = d.CFrame, zero = self.base.CFrame:Inverse() * up.CFrame * chain, move = ID }
			end
		end
	end
	local function put(b)
		if b.done then return end
		b.done = true
		if b.parent then put(self.bones[b.parent]) end
		table.insert(self.order, b)
	end
	for _, b in self.bones do put(b) end
	-- where is the weapon inside the imported model? Compare three bones with their numbers in the file
	local names = {}
	for n in data.ref do table.insert(names, n) end
	table.sort(names)
	assert(#names == 3, "LivingRig: ref needs exactly three bones")
	local have, want = {}, {}
	for i, n in names do
		assert(self.bones[n], `LivingRig: bone {n} is missing. Import the model with its rig (Import settings: Rig = Custom / keep bones)`)
		have[i], want[i] = self.bones[n].zero.Position, data.ref[n]
	end
	self.k = (have[2] - have[1]).Magnitude / (want[2] - want[1]).Magnitude
	local other = (have[3] - have[1]).Magnitude / (want[3] - want[1]).Magnitude
	assert(math.abs(self.k / other - 1) < .02, "LivingRig: the model is stretched, scale it evenly (Model:ScaleTo)")
	local turn = basis(have[2] - have[1], have[3] - have[1]) * basis(want[2] - want[1], want[3] - want[1]):Inverse()
	self.frame = turn + (have[1] - turn * (want[1] * self.k)) -- weapon -> base part (without the scale)
	for _, b in self.order do
		b.axes = self.frame.Rotation:Inverse() * b.zero.Rotation -- how the bone lies in the weapon at rest
		local tip = data.tips[b.name]
		for _, c in self.order do
			if c.parent == b.name and not tip then b.reach = c.rest.Position end
		end
		if tip then b.reach = b.zero:Inverse() * (self.frame * (tip * self.k)) end
	end
	self.cf = self.base.CFrame
	self:solve()
	return self
end

function LivingRig:turn(name: string, q: CFrame)
	local b = self.bones[name]
	if b then b.move = b.axes:Inverse() * q * b.axes end
end

function LivingRig:spring(key: string, goal: number, hz: number, damp: number, push: number, dt: number): number
	local s = self.x[key]
	if not s then s = { goal, 0 }; self.x[key] = s end
	local w = TAU * hz
	s[2] += (w * w * (goal - s[1]) - 2 * damp * w * s[2] + push) * dt
	s[1] += s[2] * dt
	return s[1]
end

-- place of every bone in the world. first = only this bone and what hangs on it was changed
function LivingRig:solve()
	for _, b in self.order do
		local up = if b.parent then self.bones[b.parent].world else self.cf
		b.hinge = up * (if b.parent then b.rest else b.zero)
		b.world = b.hinge * b.move
	end
end

-- opt.side: direction (weapon axes) in which this chain must stay, so that it never passes through the middle or its neighbour
function LivingRig:chain(names: { string }, opt, wind: Vector3, dt: number)
	local k, root = self.k, self.cf * self.frame
	local stiff, soft, limit = opt.stiff or 520, opt.soft or 17, opt.limit or .42
	local side = if opt.side then root:VectorToWorldSpace(opt.side) else nil
	for i, name in names do
		local b = self.bones[name]
		local up = self.bones[b.parent].world
		local hinge = up * b.rest
		local p, reach = hinge.Position, hinge:VectorToWorldSpace(b.reach)
		local len, dir = reach.Magnitude, reach.Unit
		local goal, n = p + reach, self.link[name]
		if not n or (n.p - goal).Magnitude > 6 * k then n = { p = goal, v = Vector3.zero }; self.link[name] = n end -- first time, or the player was moved far away
		local K, C = stiff - (i - 1) * stiff * .144, soft - (i - 1) * soft * .112
		local a = (goal - n.p) * K - n.v * C + wind * (C * .35 * k) - Vector3.new(0, 2.2 * k, 0)
		n.v += a * dt
		if side then
			local near = .24 * k - (n.p - root.Position):Dot(side)
			if near > 0 then n.v += side * (near * 420 * dt) end
		end
		n.p += n.v * dt
		if side then
			local gap = .05 * k - (n.p - root.Position):Dot(side)
			if gap > 0 then n.p += side * gap end
		end
		local e = (n.p - p).Unit
		local axis = dir:Cross(e)
		local angle = math.atan2(axis.Magnitude, dir:Dot(e))
		local turn = ID
		if angle > 1e-4 then turn = CFrame.fromAxisAngle(axis.Unit, limit * math.tanh(angle / limit)) end
		n.p = p + turn * dir * len
		b.move = hinge.Rotation:Inverse() * turn * hinge.Rotation
		b.hinge, b.world = hinge, hinge * b.move
	end
end

function LivingRig:at(x: number, y: number, z: number): Vector3 return self.cf * (self.frame * (Vector3.new(x, y, z) * self.k)) end
function LivingRig:tip(name: string): Vector3 local b = self.bones[name]; return b.world * b.reach end
function LivingRig:apply() for _, b in self.order do for _, d in b.all do d.Transform = b.move end end end
return LivingRig
