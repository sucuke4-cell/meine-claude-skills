--!strict
-- SpeedLightning: see VfxKit/Speed.luau. The world gets slow, she runs round him and hits him from five sides; the lightning comes too late.
-- ctx.cf = feet of the user, ctx.target = feet of the target, ctx.character / ctx.targetCharacter = both people, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Speed.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Speed.build(job, ctx)
	end,
}
