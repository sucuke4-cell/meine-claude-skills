-- What the film needs on top of the mock Roblox: services, a floor with walls, people with joints, a clock. Not Roblox.
local M = ...
local v3, CF = M.Vector3.new, M.CFrame
local W = { now = 1000, tagged = {}, boxes = {}, people = {}, said = {} }
M.Color3.fromHSV = function(h, s, v)
	local i, f = math.floor(h * 6), h * 6 % 1
	local a, b, c = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
	local r = ({ [0] = { v, c, a }, { b, v, a }, { a, v, c }, { a, b, v }, { c, a, v }, { v, a, b } })[i % 6]
	return M.Color3.new(r[1], r[2], r[3])
end
local function signal()
	local list = {}
	return { list = list, Connect = function(_, fn)
		local c = { fn = fn, Connected = true }
		function c.Disconnect(self) self.Connected = false; for i, x in list do if x == self then table.remove(list, i) break end end end
		table.insert(list, c)
		return c
	end }
end
W.signal = signal
local colorMeta = { __eq = function(a, b) return a.R == b.R and a.G == b.G and a.B == b.B end }
local function color(r, g, b)
	r, g, b = r or 0, g or 0, b or 0
	return setmetatable({ __t = "Color3", R = r, G = g, B = b, Lerp = function(a, c, t) return color(a.R + (c.R - a.R) * t, a.G + (c.G - a.G) * t, a.B + (c.B - a.B) * t) end, ToHSV = function() return 0, 0, 1 end }, colorMeta)
end
M.Color3.new = color
M.Color3.fromRGB = function(r, g, b) return color(r / 255, g / 255, b / 255) end
M.NumberRange = { new = function(a, b) return { __t = "NumberRange", a, b or a, Min = a, Max = b or a } end }
M.Enum.RenderPriority.Camera = { __t = "EnumItem", Name = "Camera", Value = 200 }
local ws = M.workspace
local function bad(x) return x ~= x or math.abs(x) > 1e6 end
rawset(ws, "BulkMoveTo", function(_, list, frames)
	assert(#list == #frames)
	for i, p in list do
		local f = frames[i]
		if bad(f.p.X) or bad(f.p.Y) or bad(f.p.Z) or bad(f.r[1]) then error("broken CFrame for " .. p.Name) end
		rawset(p, "CFrame", f)
	end
end)
rawset(ws, "GetServerTimeNow", function() return W.now end)
rawset(ws, "Raycast", function(_, from, way)
	local best, hit, normal = 1, nil, nil
	for _, b in W.boxes do -- solid boxes { min, max, part }
		local a, z, n = 0, 1, nil
		local ok = true
		for _, ax in { "X", "Y", "Z" } do
			local o, d = from[ax], way[ax]
			if math.abs(d) < 1e-9 then
				if o < b.lo[ax] or o > b.hi[ax] then ok = false break end
			else
				local p, q = (b.lo[ax] - o) / d, (b.hi[ax] - o) / d
				if p > q then p, q = q, p end
				if p > a then a = p; n = v3(if ax == "X" then -math.sign(d) else 0, if ax == "Y" then -math.sign(d) else 0, if ax == "Z" then -math.sign(d) else 0) end
				z = math.min(z, q)
			end
		end
		if ok and a <= z and n and a < best then best, hit, normal = a, b, n end
	end
	return if hit then { Position = from + way * best, Normal = normal, Material = hit.part.Material, Instance = hit.part } else nil
end)
function W.box(at, size, col, mat)
	local p = M.Instance.new("Part")
	p.Size, p.CFrame, p.Color, p.Material, p.Transparency = size, CF.new(at.X, at.Y, at.Z), col, mat, 0
	table.insert(W.boxes, { lo = at - size / 2, hi = at + size / 2, part = p })
	return p
end
W.box(v3(0, -5, 0), v3(400, 10, 400), M.Color3.fromRGB(128, 122, 120), M.Enum.Material.Slate).Name = "Floor"
local render = {}
local services = {
	MaterialService = { FindFirstChild = function() return true end }, -- the films show the surfaces
	RunService = { Heartbeat = signal(), PreRender = signal(), PreSimulation = signal(), Stepped = signal(), BindToRenderStep = function(_, n, _, fn) render[n] = fn end, UnbindFromRenderStep = function(_, n) render[n] = nil end, IsServer = function() return true end, IsClient = function() return true end },
	CollectionService = { GetTagged = function() return table.clone(W.tagged) end },
	Players = { GetPlayers = function() return W.people end, GetPlayerFromCharacter = function(_, m) for _, P in W.people do if P.Character == m then return P end end return nil end },
	AssetService = {},
	ContentProvider = { PreloadAsync = function() end },
	Lighting = M.game:GetService("Lighting"),
	Workspace = ws,
}
W.services = services
services.Lighting.ClockTime = 14
W.render = render
M.game = { GetService = function(_, n) return services[n] or M.Instance.new(n) end }

local function person(name, at, look, o)
	local m = M.Instance.new("Model"); m.Name = name
	local parts = {}
	local skin, shirt, legs = o.skin or M.Color3.fromRGB(233, 190, 150), o.shirt or M.Color3.fromRGB(64, 98, 190), o.legs or M.Color3.fromRGB(44, 48, 66)
	local function part(n, x, y, z, col)
		local p = M.Instance.new("Part"); p.Name = n; p.Size = v3(x, y, z); p.Color = col; p.Material = M.Enum.Material.SmoothPlastic; p.Transparency = 0; p.CFrame = CF.new(0, 0, 0); p.Parent = m
		parts[n] = p
		return p
	end
	local root = part("HumanoidRootPart", 2, 2, 1, skin); root.Transparency = 1; root.Anchored = false
	root.CFrame = CF.lookAt(at + v3(0, 3, 0), at + v3(0, 3, 0) + look)
	local joints = {}
	local function joint(n, a, b, c0, c1)
		local j = M.Instance.new("Motor6D"); j.Name = n; j.Part0 = parts[a]; j.Part1 = parts[b]; j.C0 = c0; j.C1 = c1; j.Transform = CF.identity; j.Parent = parts[b]
		table.insert(joints, j)
	end
	local function c(x, y) return CF.new(x, y, 0) end
	if o.r6 then
		local q = math.pi / 2
		part("Torso", 2, 2, 1, shirt); part("Head", 1.2, 1.2, 1.2, skin); part("Right Arm", 1, 2, 1, skin); part("Left Arm", 1, 2, 1, skin); part("Right Leg", 1, 2, 1, legs); part("Left Leg", 1, 2, 1, legs)
		local A = CF.Angles
		joint("RootJoint", "HumanoidRootPart", "Torso", A(-q, 0, math.pi), A(-q, 0, math.pi))
		joint("Neck", "Torso", "Head", c(0, 1) * A(-q, 0, math.pi), c(0, -.6) * A(-q, 0, math.pi))
		joint("Right Shoulder", "Torso", "Right Arm", c(1, .5) * A(0, q, 0), c(-.5, .5) * A(0, q, 0))
		joint("Left Shoulder", "Torso", "Left Arm", c(-1, .5) * A(0, -q, 0), c(.5, .5) * A(0, -q, 0))
		joint("Right Hip", "Torso", "Right Leg", c(1, -1) * A(0, q, 0), c(.5, 1) * A(0, q, 0))
		joint("Left Hip", "Torso", "Left Leg", c(-1, -1) * A(0, -q, 0), c(-.5, 1) * A(0, -q, 0))
	else
		part("LowerTorso", 1.9, .5, 1, legs); part("UpperTorso", 1.95, 1.6, 1, shirt); part("Head", 1.2, 1.2, 1.2, skin)
		joint("Root", "HumanoidRootPart", "LowerTorso", c(0, -1), c(0, -.2)); joint("Waist", "LowerTorso", "UpperTorso", c(0, .2), c(0, -.8)); joint("Neck", "UpperTorso", "Head", c(0, .8), c(0, -.6))
		for _, s in { { "Right", 1 }, { "Left", -1 } } do
			local n, k = s[1], s[2]
			part(n .. "UpperArm", .9, 1.2, .9, shirt); part(n .. "LowerArm", .85, 1.1, .85, skin); part(n .. "Hand", .85, .35, .85, skin)
			part(n .. "UpperLeg", .92, 1.25, .95, legs); part(n .. "LowerLeg", .9, 1.2, .92, legs); part(n .. "Foot", .92, .3, 1.05, M.Color3.fromRGB(30, 30, 34))
			joint(n .. "Shoulder", "UpperTorso", n .. "UpperArm", c(k, .56), c(-.47 * k, .39)); joint(n .. "Elbow", n .. "UpperArm", n .. "LowerArm", c(0, -.33), c(0, .26)); joint(n .. "Wrist", n .. "LowerArm", n .. "Hand", c(0, -.5), c(0, .125))
			joint(n .. "Hip", "LowerTorso", n .. "UpperLeg", c(.5 * k, -.2), c(0, .42)); joint(n .. "Knee", n .. "UpperLeg", n .. "LowerLeg", c(0, -.4), c(0, .38)); joint(n .. "Ankle", n .. "LowerLeg", n .. "Foot", c(0, -.55), c(0, .1))
		end
	end
	local face = {}
	if not o.r6 or true then
		for _, s in { -1, 1 } do local p = M.Instance.new("Part"); p.Name = "Eye"; p.Size = v3(.16, .26, .06); p.Color = M.Color3.new(.05, .05, .07); p.Material = M.Enum.Material.SmoothPlastic; p.Transparency = 0; p.CFrame = CF.new(0, 0, 0); p.Parent = m; table.insert(face, { p, CF.new(.26 * s, .08, -.6) }) end
	end
	local hum = M.Instance.new("Humanoid"); hum.Health = 1000; hum.MaxHealth = 1000; hum.MoveDirection = v3(0, 0, 0); hum.HipHeight = 2; hum.RigType = M.Enum.HumanoidRigType.R15; hum.Parent = m
	hum.TakeDamage = function(self, n) self.Health = math.max(0, self.Health - n); table.insert(W.said, { t = W.now, who = name, hurt = n }) end
	m.Parent = ws
	local P = { Name = name, Character = m, root = root, joints = joints, parts = parts, face = face, vel = nil, hum = hum }
	function P.solve(self)
		for _, j in self.joints do rawset(j.Part1, "CFrame", j.Part0.CFrame * j.C0 * j.Transform * j.C1:Inverse()) end
		local wear = m:FindFirstChild("Clothes")
		if wear then for _, p in wear:GetChildren() do local w = p:FindFirstChild("Weld") if w then rawset(p, "CFrame", w.Part0.CFrame * w.C0) end end
		else for _, f in self.face do f[1].CFrame = self.parts.Head.CFrame * f[2] end end
	end
	P:solve()
	return P
end
W.person = person
W.all = {}
function W.push(m, v)
	for _, P in W.all do if P.Character == m then P.vel = v end end
end
-- one frame: animation resets the joints, PreSimulation acts, bodies fly, PreRender draws, camera
function W.step(dt, camera)
	W.now += dt
	for _, P in W.all do
		P.root.AssemblyLinearVelocity = P.vel or v3(0, 0, 0)
		local t, A = W.now + #P.Name * 1.7, CF.Angles -- how everybody stands: breathes, shifts the weight, looks about
		local b, s = math.sin(t * 1.9), math.sin(t * .55)
		local pose = { Waist = A(.012 + .022 * b, .05 * s, .02 * s), Neck = A(-.02 * b, .1 * math.sin(t * .8) + .06 * math.sin(t * 1.7), 0), RightShoulder = A(.04 + .03 * b, 0, .07 + .012 * b), LeftShoulder = A(-.02 + .03 * math.sin(t * 1.9 - .3), 0, -.07 - .012 * b), RightElbow = A(.16 + .04 * math.sin(t * 1.9 - .5), 0, 0), LeftElbow = A(.2 + .04 * math.sin(t * 1.9 - .7), 0, 0) }
		for _, j in P.joints do j.Transform = if j.ClassName == "Motor6D" and pose[j.Name] then pose[j.Name] else CF.identity end
	end
	for _, c in table.clone(services.RunService.PreSimulation.list) do c.fn(dt) end
	for _, P in W.all do
		if P.vel and not P.root.Anchored then
			P.vel -= v3(0, 90 * dt, 0)
			local p = P.root.CFrame + P.vel * dt
			local low = if W.kerb and (math.abs(p.p.X) > 48.5 or p.p.Z < -43.5 or p.p.Z > 60.5) then 3.5 else 3 -- the pavement round the square is half a stud higher
			if p.p.Y < low - 0.3 or p.p.Y <= low and P.vel.Y < 0 then
				p = CF.new(0, low - p.p.Y, 0) * p
				P.vel = v3(P.vel.X * .8, 0, P.vel.Z * .8)
				if P.vel.Magnitude < 2 then P.vel = nil end
			end
			P.root.CFrame = p
		end
	end
	for _, c in table.clone(services.RunService.Heartbeat.list) do c.fn(dt) end
	if render.MoveKitLensFirst then render.MoveKitLensFirst() end
	for _, c in table.clone(services.RunService.PreRender.list) do c.fn(dt) end
	for _, P in W.all do P:solve() end
	ws.CurrentCamera.CFrame, ws.CurrentCamera.FieldOfView = camera, 70
	if render.MoveKitLensLast then render.MoveKitLensLast() end
end
return W
