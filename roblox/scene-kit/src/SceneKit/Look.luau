--!strict
-- SceneKit / Look: the only writer of Lighting and screen effects while a scene runs. It remembers what it touched and puts it back.
-- A look is a table: { Lighting = {...}, Atmosphere = {...}, Bloom = {...}, Color = {...}, Focus = {...}, Blur = {...} }. Leave out what stays as it is.
local Lighting = game:GetService("Lighting")
local Look = {}
Look.__index = Look

export type State = { [string]: { [string]: any } }
export type Look = typeof(setmetatable({} :: {
	saved: { [string]: any },
	paused: { Instance },
	air: { Atmosphere },
	made: { [string]: Instance },
	shown: State,
}, Look))

local CLASS = { Bloom = "BloomEffect", Color = "ColorCorrectionEffect", Focus = "DepthOfFieldEffect", Blur = "BlurEffect", Atmosphere = "Atmosphere" }
-- values that change nothing: a look that does not mention an effect fades back to these
local NEUTRAL: State = {
	Bloom = { Intensity = 0, Size = 24, Threshold = 2 },
	Color = { Brightness = 0, Contrast = 0, Saturation = 0, TintColor = Color3.new(1, 1, 1) },
	Focus = { FarIntensity = 0, NearIntensity = 0, FocusDistance = 30, InFocusRadius = 50 },
	Blur = { Size = 0 },
	Atmosphere = { Density = 0, Offset = 0, Color = Color3.new(1, 1, 1), Decay = Color3.new(1, 1, 1), Glare = 0, Haze = 0 },
}

function Look.new(): Look
	local self = setmetatable({ saved = {}, paused = {}, air = {}, made = {}, shown = {} }, Look)
	for _, d in Lighting:GetChildren() do
		if d:IsA("PostEffect") and d.Enabled then d.Enabled = false; table.insert(self.paused, d) end
		if d:IsA("Atmosphere") then table.insert(self.air, d) end
	end
	for _, d in self.air do d.Parent = nil end
	return self
end

local function mix(key: string, a: any, b: any, u: number): any
	if u <= 0 then return a elseif u >= 1 then return b end
	local kind = typeof(b)
	if kind == "number" then
		if key == "ClockTime" then return (a + ((b - a + 12) % 24 - 12) * u) % 24 end -- the short way round midnight
		return a + (b - a) * u
	elseif kind == "Color3" or kind == "Vector3" then
		return a:Lerp(b, u)
	end
	return if u < 0.5 then a else b
end
function Look._base(self: Look, group: string, key: string): any
	if group == "Lighting" then
		if self.saved[key] == nil then self.saved[key] = (Lighting :: any)[key] end
		return self.saved[key]
	end
	return NEUTRAL[group][key]
end
-- blends two looks; keys missing in one of them use the place's own value (Lighting) or "no effect"
function Look.blend(self: Look, a: State, b: State, u: number)
	local out: State = {}
	for _, s in { a, b } do
		for group, keys in s do
			out[group] = out[group] or {}
			for key in keys do
				if out[group][key] == nil then
					local va, vb = a[group] and a[group][key], b[group] and b[group][key]
					if va == nil then va = self:_base(group, key) end
					if vb == nil then vb = self:_base(group, key) end
					out[group][key] = mix(key, va, vb, u)
				end
			end
		end
	end
	self:_write(out)
end
function Look._write(self: Look, now: State)
	for group, keys in self.shown do -- a key nobody mentions any more goes back
		for key in keys do
			if not (now[group] and now[group][key] ~= nil) then now[group] = now[group] or {}; now[group][key] = self:_base(group, key) end
		end
	end
	for group, keys in now do
		local target: any = Lighting
		if group ~= "Lighting" then
			target = self.made[group]
			if not target then
				target = Instance.new(CLASS[group] :: any)
				target.Name = "Scene" .. group
				for k, v in NEUTRAL[group] do target[k] = v end
				target.Parent = Lighting
				self.made[group] = target
			end
		end
		local before = self.shown[group]
		for key, v in keys do if not before or before[key] ~= v then target[key] = v end end
	end
	self.shown = now
end
function Look.restore(self: Look)
	for _, d in self.made do d:Destroy() end
	for key, v in self.saved do (Lighting :: any)[key] = v end
	for _, d in self.paused do (d :: PostEffect).Enabled = true end
	for _, d in self.air do d.Parent = Lighting end
	table.clear(self.made); table.clear(self.saved); table.clear(self.paused); table.clear(self.air); table.clear(self.shown)
end

return Look
