-- Judge: the server's half. It decides who may cast, where, how often, and who is really hit, held or let go. It draws nothing.
-- Every hit is a "zone" that the pieces wrote into the score: a ball, a line or a ring, at one moment or over a time.
local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local Ground = require(script.Parent.Ground)
local Num = require(script.Parent.Num)
local Score = require(script.Parent.Score)
local Judge = {}
Judge.moves = {} :: { [string]: any }
Judge.EARLY = 0.18 -- a click this much before the cooldown ends still counts
Judge.HOLD_MOST = 6 -- nobody is ever held longer
Judge.FREE = 1.5 -- seconds after a hold in which nobody can be caught again
local running: { any } = {}
local ready: { [any]: { [string]: number } } = {}
local free: { [any]: number } = {}
local held: { [any]: any } = {}
local nextId = 0

-- Your game may replace these: who may be hit, who may be healed, what damage does.
function Judge.mayHit(_caster: Model, _victim: Model): boolean
	return true
end
-- Healing (damage below 0) reaches the caster and whoever is on his side.
function Judge.mayHelp(caster: Model, friend: Model): boolean
	local a, b = Players:GetPlayerFromCharacter(caster), Players:GetPlayerFromCharacter(friend)
	return caster == friend or a ~= nil and b ~= nil and a.Team ~= nil and a.Team == b.Team
end
function Judge.damage(_caster: Model, victim: Model, amount: number)
	local hum = victim:FindFirstChildOfClass("Humanoid")
	if hum then
		if amount >= 0 then
			hum:TakeDamage(amount)
		else
			hum.Health = math.min(hum.MaxHealth, hum.Health - amount)
		end
	end
end
Judge.tell = function(_kind: string, ...: any) end -- set by the server script: sends to the players

local function rootOf(m: any): BasePart?
	return m and m:FindFirstChild("HumanoidRootPart")
end
local function sane(v: any): boolean
	return typeof(v) == "Vector3" and v.X == v.X and v.Y == v.Y and v.Z == v.Z and v.Magnitude < 1e5
end
function Judge.people(): { Model }
	local out: { any } = {}
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(out, p.Character)
		end
	end
	for _, m in CollectionService:GetTagged(Ground.TAG) do
		table.insert(out, m)
	end
	return out
end

-- A player (or a monster: player = its model) wants to do a move. Returns the shot or nil and why not.
function Judge.cast(who: any, caster: Model, name: any, aim: any): (any, string?)
	local move = type(name) == "string" and Judge.moves[name]
	local root, hum = rootOf(caster), caster and caster:FindFirstChildOfClass("Humanoid")
	if not move then
		return nil, "no such move"
	elseif not root or not hum or hum.Health <= 0 then
		return nil, "not alive"
	elseif held[caster] then
		return nil, "held"
	elseif not sane(aim) then
		return nil, "nonsense place"
	end
	local now = Workspace:GetServerTimeNow()
	local mine = ready[who] or {}
	ready[who] = mine
	if now < (mine[name] or 0) - Judge.EARLY then
		return nil, "not ready"
	end
	mine[name] = math.max(now, mine[name] or 0) + (move.cooldown or 4)
	-- never further away than the move reaches, and only where a floor is
	local range = move.range or 50
	local flat = Vector3.new(aim.X - root.Position.X, 0, aim.Z - root.Position.Z)
	if flat.Magnitude > range then
		aim = root.Position + flat.Unit * range
	end
	aim = Vector3.new(aim.X, math.clamp(aim.Y, root.Position.Y - 60, root.Position.Y + 60), aim.Z)
	local target, best = nil, move.lock or 9
	for _, m in Judge.people() do
		local r = rootOf(m)
		if m ~= caster and r and Judge.mayHit(caster, m) then
			local d = Vector3.new(r.Position.X - aim.X, 0, r.Position.Z - aim.Z).Magnitude
			if d < best then
				target, best = m, d
			end
		end
	end
	if target and move.aim ~= "place" then
		aim = (rootOf(target) :: BasePart).Position
	end
	local floor = Ground.under(aim)
	nextId += 1
	local shot = { id = nextId, name = name, move = move, caster = caster, feet = root.Position, aim = if floor.hit then floor.p else aim, target = target, seed = math.random(1, 900), zero = now }
	Judge.tell("cast", shot.id, name, caster, shot.feet, shot.aim, target, shot.seed, now)
	Score.solve(shot)
	shot.done, shot.touched = {}, {}
	table.insert(running, shot)
	return shot
end

local function inside(z: any, p: Vector3, t: number): (boolean, Vector3)
	local at = if type(z.at) == "function" then z.at(t) else z.at
	if not at then
		return false, p
	end
	local high = z.high or 12
	if z.to then -- a line from at to z.to, z.r to each side
		local b = if type(z.to) == "function" then z.to(t) else z.to
		local d = Vector3.new(b.X - at.X, 0, b.Z - at.Z)
		local k = math.clamp(Vector3.new(p.X - at.X, 0, p.Z - at.Z):Dot(d) / math.max(d:Dot(d), 1e-6), 0, 1)
		local q = at + (b - at) * k
		return Vector3.new(p.X - q.X, 0, p.Z - q.Z).Magnitude <= z.r * (if z.cone then math.max(0.2, k) else 1) + 1 and math.abs(p.Y - q.Y) < high, q
	end
	local d = Vector3.new(p.X - at.X, 0, p.Z - at.Z)
	local r = if type(z.r) == "function" then z.r(t) else z.r
	if d.Magnitude > r + 1 or math.abs(p.Y - at.Y) > high or z.inner and d.Magnitude < r - z.inner then
		return false, at
	end
	if z.arc and d.Magnitude > 2 and math.deg(math.acos(math.clamp(d.Unit:Dot(z.dir), -1, 1))) > z.arc / 2 then
		return false, at
	end
	return true, at
end
Judge.inside = inside

local function release(m: any)
	local h = held[m]
	if not h then
		return
	end
	held[m] = nil
	free[m] = Workspace:GetServerTimeNow() + Judge.FREE
	local root = rootOf(m)
	if root then
		root.Anchored = false
		local d = Num.flat(root.Position - h.cue.at, h.shot.dir)
		if h.zone.after then
			Judge.damage(h.shot.caster, m, h.zone.after)
		end
		Judge.tell("push", m, d * (h.zone.throw or 30) + Vector3.new(0, h.zone.throwup or 26, 0))
	end
end
Judge.release = release

local function hit(shot: any, z: any, m: any, at: Vector3, t: number)
	local root = rootOf(m) :: BasePart
	local c = z.cue
	if z.damage and z.damage ~= 0 then
		Judge.damage(shot.caster, m, z.damage)
	end
	if z.hold then
		if not held[m] and (free[m] or 0) < shot.zero + t and #c.held < (c.seats or 6) then
			local life = math.min(z.hold - (if z.till then t - z.t0 - c.t else 0), Judge.HOLD_MOST)
			if life > 0.1 then
				held[m] = { shot = shot, cue = c, zone = z, stop = t + life }
				root.Anchored = true
				Score.fact(shot, c.index, "caught", t, m, root.Position, life)
				Judge.tell("fact", shot.id, c.index, "caught", t, m, root.Position, life)
			end
		end
	elseif z.push or z.lift then
		local d = if z.along then z.dir or shot.dir elseif z.pull then -Num.flat(root.Position - at, shot.dir) else Num.flat(root.Position - at, shot.dir)
		Judge.tell("push", m, d * (z.push or 0) + Vector3.new(0, z.lift or (z.push or 0) * 0.55, 0), z.soft)
	end
	if z.mark and z.mark ~= "caught" then
		Score.fact(shot, c.index, z.mark, t, m, root.Position)
		Judge.tell("fact", shot.id, c.index, z.mark, t, m, root.Position)
	end
end

-- Call on every Heartbeat.
function Judge.step()
	local now = Workspace:GetServerTimeNow()
	local people = nil
	for i = #running, 1, -1 do
		local s = running[i]
		local t = now - s.zero
		for zi, z in s.zones do
			local a = z.cue.t + z.t0
			local b = z.cue.t + (z.t1 or z.t0)
			local over = t > b + 0.4
			if t >= a and not s.done[zi] then
				if not z.t1 or over then
					s.done[zi] = true
				end
				if not over or not z.t1 then
					local beat = if z.every then math.floor((t - a) / z.every) else 0
					people = people or Judge.people()
					for _, m in people do
						local root, hum = rootOf(m), m:FindFirstChildOfClass("Humanoid")
						local key = s.touched[m] or {}
						s.touched[m] = key
						local zk = z.once or zi -- zones with the same `once` hurt a person only one time together
						if root and hum and hum.Health > 0 and key[zk] ~= beat and (m ~= s.caster or z.self) and (z.self == "only") == (m == s.caster and z.self == "only") and (if (z.damage or 0) < 0 then Judge.mayHelp(s.caster, m) else Judge.mayHit(s.caster, m)) then
							local yes, at = inside(z, root.Position, math.min(t, b) - z.cue.t)
							if yes then
								key[zk] = beat
								hit(s, z, m, at, t)
							end
						end
					end
				end
			end
		end
		for _, c in s.cues do
			-- a mark that hunts somebody: the true place is worked out here and told to everybody when it locks
			local h = c.chase
			if h and t >= c.t and not h.done then
				local root = rootOf(h.who)
				if root then
					local d = Vector3.new(root.Position.X - h.pos.X, 0, root.Position.Z - h.pos.Z)
					local far = h.speed * math.clamp(t - c.t - h.t, 0, 0.2)
					h.pos += if d.Magnitude > far then d.Unit * far else d
				end
				h.t = t - c.t
				if h.t >= h.time then
					h.done = true
					local floor = Ground.under(h.pos + Vector3.new(0, 2, 0))
					local at = if floor.hit then floor.p else h.pos
					Score.fact(s, c.index, "lock", t, h.who, at)
					Judge.tell("fact", s.id, c.index, "lock", t, h.who, at)
				end
			end
			-- a dash really puts the caster somewhere else
			if c.moves and not c.moves.done and t >= c.t + c.moves.t then
				c.moves.done = true
				local root = rootOf(s.caster)
				local hum = s.caster:FindFirstChildOfClass("Humanoid")
				if root and hum and hum.Health > 0 and not held[s.caster] then
					root.CFrame = c.moves.to
				end
			end
			-- walls, stairs and bridges really stand there for a while
			for _, b in c.blocks or {} do
				if not b.part and not b.over and t >= c.t + b.t0 then
					local p = Instance.new("Part")
					p.Name, p.Anchored, p.Transparency, p.CanQuery, p.Size, p.CFrame = "MoveBlock", true, 1, false, b.size, b.cf
					p.Parent = Workspace
					b.part = p
				elseif b.part and t >= c.t + b.t1 then
					b.part:Destroy()
					b.part, b.over = nil, true
				end
			end
		end
		if t > s.stop + 1 then
			for _, c in s.cues do
				for _, b in c.blocks or {} do
					if b.part then
						b.part:Destroy()
					end
				end
			end
			table.remove(running, i)
		end
	end
	for m, h in held do
		local t = now - h.shot.zero
		local root = rootOf(m)
		local hum = m:FindFirstChildOfClass("Humanoid")
		if t >= h.stop or not root or not m.Parent or hum and hum.Health <= 0 then
			release(m)
		else
			for _, x in h.cue.held do
				if x.who == m then
					local cf = Score.seat(h.shot, x, h.cue, t)
					if cf then
						root.CFrame = cf
					end
				end
			end
		end
	end
end
function Judge.isHeld(m: any): boolean
	return held[m] ~= nil
end
function Judge.count(): number
	return #running
end
function Judge.forget(who: any, character: any?)
	ready[who] = nil
	if character then
		release(character)
		free[character] = nil
	end
end
return Judge
