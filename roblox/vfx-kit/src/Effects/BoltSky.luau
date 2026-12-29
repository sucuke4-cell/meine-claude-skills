--!strict
-- BoltSky: see VfxKit/Bolts.luau. ctx.cf = the place that is hit, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Bolts.LIFE.sky,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Bolts.build(job, ctx, "sky")
	end,
}
