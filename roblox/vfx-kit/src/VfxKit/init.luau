--!strict
-- VfxKit: reusable Roblox VFX architecture (our own, 2026-12-21).
--   VfxKit.register(name, effect)   add an effect definition (see Effects/*.luau)
--   VfxKit.play(name, ctx) -> Handle  play it on this client; handle:stop() for loops (auras)
--   VfxKit.perform(name, ctx)       character animation + effect, in time with each other
--   VfxKit.setQuality(0..3), VfxKit.stopAll()
-- Stages: bursts plan Anticipation -> Charge -> Release -> Impact -> Residual -> Cleanup;
--         auras plan Activation -> Formation -> Idle loop -> Movement response -> Deactivation.
-- Client only. The server validates and replicates with VfxKit.Net (one RemoteEvent).
local Runner = require(script.Runner)
local Build = require(script.Build)
local Motion = require(script.Motion)
local Screen = require(script.Screen)
local Quality = require(script.Quality)
local Textures = require(script.Textures)
local Char = require(script.Char)
local Lightning = require(script.Lightning)
local Breath = require(script.Breath)
local Blast = require(script.Blast)
local Cuts = require(script.Cuts)
local Bolts = require(script.Bolts)
local Veils = require(script.Veils)
local Forces = require(script.Forces)
local Speed = require(script.Speed)
local Puppet = require(script.Puppet)
local Shapes = require(script.Shapes)
local Toy = require(script.Toy)
local Orchestra = require(script.Orchestra)
local Stars = require(script.Stars)
local Cards = require(script.Cards)
local Paper = require(script.Paper)
local Delete = require(script.Delete)
local Wonders = require(script.Wonders)
local Marvels = require(script.Marvels)
local Anims = require(script.Anims)
local Sounds = require(script.Sounds)
local Swarm = require(script.Swarm)
local Actor = require(script.Actor)
local Cutscene = require(script.Cutscene)
local Props = require(script.Props)

export type Job = Runner.Job
export type Mood = Cutscene.Mood
export type PropsPose = Props.Pose
export type Ctx = {
	cf: CFrame?, -- where (defaults to the character's root)
	character: Model?, -- who (auras, combat)
	target: Vector3?, -- aim point (projectiles, specials)
	targetCharacter: Model?, -- who is hit (Marvels: his limbs are read for the picture in the mirror)
	points: { Vector3 }?, -- 2 to 4 places the current jumps to (BoltArc)
	color: Color3?, -- main tint
	accent: Color3?, -- second tint
	scale: number?, -- size multiplier
	paint: ((name: string, x: number, y: number, z: number) -> Color3)?, -- colour of a small piece of a limb, x y z = -0.5 to 0.5 (Delete; default: the colour of the part)
	ground: any?, -- Color3 or function(place) -> Color3: the floor under the target (Delete)
	seed: number?, -- same seed = same random layout on every client
	onAura: ((handle: any) -> ())?, -- called when a sequence hands over to a looping aura (Transformation)
}
export type Effect = {
	kind: string, -- "burst" | "aura" | "sequence"
	life: number?, -- seconds for bursts/sequences; auras run until stopped
	fadeOut: number?, -- seconds of deactivation for auras
	build: (job: Job, ctx: Ctx, kit: any) -> (),
}
export type Handle = { job: Job, stop: (self: Handle) -> () }

local VfxKit = {
	Runner = Runner,
	Build = Build,
	Motion = Motion,
	Screen = Screen,
	Quality = Quality,
	Textures = Textures,
	Char = Char,
	Lightning = Lightning,
	Breath = Breath,
	Blast = Blast,
	Cuts = Cuts,
	Bolts = Bolts,
	Veils = Veils,
	Forces = Forces,
	Speed = Speed,
	Puppet = Puppet,
	Shapes = Shapes,
	Toy = Toy,
	Orchestra = Orchestra,
	Stars = Stars,
	Cards = Cards,
	Paper = Paper,
	Delete = Delete,
	Wonders = Wonders,
	Marvels = Marvels,
	Anims = Anims,
	Sounds = Sounds,
	Swarm = Swarm,
	Actor = Actor,
	Cutscene = Cutscene,
	Props = Props,
}
local registry: { [string]: Effect } = {}

function VfxKit.register(name: string, effect: Effect)
	registry[name] = effect
end

function VfxKit.has(name: string): boolean
	return registry[name] ~= nil
end

function VfxKit.names(): { string }
	local out = {}
	for n in registry do
		table.insert(out, n)
	end
	table.sort(out)
	return out
end

-- Root CFrame of a character, or nil.
function VfxKit.rootCF(character: Model?): CFrame?
	if not character then
		return nil
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		return root.CFrame
	end
	return character:GetPivot()
end

function VfxKit.play(name: string, ctx: Ctx?): Handle?
	local effect = registry[name]
	if not effect then
		warn("[VfxKit] unknown effect: " .. name)
		return nil
	end
	local c: Ctx = ctx or {}
	if not c.cf then
		c.cf = VfxKit.rootCF(c.character) or CFrame.identity
	end
	local life = if effect.kind == "aura" then math.huge else (effect.life or 3)
	local job = Runner.start(name, life)
	job.data.rng = Random.new(c.seed or os.clock() * 1000)
	local ok, err = pcall(effect.build, job, c, VfxKit)
	if not ok then
		warn("[VfxKit] build error in " .. name .. ": " .. tostring(err))
		Runner.kill(job)
		return nil
	end
	local handle = {
		job = job,
		stop = function(self: Handle)
			Runner.stop(self.job, effect.fadeOut or 0.6)
		end,
	}
	return handle
end

-- Animation and effect together: the effect starts on its frame of the animation (at once if there is none).
function VfxKit.perform(name: string, ctx: Ctx)
	Anims.play(name, ctx.character, function()
		VfxKit.play(name, ctx)
	end)
end

function VfxKit.setQuality(level: number)
	Quality.set(level)
end

function VfxKit.stopAll()
	Anims.stopAll()
	Runner.stopAll()
end

return VfxKit
