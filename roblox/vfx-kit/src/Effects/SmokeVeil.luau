--!strict
-- SmokeVeil: see VfxKit/Arts.luau. The user vanishes in smoke and steps out at ctx.target. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Arts.LIFE.smoke,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Arts.build(job, ctx, "smoke")
	end,
}
