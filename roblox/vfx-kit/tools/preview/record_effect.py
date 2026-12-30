"""Record a real VfxKit effect as a cine scene, so the film shows what the Luau code does (no Studio needed).
    python3 tools/preview/record_effect.py IceSlam <luau binary> out_scene.js [quality 0-3] [director.js]
Then: node tools/cine/render.mjs out_scene.js <textures> film.mp4 0-4@30 1280 720
The effect runs in the mock Roblox (tools/smoke). Every part, beam and particle burst of every frame is written down and drawn by the cine player.
NOT Roblox: light, bloom and particle details are imitated (Size drawn as half the side, see roblox-messwerte.md). Studio stays the judge.
director.js (optional) = the body of  (K, t, hero) => {...}  for camera, floor, light and figure. It may export HAND(t) = [x, y, z] of the right hand
as a line  //HAND [[t,x,y,z],...]  which the mock then follows.
FIG=figure.json (environment, from anim_figure.py) = play the packed animation too: the mock hand follows it, holds the prop of Anims.prop, and the
scene draws the figure. PICS=1 = show our own pictures that are not uploaded yet (in the game they are empty until then).
CTX="layers = 3, scale = 1.2, cf = M.CFrame.new(0, 0, 0)" (environment) = more fields for the effect.
BODY=name.body.json (from bodies.py, bodies2.py) = both people have real limbs (R15) that move in the recording; the effect gets them as ctx.character and
ctx.targetCharacter. Models and parts with the attribute Film are not written down then: the director draws them in full dress.
A line  //INSIDE file.js  puts a file inside the director (its names stay there: directors/ideas_base.js).
Lines  //USE file.js  and  //DATA NAME file.json  in the director bring in figure.js and the body data of bodies.py.
CAM="x, y, z" (environment) overrides the camera, CAMWAY="t, x, y, z; t, x, y, z" moves it (cloth and faces ask which side the camera sees), DAY=1 = daylight."""
import json, math, os, re, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
name, luau, out = sys.argv[1:4]; quality = int(sys.argv[4]) if len(sys.argv) > 4 else 2; director = open(sys.argv[5], encoding="utf-8").read() if len(sys.argv) > 5 else ""
near = os.path.dirname(os.path.abspath(sys.argv[5])) if len(sys.argv) > 5 else ROOT  # lines in the director:  //USE file.js  puts a file in front (figure.js)  |  //DATA NAME file.json  a constant with the content of a file
find = lambda f: next(p for p in (os.path.join(near, f), os.path.join(ROOT, "tools/preview", f), f) if os.path.exists(p)); extra = "".join(open(find(f), encoding="utf-8").read() + "\n" for f in re.findall(r"^//USE (\S+)", director, re.M)) + "".join(f"const {n} = " + open(find(f), encoding="utf-8").read() + ";\n" for n, f in re.findall(r"^//DATA (\w+) (\S+)", director, re.M))
hand = re.search(r"//HAND (\[\[.*\]\])", director); hand = json.loads(hand.group(1)) if hand else [[0, 1.5, 3, -1]]
cam = re.search(r"//CAMERA \[([^\]]+)\]", director); cam = os.environ.get("CAM") or (cam.group(1) if cam else "0, 10, 24")
fig = json.load(open(os.environ["FIG"])) if os.environ.get("FIG") else None
if fig: hand = [[f / 60, *p["RightHand"]] for f, p in enumerate(fig["f"])]
bodyd = json.load(open(os.environ["BODY"])) if os.environ.get("BODY") else None; people = "nil"
if bodyd:  # joint + turn of every block -> middle of the block (sizes as in figure.js)
    BL = dict(hip=("LowerTorso", .06, 0, 1.5, .8, .9), chest=("UpperTorso", .85, 0, 1.68, 1.4, .95), head=("Head", .74, 0, 1.2, 1.2, 1.15), **{a + k: (("Right" if a == "r" else "Left") + n, *q) for a in "rl" for k, (n, *q) in dict(ua=("UpperArm", -.4, 0, .66, 1.0, .7), fa=("LowerArm", -.45, 0, .6, .95, .64), h=("Hand", -.2, 0, .5, .46, .56), th=("UpperLeg", -.36, 0, .74, 1.02, .8), sk=("LowerLeg", -.45, 0, .7, 1.05, .76), ft=("Foot", -.05, -.2, .72, .4, 1.14)).items()})
    people = "{ t0 = %g, fps = %g, " % (bodyd["t0"], bodyd["fps"]) + ", ".join(f'{w} = {{ ' + ", ".join('%s = { %s, { %s } }' % (BL[k][0], ", ".join(map(str, BL[k][1:])), ", ".join("{" + ",".join(f"{x:.4g}" for x in f) + "}" for f in fr)) for k, fr in bodyd["who"][w].items()) + " }" for w in ("hero", "foe")) + " }"
subprocess.run([sys.executable, os.path.join(ROOT, "tools/smoke/build_smoke.py")], check=True, stdout=subprocess.DEVNULL)
src = open(os.path.join(ROOT, "out/smoke.luau"), encoding="utf-8").read(); head = src[:src.index("local function run(name, kind)")]
lua = head + "\nlocal HAND = {" + ",".join("{" + ",".join(map(str, h)) + "}" for h in hand) + "}\n" + f'local NAME, Q = "{name}", {quality}\nlocal PICS = {"true" if os.environ.get("PICS") else "false"}\nM.workspace.CurrentCamera.CFrame = M.CFrame.new({cam})\n' + "local WAY: any = {" + ",".join("{" + q + "}" for q in os.environ.get("CAMWAY", "").split(";") if q.strip()) + "}\nlocal PEOPLE: any = " + people + r'''
kit.setQuality(Q)
if PICS then for name, i in kit.Textures.ids do if i == "" then kit.Textures.ids[name] = "pic://" .. name end end end
local function n(x) return string.format("%.3f", x) end
local function plainv(v) if type(v) == "number" then return n(v) elseif type(v) == "boolean" then return tostring(v) elseif type(v) == "string" then return '"' .. v .. '"' end
	if v.__t == "Color3" then return "[" .. n(v.R) .. "," .. n(v.G) .. "," .. n(v.B) .. "]" elseif v.__t == "Vector3" then return "[" .. n(v.X) .. "," .. n(v.Y) .. "," .. n(v.Z) .. "]" elseif v.__t == "Vector2" then return "[" .. n(v.X) .. "," .. n(v.Y) .. "]" elseif v.__t == "EnumItem" then return '"' .. v.Name .. '"' end
	local o = {} local list = if #v == 1 and type(v[1]) == "table" and not v[1].__t then v[1] else v
	for _, x in ipairs(list) do table.insert(o, plainv(x)) end return "[" .. table.concat(o, ",") .. "]" end
local function mat(c) local r = c.r return table.concat({ n(c.p.X), n(c.p.Y), n(c.p.Z), n(r[1]), n(r[2]), n(r[3]), n(r[4]), n(r[5]), n(r[6]), n(r[7]), n(r[8]), n(r[9]) }, ",") end
local ids, count = {}, 0
local function id(o) if not ids[o] then count += 1; ids[o] = count end return ids[o] end
local function num(v, d) if v == nil then return d end if type(v) == "number" then return v end return d end
local function wcf(o) local p = o.Parent if o.ClassName == "Attachment" then local at, own = rawget(o, "Position"), rawget(o, "CFrame") if own and at and own.Position.Magnitude > 0 and at.Magnitude == 0 then at = nil end return wcf(p) * (if at then M.CFrame.new(at) else o.CFrame) end return o.CFrame end
-- does a flat card or beam lie on the floor? (then the preview lifts it a little; everything else is drawn with its real corners)
local function lies(a, b, card) if card then return math.abs(a.r[5]) > .999 end return math.abs(a.p.Y - b.p.Y) < .001 and math.abs(a.r[5]) < .01 and math.abs(b.r[5]) < .01 end
local function props(e) local o = {} for _, k in { "Texture", "Color", "Size", "Transparency", "Lifetime", "Speed", "SpreadAngle", "Drag", "Acceleration", "Rotation", "RotSpeed", "ZOffset", "LightEmission", "Brightness", "Orientation", "Squash", "EmissionDirection", "Shape", "FlipbookLayout", "FlipbookMode", "FlipbookFramerate", "FlipbookStartRandom", "LockedToPart" } do local v = rawget(e, k) if v ~= nil then table.insert(o, '"' .. k .. '":' .. plainv(v)) end end return "{" .. table.concat(o, ",") .. "}" end
local character, root = M.character()
local rh = character:FindFirstChild("RightHand")
rh.CFrame = M.CFrame.new(0, 0, 0)
local prop, offset = if #HAND[1] > 4 then kit.Anims.prop(NAME, character) else nil, {}
if prop then for _, p in prop:GetChildren() do offset[p] = p.CFrame; print_("P [[" .. mat(p.CFrame) .. "]," .. plainv(p.Size) .. "," .. plainv(p.Color) .. "]") end end
local function hand(t) local a, b = HAND[1], HAND[#HAND] for i = 2, #HAND do if HAND[i][1] >= t then a, b = HAND[i - 1], HAND[i] break end a = HAND[i] end
	local k = if b[1] > a[1] then math.clamp((t - a[1]) / (b[1] - a[1]), 0, 1) else 0
	local at = M.Vector3.new(a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k, a[4] + (b[4] - a[4]) * k)
	rh.CFrame = if a[5] then M.CFrame.fromMatrix(at, M.Vector3.new(a[5], a[8], a[11]), M.Vector3.new(a[6], a[9], a[12]), M.Vector3.new(a[7], a[10], a[13])) else M.CFrame.new(at)
	for p, o in offset do p.CFrame = rh.CFrame * o end end
local actors: any = {}
local function turnOf(x, y, z, w) return M.Vector3.new(1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)), M.Vector3.new(2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)), M.Vector3.new(2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)) end
if PEOPLE then for _, who in { "hero", "foe" } do local m = M.Instance.new("Model", M.workspace); m.Name = who; actors[who] = { model = m, limbs = {} }
	local r = M.Instance.new("Part", m); r.Name = "HumanoidRootPart"; r.Transparency = 1; actors[who].root = r
	for name, d in PEOPLE[who] do local p = M.Instance.new("Part", m); p.Name = name; p.Size = M.Vector3.new(d[3], d[4], d[5]); p.Color = M.Color3.new(.6, .56, .6); p.Transparency = 0; table.insert(actors[who].limbs, { p, d }) end end end
local function act(t) if not PEOPLE then return end for _, a in actors do for _, l in a.limbs do local d = l[2]; local fr = d[6]; local x = math.clamp((t - PEOPLE.t0) * PEOPLE.fps, 0, #fr - 1.001); local i = math.floor(x); local q = x - i; local A, B = fr[i + 1], fr[i + 2]; local s = if A[4] * B[4] + A[5] * B[5] + A[6] * B[6] + A[7] * B[7] < 0 then -1 else 1
	local e = {}; for n = 1, 7 do e[n] = A[n] + (B[n] * (if n > 3 then s else 1) - A[n]) * q end; local L = math.sqrt(e[4] ^ 2 + e[5] ^ 2 + e[6] ^ 2 + e[7] ^ 2); local X, Y, Z = turnOf(e[4] / L, e[5] / L, e[6] / L, e[7] / L); l[1].CFrame = M.CFrame.fromMatrix(M.Vector3.new(e[1], e[2], e[3]) + Y * d[1] + Z * d[2], X, Y, Z); if l[1].Name == "LowerTorso" then a.root.CFrame = l[1].CFrame end end end end
act(0)
hand(0)
local t, dt, peak, moved = 0, 1 / 60, 0, 0
local h = kit.play(NAME, { character = if PEOPLE then actors.hero.model else character, targetCharacter = if PEOPLE then actors.foe.model else nil, seed = 42, ''' + os.environ.get("CTX", "") + r''' })
assert(h, "build error")
local accum, follow = {}, {}
while h.job.alive and t < 12 do
	t += dt
	act(t)
	hand(t) -- like Roblox: the animation moves the hand first, then the effect runs
	for i, q in WAY do
		local z = WAY[i + 1]
		if t >= q[1] or i == 1 then
			local u = if z then math.clamp((t - q[1]) / (z[1] - q[1]), 0, 1) else 0
			u = u * u * (3 - 2 * u)
			local e = z or q
			M.workspace.CurrentCamera.CFrame = M.CFrame.new(q[2] + (e[2] - q[2]) * u, q[3] + (e[3] - q[3]) * u, q[4] + (e[4] - q[4]) * u)
		end
	end
	M.step(dt)
	local parts, beams, live = {}, {}, 0
	for _, o in h.job.model:GetDescendants() do
		local film = false if PEOPLE then local q = o while q and q ~= h.job.model do if q:GetAttribute("Film") then film = true end q = q.Parent end end
		if film then if o:IsA("BasePart") then live += 1 end continue end
		if o:IsA("BasePart") then live += 1 end
		if o:IsA("BasePart") and num(rawget(o, "Transparency"), 0) < 0.995 then
			local s = o.Size local c = rawget(o, "Color") or M.Color3.new(.64, .64, .65)
			table.insert(parts, "[" .. id(o) .. ',"' .. (if o.ClassName == "Part" then (rawget(o, "Shape") and o.Shape.Name or "Block") else o.ClassName) .. '",' .. mat(o.CFrame) .. "," .. n(s.X) .. "," .. n(s.Y) .. "," .. n(s.Z) .. "," .. n(c.R) .. "," .. n(c.G) .. "," .. n(c.B) .. "," .. n(num(rawget(o, "Transparency"), 0)) .. "," .. (if o.Material and o.Material.Name == "Neon" then 1 elseif o.Material and ({ Slate = 1, Basalt = 1, Rock = 1, Fabric = 1, Sand = 1, Ground = 1, Concrete = 1, Wood = 1 })[o.Material.Name] then 2 else 0) .. "]")
		elseif o.ClassName == "Beam" and o.Enabled ~= false and o.Attachment0 then
			table.insert(beams, "[" .. id(o) .. "," .. plainv(o.Texture or "") .. ",[" .. mat(wcf(o.Attachment0)) .. "],[" .. mat(wcf(o.Attachment1)) .. "]," .. n(num(o.Width0, 1)) .. "," .. plainv(o.Color) .. "," .. plainv(o.Transparency) .. "," .. (if o.FaceCamera == false then 0 else 1) .. "," .. n(num(o.Width1, 1)) .. "," .. n(num(o.LightEmission, 0)) .. "," .. n(num(o.Brightness, 1)) .. "," .. (if o.FaceCamera == false and not lies(wcf(o.Attachment0), wcf(o.Attachment1)) then 1 else 0) .. "," .. n(num(o.CurveSize0, 0)) .. "," .. n(num(o.CurveSize1, 0)) .. "," .. num(o.Segments, 10) .. "," .. n(num(o.TextureSpeed, 0) * t % 1) .. "," .. n(num(o.ZOffset, 0)) .. "]")
		elseif o.ClassName == "Decal" and o.Face and o.Face.Name == "Top" and num(rawget(o, "Transparency"), 0) < 0.99 then -- flat card (Build.card): recorded like a flat beam without glow
			local p = o.Parent local h, w = M.CFrame.new(0, 0, p.Size.Z / 2), p.Size.X
			local up = lies(p.CFrame, p.CFrame, true) local tilt = if up then M.CFrame.new(0, 0, 0) else M.CFrame.fromMatrix(M.Vector3.new(0, 0, 0), M.Vector3.new(0, 0, 1), M.Vector3.new(-1, 0, 0), M.Vector3.new(0, 1, 0))
			table.insert(beams, "[" .. id(o) .. "," .. plainv(o.Texture or "") .. ",[" .. mat(p.CFrame * M.CFrame.new(0, 0, -p.Size.Z / 2) * tilt) .. "],[" .. mat(p.CFrame * h * tilt) .. "]," .. n(w) .. "," .. plainv(o.Color3 or o.Color) .. "," .. plainv(num(o.Transparency, 0)) .. ",0," .. n(w) .. ",0,1," .. (if up then 0 else 1) .. "]")
		elseif o.ClassName == "PointLight" then table.insert(beams, '["light",' .. mat(wcf(o.Parent)) .. "," .. plainv(o.Color) .. "," .. n(num(o.Brightness, 0)) .. "," .. n(num(o.Range, 8)) .. "]")
		elseif o.ClassName == "ParticleEmitter" then
			local e = o._emitted or 0
			if o.Enabled then accum[o] = (accum[o] or 0) + num(o.Rate, 0) * dt; local k = math.floor(accum[o]); accum[o] -= k; e += k end
			if o.LockedToPart and (e > 0 or follow[o]) then if e > 0 then follow[o] = t + 6 end if t < follow[o] then local p = wcf(o.Parent).Position print_("L [" .. id(o) .. "," .. n(t) .. "," .. n(p.X) .. "," .. n(p.Y) .. "," .. n(p.Z) .. "]") end end
			if e > 0 then local host = o.Parent rawset(o, "_emitted", 0) print_("E [" .. id(o) .. "," .. n(t) .. "," .. e .. ",[" .. mat(wcf(host)) .. "]," .. plainv(if host.ClassName == "Attachment" then M.Vector3.new(0, 0, 0) else host.Size) .. "," .. props(o) .. "]") end
		end
	end
	peak = math.max(peak, live)
	print_("F [" .. n(t) .. ",[" .. table.concat(parts, ",") .. "],[" .. table.concat(beams, ",") .. "]]")
end
print_("I " .. peak)
'''
lua = lua.replace("local MOCK_SRC", "local print_ = print\nlocal MOCK_SRC", 1)
with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as f: f.write(lua)
r = subprocess.run([luau, f.name], capture_output=True, text=True); os.unlink(f.name)
F, Em, Pr, warn, peak, Fol = [], [], [], [], "?", {}
for l in r.stdout.splitlines():
    if l.startswith("F "): F.append(l[2:])
    elif l.startswith("E "): Em.append(l[2:])
    elif l.startswith("L "): q = json.loads(l[2:]); Fol.setdefault(q[0], []).append(q[1:])
    elif l.startswith("P "): Pr.append(l[2:])
    elif l.startswith("I "): peak = l[2:]
    else: warn.append(l)
if r.returncode or not F or warn: print("PROBLEM", r.stderr[-1500:], *warn[:10], sep="\n")
if not F: sys.exit(1)
tx = open(os.path.join(ROOT, "src/VfxKit/Textures.luau"), encoding="utf-8").read(); names = {i: k for k, i in re.findall(r'(\w+) = "(rbxassetid://\d+)"', tx)}; names.update({'pic://' + k: k for k in re.findall(r'^\t(\w+) = ""', tx, re.M)})
pre = (re.search(r"//PRE ([\d.]+)", director) or [0, "0"])[1]; day = "true" if os.environ.get("DAY") else "false"
body = open(os.path.join(ROOT, "tools/preview/replay_scene.js"), encoding="utf-8").read()
open(out, "w", encoding="utf-8").write("const FR=[" + ",\n".join(F) + "];\nconst EM=[" + ",\n".join(Em) + "];\nconst FOL=" + json.dumps(Fol, separators=(",", ":")) + ";\nconst TEX=" + json.dumps(names) + ";\nconst PRE=" + pre + ";\nconst DAY=" + day + ";\nconst FIG=" + (json.dumps(fig, separators=(",", ":")) if fig else "null") + ",PROP=[" + ",".join(Pr) + "],CAMV=" + repr(round(math.atan2(*[float(cam.split(",")[i]) for i in (2, 0)]), 4)) + ";\n" + extra + "const DIRECT=(K,t)=>{" + "".join(open(find(f), encoding="utf-8").read() + "\n" for f in re.findall(r"^//INSIDE (\S+)", director, re.M)) + director + "\n};\n" + body)
print(f"{name}: {len(F)} frames, {len(Em)} particle bursts, at most {peak} parts at once -> {out}")
