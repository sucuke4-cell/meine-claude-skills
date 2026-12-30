--!strict
-- DeleteFile: see VfxKit/Delete.luau. The target is marked like a file, a window opens, it comes apart into blocks. And UNDO.
-- ctx.cf = feet of the user, ctx.target = feet of the target, ctx.character / ctx.targetCharacter = both people, ctx.scale = size, ctx.paint and ctx.ground = colours (see Ctx).
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Delete.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Delete.build(job, ctx)
	end,
}
