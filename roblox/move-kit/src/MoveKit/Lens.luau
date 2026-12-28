-- Lens: camera and air. Pieces only list what they wish ({ t, shake, back, up, side, wide, dark, slow ... }); this sums the wishes for the current moment.
-- It is laid over Roblox's own camera after it has moved and taken off again before the next frame, so nothing ever adds up.
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local Workspace = game:GetService("Workspace")
local Num = require(script.Parent.Num)
local Lens = {}
Lens.on = true -- players must be able to switch this off
local list: { any } = {}
local before: CFrame? = nil
local fov = 0
local air: ColorCorrectionEffect? = nil
local bound = false
local clockWas: number? = nil
export type Wish = { t: number, life: number?, shake: number?, back: number?, up: number?, side: number?, wide: number?, dark: number?, tint: Color3?, at: Vector3?, reach: number?, shot: any? }

local function near(w: any, cam: Vector3): number -- far away one feels less
	if not w.at then
		return 1
	end
	return 1 - Num.part((cam - w.at).Magnitude, (w.reach or 60) * 0.5, (w.reach or 60) * 1.6)
end
-- The sum of all wishes at time `now`; clock per entry. Pure, so that tests and films can ask for any moment.
function Lens.sum(entries: { any }, cam: Vector3): any
	local s: any = { hour = nil, hourk = 0, off = Vector3.zero, roll = 0, pitch = 0, yaw = 0, wide = 0, dark = 0, tint = Color3.new(1, 1, 1), shot = nil, shotk = 0 }
	for _, w in entries do
		local t, L = w.now - w.t, w.life or 0.5
		if t >= -0.35 and t <= math.max(L, 0.5) + 0.8 then
			local n = near(w, cam)
			if w.shake and t >= 0 then
				local k = w.shake * n * math.exp(-t * 5.5)
				local f = t * 34
				s.pitch += k * math.rad(1.5) * math.sin(f)
				s.yaw += k * math.rad(0.9) * math.sin(f * 0.83 + 1)
				s.roll += k * math.rad(1.1) * math.sin(f * 0.71 + 2)
				s.off += Vector3.new(math.sin(f * 0.9), math.sin(f * 1.13 + 1), 0) * 0.32 * k
			end
			local hold = Num.soft(Num.part(t, -0.3, 0.15)) * (1 - Num.soft(Num.part(t, L, L + 0.6)))
			s.off += Vector3.new(math.clamp(w.side or 0, -17, 17), math.min(w.up or 0, 12), math.min(w.back or 0, 14)) * hold * n
			s.wide += (w.wide or 0) * hold * n
			if w.dark then
				local d = Num.soft(Num.part(t, -0.33, 0)) * (1 - Num.part(t, L, L + 0.07))
				s.dark = math.max(s.dark, w.dark * d * n)
			end
			if w.hour and t >= 0 then
				s.hour, s.hourk = w.hour, math.max(s.hourk, Num.soft(Num.part(t, 0, 0.35)) * (1 - Num.soft(Num.part(t, L, L + 0.7))))
			end
			if w.tint and t >= 0 then
				s.tint = s.tint:Lerp(w.tint, 0.5 * n * (1 - Num.part(t, L, L + 0.5)))
			end
			if w.shot then
				local k = Num.soft(Num.part(t, -0.3, 0.05)) * (1 - Num.soft(Num.part(t, L, L + 0.45)))
				if k > s.shotk then
					s.shot, s.shotk = w, k
				end
			end
		end
	end
	return s
end
function Lens.place(cf: CFrame, s: any): CFrame
	local out = cf * CFrame.new(s.off) * CFrame.Angles(s.pitch, s.yaw, s.roll)
	if s.shot then
		local w = s.shot
		local look = CFrame.lookAt(w.shot.from, w.shot.to)
		out = out:Lerp(look * CFrame.Angles(s.pitch, s.yaw, s.roll), s.shotk)
	end
	return out
end
local function first()
	local cam = Workspace.CurrentCamera
	if before and cam then
		cam.CFrame = before
		cam.FieldOfView = fov
		before = nil
	end
end
local function last()
	local cam = Workspace.CurrentCamera
	if not cam then
		return
	end
	local now = Workspace:GetServerTimeNow()
	for i = #list, 1, -1 do
		list[i].now = now - list[i].zero
		if list[i].now > list[i].t + (list[i].life or 0.5) + 1.5 then
			table.remove(list, i)
		end
	end
	if #list == 0 then
		if clockWas then
			Lighting.ClockTime = clockWas
			clockWas = nil
		end
		if air then
			air.Enabled = false
		end
		RunService:UnbindFromRenderStep("MoveKitLensFirst")
		RunService:UnbindFromRenderStep("MoveKitLensLast")
		bound = false
		return
	end
	local s = Lens.sum(list, cam.CFrame.Position)
	before, fov = cam.CFrame, cam.FieldOfView
	if Lens.on then
		cam.CFrame = Lens.place(cam.CFrame, s)
		cam.FieldOfView = math.clamp(fov + s.wide, 40, 100)
	end
	if s.hour and Lens.on then -- the shorter way round the clock
		clockWas = clockWas or Lighting.ClockTime
		local d = (s.hour - (clockWas :: number) + 12) % 24 - 12
		Lighting.ClockTime = ((clockWas :: number) + d * s.hourk) % 24
	elseif clockWas then
		Lighting.ClockTime = clockWas
		clockWas = nil
	end
	local a = air
	if not a then
		a = Instance.new("ColorCorrectionEffect")
		a.Name = "MoveKitAir"
		a.Parent = Lighting
		air = a
	end
	a.Enabled = s.dark > 0.01 or s.tint ~= Color3.new(1, 1, 1)
	a.Brightness, a.Contrast, a.Saturation, a.TintColor = -0.05 * s.dark, 0.22 * s.dark, -0.3 * s.dark, s.tint
end
function Lens.add(wishes: { any }, zero: number)
	for _, w in wishes do
		local c = table.clone(w)
		c.zero, c.now = zero, 0
		table.insert(list, c)
	end
	if not bound and #list > 0 then
		bound = true
		RunService:BindToRenderStep("MoveKitLensFirst", Enum.RenderPriority.Camera.Value - 1, first)
		RunService:BindToRenderStep("MoveKitLensLast", Enum.RenderPriority.Camera.Value + 1, last)
	end
end
return Lens
