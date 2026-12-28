-- Voice: every piece is heard. The rules below say which sound belongs to which mark of a piece and to which stuff (fire, ice, wood ...), so a new move
-- has its sound at once and a blow is always heard exactly when it lands. All sounds lie in one file (see Sounds.luau, made by tools/sounds.py).
local ContentProvider = game:GetService("ContentProvider")
local Workspace = game:GetService("Workspace")
local Num = require(script.Parent.Num)
local Sounds = require(script.Parent.Sounds) :: any
local Voice = { volume = 0.85, most = 26, reach = 190, heard = nil :: any }

local FAMILY = { stone = "stone", earth = "stone", bone = "stone", ice = "ice", frost = "ice", crystal = "ice", fire = "fire", lava = "fire", melt = "fire", water = "water", slime = "slime", ink = "slime", poison = "slime", flesh = "slime",
	gold = "metal", iron = "metal", light = "light", shadow = "shadow", storm = "storm", wood = "wood", paper = "leaf", leaf = "leaf", flower = "leaf" }
local LOOP = { fire = "fire_loop", water = "water_loop", slime = "bubble_loop", storm = "storm_loop", shadow = "shadow_loop", leaf = "paper_loop", stone = "rumble_loop", ice = "wind_loop", light = "storm_loop", metal = "rumble_loop", wood = "wind_loop" }

-- One rule = { mark (or seconds, or "0"), sound ($start $hit $break $loop = the sound of the stuff), how loud (1), usual size (bigger things sound deeper), until (mark: a loop runs that long), before (seconds the sound starts earlier) }
type Rule = { any }
local function by(key: string, table: { [any]: { Rule } }): (any) -> { Rule }
	return function(c)
		return table[c[key]] or table.other or {}
	end
end
local rules: { [string]: any } = {
	act = by("pose", {
		throw = { { "go", "cast1", 0.8 } }, push = { { "go", "cast2", 0.9 } }, sweep = { { "go", "cast3" } }, slam = { { "go", "cast3" } }, pull = { { "go", "cast1" } }, point = { { "go", "cast2", 0.6 } },
		raise = { { "0", "cast3", 0.5 }, { "go", "cast1", 0.7 } }, stomp = { { "go", "giant_step", 0.4, 2 } }, kick = { { "go", "cast2" } }, draw = { { "go", "slash3", 0.6 } }, roar = { { "0", "growl", 0.35, 2 } }, other = {},
	}),
	carry = by("what", { brolly = { { "0", "umbrella" } }, sword = { { "0", "metal_start", 0.5 } }, staff = { { "0", "wood_start", 0.5 } }, other = { { "0", "cast2", 0.5 } } }),
	warn = { { "0", "tick", 0.7 }, { "full", "tick", 0.5 } },
	hunt = { { "0", "eye", 0.45 }, { "0", "shadow_loop", 0.5, 8, "lock" }, { "lock", "snap" } },
	harm = function(c)
		return if c.damage < 0 then { { "0", "heal" } } else {}
	end,
	blow = function(c)
		return { { "hit", "$hit", 1, 18 }, { "hit", "giant_step", if c.size > 17 then 0.8 else 0.35, 20 }, { "hit", "wind_hit", 0.4, 18 } }
	end,
	surge = { { "0", "$start", 1, 26 }, { "0", "wind_hit", 0.8, 26 }, { "0", "$loop", 0.9, 26, 1.6 } },
	splash = { { "hit", "$hit", 1, 14 } },
	fall = function(c)
		local heavy = c.what == "anchor" or c.what == "anvil" or c.what == "cauldron" or c.what == "bathtub"
		return { { "hit", "fall", 1, 4, false, 0.78 }, if c.chain then { "0", "chain", 0.6 } else { "0", "cast_big", 0.5 }, { "hit", if heavy or c.what == "sword" then "metal_hit" else "$hit", 1, 4 }, { "hit", "giant_step", 1, 4 }, { "hit", "stone_hit", 0.7, 4 },
			if c.fire then { "hit", "fire_hit", 1, 6 } else { "hit", "wind_hit", 0.5 }, { "gone", if heavy then "metal_break" else "$break", 0.7 } }
	end,
	swing = { { "0", "chain", 1 }, { "hit", "spin", 1, 3, false, 0.85 }, { "hit", "metal_hit", 1, 2.6 }, { "hit", "giant_step", 0.9, 3 }, { "gone", "chain", 0.5 } },
	change = function(c)
		return { { "0", if c.stuff.name == "ice" then "freeze" elseif c.stuff.name == "gold" then "coins" else "$start" }, { "done", "$break", 0.6 }, { "back", "$break", 0.9 } }
	end,
	erupt = function(c)
		if c.form == "field" then
			return { { "0", "leaf_start" }, { "up", "heal", 0.8 }, { "down", "$break", 0.6 } }
		end
		local tall = c.form == "stairs" or c.form == "wall" or c.form == "ring"
		return { { "0", "dig", 0.7, 9 }, { "up", if tall then "pillar" else "$hit", 1, 9, false, if tall then 0.3 else 0.02 }, { "up", "giant_step", 0.4, 9 }, { "down", "$break", 1, 9 } }
	end,
	topple = function(c)
		return if c.mode == "bridge" then { { "0", "wood_start" }, { "land", "$break", 0.8, 11 }, { "last", "$hit", 0.7, 11 } }
			else { { "0", "pillar", 1, 11 }, { "land", "$hit", 0.75, 11 }, { "last", "giant_step", 1.1, 11 }, { "last", "$hit", 1.1, 11 }, { "last", "quake", 0.7, 11 } }
	end,
	ray = { { "0", "charge" }, { "out", "ray", 1, 4 }, { "out", "ray_loop", 1, 4, "done" }, { "hit", "$hit", 0.8, 4 }, { "done", "$break", 0.8 } },
	breath = { { "0", "$start" }, { "0", "breath_loop", 1, 9, "done" }, { "0", "$loop", 1.3, 9, "done" } },
	bolt = function(c)
		return { if c.judge then { "hit", "charge", 0.7, 12, false, 0.85 } else { "hit", "storm_start", 0.35, 12, false, 0.2 }, { "hit", "$hit", 1, 10 }, { "hit", "giant_step", if c.size > 13 then 0.8 else 0.2, 14 } }
	end,
	cuts = { { "cut", "slash", 0.9, 13 }, { "last", "slash_big", 1, 13 }, { "last", "$hit", 0.5, 13 } },
	crescent = { { "go", "slash_big", 0.8, 11 }, { "go", "$start", 0.5 }, { "land", "$hit", 0.6, 11 } },
	rip = { { "0", "dig", 1, 5 }, { "open", "stone_hit", 1, 5 }, { "open", "$start", 1 }, { "open", "$loop", 1, 5, "shut" }, { "shut", "stone_break", 1, 5 }, { "shut", "quake", 0.5 } },
	pool = { { "0", "$start", 0.8, 9 }, { "0", "bubble_loop", 0.9, 9, "dry" }, { "0", "$loop", 0.7, 9, "dry" } },
	wave = { { "0", "rumble_loop", 1, 15, "crash" }, { "crash", "wave", 1.1, 16, false, 1.35 }, { "crash", "water_hit", 1.1, 22 }, { "crash", "giant_step", 0.7, 15 } },
	drain = function(c)
		return { { "0", if c.plug then "snap" else "water_start" }, { "0", "drain", 1, 14 }, { "open", "whirl_loop", 1, 14, "shut" }, { "open", "water_loop", 1.2, 14, "shut" }, { "shut", "water_hit", 1, 14 } }
	end,
	pour = function(c)
		return { { "0", "chain", 0.7 }, { "0", "metal_start", 0.6 }, { "land", "pour_big", 1, 6 }, { "land", if c.stuff.name == "melt" or c.stuff.name == "gold" then "coins_big" else "$hit", 0.8 }, { "land", "$loop", 1, 6, "done" }, { "done", "$break", 0.6 } }
	end,
	bubble = function(c)
		return { { "0", if c.mode == "shield" then "charge" else "water_start", 0.7, 8 }, { "0", "light_start", 0.7, 8 }, { "caught", "slime_start", 0.8 }, { "pop", "water_break", 1, 8 }, { "pop", "light_break", 0.8 } }
	end,
	block = { { "caught", "freeze" }, { "crack", "$hit" }, { "crack", "$break", 0.8 } },
	cage = { { "0", "dig", 0.8, 6 }, { "0", "$start", 1 }, { "shut", "$hit", 1, 6 }, { "shut", "chain_tight", 0.7 }, { "open", "$break", 1 } },
	tether = function(c)
		local soft = c.kind == "vine" or c.kind == "rope"
		return { { "0", if soft then "rope" elseif c.kind == "bolt" then "storm_start" else "chain" }, { "caught", if soft then "rope" elseif c.kind == "bolt" then "storm_hit" else "chain_tight" }, { "caught", "hurt", 0.5 }, { "back", "spin", 0.4 } }
	end,
	grasp = { { "0", "dig", 1, 5 }, { "caught", "grab" }, { "caught", "$hit", 0.5, 5 }, { "drop", "$break", 1, 5 }, { "drop", "body_fall" } },
	shot = function(c)
		local big = c.size > 2.8
		return { { "go", if big then "shot_big" else "shot", 1, 2.4 }, { "go", "$start", 0.45, 2 }, if c.path == "rain" then { "land", "fall", 0.35, 2, false, 0.75 } else { "land", "wind_hit", 0.25 }, { "land", "$hit", if big then 1 else 0.7, 2.4 } }
	end,
	swarm = function(c)
		if c.what == "sword" then
			return { { "0", "light_start" }, { "0", "metal_start", 0.7 }, { "full", "slash3" }, { "land", "slash", 0.7, 1.4 }, { "land", "metal_break", 0.7 }, { "last", "metal_hit", 0.7 } }
		elseif c.what == "bird" then
			return { { "0", "flock" }, { "0", "flock_loop", 1, 1.4, "last" }, { "land", "leaf_hit", 0.7 }, { "last", "$break", 1 } }
		elseif c.what == "coin" then
			return { { "0", "coins" }, { "land", "coins", 0.6 }, { "last", "coins_big", 0.8 } }
		end
		return { { "0", if c.what == "paper" then "book" else "$start" }, { "0", "paper_loop", 1, 1.4, "last" }, { "land", "$break", 0.6 }, { "full", "$start", 0.7 }, { "last", "$hit", 0.8 } }
	end,
	toss = { { "0", "$start" }, { "0", "$loop", 0.6, 1, 2 } },
	scatter = by("what", { coin = { { "0", "coins_big" } }, note = { { "0", "harp", 1 }, { 0.09, "harp", 0.9 }, { 0.18, "harp", 0.9 }, { 0.3, "harp", 0.8 }, { 0.44, "harp", 0.7 } }, splinter = { { "0", "ice_break" }, { "0", "light_break", 0.6 } }, paper = { { "0", "book" }, { "0", "leaf_break" } },
		other = { { "0", "leaf_hit", 0.8 }, { 0.1, "leaf_break", 1 } } }),
	vortex = { { "0", "wind_hit", 1, 6 }, { "0", "whirl_loop", 1.1, 6, "done" }, { "0", "$loop", 0.8, 6, "done" }, { "caught", "cast_big", 0.8 }, { "done", "wind_hit", 1, 6 } },
	rift = { { "0", "gate", 1, 9 }, { "open", "shadow_loop", 1, 9, "shut" }, { "shut", "$break", 1, 9 } },
	well = { { "0", "gate", 1, 5 }, { "open", "whirl_loop", 0.9, 5, "burst" }, { "open", "shadow_loop", 1.2, 5, "burst" }, { "burst", "charge", 1, 5, false, 0.9 }, { "burst", "star_burst", 1.1, 5 } },
	dash = { { "gone", "blink" }, { "there", "cast2", 0.7 } },
	weather = by("kind", { rain = { { "0", "water_loop", 1.1, 26, "off" } }, snow = { { "0", "wind_loop", 0.8, 26, "off" } }, other = { { "0", "wind_loop", 0.55, 20, "off" } } }),
	aura = { { "0", "$start", 1, 5 }, { "full", "$hit", 0.4, 5 }, { "0", "$loop", 1, 5, "off" }, { "off", "$break", 0.8, 5 } },
	afire = { { "touch", "$start", 0.8 }, { "touch", "$loop", 1, 1, "off" } },
	fist = function(c)
		local m = c.mode
		if m == "flick" then
			return { { "show", "shadow_start", 0.7 }, { "0", "giant_rise", 0.6, 9 }, { "hit", "snap", 1.6, 4 }, { "hit", "wind_hit", 1.2, 9 }, { "hit", "stone_hit", 0.8, 9 } }
		elseif m == "snatch" then
			return { { "0", "shadow_start", 0.8 }, { "0", "cast_big", 1, 5 }, { "caught", "grab", 1.2, 2 }, { "caught", "shadow_loop", 1.2, 5, "drop" }, { "caught", "rumble_loop", 0.9, 5, "drop" }, { "drop", "$hit", 1, 6 }, { "drop", "giant_step", 1, 7 }, { "hit", "$break", 0.6 }, { "gone", "shadow_break", 0.8 } }
		end
		return { { "hit", "fall", 1.1, 8, false, 0.78 }, { "0", "cast_big", 0.8, 5 }, { "hit", "$hit", 1.1, 8 }, { "hit", "giant_step", 1.2, 7 }, { "hit", "wind_hit", 0.7, 8 }, { "gone", "$break", 0.7, 8 } }
	end,
	arms = { { "0", "slime_start" }, { "0", "dig", 0.8, 9 }, { "up", "water_break", 0.7 }, { "strike", "cast_big", 0.6, 1, false, 0.16 }, { "strike", "$hit", 1, 9 }, { "strike", "giant_step", 0.45, 9 }, { "caught", "grab" }, { "gone", "$break", 1 } },
	serpent = { { "0", "quake", 0.8 }, { "up", "roar", 1, 4 }, { "0", "$loop", 1.1, 4, "gone" }, { "bite", "wind_hit", 0.8, 6, false, 0.25 }, { "bite", "bite", 1.1, 4 }, { "bite", "$hit", 1, 6 }, { "gone", "$break", 1 } },
	shark = { { "0", "water_loop", 1.6, 5, "jump" }, { "0", "rumble_loop", 0.7, 5, "jump" }, { "jump", "water_hit", 1, 6 }, { "jump", "roar", 0.7, 3 }, { "bite", "bite", 1.2, 5 }, { "gone", "water_hit", 0.9, 9 } },
	giant = { { "0", "giant_rise", 1, 5 }, { "0", "$start", 0.7, 9 }, { "hit", "cast_big", 1, 3, false, 0.3 }, { "hit", "$hit", 1.1, 9 }, { "hit", "giant_step", 1.3, 7 }, { "hit", "quake", 0.8 }, { "gone", "$break", 1, 7 } },
	twin = function(c)
		return if c.mode == "giant" then { { "0", "giant_rise", 0.8, 5 }, { "0", "$start", 0.8 }, { "strike", "cast_big", 1, 3, false, 0.3 }, { "strike", "$hit", 1, 8 }, { "strike", "giant_step", 1.2, 7 }, { "gone", "$break" } }
			else { { "up", "blink" }, { "0", "$start", 0.6 }, { "strike", "cast_big", 0.9, 1 }, { "strike", "hurt", 1 }, { "gone", "$break", 0.9 } }
	end,
	guards = { { "0", "dig", 1, 4 }, { "up", "$start", 0.6 }, { "strike", "slash", 1 }, { "strike", "metal_break", 0.6 }, { "gone", "$break", 1 } },
	eye = { { "0", "eye", 1.2, 8 }, { "open", "gate", 0.5, 8 }, { "look", "charge", 0.9 }, { "look", "ray_loop", 0.8, 8, "shut" }, { "shut", "shadow_break", 1.2 } },
}
Voice.rules = rules

local HARP = 0
local function word(name: string, c: any, i: number): string?
	if string.sub(name, 1, 1) == "$" then
		local f = FAMILY[c.stuff.name] or "stone"
		name = if name == "$loop" then LOOP[f] else f .. "_" .. string.sub(name, 2)
	elseif name == "slash" then
		name = "slash" .. (1 + (i + c.seed) % 3)
	elseif name == "harp" then
		HARP += 1
		name = "harp" .. (1 + (HARP * 2 + c.seed) % 5)
	end
	return if Sounds.list[name] then name else nil
end

-- What cue c sounds like: a list of { t (seconds of the move), name, at, loud, speed, life }. only = just this mark (somebody was caught), its newest moment.
function Voice.notes(c: any, only: string?): { any }
	local r = rules[c.def.name]
	if c.mute then
		return {}
	end
	if type(r) == "function" then
		r = r(c)
	end
	local out = {}
	for _, rule in r or {} do
		local mark, name, loud, usual, stop, before = rule[1], rule[2], rule[3] or 1, rule[4], rule[5], rule[6] or 0
		if only and mark ~= only then
			continue
		end
		local times: any = if type(mark) == "number" then { mark } elseif mark == "0" then { 0 } else c.marks[mark]
		local first = if only and times then #times else 1
		local size = c.size or c.radius or c.wide
		local k = if usual and type(size) == "number" then math.clamp((usual / size) ^ 0.35, 0.72, 1.3) else 1
		local last = -9
		for i, t in times or {} do
			if i >= first and t - last > 0.07 and #out < 60 then -- many at once are one sound to the ear
				last = t
				local n = word(name, c, i)
				if n then
					local spot = c.spots[mark] and (c.spots[mark][i] or c.spots[mark][1]) or (if c.def.home == "self" then c.feet else c.at)
					local life = if type(stop) == "string" then (c.marks[stop] and c.marks[stop][#c.marks[stop]] or c.stop) - t elseif stop then stop else nil
					local many = if times and #times > 3 then 0.8 else 1
					table.insert(out, { t = c.t + t - before, name = n, at = spot, loud = loud * many * (if size and usual then math.clamp((size / usual) ^ 0.3, 0.75, 1.25) else 1), speed = k * (1 + (Num.hash(i * 3 + #out, c.seed) - 0.5) * 0.11), life = life })
				end
			end
		end
	end
	return out
end

local live: { any } = {}
local host: BasePart? = nil
local function stand(parent: Instance): BasePart
	local h = host
	if not h or not h.Parent then
		h = Instance.new("Part")
		local p = h :: BasePart
		p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Transparency, p.Size = "Voices", true, false, false, false, 1, Vector3.one
		p.CFrame = CFrame.identity
		p.Parent = parent
		host = p
	end
	return h :: BasePart
end
function Voice.play(parent: Instance, name: string, at: Vector3, loud: number, speed: number, life: number?): ()
	if Voice.heard then
		Voice.heard(name, at, loud, speed, life)
	end
	local row = Sounds.list[name]
	if Sounds.id == "" or not row or Voice.volume <= 0 then
		return
	end
	local cam = Workspace.CurrentCamera
	if cam and (cam.CFrame.Position - at).Magnitude > Voice.reach then
		return
	end
	if #live >= Voice.most then -- the quietest makes room
		local worst = 1
		for i, v in live do
			if v.loud < live[worst].loud then
				worst = i
			end
		end
		if live[worst].loud > loud * row[3] then
			return
		end
		live[worst].seat:Destroy()
		table.remove(live, worst)
	end
	local seat, sound = Instance.new("Attachment"), Instance.new("Sound")
	seat.CFrame = CFrame.new(at)
	sound.SoundId, sound.Volume, sound.PlaybackSpeed = Sounds.id, math.min(3, row[3] * loud * Voice.volume * 2.2), speed
	sound.PlaybackRegionsEnabled = true
	sound.PlaybackRegion = NumberRange.new(row[1], row[1] + row[2])
	sound.RollOffMode, sound.RollOffMinDistance, sound.RollOffMaxDistance = Enum.RollOffMode.InverseTapered, 22, Voice.reach
	if row[4] then
		sound.LoopRegion, sound.Looped = NumberRange.new(row[1], row[1] + row[2]), true
	end
	seat.Parent = stand(parent)
	sound.Parent = seat
	sound:Play()
	local stop = if row[4] then life or 2 else row[2] / speed
	table.insert(live, { seat = seat, sound = sound, loud = loud * row[3], full = sound.Volume, born = Workspace:GetServerTimeNow(), stop = stop, loop = row[4] })
end
-- Once per frame: loops swell and fade, finished ones go. Returns how many are still heard.
function Voice.step(): number
	local now = Workspace:GetServerTimeNow()
	for i = #live, 1, -1 do
		local v = live[i]
		local k = now - v.born
		if k > v.stop + 0.35 or not v.seat.Parent then
			v.seat:Destroy()
			table.remove(live, i)
		elseif v.loop then
			v.sound.Volume = v.full * math.clamp(k / 0.18, 0, 1) * math.clamp((v.stop + 0.3 - k) / 0.45, 0, 1)
		end
	end
	return #live
end
function Voice.preload()
	if Sounds.id ~= "" then
		local s = Instance.new("Sound")
		s.SoundId = Sounds.id
		task.spawn(function()
			ContentProvider:PreloadAsync({ s })
		end)
	end
end
return Voice
