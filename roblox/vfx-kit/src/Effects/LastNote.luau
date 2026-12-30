--!strict
-- LastNote: he conducts; an orchestra of light plays, every beat is a blow, two giant cymbals close on the last note. Look and timing: VfxKit/Orchestra.luau
local VfxKit = require(script.Parent.Parent.VfxKit)
type Job = VfxKit.Job
type Ctx = VfxKit.Ctx
return {
	kind = "burst",
	life = VfxKit.Orchestra.LIFE,
	build = function(job: Job, ctx: Ctx)
		VfxKit.Orchestra.build(job, ctx)
	end,
}
