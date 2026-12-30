--!strict
-- Shapes: things that are built out of many plain parts and moved as one (music box, cymbals, bear, cards), and small or coloured doubles of a character.
--   local box = Shapes.rig(job.model, "Box")   box.add("Block" | "Ball" | "Cylinder" | "Wedge", place, size, colour, { Neon = true, Clear = 0.5 })   box.set(cframe, scale, tall?, clear?)
--   Cylinder: size = Vector3(length, thickness, thickness), its length is the local X. Shapes.up turns it upright.
--   local twin = Shapes.twin(job, character, feet, k)   twin.set(map, scale, tint?, amount?, clear?)   map: place of a real limb -> place of the copy
-- Nothing of a rig collides or casts a shadow, everything is anchored and moved with one BulkMoveTo.
local Runner = require(script.Parent.Runner)
local Marvels = require(script.Parent.Marvels)

type Job = Runner.Job
export type Piece = { part: BasePart, at: CFrame, size: Vector3, clear: number, color: Color3 }
export type Rig = {
	model: Model,
	pieces: { Piece },
	add: (string, CFrame, Vector3, Color3, { [string]: any }?) -> Piece,
	set: (CFrame, number, number?, number?) -> (),
	hide: () -> (),
}
export type Twin = { model: Model, set: ((CFrame) -> CFrame, number, Color3?, number?, number?) -> (), hide: () -> () }

local Shapes = {}
Shapes.up = CFrame.Angles(0, 0, math.pi / 2)
function Shapes.turn(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

local function plain(kind: string, color: Color3, neon: boolean?): BasePart
	local p: any = Instance.new(if kind == "Wedge" then "WedgePart" else "Part")
	if kind == "Ball" or kind == "Cylinder" then
		p.Shape = (Enum.PartType :: any)[kind]
	end
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Massless = true, false, false, false, false, true
	p.Material = if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
	p.Color, p.CFrame, p.Transparency = color, CFrame.new(0, -80, 0), 1
	return p
end
Shapes.plain = plain

function Shapes.rig(parent: Instance, name: string): Rig
	local model = Instance.new("Model")
	model.Name = name
	model.Parent = parent
	local pieces: { Piece } = {}
	local parts: { BasePart } = {}
	local frames: { CFrame } = {}
	local lastScale, lastTall, lastClear = -1, 1, 0
	local rig: Rig = {
		model = model,
		pieces = pieces,
		add = function(kind: string, at: CFrame, size: Vector3, color: Color3, more: { [string]: any }?): Piece
			local o: { [string]: any } = more or {}
			local p = plain(kind, color, o.Neon)
			if o.Metal then
				p.Material = Enum.Material.Metal
			end
			p.Size = size
			p.Parent = model
			local piece = { part = p, at = at, size = size, clear = o.Clear or 0, color = color }
			table.insert(pieces, piece)
			table.insert(parts, p)
			table.insert(frames, p.CFrame)
			lastScale = -1
			return piece
		end,
		set = function(cf: CFrame, scale: number, tall: number?, clear: number?)
			local h, c = tall or 1, clear or 0
			local fresh = scale ~= lastScale or h ~= lastTall or c ~= lastClear
			lastScale, lastTall, lastClear = scale, h, c
			for i, q in pieces do
				local at = q.at
				local p = at.Position
				frames[i] = cf * (CFrame.new(p.X * scale, p.Y * scale * h, p.Z * scale) * at.Rotation)
				if fresh then
					if h == 1 then
						q.part.Size = q.size * scale
					else -- squash and stretch along the height of the whole thing, whatever way the piece lies
						local function f(axis: Vector3): number
							return scale * (1 + (h - 1) * axis.Y * axis.Y)
						end
						q.part.Size = Vector3.new(q.size.X * f(at.RightVector), q.size.Y * f(at.UpVector), q.size.Z * f(at.LookVector))
					end
					q.part.Transparency = if scale < 0.02 then 1 else 1 - (1 - q.clear) * (1 - c)
				end
			end
			workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
		end,
		hide = function()
			if lastScale ~= 0 then
				lastScale = 0
				for _, q in pieces do
					q.part.Transparency = 1
				end
			end
		end,
	}
	return rig
end

-- a double of a character out of copies of its visible parts (shirts and trousers are only drawn on a living character, so the copy shows the colours of the body)
function Shapes.twin(job: Job, character: Model?, feet: CFrame, k: number): Twin
	local model = Instance.new("Model")
	model.Name = "Double"
	model:SetAttribute("Film", true)
	model.Parent = job.model
	type Limb = { part: BasePart, at: () -> CFrame, size: Vector3, color: Color3, mesh: any, meshScale: any, clear: number }
	local limbs: { Limb } = {}
	if character then
		for _, d in character:GetDescendants() do
			if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
				local real: BasePart = d
				local c: any = real:Clone()
				local mesh: any = nil
				for _, x in c:GetDescendants() do
					if x:IsA("SpecialMesh") then
						mesh = x
					elseif not (x:IsA("Decal") or x:IsA("Texture") or x:IsA("SurfaceAppearance")) then
						x:Destroy()
					end
				end
				c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch, c.CastShadow, c.LocalTransparencyModifier = true, false, false, false, false, 0
				c.Transparency = 1
				c.Parent = model
				table.insert(limbs, { part = c, size = real.Size, color = (real :: any).Color or Color3.fromRGB(150, 140, 150), mesh = mesh, meshScale = if mesh then mesh.Scale else nil, clear = real.Transparency, at = function(): CFrame
					return real.CFrame
				end })
			end
		end
	end
	if #limbs < 6 then
		for _, limb in Marvels.tools.limbs(nil, feet, k) do
			local p = plain("Block", Color3.fromRGB(150, 140, 150))
			p.Parent = model
			table.insert(limbs, { part = p, size = limb.size, color = p.Color, mesh = nil, meshScale = nil, clear = 0, at = limb.at })
		end
	end
	local shown = false
	return {
		model = model,
		set = function(map: (CFrame) -> CFrame, scale: number, tint: Color3?, amount: number?, clear: number?)
			shown = true
			for _, q in limbs do
				q.part.CFrame, q.part.Size = map(q.at()), q.size * scale
				if q.mesh and q.meshScale then
					q.mesh.Scale = q.meshScale * scale
				end
				q.part.Color = if tint then q.color:Lerp(tint, amount or 0.5) else q.color
				q.part.Transparency = 1 - (1 - q.clear) * (1 - (clear or 0))
			end
		end,
		hide = function()
			if shown then
				shown = false
				for _, q in limbs do
					q.part.Transparency = 1
				end
			end
		end,
	}
end

-- hides a real character on this screen only, and gives it back in every case. Returns set(hidden)
function Shapes.veil(job: Job, character: Model?): (boolean) -> ()
	local real: { BasePart } = {}
	if character then
		for _, p in character:GetDescendants() do
			if p:IsA("BasePart") then
				table.insert(real, p)
			end
		end
	end
	local now = false
	local function put(v: boolean)
		if v or now then -- the camera script of the player writes the same value every frame, so it is set again and again while hidden
			now = v
			for _, p in real do
				p.LocalTransparencyModifier = if v then 1 else 0
			end
		end
	end
	Runner.onCleanup(job, function()
		put(false)
	end)
	return put
end

return Shapes
