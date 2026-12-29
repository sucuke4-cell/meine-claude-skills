--!strict
-- GaleSpiral: see VfxKit/Arts.luau. A whirl walks from the user to ctx.target. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Arts.LIFE.wind,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Arts.build(job, ctx, "wind")
	end,
}
