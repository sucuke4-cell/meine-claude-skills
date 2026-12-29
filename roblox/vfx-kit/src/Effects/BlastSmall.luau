--!strict
-- BlastSmall: see VfxKit/Blast.luau. ctx.cf = place on the ground, ctx.scale = size, ctx.color = colour of the dust.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Blast.LIFE.small,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Blast.build(job, ctx, "small")
	end,
}
