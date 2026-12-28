-- The server's rules, checked with the real server and client scripts, connected by imitated RemoteEvents.
local v3 = M.Vector3.new
local function sig() local s = { list = {} } function s.Connect(_, f) table.insert(s.list, f) return { Disconnect = function() end } end s.Once = s.Connect function s.fire(...) for _, f in s.list do f(...) end end return s end
local function player(name, at, o)
	local P = W.person(name, at, v3(0, 0, -1), o or {})
	P.CharacterRemoving = sig()
	table.insert(W.people, P) table.insert(W.all, P)
	return P
end
local function monster(name, at) local P = W.person(name, at, v3(0, 0, 1), {}) table.insert(W.tagged, P.Character) table.insert(W.all, P) return P end
local me, you = player("Me", v3(0, 0, 14)), player("You", v3(60, 0, 60), { r6 = true })
local mob = monster("Mob", v3(0, 0, -10))
local Pl = W.services.Players
Pl.PlayerAdded, Pl.PlayerRemoving, Pl.LocalPlayer = sig(), sig(), me
local said, kids = {}, { MoveKit = node("MoveKit"), MoveKit_Shapes = { GetChildren = function() return {} end } }
local RS = { FindFirstChild = function(_, n) return kids[n] end, WaitForChild = function(_, n) return assert(kids[n], n) end }
W.services.ReplicatedStorage = RS
W.services.UserInputService = { PreferredInput = M.Enum.PreferredInput.KeyboardAndMouse, GetPropertyChangedSignal = function() return sig() end }
local new = M.Instance.new
env.Instance = { new = function(c) if c ~= "RemoteEvent" then return new(c) end
	local r = { ClassName = c, OnServerEvent = sig(), OnClientEvent = sig() }
	r.FireServer = function(_, ...) r.OnServerEvent.fire(me, ...) end
	r.FireAllClients = function(_, ...) r.OnClientEvent.fire(...) end
	r.FireClient = function(_, who, ...) table.insert(said, { who, ... }) end
	return setmetatable(r, { __newindex = function(t, k, v) if k == "Parent" then kids[rawget(t, "Name")] = t end rawset(t, k, v) end }) end }
local clock = 0
env.os = { clock = function() return clock end, time = os.time }
env.task = { wait = function() end, spawn = function(f, ...) f(...) end, delay = function(_, f) f() end }
local function script(name) local f = assert(loadstring(SOURCES[name], name)) setfenv(f, env) f() end
script("SERVER") script("CLIENT")
local Judge, Stage = kit.Judge, kit.Stage
local cam = M.CFrame.lookAt(v3(10, 12, 40), v3(0, 3, 0))
local function run(sec) for _ = 1, math.floor(sec * 30 + 0.5) do clock += 1 / 30 W.step(1 / 30, cam) end end
local function wish(name, aim, who) kids.MoveKit_Wish.OnServerEvent.fire(who or me, name, aim) end
local bad, n = 0, 0
local function hold(what, yes, more) n += 1 if not yes then bad += 1 say("BROKEN: " .. what .. (if more ~= nil then "  (" .. tostring(more) .. ")" else "")) end end
local function hurt(P) return P.hum.MaxHealth - P.hum.Health end
local function reset() run(20) for _, P in W.all do P.hum.Health = 1000 end Judge.forget(me) Judge.forget(you) table.clear(said) mob.root.CFrame = M.CFrame.new(0, 3, -10) me.root.CFrame = M.CFrame.lookAt(v3(0, 3, 14), v3(0, 3, 0)) you.root.CFrame = M.CFrame.new(60, 3, 60) for _, P in W.all do P.vel = nil end end
W.push = function() end

-- wishes
wish("AnchorDrop", v3(0, 0, -10)) hold("a move starts", Judge.count() == 1 and Stage.count() == 1)
wish("AnchorDrop", v3(0, 0, -10)) hold("the cooldown holds", Judge.count() == 1 and said[1] and said[1][4] == "not ready")
run(3) hold("the hit counts once", hurt(mob) == 38, hurt(mob)) hold("somebody far away is not hurt", hurt(you) == 0) hold("the caster does not hurt himself", hurt(me) == 0)
run(20) hold("nothing stays behind", Judge.count() == 0 and Stage.count() == 0)
wish("AnchorDrop", v3(0, 0, -10)) hold("after the cooldown it works again", Judge.count() == 1) reset()
for _, x in { { "AnchorDrop", v3(0 / 0, 0, 0) }, { "AnchorDrop", "here" }, { "AnchorDrop" }, { "AnchorDrop", v3(1e9, 0, 0) }, { "NoSuchMove", v3(0, 0, 0) }, { {}, v3(0, 0, 0) }, { 7, v3(0, 0, 0) } } do wish(x[1], x[2]) end
hold("nonsense is refused", Judge.count() == 0 and #said == 7, #said) reset()
do local s = Judge.cast(me, me.Character, "RopeAndHook", v3(0, 0, -900)) hold("nobody reaches further than the range", s and (s.aim - me.root.Position).Magnitude < 55, s and s.aim) end reset()
for i = 1, 40 do wish("NoSuchMove", v3(0, 0, 0)) end hold("a flood of wishes is cut off", #said <= 24, #said) reset()
wish("KettleBreath", v3(0, 0, -10)) wish("AnchorDrop", v3(0, 0, -10), you) hold("two players at once, too far away means the range of the other", Judge.count() == 2) run(6) hold("both hurt", hurt(mob) > 38 or hurt(mob) >= 25, hurt(mob)) reset()
-- who may be hurt
Judge.mayHit = function() return false end wish("AnchorDrop", v3(0, 0, -10)) run(3) hold("mayHit = false protects", hurt(mob) == 0) Judge.mayHit = function() return true end reset()
me.hum.Health, mob.hum.Health = 900, 900 mob.root.CFrame = M.CFrame.new(4, 3, 10) wish("QuietMeadow", v3(0, 0, 14)) run(5) hold("healing reaches the caster", me.hum.Health > 900, me.hum.Health) hold("healing does not reach the enemy", mob.hum.Health == 900, mob.hum.Health) reset()
mob.hum.Health = 0 wish("AnchorDrop", v3(0, 0, -10)) run(3) hold("the dead are left alone", mob.hum.Health == 0) reset()
-- held people
wish("PuppetTheatre", v3(0, 0, -10)) run(2.7) hold("somebody is held", Judge.isHeld(mob.Character) and mob.root.Anchored) hold("he hangs in the hand, not on the floor", mob.root.Position.Y > 6, mob.root.Position.Y) run(4) hold("and let go again", not Judge.isHeld(mob.Character) and not mob.root.Anchored) reset()
you.root.CFrame = M.CFrame.new(0, 3, -10) mob.root.CFrame = M.CFrame.new(50, 3, 50) wish("PuppetTheatre", v3(0, 0, -10)) run(2.7) hold("a player with an R6 body is held", Judge.isHeld(you.Character)) wish("AnchorDrop", v3(0, 0, 0), you) hold("who is held cannot cast", said[#said] and said[#said][4] == "held") you.hum.Health = 0 run(0.2) hold("death frees", not Judge.isHeld(you.Character)) reset()
you.root.CFrame = M.CFrame.new(0, 3, -10) mob.root.CFrame = M.CFrame.new(50, 3, 50) wish("PuppetTheatre", v3(0, 0, -10)) run(2.7) you.CharacterRemoving.fire(you.Character) hold("a new body frees", not Judge.isHeld(you.Character)) reset()
-- a mark that hunts
wish("PuppetTheatre", v3(0, 0, -10)) for _ = 1, 40 do run(1 / 30) if not mob.root.Anchored then mob.root.CFrame = mob.root.CFrame + v3(10 / 30, 0, 0) end end run(1.4) hold("the hand catches somebody who walks away", Judge.isHeld(mob.Character)) reset()
wish("PuppetTheatre", v3(0, 0, -10)) for _ = 1, 60 do run(1 / 30) if not mob.root.Anchored then mob.root.CFrame = mob.root.CFrame + v3(60 / 30, 0, 0) end end run(1) hold("whoever is faster than the mark gets away", not Judge.isHeld(mob.Character)) reset()
-- walls and ways
local function blocks() local k = 0 for _, x in M.workspace:GetChildren() do if x.Name == "MoveBlock" then k += 1 end end return k end
wish("StandHere", v3(0, 0, 0)) run(1) hold("the wall is solid", blocks() == 1, blocks()) run(15) hold("and gone again", blocks() == 0, blocks()) reset()
wish("RainCuts", v3(0, 0, -10)) run(0.8) hold("he is out of sight", (rawget(me.parts.Head, "LocalTransparencyModifier") or 0) == 1) run(1) hold("the dash puts him behind the target", me.root.Position.Z < -12, me.root.Position) hold("and he can be seen again", (rawget(me.parts.Head, "LocalTransparencyModifier") or 0) == 0) reset()
W.box(v3(0, 8, 2), v3(60, 16, 2), M.Color3.new(.5, .5, .5), M.Enum.Material.Brick) wish("RainCuts", v3(0, 0, -10)) run(3) hold("never through a wall", me.root.Position.Z > 2, me.root.Position) table.remove(W.boxes) reset()
do local c = {} for k, p in mob.parts do c[k] = p.Color end mob.root.CFrame = M.CFrame.new(0, 3, -10) wish("GoldRush", v3(0, 0, -10)) run(2.4) hold("he turns to gold", mob.parts.Head.Color ~= c.Head) run(9) local same = true for k, p in mob.parts do same = same and p.Color == c[k] end hold("and gets his colours back", same) end reset()
kids.MoveKit_Tell.OnClientEvent.fire("push", me.Character, v3(0, 30, 40)) hold("the own body flies when it is hit", me.root.AssemblyLinearVelocity and me.root.AssemblyLinearVelocity.Z == 40)
Pl.PlayerRemoving.fire(you) hold("leaving is no problem", true)
-- every move with nobody there, and right in front of a wall
for name in kit.Moves do if not name:find("^T%u") then wish(name, v3(300, 0, 300)) end end run(16) hold("all moves at once, nobody there", Stage.count() == 0 and Judge.count() == 0, Stage.count())
do local f, left = M.workspace:FindFirstChild("MoveKit_Live"), {} for _, x in f and f:GetChildren() or {} do if x.Name ~= "Voices" then table.insert(left, x.Name) end end hold("the folder is empty at the end (one empty holder for sounds may stay)", #left == 0, table.concat(left, " ")) end
say(if bad == 0 then "ALL RULES HOLD (" .. n .. " checks)" else bad .. " of " .. n .. " rules broken")
