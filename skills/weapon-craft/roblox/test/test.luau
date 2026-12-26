-- runs in the plain luau program with a small imitation of Roblox (no pictures, no physics)
local V, CF = Vector3.new, CFrame.new
local function quat(x, y, z, w) return CF(0, 0, 0, 1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y), 2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x), 2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)) end
local AT, K = CF(12, 40, -7) * CFrame.Angles(.4, 2.1, -.3), .35 -- the "import": turned, moved, smaller
local function import(copies)
	local model = Instance.new("Model"); model.Name = "Moonmoth"; model.Parent = workspace
	for c = 1, copies do
		local part = Instance.new("MeshPart"); part.Name = "WingUp" .. c; part.CFrame = AT * CF(.3 * c, .2, -.7) * CFrame.Angles(0, .5 * c, 0); part.Parent = model
		local sa = Instance.new("SurfaceAppearance"); sa.Parent = part
		local made = {}
		for _, b in SKELETON do
			local o = Instance.new("Bone"); o.Name = b[1]; o.Transform = CFrame.identity
			local l = CF(b[3][1] * K, b[3][2] * K, b[3][3] * K) * quat(table.unpack(b[4]))
			o.CFrame = if b[2] == "Weapon" then part.CFrame:Inverse() * AT * l else l
			made[b[1]] = o
		end
		for _, b in SKELETON do made[b[1]].Parent = made[b[2]] or part end
	end
	return model
end
local ok, bad = 0, 0
local function check(name, good, txt) if good then ok += 1 else bad += 1 end print((if good then "ok   " else "FAIL ") .. name .. " | " .. tostring(txt)) end

-- 1. same movement as in the film, number by number
local model = import(2)
local rig = LivingRig.new(model, Moonmoth.DATA)
check("scale found", math.abs(rig.k - K) < 1e-4, rig.k)
check("place found", (rig.base.CFrame * rig.frame).Position:FuzzyEq(AT.Position, 1e-3), "")
local me, worst, sum, n, where = { rig = rig }, 0, 0, 0, ""
for i, p in POSES do
	rig.cf = CF(p[1] * K, p[2] * K, p[3] * K) * quat(p[4], p[5], p[6], p[7]) * rig.frame:Inverse()
	Moonmoth.wings(me, 1 / 120, { flap = p[8], ant = p[9], wind = V(p[10], 0, 0) })
	if i % 8 == 0 then
		for j, name in NAMES do
			if name == "Body" then continue end
			local r, b = REF[i // 8][j], rig.bones[name]
			local d = (b.world.Position / K - V(r[4], r[5], r[6])).Magnitude
			if b.reach then d = math.max(d, if string.match(name, "%D+2$") and string.sub(name, 1, 4) == "Hind" then 0 else (rig:tip(name) / K - V(r[1], r[2], r[3])).Magnitude) end
			sum += d; n += 1
			if d > worst then worst, where = d, name .. " at step " .. i end
		end
	end
end
check("bones like in the film", worst < .03, string.format("average %.5f, worst %.4f studs of a 7 studs long sword (%s)", sum / n, worst, where))
rig:apply()
local all = true
for _, b in rig.bones do all = all and #b.all == 2 and b.all[1].Transform == b.all[2].Transform end
check("both copies of the skeleton move", all, "")
model:Destroy()

-- 2. a whole life: attach, beat, charge, cut, wave, hit, destroy
for _, with in { true, false } do
	local before = MOCK.live
	local m = import(1)
	local fx = nil
	if with then
		fx = Instance.new("Model")
		for _, x in { "Wave", "Dial", "MothL", "MothR" } do local p = Instance.new("MeshPart"); p.Name = x; p.Size = V(4, 4, .1); p.Parent = fx end
	end
	local base = m:GetChildren()[1]
	local ids = { flap_a = "rbxassetid://1", flap_b = "rbxassetid://2", slash = "rbxassetid://3", charge = "rbxassetid://4", equip = "rbxassetid://5" }
	local moth = Moonmoth.attach(m, { fx = fx, sounds = ids })
	workspace.CurrentCamera.CFrame = base.CFrame * CF(0, 0, 20)
	local home, peak, moths, jump, last = base.CFrame, 0, 0, 0, {}
	local c0 = os.clock()
	for i = 1, 60 * 9 do
		local t = i / 60
		base.CFrame = home * CF(math.sin(t * 5) * 1.5, 0, 0) * CFrame.Angles(0, 0, math.sin(t * 3))
		if i == 1 then moth:equip() elseif i == 120 then moth:charge(true) elseif i == 180 then check("charge is full after a second", moth:full(), "") elseif i == 190 then moth:slash(); moth:wave(base.CFrame, 45) elseif i == 200 then moth:hit(V(1, 2, 3)) elseif i == 400 then moth:charge(true) elseif i == 410 then moth:charge(false) end
		MOCK.pre(if i % 7 == 0 then 1 / 24 else 1 / 60)
		peak = math.max(peak, MOCK.live)
		for name, b in moth.rig.bones do
			local p = base.CFrame:Inverse() * b.world.Position
			assert(p.X == p.X and p.Magnitude < 50, "bone flew away: " .. name)
			if last[name] then jump = math.max(jump, (p - last[name]).Magnitude) end
			last[name] = p
		end
		for _, f in moth.flying do moths = math.max(moths, #(f.moths or {})) end
	end
	local ms = (os.clock() - c0) / 540 * 1000
	check("no bone jumps" .. (if with then "" else " (without meshes)"), jump < .9 * K * 1.2, string.format("biggest step in one picture %.3f studs", jump))
	if with then check("small moths are born", moths == 12, moths) end
	check("wave and moths are gone again", #moth.flying == 0, #moth.flying)
	check("fast enough", ms < 2.5, string.format("%.2f ms for one picture (plain luau, Roblox is usually faster)", ms))
	moth:destroy(); moth:destroy()
	m:Destroy()
	if fx then fx:Destroy() end
	check("nothing left behind", MOCK.live == before, `{MOCK.live - before} left, at most {peak - before} alive`)
	check("no loop left behind", MOCK.preCount() == 0, MOCK.preCount())
end
-- 3. the rules of the server: nobody may cut too fast, skip the charge or send broken numbers
local st, R = Rules.new(), Rules
local function ask(t, x) return R.ask(st, t, x) end
check("a click is a normal cut", ask(10, "charge") == "charge" and ask(10.1, "slash") == "slash", "")
check("clicking too fast is ignored", ask(10.3, "charge") == nil and ask(10.4, "slash") == nil, "")
check("a full charge gives the wave, once", ask(11, "charge") == "charge" and ask(12, "slash") == "wave" and ask(12.7, "slash") == "slash", "")
check("nonsense is ignored", ask(20, "wave") == nil and ask(20, 5) == nil and ask(20, nil) == nil and ask(20, "cancel") == nil, "")
local body = V(0, 0, -1)
check("broken directions are ignored", R.direction(V(0 / 0, 0, 0), body) == body and R.direction("x", body) == body and R.direction(V(0, 900, 0), body) == body and math.abs(R.direction(V(0, 1, .1), body).Unit.Y) < .99, "")
print(bad == 0 and "ALL PASS" or "FAILED", ok .. " ok", bad .. " bad")
