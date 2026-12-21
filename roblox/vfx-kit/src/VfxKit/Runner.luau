--!strict
-- Runner: one Heartbeat connection for ALL running effects. Each effect is a "Job" with a timeline of
-- cues (fire once at time t) and per-frame updaters. The connection disconnects itself when nothing runs.
-- Every job owns a Model in a VFX folder; ending the job destroys the Model (and Debris is a safety net).
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local Workspace = game:GetService("Workspace")

export type Job = {
	id: number,
	name: string,
	model: Model,
	t: number, -- seconds since start (scaled by speed)
	speed: number,
	life: number, -- auto-end time; math.huge = until stopped (auras)
	data: { [string]: any }, -- free storage for the effect
	alive: boolean,
	stopping: boolean,
	cues: { { at: number, fn: (Job) -> (), done: boolean } },
	updaters: { (Job, number) -> boolean? }, -- return true to remove the updater
	onStop: { (Job) -> () },
	cleanup: { () -> () },
}

local Runner = {}
local jobs: { Job } = {}
local nextId = 0
local conn: RBXScriptConnection? = nil
local folder: Folder? = nil

local function vfxFolder(): Folder
	if folder and folder.Parent then
		return folder
	end
	local f = Instance.new("Folder")
	f.Name = "VfxKit_Live"
	f.Parent = Workspace
	folder = f
	return f
end

local function finish(job: Job)
	if not job.alive then
		return
	end
	job.alive = false
	for _, fn in job.cleanup do
		local ok, err = pcall(fn)
		if not ok then
			warn("[VfxKit] cleanup error in " .. job.name .. ": " .. tostring(err))
		end
	end
	table.clear(job.cleanup)
	job.model:Destroy()
end

local function step(dt: number)
	local i = 1
	while i <= #jobs do
		local job = jobs[i]
		if job.alive then
			job.t += dt * job.speed
			local ok, err = pcall(function()
				-- updaters first, cues last: a cue at the moment an animation ends (e.g. "hide the ring")
				-- must win over that animation's final value
				local u = 1
				while u <= #job.updaters do
					if job.updaters[u](job, dt * job.speed) == true then
						table.remove(job.updaters, u)
					else
						u += 1
					end
				end
				for _, cue in job.cues do
					if not cue.done and job.t >= cue.at then
						cue.done = true
						cue.fn(job)
					end
				end
			end)
			if not ok then
				warn("[VfxKit] step error in " .. job.name .. ": " .. tostring(err))
				finish(job)
			elseif job.t >= job.life then
				finish(job)
			end
		end
		if job.alive then
			i += 1
		else
			table.remove(jobs, i)
		end
	end
	if #jobs == 0 and conn then
		conn:Disconnect()
		conn = nil
	end
end

-- Start a job. life = seconds until it ends by itself (math.huge for loops such as auras).
function Runner.start(name: string, life: number, parent: Instance?): Job
	nextId += 1
	local model = Instance.new("Model")
	model.Name = name
	model.Parent = parent or vfxFolder()
	local job: Job = {
		id = nextId,
		name = name,
		model = model,
		t = 0,
		speed = 1,
		life = life,
		data = {},
		alive = true,
		stopping = false,
		cues = {},
		updaters = {},
		onStop = {},
		cleanup = {},
	}
	if life < math.huge then
		Debris:AddItem(model, life + 5) -- safety net if something goes wrong
	end
	table.insert(jobs, job)
	if not conn then
		conn = RunService.Heartbeat:Connect(step)
	end
	return job
end

-- Schedule fn at time `at` (seconds on the job clock).
function Runner.at(job: Job, at: number, fn: (Job) -> ())
	table.insert(job.cues, { at = at, fn = fn, done = false })
end

-- Per-frame function; return true from it to remove it.
function Runner.every(job: Job, fn: (Job, number) -> boolean?)
	table.insert(job.updaters, fn)
end

-- Something to undo when the job ends (disconnect, restore a property ...).
function Runner.onCleanup(job: Job, fn: () -> ())
	table.insert(job.cleanup, fn)
end

-- Graceful stop: runs onStop handlers (deactivation stage), then ends after `fade` seconds.
function Runner.stop(job: Job, fade: number?)
	if not job.alive or job.stopping then
		return
	end
	job.stopping = true
	for _, fn in job.onStop do
		fn(job)
	end
	job.life = job.t + (fade or 0)
end

function Runner.kill(job: Job)
	finish(job)
end

function Runner.stopAll()
	for _, job in jobs do
		finish(job)
	end
	table.clear(jobs)
	if conn then
		conn:Disconnect()
		conn = nil
	end
end

function Runner.count(): number
	return #jobs
end

return Runner
