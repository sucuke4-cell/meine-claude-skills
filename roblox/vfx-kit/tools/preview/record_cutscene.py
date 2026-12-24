"""Film a cutscene (an effect that uses kit.Cutscene + kit.Swarm) exactly as its Luau code draws it: parts, glow pictures, figure, light, camera, cover, bars.
    python3 tools/preview/record_cutscene.py LastMinute <luau binary> <textures> film.mp4 0-36@30 [w h]      whole film, rendered in parallel pieces
    python3 tools/preview/record_cutscene.py LastMinute <luau binary> <textures> sheet.jpg 1,4.5,8.2 [w h]   only these moments (seconds of work)
Because every scene is a pure function of the time, any moment can be shown directly. env: Q=0..3 quality, JOBS=4 pieces at once.
NOT Roblox: light, sky and bloom are imitated. Studio stays the judge."""
import json, os, re, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
name, luau, tex, out, when = sys.argv[1:6]; w, h = sys.argv[6:8] if len(sys.argv) > 7 else ("1280", "720")
subprocess.run([sys.executable, os.path.join(ROOT, "tools/smoke/build_smoke.py")], check=True, stdout=subprocess.DEVNULL)
src = open(os.path.join(ROOT, "out/smoke.luau"), encoding="utf-8").read(); head = src[:src.index("local function run(name, kind)")]
LUA = r'''
kit.setQuality(Q)
local function n(x) local s = string.format("%.3f", x) return (s:gsub("%.?0+$", "")) end
local function rgb(c) return n(c.R) .. "," .. n(c.G) .. "," .. n(c.B) end
local function mat(c) local r = c.r return table.concat({ n(c.p.X), n(c.p.Y), n(c.p.Z), n(r[1]), n(r[2]), n(r[3]), n(r[4]), n(r[5]), n(r[6]), n(r[7]), n(r[8]), n(r[9]) }, ",") end
local MT = { Brick = 1, WoodPlanks = 2, Metal = 3, Wood = 4 }
local SH = { Block = 0, Ball = 1, Cylinder = 2 }
local character = M.characterR6()
local job = assert(kit.play(NAME, { character = character, seed = 42 }), "build error").job
local cut, sw = job.data.cut, job.data.swarm
local extra = {}
local most = 0
for _, t in TIMES do
	M.step(t - job.t)
	if not job.alive then break end
	most = math.max(most, sw.last)
	local parts, cards = {}, {}
	local function dump(o, kind) if (rawget(o, "Transparency") or 0) > 0.985 or math.abs(o.CFrame.p.Y) > 30000 then return end
		local s, c = o.Size, rawget(o, "Color") or M.Color3.new(.64, .64, .65)
		table.insert(parts, "[" .. (kind or SH[rawget(o, "Shape") and o.Shape.Name or "Block"]) .. "," .. mat(o.CFrame) .. "," .. n(s.X) .. "," .. n(s.Y) .. "," .. n(s.Z) .. "," .. rgb(c) .. "," .. n(o.Transparency or 0) .. "," .. (if o.Material and o.Material.Name == "Neon" then 1 else 0) .. "," .. (o.Material and MT[o.Material.Name] or 0) .. "]") end
	local light = ""
	for _, o in job.model:GetDescendants() do
		if o.ClassName == "PointLight" and o.Color then light = mat(o.Parent.CFrame) .. "," .. rgb(o.Color) .. "," .. n(o.Brightness) .. "," .. n(o.Range)
		elseif o.ClassName == "Part" and o.Name ~= "Void" and o.Parent then dump(o, if o.Parent.Name == "Actor" then '"' .. o.Name .. '"' else nil) end
	end
	for _, s in sw.sprites do if s.gui.Enabled then local p = s.holder.CFrame.p
		table.insert(cards, "[" .. n(p.X) .. "," .. n(p.Y) .. "," .. n(p.Z) .. "," .. n(s.gui.Size[1]) .. "," .. rgb(s.image.ImageColor3) .. "," .. n(s.image.ImageTransparency) .. "," .. n(s.gui.StudsOffset.Z) .. "," .. n(s.gui.Brightness) .. ',"' .. s.name .. '"]') end end
	local flats = {}
	for _, f in sw.flats do if f.beam.Enabled then
		table.insert(flats, "[" .. mat(f.holder.CFrame) .. "," .. n(f.beam.Width0) .. "," .. rgb(f.beam.Color[1]) .. "," .. n(f.beam.Transparency[1]) .. "," .. n(f.beam.Brightness) .. ',"' .. f.name .. '"]') end end
	local a = cut.state local m = a.mood
	print("F [" .. n(t) .. ",[" .. table.concat(parts, ",") .. "],[" .. table.concat(cards, ",") .. "],[" .. light .. "],[" .. table.concat({ mat(cut.camera.CFrame), n(a.fov), rgb(a.coverColor), n(a.cover), n(a.bars) }, ",") .. "],["
		.. (if m.void then "1," .. rgb(m.void) else "0,0,0,0") .. "," .. rgb(m.ambient) .. "," .. n(m.brightness) .. "," .. rgb(m.fog or M.Color3.new(0, 0, 0)) .. "," .. n(m.fogEnd or 0) .. ',"' .. a.tag .. '"],[' .. table.concat(flats, ",") .. "]]")
end
local all = 0
for _, o in job.model:GetDescendants() do if o.ClassName == "Part" then all += 1 end end
print("I " .. most .. " swarm parts at most, " .. all .. " parts in all (with those that wait), " .. sw.dropped .. " dropped")
'''
def scene(times, path):
    lua = head.replace("local MOCK_SRC", "local print = print\nlocal MOCK_SRC", 1) + f'\nlocal NAME, Q, TIMES = "{name}", {os.environ.get("Q", "3")}, {{{",".join(f"{t:.4f}" for t in times)}}}\n' + LUA
    f = path + ".luau"; open(f, "w", encoding="utf-8").write(lua)
    r = subprocess.run([luau, f], capture_output=True, text=True)
    F = [l[2:] for l in r.stdout.splitlines() if l.startswith("F ")]; other = [l for l in r.stdout.splitlines() if not l.startswith("F ")]
    if r.returncode or not F or any("WARN" in l for l in other): print("PROBLEM", r.stderr[-1500:], *other[:8], sep="\n"); sys.exit(1)
    body = open(os.path.join(ROOT, "tools/preview/cutscene_scene.js"), encoding="utf-8").read()
    open(path, "w", encoding="utf-8").write("const FR=[" + ",\n".join(F) + "];\n" + body); return other[-1]
def render(sc, o, ts): return subprocess.Popen(["node", os.path.join(ROOT, "tools/cine/render.mjs"), sc, tex, o, ts, w, h], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
d = tempfile.mkdtemp(prefix="cut_"); m = re.match(r"([\d.]+)-([\d.]+)@(\d+)$", when)
def check(ps):
    for p in ps:
        o = p.communicate()[0]
        if p.returncode: print(o); sys.exit(1)
if not m:
    ts = [float(x) for x in when.split(",")]; print(scene(ts, d + "/s.js")); check([render(d + "/s.js", os.path.abspath(out), ",".join(map(str, range(len(ts)))))])
else:
    a, b, fps = float(m[1]), float(m[2]), int(m[3]); N = round((b - a) * fps); J = int(os.environ.get("JOBS", "4")); K = J * 2; cuts = [N * i // K for i in range(K + 1)]; todo = []; run = []
    for i in range(K): print(scene([a + f / fps for f in range(cuts[i], cuts[i + 1])], f"{d}/{i}.js"))
    for i in range(K):
        if len(run) == J: check([run.pop(0)])
        run.append(render(f"{d}/{i}.js", f"{d}/{i}.mp4", f"0-{cuts[i + 1] - cuts[i]}@1"))
    check(run); open(d + "/l.txt", "w").write("".join(f"file {d}/{i}.mp4\n" for i in range(K)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-r", str(fps), "-f", "concat", "-safe", "0", "-i", d + "/l.txt", "-vf", f"setpts=N/{fps}/TB", "-r", str(fps), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)
print("->", out)
