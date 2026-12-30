--!strict
-- SmokeVeil: see VfxKit/Veils.luau. He hits a man out of smoke, the real one stands behind him. ctx.character / ctx.targetCharacter = both people. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Veils.LIFE.smoke,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Veils.build(job, ctx, "smoke")
	end,
}
