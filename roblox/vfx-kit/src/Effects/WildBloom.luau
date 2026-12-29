--!strict
-- WildBloom: see VfxKit/Wonders.luau. Plants out of the floor hold ctx.target. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Wonders.LIFE.grow,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Wonders.build(job, ctx, "grow")
	end,
}
