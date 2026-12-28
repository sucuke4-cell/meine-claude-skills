-- Film driver: plays a scene in the imitation of Roblox and writes down every picture. Runs after the head of move-kit/tools/film.py. Not Roblox: Studio stays the judge.
local v3, C = M.Vector3.new, M.Color3.fromRGB
kit.Voice.heard = nil
M.game:GetService("Lighting").GetChildren = M.game:GetService("Lighting").GetChildren or function() return {} end
local Studio = req(node("CutsceneStudio"))
local SceneKit = req(node("SceneKit"))
local Vfx = if SOURCES.VfxKit then req(node("VfxKit")) else nil
if Vfx then
	for name in Vfx.Textures.ids do Vfx.Textures.ids[name] = name end -- the film has every picture
	for path in SOURCES do local e = path:match("^Effects/(%w+)$") if e then Vfx.register(e, req(node(path))) end end
end
Studio.setup({ MoveKit = kit, SceneKit = SceneKit, VfxKit = Vfx })
local scene = req(node("SCENE"))
local set = if SOURCES.SET then req(node("SET")) else nil
local place = set and set.build(M.workspace)
local function n(x) return string.format("%.3f", x) end
local function val(v) if type(v) == "number" then return n(v) elseif type(v) == "boolean" then return tostring(v) elseif type(v) == "string" then return '"' .. v .. '"' end
	if v.__t == "Color3" then return "[" .. n(v.R) .. "," .. n(v.G) .. "," .. n(v.B) .. "]" elseif v.__t == "Vector3" then return "[" .. n(v.X) .. "," .. n(v.Y) .. "," .. n(v.Z) .. "]" elseif v.__t == "Vector2" then return "[" .. n(v.X) .. "," .. n(v.Y) .. "]" elseif v.__t == "EnumItem" then return '"' .. v.Name .. '"' end
	local o = {} local list = if #v == 1 and type(v[1]) == "table" and not v[1].__t then v[1] else v
	for _, x in ipairs(list) do table.insert(o, val(x)) end return "[" .. table.concat(o, ",") .. "]" end
local function mat(c) local r = c.r return table.concat({ n(c.p.X), n(c.p.Y), n(c.p.Z), n(r[1]), n(r[2]), n(r[3]), n(r[4]), n(r[5]), n(r[6]), n(r[7]), n(r[8]), n(r[9]) }, ",") end
local ids, count, props = {}, 0, {}
local function id(o) if not ids[o] then count += 1; ids[o] = count end return ids[o] end
local function solid(o, out) local s, c, f = o.Size, o.Color, o.CFrame if (o.Transparency or 0) > .985 or f.p.Y < -900 then return end
	if f.p.X ~= f.p.X then error("broken place of " .. o.Name) end
	local k = if o.Name:sub(1, 1) == "@" then o.Name elseif o.ClassName == "WedgePart" then "WedgePart" else (rawget(o, "Shape") and o.Shape.Name or "Block")
	table.insert(out, "[" .. id(o) .. ',"' .. k .. '",' .. mat(f) .. "," .. n(s.X) .. "," .. n(s.Y) .. "," .. n(s.Z) .. "," .. n(c.R) .. "," .. n(c.G) .. "," .. n(c.B) .. "," .. n(o.Transparency or 0) .. ',"' .. o.Material.Name .. '","' .. (rawget(o, "MaterialVariant") or "") .. '"]') end
local KEYS = { "LightInfluence", "Texture", "Color", "Size", "Transparency", "Lifetime", "Speed", "SpreadAngle", "Drag", "Acceleration", "Rotation", "RotSpeed", "ZOffset", "LightEmission", "Brightness", "Orientation", "Squash", "EmissionDirection", "Shape", "ShapeStyle", "ShapeInOut", "FlipbookLayout", "FlipbookMode", "FlipbookFramerate", "FlipbookStartRandom", "Radial" }
local glass = {}
if place then
	local out, lamps = {}, {}
	for _, o in place:GetDescendants() do
		if o.ClassName == "PointLight" then
			glass[o.Parent] = true
			local p, c = o.Parent.CFrame.p, o.Color
			table.insert(lamps, "[" .. table.concat({ n(p.X), n(p.Y), n(p.Z), n(c.R), n(c.G), n(c.B), n(o.Brightness), n(o.Range) }, ",") .. "]")
		end
	end
	for _, o in place:GetDescendants() do if o:IsA("BasePart") and not glass[o] then solid(o, out) end end
	say('S {"p":[' .. table.concat(out, ",") .. '],"l":[' .. table.concat(lamps, ",") .. "]}")
end
local people = {}
local show = Studio.Show.new(scene, { place = place, figure = function(name)
	local P = W.person(name, v3(0, 0, 0), v3(0, 0, -1), {})
	for _, f in P.face do f[1]:Destroy() end
	table.insert(people, P)
	return P.Character
end })
if Vfx then for _, a in show.cast do local h = a.model:FindFirstChildOfClass("Humanoid") if h then h.HipHeight = a.body.high - a.body.root.Size.Y / 2; h.RigType = M.Enum.HumanoidRigType.R15 end end end
local FPS = 30
local spec = show:spec(nil, true)
local flashes, bars = spec.flashes, spec.bars
spec.flashes, spec.bars = nil, nil
local sc = SceneKit.Scene.new(spec)
local Ease = SceneKit.Ease
local clock = show.clock
say("I " .. n(clock.long) .. " " .. n(scene.length))
for _, i in SceneKit.Check.run(sc) do say("C " .. i.level .. " " .. n(i.at) .. " " .. i.text) end
local function wear() for _, P in people do local f = P.Character:FindFirstChild("Clothes") if f then for _, p in f:GetChildren() do local w = p:FindFirstChild("Weld") if w then rawset(p, "CFrame", w.Part0.CFrame * w.C0) end end end end end
-- things of VfxKit, if the scene uses it: they live in their own folder and step with the clock
local function extra() local f = M.workspace:FindFirstChild("VfxKit_Live") return if f then f:GetDescendants() else {} end
local function wcf(o) return if o.ClassName == "Attachment" then wcf(o.Parent) * o.CFrame elseif o.Name == "Host" then M.CFrame.new(0, 0, 0) * o.CFrame else o.CFrame end
local function along(seq, k) local p = seq.Keypoints for i = 2, #p do if k <= p[i].Time then local a, b = p[i - 1], p[i] return a.Value, b.Value, (k - a.Time) / math.max(1e-6, b.Time - a.Time) end end return p[#p].Value, p[#p].Value, 0 end
local function clear(seq, k) for i = 2, #seq do if k <= seq[i][1] then local a, b = seq[i - 1], seq[i] return a[2] + (b[2] - a[2]) * (k - a[1]) / math.max(1e-6, b[1] - a[1]) end end return seq[#seq][2] end
local function bent(o, s, out) -- a curved beam is drawn as straight pieces, like Roblox does with Segments
	local A, B = wcf(o.Attachment0), wcf(o.Attachment1)
	local p0, p3 = A.Position, B.Position
	local p1, p2 = p0 + A.RightVector * (o.CurveSize0 or 0), p3 - B.RightVector * (o.CurveSize1 or 0)
	local N, shift = math.max(1, o.Segments), -(o.TextureSpeed or 0) * s
	local T = o.Transparency
	local function tr(k) if type(T[1]) == "number" then return if T[2] then T[1] + (T[2] - T[1]) * k else T[1] end local l = if T[1].Time then T else T[1] local q = {} for i, x in ipairs(l) do q[i] = { x.Time or x[1], x.Value or x[2] } end return clear(q, k) end
	local function way(k) local q = 1 - k local g = (p1 - p0) * (q * q) + (p2 - p1) * (2 * q * k) + (p3 - p2) * (k * k) return if g.Magnitude > 1e-4 then g.Unit else (p3 - p0).Unit end
	local function at(k) local q = 1 - k return p0 * (q * q * q) + p1 * (3 * q * q * k) + p2 * (3 * q * k * k) + p3 * (k * k * k) end
	for i = 1, N do
		local a, b = (i - 1) / N, i / N
		local x, y, k = along(o.Color, (a + b) / 2)
		local U, V = A.UpVector:Lerp(B.UpVector, a), A.UpVector:Lerp(B.UpVector, b)
		local pa, pb = at(a), at(b)
		if (pb - pa).Magnitude > 0.02 then
			local function frame(p, u, k) local X = way(k) return M.CFrame.fromMatrix(p, X, (u - X * u:Dot(X)).Unit) end
			local w0, w1 = o.Width0 + (o.Width1 - o.Width0) * a, o.Width0 + (o.Width1 - o.Width0) * b
			table.insert(out, "[" .. (id(o) * 100 + i) .. "," .. val(o.Texture) .. ",[" .. mat(frame(pa, U, a)) .. "],[" .. mat(frame(pb, V, b)) .. "]," .. n(w0) .. "," .. n(w1) .. "," .. val(x:Lerp(y, k)) .. ",[[0," .. n(tr(a)) .. "],[1," .. n(tr(b)) .. "]]," .. (if o.FaceCamera then "true" else "false") .. "," .. n(o.LightEmission) .. "," .. n(o.Brightness or 1) .. "," .. n(o.ZOffset or 0) .. ',0,0,' .. n(shift + a) .. "," .. n(b - a) .. "," .. val(way(a)) .. "," .. val(way(b)) .. "]")
		end
	end
end
-- the story, 30 pictures a second
local accum, peak, beamsPeak, dust = {}, 0, 0, 0
local dt = 1 / FPS
if DUMP then
	for f = 0, math.floor(scene.length * FPS) do
		local s = f * dt
		W.now += dt
		show:draw(s)
		if Vfx then for _, c in table.clone(M.game:GetService("RunService").Heartbeat.list) do c.fn(dt) end end
		kit.Doll.step(if f == 0 then 0 else dt)
		wear()
		local out, beams, lamps = {}, {}, {}
		for _, P in people do for _, o in P.Character:GetDescendants() do if o:IsA("BasePart") then solid(o, out) end end end
		for g in glass do solid(g, out) end
		local before = #out
		local everything = show.folder:GetDescendants()
		for _, x in extra() do table.insert(everything, x) end
		for _, o in everything do
			if o.ClassName == "Beam" and o.Enabled ~= false and ((o.CurveSize0 or 0) ~= 0 or (o.CurveSize1 or 0) ~= 0 or (o.TextureSpeed or 0) ~= 0 or #o.Color.Keypoints > 1) then bent(o, s, beams)
			elseif o.ClassName == "Beam" and o.Enabled ~= false then
				table.insert(beams, "[" .. id(o) .. "," .. val(o.Texture) .. ",[" .. mat(wcf(o.Attachment0)) .. "],[" .. mat(wcf(o.Attachment1)) .. "]," .. n(o.Width0) .. "," .. n(o.Width1) .. "," .. val(o.Color[1]) .. ",[[0," .. n(o.Transparency[1]) .. "],[1," .. n(o.Transparency[2]) .. "]]," .. (if o.FaceCamera then "true" else "false") .. "," .. n(o.LightEmission) .. "," .. n(o.Brightness) .. "," .. n(o.ZOffset) .. "]")
			elseif o.ClassName == "PointLight" and o.Enabled then table.insert(lamps, "[" .. n(o.Parent.CFrame.p.X) .. "," .. n(o.Parent.CFrame.p.Y) .. "," .. n(o.Parent.CFrame.p.Z) .. "," .. n(o.Color.R) .. "," .. n(o.Color.G) .. "," .. n(o.Color.B) .. "," .. n(o.Brightness) .. "," .. n(o.Range) .. "]")
			elseif o.ClassName == "ParticleEmitter" then
				local e = o._emitted or 0
				if o.Enabled then accum[o] = (accum[o] or 0) + o.Rate * dt; local k = math.floor(accum[o]); accum[o] -= k; e += k end
				if e > 0 then
					if not props[o] then local p = {} for _, k in KEYS do local v = rawget(o, k) if v ~= nil then table.insert(p, '"' .. k .. '":' .. val(v)) end end count += 1 props[o] = count; say("P " .. count .. " {" .. table.concat(p, ",") .. "}") end
					rawset(o, "_emitted", 0); dust += e
					say("E [" .. id(o) .. "," .. n(s) .. "," .. e .. ",[" .. mat(o.Parent.CFrame) .. "]," .. val(o.Parent.Size) .. "," .. props[o] .. "]")
				end
			elseif o:IsA("BasePart") and o.Name ~= "Host" and (o.Parent == show.folder or o.Parent.ClassName == "Model" and o.Parent.Parent.Name == "VfxKit_Live") then solid(o, out) end
		end
		peak, beamsPeak = math.max(peak, #out - before), math.max(beamsPeak, #beams)
		say('F {"p":[' .. table.concat(out, ",") .. '],"b":[' .. table.concat(beams, ",") .. '],"l":[' .. table.concat(lamps, ",") .. '],"cam":[0,0,0,1,0,0,0,1,0,0,0,1,70],"post":null}')
	end
	say("D parts " .. peak .. " beams " .. beamsPeak .. " particles " .. dust)
end
-- the camera, one line for every picture on the screen
local Lighting = M.game:GetService("Lighting")
local L0, F0 = 1.6, 1
sc:_take()
sc.state = "hold"
local far = {}
for f = 0, math.floor(clock.long * FPS) do
	local t = math.min(f * dt, clock.long)
	local s = clock:toStory(t)
	show.t = s
	for _, a in show.cast do Studio.Show.person(show, a, s) end
	sc:_draw(t, 0)
	local cam = M.workspace.CurrentCamera
	local _, shot = sc:shotAt(t)
	local k, tone = 0, M.Color3.new(1, 1, 1)
	for _, q in flashes or {} do local a = q.power * Ease.window(t, q.at, q.at + q.len, math.min(0.03, q.len * 0.2), q.len * 0.75) if a > k then k = a; tone = q.color or tone end end
	local fx = Lighting:FindFirstChild("SceneColor")
	local post = if fx then "[" .. n(fx.Brightness) .. "," .. n(fx.Contrast) .. "," .. n(fx.Saturation) .. "," .. n(fx.TintColor.R) .. "," .. n(fx.TintColor.G) .. "," .. n(fx.TintColor.B) .. "]" else "null"
	local town = {}
	if scene.lamps then for i, l in show.lamps do town[i] = n(scene.lamps(s, i, l.at, show)) end end
	local sky = if scene.sky then scene.sky(s, show) else nil
	say('V {"t":' .. n(s) .. ',"shot":' .. shot .. ',"v":[' .. mat(cam.CFrame) .. "," .. n(cam.FieldOfView) .. "," .. n((show.blur or 0)) .. "," .. n(show.focus or 30) .. '],"x":{"post":' .. post .. ',"pace":' .. n(clock:speed(t)) .. (if scene.rain then ',"rain":' .. n(scene.rain(s)) else "") .. ',"sun":' .. n((sc.look and sc.look.shown.Lighting and sc.look.shown.Lighting.Brightness or L0) / L0) .. ',"flash":[' .. n(k) .. "," .. n(tone.R) .. "," .. n(tone.G) .. "," .. n(tone.B) .. ']'
		.. (if #town > 0 then ',"town":[' .. table.concat(town, ",") .. "]" else "") .. (if sky then ',"sky":{"cover":' .. n(sky.cover or 0) .. ',"stars":' .. n(sky.stars or 1) .. ',"hole":[' .. (if sky.hole then n(sky.hole[1].X) .. "," .. n(sky.hole[1].Y) .. "," .. n(sky.hole[1].Z) .. "," .. n(sky.hole[2]) else "0,1,0,-1") .. "]}" else "") .. "}}")
end
-- feet: how far does a foot slide while it stands?
for _, a in show.cast do
	local list = {}
	for _, w in Studio.Body.falls(a.way) do table.insert(list, "[" .. n(w[1]) .. "," .. val(w[2]) .. "]") end
	say("W " .. a.name .. " [" .. table.concat(list, ",") .. "]")
end
for _, q in show.sounds do
	local s = q[1]
	show.t = s
	for _, a in show.cast do Studio.Show.person(show, a, s) end
	local at = if type(q[3]) == "function" then q[3](s, show) else q[3] or v3(0, 5, 0)
	say(string.format('N ["%s",%.3f,%.2f,%.2f,%.2f,%.3f,%.3f,%.3f]', q[2], clock:toScreen(s), at.X, at.Y, at.Z, q[4] or 1, q[5] or 1, q[6] or 0))
end
