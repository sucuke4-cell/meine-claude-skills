--!strict
-- GaleSpiral: see VfxKit/Veils.luau. Three punches led past her, then a whirl carries the man off. ctx.character / ctx.targetCharacter = both people. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Veils.LIFE.wind,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Veils.build(job, ctx, "wind")
	end,
}
