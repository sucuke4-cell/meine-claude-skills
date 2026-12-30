--!strict
-- ToyGlobe: a music box grows out of the floor, its key is turned, the target shrinks into the snow globe on top, dances, and is shot back into its own boots. Look and timing: VfxKit/Toy.luau
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx
return {
	kind = "burst",
	life = VfxKit.Toy.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Toy.build(job, ctx)
	end,
}
