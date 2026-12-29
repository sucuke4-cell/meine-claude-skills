--!strict
-- ClothBind: see VfxKit/Arts.luau. Cloth out of the sleeve wraps ctx.target. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Arts.LIFE.cloth,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Arts.build(job, ctx, "cloth")
	end,
}
