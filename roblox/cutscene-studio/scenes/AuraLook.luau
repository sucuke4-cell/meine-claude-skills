-- AuraLook: look at the real energy (MoveKit/Aura) on the block hero: standing fire, the burst, hovering with a galaxy, the burning umbrella.
local V3, CF, A, R, C = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local SPOT = V3(0, 0, -4)
local BURST, UP, SWING, END = 1.6, 4, 6.6, 9
local function soft(u: number): number u = math.clamp(u, 0, 1); return u * u * (3 - 2 * u) end
local function high(t: number): number return if t < BURST or t > SWING - 0.4 then 0 else 4.2 * soft((t - BURST) / 0.9) end
local VIEW = { { 0, -20 }, { BURST - 0.1, 14 }, { UP, -30 }, { 5.4, 8 }, { SWING - 0.4, 38 } }
local function view(t: number): Vector3 local a = 0; for _, k in VIEW do if t >= k[1] then a = R(k[2]) end end; return V3(math.sin(a), 0, -math.cos(a)) end
local function shot(at: number, name: string, far: number, up: number, look: number, fov: number, roll: number?): any
	local p, l = SPOT + view(at) * far + V3(0, up, 0), SPOT + V3(0, look, 0)
	return { at = at, name = name, keys = { { 0, p, l, fov, roll or 0 }, { 1, SPOT + view(at) * (far * 0.94) + V3(0, up, 0), l, fov, 0 } } }
end
local scene = { name = "AuraLook", length = END, set = "Square", skipAfter = 1, slow = { { at = BURST + 0.2, speed = 0.12, last = 0.6, back = 0.4 }, { at = SWING + 0.77, speed = 0.06, last = 0.7, back = 0.35 } }, cast = { hero = { look = { from = "storm", tail = 9, brolly = false }, plan = { stand = { SPOT, 0 } } } } }
local hero = scene.cast.hero
hero.moods = { { 0, "effort" }, { BURST, "shout" }, { UP, "focus" }, { SWING, "shout" } }
hero.move = function(t) local h = high(t); return if h > 1e-3 then CF(0, h, 0) else nil end
hero.acts = { { at = 0, take = "gather", into = 0.05, out = 0.05, last = BURST + 0.05, pace = 1 }, { at = BURST - 0.02, take = "burst", into = 0.05, out = 0.02, last = SWING - 0.36 - BURST, pace = 0.95 }, { at = SWING - 0.4, into = 0.02, out = 0.3, keys = { { 0, lean = 4, turn = -20 }, { 0.5, lean = 2, turn = -34, y = -0.28, nod = 2, rf = { 0.3, 0, 0.75, 14 }, lf = { -0.3, 0, -0.6, 6 } }, { 1.0, lean = 0, turn = -40, y = -0.34 }, { 1.12, lean = 20, turn = 30, y = -0.55, nod = -4 }, { 1.7, lean = 18, turn = 34, y = -0.5, nod = -2 }, { 2.6, lean = 10, turn = 20 } } } }
local AIM = { { 0, V3(0.3, 0.9, -0.2), V3(1.5, 3.9, -0.9) }, { 0.5, V3(0.8, 0.7, 0.3), V3(1.95, 4.7, -0.3) }, { 0.98, V3(0.75, 0.7, 0.45), V3(2.0, 4.9, 0.0) }, { 1.06, V3(0.5, 0.6, -0.9), V3(1.3, 4.6, -1.5) }, { 1.13, V3(0, -0.35, -1), V3(0.4, 3.0, -1.9) }, { 1.24, V3(-0.95, -0.25, -0.35), V3(-0.7, 2.6, -1.5) }, { 2.6, V3(-0.9, -0.15, -0.5), V3(-0.6, 2.7, -1.5) } }
local function aim(t: number): (Vector3, Vector3)
	local k = t - SWING + 0.4
	for i = 2, #AIM do if k < AIM[i][1] then local a, b = AIM[i - 1], AIM[i]; local u = math.clamp((k - a[1]) / (b[1] - a[1]), 0, 1); if i ~= 5 and i ~= 6 then u = soft(u) end; return a[2]:Lerp(b[2], u).Unit, a[3]:Lerp(b[3], u) end end
	return AIM[#AIM][2].Unit, AIM[#AIM][3]
end
hero.reach = function(t, d, base)
	if t < SWING - 0.45 then return {} end
	local _, at = aim(t)
	local q = base * at
	return { r = { q, base:VectorToWorldSpace(V3(0.9, -0.5, 0.3)), soft((t - SWING + 0.45) / 0.3) }, l = { base * V3(-1.9, 2.5, -1.0):Lerp(V3(-1.7, 2.9, 1.0), soft((t - SWING - 0.6) / 0.15)), base:VectorToWorldSpace(V3(-0.9, -0.4, 0.4)), 0.9 * soft((t - SWING + 0.3) / 0.3) } }
end
local LONG = 3.35
local function weapon(d: any): CFrame -- the closed umbrella lies in the right hand
	local h, b = d:hand("hero", "r"), d.cast.hero.base
	local y = b:VectorToWorldSpace((aim(d.t)))
	local x = b.XVector - y * b.XVector:Dot(y)
	if x.Magnitude < 0.05 then x = b.ZVector end
	return CFrame.fromMatrix(h.Position + y * LONG, x.Unit, y, x.Unit:Cross(y))
end
scene.beats = {
	{ name = "fire", from = 0, to = END, seed = 4, draw = function(p, k, d, s)
		local a = d.cast.hero
		local w = if s < BURST then 0.35 + 0.65 * soft(s / BURST) else 1
		local v = view(s)
		d.kit.Aura.body(p, a.model, w, v, { drag = if s > SWING then V3(0, 9, 5) else V3(0, 8, 0) })
		local burn = if s < BURST then 0.5 * soft((s - 0.6) / 0.6) else 1
		d.kit.Doll.power(a.model, burn, d.kit.Aura.color.blue); d.kit.Aura.eyes(p, a.model:FindFirstChild("Head"), burn, v)
		d.kit.Aura.crackle(p, d:at("hero", "UpperTorso"), 3.0, w, v)
		d.kit.Doll.wind(a.model, V3(20 * math.sin(s * 5), 70 + 20 * math.sin(s * 9), 40))
	end },
	{ name = "burst", from = BURST, to = BURST + 2.2, seed = 9, draw = function(p, k, d)
		d.kit.Aura.burst(p, 0, SPOT + V3(0, 3.4, 0), 15, view(BURST))
		local spot = d:floor(SPOT)
		p:cracks(0, spot, 13, C(120, 150, 255), 2.2); p:stones("st", 0, spot, 16, 16, 11, 0.8, d.kit.Stuff.get("stone")); p:slabs(0, spot, 4.6, 11, 1.8, 26)
	end },
	{ name = "galaxy", from = UP - 1.2, to = SWING - 0.3, draw = function(p, k, d, s)
		local v = view(s)
		local c = d:at("hero", "UpperTorso") + V3(0, 3.4, 0) - v * 7
		d.kit.Aura.galaxy(p, CFrame.lookAt(c, c + v) * A(R(90), 0, 0) * A(R(-22), 0, R(16)), 23, -k * 0.4, soft(k / 1) * (1 - soft((s - SWING + 0.5) / 0.1)))
	end },
	{ name = "blade", from = SWING - 0.4, to = END, draw = function(p, k, d, s)
		local f = weapon(d)
		d.easel:shape("d_brolly", f * CF(0, -1.75, 0) * A(math.pi, 0, 0), 1.18, C(196, 52, 54), Enum.Material.Fabric)
		d.kit.Aura.blade(p, f * V3(0, -2.5, 0), f * V3(0, 2.6, 0), soft(k / 0.4), view(s))
		local b = d.cast.hero.base
		d.kit.Aura.slash(p, 1.0, b * V3(0.6, 4.2, -0.3), b:VectorToWorldSpace(AIM[3][2]), b:VectorToWorldSpace(V3(0.15, 0.3, -1)), f.YVector, 15.5)
	end },
}
scene.kicks = { { at = BURST + 0.02, power = 1.1, half = 0.3 }, { at = SWING + 0.66, power = 0.7, half = 0.2 } }
local mid, HIT = SPOT + V3(0, 3.4, 0), SWING + 0.62
scene.sounds = {
	{ 0.05, "charge", mid, 1, 0.8 }, { 0.05, "rumble_loop", SPOT, 1, 0.8, 1.5 }, { 0.1, "fire_loop", mid, 0.6, 0.7, 8.8 }, { 0.6, "whirl_loop", mid, 0.7, 1, 1 }, { 0.75, "light_hit", mid, 0.4, 1.2 }, { 1.15, "light_hit", mid, 0.5, 1.4 },
	{ BURST, "star_burst", mid, 1.7, 0.62 }, { BURST, "quake", SPOT, 1.5, 0.75 }, { BURST + 0.01, "wave", SPOT, 1.4, 0.8 }, { BURST + 0.05, "stone_break", SPOT, 1, 0.8 }, { BURST + 0.7, "stone_hit", SPOT, 0.5, 1.1 }, { BURST + 0.95, "stone_hit", SPOT, 0.4, 1.3 },
	{ UP - 1.1, "light_start", mid, 0.6, 0.7 }, { UP - 0.3, "harp3", mid, 0.6, 0.8 }, { UP + 0.35, "harp5", mid, 0.6, 0.9 }, { UP + 0.9, "light_hit", mid, 0.35, 1.1 }, { UP + 1.5, "light_start", mid, 0.6, 1.1 },
	{ SWING - 0.4, "metal_start", mid, 0.8, 1 }, { SWING - 0.35, "charge", mid, 0.7, 1.3 }, { HIT, "slash_big", mid, 1.7, 0.9 }, { HIT + 0.01, "star_burst", mid, 1, 1 }, { HIT + 0.08, "storm_hit", mid, 0.7, 0.8 },
}
scene.shots = { shot(0, "gather", 11, 1.6, 3.2, 46, -3), shot(BURST - 0.1, "burst", 21, 2.2, 5.2, 52), shot(UP, "hover", 17, 5.0, 8.9, 52), shot(5.4, "near", 8.2, 8.0, 8.6, 40), shot(SWING - 0.4, "swing", 17, 2.2, 5.0, 52) }
return scene
