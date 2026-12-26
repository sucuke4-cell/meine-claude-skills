--!strict
-- SceneKit / Check: finds camera and rhythm mistakes by calculating the whole scene, before anybody has to watch it.
-- Check.run(scene) returns a list of { level = "error" | "warn", at = seconds, text = ... }.
local Ease = require(script.Parent.Ease)
type Shot = { from: number, to: number, view: (u: number, t: number) -> (CFrame, number?), subject: ((t: number) -> Vector3)?, flows: boolean?, name: string? }
local Check = {}
export type Issue = { level: string, at: number, text: string }

local FPS = 60
local function degrees(a: Vector3, b: Vector3): number return math.deg(math.acos(math.clamp(a:Dot(b), -1, 1))) end

function Check.run(scene: any): { Issue }
	local spec, out = scene.spec, {} :: { Issue }
	local function add(level: string, at: number, text: string) table.insert(out, { level = level, at = at, text = text }) end
	local shots: { Shot } = spec.shots
	if #shots == 0 then add("error", 0, "no shots"); return out end
	if shots[1].from > 0 then add("error", 0, "the first shot starts late") end
	if shots[#shots].to < spec.length - 1e-3 then add("error", shots[#shots].to, "no camera until the end") end
	for i, s in shots do
		local name = s.name or `shot {i}`
		if s.to <= s.from then add("error", s.from, `{name}: ends before it starts`); continue end
		if s.to - s.from < 0.45 then add("warn", s.from, `{name}: only {string.format("%.2f", s.to - s.from)} s, hard to read`) end
		-- inside the shot: jumps and jerks
		local n = math.max(2, math.floor((s.to - s.from) * FPS))
		local pos, dir, speed, turn, worst, worstAt = nil :: Vector3?, nil :: Vector3?, nil :: number?, nil :: number?, 0, 0
		for k = 0, n - 1 do
			local t = s.from + (s.to - s.from) * k / n
			local cf, fov = s.view(Ease.span(t, s.from, s.to), t)
			local p, d = cf.Position, cf.LookVector
			if p.X ~= p.X or d.X ~= d.X then add("error", t, `{name}: the camera is broken (not a number)`); break end
			if fov and (fov < 15 or fov > 110) then add("warn", t, `{name}: field of view {math.floor(fov)} is extreme`); fov = nil end
			if s.subject then
				local to = s.subject(t) - p
				if to.Magnitude < 1.5 then add("error", t, `{name}: the camera is inside the subject`); break end
				local off = degrees(to.Unit, d)
				if off > (fov or 60) * 0.5 and k % 15 == 0 then add("warn", t, `{name}: the subject is out of the picture ({math.floor(off)} degrees off)`) end
			end
			if pos and dir then
				local v, w = (p - pos).Magnitude * FPS, degrees(d, dir) * FPS
				if speed and turn then
					local jerk = math.max(math.abs(v - speed) / 25, math.abs(w - turn) / 60) -- change from one frame to the next
					if jerk > worst then worst, worstAt = jerk, t end
				end
				speed, turn = v, w
			end
			pos, dir = p, d
		end
		if worst > 1 then add("error", worstAt, `{name}: the camera jerks (x{string.format("%.1f", worst)} of the limit)`) end
		-- the cut to the next shot
		local b = shots[i + 1]
		if b then
			if b.from < s.to - 1e-3 then add("error", b.from, `{name}: overlaps the next shot`) end
			if b.from > s.to + 1e-3 then add("error", s.to, `{name}: gap before the next shot`) end
			local e = s.to - 1 / FPS
			local ca, cb = s.view(Ease.span(e, s.from, s.to), e), b.view(0, b.from)
			if s.flows then
				if (ca.Position - cb.Position).Magnitude > 3 or degrees(ca.LookVector, cb.LookVector) > 6 then add("error", b.from, `{name}: is meant to flow into the next shot, but jumps`) end
			elseif s.subject and b.subject and (s.subject(e) - b.subject(b.from)).Magnitude < 3 then
				local va, vb = ca.Position - s.subject(e), cb.Position - b.subject(b.from)
				local size = math.max(va.Magnitude, vb.Magnitude) / math.max(math.min(va.Magnitude, vb.Magnitude), 0.01)
				if degrees(va.Unit, vb.Unit) < 25 and size < 1.6 then add("warn", b.from, `{name}: the next picture is almost the same, the cut looks like a mistake`) end
			end
		end
	end
	-- flashing light: more than three strong flashes in one second is dangerous for some people
	local f: { number } = {}
	for _, k in spec.flashes or {} do if k.power >= 0.25 then table.insert(f, k.at) end end
	table.sort(f, function(a: number, b: number) return a < b end)
	for i = 4, #f do if f[i] - f[i - 3] < 1 then add("error", f[i - 3], "more than 3 flashes in one second") end end
	local looks = spec.looks or {}
	for i = 2, #looks do if looks[i].at < looks[i - 1].at + looks[i - 1].fade then add("error", looks[i].at, "a new light mood starts before the last one has arrived: the light jumps") end end
	-- the same hitting sound or burst twice at once
	for i = 2, #scene.cues do
		local a, b = scene.cues[i - 1], scene.cues[i]
		if a.run == b.run and b.at - a.at < 0.03 then add("warn", b.at, "the same cue twice at the same moment") end
	end
	for _, l in spec.layers or {} do
		if l.to <= l.from or l.from > spec.length then add("error", l.from, `layer "{l.name}" is never seen`) end
		if not l.hide then add("warn", l.from, `layer "{l.name}" has no hide(): its last picture stays`) end
	end
	table.sort(out, function(a: Issue, b: Issue) return a.at < b.at end)
	return out
end
function Check.print(scene: any): boolean
	local bad = 0
	for _, i in Check.run(scene) do
		if i.level == "error" then bad += 1 end
		print(string.format("[%s] %5.2f s  %s", string.upper(i.level), i.at, i.text))
	end
	print(if bad == 0 then `{scene.spec.name}: no errors` else `{scene.spec.name}: {bad} error(s)`)
	return bad == 0
end

return Check
