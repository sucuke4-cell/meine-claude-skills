--!strict
-- StillSecond: see VfxKit/Wonders.luau. Time stands for three seconds, all blows land at once. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Wonders.LIFE.still,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Wonders.build(job, ctx, "still")
	end,
}
