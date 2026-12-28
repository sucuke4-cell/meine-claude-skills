-- Shapes: our own meshes. An uploaded id is used first; without one the shape is built from its data (EditableMesh, works in Studio at once).
-- To publish: import out/shapes.glb, write the mesh ids into IDS. Pictures: see Pictures.luau.
local AssetService = game:GetService("AssetService")
local Shapes = {}
Shapes.IDS = {} :: { [string]: string } -- palm = "rbxassetid://123", ...
type Info = { size: Vector3, middle: Vector3, part: MeshPart? }
local ready: { [string]: Info } = {}
local folder: Instance? = nil

function Shapes.setup(data: Instance)
	folder = data
end

local CODE = {}
do
	local s = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
	for i = 1, 64 do
		CODE[string.byte(s, i)] = i - 1
	end
end
local function decode(s: string): buffer
	local pad = if string.sub(s, -2) == "==" then 2 elseif string.sub(s, -1) == "=" then 1 else 0
	local out, o = buffer.create(#s // 4 * 3 - pad), 0
	for i = 1, #s, 4 do
		local a, b, c, d = string.byte(s, i, i + 3)
		local v = CODE[a] * 262144 + CODE[b] * 4096 + (CODE[c] or 0) * 64 + (CODE[d] or 0)
		for k = 0, 2 do
			if o < buffer.len(out) then
				buffer.writeu8(out, o, bit32.extract(v, 16 - 8 * k, 8))
				o += 1
			end
		end
	end
	return out
end

-- Reads one shape: positions, normals, shade 0..1 and faces (numbers start at 1).
function Shapes.read(d: any): (Info, { Vector3 }, { Vector3 }, { number }, { { number } })
	local b = decode(d.d)
	local lo, hi = Vector3.new(d.lo[1], d.lo[2], d.lo[3]), Vector3.new(d.hi[1], d.hi[2], d.hi[3])
	local size, V, N, C, F = hi - lo, {}, {}, {}, {}
	for i = 0, d.v - 1 do
		local o = i * 10
		V[i + 1] = lo + Vector3.new(buffer.readu16(b, o) / 65535 * size.X, buffer.readu16(b, o + 2) / 65535 * size.Y, buffer.readu16(b, o + 4) / 65535 * size.Z)
		N[i + 1] = Vector3.new(buffer.readi8(b, o + 6), buffer.readi8(b, o + 7), buffer.readi8(b, o + 8)) / 127
		C[i + 1] = buffer.readu8(b, o + 9) / 255
	end
	for i = 0, d.f - 1 do
		local o = d.v * 10 + i * 6
		F[i + 1] = { buffer.readu16(b, o) + 1, buffer.readu16(b, o + 2) + 1, buffer.readu16(b, o + 4) + 1 }
	end
	return { size = size, middle = (lo + hi) / 2 }, V, N, C, F
end

local function build(name: string, d: any): Info
	local info, V, N, C, F = Shapes.read(d)
	local id = Shapes.IDS[name]
	local ok, part = pcall(function(): MeshPart
		if id then
			return AssetService:CreateMeshPartAsync(Content.fromUri(id), { CollisionFidelity = Enum.CollisionFidelity.Box })
		end
		local em = AssetService:CreateEditableMesh()
		local v, n, c = {}, {}, {}
		for i, p in V do
			v[i] = em:AddVertex(p - info.middle)
			n[i] = em:AddNormal(N[i])
			c[i] = em:AddColor(Color3.new(C[i], C[i], C[i]), 1)
		end
		for _, f in F do
			local face = em:AddTriangle(v[f[1]], v[f[2]], v[f[3]])
			em:SetFaceNormals(face, { n[f[1]], n[f[2]], n[f[3]] })
			em:SetFaceColors(face, { c[f[1]], c[f[2]], c[f[3]] })
		end
		return AssetService:CreateMeshPartAsync(Content.fromObject(em), { CollisionFidelity = Enum.CollisionFidelity.Box })
	end)
	if ok then
		part.Name = name
		info.part = part
	else
		warn("[MoveKit] shape " .. name .. " could not be built: " .. tostring(part))
	end
	return info
end

function Shapes.load(name: string): Info -- may take a moment, call it while loading (MoveKit.warm)
	local r = ready[name]
	if r then
		return r
	end
	local m = folder and folder:FindFirstChild(name)
	assert(m and m:IsA("ModuleScript"), "[MoveKit] no shape called " .. name)
	r = build(name, (require :: any)(m))
	ready[name] = r
	return r
end
function Shapes.names(): { string }
	local out = {}
	if folder then
		for _, m in folder:GetChildren() do
			table.insert(out, m.Name)
		end
	end
	table.sort(out)
	return out
end
return Shapes
