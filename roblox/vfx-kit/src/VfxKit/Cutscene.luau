--!strict
-- Cutscene: takes the camera, black bars, screen cover, a black "empty space" and the light, and gives everything back at the end of the job,
-- also when the job is stopped in the middle or crashes. Client only.
--   local cut = Cutscene.begin(job, character)
--   every frame: cut:shot(position, lookAt, fov, roll, shake); cut:cover(color, 0..1); cut:bars(0..1); cut:mood({ ... })
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local Runner = require(script.Parent.Runner)
type Job = Runner.Job

local Cutscene = {}
Cutscene.__index = Cutscene

export type Mood = {
	void: Color3?, -- colour of the empty space around the camera; nil = the normal map is visible
	ambient: Color3,
	brightness: number,
	clock: number?, -- time of day
	fog: Color3?,
	fogEnd: number?,
	exposure: number?, -- 0 = normal
	specular: number?, -- how much metal mirrors the sky, 0..1
}
export type Grade = {
	bloom: number, -- strength
	threshold: number?,
	contrast: number?,
	saturation: number?,
	tint: Color3?,
	focus: number?, -- sharp at this distance (studs); nil = everything sharp
	blur: number?, -- how soft the far things get, 0..1
}
type State = {
	pos: Vector3, at: Vector3, fov: number, roll: number, shake: number, coverColor: Color3, cover: number, bars: number, mood: Mood?, tag: string, grade: Grade?,
}
export type Cut = typeof(setmetatable({} :: {
	job: Job,
	camera: Camera,
	state: State, -- what is on screen now (the preview tool reads this)
	top: Frame?,
	bottom: Frame?,
	sheet: Frame?,
	walls: { Part },
	effects: { Instance },
	ended: boolean,
}, Cutscene))

local LIGHT_PROPS = { "Ambient", "OutdoorAmbient", "Brightness", "ClockTime", "FogColor", "FogEnd", "ExposureCompensation", "EnvironmentSpecularScale" }
local ROOM = 1400 -- half size of the empty space

function Cutscene.begin(job: Job, character: Model?): Cut
	local camera = Workspace.CurrentCamera :: Camera
	local self: Cut = setmetatable({
		job = job, camera = camera, walls = {}, effects = {}, ended = false,
		state = { pos = Vector3.zero, at = Vector3.zero, fov = 60, roll = 0, shake = 0, coverColor = Color3.new(), cover = 0, bars = 0, tag = "" } :: State,
	} :: any, Cutscene)

	-- remember
	local oldType, oldCF, oldFov = camera.CameraType, camera.CFrame, camera.FieldOfView
	local oldLight: { [string]: any } = {}
	for _, k in LIGHT_PROPS do
		oldLight[k] = (Lighting :: any)[k]
	end
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local wasAnchored = if root and root:IsA("BasePart") then root.Anchored else false
	local hidden: { BasePart } = {}
	if character then
		for _, d in character:GetDescendants() do
			if d:IsA("BasePart") then
				table.insert(hidden, d)
				d.LocalTransparencyModifier = 1
			end
		end
	end
	if root and root:IsA("BasePart") then
		root.Anchored = true
	end
	camera.CameraType = Enum.CameraType.Scriptable

	-- screen
	local player = Players.LocalPlayer
	local gui: ScreenGui? = nil
	if player then
		local g = Instance.new("ScreenGui")
		g.Name = "VfxKit_Cutscene"
		g.IgnoreGuiInset = true
		g.ResetOnSpawn = false
		g.DisplayOrder = 1000
		local function frame(anchor: Vector2, size: UDim2, z: number): Frame
			local f = Instance.new("Frame")
			f.BorderSizePixel = 0
			f.BackgroundColor3 = Color3.new()
			f.AnchorPoint = anchor
			f.Position = UDim2.fromScale(anchor.X, anchor.Y)
			f.Size = size
			f.ZIndex = z
			f.Parent = g
			return f
		end
		self.sheet = frame(Vector2.zero, UDim2.fromScale(1, 1), 1)
		self.top = frame(Vector2.new(0, 0), UDim2.fromScale(1, 0), 2)
		self.bottom = frame(Vector2.new(0, 1), UDim2.fromScale(1, 0), 2)
		if self.sheet then
			self.sheet.BackgroundTransparency = 1
		end
		g.Parent = player:WaitForChild("PlayerGui")
		gui = g
	end

	Runner.onCleanup(job, function()
		self.ended = true
		camera.CameraType = oldType
		camera.CFrame = oldCF
		camera.FieldOfView = oldFov
		for _, k in LIGHT_PROPS do
			(Lighting :: any)[k] = oldLight[k]
		end
		for _, p in hidden do
			p.LocalTransparencyModifier = 0
		end
		if root and root:IsA("BasePart") then
			root.Anchored = wasAnchored
		end
		if gui then
			gui:Destroy()
		end
		for _, e in self.effects do
			e:Destroy()
		end
	end)
	return self
end

function Cutscene.shot(self: Cut, pos: Vector3, at: Vector3, fov: number, roll: number?, shake: number?)
	local s = self.state
	s.pos, s.at, s.fov, s.roll, s.shake = pos, at, fov, roll or 0, shake or 0
	local t = self.job.t
	local cf = CFrame.lookAt(pos, at)
	if s.shake > 0 then
		cf = cf * CFrame.new(math.noise(t * 27, 1) * s.shake, math.noise(t * 27, 2) * s.shake, 0)
	end
	self.camera.CFrame = cf * CFrame.Angles(0, 0, math.rad(s.roll))
	self.camera.FieldOfView = fov
end

-- Whole screen in one colour: 1 = covered. Blackout = cover(Color3.new(), 1).
function Cutscene.cover(self: Cut, color: Color3, amount: number)
	self.state.coverColor, self.state.cover = color, amount
	if self.sheet then
		self.sheet.BackgroundColor3 = color
		self.sheet.BackgroundTransparency = 1 - math.clamp(amount, 0, 1)
	end
end

function Cutscene.bars(self: Cut, amount: number)
	self.state.bars = amount
	if self.top and self.bottom then
		self.top.Size = UDim2.fromScale(1, 0.11 * amount)
		self.bottom.Size = UDim2.fromScale(1, 0.11 * amount)
	end
end

-- Light and surroundings. With mood.void six big walls around the camera hide the map, so a "different world" needs no second map.
function Cutscene.mood(self: Cut, mood: Mood, tag: string?)
	self.state.mood, self.state.tag = mood, tag or ""
	Lighting.Ambient = mood.ambient
	Lighting.OutdoorAmbient = mood.ambient
	Lighting.Brightness = mood.brightness
	if mood.clock then
		Lighting.ClockTime = mood.clock
	end
	if mood.exposure then
		Lighting.ExposureCompensation = mood.exposure
	end
	if mood.specular then
		Lighting.EnvironmentSpecularScale = mood.specular
	end
	Lighting.FogColor = mood.fog or Color3.new()
	Lighting.FogEnd = mood.fogEnd or 100000
	if mood.void and #self.walls == 0 then
		for i = 1, 6 do
			local w = Instance.new("Part")
			w.Name = "Void"
			w.Anchored, w.CanCollide, w.CanQuery, w.CanTouch, w.CastShadow = true, false, false, false, false
			w.Material = Enum.Material.Neon -- black Neon stays black in any light
			w.Size = if i <= 2 then Vector3.new(4, 2040, 2040) elseif i <= 4 then Vector3.new(2040, 4, 2040) else Vector3.new(2040, 2040, 4)
			w.Parent = self.job.model
			self.walls[i] = w
		end
	end
	local r = ROOM * 0.7
	local around = { Vector3.new(r, 0, 0), Vector3.new(-r, 0, 0), Vector3.new(0, r, 0), Vector3.new(0, -r, 0), Vector3.new(0, 0, r), Vector3.new(0, 0, -r) }
	for i, w in self.walls do
		w.CFrame = if mood.void then CFrame.new(self.state.pos + around[i]) else CFrame.new(0, 60000, 0)
		if mood.void and w.Color ~= mood.void then
			w.Color = mood.void
		end
	end
end

-- Film look of the picture: glow, contrast, colour, depth of field. Its own effects, gone at the end of the job.
function Cutscene.grade(self: Cut, g: Grade)
	self.state.grade = g
	if #self.effects == 0 then
		for _, class in { "BloomEffect", "ColorCorrectionEffect", "DepthOfFieldEffect" } do
			local e = Instance.new(class :: any) :: Instance
			e.Name = "VfxKit_Film"
			e.Parent = Lighting
			table.insert(self.effects, e)
		end
	end
	local bloom, colour, dof = self.effects[1] :: BloomEffect, self.effects[2] :: ColorCorrectionEffect, self.effects[3] :: DepthOfFieldEffect
	bloom.Intensity, bloom.Size, bloom.Threshold = g.bloom, 40, g.threshold or 1.2
	colour.Contrast, colour.Saturation, colour.TintColor = g.contrast or 0, g.saturation or 0, g.tint or Color3.new(1, 1, 1)
	dof.Enabled = g.focus ~= nil
	dof.FocusDistance, dof.InFocusRadius, dof.NearIntensity, dof.FarIntensity = g.focus or 10, 4, 0, g.blur or 0.2
end

return Cutscene
