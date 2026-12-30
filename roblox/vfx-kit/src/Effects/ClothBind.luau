--!strict
-- ClothBind: see VfxKit/Veils.luau. A long red silk binds ctx.target and spins him out like a top. ctx.character / ctx.targetCharacter = both people. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Veils.LIFE.cloth,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Veils.build(job, ctx, "cloth")
	end,
}
