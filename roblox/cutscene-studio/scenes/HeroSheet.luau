-- HeroSheet: shows a figure from all sides, near, in three colours and in action. For looking at a new character before it plays in a film.
local V3, R = Vector3.new, math.rad
local AT = V3(0, 0, -4)
local function who(look: any, x: number, z: number, face: number): any
	return { look = look, plan = { stand = { AT + V3(x, 0, z), face } } }
end
local scene = {
	name = "HeroSheet", length = 12, set = "Square", skipAfter = 1,
	cast = { hero = who({ from = "storm", tail = 8, brolly = false }, 0, 0, 0), two = who({ from = "rainy", tail = 6, brolly = false }, 4.2, 30, 0), three = who({ from = "night", tail = 6, brolly = false }, -4.2, 30, 0), one = who({ from = "storm", tail = 6, brolly = false }, 0, 30, 0) },
}
scene.cast.hero.moods = { { 0, "calm" }, { 3.4, "focus" }, { 4.4, "shout" }, { 5.4, "shock" }, { 6.4, "smile" }, { 7.4, "shut" }, { 8, "effort" }, { 11, "calm" } }
scene.cast.hero.acts = { { at = 8, take = "leap", into = 0.1, out = 0.1, last = 1.4, pace = 1 }, { at = 9.5, take = "land", into = 0.1, out = 0.2, last = 1.4, pace = 1 } }
local function round(deg: number, far: number, up: number, look: number, fov: number): any
	local a = R(deg)
	local p = AT + V3(math.sin(a) * far, up, -math.cos(a) * far)
	return { { 0, p, AT + V3(0, look, 0), fov }, { 1, p, AT + V3(0, look, 0), fov } }
end
scene.beats = { { name = "light", from = 0, to = 12, draw = function(p, k, d, s) -- a soft photo lamp that goes with the camera
	local a = if s < 0.5 then 0 elseif s < 1 then -38 elseif s < 1.5 then -90 elseif s < 2 then 150 elseif s < 3 then -26 elseif s < 8 then 12 else -50
	if s < 11 then p.e:lamp(AT + V3(math.sin(R(a - 24)) * 7.5, 6.5, -math.cos(R(a - 24)) * 7.5), Color3.fromRGB(255, 236, 214), 0.85, 22) else p.e:lamp(AT + V3(-3, 5, 21), Color3.fromRGB(255, 236, 214), 0.95, 26) end
end } }
scene.shots = {
	{ at = 0, name = "front", keys = round(0, 10.5, 3.2, 2.75, 36) }, { at = 0.5, name = "three quarters", keys = round(-38, 10.5, 3.4, 2.75, 36) }, { at = 1, name = "side", keys = round(-90, 10.5, 3.2, 2.75, 36) },
	{ at = 1.5, name = "back", keys = round(150, 10.5, 3.6, 2.75, 36) }, { at = 2, name = "head", keys = round(-26, 5.2, 4.7, 4.5, 30) }, { at = 3, name = "face", keys = round(12, 4.3, 4.6, 4.5, 30) },
	{ at = 8, name = "action", keys = round(-50, 11, 2.2, 2.8, 44) }, { at = 11, name = "three looks", keys = { { 0, AT + V3(-3, 3.4, 16), AT + V3(0, 2.7, 30), 44 }, { 1, AT + V3(-3, 3.4, 16), AT + V3(0, 2.7, 30), 44 } } },
}
return scene
