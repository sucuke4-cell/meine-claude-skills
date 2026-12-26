--!strict
-- SceneKit / Scene: one clock drives camera, light, effects, sound cues and the end of a cutscene.
-- Everything that is seen is a function of the time t, so any moment can be frozen (seek), repeated and measured.
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Ease = require(script.Parent.Ease)
local Look = require(script.Parent.Look)

export type Shot = { from: number, to: number, view: (u: number, t: number) -> (CFrame, number?), subject: ((t: number) -> Vector3)?, flows: boolean?, name: string? }
export type Layer = { name: string, from: number, to: number, update: (t: number, dt: number) -> (), hide: (() -> ())?, destroy: (() -> ())? }
export type Cue = { at: number, run: () -> (), must: boolean?, late: number? }
export type Spec = {
	name: string,
	length: number,
	shots: { Shot },
	layers: { Layer }?,
	cues: { Cue }?,
	looks: { { at: number, fade: number, look: Look.State } }?,
	kicks: { { at: number, power: number, half: number } }?, -- shake after a hit
	rumbles: { { from: number, to: number, power: number, fadeIn: number, fadeOut: number } }?, -- shake that lasts
	flashes: { { at: number, len: number, power: number, color: Color3? } }?,
	bars: number?, -- picture format such as 2.39; nil = no black bars
	onEnd: ((reason: string) -> ())?, -- "done", "skipped" or "stopped", called exactly once
}

local Scene = {}
Scene.__index = Scene
Scene.calm = false -- the player's "less flashing and shaking" setting: no shake, flashes at a quarter
Scene.current = nil :: any -- one scene at a time owns the camera

local LATE = 0.35 -- a sound or burst that is this late after a hitch is left out instead of played at the wrong moment

export type Scene = typeof(setmetatable({} :: {
	spec: Spec, cues: { Cue }, nextCue: number, t: number, speed: number, state: string,
	look: Look.Look?, gui: ScreenGui?, flash: Frame?, top: Frame?, low: Frame?,
	camera: { type: any, cf: CFrame, fov: number, subject: any }?,
	live: { [Layer]: boolean }, broken: { [Layer]: boolean }, view: CFrame?, fov: number, links: { RBXScriptConnection }, cueErrors: number,
}, Scene))

function Scene.new(spec: Spec): Scene
	local cues: { Cue } = table.clone(spec.cues or {} :: { Cue })
	for i, c in cues do assert(c.at >= 0 and c.at <= spec.length, `{spec.name}: cue {i} at {c.at} is outside the scene`) end
	table.sort(cues, function(a: Cue, b: Cue) return a.at < b.at end)
	return setmetatable({ spec = spec, cues = cues, nextCue = 1, t = 0, speed = 1, state = "ready", look = nil, gui = nil, flash = nil, top = nil, low = nil,
		camera = nil, live = {}, broken = {}, view = nil, fov = 70, links = {}, cueErrors = 0 }, Scene) :: any
end

function Scene._take(self: Scene)
	if self.camera then return end
	local other = Scene.current
	if other and other ~= self then other:stop() end
	Scene.current = self
	local cam = workspace.CurrentCamera :: Camera
	self.camera = { type = cam.CameraType, cf = cam.CFrame, fov = cam.FieldOfView, subject = cam.CameraSubject }
	if self.spec.looks then self.look = Look.new() end
	if self.spec.flashes or self.spec.bars then
		local gui = Instance.new("ScreenGui")
		gui.Name, gui.IgnoreGuiInset, gui.ResetOnSpawn, gui.DisplayOrder = "SceneOverlay", true, false, 500
		local function sheet(color: Color3, z: number): Frame
			local f = Instance.new("Frame")
			f.BorderSizePixel, f.BackgroundColor3, f.BackgroundTransparency, f.ZIndex, f.Size = 0, color, 1, z, UDim2.fromScale(1, 1)
			f.Parent = gui
			return f
		end
		self.flash = sheet(Color3.new(1, 1, 1), 1)
		if self.spec.bars then
			local a, b = sheet(Color3.new(), 2), sheet(Color3.new(), 2)
			a.BackgroundTransparency, b.BackgroundTransparency = 0, 0
			self.top, self.low = a, b
		end
		gui.Parent = (Players.LocalPlayer :: any):FindFirstChildOfClass("PlayerGui")
		self.gui = gui
	end
end

-- shake: small sums of hits, squared, so weak ones stay weak
function Scene.shakeAt(self: Scene, t: number): number
	local x = 0
	for _, k in self.spec.kicks or {} do x += k.power * Ease.decay(t, k.at, k.half) end
	for _, r in self.spec.rumbles or {} do x += r.power * Ease.window(t, r.from, r.to, r.fadeIn, r.fadeOut) end
	return math.min(x, 1.2) ^ 2
end
function Scene.shotAt(self: Scene, t: number): (Shot?, number)
	local shots = self.spec.shots
	for i = #shots, 1, -1 do
		local s = shots[i]
		if t >= s.from then return s, i end
	end
	return shots[1], 1
end
-- the camera without shake
function Scene.viewAt(self: Scene, t: number): (CFrame, number)
	local s = self:shotAt(t) :: Shot
	local cf, fov = s.view(Ease.span(t, s.from, s.to), t)
	return cf, fov or 60
end

function Scene._draw(self: Scene, t: number, dt: number)
	local spec = self.spec
	for _, l in spec.layers or {} do
		local on = t >= l.from and t < l.to and not self.broken[l]
		if on then
			self.live[l] = true
			local ok, err = pcall(l.update, t, dt)
			if not ok then -- one broken effect must not stop the scene
				self.broken[l] = true
				warn(`[SceneKit] {spec.name}: layer "{l.name}" switched off at {string.format("%.2f", t)} s: {err}`)
				if l.hide then pcall(l.hide) end
				self.live[l] = nil
			end
		elseif self.live[l] then
			self.live[l] = nil
			if l.hide then pcall(l.hide) end
		end
	end
	local cf, fov = self:viewAt(t)
	self.view, self.fov = cf, fov
	local x = if Scene.calm then 0 else self:shakeAt(t)
	if x > 0.0004 then
		local f = t * 14
		cf = cf * CFrame.new(Ease.wave(f, 1) * 0.4 * x, Ease.wave(f, 2) * 0.4 * x, 0) * CFrame.Angles(Ease.wave(f, 3) * 0.03 * x, Ease.wave(f, 4) * 0.03 * x, Ease.wave(f, 5) * 0.045 * x)
	end
	local cam = workspace.CurrentCamera :: Camera
	cam.CameraType, cam.CFrame, cam.FieldOfView = Enum.CameraType.Scriptable, cf, fov

	local glare: number, tone: Color3 = 0, Color3.new(1, 1, 1)
	for _, k in spec.flashes or {} do
		local a = k.power * Ease.window(t, k.at, k.at + k.len, math.min(0.03, k.len * 0.2), k.len * 0.75)
		if a > glare then glare = a; tone = k.color or tone end
	end
	if Scene.calm then glare *= 0.25 end
	local flash = self.flash
	if flash then flash.BackgroundTransparency = 1 - math.min(glare, 1); flash.BackgroundColor3 = tone end
	local top, low = self.top, self.low
	if top and low and spec.bars then
		local v = cam.ViewportSize
		local bar = math.clamp((1 - v.X / (spec.bars * math.max(v.Y, 1))) * 0.5, 0, 0.12) -- none on a screen that is already this wide
		bar *= Ease.ramp(t, 0, 0.6) * (1 - Ease.ramp(t, spec.length - 0.5, spec.length))
		top.Size, low.Size, low.Position = UDim2.fromScale(1, bar), UDim2.fromScale(1, bar), UDim2.fromScale(0, 1 - bar)
	end

	local look, looks = self.look, spec.looks
	if look and looks then
		local a: Look.State, b: Look.State = {}, {}
		local u = 1
		for _, l in looks do
			if t >= l.at then a, b = b, l.look; u = Ease.ramp(t, l.at, l.at + l.fade) end
		end
		look:blend(a, b, u)
	end
end

function Scene._cue(self: Scene, c: Cue)
	local ok, err = pcall(c.run)
	if not ok then self.cueErrors += 1; warn(`[SceneKit] {self.spec.name}: cue at {c.at} s failed: {err}`) end
end
-- every cue up to t, each exactly once
function Scene._runCues(self: Scene, t: number, onlyMust: boolean)
	while self.nextCue <= #self.cues and self.cues[self.nextCue].at <= t do
		local c = self.cues[self.nextCue]
		self.nextCue += 1
		if c.must or (not onlyMust and t - c.at <= (c.late or LATE) * math.max(self.speed, 1)) then self:_cue(c) end
		if self.state ~= "play" then return end -- a cue may stop the scene
	end
end

-- freezes one moment without firing cues: look development, pictures, checks
function Scene.seek(self: Scene, t: number)
	assert(self.state == "ready" or self.state == "hold", "seek needs a scene that is not playing")
	self.state = "hold"
	self:_take()
	self.t = math.clamp(t, 0, self.spec.length)
	self:_draw(self.t, 0)
end

function Scene.play(self: Scene, speed: number?)
	assert(self.state == "ready" or self.state == "hold", "a scene plays once: make a new one to repeat it")
	self:_take()
	self.t, self.speed, self.state, self.nextCue = 0, speed or 1, "play", 1
	local player = Players.LocalPlayer
	if player then self.links[1] = player.CharacterRemoving:Connect(function() self:stop() end) end
	local last: number? = nil
	RunService:BindToRenderStep("SceneKit", Enum.RenderPriority.Camera.Value + 1, function()
		local now = os.clock()
		-- real time, also after a hitch: a clock that is cut off falls behind the sound. The first frame only starts the watch.
		local dt = if last then (now - last) * self.speed else 0
		last = now
		self:advance(dt)
	end)
end
-- one step of the clock (play calls it; tests call it directly)
function Scene.advance(self: Scene, dt: number)
	if self.state ~= "play" then return end
	self.t = math.min(self.t + dt, self.spec.length)
	self:_draw(self.t, dt)
	self:_runCues(self.t, false)
	if self.state == "play" and self.t >= self.spec.length then self:_finish("done") end
end
-- the player skips: things that matter for the game (must = true) still happen, once and in order
function Scene.skip(self: Scene)
	if self.state ~= "play" then return end
	self:_runCues(self.spec.length, true)
	if self.state == "play" then self:_finish("skipped") end
end
-- death, leaving, another scene: give everything back, nothing more happens
function Scene.stop(self: Scene) if self.state ~= "over" then self:_finish("stopped") end end

function Scene._finish(self: Scene, reason: string)
	if self.state == "over" then return end
	local playing = self.state == "play"
	self.state = "over"
	if playing then RunService:UnbindFromRenderStep("SceneKit") end
	for _, l in self.links do l:Disconnect() end
	table.clear(self.links)
	for l in self.live do if l.hide then pcall(l.hide) end end
	table.clear(self.live)
	for _, l in self.spec.layers or {} do if l.destroy then pcall(l.destroy) end end
	if self.look then self.look:restore() end
	if self.gui then self.gui:Destroy() end
	local saved = self.camera
	if saved then
		local cam = workspace.CurrentCamera :: Camera
		cam.FieldOfView, cam.CameraType, cam.CFrame = saved.fov, saved.type, saved.cf
		local player = Players.LocalPlayer
		local character = player and player.Character
		cam.CameraSubject = (character and character:FindFirstChildOfClass("Humanoid")) or saved.subject -- a new body since the start
	end
	if Scene.current == self then Scene.current = nil end
	if self.spec.onEnd then self.spec.onEnd(reason) end
end

return Scene
