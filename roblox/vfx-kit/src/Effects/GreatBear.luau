--!strict
-- GreatBear: seven stars are joined with a finger, the Great Bear climbs down, strikes once and goes back to the sky. Look and timing: VfxKit/Stars.luau
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx
return {
	kind = "burst",
	life = VfxKit.Stars.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Stars.build(job, ctx)
	end,
}
