--!strict
-- GlassDouble: see VfxKit/Marvels.luau: a mirror rises, the picture in it comes out and hits back. ctx.cf = feet of the user, ctx.scale = size, ctx.character and ctx.targetCharacter = whose limbs are read.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Marvels.LIFE.mirror,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Marvels.build(job, ctx, "mirror")
	end,
}
