--!strict
-- ShadowGiant: see VfxKit/Marvels.luau: the shadow of the user stands up and does what he does. ctx.cf = feet of the user, ctx.scale = size, ctx.character and ctx.targetCharacter = whose limbs are read.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Marvels.LIFE.shade,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Marvels.build(job, ctx, "shade")
	end,
}
