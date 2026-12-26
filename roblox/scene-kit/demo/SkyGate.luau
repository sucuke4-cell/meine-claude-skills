--!strict
-- Example scene (own idea, free to use): old stones wake up, fly into a ring and open a gate of light. 11 s, no uploads needed.
-- local scene = SkyGate.new(SceneKit, origin); scene:play()     origin: floor in the middle of the gate, -Z looks at the hero
local SkyGate = {}
local V, CF, A = Vector3.new, CFrame.new, CFrame.Angles

function SkyGate.new(kit: any, origin: CFrame, onEnd: ((string) -> ())?, sound: ((name: string, volume: number) -> ())?)
	local E, Scene = kit.Ease, kit.Scene
	-- every moment has a name; nothing below uses a bare second
	local wake, lift, close, open, calm, finish = 1.6, 2.6, 6.2, 7.0, 8.6, 11.0
	local STONES, RADIUS = 18, 9
	local middle = V(0, RADIUS + 1.5, 0)
	local hero = V(0, 3, -22) -- where the player stands, looking at the gate
	local pool = kit.Pool.new(workspace, "SkyGate")
	local function block(size: Vector3, color: Color3, material: Enum.Material): Part
		local p = Instance.new("Part"); p.Size, p.Color, p.Material = size, color, material; return p
	end
	local stoneT, runeT = block(V(3.1, 2.2, 2.6), Color3.fromRGB(116, 122, 138), Enum.Material.Slate), block(V(1.5, 0.35, 0.2), Color3.fromRGB(20, 34, 44), Enum.Material.Neon)
	local discT, moteT = block(V(1, 1, 0.15), Color3.new(), Enum.Material.Neon), block(V(0.22, 0.22, 0.22), Color3.fromRGB(255, 220, 150), Enum.Material.Neon)
	local stones, runes, discs, motes = pool:fill(stoneT, STONES), pool:fill(runeT, STONES), pool:fill(discT, 14), pool:fill(moteT, 46)
	for _, t in { stoneT, runeT, discT, moteT } do t:Destroy() end
	local cold, warm, white = Color3.fromRGB(20, 34, 44), Color3.fromRGB(255, 190, 96), Color3.fromRGB(255, 246, 224)

	-- when stone i locks into the ring: from both sides up to the keystone, faster and faster
	local function lockTime(i: number): number
		local order = if i % 2 == 0 then i / 2 else (i - 1) / 2 -- 0 at the bottom .. top
		return lift + 1.1 + (close - lift - 1.1) * E.out(order / (STONES / 2 - 0.5), 1.35)
	end
	local function stoneAt(i: number, t: number): CFrame
		local side = if i % 2 == 0 then 1 else -1
		local order = if i % 2 == 0 then i / 2 else (i - 1) / 2
		local angle = -math.pi / 2 + side * (order + 0.5) * 2 * math.pi / STONES
		local home = CF(middle) * A(0, 0, angle) * CF(RADIUS, 0, 0) * A(0, 0, math.pi / 2)
		-- resting place: half sunk in the grass, every one turned differently
		local ground = V(side * (6.5 + 3.7 * (order % 3) + E.hash(i, 1)), 0.5 + 0.3 * E.hash(i, 2), 4 - 3.9 * math.floor(order / 3) + E.hash(i, 3))
		local rest = CF(ground) * A(0.5 * E.hash(i, 5), 6 * E.hash(i, 6), 0.5 * E.hash(i, 7))
		local lock = lockTime(i); local start = lift + 0.45 * E.hash(i, 8)
		if t < start then -- trembling grows before it lets go
			local shake = 0.05 * E.ramp(t, wake, start)
			return rest * CF(shake * E.wave(t * 17, i), shake * math.abs(E.wave(t * 19, i + 40)), 0)
		end
		local u = E.span(t, start, lock)
		local hang = CF(ground + V(0, 5 + 2.6 * order, 0)) * A(2 * E.hash(i, 11) * u, 6 * E.hash(i, 6) + 2 * u, 0) -- each one gets its own place in the air
		local flying = rest:Lerp(hang, E.soft(u * 2.1)):Lerp(home * CF(0, 0, -5.5), E.soft(E.span(u, 0.42, 0.84))):Lerp(home, E.into(E.span(u, 0.8, 1), 2)) -- up, in front of its place, in
		local e = t - lock
		return if e < 0 then flying else home * CF(0, 0.28 * math.sin(math.min(e / 0.16, 1) * math.pi) * E.decay(t, lock, 0.08), 0) -- hits, gives a little, sits
	end
	local function stonesUpdate(t: number)
		for i = 1, STONES do
			local cf = stoneAt(i - 1, t)
			pool:move(stones[i], origin * cf)
			pool:move(runes[i], origin * cf * CF(0, 0, -1.35))
			local lock = lockTime(i - 1)
			local glow = 0.55 * E.ramp(t, wake + 0.6 * E.hash(i, 20), lift) * (0.7 + 0.3 * E.wave(t * 3, i)) + E.decay(t, lock, 0.18) + 0.45 * E.ramp(t, lock, lock + 0.4)
			pool:tint(runes[i], cold:Lerp(warm, math.min(glow, 1)):Lerp(white, 0.7 * E.decay(t, lock, 0.12)))
		end
	end
	-- the light in the gate: thin slices that open one after the other, brightest in the middle
	local function gateUpdate(t: number)
		for i, d in discs do
			local u = E.over(E.span(t, open + 0.03 * i, open + 0.03 * i + 0.55), 1.1)
			if u <= 0.01 then pool:move(d, nil); continue end
			local size = 2 * (RADIUS - 1.35) * (1 - (i - 1) / 15) * u * (1 + 0.012 * E.wave(t * 2.2, i))
			d.Size = V(size * 0.72, size * 0.72, 0.12)
			pool:move(d, origin * CF(middle + V(0, 0, 0.9 - 0.13 * i)) * A(0, 0, i * 0.42 + t * 0.25 * (if i % 2 == 0 then 1 else -1)))
			pool:tint(d, Color3.fromRGB(86, 58, 40):Lerp(warm, i / 9):Lerp(white, math.max(0, i / 14 - 0.45) * 1.6 + 0.6 * E.decay(t, open, 0.2)))
		end
	end
	local function motesUpdate(t: number)
		for i, m in motes do
			local life = 1.6 + 1.6 * E.hash(i, 30); local c = t / life + E.hash(i, 31); local u, round = c % 1, math.floor(c)
			local born = t - u * life
			if born < wake then pool:move(m, nil); continue end
			local id = i + round * 61; local a = 6.28 * E.hash(id, 32)
			local from = if born > open then middle + V(math.cos(a), math.sin(a), 0) * 7 * E.hash(id, 33) else V(16 * (E.hash(id, 34) - 0.5) * 2, 0.2, -8 * E.hash(id, 35))
			local drift = if born > open then V(math.cos(a) * 3 * u, 1.5 * u, -15 * E.out(u, 1.6)) else V(E.wave(t * 0.6, i), 7 * u, 0)
			local s = 0.24 * math.sin(math.pi * math.min(u * 1.02, 1)); m.Size = V(s, s, s)
			pool:move(m, origin * CF(from + drift) * A(t + i, t * 1.3, 0))
		end
	end

	local function shot(p: Vector3, at: Vector3, roll: number?): CFrame return origin * CFrame.lookAt(p, at) * A(0, 0, math.rad(roll or 0)) end
	local gate = function() return origin * middle end
	-- sound: hand in your own player function. The locks get louder up to the keystone.
	local function say(at: number, name: string, volume: number) return { at = at, run = function() if sound then sound(name, volume) end end } end
	local cues = { say(wake, "stone_tremble", 0.5), say(open, "gate_open", 1) }
	for i = 0, STONES - 1, 2 do table.insert(cues, say(lockTime(i), "stone_lock", 0.4 + 0.5 * i / STONES)) end
	local spec = {
		name = "SkyGate", length = finish, bars = 2.2, onEnd = onEnd,
		shots = {
			{ name = "behind the hero", from = 0, to = lift, subject = function() return origin * hero end,
				view = function(u) return shot(V(5.5, 1.7, -36):Lerp(V(4.6, 3.6, -32.5), E.soft(u)), V(-1.5, 4.2, -8)), 52 end },
			{ name = "stones let go", from = lift, to = 4.3, view = function(u) return shot(V(-15.5, 1.2, -11):Lerp(V(-13, 2.2, -12.5), E.soft(u)), V(-5, 2.5, 0):Lerp(V(-3, 8.5, 0), E.soft(u)), 3), 62 end },
			{ name = "ring closes", from = 4.3, to = open - 0.1, subject = gate, view = function(u: number)
				local a = -1.35 + 0.7 * E.soft(u) :: number; return shot(middle + V(27 * math.sin(a), -7 + 3 * u, -27 * math.cos(a)), middle + V(0, -1, 0), -2), 56 end },
			{ name = "gate opens", from = open - 0.1, to = finish, subject = gate, view = function(u: number, t: number)
				local k = E.soft(E.span(t, calm, finish)) :: number; return shot(V(2.4, 4.2, -30):Lerp(V(0, 6.5, -36), k), V(0, 9, 0):Lerp(V(0, 5.5, -10), k)), 64 - 4 * k end },
		},
		layers = {
			{ name = "stones", from = 0, to = finish + 1, update = stonesUpdate, hide = function() end },
			{ name = "gate", from = open, to = finish + 1, update = gateUpdate, hide = function() end },
			{ name = "motes", from = wake, to = finish + 1, update = motesUpdate, hide = function() end },
			{ name = "send moves", from = 0, to = finish + 1, update = function() pool:flush() end, hide = function() end, destroy = function() pool:destroy() end }, -- last
		},
		cues = cues,
		looks = {
			{ at = 0, fade = 1.4, look = { Lighting = { ClockTime = 18.3, Brightness = 1.2, ExposureCompensation = -0.2 }, Color = { Contrast = 0.12, Saturation = -0.1 }, Bloom = { Intensity = 0.5, Size = 26, Threshold = 1.3 } } },
			{ at = open - 0.05, fade = 0.5, look = { Lighting = { ClockTime = 18.0, Brightness = 1.7, ExposureCompensation = 0.12 }, Color = { Contrast = 0.1, Saturation = 0.08, TintColor = Color3.fromRGB(255, 244, 226) }, Bloom = { Intensity = 0.8, Size = 34, Threshold = 1.15 } } },
		},
		kicks = { { at = lockTime(STONES - 1), power = 0.5, half = 0.12 }, { at = open, power = 0.75, half = 0.2 } },
		rumbles = { { from = wake, to = lift + 0.8, power = 0.24, fadeIn = 0.8, fadeOut = 0.6 } },
		flashes = { { at = open, len = 0.4, power = 0.5, color = white } },
	}
	return Scene.new(spec)
end

return SkyGate
