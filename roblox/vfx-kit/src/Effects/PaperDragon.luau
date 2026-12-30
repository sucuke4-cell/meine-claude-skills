--!strict
-- PaperDragon: see VfxKit/Paper.luau. A clap, a scroll, a hundred pages fold into a dragon that bites.
-- ctx.cf = feet of the user, ctx.target = feet of the target, ctx.character / ctx.targetCharacter = both people, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Paper.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Paper.build(job, ctx)
	end,
}
