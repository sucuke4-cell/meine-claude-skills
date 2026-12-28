-- Plays a scene the way the game does (Studio.play), from the first to the last frame, three times: to the end, skipped, stopped. Nothing may stay behind.
env.UDim2, env.UDim, env.Rect = M.UDim2, M.UDim, M.Rect
local gui = M.Instance.new("PlayerGui")
gui.Parent = M.workspace
M.game:GetService("Players").LocalPlayer = { CharacterRemoving = { Connect = function() return { Disconnect = function() end } end }, FindFirstChildOfClass = function() return gui end }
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
local cleared, given = 0, 0
Studio.Stage.clear = function() cleared += 1; return function() given += 1 end end
Studio.Stage.sky = function() cleared += 1; return function() end, function() given += 1 end end
Studio.Show.kits.MoveKit.Doll.start = function() end
local function count() return #M.workspace:GetDescendants() end
local before, lit = count(), {}
for _, o in M.workspace:GetDescendants() do if o.ClassName == "PointLight" then lit[o] = o.Brightness end end
for _, how in { "done", "skipped", "stopped" } do
	local why = nil
	local run = Studio.play(scene, { place = place, skip = false, onEnd = function(w) why = w end, figure = function(name) return W.person(name, M.Vector3.new(0, 0, 0), M.Vector3.new(0, 0, -1), {}).Character end })
	assert(run, "it did not start")
	local n = 0
	while why == nil do
		W.now += 1 / 30
		n += 1
		run:advance(1 / 30)
		kit.Doll.step(1 / 30)
		if Vfx then for _, c in table.clone(M.game:GetService("RunService").Heartbeat.list) do c.fn(1 / 30) end end
		if n == 200 and how == "skipped" then run:skip() elseif n == 200 and how == "stopped" then run:stop() end
		assert(n < 5000, "it never ends")
	end
	assert(why == how, "ended as " .. why .. ", not as " .. how)
	assert(cleared == given, "something was not given back")
	local live = M.workspace:FindFirstChild("VfxKit_Live") -- VfxKit keeps its own empty folder
	if live then assert(#live:GetChildren() == 0, "an effect goes on after " .. how); live.Parent = nil end
	assert(count() <= before, (count() - before) .. " things stay behind after " .. how)
	for o, b in lit do assert(o.Brightness == b, "a lamp stays dark") end
	say(how .. ": " .. n .. " frames, nothing left")
end
say("SCENE PASSES")
