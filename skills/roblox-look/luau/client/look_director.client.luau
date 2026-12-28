--[[
look_director.client.luau  -> a LocalScript in StarterPlayer.StarterPlayerScripts

Blends between look presets on each player's own screen. Needs ReplicatedStorage.LookPresets.
It picks the look in this order:
  1. a zone the camera is inside (workspace.LookZones, optional)
  2. an event look: Lighting attribute EventLook, set by a server script during events
  3. the day/night cycle's current phase (only if the optional day_night.server.luau runs)
  4. the LookZones folder's DefaultPreset attribute
  5. otherwise the place's own Studio look, exactly as it was when the player joined
With none of 1-4 present it changes nothing, so it's safe to include.

Zones: a Folder or Model workspace.LookZones holding invisible, non-colliding box parts,
each with a string attribute LookPreset and optionally a number attribute Priority (ties go
to the alphabetically first part name). With streaming on, make LookZones a Model with
ModelStreamingMode = Persistent (Properties, or a server Script; never a LocalScript).
Folder attribute BlendSeconds (default 2).
Skies: Sky objects in ReplicatedStorage.LookSkies named after presets swap in instantly;
the place's own sky comes back when a look without one is active.
Sets Lighting's ActiveLook attribute, which ambient_particles.client.luau follows.
]]

local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local module = ReplicatedStorage:WaitForChild("LookPresets", 10)
if not module then
	warn("look_director: ReplicatedStorage.LookPresets is missing, so looks can't change in game.")
	return
end
local presets = require(module :: any)
local skies = ReplicatedStorage:FindFirstChild("LookSkies")
if workspace.StreamingEnabled then
	workspace:WaitForChild("LookZones", 5) -- persistent models can arrive just after join
end
local CHECK_EVERY = 0.25
local TIME_PROPS = { ["Lighting.ClockTime"] = true, ["Lighting.GeographicLatitude"] = true }

local function split(key)
	return string.match(key, "^(%w+)%.([%w_]+)$")
end

local function existing(className)
	if className == "Lighting" then
		return Lighting
	elseif className == "Workspace" then
		return workspace
	elseif className == "Terrain" then
		return workspace.Terrain
	end
	local parent = if className == "Clouds" then workspace.Terrain else Lighting
	local own = parent:FindFirstChild("Look" .. className)
	-- Post effects stack, so the game's own (a damage flash) is never taken over; a second
	-- Atmosphere, Sky or Clouds would clash, so those fall back to the place's own.
	if own or not (className == "Atmosphere" or className == "Sky" or className == "Clouds") then
		return own
	end
	return parent:FindFirstChildOfClass(className)
end

-- The place's own look, recorded once at join: values, which effects exist, and its sky.
local placeLook = Lighting:GetAttribute("ActiveLook")
local placeSky = Lighting:FindFirstChildOfClass("Sky")
local placeValues, placeMissing = {}, {}
for _, preset in presets do
	for key in preset.props do
		local className, prop = split(key)
		if className and placeValues[key] == nil and not placeMissing[className] then
			local inst = existing(className)
			if inst then
				local ok, v = pcall(function()
					return (inst :: any)[prop]
				end)
				if ok then
					placeValues[key] = v
				end
			elseif className ~= "Sky" then
				placeMissing[className] = true
			end
		end
	end
end

local function create(className)
	local inst = Instance.new(className)
	inst.Name = "Look" .. className
	if inst:IsA("PostEffect") or inst:IsA("Clouds") then
		(inst :: any).Enabled = false
	elseif inst:IsA("Atmosphere") then
		inst.Density = 0
		inst.Haze = 0
	end
	inst.Parent = if className == "Clouds" then workspace.Terrain else Lighting
	return inst
end

local tweens, generation = {}, 0
local function apply(props, seconds, returningToPlace)
	generation += 1
	local myGeneration = generation
	for _, t in tweens do
		t:Cancel()
	end
	table.clear(tweens)
	local cycleRunning = Lighting:GetAttribute("CycleRunning") == true
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local fresh = {}
	-- Anything this look lacks goes back to the place's own state from join.
	local has = {}
	for key in props do
		local className = split(key)
		if className then
			has[className] = true
		end
	end
	if not returningToPlace then
		props = table.clone(props)
		for key, value in placeValues do
			if props[key] == nil then
				props[key] = value
			end
		end
	end
	local function later(fn)
		task.delay(seconds, function()
			if generation == myGeneration then -- a newer look has started: leave it alone
				pcall(fn)
			end
		end)
	end
	for key, value in props do
		if cycleRunning and TIME_PROPS[key] then
			continue -- the cycle owns the clock
		end
		local className, prop = split(key)
		if not className then
			continue
		end
		local inst = existing(className)
		if not inst then
			if returningToPlace then
				continue
			end
			inst = create(className)
			fresh[inst] = true
		end
		local kind = typeof(value)
		if fresh[inst] then
			pcall(function()
				(inst :: any)[prop] = value -- a new effect takes its values at once, no flash from defaults
			end)
		elseif kind == "number" or kind == "Color3" or kind == "Vector3" then
			if prop == "ClockTime" then
				local from = (inst :: any)[prop]
				local delta = ((value - from + 12) % 24) - 12 -- the short way around midnight
				local holder = Instance.new("NumberValue")
				holder.Value = from
				holder.Changed:Connect(function(v)
					(inst :: any)[prop] = v % 24
				end)
				local t = TweenService:Create(holder, info, { Value = from + delta })
				t.Completed:Once(function()
					holder:Destroy()
				end)
				table.insert(tweens, t)
				t:Play()
			else
				-- some props (Terrain.GrassLength) can't be tweened from a client: set them instead,
				-- or the error would skip the rest of this look
				local ok, t = pcall(TweenService.Create, TweenService, inst, info, { [prop] = value })
				if ok then
					table.insert(tweens, t)
					t:Play()
				else
					pcall(function()
						(inst :: any)[prop] = value
					end)
				end
			end
		elseif value == false then
			later(function()
				(inst :: any)[prop] = false
			end)
		else
			pcall(function()
				(inst :: any)[prop] = value
			end)
		end
	end
	-- Effects the place didn't have and this look lacks: switch them off, and fade out haze it didn't have.
	for className in placeMissing do
		local inst = existing(className)
		if inst and inst.Name == "Look" .. className and not has[className] then
			if inst:IsA("Atmosphere") then
				local t = TweenService:Create(inst, info, { Density = 0, Haze = 0 })
				table.insert(tweens, t)
				t:Play()
			elseif inst:IsA("PostEffect") or inst:IsA("Clouds") then
				later(function()
					(inst :: any).Enabled = false
				end)
			end
		end
	end
end

local lookSky = nil
local function setSky(name)
	local wanted = skies and name and skies:FindFirstChild(name)
	if wanted then
		if lookSky and lookSky:GetAttribute("LookSky") == name then
			return
		end
		if lookSky then
			lookSky:Destroy()
		end
		lookSky = wanted:Clone()
		lookSky:SetAttribute("LookSky", name)
		if placeSky then
			placeSky.Parent = nil -- parked, not destroyed
		end
		lookSky.Parent = Lighting
	else
		if lookSky then
			lookSky:Destroy()
			lookSky = nil
		end
		if placeSky and placeSky.Parent == nil then
			placeSky.Parent = Lighting
		end
	end
end

local function zoneAt(position)
	local zones = workspace:FindFirstChild("LookZones")
	if not zones then
		return nil
	end
	local best, bestPriority, bestName = nil, -math.huge, nil
	for _, part in zones:GetDescendants() do
		local look = part:IsA("BasePart") and part:GetAttribute("LookPreset")
		if look then
			local p = part.CFrame:PointToObjectSpace(position)
			local h = part.Size / 2
			if math.abs(p.X) <= h.X and math.abs(p.Y) <= h.Y and math.abs(p.Z) <= h.Z then
				local priority = tonumber(part:GetAttribute("Priority")) or 0
				if priority > bestPriority or (priority == bestPriority and part.Name < bestName) then
					best, bestPriority, bestName = look, priority, part.Name
				end
			end
		end
	end
	return best
end

local function resolve(position)
	local zone = zoneAt(position)
	if zone then
		return zone, "zone"
	end
	local event = Lighting:GetAttribute("EventLook")
	if event then
		return event, "event"
	end
	local cycle = Lighting:GetAttribute("CyclePreset")
	if cycle then
		return cycle, "cycle"
	end
	local zones = workspace:FindFirstChild("LookZones")
	local default = zones and zones:GetAttribute("DefaultPreset")
	if default then
		return default, "default"
	end
	return nil, "place"
end

local warned = {}
local current, currentSource = "__start", "__start"
local elapsed = CHECK_EVERY
for _, attribute in { "CyclePreset", "EventLook" } do
	Lighting:GetAttributeChangedSignal(attribute):Connect(function()
		elapsed = CHECK_EVERY -- re-check on the next frame
	end)
end

RunService.Heartbeat:Connect(function(dt)
	elapsed += dt
	if elapsed < CHECK_EVERY then
		return
	end
	elapsed = 0
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local name, source = resolve(camera.CFrame.Position)
	if name and not presets[name] then
		if not warned[name] then
			warned[name] = true
			warn(("look_director: no preset named %q in LookPresets; keeping the current look"):format(name))
		end
		return
	end
	if name == current then
		currentSource = source
		return
	end
	if current == "__start" and source == "place" then
		current, currentSource = nil, source -- nothing to do: the place's own look is already showing
		return
	end
	local seconds
	if current == "__start" then
		seconds = 0
	elseif source == "cycle" and currentSource == "cycle" then
		seconds = Lighting:GetAttribute("CycleBlendSeconds") or 20
	else
		local zones = workspace:FindFirstChild("LookZones")
		seconds = (zones and zones:GetAttribute("BlendSeconds")) or 2
	end
	current, currentSource = name, source
	setSky(name)
	if name then
		apply(presets[name].props, seconds, false)
	else
		apply(placeValues, seconds, true)
	end
	Lighting:SetAttribute("ActiveLook", name or placeLook)
end)
