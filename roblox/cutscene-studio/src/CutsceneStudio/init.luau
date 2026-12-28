-- CutsceneStudio: our own cutscenes for Roblox. A scene is one file with a list of shots, people and beats (see scenes/).
--   local Studio = require(ReplicatedStorage.CutsceneStudio)
--   Studio.setup({ MoveKit = require(...), SceneKit = require(...) })   and VfxKit = require(...) if a scene has `effects` (register them first)
--   Studio.play(require(scene), { place = workspace.Square, onEnd = function(why) end })   why: done | skipped | stopped
-- Client only. The server decides when a scene starts and what the player gets for it (src/Server).
local Show = require(script.Show)
local Stage = require(script.Stage)
local Studio = { Show = Show, Stage = Stage, Clock = require(script.Clock), Body = require(script.Body), Camera = require(script.Camera), Skip = require(script.Skip) }
function Studio.setup(kits: any) Show.kits = kits end
function Studio.make(scene: any, o: any): (any, any)
	local show = Show.new(scene, o)
	return show, Show.kits.SceneKit.Scene.new(show:spec(o and o.onEnd))
end
-- o: place, onEnd, skip = false (no skip button), keep = true (menus and players stay visible)
function Studio.play(scene: any, o: any?): any
	local q: any = if o then table.clone(o) else {}
	local undo: { () -> () } = {}
	local given = q.onEnd
	q.onEnd = function(why: string)
		for i = #undo, 1, -1 do pcall(undo[i]) end
		if given then given(why) end
	end
	local ok, first, run = pcall(Studio.make, scene, q)
	if not ok then
		warn("CutsceneStudio: the scene could not be built: " .. tostring(first)) -- the game must go on
		q.onEnd("stopped")
		return nil
	end
	if not q.keep then table.insert(undo, Stage.clear()) end
	run:play()
	if q.skip ~= false then table.insert(undo, Studio.Skip(run, scene.skipAfter)) end
	return run
end
return Studio
