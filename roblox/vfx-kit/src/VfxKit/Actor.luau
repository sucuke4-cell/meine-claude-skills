--!strict
-- Actor: a copy of the player's character that a cutscene can pose freely (R6 and R15). The real character stays where it is.
-- All parts are anchored; each pose is worked out from the joints, so no Animator, no physics and no jump between two animations.
--   local actor = Actor.new(character, job.model)
--   actor:pose(rootCFrame, { RightShoulder = CFrame.Angles(math.rad(90), 0, 0) })
-- Joint names without spaces: Neck, RightShoulder, LeftShoulder, RightHip, LeftHip, RootJoint (R6); R15 also Waist, RightElbow, RightKnee ...
-- Rotations are in the axes of the body: +X lifts an arm or leg to the front.
-- Third argument (optional): size of the body, Vector3.new(1, 1.6, 1) = every limb 1.6 times as long (sucked into a hole), Vector3.one * 0.2 = tiny.
local Actor = {}
Actor.__index = Actor

type Joint = { name: string, from: BasePart, to: BasePart, c0: CFrame, c1: CFrame }
export type Actor = typeof(setmetatable({} :: {
	model: Model,
	root: BasePart,
	joints: { Joint },
	extras: { { part: BasePart, host: BasePart, offset: CFrame } }, -- hats, hair
	sizes: { { part: BasePart, size: Vector3, mesh: SpecialMesh?, scale: Vector3 } },
	scale: Vector3,
}, Actor))

function Actor.new(character: Model, parent: Instance): Actor?
	local before = character.Archivable
	character.Archivable = true
	local model = character:Clone()
	character.Archivable = before
	local root = model and model:FindFirstChild("HumanoidRootPart")
	if not model or not root or not root:IsA("BasePart") then
		return nil
	end
	model.Name = "Actor"
	local all: { Joint } = {}
	local hosts: { [BasePart]: BasePart } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("Motor6D") or d:IsA("Weld") then
			local from, to = d.Part0, d.Part1
			if from and to then
				if d:IsA("Motor6D") then
					table.insert(all, { name = (string.gsub(d.Name, "%s", "")), from = from, to = to, c0 = d.C0, c1 = d.C1 })
				else
					hosts[from] = to -- hat handle -> head
				end
			end
		end
	end
	-- order the joints from the root outwards
	local joints: { Joint } = {}
	local known: { [BasePart]: boolean } = { [root] = true }
	local found = true
	while found do
		found = false
		for _, j in all do
			if known[j.from] and not known[j.to] then
				known[j.to] = true
				table.insert(joints, j)
				found = true
			end
		end
	end
	local head = model:FindFirstChild("Head")
	local extras = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			if not known[d] then
				local host = hosts[d] or (if head and head:IsA("BasePart") then head else root)
				table.insert(extras, { part = d, host = host, offset = host.CFrame:ToObjectSpace(d.CFrame) })
			end
		end
	end
	for _, d in model:GetDescendants() do
		if d:IsA("JointInstance") or d:IsA("LuaSourceContainer") or d:IsA("WeldConstraint") or d:IsA("Sound") then
			d:Destroy()
		end
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid") -- stays: without it shirts and trousers vanish
	if humanoid then
		humanoid.EvaluateStateMachine = false
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	end
	local sizes = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			local mesh = d:FindFirstChildOfClass("SpecialMesh")
			local file = if mesh and mesh.MeshType == Enum.MeshType.FileMesh then mesh else nil -- hats: their mesh does not follow the part's Size
			table.insert(sizes, { part = d, size = d.Size, mesh = file, scale = if file then file.Scale else Vector3.one })
		end
	end
	model.Parent = parent
	return setmetatable({ model = model, root = root, joints = joints, extras = extras, sizes = sizes, scale = Vector3.one }, Actor)
end

function Actor.pose(self: Actor, rootCF: CFrame, turns: { [string]: CFrame }, scale: Vector3?)
	local k = scale or Vector3.one
	if k ~= self.scale then
		self.scale = k
		for _, s in self.sizes do
			s.part.Size = s.size * k
			if s.mesh then
				s.mesh.Scale = s.scale * k
			end
		end
	end
	self.root.CFrame = rootCF
	for _, j in self.joints do
		local turn = turns[j.name] or CFrame.identity
		j.to.CFrame = j.from.CFrame * CFrame.new(j.c0.Position * k) * turn * j.c0.Rotation * (CFrame.new(j.c1.Position * k) * j.c1.Rotation):Inverse()
	end
	for _, e in self.extras do
		e.part.CFrame = e.host.CFrame * CFrame.new(e.offset.Position * k) * e.offset.Rotation
	end
end

function Actor.hide(self: Actor)
	self:pose(CFrame.new(0, 60000, 0), {})
end

return Actor
