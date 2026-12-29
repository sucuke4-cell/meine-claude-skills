--!strict
-- CutInk: see VfxKit/Cuts.luau: three strokes that tear open at the click of the sheath. ctx.cf = feet of the attacker, looking at the target, ctx.scale = size, ctx.blade = the real sword (optional).
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Cuts.LIFE.ink,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Cuts.build(job, ctx, "ink")
	end,
}
