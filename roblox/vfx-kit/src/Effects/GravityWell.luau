--!strict
-- GravityWell: see VfxKit/Arts.luau. Black hole above ctx.target. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Arts.LIFE.gravity,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Arts.build(job, ctx, "gravity")
	end,
}
