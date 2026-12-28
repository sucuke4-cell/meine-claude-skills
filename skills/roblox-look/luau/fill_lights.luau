--[[
fill_lights.luau  (Studio Edit datamodel; Studio MCP execute_luau, or the command bar)

Roblox has no bounce light, so shade and night scenes go nearly black. This places soft,
invisible PointLights with no shadows to fake it.

  MODE "shade": keeps ground the sun (or the moon at night) can't reach
  MODE "grid":  evenly spread over the floor; for night looks and dark interiors
  UNDER_CANOPY: also light floors under trees, roofs and ceilings (forests, interiors)

Values default to the preset's fill_lights block when PRESET is set and LookPresets is
installed; the light cap follows the preset's budget. Rerunning replaces the previous set.
REMOVE_ONLY = true just clears them.
]]

local PRESET = nil -- e.g. "dark_fantasy_moonlit" to use its fill_lights block and budget
local MAP = workspace -- a Model or Folder holding the map
local BOUNDS = nil -- or { min = Vector3.new(x, y, z), max = Vector3.new(x, y, z) }
local SETTINGS = {
	mode = "shade",
	brightness = 0.45,
	color = Color3.fromRGB(214, 196, 178),
	range = 40,
	spacing = 34,
	under_canopy = false,
}
local GRID = 12 -- studs between floor samples (grows automatically on big maps)
local HEIGHT = 9 -- studs above the floor, lowered under low ceilings
local MAX_LIGHTS = nil -- nil: 20 for mobile_first, 40 for balanced, 60 for pc_high
local TAG_AS_NIGHT_LIGHT = "auto" -- "auto" tags the set NightLight when placed with no sun up
local REMOVE_ONLY = false

local Lighting = game:GetService("Lighting")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local function finish(result)
	local text = HttpService:JSONEncode(result)
	print(text)
	return text
end

local budget = "balanced"
if PRESET then
	local module = ReplicatedStorage:FindFirstChild("LookPresets")
	assert(module, "Install LookPresets first, or set PRESET = nil")
	local preset = (require(module:Clone() :: any))[PRESET]
	assert(preset, "No preset named " .. PRESET)
	assert(preset.fill_lights and preset.fill_lights.enabled, PRESET .. " has no fill lights; it doesn't need them")
	for k, v in preset.fill_lights do
		SETTINGS[k] = v
	end
	budget = preset.budget or budget
end
MAX_LIGHTS = MAX_LIGHTS or ({ mobile_first = 20, balanced = 40, pc_high = 60 })[budget] or 40

local old = workspace:FindFirstChild("LookFillLights")
if old then
	old:Destroy()
end
if REMOVE_ONLY then
	return finish({ removed = true })
end

local folder = Instance.new("Folder")
folder.Name = "LookFillLights"

-- World-aligned bounds of the map.
local lo, hi
local function grow(a, b)
	lo = if lo then Vector3.new(math.min(lo.X, a.X), math.min(lo.Y, a.Y), math.min(lo.Z, a.Z)) else a
	hi = if hi then Vector3.new(math.max(hi.X, b.X), math.max(hi.Y, b.Y), math.max(hi.Z, b.Z)) else b
end
if BOUNDS then
	lo, hi = BOUNDS.min, BOUNDS.max
elseif MAP:IsA("Model") and MAP ~= workspace then
	local cf, size = MAP:GetBoundingBox()
	local r = cf.Rotation -- the box follows the model's pivot, so turn it back to world axes
	local half = Vector3.new(
		math.abs(r.XVector.X) * size.X + math.abs(r.YVector.X) * size.Y + math.abs(r.ZVector.X) * size.Z,
		math.abs(r.XVector.Y) * size.X + math.abs(r.YVector.Y) * size.Y + math.abs(r.ZVector.Y) * size.Z,
		math.abs(r.XVector.Z) * size.X + math.abs(r.YVector.Z) * size.Y + math.abs(r.ZVector.Z) * size.Z
	) / 2
	lo, hi = cf.Position - half, cf.Position + half
else
	for _, p in MAP:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < 1 and p.CanCollide then
			grow(p.Position - p.Size / 2, p.Position + p.Size / 2)
		end
	end
end
assert(lo and hi, "Could not find map bounds. Set MAP or BOUNDS.")
local area = (hi.X - lo.X) * (hi.Z - lo.Z)
GRID = math.max(GRID, math.sqrt(area / 40000)) -- at most about 40,000 samples

local light = Lighting:GetSunDirection()
local nightTime = light.Y <= 0.02
if nightTime then
	light = Lighting:GetMoonDirection()
end
local mode = SETTINGS.mode
if mode == "shade" and light.Y <= 0.02 then
	mode = "grid" -- neither sun nor moon is up, so everything is shade
end

-- Walk down a column, collecting surfaces, to find the floor under roofs and canopies.
local function floorAt(x, z)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { folder }
	local top = Vector3.new(x, hi.Y + 50, z)
	local hits = {}
	for _ = 1, 8 do
		local hit = workspace:Raycast(top, Vector3.new(0, lo.Y - top.Y - 50, 0), params)
		if not hit then
			break
		end
		table.insert(hits, hit)
		if hit.Instance == workspace.Terrain then
			break -- terrain is solid ground; nothing below it matters
		end
		params:AddToFilter(hit.Instance)
	end
	for i = #hits, 1, -1 do -- lowest upward-facing surface first
		if hits[i].Normal.Y > 0.7 then
			local floor = hits[i].Position
			local ceiling = if i > 1 then hits[i - 1].Position.Y - floor.Y else math.huge
			return floor, i > 1, ceiling
		end
	end
	return nil
end

local sunParams = RaycastParams.new()
sunParams.FilterType = Enum.RaycastFilterType.Exclude
sunParams.FilterDescendantsInstances = { folder }

local candidates, sampled = {}, 0
for x = lo.X, hi.X, GRID do
	for z = lo.Z, hi.Z, GRID do
		local floor, covered, ceiling = floorAt(x, z)
		if floor then
			sampled += 1
			if covered and not SETTINGS.under_canopy then
				continue
			end
			if mode == "grid" or workspace:Raycast(floor + Vector3.new(0, 1.5, 0), light * 400, sunParams) then
				table.insert(candidates, { pos = floor, height = math.min(HEIGHT, ceiling * 0.7) })
			end
		end
	end
end

-- Shuffle so the light cap spreads lights over the whole map instead of filling one edge.
local rng = Random.new(1)
for i = #candidates, 2, -1 do
	local j = rng:NextInteger(1, i)
	candidates[i], candidates[j] = candidates[j], candidates[i]
end

local placed = {}
for _, c in candidates do
	if #placed >= MAX_LIGHTS then
		break
	end
	local free = true
	for _, q in placed do
		if (Vector3.new(c.pos.X, 0, c.pos.Z) - Vector3.new(q.pos.X, 0, q.pos.Z)).Magnitude < SETTINGS.spacing then
			free = false
			break
		end
	end
	if free then
		table.insert(placed, c)
	end
end

for i, c in placed do
	local part = Instance.new("Part")
	part.Name = "Fill" .. i
	part.Size = Vector3.new(1, 1, 1)
	part.Position = c.pos + Vector3.new(0, math.max(c.height, 2), 0)
	part.Anchored = true
	part.Transparency = 1
	part.CastShadow = false
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part:SetAttribute("LookFill", true)
	local pl = Instance.new("PointLight")
	pl.Range = SETTINGS.range
	pl.Brightness = SETTINGS.brightness
	pl.Color = SETTINGS.color
	pl.Shadows = false
	pl.Parent = part
	part.Parent = folder
end
local tagged = TAG_AS_NIGHT_LIGHT == true or (TAG_AS_NIGHT_LIGHT == "auto" and nightTime)
if tagged then
	folder:AddTag("NightLight") -- with the optional day/night cycle, these switch off by day
end
folder.Parent = workspace

return finish({
	mode = mode,
	budget = budget,
	grid = math.round(GRID),
	floorSamples = sampled,
	candidates = #candidates,
	lightsPlaced = #placed,
	cap = MAX_LIGHTS,
	taggedNightLight = tagged,
	note = "Screenshot the darkest areas. Flat and washed out: lower brightness. Visible pools: raise range and spacing together.",
})
