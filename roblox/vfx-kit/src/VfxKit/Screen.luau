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

-- Blow of an explosion, as measured in anime: the whole picture jumps up and down, a new place 24 times a second, half as strong
-- every 6 pictures, and weaker with distance (nothing from `reach` studs on). amp in degrees (1 = about 1.4 % of the picture height). Screen.strength = 0 switches it off (setting for players).
Screen.strength = 1
function Screen.kick(job: Job, start: number, amp: number, dur: number, from: Vector3, reach: number)
	Runner.at(job, start, function(j: Job)
		local cam = Workspace.CurrentCamera
		local near = if cam then math.clamp(1 - (cam.CFrame.Position - from).Magnitude / reach, 0, 1) ^ 2 else 0
		if near * amp * Screen.strength < 0.01 then
			return
		end
		shakeId += 1
		local name = "VfxKit_Kick_" .. shakeId
		local t0 = os.clock()
		RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 1, function()
			local now = Workspace.CurrentCamera
			local t = os.clock() - t0
			if not now or t >= dur then
				RunService:UnbindFromRenderStep(name)
				return
			end
			local picture = math.floor(t * 24)
			local a = amp * near * Screen.strength * 0.5 ^ (picture / 6) * (1 - t / dur)
			now.CFrame = now.CFrame * CFrame.Angles(math.rad(if picture % 2 == 0 then a else -a), math.rad(math.noise(picture * 1.7, 3) * a * 0.3), 0)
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

-- Holds a grade between two moments: in within `fade` seconds, out within `fade` seconds. For "the world holds its breath" (Cuts ink: no colour until the click).
function Screen.hold(job: Job, start: number, stop: number, fade: number, brightness: number, contrast: number, saturation: number)
	Runner.at(job, start, function(j: Job)
		local cc = Instance.new("ColorCorrectionEffect")
		cc.Name = "VfxKit_Hold"
		cc.Parent = Lighting
		Runner.onCleanup(j, function()
			cc:Destroy()
		end)
		Runner.every(j, function(jj: Job, _dt: number): boolean?
			local w = math.clamp(math.min((jj.t - start) / fade, (stop + fade - jj.t) / fade), 0, 1)
			cc.Brightness = brightness * w
			cc.Contrast = contrast * w
			cc.Saturation = saturation * w
			if jj.t > stop + fade then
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
