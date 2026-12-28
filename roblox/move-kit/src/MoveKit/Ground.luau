-- Ground: where is the floor, what is it made of, how far does it go. Never a person, never our own parts.
local Workspace = game:GetService("Workspace")
local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")
local Ground = {}
Ground.TAG = "MoveTarget" -- give this tag to every monster and dummy that moves may hit
local rays = RaycastParams.new()
rays.FilterType = Enum.RaycastFilterType.Exclude
rays.IgnoreWater = true
local listed = -10
local function refresh()
	if os.clock() - listed < 0.5 then
		return
	end
	listed = os.clock()
	local out: { Instance } = CollectionService:GetTagged(Ground.TAG)
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(out, p.Character)
		end
	end
	local own = Workspace:FindFirstChild("MoveKit_Live")
	if own then
		table.insert(out, own)
	end
	rays.FilterDescendantsInstances = out
end
export type Spot = { p: Vector3, n: Vector3, color: Color3, mat: Enum.Material, hit: boolean }
-- The floor under p. Looks from 6 studs above it down to 60 below, so a move that starts in the air finds the ground too.
function Ground.under(p: Vector3, above: number?): Spot
	refresh()
	local r = Workspace:Raycast(p + Vector3.new(0, above or 6, 0), Vector3.new(0, -66, 0), rays)
	if r then
		local part = r.Instance
		local color = if part and part:IsA("Terrain") then (part :: Terrain):GetMaterialColor(r.Material) elseif part then (part :: BasePart).Color else Color3.new(0.5, 0.48, 0.45)
		return { p = r.Position, n = r.Normal, color = color, mat = r.Material, hit = true }
	end
	return { p = p, n = Vector3.yAxis, color = Color3.new(0.5, 0.48, 0.45), mat = Enum.Material.Slate, hit = false }
end
-- How far one gets from p along dir at knee height before a wall stands there.
function Ground.free(p: Vector3, dir: Vector3, far: number): number
	refresh()
	local r = Workspace:Raycast(p + Vector3.new(0, 2.2, 0), dir * far, rays)
	return if r then (r.Position - p - Vector3.new(0, 2.2, 0)).Magnitude else far
end
-- The floor's size round a spot: distance in n directions until a wall, a hole or a step higher than 3 studs.
function Ground.around(p: Vector3, far: number, n: number?): { number }
	local out, m = {}, n or 24
	for i = 1, m do
		local a = (i - 1) / m * 2 * math.pi
		local d = Vector3.new(math.cos(a), 0, math.sin(a))
		local reach, y = Ground.free(p, d, far), p.Y
		local s = 3
		while s < reach do
			local g = Ground.under(p + d * s + Vector3.new(0, y - p.Y, 0), 4)
			if not g.hit or math.abs(g.p.Y - y) > 3 then
				reach = s
				break
			end
			y = g.p.Y
			s += 3
		end
		out[i] = reach
	end
	return out
end
-- A flat frame on the floor: up = the floor's own direction, -Z = where `along` points.
function Ground.frame(g: Spot, along: Vector3, lift: number?): CFrame
	local up = g.n
	local back = -(along - up * along:Dot(up))
	back = if back.Magnitude > 1e-3 then back.Unit else Vector3.zAxis
	return CFrame.fromMatrix(g.p + up * (lift or 0.06), up:Cross(back), up, back)
end
return Ground
