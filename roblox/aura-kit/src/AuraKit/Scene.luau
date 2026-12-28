-- Scene: the transformation as a film, only on the screen of the player who transforms. Everybody else sees his body and the fire as always.
-- Camera, bars, light and black picture are a pure function of the time since the key press, so they fit poses, fire and sound on every computer.
--   settings.scene = true      every transformation      "first" = each level only once per visit      false = never (the usual camera, only shaking)
-- The player always gets his camera back exactly where it was: at the end, when he skips (key, button), takes damage, jumps, moves or falls.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local Parts = require(script.Parent.Parts)
local Judge = require(script.Parent.Judge)
local Num, Lens = Parts.Num, Parts.Lens
local V3, CF, A, R = Vector3.new, CFrame.new, CFrame.Angles, math.rad
local part, soft = Num.part, Num.soft
local Scene = { settings = { scene = true, flashes = true } :: any, key = "G", changed = nil :: any } -- changed(on) is called when it starts and ends
local STEP = "AuraScene"

-- One shot = { from, to, start, finish, ease }. start / finish = { angle, far, high, look, fov, roll, blur }: angle in degrees seen from his front (+ = towards his right hand),
-- far = studs away, high = height of the camera over the floor, look = height it looks at, or { part, up }: it follows that part. All studs are for a body of normal size.
-- Rules: every cut changes size AND angle; the biggest moment has the smallest man; faces close while he thinks, far away when it breaks loose.
local SHOTS = {
	{
		{ 0, 0.98, { 28, 9, 1.5, 3.6, 46, -3 }, { 20, 7.4, 1.7, 3.8, 42, -4 }, "even" },
		{ 0.98, 1.9, { 47, 5.4, 3.5, { "Head", -0.35 }, 42, 4, 0.35 }, { 34, 4.6, 3.6, { "Head", -0.3 }, 38, 7, 0.4 }, "even" },
		{ 1.9, 2.36, { 6, 3.3, 3.9, { "Head", 0.02 }, 34, -8, 0.4 }, { 3, 2.5, 4, { "Head", 0.04 }, 30, -11, 0.45 }, "into" },
		{ 2.4, 3.5, { 34, 10.5, 0.7, 5, 74, 6 }, { 24, 12, 0.9, 5.4, 70, 2 }, "out" },
		back = { 3.5, 4.3 },
	},
	{
		{ 0, 1.12, { 158, 9.5, 1.1, 4, 56, 3 }, { 146, 7.6, 1.5, 4.4, 52, 4 }, "even" },
		{ 1.12, 2.1, { 22, 7.6, 0.9, 3.6, 54, 5 }, { 6, 6.2, 2.1, 4.4, 50, 7 }, "even" },
		{ 2.1, 2.62, { -14, 3.4, 4.3, { "Head", 0.05 }, 33, -7, 0.4 }, { -10, 2.8, 4.3, { "Head", 0.05 }, 30, -9, 0.45 }, "even" },
		{ 2.62, 3.16, { -38, 8, 1.1, { "Head", -0.5 }, 48, 6 }, { -27, 5.6, 1.5, { "Head", -0.35 }, 42, 10 }, "into" },
		{ 3.2, 4.4, { 30, 10.5, 0.7, 5.6, 80, -7 }, { 12, 13, 1, 6, 74, -2 }, "out" },
		back = { 4.4, 5.3 },
	},
	{
		{ 0, 0.9, { 16, 25, 2.4, 6, 44, 0 }, { 13, 22, 2.2, 5.6, 42, 0 }, "even" },
		{ 0.9, 2.05, { 12, 4.3, 3.6, { "Head", -0.05 }, 34, 5, 0.4 }, { -5, 3.4, 3.5, { "Head", -0.08 }, 32, 8, 0.5 }, "even" },
		{ 2.05, 2.72, { -36, 6.6, 1.2, 3.4, 48, -6 }, { -26, 5.8, 1, 3.7, 50, -5 }, "even" },
		{ 2.72, 4.62, { 62, 5.4, 0.7, 2.4, 66, 7 }, { 4, 11.5, 0.8, 7.4, 62, -3 }, "even" },
		{ 4.62, 5.84, { -58, 11, 3.6, { "UpperTorso", 0.3 }, 48, -5 }, { -40, 6.6, 4.2, { "UpperTorso", 0.5 }, 40, -10 }, "into" },
		{ 6, 7.22, { 28, 14, 0.8, 8, 80, 7 }, { 13, 22, 1.6, 10, 74, 0 }, "out" },
		{ 7.22, 8.5, { 17, 7.6, 3.9, { "Head", -0.3 }, 60, -6 }, { 10, 5.4, 4.7, { "Head", -0.35 }, 56, -9 }, "even" },
		back = { 8.5, 9.5 },
	},
}
-- when what happens to the picture. night = the day goes (and comes back), dark = the world steps back, black = no picture (from, to)
local AIR = {
	{ dark = { { 0, 0 }, { 0.7, 0.55 }, { 2.2, 0.8 }, { 2.4, 0 } }, black = { 2.36, 2.4 }, burst = 2.4 },
	{ dark = { { 0, 0 }, { 0.6, 0.5 }, { 2.4, 0.7 }, { 3.1, 1 }, { 3.2, 0 } }, black = { 3.14, 3.2 }, burst = 3.2 },
	{ dark = { { 0, 0 }, { 0.8, 0.7 }, { 2.6, 0.5 }, { 4.7, 0.6 }, { 5.7, 1 }, { 6, 0 }, { 7.3, 0.35 }, { 8.6, 0.2 }, { 9.2, 0 } }, black = { 5.84, 6 }, burst = 6, night = true },
}
Scene.shots, Scene.air = SHOTS, AIR
local EASE = {
	even = function(u: number): number return u * 0.6 + soft(u) * 0.4 end,
	into = function(u: number): number return u ^ 2.2 end,
	out = function(u: number): number return 1 - (1 - u) ^ 3.2 end,
}

local now: any = nil -- the scene that runs
local seen: { [number]: boolean } = {}
local screen: any = nil

local function fetch(): any -- bars, black and white picture, the button: made once, used again
	if screen and screen.gui.Parent then
		return screen
	end
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset, gui.DisplayOrder, gui.Enabled = "AuraScene", false, true, 900, false
	local function sheet(name: string, color: Color3, z: number): Frame
		local f = Instance.new("Frame")
		f.Name, f.BackgroundColor3, f.BorderSizePixel, f.BackgroundTransparency, f.ZIndex, f.Size = name, color, 0, 1, z, UDim2.fromScale(1, 1)
		f.Parent = gui
		return f
	end
	local s: any = { gui = gui, black = sheet("Black", Color3.new(), 1), white = sheet("White", Color3.fromRGB(226, 236, 255), 2), top = sheet("Top", Color3.new(), 3), low = sheet("Low", Color3.new(), 3) }
	s.top.BackgroundTransparency, s.low.BackgroundTransparency, s.low.AnchorPoint, s.low.Position = 0, 0, Vector2.new(0, 1), UDim2.fromScale(0, 1)
	local b = Instance.new("TextButton")
	b.Name, b.BackgroundTransparency, b.TextColor3, b.TextTransparency, b.Font, b.TextSize, b.ZIndex = "Skip", 1, Color3.fromRGB(190, 200, 235), 0.35, Enum.Font.GothamBold, 14, 4
	b.AnchorPoint, b.Position, b.Size, b.Text = Vector2.new(1, 0.5), UDim2.new(1, -18, 0.5, 0), UDim2.fromOffset(120, 44), "SKIP"
	b.Parent = s.low
	b.Activated:Connect(function()
		Scene.stop()
	end)
	s.skip = b
	local me = Players.LocalPlayer
	gui.Parent = me and me:WaitForChild("PlayerGui")
	screen = s
	return s
end
local function effect(class: string, name: string): any
	local e = Lighting:FindFirstChild(name)
	if not e then
		e = Instance.new(class)
		e.Name = name
		e.Parent = Lighting
	end
	return e
end
local function controls(on: boolean) -- he cannot run out of the picture; without Roblox's own controls nothing happens here
	pcall(function()
		local me = Players.LocalPlayer
		local c = require(me.PlayerScripts.PlayerModule):GetControls()
		if on then
			c:Enable()
		else
			c:Disable()
		end
	end)
end
Scene.controls = controls

-- ---- the camera
local function free(s: any, from: Vector3, to: Vector3): number -- how much of the way from him to the camera is free, 0..1
	local hit = Workspace:Raycast(from, to - from, s.rays)
	return if hit then math.max(0, (hit.Position - from).Magnitude - 0.4) / math.max(0.1, (to - from).Magnitude) else 1
end
local function eye(s: any, key: any, side: number): Vector3
	local a = R(key[1] * side)
	return (s.home * CF(math.sin(a) * key[2] * s.u, key[3] * s.u, -math.cos(a) * key[2] * s.u)).Position
end
local function look(s: any, key: any): Vector3
	local l = key[4]
	if type(l) == "number" then
		return (s.home * CF(0, l * s.u, 0)).Position
	end
	local p = s.model:FindFirstChild(l[1]) or s.model:FindFirstChild("Right Arm")
	return if p then p.Position + V3(0, l[2] * s.u, 0) else (s.home * CF(0, 4 * s.u, 0)).Position
end
-- Picture of shot i at time t: camera, angle, blur, distance to what is sharp
local function view(s: any, i: number, t: number): (CFrame, number, number, number)
	local q = s.shots[i]
	local side = s.side[i]
	if not side then -- the first picture of a shot: which side is free? The mirrored place is as good
		local good, best = 1, -1
		for _, x in { 1, -1 } do
			local f = math.min(free(s, look(s, q[3]), eye(s, q[3], x)), free(s, look(s, q[4]), eye(s, q[4], x)))
			if f > best + 0.15 then
				good, best = x, f
			end
		end
		side = good
		s.side[i] = side
	end
	local k = EASE[q[5]](part(t, q[1], q[2]))
	local a, b = q[3], q[4]
	local key = {}
	for n = 1, 7 do
		if n ~= 4 then
			key[n] = Num.mix(a[n] or 0, b[n] or 0, k)
		end
	end
	local to = look(s, a):Lerp(look(s, b), k)
	local from = eye(s, key, side)
	local w = t * 1.7 + i * 5 -- a hand holds this camera
	from += V3(math.sin(w), math.sin(w * 1.31 + 1) * 0.8, math.sin(w * 0.83 + 2)) * 0.012 * key[2] ^ 0.5 * s.u
	from = to + (from - to) * free(s, to, from)
	local floor = Workspace:Raycast(from + V3(0, 3 * s.u, 0), V3(0, -9 * s.u, 0), s.rays)
	if floor and from.Y < floor.Position.Y + 0.35 * s.u then
		from = V3(from.X, floor.Position.Y + 0.35 * s.u, from.Z)
	end
	local far = (to - from).Magnitude
	return CFrame.lookAt(from, to) * A(0, 0, R(key[6] * side)), key[5], key[7], far
end
-- What one sees t seconds after the key press. Returns false when it is over.
local function step()
	local s = now
	if not s then
		return
	end
	local cam = Workspace.CurrentCamera
	local t = Workspace:GetServerTimeNow() - s.at
	local moved = (s.root.Position - s.stood).Magnitude
	if not s.model.Parent or not s.root.Parent or s.hum.Health <= 0 or not cam then
		Scene.stop(true)
		return
	end
	if not s.leave and (s.hum.Health < s.health - 0.01 or moved > 3.5 * s.u or Judge.level(s.model) ~= s.level) then
		Scene.stop()
	end
	s.health = s.hum.Health
	local last = s.shots.back
	local home = CF(s.root.Position) * s.saved -- where his own camera hangs
	local back = if s.leave then soft(part(t, s.leave, s.leave + 0.35)) else soft(part(t, last[1], last[2]))
	if back >= 1 then
		Scene.stop(true)
		return
	end
	local i = 1
	while s.shots[i + 1] and t >= s.shots[i + 1][1] do
		i += 1
	end
	local cf, fov, blur, far = view(s, i, math.min(t, if s.leave then s.leave else 99))
	s.shot = if back > 0 then #s.shots + 1 else i
	if back > 0 then -- flies back round him, never through him
		local mid = s.root.Position + V3(0, 1.5 * s.u, 0)
		local a, b = cf.Position - mid, home.Position - mid
		local ya, yb = math.atan2(a.X, a.Z), math.atan2(b.X, b.Z)
		local yaw = ya + ((yb - ya + math.pi) % (2 * math.pi) - math.pi) * back
		local rise = Num.mix(math.asin(a.Unit.Y), math.asin(b.Unit.Y), back)
		local far2 = Num.mix(a.Magnitude, b.Magnitude, back)
		local at = mid + V3(math.sin(yaw) * math.cos(rise), math.sin(rise), math.cos(yaw) * math.cos(rise)) * far2
		at = mid + (at - mid) * free(s, mid, at)
		cf = CFrame.lookAt(at, at + cf.LookVector:Lerp((mid - at).Unit, math.min(1, back * 4))):Lerp(CF(at) * home.Rotation, back * back)
		fov, blur = Num.mix(fov, s.fov, back), blur * (1 - back)
	end
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame, cam.FieldOfView = cf, fov
	cam.Focus = CF(look(s, s.shots[i][3]))
	-- the air
	local air = AIR[s.level]
	local dark = Num.keys(t, air.dark) * (1 - back)
	local since = t - air.burst
	local hit = Scene.settings.flashes and since >= 0 and since < 0.1 and not s.leave -- three pictures: he black, everything else white
	local c = s.color
	c.Enabled = true
	c.Brightness, c.Contrast, c.Saturation, c.TintColor = -0.07 * dark + (if hit then 0.35 else 0), 0.24 * dark + 0.12 * (1 - back) + (if hit then 0.4 else 0), -0.32 * dark + (if hit then -0.7 else 0.1 * (1 - back)), Color3.new(1, 1, 1):Lerp(Color3.fromRGB(196, 206, 255), 0.7 * dark)
	s.shade.Enabled = hit
	local d = s.depth
	d.Enabled = blur > 0.02
	d.FarIntensity, d.NearIntensity, d.FocusDistance, d.InFocusRadius = blur, 0, far, 1.4 * s.u
	-- bars, black, white
	local g = s.screen
	local bar = 0.105 * soft(part(t, 0, 0.3)) * (1 - back)
	g.top.Size, g.low.Size = UDim2.fromScale(1, bar), UDim2.fromScale(1, bar)
	g.skip.Visible = bar > 0.09 and not s.leave
	g.black.BackgroundTransparency = if t >= air.black[1] and t < air.black[2] and not s.leave then 0 else 1
	g.white.BackgroundTransparency = if Scene.settings.flashes and since >= 0.1 and not s.leave then 0.7 + 0.3 * part(since, 0.1, 0.24) else 1
end
Scene.step = step

-- Starts the film for his transformation into `level`, at = server time of the key press. Returns whether it runs (not in the air, on a seat, too late, twice ...).
function Scene.start(w: any, level: number, at: number): boolean
	local want = Scene.settings.scene
	local cam = Workspace.CurrentCamera
	Scene.stop(true)
	if not want or want == "first" and seen[level] or not SHOTS[level] or not cam or Workspace:GetServerTimeNow() - at > 1 then
		return false
	end
	local root, hum = w.root, w.hum
	local rays = RaycastParams.new()
	rays.FilterType = Enum.RaycastFilterType.Exclude
	rays.FilterDescendantsInstances = { w.model, w.home }
	local floor = Workspace:Raycast(root.Position, V3(0, -w.legs - 1.2 * w.u, 0), rays)
	if hum.Health <= 0 or hum.Sit or root.Anchored or not floor or cam.CameraType == Enum.CameraType.Scriptable then -- another film is running already
		return false
	end
	seen[level] = true
	local ahead = Num.flat(root.CFrame.LookVector)
	local foot = V3(root.Position.X, floor.Position.Y, root.Position.Z)
	now = {
		model = w.model, root = root, hum = hum, u = w.u, at = at, level = level, shots = SHOTS[level], side = {}, rays = rays, stood = root.Position, home = CFrame.lookAt(foot, foot + ahead), health = hum.Health,
		saved = CF(-root.Position) * cam.CFrame, fov = cam.FieldOfView, kind = cam.CameraType, screen = fetch(), color = effect("ColorCorrectionEffect", "AuraSceneColor"), depth = effect("DepthOfFieldEffect", "AuraSceneDepth"),
	}
	local h = Instance.new("Highlight")
	h.FillColor, h.FillTransparency, h.OutlineTransparency, h.DepthMode, h.Enabled = Color3.fromRGB(4, 4, 12), 0, 1, Enum.HighlightDepthMode.Occluded, false
	h.Adornee = w.model
	h.Parent = w.folder
	now.shade = h
	now.screen.skip.Text = if Scene.key then "SKIP  [" .. Scene.key .. "]" else "SKIP"
	now.screen.gui.Enabled = true
	Scene.controls(false)
	if AIR[level].night then
		local long = SHOTS[level].back[1]
		Lens.add({ { t = 0.1, life = long, hour = 0 } }, at)
	end
	RunService:BindToRenderStep(STEP, Enum.RenderPriority.Camera.Value, step)
	if Scene.changed then
		Scene.changed(true)
	end
	return true
end
-- Ends it: softly (0.35 s back to his own camera) or at once
function Scene.stop(hard: boolean?)
	local s = now
	if not s then
		return
	end
	if not hard then
		if not s.leave then
			s.leave = Workspace:GetServerTimeNow() - s.at
			Scene.controls(true)
		end
		return
	end
	now = nil
	RunService:UnbindFromRenderStep(STEP)
	local cam = Workspace.CurrentCamera
	if cam then
		cam.CameraType, cam.FieldOfView = s.kind, s.fov
		if s.root.Parent then
			cam.CFrame = CF(s.root.Position) * s.saved -- Roblox's camera looks on from there
		end
	end
	s.color.Enabled, s.depth.Enabled, s.screen.gui.Enabled = false, false, false
	s.shade:Destroy()
	if not s.leave then
		Scene.controls(true)
	end
	if Scene.changed then
		Scene.changed(false)
	end
end
function Scene.on(): any -- the running scene or nil
	return now
end
return Scene
