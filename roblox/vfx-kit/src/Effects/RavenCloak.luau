--!strict
-- RavenCloak: see VfxKit/Marvels.luau: the user falls apart into ravens and comes back out of the flock. ctx.cf = feet of the user, ctx.scale = size, ctx.character and ctx.targetCharacter = whose limbs are read.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Marvels.LIFE.swarm,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Marvels.build(job, ctx, "swarm")
	end,
}
