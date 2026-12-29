--!strict
-- MoltenHammer: see VfxKit/Wonders.luau. A crown of liquid metal rises at ctx.target and turns to steel. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Wonders.LIFE.forge,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Wonders.build(job, ctx, "forge")
	end,
}
