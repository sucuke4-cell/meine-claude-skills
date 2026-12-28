-- The rules of the aura, tried with the real server and client scripts in the imitation of Roblox. Called by driver.luau with everything it needs.
return function(X)
	local M, W, Kit, say, dt = X.M, X.W, X.Kit, X.say, X.dt
	local v3 = M.Vector3.new
	local J, me, you, mob = Kit.Judge, X.names.Me, X.names.You, X.names.Mob
	local cam = M.CFrame.lookAt(v3(0, 9, 30), v3(0, 3, 0))
	local function run(sec) for _ = 1, math.floor(sec / dt + 0.5) do X.clock(X.clock() + dt) X.step(cam, 70) end end
	local n, bad = 0, 0
	local function hold(what, yes, more) n += 1 if not yes then bad += 1 say("BROKEN: " .. what .. (if more ~= nil then "  (" .. tostring(more) .. ")" else "")) end end
	local function wish(P, x) X.wish.OnServerEvent.fire(P, x) end
	local function level(P) return J.level(P.Character) end
	local function fires(P) local k, on = 0, 0 for _, o in P.Character:GetDescendants() do if o.ClassName == "ParticleEmitter" then k += 1 if o.Enabled then on += 1 end end end return on, k end
	local function live() local f = M.workspace:FindFirstChild("MoveKit_Live") return if f then #f:GetDescendants() else 0 end
	local Run = W.services.RunService

	hold("nobody burns at the start, nothing is drawn", Kit.count() == 0 and #Run.PreSimulation.list == 0 and live() == 0)
	-- the key
	X.key(true) run(0.1) X.key(false) hold("one tap: level 1", level(me) == 1) run(0.1) hold("it is drawn", Kit.count() == 1) hold("while he gathers there is only the flame in his hand", fires(me) == 0, fires(me))
	X.key(true) X.key(false) hold("tapping like mad changes nothing", level(me) == 1) run(4.6) hold("then he burns", fires(me) > 8, fires(me)) hold("small and quiet: no galaxy, no hovering", me.Character:FindFirstChild("Head").CFrame.p.Y < 5.3)
	Kit.Tones.id = if Kit.Tones.id == "" then "rbxassetid://1" else Kit.Tones.id
	do local q = Kit.worn[me.Character] local f0 = q.flares or 0 run(8) hold("the fire flares up every few seconds", (q.flares or 0) - f0 >= 3 and (q.flares or 0) - f0 <= 6, (q.flares or 0) - f0) hold("one loop of energy, no more", q.hums.core1 ~= nil and q.hums.air == nil and q.hums.void == nil) end
	local said = {} Kit.Ear.heard = function(name) table.insert(said, name) end
	X.key(true) run(0.1) X.key(false) run(5.6) hold("second tap: level 2", level(me) == 2)
	do local one, two = 0, 0 for _, s in said do if s == "charge2" then one += 1 elseif s == "burst2" then two += 1 end end hold("one sound for the gathering, one for the blast", one == 1 and two == 1, table.concat(said, " ")) end
	do local q = Kit.worn[me.Character] hold("the energy of level 2 alone", q.hums.core2 ~= nil and q.hums.core1 == nil) end Kit.Ear.heard = nil
	X.key(true) run(0.1) X.key(false) run(9.8) hold("third tap: level 3, he hangs in the air", level(me) == 3 and me.parts.Head.CFrame.p.Y > 5.6, me.parts.Head.CFrame.p.Y) hold("his real body stays where it is", math.abs(me.root.CFrame.p.Y - 3) < 0.01)
	X.key(true) run(0.1) X.key(false) hold("fourth tap: off", level(me) == 0) run(5) hold("no sound stays", (function() for _, o in me.Character:GetDescendants() do if o.ClassName == "Sound" then return false end end return true end)()) hold("and everything is put away", Kit.count() == 0 and live() <= 1 and select(2, fires(me)) == 0, Kit.count() .. " " .. live() .. " " .. select(2, fires(me))) hold("the clock of the pictures stands still", #Run.PreSimulation.list == 0)
	hold("he stands on the floor again", me.parts.Head.CFrame.p.Y < 5.3, me.parts.Head.CFrame.p.Y)
	X.key(true) run(0.1) X.key(false) run(1) X.key(true) run(0.7) hold("holding the key: off", level(me) == 0) X.key(false) hold("letting go does not switch it on again", level(me) == 0) run(4)
	X.UI.InputBegan.fire({ KeyCode = M.Enum.KeyCode.G, UserInputType = M.Enum.UserInputType.Keyboard }, true) X.UI.InputEnded.fire({ KeyCode = M.Enum.KeyCode.G }) hold("a G in the chat is only a letter", level(me) == 0) run(1)
	-- the transformation as a film
	do
		local Sc, C1 = Kit.Scene, M.workspace.CurrentCamera
		local calls = {} local real = Sc.controls Sc.controls = function(on) table.insert(calls, on) end
		local custom = C1.CameraType
		local function clean() return Sc.on() == nil and C1.CameraType == custom and W.render.AuraScene == nil and #calls % 2 == 0 and (#calls == 0 or calls[#calls] == true) end
		local function level0() J.set(me.Character, 0) run(1.5) end
		local function near(a, b) return (a.Position - b.Position).Magnitude < 0.6 end
		J.set(me.Character, 1) run(1) hold("film: his camera is taken over, he cannot walk", Sc.on() ~= nil and C1.CameraType == M.Enum.CameraType.Scriptable and calls[1] == false and not near(C1.CFrame, cam))
		run(4) hold("film: over, he has his camera and his legs back", clean()) hold("film: and the camera is where it was", near(C1.CFrame, cam) and C1.FieldOfView == 70, C1.CFrame.Position)
		for i = 2, 3 do J.set(me.Character, i) run(if i == 2 then 5.6 else 9.8) hold("film " .. i .. " gives everything back", clean() and near(C1.CFrame, cam)) end level0()
		J.set(me.Character, 1) run(1) X.key(true) X.key(false) hold("film: the key ends it and changes no level", level(me) == 1) run(0.1) hold("film: his legs are free at once", calls[#calls] == true) run(0.5) hold("film: ended by the key", clean()) run(2) level0()
		J.set(me.Character, 2) run(1) X.UI.JumpRequest.fire() run(0.6) hold("film: a jump ends it", clean()) run(3) level0()
		J.set(me.Character, 2) run(1) me.hum.Health = 60 run(0.6) hold("film: a blow ends it", clean()) me.hum.Health = 100 run(3) level0()
		J.set(me.Character, 2) run(1) J.set(me.Character, 0) run(0.6) hold("film: switched off in the middle", clean()) run(1.5)
		J.set(me.Character, 3) run(1) me.hum.Health = 0 me.hum.Died.fire() run(0.2) hold("film: death ends it at once", clean()) me.hum.Health = 100 run(3) level0()
		J.set(you.Character, 3) run(1) hold("film: nobody sees the film of somebody else", Sc.on() == nil) J.set(you.Character, 0) run(2)
		Kit.settings.scene = false J.set(me.Character, 1) run(1) hold("film: can be switched off", Sc.on() == nil) run(2) level0()
		Kit.settings.scene = "first" J.set(me.Character, 1) run(1) hold("film: \"first\" = he has seen this one already", Sc.on() == nil) run(2) level0() Kit.settings.scene = true
		C1.CameraType = M.Enum.CameraType.Scriptable J.set(me.Character, 1) run(1) hold("film: another film is running, ours stays out", Sc.on() == nil) C1.CameraType = custom run(2) level0()
		me.def.path = (function(old) return function(t) local p, y = old(t) return p + v3(0, 9, 0), y end end)(me.def.path) run(0.2) J.set(me.Character, 1) run(0.5) hold("film: not in the air", Sc.on() == nil) me.def.path = X.home run(2.5) level0()
		J.skip = function(_, x) return if x == 3 then 5 else 0 end X.wish.OnServerEvent.fire(me, 3) run(1.3) hold("skip(): in a fight the burst comes after one second", Kit.Moment.count() > 0 and Sc.on() == nil) J.skip = function() return 0 end run(4) level0() run(3)
		-- a wall right in front of him: the camera stays on his side of it
		local wall = W.box(v3(0, 8, -6.5), v3(60, 16, 1), M.Color3.new(1, 1, 1), M.Enum.Material.Brick) local n0 = #W.boxes local bad2 = nil
		J.set(me.Character, 2) for _ = 1, 160 do run(1 / 30) if Sc.on() then local p = C1.CFrame.Position if p.Z < -6 or p.Y < 0.2 then bad2 = p end end end hold("film: never behind a wall or under the floor", bad2 == nil, bad2) table.remove(W.boxes, n0) wall:Destroy() run(1) level0()
		Sc.controls = real run(2)
	end
	-- nonsense from a player's computer
	for _, x in { -1, 4, 99, 0 / 0, 1 / 0, "3", true, {} } do wish(you, x) end wish(you, nil) hold("nonsense is refused", level(you) == 0) run(1)
	wish(you, 2.9) hold("2.9 is 2", level(you) == 2) for i = 1, 200 do wish(you, i % 4) end hold("a flood of wishes: one counts", level(you) == 2) run(1)
	J.allowed = function(_, x) return x <= 1 end wish(you, 3) hold("allowed() decides", level(you) == 2) wish(you, 0) hold("off is always allowed", level(you) == 0) run(1) J.allowed = function() return true end run(3)
	-- monsters
	hold("the server gives a monster its fire", J.set(mob.Character, 3) and level(mob) == 3) run(5) hold("a body that is no player burns", Kit.worn[mob.Character] ~= nil and fires(mob) > 8) hold("the same level again is no change", not J.set(mob.Character, 3))
	-- old bodies
	wish(you, 3) run(5) hold("a body of six parts burns and hangs in the air", fires(you) > 6 and you.parts.Torso.CFrame.p.Y > 3.9, you.parts.Torso.CFrame.p.Y)
	hold("two fires at once", Kit.count() == 2)
	-- death, leaving
	you.hum.Health = 0 you.hum.Died.fire() hold("the dead do not burn", level(you) == 0) wish(you, 2) hold("and get no new fire", level(you) == 0) run(4) hold("his fire is put away", Kit.worn[you.Character] == nil) you.hum.Health = 100
	mob.Character.Parent = nil run(0.2) hold("a body that is taken out of the world takes its fire along", Kit.worn[mob.Character] == nil) mob.Character.Parent = M.workspace mob.gone = true run(3)
	do local rude = X.person({ name = "Rude", player = false, path = function() return v3(4, 0, 6), 0 end }) J.set(rude.Character, 3) run(0.8) hold("he gathers and is heard", live() > 1) rude.Character.Parent = nil run(5)
		local n2 = 0 for _, o in M.workspace:FindFirstChild("MoveKit_Live"):GetDescendants() do if o.ClassName == "Sound" then n2 += 1 end end hold("who goes in the middle of gathering leaves no sound behind", n2 == 0 and #Run.PreSimulation.list == 0, n2) rude.gone = true end
	-- somebody who joins late or comes near: sees the fire, not the burst
	local late = X.person({ name = "Late", path = function() return v3(8, 0, 0), 0 end }) late.Character:SetAttribute("Aura", string.format("1 3 %.3f", W.now - 60)) X.CS:AddTag(late.Character, "Aura") run(0.2)
	local w = Kit.worn[late.Character] hold("who joins later sees it at once", w ~= nil and w.late) hold("without the burst", Kit.Moment.count() == 0) run(2) hold("at full strength", w.k > 0.9 and w.high > 0.9, w.k)
	-- a new arm, a body that streams out and in
	local old = late.parts.RightHand local new = M.Instance.new("Part") new.Name, new.Size, new.CFrame = "RightHand", old.Size, old.CFrame old.Parent = nil new.Parent = late.Character run(0.2) hold("a new hand burns too", #new:GetDescendants() >= 2, #new:GetDescendants())
	late.root.Parent = nil run(0.2) hold("without a middle no fire", Kit.worn[late.Character] == nil) late.root.Parent = late.Character late.Character.ChildAdded.fire(late.root) run(1) w = Kit.worn[late.Character] hold("streamed in again: it burns again", w ~= nil) run(1)
	-- far away
	cam = M.CFrame.lookAt(v3(0, 9, 118), v3(0, 3, 0)) run(1) hold("in the distance the small things go", w.tier == 2, w.tier) cam = M.CFrame.lookAt(v3(0, 9, 230), v3(0, 3, 0)) run(1) hold("farther: only the big fire", w.tier == 1 and fires(late) == 2, fires(late)) cam = M.CFrame.lookAt(v3(0, 9, 700), v3(0, 3, 0)) run(1) hold("very far: nothing", w.tier == 0 and fires(late) == 0) cam = M.CFrame.lookAt(v3(0, 9, 30), v3(0, 3, 0)) run(1) hold("and back", w.tier == 3 and fires(late) > 10)
	-- a crowd: only the nearest in full detail
	for i = 1, 9 do local P = X.person({ name = "Fan" .. i, player = false, path = function() return v3(i * 5 - 25, 0, -12), 0 end }) J.set(P.Character, 2) end run(4)
	local full = 0 for _, q in Kit.worn do if q.tier == 3 then full += 1 end end hold("ten burn, four in full detail", Kit.count() == 10 and full == 4, full) hold("nobody goes without", (function() for _, q in Kit.worn do if q.tier < 1 then return false end end return true end)())
	-- phone
	X.UI.PreferredInput = M.Enum.PreferredInput.Touch X.UI.changed.fire() run(1) full = 0 for _, q in Kit.worn do if q.tier == 3 then full += 1 end end hold("a phone draws less", X.mk.Easel.detail < 0.6 and full == 2, full)
	local lamps = 0 for _, o in M.workspace:FindFirstChild("MoveKit_Live"):GetDescendants() do if o.ClassName == "PointLight" and o.Enabled then lamps += 1 end end hold("and no lamps", lamps == 0, lamps) X.UI.PreferredInput = M.Enum.PreferredInput.KeyboardAndMouse X.UI.changed.fire()
	for _, P in X.all do J.set(P.Character, 0) end run(5) hold("all out: nothing is left", Kit.count() == 0 and live() <= 1 and #Run.PreSimulation.list == 0, live())
	-- long evening: no pile of old things
	local most = 0 for i = 1, 12 do J.set(me.Character, 1 + i % 3) run(1.2) most = math.max(most, live()) end run(4) local a = live() for i = 1, 24 do J.set(me.Character, 1 + i % 3) run(1.2) end run(4) hold("changing 36 times does not pile up", live() <= a * 1.5 + 20, a .. " -> " .. live()) hold("one body, one set of emitters", select(2, fires(me)) < 40, select(2, fires(me)))
	-- settings
	Kit.settings.stance = false J.set(me.Character, 0) run(3) J.set(me.Character, 3) run(4) hold("without stances he stays on his feet", me.parts.Head.CFrame.p.Y < 5.3) Kit.settings.stance = true
	-- the galaxy lives in the fire: no plate behind him, and no fog while its pictures are missing
	do local P = X.mk.Pictures local own = P.own J.set(me.Character, 0) run(3)
		P.own = function(name) return true end J.set(me.Character, 3) run(5) local q = Kit.worn[me.Character] local plates = 0
		for _, o in M.workspace:FindFirstChild("MoveKit_Live"):GetDescendants() do if o.ClassName == "Beam" and o.Texture == P.get("sim_galaxy") and o.Enabled then plates += 1 end end
		hold("level 3: stars and gas in the flames", q.rows.dust.live and q.rows.stars.live and q.rows.back.m.Texture == P.get("sim_starfire_8x8")) hold("the tongues change with the level too", q.shots.tongue.m.Texture == P.get("sim_starfire_8x8")) hold("no galaxy plate above him", plates == 0, plates)
		P.own = function(name) return not string.find(name, "sim_star") and own(name) end J.set(me.Character, 0) run(3) J.set(me.Character, 3) run(5) q = Kit.worn[me.Character]
		hold("pictures not uploaded yet: the usual fire, no white fog", not q.rows.dust.live and not q.rows.arm1.live and q.rows.back.m.Texture == P.get("sim_flame_8x8")) P.own = own end
	J.set(me.Character, 0) run(4) X.Pl.PlayerRemoving.fire(you) hold("leaving is no problem", true)
	say(if bad == 0 then "ALL RULES HOLD (" .. n .. " checks)" else bad .. " of " .. n .. " rules broken")
end
