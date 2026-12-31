-- Minimal Roblox imitation for a runtime smoke test of VfxKit under the plain `luau` CLI.
-- It is NOT Roblox: no rendering, no physics. It checks that every effect builds, runs its whole timeline,
-- stops and cleans up without Lua errors, and counts live instances. Math types implement only what VfxKit uses.
local M = {}

---------------------------------------------------------------------------------------------- Vector3 / Vector2
local V3 = {}
V3.__index = V3
local function v3(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0, __t = "Vector3" }, V3) end
V3.__add = function(a, b) return v3(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
V3.__sub = function(a, b) return v3(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
V3.__mul = function(a, b)
	if type(a) == "number" then return v3(a * b.X, a * b.Y, a * b.Z) end
	if type(b) == "number" then return v3(a.X * b, a.Y * b, a.Z * b) end
	return v3(a.X * b.X, a.Y * b.Y, a.Z * b.Z)
end
V3.__div = function(a, b) if type(b) == "table" then return v3(a.X / b.X, a.Y / b.Y, a.Z / b.Z) end return v3(a.X / b, a.Y / b, a.Z / b) end
V3.__unm = function(a) return v3(-a.X, -a.Y, -a.Z) end
V3.__eq = function(a, b) return a.X == b.X and a.Y == b.Y and a.Z == b.Z end
V3.__index = function(t, k)
	if k == "Magnitude" then return math.sqrt(t.X * t.X + t.Y * t.Y + t.Z * t.Z) end
	if k == "Unit" then local m = math.sqrt(t.X * t.X + t.Y * t.Y + t.Z * t.Z); if m == 0 then return v3(0, 0, 0) end return v3(t.X / m, t.Y / m, t.Z / m) end
	return V3[k]
end
function V3.Cross(a, b) return v3(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X) end
function V3.Dot(a, b) return a.X * b.X + a.Y * b.Y + a.Z * b.Z end
function V3.Lerp(a, b, t) return a + (b - a) * t end
M.Vector3 = { new = v3, one = v3(1, 1, 1), zero = v3(0, 0, 0), xAxis = v3(1, 0, 0), yAxis = v3(0, 1, 0), zAxis = v3(0, 0, 1) }

local V2 = {}
local function v2(x, y) return setmetatable({ X = x or 0, Y = y or 0, __t = "Vector2" }, V2) end
V2.__index = V2
V2.__add = function(a, b) return v2(a.X + b.X, a.Y + b.Y) end
V2.__sub = function(a, b) return v2(a.X - b.X, a.Y - b.Y) end
V2.__mul = function(a, b) if type(a) == "number" then return v2(a * b.X, a * b.Y) end return v2(a.X * b, a.Y * b) end
function V2.Lerp(a, b, t) return a + (b - a) * t end
M.Vector2 = { new = v2, zero = v2(0, 0), one = v2(1, 1) }

---------------------------------------------------------------------------------------------- CFrame (pos + 3x3)
local CF = {}
local function cf(p, r) return setmetatable({ p = p, r = r or { 1, 0, 0, 0, 1, 0, 0, 0, 1 }, __t = "CFrame" }, CF) end
local function mulR(a, b)
	local r = {}
	for i = 0, 2 do for j = 0, 2 do
		r[i * 3 + j + 1] = a[i * 3 + 1] * b[j + 1] + a[i * 3 + 2] * b[3 + j + 1] + a[i * 3 + 3] * b[6 + j + 1]
	end end
	return r
end
local function rotV(r, v) return v3(r[1] * v.X + r[2] * v.Y + r[3] * v.Z, r[4] * v.X + r[5] * v.Y + r[6] * v.Z, r[7] * v.X + r[8] * v.Y + r[9] * v.Z) end
CF.__mul = function(a, b)
	if getmetatable(b) == CF then return cf(a.p + rotV(a.r, b.p), mulR(a.r, b.r)) end
	return a.p + rotV(a.r, b)
end
CF.__add = function(a, v) return cf(a.p + v, a.r) end
CF.__sub = function(a, v) return cf(a.p - v, a.r) end
CF.__index = function(t, k)
	if k == "Position" then return t.p end
	if k == "Rotation" then return cf(v3(), t.r) end
	if k == "XVector" then return v3(t.r[1], t.r[4], t.r[7]) end
	if k == "YVector" then return v3(t.r[2], t.r[5], t.r[8]) end
	if k == "ZVector" then return v3(t.r[3], t.r[6], t.r[9]) end
	if k == "RightVector" then return v3(t.r[1], t.r[4], t.r[7]) end
	if k == "UpVector" then return v3(t.r[2], t.r[5], t.r[8]) end
	if k == "LookVector" then return v3(-t.r[3], -t.r[6], -t.r[9]) end
	if k == "X" then return t.p.X end
	if k == "Y" then return t.p.Y end
	if k == "Z" then return t.p.Z end
	return CF[k]
end
function CF.Inverse(a)
	local r = a.r
	local i = { r[1], r[4], r[7], r[2], r[5], r[8], r[3], r[6], r[9] }
	return cf(rotV(i, -a.p), i)
end
function CF.ToObjectSpace(a, b) return a:Inverse() * b end
function CF.PointToObjectSpace(a, v) return a:Inverse() * v end
function CF.GetComponents(a) return a.p.X, a.p.Y, a.p.Z, table.unpack(a.r) end
function CF.PointToWorldSpace(a, v) return a * v end
function CF.VectorToObjectSpace(a, v) return rotV(a:Inverse().r, v) end
function CF.VectorToWorldSpace(a, v) return rotV(a.r, v) end
function CF.Lerp(a, b, t) -- turns on the shortest way (axis + angle), like Roblox
	if t >= 1 then return cf(b.p, b.r) end
	local d = mulR({ a.r[1], a.r[4], a.r[7], a.r[2], a.r[5], a.r[8], a.r[3], a.r[6], a.r[9] }, b.r)
	local w = math.acos(math.clamp((d[1] + d[5] + d[9] - 1) / 2, -1, 1))
	local axis = v3(d[8] - d[6], d[3] - d[7], d[4] - d[2])
	if w < 1e-4 or axis.Magnitude < 1e-6 then return cf(a.p:Lerp(b.p, t), b.r) end
	return cf(a.p:Lerp(b.p, t), mulR(a.r, M.CFrame.fromAxisAngle(axis, w * t).r))
end
local function angles(x, y, z)
	local cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
	local rx = { 1, 0, 0, 0, cx, -sx, 0, sx, cx }
	local ry = { cy, 0, sy, 0, 1, 0, -sy, 0, cy }
	local rz = { cz, -sz, 0, sz, cz, 0, 0, 0, 1 }
	return cf(v3(), mulR(mulR(rx, ry), rz))
end
M.CFrame = {
	fromEulerAnglesYXZ = function(x, y, z) return M.CFrame.Angles(0, y, 0) * M.CFrame.Angles(x, 0, 0) * M.CFrame.Angles(0, 0, z) end,
	fromMatrix = function(p, x, y, z)
		z = z or x:Cross(y).Unit
		return cf(p, { x.X, y.X, z.X, x.Y, y.Y, z.Y, x.Z, y.Z, z.Z })
	end,
	fromAxisAngle = function(axis, a)
		local u, c, s = axis.Unit, math.cos(a), math.sin(a)
		local x, y, z, d = u.X, u.Y, u.Z, 1 - c
		return cf(v3(), { c + x * x * d, x * y * d - z * s, x * z * d + y * s, y * x * d + z * s, c + y * y * d, y * z * d - x * s,
			z * x * d - y * s, z * y * d + x * s, c + z * z * d })
	end,
	new = function(x, y, z, ...) if type(x) == "table" then return cf(x) end return cf(v3(x, y, z), if select("#", ...) == 9 then { ... } else nil) end,
	Angles = angles,
	lookAt = function(p, target, up)
		local f = (target - p).Unit
		local rgt = f:Cross(up or v3(0, 1, 0)).Unit
		local up = rgt:Cross(f)
		return cf(p, { rgt.X, up.X, -f.X, rgt.Y, up.Y, -f.Y, rgt.Z, up.Z, -f.Z })
	end,
	identity = cf(v3()),
}

---------------------------------------------------------------------------------------------- small value types
local function plain(tag) return function(...) return { __t = tag, ... } end end
M.Color3 = {
	new = function(r, g, b) return { __t = "Color3", R = r, G = g, B = b, Lerp = function(a, c, t) return M.Color3.new(a.R + (c.R - a.R) * t, a.G + (c.G - a.G) * t, a.B + (c.B - a.B) * t) end } end,
}
M.Color3.fromRGB = function(r, g, b) return M.Color3.new(r / 255, g / 255, b / 255) end
M.Color3.fromHSV = function(h, s, v) return M.Color3.new(v, v, v) end
M.NumberSequence = { new = function(a, b) -- one number, two numbers or a list of keypoints; .Keypoints as in Roblox
	local list = {}
	if type(a) == "number" then list = { { Time = 0, Value = a }, { Time = 1, Value = b or a } } else for i, k in a do list[i] = { Time = k[1], Value = k[2], Envelope = k[3] or 0 } end end
	return { __t = "NumberSequence", a, b, Keypoints = list }
end }
M.NumberSequenceKeypoint = { new = plain("NumberSequenceKeypoint") }
M.ColorSequence = { new = function(a, b) -- one colour, two colours or a list of keypoints; .Keypoints as in Roblox
	local list = if a.R then { { Time = 0, Value = a }, { Time = 1, Value = b or a } } else a
	return { __t = "ColorSequence", a, b, Keypoints = list }
end }
M.ColorSequenceKeypoint = { new = function(t, c) return { __t = "ColorSequenceKeypoint", t, c, Time = t, Value = c } end }
M.NumberRange = { new = plain("NumberRange") }
M.UDim = { new = plain("UDim") }
M.UDim2 = { new = plain("UDim2"), fromOffset = plain("UDim2"), fromScale = plain("UDim2") }
M.Random = { new = function(seed)
	local s = math.floor((seed or 1) % 2147483647) + 1
	return { NextInteger = function(self, a, b) return math.min(b, a + math.floor(self:NextNumber() * (b - a + 1))) end, NextNumber = function(self, a, b)
		s = (s * 16807) % 2147483647
		local u = s / 2147483647
		if a then return a + (b - a) * u end
		return u
	end }
end }
local enumMeta = { __index = function(t, k) local v = { __t = "EnumItem", Name = k, Value = 100 }; rawset(t, k, v); return v end }
M.Enum = setmetatable({}, { __index = function(t, k) local e = setmetatable({}, enumMeta); rawset(t, k, e); return e end })

---------------------------------------------------------------------------------------------- Instances
M.live = 0
M.created = 0
local Inst = {}
Inst.__index = function(o, k)
	if k == "Parent" then return rawget(o, "_parent") end
	if k == "WorldCFrame" then local p = rawget(o, "_parent") return if o.ClassName == "Attachment" and p then p.CFrame * rawget(o, "CFrame") else rawget(o, "CFrame") end
	if k == "WorldPosition" and o.ClassName == "Attachment" then return o.WorldCFrame.Position end
	if k == "Position" and rawget(o, "CFrame") then return rawget(o, "CFrame").Position end
	return Inst[k]
end
local function new(class)
	local o = setmetatable({ ClassName = class, Name = class, _children = {}, _attrs = {}, _destroyed = false }, Inst)
	M.created += 1
	M.live += 1
	if class == "Part" or class == "CornerWedgePart" or class == "WedgePart" or class == "MeshPart" then o.Size = v3(4, 1, 2); o.CFrame = cf(v3()); o.Transparency = 0 end
	if class == "Attachment" then o.CFrame = cf(v3()); o.Position = v3() end
	if class == "ParticleEmitter" then o.Enabled = true end
	return o
end
Inst.__newindex = function(o, k, v)
	if k == "Parent" then
		local old = rawget(o, "_parent")
		if old then
			for i, c in old._children do if c == o then table.remove(old._children, i) break end end
		end
		if v then table.insert(v._children, o) end
		rawset(o, "_parent", v)
		return
	end
	if k == "Position" and rawget(o, "CFrame") and o:IsA("BasePart") then -- as in Roblox: it moves the part. (Kept beside the CFrame, a part that was once given a Position never moved again, 31.12.2026)
		rawset(o, "CFrame", cf(v, rawget(o, "CFrame").r))
		return
	end
	rawset(o, k, v)
end
function Inst:IsA(c) return self.ClassName == c or (c == "BasePart" and (self.ClassName == "Part" or self.ClassName == "MeshPart" or self.ClassName == "CornerWedgePart" or self.ClassName == "WedgePart")) or c == "Instance" end
function Inst:FindFirstChild(n, deep)
	for _, c in self._children do if c.Name == n then return c end end
	if deep then for _, c in self._children do local f = c:FindFirstChild(n, true) if f then return f end end end
	return nil
end
function Inst:AddKeyframe(k) k.Parent = self end
function Inst:AddPose(p) p.Parent = self end
function Inst:AddSubPose(p) p.Parent = self end
function Inst:FindFirstChildOfClass(n) for _, c in self._children do if c.ClassName == n then return c end end return nil end
function Inst:WaitForChild(n) return self:FindFirstChild(n) end
function Inst:GetChildren() return table.clone(self._children) end
function Inst:GetDescendants()
	local out = {}
	local function walk(x) for _, c in x._children do table.insert(out, c); walk(c) end end
	walk(self)
	return out
end
function Inst:Clone()
	local map = {}
	local function copy(o)
		local c = new(o.ClassName)
		map[o] = c
		for k, v in o do if k ~= "_children" and k ~= "_parent" and k ~= "_attrs" and k ~= "_destroyed" then rawset(c, k, v) end end
		rawset(c, "_attrs", table.clone(o._attrs))
		for _, x in o._children do copy(x).Parent = c end
		return c
	end
	local out = copy(self)
	for _, c in map do for k, v in c do if k ~= "_children" and k ~= "_parent" and map[v] then rawset(c, k, map[v]) end end end -- joints point to the copies
	return out
end
function Inst:BulkMoveTo(list, frames) assert(#list == #frames, "BulkMoveTo: lists differ") for i, p in list do rawset(p, "CFrame", frames[i]) end end
function Inst:SetAttribute(k, v) self._attrs[k] = v end
function Inst:GetAttribute(k) return self._attrs[k] end
function Inst:GetPivot() return self.CFrame or cf(v3()) end
M.played = {} -- { name, id, volume } of every Sound:Play()
function Inst:Play() table.insert(M.played, { name = self.Name, id = self.SoundId, volume = self.Volume }) end
function Inst:Emit(n) self._emitted = (self._emitted or 0) + n end
function Inst:Destroy()
	if self._destroyed then return end
	for _, c in table.clone(self._children) do c:Destroy() end
	self._destroyed = true
	M.live -= 1
	self.Parent = nil
end
function Inst:GetFullName() return self.Name end
M.Instance = { new = function(class, parent) local o = new(class); if parent then o.Parent = parent end return o end }

---------------------------------------------------------------------------------------------- services
local heartbeat = {}
local render = {}
local function signal(list)
	return { Connect = function(_, fn)
		local c = { fn = fn, Connected = true }
		function c.Disconnect(self) self.Connected = false; for i, x in list do if x == self then table.remove(list, i) break end end end
		table.insert(list, c)
		return c
	end }
end
local workspace = new("Workspace")
workspace.CurrentCamera = new("Camera")
workspace.CurrentCamera.FieldOfView = 70
workspace.CurrentCamera.CFrame = cf(v3(0, 10, 20))
workspace.CurrentCamera.Focus = cf(v3(0, 4, 8)) -- where the player stands, as in Roblox
local services = {
	RunService = {
		Heartbeat = signal(heartbeat),
		BindToRenderStep = function(_, name, _, fn) render[name] = fn end,
		UnbindFromRenderStep = function(_, name) render[name] = nil end,
		IsServer = function() return false end,
		IsClient = function() return true end,
	},
	Debris = { AddItem = function() end },
	Workspace = workspace,
	Lighting = new("Lighting"),
	UserInputService = { TouchEnabled = false, KeyboardEnabled = true },
	ReplicatedStorage = new("ReplicatedStorage"),
	Players = new("Players"),
}
local player = new("Player")
local pgui = new("PlayerGui"); pgui.Name = "PlayerGui"; pgui.Parent = player
services.Players.LocalPlayer = player
function M.guiCount() return #pgui._children end
M.game = { GetService = function(_, n) return services[n] or new(n) end }
M.workspace = workspace

function M.step(dt)
	for _, c in table.clone(heartbeat) do c.fn(dt) end
	for _, fn in render do fn() end
end
function M.heartbeatCount() return #heartbeat end
function M.renderCount() local n = 0 for _ in render do n += 1 end return n end
function M.colorEffects() return #services.Lighting._children end

-- A fake R15 character with an Animator that has one playing track.
function M.character()
	local model = new("Model")
	model.Name = "Dummy"
	local root = new("Part"); root.Name = "HumanoidRootPart"; root.CFrame = cf(v3(0, 3, 0)); root.Parent = model
	root.AssemblyLinearVelocity = v3(0, 0, 0)
	local hand = new("Part"); hand.Name = "RightHand"; hand.CFrame = cf(v3(1.5, 3, -1)); hand.Parent = model
	local hum = new("Humanoid"); hum.HipHeight = 2.5; hum.RigType = M.Enum.HumanoidRigType.R15; hum.Parent = model
	local animator = new("Animator"); animator.Parent = hum
	local track = { Speed = 1, IsPlaying = true, AdjustSpeed = function(self, s) self.Speed = s end }
	animator.GetPlayingAnimationTracks = function() return { track } end
	model.Parent = workspace
	return model, root, track
end

-- A fake R6 character (classic blocks) with its six joints, standing with its feet at y = 0.
-- A model as the Studio importer leaves it: turned, moved and in another scale, to prove that Props finds its zero point by itself.
-- list = { { name, px, py, pz, sx, sy, sz }, ... }
function M.import(name, list)
	local rs = M.game:GetService("ReplicatedStorage")
	local folder = rs:FindFirstChild("VfxAssets") or new("Folder")
	folder.Name = "VfxAssets"; folder.Parent = rs
	local model = new("Model"); model.Name = name; model.Parent = folder
	local at, k = cf(v3(12, 40, -7)) * M.CFrame.Angles(0, 2.1, 0), 0.35
	for _, e in list do
		local p = new("MeshPart")
		p.Name = e[1]; p.CFrame = at * cf(v3(e[2], e[3], e[4]) * k); p.Size = v3(e[5], e[6], e[7]) * k; p.Transparency = 0
		local s = new("SurfaceAppearance"); s.ColorMap = if string.sub(e[1], 1, 4) == "Pic_" then "rbxassetid://test_" .. string.sub(e[1], 5) else ""; s.Parent = p
		p.Parent = model
	end
	return model
end
function M.characterR6()
	local model = new("Model"); model.Name = "DummyR6"
	local function part(name, x, y, sx, sy, sz) local p = new("Part"); p.Name = name; p.Size = v3(sx, sy, sz); p.CFrame = cf(v3(x, y, 0)); p.Color = M.Color3.new(.6, .6, .6); p.Material = M.Enum.Material.SmoothPlastic; p.Parent = model return p end
	local root = part("HumanoidRootPart", 0, 3, 2, 2, 1); root.Transparency = 1
	local torso = part("Torso", 0, 3, 2, 2, 1)
	local head = part("Head", 0, 4.6, 1.2, 1.2, 1.2)
	local ra, la = part("Right Arm", 1.5, 3, 1, 2, 1), part("Left Arm", -1.5, 3, 1, 2, 1)
	local rl, ll = part("Right Leg", .5, 1, 1, 2, 1), part("Left Leg", -.5, 1, 1, 2, 1)
	local function joint(name, a, b, c0, c1) local j = new("Motor6D"); j.Name = name; j.Part0 = a; j.Part1 = b; j.C0 = c0; j.C1 = c1; j.Parent = a end
	local q = math.pi / 2
	joint("RootJoint", root, torso, angles(-q, 0, math.pi), angles(-q, 0, math.pi))
	joint("Neck", torso, head, cf(v3(0, 1, 0)) * angles(-q, 0, math.pi), cf(v3(0, -.6, 0)) * angles(-q, 0, math.pi))
	joint("Right Shoulder", torso, ra, cf(v3(1, .5, 0)) * angles(0, q, 0), cf(v3(-.5, .5, 0)) * angles(0, q, 0))
	joint("Left Shoulder", torso, la, cf(v3(-1, .5, 0)) * angles(0, -q, 0), cf(v3(.5, .5, 0)) * angles(0, -q, 0))
	joint("Right Hip", torso, rl, cf(v3(1, -1, 0)) * angles(0, q, 0), cf(v3(.5, 1, 0)) * angles(0, q, 0))
	joint("Left Hip", torso, ll, cf(v3(-1, -1, 0)) * angles(0, -q, 0), cf(v3(-.5, 1, 0)) * angles(0, -q, 0))
	local hum = new("Humanoid"); hum.HipHeight = 0; hum.RigType = M.Enum.HumanoidRigType.R6; hum.Parent = model
	model.Parent = workspace
	return model, root
end

return M
