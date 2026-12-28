-- AuraKit: an aura one can wear in the game. Three levels, for players, monsters, statues, on R15 and R6, big and small.
--   server:  require(ReplicatedStorage.AuraKit).Judge.set(body, 2)        client: require(ReplicatedStorage.AuraKit).start({ shapes = ReplicatedStorage.MoveKit_Shapes })
--   AuraKit.settings.shake / sound / stance / scene / day / flashes / most        see README.md
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")
local AuraKit = { Judge = require(script.Judge) }
if RunService:IsServer() and not RunService:IsClient() then
	return AuraKit -- the server draws nothing
end
local Parts = require(script.Parts)
local Look = require(script.Look)
local Moment = require(script.Moment)
local Wear = require(script.Wear)
local Ear = require(script.Ear)
local Scene = require(script.Scene)
local Tones = require(script.Tones) :: any
local Judge, Easel = AuraKit.Judge, Parts.Easel
AuraKit.Look, AuraKit.Wear, AuraKit.Moment, AuraKit.Parts, AuraKit.Ear, AuraKit.Tones, AuraKit.Scene = Look, Wear, Moment, Parts, Ear, Tones, Scene
AuraKit.settings = Wear.settings :: any
AuraKit.settings.most = 4 -- so many people burn in full detail, the nearest ones; phones 2
AuraKit.settings.flashes = true
Scene.settings = AuraKit.settings
local near = { 70, 140, 280 } -- studs: everything / no small things / only the big fire / nothing

local home: Folder? = nil
local worn: { [any]: any } = {}
local watch: { [any]: { RBXScriptConnection } } = {}
local link: { RBXScriptConnection } = {}
local count = 0

local function folder(): Folder
	local f = home
	if not f or not f.Parent then
		f = (Workspace:FindFirstChild("MoveKit_Live") or Instance.new("Folder")) :: Folder
		f.Name = "MoveKit_Live"
		f.Parent = Workspace
		home = f
	end
	return f
end
local function put(model: any) -- takes the fire away from this screen
	local w = worn[model]
	if w then
		worn[model] = nil
		count -= 1
		w:close()
	end
end
local function sort() -- who is near enough for what
	local cam = Workspace.CurrentCamera
	if not cam then
		return
	end
	local list = {}
	for _, w in worn do
		w.far = (w.root.Position - cam.CFrame.Position).Magnitude / math.max(1, w.u)
		if w:own() then
			w.far = 0
		end
		table.insert(list, w)
	end
	table.sort(list, function(a, b)
		return a.far < b.far
	end)
	local most = if Easel.detail < 0.6 then math.min(2, AuraKit.settings.most) else AuraKit.settings.most
	for i, w in list do
		local tier = if w.far < near[1] then 3 elseif w.far < near[2] then 2 elseif w.far < near[3] then 1 else 0
		w.tier = if i > most * 3 then math.min(tier, 1) elseif i > most then math.min(tier, 2) else tier
	end
end
local before = 0
local function draw(dt: number)
	local now = Workspace:GetServerTimeNow()
	Easel.look(true)
	local heard = Ear.step()
	Moment.flashes = AuraKit.settings.flashes
	if now - before > 0.25 or now < before then
		before = now
		sort()
	end
	for model, w in worn do
		if not model.Parent or not w.root.Parent then
			put(model)
			continue
		end
		local ok, more = pcall(w.draw, w, now, math.min(dt, 0.1))
		if not ok then
			warn("[AuraKit] " .. tostring(more))
			put(model)
		elseif not more then
			put(model)
		end
	end
	if Moment.step(now) == 0 and count == 0 and heard == 0 then -- nobody burns, nothing sounds: this costs nothing any more
		for _, c in link do
			c:Disconnect()
		end
		table.clear(link)
	end
end
local function act()
	local now = Workspace:GetServerTimeNow()
	for model, w in worn do
		if model.Parent then
			w:act(now)
		end
	end
end
local function change(model: any)
	local from, to, at = Judge.read(model)
	local w = worn[model]
	if w then
		w:read()
	elseif to > 0 or from > 0 and Workspace:GetServerTimeNow() - at < 0.4 then
		w = Wear.new(model, folder())
		if w then
			worn[model] = w
			count += 1
			before = 0
		end
	end
	if count > 0 and #link == 0 then
		link = { RunService.PreRender:Connect(draw), RunService.PreSimulation:Connect(act) }
	end
end
local function add(model: Instance)
	if watch[model] then
		return
	end
	watch[model] = {
		model:GetAttributeChangedSignal("Aura"):Connect(function()
			change(model)
		end),
		model.ChildAdded:Connect(function(c) -- streamed out and in again
			if c.Name == "HumanoidRootPart" and not worn[model] then
				task.defer(change, model)
			end
		end),
	}
	task.spawn(function() -- a body arrives in pieces
		if model:WaitForChild("HumanoidRootPart", 10) and model:WaitForChild("Humanoid", 10) and watch[model] and not worn[model] then
			change(model)
		end
	end)
end
local function remove(model: Instance)
	local list = watch[model]
	if list then
		for _, c in list do
			c:Disconnect()
		end
		watch[model] = nil
	end
	put(model)
end

-- o.shapes = the folder MoveKit_Shapes, o.sounds = id of the uploaded AuraKit.ogg, o.pictures = more { name = "rbxassetid://..." }
function AuraKit.start(o: any?)
	if o and o.shapes then
		Parts.Shapes.setup(o.shapes)
	end
	Parts.Pictures.use(Parts.Ids)
	if o and o.pictures then
		Parts.Pictures.use(o.pictures)
	end
	if o and o.sounds then
		Tones.id = o.sounds
	end
	local function fit() -- phones: fewer particles, no lamps
		Easel.detail = if UserInputService.PreferredInput == Enum.PreferredInput.Touch then 0.55 else 1
	end
	fit()
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(fit)
	Ear.preload()
	task.spawn(Parts.Pictures.warm)
	for _, n in { "rock1", "rock2", "rock3", "slab" } do
		task.spawn(Parts.Shapes.load, n)
	end
	CollectionService:GetInstanceAddedSignal(Judge.TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(Judge.TAG):Connect(remove)
	for _, m in CollectionService:GetTagged(Judge.TAG) do
		add(m)
	end
end
function AuraKit.count(): number -- how many burn on this screen
	return count
end
AuraKit.worn = worn -- body -> its fire (read only)
return AuraKit
