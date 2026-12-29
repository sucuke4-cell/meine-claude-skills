--!strict
-- Resonance: see VfxKit/Wonders.luau. Three claps, the sand on the floor shows the tone. ctx.cf = feet of the user, ctx.scale = size.
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx

return {
	kind = "burst",
	life = VfxKit.Wonders.LIFE.sound,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Wonders.build(job, ctx, "sound")
	end,
}
