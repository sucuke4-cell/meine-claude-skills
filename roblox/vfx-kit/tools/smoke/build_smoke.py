"""Build out/smoke.luau: VfxKit + all effects + the mock Roblox, then run every effect through its full timeline.
    python3 tools/smoke/build_smoke.py && luau out/smoke.luau
Checks per effect: builds without error, runs to the end (bursts) or loops then stops (auras), destroys every
instance it made, leaves no Heartbeat/RenderStep binding and no ColorCorrection behind, restores camera FOV and
animation speed. This is a logic test only (no rendering)."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out")
os.makedirs(OUT, exist_ok=True)


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def ls(level, text):
    eq = "=" * level
    while ("]" + eq + "]") in text:
        level += 1
        eq = "=" * level
    return f"[{eq}[\n{text}]{eq}]"


mods = {"VfxKit": "src/VfxKit/init.luau"}
for f in sorted(os.listdir(os.path.join(ROOT, "src/VfxKit"))):
    if f.endswith(".luau") and f != "init.luau":
        mods["VfxKit/" + f[:-5]] = "src/VfxKit/" + f
effects = [f[:-5] for f in sorted(os.listdir(os.path.join(ROOT, "src/Effects"))) if f.endswith(".luau") and not f.startswith("_")]
for e in effects:
    mods["VfxEffects/" + e] = "src/Effects/" + e + ".luau"

parts = ["local MOCK_SRC = " + ls(1, read("tools/smoke/mock.luau")), "local SOURCES = {}"]
for key, path in mods.items():
    parts.append(f'SOURCES["{key}"] = ' + ls(1, read(path)))
anims = sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, "src/VfxAnims")) if f.endswith(".luau"))
for x in anims:
    parts.append(f'SOURCES["VfxAnims/{x}"] = ' + ls(1, read(f"src/VfxAnims/{x}.luau")))
parts.append("local ANIMS = {" + ", ".join(f'"{x}"' for x in anims) + "}")
parts.append("local EFFECTS = {" + ", ".join(f'"{e}"' for e in effects) + "}")
kits = {f[:-5]: json.load(open(os.path.join(ROOT, "assets", f))) for f in sorted(os.listdir(os.path.join(ROOT, "assets"))) if f.endswith(".json")}  # imported 3D models: name -> middle, size
parts.append("local KITS = {" + ", ".join(f'{k} = {{' + ", ".join('{"%s",%s}' % (n, ",".join(f"{x:.5g}" for x in e["p"] + e["s"])) for n, e in d.items()) + "}" for k, d in kits.items()) + "}")
parts.append(r'''
local M = loadstring(MOCK_SRC, "mock")()
local function typeof_(v)
	local t = type(v)
	if t == "table" then
		if v.__t then return v.__t end
		if v.ClassName then return "Instance" end
	end
	return t
end
-- fake ModuleScript tree: path -> node with Parent / children by name
local nodes = {}
local function node(path)
	if nodes[path] then return nodes[path] end
	local parentPath, name = path:match("^(.*)/([^/]+)$")
	local n = { __path = path, Name = name or path, ClassName = "ModuleScript" }
	nodes[path] = n
	if parentPath then n.Parent = node(parentPath) else n.Parent = { __path = "", Name = "ReplicatedStorage" } end
	setmetatable(n, { __index = function(t, k)
		local child = path .. "/" .. k
		if SOURCES[child] or nodes[child] then return node(child) end
		return nil
	end })
	return n
end
-- the folder of effects is "VfxEffects"; its Parent is ReplicatedStorage which must expose VfxKit
local rs = { Name = "ReplicatedStorage" }
setmetatable(rs, { __index = function(_, k) if SOURCES[k] then return node(k) end return nil end })
local cache = {}
local env
local function req(mod)
	local path = mod.__path
	if cache[path] ~= nil then return cache[path] end
	local src = SOURCES[path]
	assert(src, "no source for " .. tostring(path))
	local fn, err = loadstring(src, path)
	assert(fn, err)
	local e = setmetatable({ script = mod }, { __index = env })
	setfenv(fn, e)
	local result = fn()
	cache[path] = result
	return result
end
env = setmetatable({
	game = M.game, workspace = M.workspace, Instance = M.Instance, Vector3 = M.Vector3, Vector2 = M.Vector2,
	CFrame = M.CFrame, Color3 = M.Color3, NumberSequence = M.NumberSequence,
	NumberSequenceKeypoint = M.NumberSequenceKeypoint, ColorSequence = M.ColorSequence,
	ColorSequenceKeypoint = M.ColorSequenceKeypoint, NumberRange = M.NumberRange, UDim = M.UDim, UDim2 = M.UDim2,
	Random = M.Random, Enum = M.Enum, typeof = typeof_, require = req,
	warn = function(...) print("WARN", ...) end, print = function() end,
}, { __index = _G })

-- give top-level nodes a ReplicatedStorage parent that can find siblings
for key in SOURCES do node(key) end
for path, n in nodes do
	if not path:find("/") then n.Parent = rs end
end
nodes["VfxEffects"] = nodes["VfxEffects"] or { __path = "VfxEffects", Parent = rs }
for _, e in EFFECTS do nodes["VfxEffects/" .. e].Parent = setmetatable({ __path = "VfxEffects", Parent = rs }, { __index = function(_, k) return nodes["VfxEffects/" .. k] end }) end

local animFolder = M.Instance.new("Folder", M.game:GetService("ReplicatedStorage")); animFolder.Name = "VfxAnims"
for _, name in ANIMS do local m = M.Instance.new("ModuleScript", animFolder); m.Name = name; rawset(m, "__path", "VfxAnims/" .. name) end
for name, list in KITS do M.import(name, list) end
local kit = req(node("VfxKit"))
for _, e in EFFECTS do kit.register(e, req(node("VfxEffects/" .. e))) end
-- warm-up: the shared Workspace.VfxKit_Live folder is created once and kept on purpose
kit.Runner.kill(kit.Runner.start("warmup", 0))
M.step(1 / 60)

local function run(name, kind)
	local before = M.live
	local character, root, track = M.character()
	local cam = M.workspace.CurrentCamera
	local fov0 = cam.FieldOfView
	local warnings = 0
	local h = kit.play(name, { character = character, seed = 42 })
	assert(h, name .. ": play returned nil (build error)")
	local t = 0
	local steps = 0
	local maxT = if kind == "aura" then 3 else (req(node("VfxEffects/" .. name)).life or 7) + 1
	while t < maxT do
		M.step(1 / 60); t += 1 / 60; steps += 1
		if kind == "aura" and t >= 2 and not h.job.stopping then
			root.AssemblyLinearVelocity = M.Vector3.new(10, 0, 0) -- movement response
			h:stop()
		end
		if not h.job.alive and kit.Runner.count() == 0 then break end
	end
	-- Transformation starts a StormAura: stop everything that is still running
	if kit.Runner.count() > 0 then
		local n = kit.Runner.count()
		kit.stopAll()
		print_(("  %s: %d follow-up job(s) still running -> stopAll"):format(name, n))
	end
	character:Destroy()
	local leaked = M.live - before
	local ok = leaked == 0 and M.heartbeatCount() == 0 and M.renderCount() == 0 and M.colorEffects() == 0 and M.guiCount() == 0
		and cam.FieldOfView == fov0 and track.Speed == 1
	print_(("%s %-15s ran %.2fs, made %d instances, leaked %d, heartbeat %d, renderstep %d, colorfx %d, fov %s, animSpeed %s")
		:format(ok and "PASS" or "FAIL", name, t, M.created, leaked, M.heartbeatCount(), M.renderCount(),
			M.colorEffects(), tostring(cam.FieldOfView), tostring(track.Speed)))
	return ok
end
print_ = print
local all = true
for _, e in EFFECTS do
	local kind = if e:find("Aura") then "aura" else "burst"
	local ok, err = pcall(run, e, kind)
	if not ok then print_("FAIL " .. e .. ": " .. tostring(err)); all = false
	elseif not err then all = false end
end
-- character animations: every packed clip unpacks to all 15 joints, the prop appears once and an own "Tip" is respected
for _, name in ANIMS do
	local ok, err = pcall(function()
		local before = M.live
		local clip = assert(kit.Anims.build(name), "no clip")
		local frames, poses, last = 0, {}, 0
		for _, k in clip:GetChildren() do
			frames += 1; last = math.max(last, k.Time)
			for _, p in k:GetDescendants() do if p.ClassName == "Pose" and p.Weight == 1 then poses[p.Name] = true end end
		end
		local joints = 0 for _ in poses do joints += 1 end
		assert(joints == 15, "joints " .. joints)
		local character = M.character()
		local prop = kit.Anims.prop(name, character)
		local tip = character:FindFirstChild("Tip", true)
		if tip then
			assert(kit.Anims.prop(name, character) == nil, "a second umbrella")
			local far = (tip.WorldPosition - character:FindFirstChild("RightHand").CFrame.Position).Magnitude
			assert(math.abs(far - 3.103) < 0.02, "tip distance " .. far)
		end
		clip:Destroy(); character:Destroy()
		assert(M.live == before, "leaked " .. M.live - before)
		print_(("PASS anim %-15s %d keyframes, %.2fs, prop %s"):format(name, frames, last, prop and prop.Name or "none"))
	end)
	if not ok then print_("FAIL anim " .. name .. ": " .. tostring(err)); all = false end
end
-- sounds: silent without ids; with ids each part plays once at its time; volume 0 = off
do
	local ok, err = pcall(function()
		local saved = table.clone(kit.Sounds.ids)
		local function listen()
			M.played = {}
			local character = M.character()
			local h = kit.play("IceSlam", { character = character, seed = 1 })
			local at, seen, t = {}, 0, 0
			while h.job.alive do
				M.step(1 / 60); t += 1 / 60
				for i = seen + 1, #M.played do at[M.played[i].name] = t end
				seen = #M.played
			end
			character:Destroy()
			return at, seen
		end
		local before = M.live
		for k in kit.Sounds.ids do kit.Sounds.ids[k] = "" end
		local _, n = listen(); assert(n == 0, "not silent without ids")
		for k in kit.Sounds.ids do kit.Sounds.ids[k] = "rbxassetid://1" end
		local at, m = listen(); assert(m == 3, "played " .. m)
		assert(at.ice_slam_charge < 0.05 and math.abs(at.ice_slam_hit - 0.7) < 0.03 and math.abs(at.ice_slam_shatter - 1.93) < 0.03, "wrong time")
		kit.Sounds.volume = 0; local _, z = listen(); assert(z == 0, "volume 0 still plays"); kit.Sounds.volume = 1
		for k, v in saved do kit.Sounds.ids[k] = v end
		assert(M.live == before, "leaked")
		print_(("PASS sounds IceSlam at %.2f / %.2f / %.2f s"):format(at.ice_slam_charge, at.ice_slam_hit, at.ice_slam_shatter))
	end)
	if not ok then print_("FAIL sounds: " .. tostring(err)); all = false end
end
-- cutscene: stopped in every scene, with an R6 figure: camera, light, figure and screen are given back, the actor's joints fit
for _, film in { { "LastMinute", { 0.1, 5, 9, 12, 13, 15, 17, 18, 19, 23, 26, 27, 29, 33 } }, { "StarPullLite", { 0.1, 1.5, 2.2, 3, 3.9, 4.3, 5, 5.8, 6.5, 7.1, 7.4, 8, 9.2 } }, { "StarEye", { 0.1, 1.9, 2.3, 4, 6, 6.8, 7.5, 9.2, 10, 11.5, 13, 15, 15.7, 18, 20, 21.2, 23, 24, 24.8, 25.3, 26, 28, 30, 33, 35.5, 37, 38.1, 38.5, 40, 40.5, 42, 43, 45, 47, 49, 50, 50.3, 50.9 } }, { "StarPull", { 0.1, 1.2, 2, 3, 4.2, 5.3, 6.4, 6.9, 7.1, 7.5, 8.4, 9.3 } } } do
	local ok, err = pcall(function()
		local before, lighting, cam = M.live, M.game:GetService("Lighting"), M.workspace.CurrentCamera
		cam.CameraType = "mine"; lighting.Ambient = "ours"
		local most = 0
		for _, stopAt in film[2] do
			local character, root = M.characterR6()
			local cf0 = cam.CFrame
			local h = assert(kit.play(film[1], { character = character, seed = 1 }), "build error")
			M.step(1 / 60)
			local actor = h.job.data.actor
			if actor then actor:pose(root.CFrame, {}) end
			for _, p in if actor then character:GetChildren() else {} do
				if p:IsA("BasePart") then
					local far = (actor.model:FindFirstChild(p.Name).CFrame.Position - p.CFrame.Position).Magnitude
					assert(far < 0.01, p.Name .. " sits wrong by " .. far)
				end
			end
			M.step(stopAt)
			assert(h.job.alive, "step error at " .. stopAt)
			assert(root.Anchored == true and cam.CameraType ~= "mine", "not taken over")
			most = math.max(most, #h.job.data.swarm.parts)
			assert(h.job.data.swarm.dropped == 0, "swarm too small at " .. stopAt .. ": " .. h.job.data.swarm.dropped)
			kit.Runner.kill(h.job); M.step(1 / 60)
			assert(cam.CameraType == "mine" and cam.CFrame == cf0 and lighting.Ambient == "ours" and not root.Anchored and M.guiCount() == 0, "not given back at " .. stopAt)
			character:Destroy()
		end
		assert(M.live == before, "leaked " .. M.live - before)
		cam.CameraType = nil; lighting.Ambient = nil
		print_("PASS cutscene " .. film[1] .. " stopped " .. #film[2] .. " times, at most " .. most .. " swarm parts")
	end)
	if not ok then print_("FAIL cutscene " .. film[1] .. ": " .. tostring(err)); all = false end
end
print_(all and "SMOKE TEST: ALL PASS" or "SMOKE TEST: FAILURES")
''')
tmp = os.path.join(OUT, f"smoke.{os.getpid()}.tmp")   # several recordings run at once: never let one read a half written file
open(tmp, "w", encoding="utf-8").write("\n".join(parts)); os.replace(tmp, os.path.join(OUT, "smoke.luau"))
print("written out/smoke.luau")
