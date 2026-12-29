--!strict
-- TideBreaker: see VfxKit/Marvels.luau: a breaking wave rolls over the target. ctx.cf = feet of the user, ctx.scale = size, ctx.character and ctx.targetCharacter = whose limbs are read.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Marvels.LIFE.tide,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Marvels.build(job, ctx, "tide")
	end,
}
