--!strict
-- PuppetThreads: see VfxKit/Puppet.luau. Ten threads, he has to dance, needles sew him into the air, two fingers cut.
-- ctx.cf = feet of the user, ctx.target = feet of the target, ctx.character / ctx.targetCharacter = both people, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Puppet.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Puppet.build(job, ctx)
	end,
}
