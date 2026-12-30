--!strict
-- GravityWell: see VfxKit/Forces.luau. Weightless, ten times as heavy, a black hole that everything falls round, nothing, and back.
-- ctx.cf = feet of the user, ctx.target = feet of the target, ctx.character / ctx.targetCharacter = both people, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Forces.LIFE.gravity,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Forces.build(job, ctx, "gravity")
	end,
}
