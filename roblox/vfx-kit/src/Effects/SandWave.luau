--!strict
-- SandWave: see VfxKit/Forces.luau. He runs on the spot, the ground swallows him (the last thing is his hand) and spits him out in a pillar.
-- ctx.cf = feet of the user, ctx.target = feet of the target, ctx.character / ctx.targetCharacter = both people, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Forces.LIFE.sand,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Forces.build(job, ctx, "sand")
	end,
}
