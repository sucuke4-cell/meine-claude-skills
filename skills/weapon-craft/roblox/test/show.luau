-- plays a short scene with the real script and prints what every picture has to look like (for show.js)
local V, CF, A = Vector3.new, CFrame.new, CFrame.Angles
local function quat(x, y, z, w) return CF(0, 0, 0, 1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y), 2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x), 2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)) end
local K = .62
local model = Instance.new("Model"); model.Parent = workspace
local part = Instance.new("MeshPart"); part.Name = "Blade"; part.Parent = model
local made = {}
for _, b in SKELETON do local o = Instance.new("Bone"); o.Name = b[1]; o.Transform = CFrame.identity; o.CFrame = CF(b[3][1] * K, b[3][2] * K, b[3][3] * K) * quat(table.unpack(b[4])); made[b[1]] = o end
for _, b in SKELETON do made[b[1]].Parent = made[b[2]] or part end
local fx = Instance.new("Model")
for n, s in { Wave = V(8.4, 4.93, .9), Dial = V(.05, 5.9, 5.9), MothL = V(2.1, .12, 4), MothR = V(2.1, .12, 4) } do local p = Instance.new("MeshPart"); p.Name = n; p.Size = s; p.Parent = fx end
local moth = Moonmoth.attach(model, { fx = fx, sounds = { equip = "equip", flap_a = "flap_a", flap_b = "flap_b", charge = "charge", slash = "slash", burst = "burst" } })
local heard = 0
-- soft curve through keys
local function keys(K) return function(t) if t <= K[1][1] then return K[1][2] end for i = 1, #K - 1 do local a, b = K[i], K[i + 1]; if t < b[1] then local u = (t - a[1]) / (b[1] - a[1]); u = if b[3] == "fast" then 1 - (1 - u) ^ 2.2 else u * u * (3 - 2 * u); return a[2] + (b[2] - a[2]) * u end end return K[#K][2] end end
local pitch = keys({ { 0, 60 }, { 2.6, 60 }, { 3.5, 168 }, { 3.95, 182 }, { 4.02, 184 }, { 4.24, 14, "fast" }, { 4.6, 6 }, { 5.6, 60 }, { 9, 62 } })
local roll = keys({ { 0, 0 }, { 2.6, 0 }, { 3.5, 26 }, { 4.02, 30 }, { 4.24, -22, "fast" }, { 4.7, -24 }, { 5.7, 0 }, { 9, 0 } })
local twist = keys({ { 0, 0 }, { 2.6, 0 }, { 3.6, -24 }, { 4.02, -28 }, { 4.24, 24, "fast" }, { 4.8, 20 }, { 5.8, 0 }, { 9, 0 } })
local r = function(x) return math.floor(x * 1e4 + .5) / 1e4 end
local function cf(c) local o = table.pack(c:GetComponents()); for i = 1, 12 do o[i] = r(o[i]) end return "[" .. table.concat(o, ",") .. "]" end
local function v(p) return `[{r(p.X)},{r(p.Y)},{r(p.Z)}]` end
workspace.CurrentCamera.CFrame = CF(0, 5, 20)
for i = 0, 30 * 9 * 2 - 1 do
	local t = i / 60
	local torso = CF(0, 3 + .03 * math.sin(t * 2), 0) * A(0, math.rad(twist(t)), 0)
	local arm = torso * CF(1.5, .5, 0) * A(math.rad(pitch(t)), 0, math.rad(roll(t))) * CF(0, -.5, 0)
	part.CFrame = arm * CF(0, -.85, 0) * Moonmoth.GRIP
	if i == 6 then moth:equip() elseif i == 60 * 2.6 then moth:charge(true) elseif i == math.floor(60 * 4.02) then moth:slash() elseif i == math.floor(60 * 4.2) then moth:wave(CF(0, 3.6, -3) * A(0, 0, math.rad(-24)), 42) end
	MOCK.pre(1 / 60)
	while heard < #MOCK.played do heard += 1; local s = MOCK.played[heard]; print(`SOUND {r(t)} {s.name} {r(moth.sounds[s.name].PlaybackSpeed)} {r(s.volume)}`) end
	if i % 2 == 0 then
		local b, m, w = {}, {}, {}
		for _, n in NAMES do table.insert(b, cf(moth.rig.bones[n].world)) end
		for _, f in moth.flying do if f.m then table.insert(m, `["Wave",{cf(f.m.CFrame)},{r(f.m.Size.X / 8.4)},{r(f.m.Transparency)}]`) end for _, q in f.moths or {} do if q.l then table.insert(m, `["MothL",{cf(q.l.CFrame)},{r(q.l.Size.X / 2.1)},{r(q.l.Transparency)}]`); table.insert(m, `["MothR",{cf(q.r.CFrame)},{r(q.r.Size.X / 2.1)},{r(q.r.Transparency)}]`) end end end
		local tr = {}
		for _, x in moth.way do if x.beam then local q = x.beam; table.insert(tr, `[{v(q.Attachment0.WorldPosition)},{v(q.Attachment0.WorldPosition + q.Attachment0.WorldAxis * q.CurveSize0)},{v(q.Attachment1.WorldPosition - q.Attachment1.WorldAxis * q.CurveSize1)},{v(q.Attachment1.WorldPosition)},{r(q.Width0)},{r(q.Width1)},{r(q.Transparency[1])}]`) end end
		if moth.ring then table.insert(m, `["Dial",{cf(moth.ring.CFrame)},{r(moth.ring.Size.Y / 5.9)},{r(moth.ring.Transparency)}]`) end
		for _, k in { "UF", "UB", "LF", "LB" } do local x = moth.wing[k]; table.insert(w, `[{v(part.CFrame * x.a.Position)},{v(part.CFrame * x.b.Position)},{v(part.CFrame * x.m.Position)},{r(x.dust.Rate)},{x.line.Enabled}]`) end
		local at = function(y) return part.CFrame * V(0, 0, -y * K) end
		print(`FRAME \{"t":{r(t)},"sword":{cf(part.CFrame)},"torso":{cf(torso)},"arm":{cf(arm)},"bones":[{table.concat(b, ",")}],"mesh":[{table.concat(m, ",")}],"wing":[{table.concat(w, ",")}],"tip":{v(at(5.62))},"low":{v(at(5.05))},"core":{v(at(3.7))},"trace":[{table.concat(tr, ",")}],"gather":{if moth.gather.Enabled then r(moth.gather.Rate) else 0},"glow":{r(moth.power)}\}`)
	end
end
