--!strict
-- DawnLight: see VfxKit/Forces.luau. Wings of feathers take the blows, the sky opens, five spears fence him in, light takes the dark out of him.
-- ctx.cf = feet of the user, ctx.target = feet of the target, ctx.character / ctx.targetCharacter = both people, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Forces.LIFE.light,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Forces.build(job, ctx, "light")
	end,
}
