-- the stand-in for Roblox plus what scenes need on top of it
local M = loadstring(MOCK, "mock")()
local lighting = M.game:GetService("Lighting")
lighting.ClockTime, lighting.Brightness, lighting.ExposureCompensation = 14, 2, 0
local oldIsA = getmetatable(lighting).__index -- PostEffect is a family of classes
local cam = M.workspace.CurrentCamera
cam.ViewportSize = M.Vector2.new(1920, 1080); cam.CameraType = M.Enum.CameraType.Custom
local player = M.game:GetService("Players").LocalPlayer
local removing = {}
rawset(player, "CharacterRemoving", { Connect = function(_, fn) local c = { fn = fn }; function c.Disconnect() for i, x in removing do if x == c then table.remove(removing, i) end end end; table.insert(removing, c); return c end })
local warned = {}
local clock = 0
local env = setmetatable({
	game = M.game, workspace = M.workspace, Instance = M.Instance, Vector3 = M.Vector3, Vector2 = M.Vector2, CFrame = M.CFrame, Color3 = M.Color3, UDim2 = M.UDim2, Enum = M.Enum,
	typeof = function(v) return if type(v) == "table" then (v.__t or (if v.ClassName then "Instance" else "table")) else type(v) end,
	warn = function(...) table.insert(warned, (...)) end,
	os = setmetatable({ clock = function() return clock end }, { __index = os }),
}, { __index = getfenv() })
local cache = {}
local function load(name)
	if cache[name] == nil then
		local fn = assert(loadstring(S[name], name)); local node = setmetatable({}, { __index = function(_, k) return k end })
		setfenv(fn, setmetatable({ script = { Parent = node, Ease = "Ease", Pool = "Pool", Look = "Look", Scene = "Scene", Check = "Check", Tracks = "Tracks" }, require = load }, { __index = env }))
		cache[name] = fn()
	end
	return cache[name]
end
local Kit = load("init")
local function make(onEnd, src) return setfenv(assert(loadstring(src or SCENE, "scene")), env)().new(Kit, M.CFrame.new(100, 10, -50) * M.CFrame.Angles(0, 0.7, 0), onEnd) end
