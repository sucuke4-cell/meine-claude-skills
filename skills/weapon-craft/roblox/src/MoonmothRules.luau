--!strict
-- What a player may do with the sword, decided only on the server. Plain numbers, no parts: easy to test and to change.
local Rules = {
	COOLDOWN = .55, -- seconds between two cuts
	CHARGE = .9, -- so long the charge must last before a cut throws the wave (a little less than on screen, because of the ping)
	SLASH = { damage = 25, reach = 7, wide = 8 },
	WAVE = { damage = 40, studs = 42, seconds = 1.5, wide = 7 },
	HURT_PLAYERS = false, -- true = also against other players
}
export type State = { last: number, since: number? }
function Rules.new(): State return { last = -math.huge, since = nil } end
-- action: "charge", "cancel", "slash". Returns "charge", "cancel", "slash", "wave" or nil (= ignore, somebody cheats or clicks too fast)
function Rules.ask(s: State, now: number, action: any): string?
	if action == "charge" then
		if s.since or now - s.last < Rules.COOLDOWN then return nil end
		s.since = now
		return "charge"
	elseif action == "cancel" then
		if not s.since then return nil end
		s.since = nil
		return "cancel"
	elseif action == "slash" then
		if now - s.last < Rules.COOLDOWN then return nil end
		local full = s.since ~= nil and now - (s.since :: number) >= Rules.CHARGE
		s.last, s.since = now, nil
		return if full then "wave" else "slash"
	end
	return nil
end
-- the player may only say where they look: a real direction, nearly level, and nothing broken
function Rules.direction(d: any, body: Vector3): Vector3
	if typeof(d) ~= "Vector3" or d.Magnitude ~= d.Magnitude or d.Magnitude < .5 or d.Magnitude > 2 then return body end
	local u = d.Unit
	return Vector3.new(u.X, math.clamp(u.Y, -.5, .5), u.Z).Unit
end
return Rules
