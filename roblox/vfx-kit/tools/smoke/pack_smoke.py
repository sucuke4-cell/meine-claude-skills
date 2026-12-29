"""python3 tools/smoke/pack_smoke.py CombatPack.luau SoundKit.luau out.luau && luau out.luau : plays every effect of the pack in the mock Roblox, with sound.
Checks: starts without error, every layer has a picture, bursts really emit, sounds are played, loops stop, nothing is left behind. No picture, no sound: logic only."""
import sys, os
q = lambda t: '[====[\n' + t + ']====]'; here = os.path.dirname(os.path.abspath(__file__)); r = lambda p: open(p, encoding='utf-8').read()
open(sys.argv[3], 'w').write('local MOCK, PACK, KIT = ' + ', '.join(q(r(p)) for p in (here + '/mock.luau', sys.argv[1], sys.argv[2])) + r'''
local M = loadstring(MOCK, "mock")()
local now, queue, warned = 0, {}, 0
local function later(t, f) table.insert(queue, { t = now + t, f = f }) end
local function run(sec) local stop = now + sec; while true do local k; for i, q in queue do if q.t <= stop and (not k or q.t < queue[k].t) then k = i end end; if not k then break end; local q = table.remove(queue, k); now = math.max(now, q.t); q.f() end; now = stop end
local sounds = 0
local make = { new = function(c, p) local o = M.Instance.new(c, p); if c == "Sound" then sounds += 1; o.Ended = { Once = function(_, f) if not o.Looped then later(2, f) end end } end return o end }
local services = { Debris = { AddItem = function(_, o, t) later(t, function() if o.Parent then o:Destroy() end end) end }, TweenService = { Create = function() return { Play = function() end } end }, SoundService = M.Instance.new("Folder") }
local env = setmetatable({ game = { GetService = function(_, n) return services[n] end }, workspace = M.workspace, Instance = make, Vector3 = M.Vector3, Vector2 = M.Vector2, CFrame = M.CFrame, Color3 = M.Color3, NumberSequence = M.NumberSequence, NumberSequenceKeypoint = M.NumberSequenceKeypoint, ColorSequence = M.ColorSequence, ColorSequenceKeypoint = M.ColorSequenceKeypoint, NumberRange = M.NumberRange, Random = { new = function() return { NextInteger = function(_, a, b) return math.random(a, b) end, NextNumber = function(_, a, b) return a + (b - a) * math.random() end } end }, Enum = M.Enum, TweenInfo = { new = function() return {} end }, task = { delay = later }, warn = function(...) warned += 1; print("WARN", ...) end }, { __index = _G })
local function load(src, name) local f, e = loadstring(src, name); assert(f, e); setfenv(f, env); return f() end
local Pack, Kit = load(PACK, "Pack"), load(KIT, "Kit")
for k in Pack.Pictures do Pack.Pictures[k] = "1" end
for _, e in Kit.List do for _, f in e.files do Kit.Ids[f] = "rbxassetid://1" end end
local bad, n, loops = 0, 0, 0
for _, quality in { 1, 0.4 } do
	for _, name in Pack.names() do
		local before, had = M.live, sounds
		local fx = Pack.play(name, M.CFrame.new(M.Vector3.new(0, 3, 0)), { Quality = quality, SoundKit = Kit })
		assert(fx, name)
		local emitted, enabled = 0, 0
		run(1.5)
		for _, d in fx.Part:GetDescendants() do if d.ClassName == "ParticleEmitter" or d.ClassName == "Beam" then emitted += d._emitted or 0; if d.Enabled then enabled += 1 end end end
		if fx.Part.Parent and enabled > 0 then loops += 1; fx:Stop() end
		run(12)
		local why = if emitted == 0 and enabled == 0 then "shows nothing" elseif sounds == had then "silent" elseif M.live ~= before then (M.live - before) .. " things left behind" else nil
		n += 1
		if why then bad += 1; print("FAIL", name, why) end
	end
end
for name in Kit.List do local s = Kit.play(name); assert(s and s.SoundId ~= "", name); if s.Looped then Kit.stop(s) end end
run(30)
print(string.format("%d plays, %d loops, %d sounds, %d warnings: %s", n, loops, sounds, warned, if bad + warned == 0 then "ALL PASS" else bad .. " FAIL"))
''')
