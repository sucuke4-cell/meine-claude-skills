-- Score: a move is written like a score. Every cue names a piece and when it plays: at = seconds after the click, or when = "ball.land" (a mark another cue
-- makes), with at = seconds after that. The whole score is worked out once at the start, from place, aim and seed, on the server and on every screen alike.
-- What nobody can know before (who was caught) comes later from the server as a "fact" and wakes the cues that wait for it.
local Ground = require(script.Parent.Ground)
local Num = require(script.Parent.Num)
local Stuff = require(script.Parent.Stuff)
local Score = { pieces = {} :: { [string]: any } }

function Score.add(list: { [string]: any })
	for name, piece in list do
		piece.name = name
		Score.pieces[name] = piece
	end
end

local WORDS = { piece = true, at = true, when = true, each = true, place = true, as = true, color = true, stuff = true, from = true, to = true, who = true, mute = true }
-- Finds spelling mistakes before anybody plays the move. Returns a list of sentences, empty = fine.
function Score.check(name: string, move: any): { string }
	local bad, names = {}, {}
	for i, cue in move.cues do
		local p = Score.pieces[cue.piece]
		names[cue.as or cue.piece] = p or true
		if not p then
			table.insert(bad, `{name} cue {i}: there is no piece called "{cue.piece}"`)
		else
			for k in cue do
				if not WORDS[k] and p.set[k] == nil then
					table.insert(bad, `{name} cue {i} ({cue.piece}): it has no setting "{k}"`)
				end
			end
		end
	end
	for i, cue in move.cues do
		for _, w in { cue.when, cue.place, cue.from, cue.to } do
			if type(w) == "string" and string.find(w, "%.") then
				local who, mark = string.match(w, "^([%w_]+)%.([%w_]+)$")
				local p = who and names[who]
				if not p then
					table.insert(bad, `{name} cue {i}: "{w}" points at a cue that does not exist`)
				elseif type(p) == "table" and not table.find(p.marks or {}, mark) then
					table.insert(bad, `{name} cue {i}: {who} makes no mark "{mark}" (it makes: {table.concat(p.marks or {}, ", ")})`)
				end
			end
		end
	end
	return bad
end

local function spot(s: any, word: any, i: number?, other: Vector3): Vector3
	if typeof(word) == "Vector3" then
		return word
	elseif word == "self" then
		return s.feet
	elseif word == "aim" or word == "target" or word == nil then
		return if word == nil then other else s.aim
	elseif word == "sky" then
		return s.aim + Vector3.new(0, 70, 0)
	end
	local who, mark = string.match(word, "^([%w_]+)%.([%w_]+)$")
	for _, c in s.cues do
		if c.as == who and c.spots and c.spots[mark] then
			return c.spots[mark][i or 1] or c.spots[mark][1]
		end
	end
	return other
end

local function start(s: any, n: number, cue: any, t: number, i: number?, who: any)
	local p = Score.pieces[cue.piece]
	local c: any = table.clone(p.set)
	for k, v in cue do
		c[k] = v
	end
	c.as = cue.as or cue.piece
	c.index, c.n, c.def, c.t = #s.cues + 1, i or 1, p, t
	c.key = `{n}.{i or 1}.`
	c.seed = (s.seed * 7 + n * 31 + (i or 1) * 13) % 997
	c.color = cue.color or (if cue.stuff then nil else s.move.color)
	c.stuff = Stuff.get(cue.stuff or s.move.stuff or p.stuff, c.color)
	c.color = c.color or (if c.stuff.name == "lava" then c.stuff.light else c.stuff.color)
	c.person = who or (if cue.place == "target" or cue.to == "target" then s.target else nil)
	c.feet = s.feet
	c.at = spot(s, cue.place, i, if p.home == "self" then s.feet else s.aim)
	c.from = if cue.from and cue.from ~= "hand" and cue.from ~= "around" then spot(s, cue.from, i, s.feet) else s.feet + Vector3.new(0, 3.6, 0) + s.dir * 2
	c.byHand = cue.from == nil or cue.from == "hand"
	c.to = spot(s, cue.to, i, s.aim)
	c.dir = Num.flat(c.to - s.feet, s.dir)
	c.marks, c.spots, c.zones, c.wishes, c.held, c.stop = {}, {}, {}, {}, {}, 1
	p.plan(c, s)
	c.pen = nil
	for k, v in c.marks do
		if type(v) == "number" then
			c.marks[k] = { v }
		end
	end
	for k, v in c.spots do
		if typeof(v) == "Vector3" then
			c.spots[k] = { v }
		end
	end
	for _, z in c.zones do
		z.cue = c
		table.insert(s.zones, z)
	end
	for _, w in c.wishes do
		w.t += c.t
		table.insert(s.wishes, w)
	end
	table.insert(s.cues, c)
	s.stop = math.max(s.stop, c.t + c.stop)
	if c.as == "act" or cue.piece == "act" then
		table.insert(s.acts, c)
	end
end

-- shot = { id, move, caster, feet (Vector3), aim (Vector3), target (Model?), seed }
function Score.solve(shot: any): any
	local s = shot
	s.cues, s.zones, s.wishes, s.waiting, s.acts, s.stop = {}, {}, {}, {}, {}, 0
	s.dir = Num.flat(s.aim - s.feet)
	s.feet = Ground.under(s.feet + Vector3.new(0, 2, 0)).p
	local open = {}
	for n, cue in s.move.cues do
		table.insert(open, { n = n, cue = cue })
	end
	table.sort(open, function(a, b) -- in the order of the clock, because a later leap starts where an earlier one ended
		local x, y = if a.cue.when then 1e6 else a.cue.at or 0, if b.cue.when then 1e6 else b.cue.at or 0
		return if x == y then a.n < b.n else x < y
	end)
	local moved = true
	while moved and #open > 0 do
		moved = false
		for _, o in table.clone(open) do
			local k = table.find(open, o) :: number
			local cue = o.cue
			if not cue.when then
				start(s, o.n, cue, cue.at or 0)
				table.remove(open, k)
				moved = true
			else
				local who, mark = string.match(cue.when, "^([%w_]+)%.([%w_]+)$")
				for _, c in s.cues do
					if c.as == who and c.marks[mark] then
						for i, t in c.marks[mark] do
							if i == 1 or cue.each then
								local more = table.clone(cue)
								if not cue.place and c.spots[mark] then
									more.place = cue.when
								end
								start(s, o.n, more, c.t + t + (cue.at or 0), if cue.each then i else 1)
							end
						end
						table.remove(open, k)
						moved = true
						break
					end
				end
			end
		end
	end
	s.waiting = open
	return s
end

-- The server says: at time t somebody was caught (or let go ...) by cue c.
function Score.fact(s: any, index: number, mark: string, t: number, who: any, pos: Vector3, life: number?)
	local c = s.cues[index]
	if not c then
		return
	end
	if life then
		table.insert(c.held, { who = who, t = t - c.t, life = life, from = pos, seat = #c.held + 1 })
	end
	c.marks[mark] = c.marks[mark] or {}
	c.spots[mark] = c.spots[mark] or {}
	table.insert(c.marks[mark], t - c.t)
	table.insert(c.spots[mark], pos)
	local i = #c.marks[mark]
	for _, o in s.waiting do
		if o.cue.when == `{c.as}.{mark}` and (i == 1 or o.cue.each) then
			local more = table.clone(o.cue)
			more.place = more.place or pos
			start(s, o.n, more, t + (o.cue.at or 0), i, who)
		end
	end
end
-- Where somebody who is held sits at time t (seconds of the move), or nil when he is free.
function Score.seat(s: any, h: any, c: any, t: number): CFrame?
	local k = t - c.t - h.t
	if k < 0 or k > h.life or not c.def.seat then
		return nil
	end
	return c.def.seat(c, h, k, s)
end
return Score
