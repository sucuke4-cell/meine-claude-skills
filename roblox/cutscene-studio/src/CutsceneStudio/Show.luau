-- Show: plays one scene file. It places the people, lets the beats draw, moves the camera and hands clock, sounds, light and skipping to SceneKit.
-- Whatever is seen depends on the story second alone: show:draw(s) gives the same picture every time.
local Players = game:GetService("Players")
local Workspace = game:GetService("Workspace")
local Body = require(script.Parent.Body)
local Camera = require(script.Parent.Camera)
local Clock = require(script.Parent.Clock)
local Stage = require(script.Parent.Stage)
local Takes = require(script.Parent.Takes)
local CF = CFrame.new
local Show = {}
Show.__index = Show
Show.kits = nil :: any -- { MoveKit = ..., SceneKit = ..., VfxKit = ... (only for scene.effects) }, filled by CutsceneStudio.setup

local function key(list: any, t: number): any -- the last entry whose time has come
	local now = nil
	for _, k in list or {} do if t >= k[1] then now = k end end
	return now
end
local function figure(c: any): any -- a body for this screen only
	if c.model then return c.model end
	if c.player then
		local mine = Players.LocalPlayer and Players.LocalPlayer.Character
		if mine then
			mine.Archivable = true
			local m = mine:Clone()
			for _, d in m:GetDescendants() do if d:IsA("LuaSourceContainer") or d:IsA("ForceField") then d:Destroy() end end
			return m
		end
	end
	return Players:CreateHumanoidModelFromDescriptionAsync(Instance.new("HumanoidDescription"), Enum.HumanoidRigType.R15)
end

-- o.place = the folder of the set (lamps are looked for there), o.origin = CFrame the whole scene is played at (default: as written)
function Show.new(scene: any, o: any): any
	local kit = Show.kits.MoveKit
	o = o or {}
	local folder = Instance.new("Folder")
	folder.Name = "Cutscene_" .. scene.name
	folder.Parent = Workspace
	local d = setmetatable({ scene = scene, kit = kit, folder = folder, t = 0, cast = {}, pens = {}, lamps = {}, sounds = table.clone(scene.sounds or {}), clock = Clock.new(scene.length, scene.slow), place_ = o.place }, Show)
	d.easel = kit.Easel.new(folder)
	local n = 0
	local names = {}
	for name in scene.cast or {} do table.insert(names, name) end
	table.sort(names)
	for _, name in names do
		local c = scene.cast[name]
		n += 1
		local m = if o.figure then o.figure(name, c) else figure(c)
		m.Name = name
		m.Parent = folder
		local hum = m:FindFirstChildOfClass("Humanoid")
		if hum and hum.SetStateEnabled then
			hum.EvaluateStateMachine = false
			hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		end
		local a = { name = name, def = c, model = m, body = Body.new(m), seed = c.seed or n, scores = {} }
		a.way = Body.walk(a.body, c.plan)
		for i, act in c.acts or {} do
			if act.keys then a.scores[i] = Body.score(act.keys) end
		end
		if c.look then -- a name of Doll.looks, or { from = "keeper", brolly = false, coat = Color3 ... }
			local look = c.look
			if type(look) == "table" and look.from then
				local full = table.clone(kit.Doll.looks[look.from])
				for k, v in look do full[k] = v end
				look = full
			end
			a.doll = kit.Doll.dress(m, look)
		end
		d.cast[name] = a
	end
	if o.place then
		for _, p in o.place:GetDescendants() do
			if p.ClassName == "PointLight" then table.insert(d.lamps, { light = p, glass = p.Parent, bright = p.Brightness, color = p.Parent.Color, at = p.Parent.Position }) end
		end
	end
	d.show = { Body = Body, Clock = Clock, Takes = Takes }
	d.live = {}
	if scene.setup then scene.setup(d) end
	return d
end

function Show.place(d: any, name: string, t: number?): Vector3 -- where somebody stands
	return (Body.where(d.cast[name].way, t or d.t))
end
function Show.at(d: any, name: string, limb: string?): Vector3 -- where his head, hand ... is in this picture
	return Body.limb(d.cast[name].body, limb or "UpperTorso").Position
end
function Show.limb(d: any, name: string, limb: string): CFrame return Body.limb(d.cast[name].body, limb) end
function Show.hand(d: any, name: string, side: string): CFrame return Body.hand(d.cast[name].body, side) end
function Show.floor(d: any, at: Vector3): any return d.kit.Ground.under(at) end -- the floor below a point, as the pen wants it
function Show.pen(d: any, name: string, at: number, seed: number?): any -- a pen of MoveKit whose clock starts at `at`
	local p = d.pens[name]
	if not p then
		p = d.kit.Pen.new(d.easel, name .. ".", seed or #name * 7)
		d.pens[name] = p
	end
	p.t, p.t0 = d.t - at, at
	return p
end

function Show.person(d: any, a: any, t: number)
	local c = a.def
	local at, yaw, w, phase = Body.where(a.way, t)
	local q = Body.still(t, a.seed)
	if w > 0 then -- walking: arms against legs, hips and chest against each other, low when both feet are down
		local s = math.sin(phase)
		local g = c.swing or 1
		q.lean += 4 * w; q.turn += -7 * s * w
		q.y += (-0.05 - 0.13 * s * s) * w; q.side += 2.5 * math.cos(phase) * w
		q.r1 += (4 - 24 * s * g) * w; q.l1 += (4 + 24 * s * g) * w
		q.r3 += (12 - 10 * s) * w; q.l3 += (12 + 10 * s) * w
	end
	for i, act in c.acts or {} do
		if act.keys then
			local sc = a.scores[i]
			local k = t - act.at
			if k > sc.first and k < sc.last + (act.out or 0.35) then
				local pose = {}
				for word in q do pose[word] = Body.read(sc, k, word) end
				-- the breath goes on inside the pose
				pose.lean += q.lean * 0.35; pose.nod += q.nod * 0.3
				local u = math.min(1, (k - sc.first) / (act.into or 0.18), (sc.last + (act.out or 0.35) - k) / (act.out or 0.35))
				q = Body.blend(q, pose, u * u * (3 - 2 * u))
			end
		end
	end
	-- recordings of real people: the next one grows over the one before, never through standing
	local take, tw = nil :: any, 0
	for _, act in c.acts or {} do
		local p = act.take and Takes[act.take]
		if p then
			local pace, k = act.pace or 1, t - act.at
			local long = act.last or p.stop / pace
			if k > 0 and k < long then
				local into, out = act.into or 0.15, act.out or 0.3
				local u = math.min(1, k / into)
				u = u * u * (3 - 2 * u)
				local pose = Body.take(p, (act.from or 0) + k * pace)
				if act.strain then -- muscles under load tremble
					local z = act.strain(k) * 0.02
					pose = table.clone(pose)
					pose.ra *= CFrame.Angles(z * math.sin(t * 61), 0, z * math.sin(t * 53 + 1)); pose.la *= CFrame.Angles(z * math.sin(t * 57 + 2), 0, z * math.sin(t * 64 + 3))
					pose.waist *= CFrame.Angles(z * 0.6 * math.sin(t * 59 + 1), 0, z * 0.5 * math.sin(t * 47)); pose.neck *= CFrame.Angles(z * 0.7 * math.sin(t * 67), 0, 0)
				end
				if tw > 0 then take = Body.mix(take, pose, u) else take = pose end
				local v = math.min(1, (long - k) / out)
				tw = math.max(tw * (1 - u), u * v * v * (3 - 2 * v))
			end
		end
	end
	local base = CF(at) * CFrame.Angles(0, yaw, 0)
	local slide = nil
	if c.move then -- jumps, being pushed: moves the whole person away from where his feet were planted
		local m = c.move(t, d)
		if m then base = m * base; slide = m end
	end
	local o: any = { way = a.way, t = t, slide = slide, take = take, takew = tw }
	local eyes = key(c.eyes, t)
	if eyes and eyes[2] then
		local since = math.clamp((t - eyes[1]) / 0.28, 0, 1)
		local before = nil
		for _, k in c.eyes do if k[1] < eyes[1] then before = k end end
		local function point(k: any): Vector3 return if type(k[2]) == "function" then k[2](t, d) else k[2] end
		local p = point(eyes)
		if before and before[2] and since < 1 then p = point(before):Lerp(p, since * since * (3 - 2 * since)); since = 1 end
		o.look, o.lookw = p, (eyes[3] or 0.85) * since * since * (3 - 2 * since)
	end
	if c.reach then o.reach = c.reach(t, d, base) end
	a.base = base
	Body.put(a.body, base, q, o)
	if a.doll then
		local m = key(c.moods, t)
		d.kit.Doll.mood(a.model, if m then m[2] else "calm")
		local h = key(c.hands, t)
		d.kit.Doll.hands(a.model, if h then h[2] else "loose", if h then h[3] or h[2] else "loose")
	end
end

-- effects of VfxKit that belong to a person: { at = 2, to = 9, name = "StarTideAura", who = "hero", scale = 1 }. They run on their own clock, slowed down with the story.
function Show.effects(d: any, s: number)
	for i, e in d.scene.effects or {} do
		local kit = Show.kits.VfxKit
		if not kit then return end
		if not d.live[i] and s >= e.at and s < (e.to or math.huge) then
			local ctx = table.clone(e)
			ctx.character = if e.who then d.cast[e.who].model else nil
			ctx.seed = e.seed or i
			d.live[i] = kit.play(e.name, ctx) or false
		end
		local h = d.live[i]
		if h then
			h.job.speed = d.pace or 1
			if e.to and s >= e.to and not h.job.stopping then h:stop() end
		end
	end
end

function Show.draw(d: any, s: number)
	d.t = s
	for _, a in d.cast do Show.person(d, a, s) end
	Show.effects(d, s)
	d.easel:open(s)
	for i, b in d.scene.beats or {} do
		if s >= b.from and s <= b.to then
			local p = Show.pen(d, b.name or ("beat" .. i), b.from, b.seed or i * 11)
			b.draw(p, s - b.from, d, s)
		end
	end
	d.easel:close()
	if d.scene.lamps then
		for i, l in d.lamps do
			local k = d.scene.lamps(s, i, l.at, d)
			if l.k ~= k then
				l.k = k
				l.light.Brightness = l.bright * k
				l.glass.Color = Color3.new(0.1, 0.1, 0.12):Lerp(l.color, math.clamp(k, 0, 1))
			end
		end
	end
end
function Show.view(d: any, i: number, u: number, screen: number): (CFrame, number, number, number)
	return Camera.view(d.scene.shots[i], u, d.clock:toStory(screen), screen, d)
end
function Show.close(d: any)
	for _, h in d.live do if h then Show.kits.VfxKit.Runner.kill(h.job) end end
	for _, l in d.lamps do l.light.Brightness = l.bright; l.glass.Color = l.color end
	for _, a in d.cast do if a.doll then d.kit.Doll.undress(a.model) end end
	d.folder:Destroy()
end

-- The list SceneKit plays: screen seconds, shots, sounds, light. film = true leaves the drawing to the film tool.
function Show.spec(d: any, onEnd: any, film: boolean?): any
	local scene, clock = d.scene, d.clock
	local function on(s: number): number return clock:toScreen(s) end
	local shots = {}
	for i, q in scene.shots do
		local from, to = on(q.at), if scene.shots[i + 1] then on(scene.shots[i + 1].at) else clock.long
		table.insert(shots, { name = q.name or ("shot " .. i), from = from, to = to, flows = q.flows, view = function(u: number, t: number)
			local cf, fov, blur, far = Show.view(d, i, u, t)
			d.blur, d.focus = blur, far
			return cf, fov
		end })
	end
	local cues = {}
	for _, n in d.sounds do
		table.insert(cues, { at = math.min(on(n[1]), clock.long), run = function()
			local at = if type(n[3]) == "function" then n[3](n[1], d) else n[3] or Workspace.CurrentCamera.CFrame.Position
			d.kit.Voice.play(d.folder, n[2], at, n[4] or 1, n[5] or 1, n[6])
		end })
	end
	for _, e in scene.events or {} do table.insert(cues, { at = on(e.at), must = true, run = function() e.run(d) end }) end
	local function shift(list: any): any
		local out = {}
		for _, k in list or {} do
			local c = table.clone(k)
			for _, w in { "at", "from", "to" } do if c[w] then c[w] = on(c[w]) end end
			table.insert(out, c)
		end
		return out
	end
	local focus: any = nil
	local turn, back = nil :: any, nil :: any -- the sky
	local layers = {}
	if not film then
		table.insert(layers, { name = "scene", from = 0, to = clock.long + 1, update = function(t: number)
			local s = clock:toStory(t)
			d.pace = clock:speed(t)
			Show.draw(d, s)
			d.kit.Voice.step()
			d.kit.Doll.start()
			if scene.sky then
				if not turn then turn, back = Stage.sky() end
				turn(scene.sky(s, d))
			end
			local slow = clock:speed(t)
			for _, e in d.easel.dust do if e.emitter.TimeScale ~= slow then e.emitter.TimeScale = slow end end -- sparks slow down with the story
			if not focus then
				focus = Instance.new("DepthOfFieldEffect")
				focus.Name = "CutsceneFocus"
				focus.Parent = game:GetService("Lighting")
			end
			local b = d.blur or 0
			focus.FocusDistance, focus.InFocusRadius, focus.FarIntensity, focus.NearIntensity = d.focus or 30, math.max(4, (d.focus or 30) * 0.35), b * 0.8, b * 0.5
		end, destroy = function()
			if focus then focus:Destroy() end
			if back then back() end
			Show.close(d)
		end })
	end
	return { name = scene.name, length = clock.long, shots = shots, layers = layers, cues = cues, looks = shift(scene.looks), kicks = shift(scene.kicks), rumbles = shift(scene.rumbles), flashes = shift(scene.flashes), bars = scene.bars, onEnd = onEnd }
end
return Show
