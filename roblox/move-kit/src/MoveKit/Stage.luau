-- Stage: draws every running move on this screen. One connection for all of them; it switches itself off when nothing runs.
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local Acting = require(script.Parent.Acting)
local Easel = require(script.Parent.Easel)
local Ground = require(script.Parent.Ground)
local Lens = require(script.Parent.Lens)
local Pen = require(script.Parent.Pen)
local Score = require(script.Parent.Score)
local Stage = {}
local running: { [number]: any } = {}
local count = 0
local link: { RBXScriptConnection } = {}
local home: Folder? = nil
local flung: { [any]: number } = {}

local function folder(): Folder
	if not home or not home.Parent then
		local f = Instance.new("Folder")
		f.Name = "MoveKit_Live"
		f.Parent = Workspace
		home = f
	end
	return home :: Folder
end
local function rootOf(m: any): BasePart?
	return m and m:FindFirstChild("HumanoidRootPart")
end
Stage.rootOf = rootOf
function Stage.people(): { Model } -- everybody a move may touch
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

-- A piece that changed something outside the easel (a skin, a hidden body) puts it back here.
local function undo(s: any, c: any)
	if c.def.finish and c.brush and not c.undone then
		c.undone = true
		c.def.finish(c.brush, c, s)
	end
end
local function finish(id: number)
	local s = running[id]
	if s then
		for _, c in s.cues do
			undo(s, c)
		end
		running[id] = nil
		count -= 1
		s.folder:Destroy()
		if count == 0 then
			for _, c in link do
				c:Disconnect()
			end
			table.clear(link)
		end
	end
end
Stage.finish = finish

local function draw()
	local now = Workspace:GetServerTimeNow()
	for id, s in running do
		local t = now - s.zero
		local rest = s.stop + 0.1
		if t > rest + s.easel:longest() then
			finish(id)
			continue
		end
		s.easel:open(t)
		local ok, err = pcall(function()
			for _, c in s.cues do
				local k = t - c.t
				if k >= 0 and k <= c.stop and c.def.draw then
					local pen = c.brush
					if not pen then
						pen = Pen.new(s.easel, c.key, c.seed)
						c.brush = pen
					end
					pen.t, pen.t0 = k, c.t
					c.def.draw(pen, c, k, s)
				elseif k > c.stop then
					undo(s, c)
				end
			end
		end)
		s.easel:close()
		if not ok then
			warn("[MoveKit] " .. tostring(err))
			finish(id)
		end
		-- whoever is held sits exactly where the picture of the piece is, on every screen
		for _, c in s.cues do
			for _, h in c.held do
				local root = rootOf(h.who)
				local cf = Score.seat(s, h, c, t)
				if cf and root and root.Anchored then
					root.CFrame = cf
				end
			end
		end
	end
end
-- After the animations have run: the caster acts, the held struggle, bystanders duck.
local function act()
	local now = Workspace:GetServerTimeNow()
	for _, s in running do
		local t = now - s.zero
		for _, c in s.acts do
			local k = t - c.t
			if s.caster and k >= 0 and k <= c.stop then
				Acting.apply(s.caster, Acting.at(c.pose, k, c.hold))
			end
		end
		local busy = {}
		for _, c in s.cues do
			for i, h in c.held do
				local k = t - c.t - h.t
				if k >= 0 and k < h.life and h.who then
					busy[h.who] = true
					Acting.apply(h.who, Acting.victim(c.def.limp and "hang" or "held", k, i + c.seed))
				end
			end
		end
		for m, p in flung do
			local k = now - p
			if k > 1.1 or not m.Parent then
				flung[m] = nil
			elseif not busy[m] then
				busy[m] = true
				Acting.apply(m, Acting.victim("fling", k, p % 7))
			end
		end
		for _, w in s.wishes do
			local k = t - w.t
			if w.shake and w.shake >= 0.8 and w.at and k > 0 and k < 1.6 then
				for i, m in Stage.people() do
					local root = rootOf(m)
					if m ~= s.caster and not busy[m] and root then
						local far = (root.Position - w.at).Magnitude
						if far < (w.reach or 60) * 0.75 then
							Acting.apply(m, Acting.victim("duck", k - far / 220, i * 1.37))
						end
					end
				end
			end
		end
	end
end

-- shot as in Score.solve, plus zero = server time of the click.
function Stage.start(shot: any): any
	local s = Score.solve(shot)
	local f = Instance.new("Folder")
	f.Name = "Move"
	f.Parent = folder()
	s.folder = f
	s.easel = Easel.new(f)
	running[s.id] = s
	count += 1
	Lens.add(s.wishes, s.zero)
	s.wished = #s.wishes
	if #link == 0 then
		link = { RunService.PreRender:Connect(draw), RunService.PreSimulation:Connect(act) }
	end
	return s
end
function Stage.fact(id: number, ...: any)
	local s = running[id]
	if s then
		Score.fact(s, ...)
		local more = {}
		for i = s.wished + 1, #s.wishes do
			table.insert(more, s.wishes[i])
		end
		s.wished = #s.wishes
		Lens.add(more, s.zero)
	end
end
function Stage.pushed(m: any, v: Vector3) -- somebody was thrown: arms and legs fly
	if v.Magnitude > 24 then
		flung[m] = Workspace:GetServerTimeNow()
	end
end
function Stage.get(id: number): any
	return running[id]
end
function Stage.count(): number
	return count
end
return Stage
