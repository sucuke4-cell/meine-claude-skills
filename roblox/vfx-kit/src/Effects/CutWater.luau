--!strict
-- CutWater: see VfxKit/Cuts.luau. ctx.cf = feet of the attacker, looking at the target, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Cuts.LIFE.water,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Cuts.build(job, ctx, "water")
	end,
}
