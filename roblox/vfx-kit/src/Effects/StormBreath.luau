--!strict
-- StormBreath: see VfxKit/Breath.luau. ctx.target = where it hits (default 24 studs ahead), ctx.color / ctx.accent = another colour, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Breath.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Breath.build(job, ctx, "storm")
	end,
}
