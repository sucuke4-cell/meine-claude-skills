--!strict
-- SceneKit / Tracks: an animation as a function of the scene clock. Works with every rig that has an Animator (R6, R15, own creatures).
-- The track stands still (speed 0) and the scene sets its time, so body, camera and effects can never drift apart.
local Tracks = {}
Tracks.__index = Tracks
export type Part = { from: number, to: number, animation: Animation, start: number?, speed: number?, loop: boolean?, fade: number? }

function Tracks.new(animator: Animator, parts: { Part })
	local list = {}
	for _, p in parts do
		local track = animator:LoadAnimation(p.animation)
		track.Priority = Enum.AnimationPriority.Action4
		table.insert(list, { part = p, track = track, on = false })
	end
	return setmetatable({ list = list }, Tracks)
end
function Tracks.update(self: any, t: number)
	for _, e in self.list do
		local p, track = e.part, e.track
		local fade = p.fade or 0.15
		if t >= p.from and t < p.to + fade then
			if not e.on then e.on = true; track:Play(0, 0.001, 0) end
			local x = (p.start or 0) + (t - p.from) * (p.speed or 1)
			local len = track.Length
			if len > 0 then x = if p.loop then x % len else math.clamp(x, 0, len - 0.001) end -- the very last frame would end the track
			track.TimePosition = x
			-- previous part fades out while the next one fades in
			local w = math.min((t - p.from) / fade, (p.to + fade - t) / fade, 1)
			track:AdjustWeight(math.max(w, 0.001), 0)
		elseif e.on then
			e.on = false
			track:Stop(0)
		end
	end
end
function Tracks.hide(self: any) for _, e in self.list do if e.on then e.on = false; e.track:Stop(0) end end end
function Tracks.destroy(self: any) self:hide(); for _, e in self.list do e.track:Destroy() end; table.clear(self.list) end

return Tracks
