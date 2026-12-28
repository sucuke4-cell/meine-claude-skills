-- Stage: draws every running move on this screen. One connection for all of them; it switches itself off when nothing runs.
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local Acting = require(script.Parent.Acting)
local Easel = require(script.Parent.Easel)
local Ground = require(script.Parent.Ground)
local Lens = require(script.Parent.Lens)
local Num = require(script.Parent.Num)
local Pen = require(script.Parent.Pen)
local Score = require(script.Parent.Score)
local Voice = require(script.Parent.Voice)
local Stage = {}
local DARK = { arms = true, grasp = true, twin = true, swarm = true, guards = true, erupt = true, fist = true, cage = true, giant = true }
local running: { [number]: any } = {}
local count = 0
local link: { RBXScriptConnection } = {}
local home: Folder? = nil
local flung: { [any]: number } = {}
local landed: { [any]: number } = {}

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
local function listen(s: any) -- writes down what new cues will sound like
	for i = s.heard + 1, #s.cues do
		for _, n in Voice.notes(s.cues[i]) do
			table.insert(s.notes, n)
		end
	end
	s.heard = #s.cues
end
local function speak(s: any, t: number) -- plays what is due; what is long past (somebody looked away) stays silent
	for i = #s.notes, 1, -1 do
		local n = s.notes[i]
		if n.t <= t then
			table.remove(s.notes, i)
			if t - n.t < 0.4 then
				Voice.play(folder(), n.name, n.at, n.loud, n.speed, n.life)
			end
		end
	end
end
local function rest() -- nothing runs, nobody lies on the floor, nothing is heard: switch off
	if count == 0 and next(flung) == nil and Voice.step() == 0 then
		for _, c in link do
			c:Disconnect()
		end
		table.clear(link)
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
		rest()
	end
end
Stage.finish = finish

-- Big things between the camera and the own player turn clear (see Easel.veil).
local function look()
	local me = Players.LocalPlayer and Players.LocalPlayer.Character
	local head, cam = me and me:FindFirstChild("Head") :: BasePart?, Workspace.CurrentCamera
	Easel.frame += 1
	Easel.eye = if Stage.veil and head and cam and (cam.CFrame.Position - head.Position).Magnitude < 60 then { cam.CFrame.Position, head.Position } else nil
end
local function draw()
	local now = Workspace:GetServerTimeNow()
	Voice.step()
	look()
	for id, s in running do
		local t = now - s.zero
		local rest = s.stop + 0.1
		if t > rest + s.easel:longest() then
			finish(id)
			continue
		end
		speak(s, t)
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
					if (c.stuff.name == "ink" or c.stuff.name == "shadow") and DARK[c.def.name] then -- black on black is nothing: violet light from behind
						local on = Num.part(k, 0, 0.3) * (1 - Num.part(k, c.stop - 0.4, c.stop))
						s.easel:lamp(c.at + Vector3.new(0, 7, 0) + s.dir * 7, c.stuff.light, 3.4 * on, 30)
						s.easel:lamp(c.at + Vector3.new(0, 4, 0) - s.dir * 11, c.stuff.light:Lerp(Color3.new(1, 1, 1), 0.3), 1.6 * on, 26)
					end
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
-- Somebody thrown right through the camera would be a red wall for a moment: near the lens he turns clear.
local faded: { [any]: number } = {}
local function fade(m: any, to: number)
	local was = faded[m]
	if math.abs((was or 0) - to) < 0.04 and (to > 0 or not was) then
		return
	end
	faded[m] = if to > 0 then to else nil
	for _, x in m:GetDescendants() do
		if x:IsA("BasePart") or x:IsA("Decal") then
			x.LocalTransparencyModifier = to
		end
	end
end
-- After the animations have run: the caster acts, the held struggle, bystanders duck.
local function act()
	local now = Workspace:GetServerTimeNow()
	local busy = {}
	for _, s in running do
		local t = now - s.zero
		for _, c in s.acts do
			local k = t - c.t
			if s.caster and k >= 0 and k <= c.stop then
				Acting.apply(s.caster, Acting.at(c.pose, k, c.hold))
			end
		end
		for _, c in s.cues do
			for i, h in c.held do
				local k = t - c.t - h.t
				if k >= 0 and k < h.life and h.who then
					busy[h.who] = true
					Acting.apply(h.who, Acting.victim(c.def.limp and "hang" or "held", k, i + c.seed))
				end
			end
		end
	end
	for m, p in flung do
		local k = now - p
		local down = landed[m]
		if not m.Parent or (down and now - down > 1.95) then
			flung[m], landed[m] = nil, nil
			fade(m, 0)
			continue
		end
		local root, cam = rootOf(m), Workspace.CurrentCamera
		if root and cam and Players.LocalPlayer and m ~= Players.LocalPlayer.Character then
			fade(m, 0.88 * (1 - math.clamp(((cam.CFrame.Position - root.Position).Magnitude - 5) / 7, 0, 1)))
		end
		if not busy[m] then
			busy[m] = true
			local hum = m:FindFirstChildOfClass("Humanoid")
			if not down and k > 0.15 and root and (root.AssemblyLinearVelocity.Y > -4 and k > 0.35 and Ground.under(root.Position).p.Y > root.Position.Y - 4.2 or k > 3) then
				landed[m] = now
				down = now
				Voice.play(folder(), "body_fall", root.Position, 0.9, 1 + (p * 7 % 1 - 0.5) * 0.2)
			end
			if down and hum and hum.MoveDirection.Magnitude > 0.1 and now - down > 0.25 then -- whoever wants to run gets up at once
				landed[m] = now - 2
			elseif down then
				if now - down < 0.14 then
					Acting.apply(m, Acting.victim("fling", k, p % 7))
				end
				Acting.apply(m, Acting.victim("land", now - down + 0.12, p % 7))
			else
				Acting.apply(m, Acting.victim("fling", k, p % 7))
			end
		end
	end
	for _, s in running do
		local t = now - s.zero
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
	if count == 0 then
		rest()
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
	s.notes, s.heard = {}, 0
	listen(s)
	if #link == 0 then
		link = { RunService.PreRender:Connect(draw), RunService.PreSimulation:Connect(act) }
	end
	return s
end
function Stage.fact(id: number, index: number, mark: string, ...: any)
	local s = running[id]
	if s then
		Score.fact(s, index, mark, ...)
		local c = s.cues[index]
		if c and index <= s.heard then
			for _, n in Voice.notes(c, mark) do
				table.insert(s.notes, n)
			end
		end
		local more = {}
		for i = s.wished + 1, #s.wishes do
			table.insert(more, s.wishes[i])
		end
		s.wished = #s.wishes
		Lens.add(more, s.zero)
		listen(s)
	end
end
function Stage.pushed(m: any, v: Vector3) -- somebody was thrown: arms and legs fly
	if v.Magnitude > 24 then
		flung[m], landed[m] = Workspace:GetServerTimeNow(), nil
		local root = rootOf(m)
		if root then
			Voice.play(folder(), "hurt", root.Position, 0.8, 1)
		end
	end
end
Stage.veil = true -- false for films with their own cameras
function Stage.get(id: number): any
	return running[id]
end
function Stage.count(): number
	return count
end
return Stage
