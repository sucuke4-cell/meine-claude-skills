-- Ear: everything one hears of the aura. Own sounds (tools/sounds.py), all in one file, see Tones.luau. Once: play(), as long as he burns: loops().
-- One moment = one sound. The energy breathes, it never hums evenly: every loop swells and falls, and its loudness follows what he does.
local ContentProvider = game:GetService("ContentProvider")
local Workspace = game:GetService("Workspace")
local Tones = require(script.Parent.Tones) :: any
local Ear = { volume = 1, most = 16, reach = 170, heard = nil :: any }

local TAKES = { zap = 4, flare = 4 } -- several takes of the same thing: never the same one twice in a row
local last: { [string]: number } = {}
local live: { any } = {}
local host: BasePart? = nil
local function stand(parent: Instance): BasePart
	local h = host
	if not h or not h.Parent then
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency, p.Size = "Voices", true, false, false, false, 1, Vector3.one
		p.CFrame = CFrame.identity
		p.Parent = parent
		host = p
		return p
	end
	return h
end
local function make(row: any, speed: number): Sound
	local s = Instance.new("Sound")
	s.SoundId, s.PlaybackSpeed, s.PlaybackRegionsEnabled = Tones.id, speed, true
	s.PlaybackRegion = NumberRange.new(row[1], row[1] + row[2])
	s.RollOffMode, s.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, Ear.reach
	return s
end
-- Returns something hush() can stop.
function Ear.play(parent: Instance, name: string, at: Vector3, loud: number, speed: number?, from: number?): any -- from = seconds into the sound
	local n = TAKES[name]
	if n then
		local i = math.random(1, n - 1)
		if i >= (last[name] or n) then
			i += 1
		end
		last[name] = i
		name ..= i
	end
	local k = speed or 0.95 + 0.1 * math.random()
	if Ear.heard then
		Ear.heard(name, at, loud, k)
	end
	local row = Tones.list[name]
	if Tones.id == "" or not row or loud * Ear.volume <= 0 then
		return nil
	end
	local cam = Workspace.CurrentCamera
	if cam and (cam.CFrame.Position - at).Magnitude > Ear.reach then
		return nil
	end
	if #live >= Ear.most then -- the quietest makes room
		local worst = 1
		for i, v in live do
			if v.full < live[worst].full then
				worst = i
			end
		end
		if live[worst].full > loud * row[3] then
			return nil
		end
		live[worst].seat:Destroy()
		table.remove(live, worst)
	end
	local seat, s = Instance.new("Attachment"), make(row, k)
	if from and from > 0 then
		if from > row[2] - 0.2 then
			return nil
		end
		s.PlaybackRegion = NumberRange.new(row[1] + from, row[1] + row[2])
	end
	seat.CFrame = CFrame.new(at)
	s.Volume, s.RollOffMinDistance = math.min(3, row[3] * loud * Ear.volume), 26
	seat.Parent = stand(parent)
	s.Parent = seat
	s:Play()
	local v = { seat = seat, sound = s, full = s.Volume, ends = Workspace:GetServerTimeNow() + row[2] / k + 0.1 }
	table.insert(live, v)
	return v
end
function Ear.hush(v: any) -- fades instead of cutting, a cut clicks
	if v and v.seat.Parent and not v.fade then
		v.fade = Workspace:GetServerTimeNow()
	end
end
-- Once per picture. Returns how many are still heard.
function Ear.step(): number
	local now = Workspace:GetServerTimeNow()
	for i = #live, 1, -1 do
		local v = live[i]
		local k = if v.fade then 1 - (now - v.fade) / 0.12 else 1
		if now > v.ends or k <= 0 or not v.seat.Parent then
			v.seat:Destroy()
			table.remove(live, i)
		elseif v.fade then
			v.sound.Volume = v.full * k
		end
	end
	return #live
end

-- The loops of one body. bag = his table, want = { name = { loud, speed } }, `down` = how fast they may fall (1/s)
function Ear.loops(bag: any, root: Instance, want: { [string]: { number } }, dt: number, down: number)
	for name in want do
		if not bag[name] then
			bag[name] = { loud = 0, speed = want[name][2] }
		end
	end
	for name, h in bag do
		local w = want[name]
		local to = if w then w[1] else 0
		h.loud += (to - h.loud) * (1 - math.exp(-dt * (if to > h.loud then 5 else down)))
		if w then
			h.speed += (w[2] - h.speed) * (1 - math.exp(-dt * 4))
		end
		if h.loud < 0.004 and to == 0 then
			if h.sound then
				h.sound:Destroy()
			end
			bag[name] = nil
			continue
		end
		local row = Tones.list[name]
		if not h.sound and Tones.id ~= "" and row then
			local s = make(row, h.speed)
			s.Name, s.Volume, s.LoopRegion, s.Looped, s.RollOffMinDistance = "AuraHum", 0, NumberRange.new(row[1], row[1] + row[2]), true, 14
			s.Parent = root
			s:Play()
			h.sound = s
		end
		if h.sound then
			h.sound.Volume = math.min(3, row[3] * h.loud * Ear.volume)
			h.sound.PlaybackSpeed = h.speed
		end
	end
end
function Ear.stop(bag: any)
	for name, h in bag do
		if h.sound then
			h.sound:Destroy()
		end
		bag[name] = nil
	end
end
function Ear.preload()
	if Tones.id ~= "" then
		local s = Instance.new("Sound")
		s.SoundId = Tones.id
		task.spawn(function()
			ContentProvider:PreloadAsync({ s })
		end)
	end
end
return Ear
