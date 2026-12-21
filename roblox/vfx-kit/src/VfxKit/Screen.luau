--!strict
-- Screen: camera shake, hit flash and colour grading pulses. Client only.
-- Everything is undone in the job's cleanup, so a crashed effect never leaves the screen tinted.
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local Workspace = game:GetService("Workspace")
local Runner = require(script.Parent.Runner)
type Job = Runner.Job

local Screen = {}
local shakeId = 0

-- Short decaying shake. amp in studs (0.2 light hit, 0.6 heavy, 1.2 ultimate).
function Screen.shake(job: Job, start: number, amp: number, dur: number)
	Runner.at(job, start, function(j: Job)
		shakeId += 1
		local name = "VfxKit_Shake_" .. shakeId
		local t0 = os.clock()
		RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 1, function()
			local cam = Workspace.CurrentCamera
			local k = (os.clock() - t0) / dur
			if not cam or k >= 1 then
				RunService:UnbindFromRenderStep(name)
				return
			end
			local a = amp * (1 - k) ^ 2
			cam.CFrame = cam.CFrame * CFrame.new(math.noise(k * 30, 1) * a, math.noise(k * 30, 2) * a, 0)
		end)
		Runner.onCleanup(j, function()
			RunService:UnbindFromRenderStep(name)
		end)
	end)
end

-- Colour pulse: brightness/contrast/tint for `dur`, easing back to normal.
function Screen.pulse(job: Job, start: number, dur: number, tint: Color3, brightness: number, contrast: number, saturation: number?)
	Runner.at(job, start, function(j: Job)
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Name = "VfxKit_Pulse"
		cc.TintColor = tint
		cc.Brightness = brightness
		cc.Contrast = contrast
		cc.Saturation = saturation or 0
		cc.Parent = Lighting
		Runner.onCleanup(j, function()
			cc:Destroy()
		end)
		local t0 = j.t
		Runner.every(j, function(jj: Job, _dt: number): boolean?
			local k = math.clamp((jj.t - t0) / dur, 0, 1)
			local w = (1 - k) ^ 2
			cc.Brightness = brightness * w
			cc.Contrast = contrast * w
			cc.Saturation = (saturation or 0) * w
			cc.TintColor = Color3.new(1, 1, 1):Lerp(tint, w)
			if k >= 1 then
				cc:Destroy()
				return true
			end
			return false
		end)
	end)
end

-- Camera zoom shared by all effects: returns set(delta) in FOV degrees (negative = zoom in). The original FOV is
-- remembered only while no other effect zooms, so overlapping effects can never leave the camera zoomed in.
local zooms: { [Job]: number } = {}
local baseFov = 70
function Screen.zoom(job: Job): (number) -> ()
	if next(zooms) == nil and Workspace.CurrentCamera then
		baseFov = Workspace.CurrentCamera.FieldOfView
	end
	zooms[job] = 0
	local function apply()
		local delta = 0
		for _, d in zooms do
			delta = math.min(delta, d)
		end
		local cam = Workspace.CurrentCamera
		if cam then
			cam.FieldOfView = baseFov + delta
		end
	end
	Runner.onCleanup(job, function()
		zooms[job] = nil
		apply()
	end)
	return function(delta: number)
		zooms[job] = delta
		apply()
	end
end

return Screen
