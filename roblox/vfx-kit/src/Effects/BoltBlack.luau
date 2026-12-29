--!strict
-- BoltBlack: see VfxKit/Bolts.luau. ctx.cf = middle, on the floor, ctx.scale = size.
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
