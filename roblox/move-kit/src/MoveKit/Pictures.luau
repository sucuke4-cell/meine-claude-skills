-- Pictures: names of our own drawn and calculated pictures. The ids stand in PictureIds.luau (written by tools/build_place.py), more may come with Pictures.use(table).
local ContentProvider = game:GetService("ContentProvider")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")
local Pictures = {}
local ids: { [string]: string } = {}
local told: { [string]: boolean } = {}
function Pictures.use(list: { [string]: string })
	for k, v in list do
		if v ~= "" then
			ids[k] = v
		end
	end
end
-- Until a picture is uploaded, a simpler one that already has an id stands in for it (no flipbook, no bands).
local STAND_IN = {
	flip_smoke_4x4 = "glow_soft", flip_billow_4x4 = "glow_soft", flip_blast_4x4 = "glow_soft", flip_fireball_4x4 = "glow_soft", flip_flame_4x4 = "glow_soft",
	sim_flame_8x8 = "glow_soft", sim_burst_8x8 = "glow_soft", sim_smoke_8x8 = "glow_soft", sim_wisp_8x8 = "energy_noise", sim_starfire_8x8 = "glow_soft", sim_stardust_8x8 = "nebula", sim_ring_8x8 = "ring_thin", sim_galaxy = "vortex", sim_blade = "glow_soft", sim_slash1 = "slash_crescent", sim_slash2 = "slash_crescent", sim_slash3 = "slash_crescent", sim_slash4 = "slash_crescent",
	band_bolt = "spark_streak", band_blade = "glow_soft", band_soft = "glow_soft", band_core = "spark_streak", band_fire = "energy_noise", band_water = "energy_noise", foam_lace = "ring_thin", puddle = "glow_soft", whirl = "ring_thin",
	disc_solid = "glow_soft", ring_wave = "ring_thin", dust_ring = "ring_thin", star_impact = "glint_star4", rays_burst = "ring_runes", nebula = "glow_soft", vortex = "ring_thin", frost_floor = "glow_soft", crack_floor = "", sim_crack = "", sim_gaps = "",
}
-- Fetches all pictures at the start and then keeps drawing each one, tiny and nearly clear, in front of the camera. Fetching alone is not enough (measured in Studio):
-- the graphics card gets a picture only when it is drawn, and until then a beam is a plain plate. Drawing them for the first eight seconds only was not safe either: once,
-- 21 s after joining, a ring on the floor was a square for 0.3 s. Kept alive, three fresh starts and 72 s of waiting showed no plate (cost: 35 tiny beams). Yields about eight seconds, client only. Pictures.keep = false stops the drawing (saves memory outside of fights).
Pictures.keep = true
Pictures.busy = false -- true while the first drawing is still going on: beams stay hidden until then
local host: Part? = nil
function Pictures.warm()
	if host then
		return
	end
	local box = Instance.new("Part")
	host = box
	Pictures.busy = true
	box.Name, box.Anchored, box.CanCollide, box.CanQuery, box.CanTouch, box.CastShadow = "MoveKit_warm", true, false, false, false, false
	box.Transparency, box.Size = 1, Vector3.one * 0.1
	local list: { Instance } = {}
	for _, id in ids do
		local a, b, m = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		local i = #list -- side by side: on one spot they would add up to a white dot
		a.Position = Vector3.new((i % 8) * 0.4 - 1.4, (i // 8) * 0.4 - 0.8, 0)
		b.Position = a.Position + Vector3.new(0.03, 0, 0)
		m.Attachment0, m.Attachment1, m.Texture = a, b, id
		m.Width0, m.Width1, m.Segments, m.FaceCamera, m.Transparency = 0.03, 0.03, 1, true, NumberSequence.new(0.98)
		a.Parent, b.Parent, m.Parent = box, box, box
		table.insert(list, m) -- the beam itself: PreloadAsync fails for some of the bare ids
	end
	RunService:BindToRenderStep("MoveKit_warm", Enum.RenderPriority.Last.Value, function()
		local camera = Workspace.CurrentCamera
		if camera and Pictures.keep then
			box.CFrame = camera.CFrame * CFrame.new(0, 0, -6)
		end
		local where = if Pictures.keep then Workspace else nil
		if box.Parent ~= where then
			box.Parent = where
		end
	end)
	ContentProvider:PreloadAsync(list)
	task.wait(8) -- right after joining everything loads at once, one and a half seconds were not enough
	Pictures.busy = false
end
function Pictures.own(name: string): boolean -- is the real picture there?
	return ids[name] ~= nil
end
function Pictures.get(name: string): string
	local id = ids[name] or ids[STAND_IN[name] or ""]
	if not ids[name] and not told[name] then
		told[name] = true
		print("[MoveKit] picture '" .. name .. "' has no id yet, a simpler one stands in: upload it, then write the id into MoveKit/PictureIds.luau")
	end
	return id or ""
end
return Pictures
