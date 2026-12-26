local failed = 0
local function check(name, ok, info) if not ok then failed += 1 end; print((if ok then "ok    " else "FAIL  ") .. name .. (if ok or not info then "" else "  -> " .. tostring(info))) end
local V, CF = M.Vector3.new, M.CFrame.new
local view = function(u) return CF(0, 5, 20 + u), 60 end
local function plain(extra) local s = { name = "t", length = 2, shots = { { from = 0, to = 2, view = view } } }; for k, v in extra or {} do s[k] = v end; return Kit.Scene.new(s) end
local function idle() return M.renderCount() == 0 and M.guiCount() == 0 and #lighting._children == 0 and #removing == 0 and cam.CameraType == M.Enum.CameraType.Custom and Kit.Scene.current == nil end

-- the clock: cues once, in order, at any frame rate
for _, fps in { 15, 60, 144 } do
	local log = {}
	local s = plain({ cues = { { at = 1, run = function() table.insert(log, "b") end }, { at = 0, run = function() table.insert(log, "a") end }, { at = 2, run = function() table.insert(log, "c") end } }, onEnd = function(r) table.insert(log, r) end })
	s:play(); for _ = 1, fps * 3 do clock += 1 / fps; M.step(1 / fps) end
	check(`cues once and in order at {fps} fps`, table.concat(log, " ") == "a b c done", table.concat(log, " ")); check(`everything given back at {fps} fps`, idle())
end
-- a hitch of 1.2 s: real time goes on, late sounds are left out, game events are not
do
	local log = {}
	local s = plain({ cues = { { at = 0.5, run = function() table.insert(log, "sound") end }, { at = 0.6, must = true, run = function() table.insert(log, "door") end }, { at = 1.1, run = function() table.insert(log, "near") end } } })
	s:play(); M.step(0); clock += 1.2; M.step(0)
	check("hitch keeps real time", math.abs(s.t - 1.2) < 1e-6, s.t); check("hitch drops late sound, keeps the event", table.concat(log, " ") == "door near", table.concat(log, " "))
	s:skip(); check("skip after a hitch does not repeat", table.concat(log, " ") == "door near"); check("clean after skip", idle())
end
do -- skip, double skip, stop twice, death
	local n, ends = 0, {}
	local s = plain({ cues = { { at = 1.5, must = true, run = function() n += 1 end }, { at = 1.6, run = function() n += 100 end } }, onEnd = function(r) table.insert(ends, r) end })
	s:play(); M.step(0); s:skip(); s:skip(); s:stop(); check("skip fires the event once, sounds not", n == 1, n); check("onEnd once", table.concat(ends, " ") == "skipped", table.concat(ends, " "))
	n = 0; s = plain({ cues = { { at = 1.5, must = true, run = function() n += 1 end } }, onEnd = function(r) table.insert(ends, r) end }); s:play(); M.step(0)
	for _, c in table.clone(removing) do c.fn() end; check("death stops without the event", n == 0 and ends[2] == "stopped"); check("clean after death", idle())
end
do -- a second scene takes over, a cue stops its own scene
	local a, b = plain(), plain(); cam.FieldOfView = 71; a:play(); M.step(0); b:play(); M.step(0)
	check("second scene takes over", a.state == "over" and b.state == "play" and Kit.Scene.current == b); b:stop(); check("camera of the game comes back", idle() and cam.FieldOfView == 71, cam.FieldOfView)
	local s; s = plain({ cues = { { at = 0, run = function() s:stop() end }, { at = 0, run = function() error("must not run") end } } }); s:play(); M.step(0); check("a cue may stop its scene", s.state == "over" and s.cueErrors == 0 and idle())
end
do -- one broken layer
	local seen, hidden = 0, false; warned = {}; table.clear(warned)
	local s = plain({ layers = { { name = "bad", from = 0, to = 2, update = function() error("boom") end, hide = function() hidden = true end }, { name = "good", from = 0, to = 2, update = function() seen += 1 end, hide = function() end } } })
	s:play(); for _ = 1, 5 do clock += 1 / 60; M.step(0) end; check("a broken layer is switched off, the rest lives", seen == 5 and hidden and s.broken[s.spec.layers[1]] == true, seen); s:stop()
end
do -- light: blend, restore, clock over midnight, foreign effects paused
	local old = M.Instance.new("BloomEffect", lighting); old.Enabled = true; local isa = old.IsA; rawset(old, "IsA", function(_, c) return c == "PostEffect" or c == "BloomEffect" end)
	local air = M.Instance.new("Atmosphere", lighting)
	lighting.ClockTime = 23
	local s = plain({ looks = { { at = 0, fade = 1, look = { Lighting = { ClockTime = 1 }, Color = { Contrast = 1 } } }, { at = 1.2, fade = 0.5, look = { Bloom = { Intensity = 2 } } } } })
	s:seek(0.5); check("clock goes the short way", math.abs(lighting.ClockTime % 24) < 1e-6, lighting.ClockTime); check("game effects paused", old.Enabled == false and air.Parent == nil)
	s:seek(1); check("look arrives", lighting.ClockTime == 1 and lighting:FindFirstChild("SceneColor").Contrast == 1)
	s:seek(2); check("look not mentioned any more fades out", lighting:FindFirstChild("SceneColor").Contrast == 0 and lighting.ClockTime == 23 and lighting:FindFirstChild("SceneBloom").Intensity == 2)
	s:stop(); check("light restored", lighting.ClockTime == 23 and old.Enabled and air.Parent == lighting and #lighting._children == 2, #lighting._children)
	old:Destroy(); air:Destroy(); lighting.ClockTime = 14
end
do -- calm setting, and the camera is free of shake there
	local s = plain({ kicks = { { at = 0, power = 1, half = 1 } }, flashes = { { at = 0, len = 1, power = 1 } } })
	s:seek(0.1); local shaken = (cam.CFrame.Position - s.view.Position).Magnitude; local strong = 1 - s.flash.BackgroundTransparency
	Kit.Scene.calm = true; s:seek(0.1); check("calm: no shake, soft flash", shaken > 0.01 and (cam.CFrame.Position - s.view.Position).Magnitude < 1e-9 and math.abs((1 - s.flash.BackgroundTransparency) - strong / 4) < 1e-6); Kit.Scene.calm = false; s:stop()
end
do -- pool
	local p = Kit.Pool.new(M.workspace, "p"); local tpl = M.Instance.new("Part"); local l = p:fill(tpl, 3)
	p:move(l[1], CF(1, 2, 3)); p:move(l[2], nil); check("a parked part is not sent again", p.count == 1); p:flush(); check("pool moves", l[1].CFrame.Position.Y == 2 and l[2].CFrame.Position.Y == 20000)
	p:move(l[1], nil); p:flush(); check("pool parks", l[1].CFrame.Position.Y == 20000); p:destroy(); tpl:Destroy()
end
do -- the checker must find planted mistakes
	local at = function() return V(0, 5, 0) end
	local function finds(spec, word) for _, i in Kit.Check.run(plain(spec)) do if i.text:find(word, 1, true) then return true end end return false end
	check("finds a gap", finds({ shots = { { from = 0, to = 1, view = view }, { from = 1.3, to = 2, view = view } } }, "gap"))
	check("finds an overlap", finds({ shots = { { from = 0, to = 1.2, view = view }, { from = 1, to = 2, view = view } } }, "overlaps"))
	check("finds a jerk", finds({ shots = { { from = 0, to = 2, view = function(u) return CF(0, 5, if u > 0.5 then 24 else 20), 60 end } } }, "jerks"))
	check("finds a weak cut", finds({ shots = { { from = 0, to = 1, view = view, subject = at }, { from = 1, to = 2, view = view, subject = at } } }, "looks like a mistake"))
	check("finds a lost subject", finds({ shots = { { from = 0, to = 2, view = view, subject = function() return V(90, 5, 0) end } } }, "out of the picture"))
	check("finds a camera in the subject", finds({ shots = { { from = 0, to = 2, view = view, subject = function() return V(0, 5, 20.5) end } } }, "inside the subject"))
	check("finds a broken flow", finds({ shots = { { from = 0, to = 1, view = view, flows = true }, { from = 1, to = 2, view = function() return CF(0, 50, 0), 60 end } } }, "is meant to flow"))
	check("finds dangerous flashing", finds({ flashes = { { at = 0, len = .1, power = 1 }, { at = .2, len = .1, power = 1 }, { at = .4, len = .1, power = 1 }, { at = .6, len = .1, power = 1 } } }, "flashes"))
	check("finds a light jump", finds({ looks = { { at = 0, fade = 1, look = {} }, { at = .5, fade = 1, look = {} } } }, "light jumps"))
	check("a clean scene has no findings", #Kit.Check.run(plain()) == 0, #Kit.Check.run(plain()))
end
do -- Tracks with a fake animator
	local function track(len) return { Length = len, TimePosition = 0, w = 0, playing = false, Play = function(s, _, w) s.playing = true; s.w = w end, Stop = function(s) s.playing = false end, AdjustWeight = function(s, w) s.w = w end, Destroy = function() end } end
	local list = { track(1), track(2) }; local n = 0
	local tr = Kit.Tracks.new({ LoadAnimation = function() n += 1; return list[n] end }, { { from = 0, to = 1.5, loop = true }, { from = 1.5, to = 3, start = 0.5 } })
	tr:update(1.25); check("track follows the clock and loops", math.abs(list[1].TimePosition - 0.25) < 1e-9 and list[1].playing and not list[2].playing)
	tr:update(1.575); check("two tracks cross-fade", math.abs(list[1].w - 0.5) < 1e-6 and math.abs(list[2].w - 0.5) < 1e-6 and math.abs(list[2].TimePosition - 0.575) < 1e-9)
	tr:update(0.5); check("clock can go back", list[1].playing and not list[2].playing); tr:destroy(); check("tracks stop", not list[1].playing)
end
do -- the example
	local live, reason = M.live, nil
	local s = make(function(r) reason = r end); check("example: camera and rhythm", Kit.Check.print(s))
	s:play(); local made = M.live; for _ = 1, 60 * 12 do clock += 1 / 60; M.step(0) if reason then break end end
	check("example runs to its end", reason == "done" and #warned == 1, table.concat(warned, " | ")); check("example leaves nothing behind", idle() and M.live == live, M.live - live)
	s = make(); local start = M.live; s:seek(3); local a = M.workspace:GetDescendants()[10].CFrame.Position; s:seek(9); s:seek(3); local b = M.workspace:GetDescendants()[10].CFrame.Position
	check("the same moment is always the same picture", (a - b).Magnitude < 1e-9); s:stop()
end
print(if failed == 0 then "ALL PASS" else failed .. " FAILED")
