"""Plays moves of MoveKit in an imitation of Roblox (server half and screen half together) and writes down every frame, so that a film shows what our code does.
    python tools/film.py <luau binary> <out folder> Move [Move ...]         -> <out folder>/<Move>.json   (all at once, one process each)
Options: --people r6|two|none   --far 26 (how far the victim stands)   --long 6 (seconds)   --wall   --self (caster only)
Then: node tools/film/render.mjs <Move>.json <textures> sheet.jpg "0.2,0.5,0.9" "day=1&w=960&h=540&col=3"
An imitation: Studio stays the judge."""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def quote(t):
    n = 1
    while "]" + "=" * n + "]" in t or t.endswith("]" + "=" * n): n += 1
    return f"[{'='*n}[\n{t}]{'='*n}]"
def sources():
    out = {"MoveKit": "src/MoveKit/init.luau"}
    for d in ("", "/Pieces"):
        for f in sorted(os.listdir(os.path.join(ROOT, "src/MoveKit" + d))):
            if f.endswith(".luau") and f != "init.luau": out[f"MoveKit{d}/{f[:-5]}"] = f"src/MoveKit{d}/{f}"
    return out
HEAD = r'''
local say = print
local M = loadstring(MOCK, "mock")()
local W = loadstring(WORLD, "world")(M)
local function kind(v) local t = type(v) if t == "table" then if v.__t then return v.__t end if v.ClassName then return "Instance" end end return t end
local nodes, cache, env = {}, {}, nil
local function node(path)
	if nodes[path] then return nodes[path] end
	local up, name = path:match("^(.*)/([^/]+)$")
	local n = { __path = path, Name = name or path, ClassName = "ModuleScript" }
	nodes[path] = n
	n.Parent = if up then node(up) else setmetatable({}, { __index = function(_, k) return if SOURCES[k] then node(k) else nil end })
	n.GetChildren = function() local o = {} for k in SOURCES do if k:match("^(.*)/[^/]+$") == path then table.insert(o, node(k)) end end table.sort(o, function(a, b) return a.Name < b.Name end) return o end
	return setmetatable(n, { __index = function(_, k) local c = path .. "/" .. tostring(k) if SOURCES[c] or c == "MoveKit/Pieces" then return node(c) end return nil end })
end
local function req(m)
	if cache[m.__path] then return cache[m.__path] end
	local fn, err = loadstring(assert(SOURCES[m.__path], m.__path), m.__path)
	assert(fn, err)
	setfenv(fn, setmetatable({ script = m }, { __index = env }))
	cache[m.__path] = fn()
	return cache[m.__path]
end
env = setmetatable({ game = M.game, workspace = M.workspace, Instance = M.Instance, Vector3 = M.Vector3, Vector2 = M.Vector2, CFrame = M.CFrame, Color3 = M.Color3, NumberSequence = M.NumberSequence, NumberSequenceKeypoint = M.NumberSequenceKeypoint, ColorSequence = M.ColorSequence, ColorSequenceKeypoint = M.ColorSequenceKeypoint, NumberRange = M.NumberRange, RaycastParams = { new = function() return {} end }, Random = M.Random, Enum = M.Enum, typeof = kind, require = req, task = { wait = function() end, spawn = function(f, ...) f(...) end }, warn = function(...) say("WARN", ...) end, print = function() end }, { __index = _G })
local kit = req(node("MoveKit"))
kit.Pictures.use(PICTURES)
kit.Shapes.load = function(name) local b = assert(SHAPES[name], "[MoveKit] no shape called " .. tostring(name)) return { size = M.Vector3.new(b[1], b[2], b[3]), middle = M.Vector3.new(b[4], b[5], b[6]) } end
kit.Shapes.now, kit.Shapes.info = kit.Shapes.load, kit.Shapes.load
local tests = loadstring(TESTS, "tests")
setfenv(tests, env)
for k, v in tests() do kit.Moves[k] = v end
kit.setup({})
kit.Pictures.use(PICTURES)
'''
PLAY = r'''
local v3 = M.Vector3.new
local C = M.Color3.fromRGB
local me = W.person("Caster", v3(0, 0, 14), v3(0, 0, -1), { r6 = OPT.people == "r6" })
table.insert(W.people, me); table.insert(W.all, me)
if OPT.people ~= "none" then
	local spots = { { 0, 14 - OPT.far, "Victim" } }
	if OPT.people == "two" or OPT.people == nil then table.insert(spots, { 7.5, 11 - OPT.far, "Second" }); table.insert(spots, { -13, 4 - OPT.far, "Bystander" }) end
	for i, s in spots do
		local P = W.person(s[3], v3(s[1], 0, s[2]), v3(-s[1] * .2, 0, 1).Unit, { r6 = OPT.people == "r6", shirt = ({ C(196, 74, 64), C(92, 150, 84), C(190, 150, 70) })[i] })
		table.insert(W.tagged, P.Character); table.insert(W.all, P)
	end
end
if OPT.wall then W.box(v3(0, 8, -26), v3(60, 16, 3), C(120, 104, 96), M.Enum.Material.Brick) end
if not OPT.wall then W.kerb = true for _, q in { { 0, -57, 150, 26 }, { 0, 74, 150, 26 }, { -62, 8, 26, 106 }, { 62, 8, 26, 106 } } do W.box(v3(q[1], 0.25, q[2]), v3(q[3], 0.5, q[4]), C(170, 166, 172), M.Enum.Material.Slate) end end
local J, St = kit.Judge, kit.Stage
St.veil = OPT.veil; M.game:GetService("Players").LocalPlayer = me
if OPT.people ~= "r6" then local Doll = req(node("MoveKit/Doll")) for i, P in W.all do Doll.dress(P.Character, ({ "keeper", "red", "green", "ochre" })[i]) for _, f in P.face do f[1]:Destroy() end end end
local fact = {}
J.tell = function(what, ...)
	if what == "cast" then
		local id, name, caster, feet, aim, target, seed, zero = ...
		St.start({ id = id, name = name, move = kit.Moves[name], caster = caster, feet = feet, aim = aim, target = target, seed = seed, zero = zero })
	elseif what == "fact" then St.fact(...) table.insert(fact, (select(3, ...)))
	elseif what == "push" then local m, v = ... W.push(m, v) if St.pushed then St.pushed(m, v) end end
end
local t = 0
kit.Voice.heard = function(name, at, loud, speed, life) say(string.format('N ["%s",%.3f,%.2f,%.2f,%.2f,%.3f,%.3f,%.3f]', name, t, at.X, at.Y, at.Z, loud, speed, life or 0)) end
math.randomseed(7)
local cam = M.CFrame.lookAt(v3(4.5, 8.5, 31), v3(0, 4.5, -8))
local function n(x) return string.format("%.3f", x) end
local function val(v) if type(v) == "number" then return n(v) elseif type(v) == "boolean" then return tostring(v) elseif type(v) == "string" then return '"' .. v .. '"' end
	if v.__t == "Color3" then return "[" .. n(v.R) .. "," .. n(v.G) .. "," .. n(v.B) .. "]" elseif v.__t == "Vector3" then return "[" .. n(v.X) .. "," .. n(v.Y) .. "," .. n(v.Z) .. "]" elseif v.__t == "Vector2" then return "[" .. n(v.X) .. "," .. n(v.Y) .. "]" elseif v.__t == "EnumItem" then return '"' .. v.Name .. '"' end
	local o = {} local list = if #v == 1 and type(v[1]) == "table" and not v[1].__t then v[1] else v
	for _, x in ipairs(list) do table.insert(o, val(x)) end return "[" .. table.concat(o, ",") .. "]" end
local function mat(c) local r = c.r return table.concat({ n(c.p.X), n(c.p.Y), n(c.p.Z), n(r[1]), n(r[2]), n(r[3]), n(r[4]), n(r[5]), n(r[6]), n(r[7]), n(r[8]), n(r[9]) }, ",") end
local ids, count, props = {}, 0, {}
local function id(o) if not ids[o] then count += 1; ids[o] = count end return ids[o] end
local function solid(o, out) local s, c, f = o.Size, o.Color, o.CFrame if (o.Transparency or 0) > .985 or (rawget(o, "LocalTransparencyModifier") or 0) > .985 or f.p.Y < -900 then return false end
	if s.X <= 0 or s.Y <= 0 or s.Z <= 0 then say("WARN size below zero " .. o.Name) end
	local k = if o.Name:sub(1, 1) == "@" then o.Name elseif o.ClassName == "WedgePart" then "WedgePart" else (rawget(o, "Shape") and o.Shape.Name or "Block")
	table.insert(out, "[" .. id(o) .. ',"' .. k .. '",' .. mat(f) .. "," .. n(s.X) .. "," .. n(s.Y) .. "," .. n(s.Z) .. "," .. n(c.R) .. "," .. n(c.G) .. "," .. n(c.B) .. "," .. n(o.Transparency or 0) .. ',"' .. o.Material.Name .. '","' .. (rawget(o, "MaterialVariant") or "") .. '"]') return true end
local KEYS = { "LightInfluence", "Texture", "Color", "Size", "Transparency", "Lifetime", "Speed", "SpreadAngle", "Drag", "Acceleration", "Rotation", "RotSpeed", "ZOffset", "LightEmission", "Brightness", "Orientation", "Squash", "EmissionDirection", "Shape", "ShapeStyle", "ShapeInOut", "FlipbookLayout", "FlipbookMode", "FlipbookFramerate", "FlipbookStartRandom", "Radial" }
if MOVE == "stage" then -- the place itself, once
	local fn = loadstring(SQUARE, "square") setfenv(fn, env)
	local f = fn().build(M.workspace)
	local out, lamps = {}, {}
	for _, o in f:GetDescendants() do if o:IsA("BasePart") then solid(o, out) elseif o.ClassName == "PointLight" then table.insert(lamps, "[" .. n(o.Parent.CFrame.p.X) .. "," .. n(o.Parent.CFrame.p.Y) .. "," .. n(o.Parent.CFrame.p.Z) .. "," .. n(o.Color.R) .. "," .. n(o.Color.G) .. "," .. n(o.Color.B) .. "," .. n(o.Brightness) .. "," .. n(o.Range) .. "]") end end
	say('F {"p":[' .. table.concat(out, ",") .. '],"l":[' .. table.concat(lamps, ",") .. "]}")
	return
end
local dt, accum, peak, peakb, dust = 1 / 30, {}, 0, 0, 0
local shot, why = J.cast(me, me.Character, MOVE, v3(0, 0, 14 - OPT.far))
assert(shot, why)
if OPT.long == 0 then OPT.long = 16 end
while t < OPT.long do
	J.step()
	W.step(dt, cam)
	local out, beams, lamps = {}, {}, {}
	for _, P in W.all do for _, o in P.Character:GetDescendants() do if o:IsA("BasePart") then solid(o, out) end end end
	if OPT.wall then solid(W.boxes[2].part, out) end
	local base, bn = #out, 0
	local live = M.workspace:FindFirstChild("MoveKit_Live")
	if live then for _, o in live:GetDescendants() do
		if o:IsA("BasePart") then solid(o, out)
		elseif o.ClassName == "Beam" and o.Enabled ~= false then bn += 1
			table.insert(beams, "[" .. id(o) .. "," .. val(o.Texture) .. ",[" .. mat(o.Attachment0.CFrame) .. "],[" .. mat(o.Attachment1.CFrame) .. "]," .. n(o.Width0) .. "," .. n(o.Width1) .. "," .. val(o.Color[1]) .. ",[[0," .. n(o.Transparency[1]) .. "],[1," .. n(o.Transparency[2]) .. "]]," .. (if o.FaceCamera then "true" else "false") .. "," .. n(o.LightEmission) .. "," .. n(o.Brightness) .. "," .. n(o.ZOffset) .. "]")
		elseif o.ClassName == "PointLight" and o.Enabled then table.insert(lamps, "[" .. n(o.Parent.CFrame.p.X) .. "," .. n(o.Parent.CFrame.p.Y) .. "," .. n(o.Parent.CFrame.p.Z) .. "," .. n(o.Color.R) .. "," .. n(o.Color.G) .. "," .. n(o.Color.B) .. "," .. n(o.Brightness) .. "," .. n(o.Range) .. "]")
		elseif o.ClassName == "ParticleEmitter" then
			local e = o._emitted or 0
			if o.Enabled then accum[o] = (accum[o] or 0) + o.Rate * dt; local k = math.floor(accum[o]); accum[o] -= k; e += k end
			if e > 0 then
				if not props[o] then local p = {} for _, k in KEYS do local v = rawget(o, k) if v ~= nil then table.insert(p, '"' .. k .. '":' .. val(v)) end end count += 1 props[o] = count; say("P " .. count .. " {" .. table.concat(p, ",") .. "}") end
				rawset(o, "_emitted", 0); dust += e
				say("E [" .. id(o) .. "," .. n(t) .. "," .. e .. ",[" .. mat(o.Parent.CFrame) .. "]," .. val(o.Parent.Size) .. "," .. props[o] .. "]")
			end
		end
	end end
	peak, peakb = math.max(peak, #out - base), math.max(peakb, bn)
	local post, fx = "null", M.game:GetService("Lighting"):FindFirstChild("MoveKitAir")
	if fx and fx.Enabled then post = "[" .. n(fx.Brightness) .. "," .. n(fx.Contrast) .. "," .. n(fx.Saturation) .. "," .. n(fx.TintColor.R) .. "," .. n(fx.TintColor.G) .. "," .. n(fx.TintColor.B) .. "]" end
	local c = M.workspace.CurrentCamera
	say('F {"p":[' .. table.concat(out, ",") .. '],"b":[' .. table.concat(beams, ",") .. '],"l":[' .. table.concat(lamps, ",") .. '],"cam":[' .. mat(c.CFrame) .. "," .. n(c.FieldOfView) .. '],"post":' .. post .. "}")
	t += dt
	if St.count() == 0 and J.count() == 0 and #M.game:GetService("RunService").PreSimulation.list == 0 then break end
end
local hurt = {}
for _, s in W.said do table.insert(hurt, s.who .. " -" .. s.hurt .. " @" .. string.format("%.2f", s.t - 1000)) end
say("I parts " .. peak .. " beams " .. peakb .. " particles " .. dust .. " seconds " .. string.format("%.1f", t) .. " left " .. St.count() .. " facts " .. table.concat(fact, " ") .. " | " .. table.concat(hurt, ", "))
'''
def lua(v): return "nil" if v is None else ("true" if v is True else "false" if v is False else repr(v) if not isinstance(v, str) else '"' + v + '"')
def bundle():
    kit = os.path.join(ROOT, "../vfx-kit"); shapes = json.load(open(os.path.join(ROOT, "out/sizes.json")))
    tx = [f[:-4] for f in sorted(os.listdir(os.path.join(kit, "textures"))) if f.endswith(".png") and f[0] != "_"] + [f[:-4] for f in sorted(os.listdir(os.path.join(ROOT, "pictures")))]
    s = ["local MOCK = " + quote(open(os.path.join(kit, "tools/smoke/mock.luau"), encoding="utf-8").read()), "local WORLD = " + quote(read("tools/film/world.luau")), "local TESTS = " + quote(read("tools/film/tests.luau")), "local SQUARE = " + quote(read("src/Place/Square.luau")), "local SOURCES = {}"]
    s += [f'SOURCES["{k}"] = ' + quote(read(p)) for k, p in sources().items()]
    s.append("local PICTURES = {" + ",".join(f'["{x}"]="{x}"' for x in tx) + "}"); s.append("local SHAPES = {" + ",".join(f'["{k}"]={{{",".join(map(str, v))}}}' for k, v in shapes.items()) + "}")
    return "\n".join(s) + HEAD
def run(luau, code):
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as f: f.write(code)
    r = subprocess.run([luau, "--codegen", f.name], capture_output=True, text=True); os.unlink(f.name); return r
def one(luau, out, head, move, opt):
    r = run(luau, head + "local MOVE = " + lua(move) + "\nlocal OPT = {" + ",".join(f"{k}={lua(v)}" for k, v in opt.items()) + "}\n" + PLAY); F, E, P, where, info, warn, N = [], [], [], {}, "", [], []
    for l in r.stdout.splitlines():
        if opt["dry"] and l[:2] in ("F ", "E ", "P ", "N "): F += [""] if l[0] == "F" else []; continue
        if l[:2] == "F ": F.append(l[2:])
        elif l[:2] == "E ": E.append(json.loads(l[2:]))
        elif l[:2] == "P ": n, d = l[2:].split(" ", 1); where[int(n)] = len(P); P.append(d)
        elif l[:2] == "N ": N.append(json.loads(l[2:]))
        elif l[:2] == "I ": info = l[2:]
        else: warn.append(l)
    if move == "stage" and not opt["dry"]: open(os.path.join(out, "stage.json"), "w").write("".join(F)); return "stage: " + str(F[0].count('","')//2 if F else 0) + " parts" + r.stderr[-900:] + "".join(warn[:5])
    for e in E: e[5] = where[e[5]]
    if F and not opt["dry"]: open(os.path.join(out, move + ".json"), "w").write('{"fps":30,"frames":[' + ",\n".join(F) + '],"sounds":' + json.dumps(N) + ',"emits":' + json.dumps(E) + ',"props":[' + ",".join(P) + "]}")
    return f"{move}: {len(F)} frames, {info}" + ("\n  PROBLEM " + r.stderr[-900:] if r.returncode else "") + "".join("\n  " + w for w in warn[:8])
def main():
    a = sys.argv[1:]; opt = {"veil": False, "far": 26.0, "long": 0, "people": None, "wall": False, "dry": False}
    for k in ("people", "far", "long"):
        if "--" + k in a: i = a.index("--" + k); v = a[i + 1]; opt[k] = v if k == "people" else float(v); del a[i:i + 2]
    if "--veil" in a: a.remove("--veil"); opt["veil"] = True  # as the player sees it: big things in front of him turn clear
    if "--dry" in a: a.remove("--dry"); opt["dry"] = True  # only run and judge, write no film files (for check.sh)
    if "--wall" in a: a.remove("--wall"); opt["wall"] = True
    luau, out, moves = a[0], a[1], a[2:]; head = bundle()
    if moves == ["shapes"]: # every shape file, built the way Roblox builds it
        r = run(luau, head + "local SHAPE_MODULES = {}\n" + "".join(f'SHAPE_MODULES["{f[:-5]}"] = (function() {read("src/Shapes/" + f).split(chr(10), 1)[1]} end)()\n' for f in sorted(os.listdir(os.path.join(ROOT, "src/Shapes")))) + read("tools/film/shapes_test.luau")); print((r.stdout + r.stderr[-1500:]).strip()); return
    if moves == ["judge"]: # the server's rules, with the real server and client scripts
        head = head.replace("local TESTS = ", 'SOURCES_SERVER = ' + quote(read("src/Server/MoveKitServer.server.luau")) + "\nSOURCES_CLIENT = " + quote(read("src/Client/MoveKitClient.client.luau")) + "\nlocal TESTS = ", 1)
        r = run(luau, head + 'SOURCES.SERVER, SOURCES.CLIENT = SOURCES_SERVER, SOURCES_CLIENT\n' + read("tools/film/rules.luau")); print((r.stdout + r.stderr[-1500:]).strip()); return
    os.makedirs(out, exist_ok=True)
    if moves == ["all"]: moves = run(luau, head + 'for k in kit.Moves do say(k) end').stdout.split()
    with ThreadPoolExecutor(max(4, (os.cpu_count() or 6) * 2 // 3)) as ex:
        for s in ex.map(lambda m: one(luau, out, head, m, opt), [*moves, *([] if "stage" in moves else ["stage"])]): print(s)
if __name__ == "__main__": main()
