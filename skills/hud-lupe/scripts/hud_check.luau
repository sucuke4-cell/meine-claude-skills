-- Finds what a player sees at first sight: things on each other, off the screen, under a thumb, far apart, crooked, in the wrong corner, too small to read.
-- Paste into Studio while the game runs (Client), on every device of the list below. Good result: "HUD OK ...". Then LOOK at the picture as well.
--   _G.hudFull()  -> fills the screen (every boost, friends, weather, present). Takes a backup first. The fullest screen shows the faults (30.12.2026)
--   _G.hudCheck() -> the list of faults
--   _G.hudProof() -> builds ten faults in on purpose; the checker must find all ten
--   _G.hudWindows() -> is every window in the middle?
--   _G.hudHome()  -> gives the test account back what it had. ALWAYS before play stops
-- Devices: samsung_galaxy_a06 iphone_7 iphone_17_pro ipad_10th_generation samsung_galaxy_tab_a9 average_windows, then StopSimulationAsync()
local player = game:GetService("Players").LocalPlayer
local hud = player.PlayerGui:FindFirstChild("RainHUD", true) :: any
local R = game:GetService("ReplicatedStorage").RainCatcherRemotes
local CORNER = { Coins = true, Gold = true, Goal = true, Status = true, Gift = true }
local INSIDE = { Boosts = true, Bar = true, Corner = true } -- of these the single things count, not the frame around them
local THINGS = { Auto = true, Worth = true, Glass = true }
local MIN_TEXT = 9 -- height of a letter box in points; below it nobody reads it on a phone

local function shown(o: any): boolean
	while o and o ~= hud do
		if o:IsA("GuiObject") and not o.Visible then
			return false
		end
		o = o.Parent
	end
	return true
end
local function plain(o: any): { number }
	local a, s = o.AbsolutePosition, o.AbsoluteSize
	return { a.X, a.Y, a.X + s.X, a.Y + s.Y }
end
-- what one really sees: with the words and knobs that lean out of the frame (the lever of the Auto button lay on a number, 30.12.2026)
local function box(o: any): { number }
	local b = plain(o)
	if o.Name ~= "Auto" and not o.Name:find("^Boost_") then
		return b
	end
	for _, d in o:GetDescendants() do
		if shown(d) and (d.Name == "Knob" or (d:IsA("TextLabel") and d.Text ~= "")) then
			local p = plain(d)
			if d:IsA("TextLabel") then -- the letters, not their wide place
				local w, h = (p[3] - p[1] - math.min(d.TextBounds.X, p[3] - p[1])) / 2, (p[4] - p[2] - math.min(d.TextBounds.Y, p[4] - p[2])) / 2
				p = { p[1] + w, p[2] + h, p[3] - w, p[4] - h }
			end
			b = { math.min(b[1], p[1]), math.min(b[2], p[2]), math.max(b[3], p[3]), math.max(b[4], p[4]) }
		end
	end
	return b
end
local function both(a: { number }, b: { number }): (number, number)
	return math.min(a[3], b[3]) - math.max(a[1], b[1]), math.min(a[4], b[4]) - math.max(a[2], b[2])
end

_G.hudCheck = function(): string
	local out, parts, boosts = {}, {}, {}
	local function bad(text: string, ...) table.insert(out, text:format(...)) end
	for _, f in hud:GetChildren() do
		if f:IsA("GuiObject") and f.Visible and f.AbsoluteSize.X > 4 and f.Name ~= "Toasts" then
			if INSIDE[f.Name] then
				for _, c in (if f.Name == "Bar" then f.Water else f):GetChildren() do
					if c:IsA("GuiObject") and c.Visible and (c.Name:find("^Boost_") or THINGS[c.Name] or CORNER[c.Name]) then
						table.insert(parts, c)
						if c.Name:find("^Boost_") then
							table.insert(boosts, c)
						end
					end
				end
			else
				table.insert(parts, f)
			end
		end
	end
	local screen = box(hud)
	local back = player.PlayerGui:FindFirstChild("FwjelaaUI_Backdrop") -- the REAL glass, also beside the camera hole (measured from the safe area a strip of 62 px stayed empty and unseen, 30.12.2026)
	if back then
		local real = plain(back)
		screen = { real[1], screen[2], real[3], real[4] }
	end
	local wide, high = screen[3] - screen[1], screen[4] - screen[2]
	-- 1 on each other, off the screen
	for i, a in parts do
		local A = box(a)
		if A[1] < screen[1] - 2 or A[2] < screen[2] - 60 or A[3] > screen[3] + 2 or A[4] > screen[4] + 2 then
			bad("%s leaves the screen", a.Name)
		end
		for j = i + 1, #parts do
			local w, h = both(A, box(parts[j]))
			local own = (a.Name == "BoostHit" and parts[j].Name:find("^Boost_")) or (parts[j].Name == "BoostHit" and a.Name:find("^Boost_")) -- the touch area of the row lies on the row
			if w > 2 and h > 2 and not own then
				bad("%s lies on %s (%d x %d)", a.Name, parts[j].Name, w, h)
			end
		end
	end
	-- 2 under a thumb: Roblox' own stick and jump button, where they really are
	local touch = player.PlayerGui:FindFirstChild("TouchGui")
	if touch and touch.Enabled then
		for _, name in { "ThumbstickStart", "ThumbstickFrame", "JumpButton" } do
			local t = touch:FindFirstChild(name, true) :: any
			if t and t:IsA("GuiObject") and t.Visible and t.AbsoluteSize.X > 4 then
				for _, a in parts do
					local w, h = both(box(a), box(t))
					local corner = a.Name:find("^Boost_") and name ~= "JumpButton" -- the user wants them in the corner under the stick: they may touch its lower edge
					if w > 2 and h > (if a.Name == "BoostHit" then 9 elseif corner then a.AbsoluteSize.Y * 0.6 else 2) then
						bad("%s is under the thumb (%s, %d x %d)", a.Name, name, w, h)
					end
				end
			end
		end
	end
	for _, name in { "Coins", "Goal", "Status" } do -- the left side begins at the edge of the glass
		local f = hud.Corner:FindFirstChild(name)
		if f and f.Visible and f.AbsolutePosition.X - screen[1] > wide * 0.04 then
			bad("%s leaves a strip of %d free on the left", name, f.AbsolutePosition.X - screen[1])
		end
	end
	for _, f in hud.Corner:GetChildren() do -- the block in the corner stays small ("zu groß, bei jedem Gerät", 30.12.2026)
		if f:IsA("GuiObject") and f.Visible and CORNER[f.Name] and f.AbsolutePosition.X + f.AbsoluteSize.X - screen[1] > wide * 0.25 then
			bad("%s in the corner is too big", f.Name)
		end
	end
	local buttons = hud:FindFirstChild("Launcher") -- and the buttons end at the edge on the right
	if buttons and buttons.Visible and screen[3] - box(buttons)[3] > wide * 0.04 then
		bad("Launcher leaves a strip of %d free on the right", screen[3] - box(buttons)[3])
	end
	local tank = hud.Bar.Water:FindFirstChild("Glass") -- the water bar (the present has a "Glass" too): in the middle, at the bottom, whatever else needs room (30.12.2026: I had pushed it 45 px to the right)
	if tank and shown(tank) then
		local T = box(tank)
		local aside = (T[1] + T[3] - screen[1] - screen[3]) / 2
		if math.abs(aside) > wide * 0.01 then
			bad("the water bar is %d beside the middle", aside)
		end
		if screen[4] - T[4] > high * 0.07 then
			bad("the water bar has an empty strip of %d under it", screen[4] - T[4])
		end
	end
	-- 3 the boosts: one group, bottom left, same gaps, in line
	if #boosts > 0 then
		local group = box(boosts[1])
		local rows: { [number]: { any } } = {}
		for _, b in boosts do
			local B = box(b)
			group = { math.min(group[1], B[1]), math.min(group[2], B[2]), math.max(group[3], B[3]), math.max(group[4], B[4]) }
			local y = math.round(B[2] / 3)
			local key = if rows[y - 1] then y - 1 elseif rows[y + 1] then y + 1 else y
			rows[key] = rows[key] or {}
			table.insert(rows[key], B)
		end
		if group[1] - screen[1] > wide * 0.04 then
			bad("the boosts are not in the left corner (%d %% beside it)", (group[1] - screen[1]) / wide * 100)
		end
		if screen[4] - group[4] > high * 0.05 then
			bad("the boosts are not at the bottom (%d %% of the height is under them)", (screen[4] - group[4]) / high * 100)
		end
		if group[3] - group[1] > wide * 0.32 then
			bad("the boosts are spread out (%d %% of the width)", (group[3] - group[1]) / wide * 100)
		end
		for _, row in rows do
			table.sort(row, function(a, b) return a[1] < b[1] end)
			for i = 2, #row do
				local gap, size = row[i][1] - row[i - 1][3], row[i][3] - row[i][1]
				if gap > size * 0.3 then
					bad("a hole of %d between two boosts", gap)
				end
			end
		end
	end
	-- 4 words: big enough, not wider than their place
	for _, a in parts do
		for _, l in a:GetDescendants() do
			if l:IsA("TextLabel") and l.Text ~= "" and l.TextTransparency < 0.5 and shown(l) then
				local scale = 1
				local up = l :: any
				while up and up ~= hud.Parent do
					local u = up:FindFirstChildOfClass("UIScale")
					scale *= if u then u.Scale else 1
					up = up.Parent
				end
				if l.TextSize * scale < MIN_TEXT then
					bad("%s: \"%s\" is too small (%.1f)", a.Name, l.Text, l.TextSize * scale)
				end
				if l.TextBounds.X > l.AbsoluteSize.X + 6 and not l.TextWrapped then
					bad("%s: \"%s\" is wider than its place", a.Name, l.Text)
				end
			end
		end
	end
	local head = ("%d x %d, %d parts, %d boosts"):format(wide, high, #parts, #boosts)
	return if #out == 0 then "HUD OK " .. head else "HUD " .. #out .. " FAULTS " .. head .. "\n- " .. table.concat(out, "\n- ")
end

-- distances to the REAL edges in the units of the design: the same thing must have the same distance on every phone. Feed the lines of all devices to compare_devices.py
_G.hudNumbers = function(device: string): string
	local glass = plain(player.PlayerGui:FindFirstChild("FwjelaaUI_Backdrop") or hud)
	local s = hud:FindFirstChildOfClass("UIScale").Scale
	local out = { "DEVICE " .. device .. (" %d x %d"):format(glass[3] - glass[1], glass[4] - glass[2]) }
	local tank = hud.Bar.Water:FindFirstChild("Glass") -- by its full path: the present has a "Glass" too
	local list: { any } = { { "Coins", hud.Corner.Coins }, { "Goal", hud.Corner.Goal }, { "Status", hud.Corner.Status }, { "Gift", hud.Corner.Gift }, { "Buttons", hud.Launcher }, { "Boosts", hud.Boosts }, { "WaterBar", tank } }
	for _, e in list do
		local o = e[2]
		if o and shown(o) and o.AbsoluteSize.X > 4 then
			local b = plain(o)
			table.insert(out, ("%s left %d right %d bottom %d middle %d"):format(e[1], (b[1] - glass[1]) / s, (glass[3] - b[3]) / s, (glass[4] - b[4]) / s, ((b[1] + b[3]) - (glass[1] + glass[3])) / 2 / s))
		end
	end
	return table.concat(out, "\n")
end

_G.hudFull = function(): string
	for _ = 1, 120 do
		if player:GetAttribute("Coins") and player.Character and not player:GetAttribute("LoadingScreen") then
			break
		end
		task.wait(0.5)
	end
	task.wait(2)
	R.Admin:FireServer("backup")
	task.wait(2)
	if (player:GetAttribute("AdminSince") or 0) == 0 then
		return "no backup, nothing done"
	end
	for _, id in { "rain", "cocoa", "tea", "soup", "fizz" } do
		R.Potion:FireServer(id)
		task.wait(0.8)
	end
	R.Admin:FireServer("buddy", 2)
	R.Admin:FireServer("rain", "golden")
	player:SetAttribute("BoostUntil", math.floor(workspace:GetServerTimeNow()) + 260) -- only on this screen
	player:SetAttribute("Team", 3)
	task.wait(3)
	return "full"
end

_G.hudProof = function(): string
	if _G.hudCheck():sub(1, 6) ~= "HUD OK" then -- a fault that is already there would count as "found" (30.12.2026)
		return "PROOF NOT POSSIBLE: repair the faults of hudCheck first"
	end
	local row = hud.Boosts
	local one: any = nil -- the left one of a row with several
	for _, c in row:GetChildren() do
		if c.Name:find("^Boost_") and c.Visible and c.Position.X.Offset == 0 and (not one or c.Position.Y.Offset > one.Position.Y.Offset) then
			one = c
		end
	end
	local label = one:FindFirstChildWhichIsA("TextLabel", true)
	local place, at, size = row.Position, one.Position, label.TextSize
	local missed = {}
	local function try(name: string, word: string, change: () -> ())
		local found = false
		for _ = 1, 4 do -- the game puts the row back twice a second: try again if it was quicker
			change()
			task.wait()
			found = found or _G.hudCheck():find(word, 1, true) ~= nil
		end
		if not found then
			table.insert(missed, name)
		end
		row.Position, one.Position, label.TextSize = place, at, size
		task.wait() task.wait()
	end
	try("on the present", "lies on", function() local g, h = hud.Corner.Gift, hud row.Position = UDim2.fromOffset((g.AbsolutePosition.X - h.AbsolutePosition.X) / h.UIScale.Scale, (g.AbsolutePosition.Y - h.AbsolutePosition.Y) / h.UIScale.Scale + 90) end)
	try("not at the bottom", "not at the bottom", function() row.Position = place - UDim2.fromScale(0, 0.35) end)
	try("off the screen", "leaves the screen", function() row.Position = place - UDim2.fromScale(0.6, 0) end)
	try("hole", "a hole", function() one.Position = at - UDim2.fromOffset(60, 0) end)
	try("tiny word", "too small", function() label.TextSize = 6 end)
	try("on the lever", "lies on", function() row.Position = place + UDim2.fromScale(0.13, 0) end)
	local coins = hud.Corner.Coins.Position
	try("strip on the left", "leaves a strip", function() hud.Corner.Coins.Position = coins + UDim2.fromOffset(300, 0) end)
	hud.Corner.Coins.Position = coins
	local block = hud.Corner.UIScale
	local small = block.Scale
	try("corner too big", "is too big", function() block.Scale = small * 3 end)
	block.Scale = small
	local right = hud.Launcher.Position
	try("strip on the right", "free on the right", function() hud.Launcher.Position = right - UDim2.fromScale(0.08, 0) end)
	hud.Launcher.Position = right
	local bar = hud.Bar.Position
	try("bar beside the middle", "beside the middle", function() hud.Bar.Position = bar + UDim2.fromScale(0.05, 0) end)
	hud.Bar.Position = bar
	try("bar too high", "empty strip of", function() hud.Bar.Position = bar - UDim2.fromScale(0, 0.08) end)
	hud.Bar.Position = bar
	return if #missed == 0 then "PROOF OK, all eleven built-in faults found" else "PROOF FAILED, not found: " .. table.concat(missed, ", ")
end

-- every window in the middle? Needs the LocalScript tools/studio/window_remote.luau of Rain Catcher (RC_Do). left/right and top/bottom should be equal (5 points spare);
-- windows with round buttons at the left side stand 13 further right on purpose. Five windows stood too far right and all too low on PC and tablets (31.12.2026)
_G.hudWindows = function(names: { string }?): string
	local go = game:GetService("ReplicatedStorage"):FindFirstChild("RC_Do") :: any
	if not go then return "RC_Do is missing: put tools/studio/window_remote.luau into StarterPlayerScripts first" end
	local gui, view = hud.Parent, workspace.CurrentCamera.ViewportSize
	local inset, out, faults = game:GetService("GuiService"):GetGuiInset().Y, {}, 0
	for _, n in names or { "Boosts", "Charms", "Daily", "Settings", "Wheel", "Shop", "Potions", "Album", "Goals", "Buddies", "Garden", "Diary" } do
		go:Invoke("open", n)
		task.wait(1.4)
		local w = gui:FindFirstChild(n)
		local tabs = false
		if go:Invoke("now") ~= n or not w then table.insert(out, n .. " did not open") continue end
		local l, t, r, b = math.huge, math.huge, -math.huge, -math.huge
		for _, x in w:GetDescendants() do
			tabs = tabs or x.Name:sub(1, 4) == "Tab_"
			if x:IsA("GuiObject") and x.AbsoluteSize.X > 60 and x.AbsoluteSize.Y > 25 and (x.Name == "Wall" or x.Name == "Sign" or x.Name == "Picture") then
				local p, s = x.AbsolutePosition, x.AbsoluteSize
				l, t, r, b = math.min(l, p.X), math.min(t, p.Y + inset), math.max(r, p.X + s.X), math.max(b, p.Y + s.Y + inset)
			end
		end
		if r < l then table.insert(out, n .. " has no picture to measure") continue end
		local left, right, top, bottom = l, view.X - r, t, view.Y - b
		local side = left - right
		local wrong = (math.abs(side) > 5 and not (side > 0 and side < 60 and tabs)) or math.abs(top - bottom) > (if view.Y < 480 then 20 else 12) -- (phones: a little lower, below the buttons of Roblox)
		faults += if wrong then 1 else 0
		table.insert(out, ("%s%s left %d right %d top %d bottom %d"):format(if wrong then "FAULT " else "", n, left, right, top, bottom))
	end
	go:Invoke("close")
	return (if faults == 0 then "WINDOWS OK" else "WINDOWS " .. faults .. " FAULTS") .. "\n" .. table.concat(out, "\n")
end

_G.hudHome = function(): string
	player:SetAttribute("BoostUntil", 0)
	player:SetAttribute("Team", 0)
	R.Admin:FireServer("restore")
	task.wait(4)
	return ("coins %s, since %s (must be 0)"):format(tostring(player:GetAttribute("Coins")), tostring(player:GetAttribute("AdminSince")))
end
return "ready"
