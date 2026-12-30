--!strict
-- BoltBlack: see VfxKit/Bolts.luau (kind black). ctx.cf = feet of the user, looking at the target, ctx.target = feet of the target (optional), ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Bolts.LIFE.black,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Bolts.build(job, ctx, "black")
	end,
}
