--!strict
-- CutPrism: see VfxKit/Cuts.luau: crystals run to the target, light goes in white and comes out in colours. ctx.cf = feet of the attacker, looking at the target, ctx.scale = size, ctx.blade = the real sword (optional).
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Cuts.LIFE.prism,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Cuts.build(job, ctx, "prism")
	end,
}
