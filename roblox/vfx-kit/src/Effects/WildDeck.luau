--!strict
-- WildDeck: four cards that can do things, a fifth that is he himself, and one that stays face down. Look and timing: VfxKit/Cards.luau
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx
return {
	kind = "burst",
	life = VfxKit.Cards.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Cards.build(job, ctx)
	end,
}
