--!strict
-- SandWave: see VfxKit/Arts.luau. Three waves of sand run to ctx.target. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Arts.LIFE.sand,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Arts.build(job, ctx, "sand")
	end,
}
