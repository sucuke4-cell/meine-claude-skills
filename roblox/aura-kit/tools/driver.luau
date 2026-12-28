-- Plays the real server and client scripts of the aura in the imitation of Roblox and writes down every picture. Runs after the head of move-kit/tools/film.py. Not Roblox: Studio stays the judge.
local v3, CF, A, C = M.Vector3.new, M.CFrame, M.CFrame.Angles, M.Color3.fromRGB
local function sig() local s = W.signal() s.fire = function(...) for _, c in table.clone(s.list) do if c.Connected then c.fn(...) end end end
	s.Once = function(self, f) local c c = self:Connect(function(...) c:Disconnect() f(...) end) return c end return s end
-- ---- what the mock does not have: signals of attributes, tags, time, tasks, a screen
local Inst = getmetatable(M.workspace)
local attr = {}
Inst.SetAttribute = function(o, k, v) o._attrs[k] = v local s = attr[o] and attr[o][k] if s then s.fire() end end
Inst.GetAttributeChangedSignal = function(o, k) attr[o] = attr[o] or {} attr[o][k] = attr[o][k] or sig() return attr[o][k] end
local LIVE = {} -- how many instances of a kind were made and are still there
local make = M.Instance.new
env.Instance = { new = function(c)
	if c == "RemoteEvent" then
		local r = { ClassName = c, OnServerEvent = sig(), Name = c }
		r.FireServer = function(_, ...) r.OnServerEvent.fire(W.services.Players.LocalPlayer, ...) end
		return setmetatable(r, { __newindex = function(t, k, v) if k == "Parent" then W.store[t.Name] = t end rawset(t, k, v) end })
	end
	local o = make(c)
	if c == "TextButton" then rawset(o, "InputBegan", sig()) rawset(o, "InputEnded", sig()) rawset(o, "Activated", sig()) end
	return o
end }
local queue = {}
env.task = { wait = function() end, spawn = function(f, ...) f(...) end, defer = function(f, ...) f(...) end, delay = function(t, f) table.insert(queue, { W.now + t, f }) end }
env.os = { clock = function() return W.now end, time = os.time }
env.warn = function(...) say("WARN", ...) end
local tags, added, removed = {}, {}, {}
local function of(t, k) t[k] = t[k] or sig() return t[k] end
local CS = W.services.CollectionService
CS.AddTag = function(_, o, k) tags[k] = tags[k] or {} if not tags[k][o] then tags[k][o] = true of(added, k).fire(o) end end
CS.RemoveTag = function(_, o, k) if tags[k] and tags[k][o] then tags[k][o] = nil of(removed, k).fire(o) end end
CS.HasTag = function(_, o, k) return tags[k] ~= nil and tags[k][o] == true end
CS.GetTagged = function(_, k) local l = {} for o in tags[k] or {} do table.insert(l, o) end return l end
CS.GetInstanceAddedSignal = function(_, k) return of(added, k) end
CS.GetInstanceRemovedSignal = function(_, k) return of(removed, k) end
W.store = { MoveKit = node("MoveKit"), AuraKit = node("AuraKit"), MoveKit_Shapes = { GetChildren = function() return {} end } }
W.services.ReplicatedStorage = { FindFirstChild = function(_, n) return W.store[n] end, WaitForChild = function(_, n) return assert(W.store[n], n) end }
rawset(node("AuraKit"), "Parent", W.services.ReplicatedStorage)
local UI = { PreferredInput = M.Enum.PreferredInput.KeyboardAndMouse, InputBegan = sig(), InputEnded = sig(), changed = sig(), JumpRequest = sig() }
UI.GetPropertyChangedSignal = function() return UI.changed end
W.services.UserInputService = UI
W.services.TweenService = { Create = function() return { Play = function() end } end }
env.TweenInfo = { new = function() return {} end } local function dim(a, b, c, d) return { X = { Scale = a or 0, Offset = b or 0 }, Y = { Scale = c or 0, Offset = d or 0 } } end
env.UDim2, env.UDim = { new = dim, fromScale = function(x, y) return dim(x, 0, y, 0) end, fromOffset = function(x, y) return dim(0, x, 0, y) end }, M.UDim
local Pl = W.services.Players
Pl.PlayerAdded, Pl.PlayerRemoving = sig(), sig()
W.services.RunService.IsClient = function() return true end
W.services.RunService.IsServer = function() return true end
local gui = M.Instance.new("Folder") gui.Parent = M.workspace -- PlayerGui

local play = req(node("PLAY"))
W.services.Lighting.ClockTime = if play.day then 13 else 0
local set = if SOURCES.SET and play.set ~= false then req(node("SET")).build(M.workspace) else nil
-- ---- people
local all, names = {}, {}
local function person(o)
	local P = W.person(o.name, v3(0, 0, 0), v3(0, 0, -1), { r6 = o.r6, shirt = o.shirt })
	local k = o.size or 1
	if k ~= 1 then
		for _, p in P.parts do p.Size = p.Size * k end
		for _, j in P.joints do j.C0 = j.C0 - j.C0.Position + j.C0.Position * k j.C1 = j.C1 - j.C1.Position + j.C1.Position * k end
		for _, f in P.face do f[1].Size *= k f[2] = f[2] - f[2].Position + f[2].Position * k end
	end
	P.hum.HipHeight = 2 * k P.hum.RigType = if o.r6 then M.Enum.HumanoidRigType.R6 else M.Enum.HumanoidRigType.R15 P.hum.Died = sig()
	rawset(P.Character, "ChildAdded", sig())
	P.def, P.phase, P.pace, P.tall, P.air = o, 0, 0, 3 * k, 0
	P.WaitForChild = function() return gui end P.CharacterAdded = sig()
	if o.look then kit.Doll.dress(P.Character, o.look) for _, f in P.face do f[1]:Destroy() end end
	table.insert(all, P) names[o.name] = P
	if o.player ~= false then table.insert(W.people, P) end
	return P
end
for _, o in play.people do person(o) end
Pl.LocalPlayer = names[play.me or play.people[1].name]
local function script(name) local f = assert(loadstring(SOURCES[name], name)) setfenv(f, env) f() end
local Kit = req(node("AuraKit"))
kit.Acting.poses.aura_run = req(node("RUN"))
if not TESTS_ONLY and not play.scene then Kit.settings.scene = false end -- plays with a camera of their own
if play.setup then play.setup(Kit, names) end
script("SERVER") script("CLIENT")
kit.Pictures.use(PICTURES) -- the film has every picture
local wish = W.store.AuraKit_Wish

-- ---- one step of the world: animation, act, physics, camera, draw
local Run = W.services.RunService
local FPS = 30 local dt = 1 / FPS
local t = 0
local cycle = (kit.Acting.poses.aura_run.count - 1) / 30
local function place(P)
	if P.gone then return end
	local at, yaw = P.def.path(t, P)
	local at2 = P.def.path(t + dt, P)
	P.vel = (at2 - at) / dt
	P.root.CFrame = CF.new(at.X, at.Y + P.tall, at.Z) * A(0, math.rad(yaw or 0), 0)
	rawset(P.root, "AssemblyLinearVelocity", P.vel)
	local flat = v3(P.vel.X, 0, P.vel.Z).Magnitude
	P.air = if at.Y > 0.05 + (P.def.floor and P.def.floor(t) or 0) then math.min(1, P.air + dt * 9) else math.max(0, P.air - dt * 9)
	P.pace += ((if flat > 1.5 then 1 else 0) - P.pace) * (1 - math.exp(-dt * 11))
	P.phase = (P.phase + dt * 1.15) % cycle
	local w = W.now + #P.Name * 1.7
	local b, s = math.sin(w * 1.9), math.sin(w * .55)
	local pose = { Waist = A(.012 + .022 * b, .05 * s, .02 * s), Neck = A(-.02 * b, .1 * math.sin(w * .8), 0), RightShoulder = A(.04 + .03 * b, 0, .07), LeftShoulder = A(-.02 + .03 * math.sin(w * 1.9 - .3), 0, -.07), RightElbow = A(.16, 0, 0), LeftElbow = A(.2, 0, 0) }
	for _, j in P.joints do j.Transform = pose[j.Name] or CF.identity end
	if P.pace > 0.02 then local q = kit.Acting.at("aura_run", P.phase) q.weight, q.grab, q.mood = P.pace * (1 - P.air), nil, nil kit.Acting.apply(P.Character, q) end
	if P.air > 0.02 then
		local up = math.clamp(P.vel.Y / 40, -1, 1)
		kit.Acting.apply(P.Character, { weight = P.air, lean = 8, turn = 0, nod = 0, y = 0, ra = { 30 + 90 * math.max(0, up), 28 - 20 * up, 20 }, la = { 10 + 90 * math.max(0, up), 34 - 20 * up, 24 }, rl = { 40, 4, 62 }, ll = { -6, 4, 34 } })
	end
end
local function step(cam, fov)
	W.now += dt
	for i = #queue, 1, -1 do if queue[i][1] <= W.now then local f = queue[i][2] table.remove(queue, i) f() end end
	for _, P in all do place(P) end
	for _, c in table.clone(Run.PreSimulation.list) do c.fn(dt) end
	for _, P in all do if not P.gone then P:solve() end end
	for _, c in table.clone(Run.Heartbeat.list) do c.fn(dt) end
	local C1 = M.workspace.CurrentCamera -- the order of Roblox: Lens takes its shaking off (199), the camera moves (200), Lens shakes (201)
	if W.render.MoveKitLensFirst then W.render.MoveKitLensFirst() end
	if C1.CameraType ~= M.Enum.CameraType.Scriptable then C1.CFrame, C1.FieldOfView = cam, fov end
	if W.render.AuraScene then W.render.AuraScene() end
	if W.render.MoveKitLensLast then W.render.MoveKitLensLast() end
	for _, c in table.clone(Run.PreRender.list) do c.fn(dt) end
	for _, P in all do if not P.gone then P:solve() end end
end
local function key(down) (if down then UI.InputBegan else UI.InputEnded).fire({ KeyCode = M.Enum.KeyCode.G, UserInputType = M.Enum.UserInputType.Keyboard }, false) end
local function ask(P, level) if P == Pl.LocalPlayer and level == "key" then key(true) key(false) elseif P.def.player == false then Kit.Judge.set(P.Character, level) else wish.OnServerEvent.fire(P, level) end end

if TESTS_ONLY then
	loadstring(TESTS_ONLY, "tests")()({ M = M, W = W, Kit = Kit, mk = kit, step = step, dt = dt, all = all, names = names, Pl = Pl, UI = UI, CS = CS, wish = wish, key = key, person = person, say = say, script = script, env = env, sig = sig, home = names.Me and names.Me.def.path, clock = function(x) t = x or t return t end, removed = removed })
	return
end

-- ---- writing down
local function n(x) return string.format("%.3f", x) end
local function val(v) if type(v) == "number" then return n(v) elseif type(v) == "boolean" then return tostring(v) elseif type(v) == "string" then return '"' .. v .. '"' end
	if v.__t == "Color3" then return "[" .. n(v.R) .. "," .. n(v.G) .. "," .. n(v.B) .. "]" elseif v.__t == "Vector3" then return "[" .. n(v.X) .. "," .. n(v.Y) .. "," .. n(v.Z) .. "]" elseif v.__t == "Vector2" then return "[" .. n(v.X) .. "," .. n(v.Y) .. "]" elseif v.__t == "EnumItem" then return '"' .. v.Name .. '"' end
	local o = {} local list = if #v == 1 and type(v[1]) == "table" and not v[1].__t then v[1] else v
	for _, x in ipairs(list) do table.insert(o, val(x)) end return "[" .. table.concat(o, ",") .. "]" end
local function mat(c) local r = c.r return table.concat({ n(c.p.X), n(c.p.Y), n(c.p.Z), n(r[1]), n(r[2]), n(r[3]), n(r[4]), n(r[5]), n(r[6]), n(r[7]), n(r[8]), n(r[9]) }, ",") end
local ids, count, props = {}, 0, {}
local function id(o) if not ids[o] then count += 1; ids[o] = count end return ids[o] end
local function solid(o, out, black) local s, c, f = o.Size, if black then C(4, 4, 10) else o.Color, o.CFrame if (o.Transparency or 0) > .985 or f.p.Y < -900 then return end
	if f.p.X ~= f.p.X then error("broken place of " .. o.Name) end
	local k = if o.Name:sub(1, 1) == "@" then o.Name elseif o.ClassName == "WedgePart" then "WedgePart" else (rawget(o, "Shape") and o.Shape.Name or "Block")
	table.insert(out, "[" .. id(o) .. ',"' .. k .. '",' .. mat(f) .. "," .. n(s.X) .. "," .. n(s.Y) .. "," .. n(s.Z) .. "," .. n(c.R) .. "," .. n(c.G) .. "," .. n(c.B) .. "," .. n(o.Transparency or 0) .. ',"' .. (if black then "SmoothPlastic" else o.Material.Name) .. '","' .. (rawget(o, "MaterialVariant") or "") .. '"]') end
local KEYS = { "LightInfluence", "Texture", "Color", "Size", "Transparency", "Lifetime", "Speed", "SpreadAngle", "Drag", "Acceleration", "Rotation", "RotSpeed", "ZOffset", "LightEmission", "Brightness", "Orientation", "Squash", "EmissionDirection", "Shape", "ShapeStyle", "ShapeInOut", "FlipbookLayout", "FlipbookMode", "FlipbookFramerate", "FlipbookStartRandom", "Radial" }
local glass = {}
if set then
	local out, lamps = {}, {}
	for _, o in set:GetDescendants() do if o.ClassName == "PointLight" then glass[o.Parent] = true local p, c = o.Parent.CFrame.p, o.Color table.insert(lamps, "[" .. table.concat({ n(p.X), n(p.Y), n(p.Z), n(c.R), n(c.G), n(c.B), n(o.Brightness), n(o.Range) }, ",") .. "]") end end
	for _, o in set:GetDescendants() do if o:IsA("BasePart") and not glass[o] then solid(o, out) end end
	say('S {"p":[' .. table.concat(out, ",") .. '],"l":[' .. table.concat(lamps, ",") .. "]}")
end
Kit.Ear.heard = function(name, at, loud, speed) say(string.format('N ["%s",%.3f,%.2f,%.2f,%.2f,%.3f,%.3f]', name, t, at.X, at.Y, at.Z, loud, speed)) end
math.randomseed(7)
say("I " .. n(play.length) .. " " .. n(play.length))
local accum, dust, peak, alive, load = {}, 0, { parts = 0, beams = 0, lamps = 0, emitters = 0, alive = 0 }, {}, {}
local events, shotnow = table.clone(play.events), 0
local cam, fov, shot = play.camera(0, names, Kit)
for f = 0, math.floor(play.length * FPS) do
	t = f * dt
	for i = #events, 1, -1 do if t >= events[i][1] then local e = events[i] table.remove(events, i) if type(e[2]) == "function" then e[2](Kit, names) else ask(names[e[2]], e[3]) end end end
	cam, fov, shot = play.camera(t, names, Kit)
	step(cam, fov)
	local out, beams, lamps = {}, {}, {}
	for g in glass do solid(g, out) end
	local list = {}
	local film = Kit.Scene.on()
	local black = film and film.shade.Enabled
	for _, P in all do if not P.gone then for _, o in P.Character:GetDescendants() do if o:IsA("BasePart") then if not (P.hidden) then solid(o, out, black and P == Pl.LocalPlayer) end elseif o.ClassName == "ParticleEmitter" then table.insert(list, { o, P }) end end end end
	local base, on = #out, 0
	local live = M.workspace:FindFirstChild("MoveKit_Live")
	for _, o in if live then live:GetDescendants() else {} do
		if o.ClassName == "Beam" and o.Enabled ~= false then
			table.insert(beams, "[" .. id(o) .. "," .. val(o.Texture) .. ",[" .. mat(o.Attachment0.CFrame) .. "],[" .. mat(o.Attachment1.CFrame) .. "]," .. n(o.Width0) .. "," .. n(o.Width1) .. "," .. val(o.Color[1]) .. ",[[0," .. n(o.Transparency[1]) .. "],[1," .. n(o.Transparency[2]) .. "]]," .. (if o.FaceCamera then "true" else "false") .. "," .. n(o.LightEmission) .. "," .. n(o.Brightness) .. "," .. n(o.ZOffset) .. "]")
		elseif o.ClassName == "PointLight" and o.Enabled then table.insert(lamps, "[" .. n(o.Parent.CFrame.p.X) .. "," .. n(o.Parent.CFrame.p.Y) .. "," .. n(o.Parent.CFrame.p.Z) .. "," .. n(o.Color.R) .. "," .. n(o.Color.G) .. "," .. n(o.Color.B) .. "," .. n(o.Brightness) .. "," .. n(o.Range) .. "]")
		elseif o.ClassName == "ParticleEmitter" then table.insert(list, { o })
		elseif o:IsA("BasePart") and o.Name ~= "Host" and o.Name ~= "Voices" then solid(o, out) end
	end
	for _, q in list do
		local o, P = q[1], q[2]
		local e = o._emitted or 0
		if o.Enabled then on += 1 accum[o] = (accum[o] or 0) + o.Rate * dt; local k = math.floor(accum[o]); accum[o] -= k; e += k end
		if e > 0 then
			local p = {} for _, k in KEYS do local v = rawget(o, k) if v ~= nil then table.insert(p, '"' .. k .. '":' .. val(v)) end end
			local text = table.concat(p, ",")
			if not props[text] then count += 1 props[text] = count say("P " .. count .. " {" .. text .. "}") end
			rawset(o, "_emitted", 0) dust += e
			local at = o.Parent local seat = at.ClassName == "Attachment"
			local cf = if seat then at.Parent.CFrame * at.CFrame else at.CFrame
			local carry = if P then P.vel * (rawget(o, "VelocityInheritance") or 0) else nil
			say("E [" .. id(o) .. "," .. n(t) .. "," .. e .. ",[" .. mat(cf) .. "]," .. (if seat then "[0,0,0]" else val(at.Size)) .. "," .. props[text] .. (if carry and carry.Magnitude > 0.01 then "," .. val(carry) else "") .. "]")
			table.insert(alive, { t + (o.Lifetime.Min + o.Lifetime.Max) / 2, e })
		end
	end
	local now = 0 for i = #alive, 1, -1 do if alive[i][1] < t then alive[i] = alive[#alive] alive[#alive] = nil else now += alive[i][2] end end
	for k, v in { parts = #out - base, beams = #beams, lamps = #lamps, emitters = on, alive = now } do peak[k] = math.max(peak[k], v) end
	if f % 15 == 0 then table.insert(load, now) end
	for m, w in Kit.worn do local p = w.root.Position for name, h in w.hums do say(string.format('H ["%s%s","%s",%d,%.2f,%.2f,%.2f,%.4f,%.4f]', m.Name, name, name, f, p.X, p.Y, p.Z, h.loud, h.speed)) end end
	say('F {"p":[' .. table.concat(out, ",") .. '],"b":[' .. table.concat(beams, ",") .. '],"l":[' .. table.concat(lamps, ",") .. '],"cam":[0,0,0,1,0,0,0,1,0,0,0,1,70],"post":null}')
	local c = M.workspace.CurrentCamera
	local post, flash, bar, blur, far = "null", "[0,1,1,1]", 0, 0, 30
	if film then -- what the scene does to the picture
		local q, g, d = film.color, film.screen, film.depth
		post = "[" .. table.concat({ n(q.Brightness), n(q.Contrast), n(q.Saturation), n(q.TintColor.R), n(q.TintColor.G), n(q.TintColor.B) }, ",") .. "]"
		local w = 1 - g.white.BackgroundTransparency
		flash = if g.black.BackgroundTransparency == 0 then "[1,0,0,0]" elseif w > 0 then "[" .. n(w) .. ",0.89,0.93,1]" else flash
		bar = g.top.Size.Y.Scale
		if d.Enabled then blur, far = d.FarIntensity, d.FocusDistance end
		shot = 100 * film.level + film.shot
	end
	say('V {"t":' .. n(t) .. ',"shot":' .. shot .. ',"v":[' .. mat(c.CFrame) .. "," .. n(c.FieldOfView) .. "," .. n(blur) .. "," .. n(far) .. '],"x":{"post":' .. post .. ',"pace":1,"sun":1,"flash":' .. flash .. ',"bar":' .. n(bar) .. "}}")
end
say(string.format("D most at once: parts %d, beams %d, lamps %d, emitters on %d, particles alive %d", peak.parts, peak.beams, peak.lamps, peak.emitters, peak.alive) .. " | alive every half second " .. table.concat(load, " "))
