--!strict
-- BoltArc: see VfxKit/Bolts.luau. ctx.points = 2 to 4 places the current jumps to, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Bolts.LIFE.arc,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Bolts.build(job, ctx, "arc")
	end,
}
