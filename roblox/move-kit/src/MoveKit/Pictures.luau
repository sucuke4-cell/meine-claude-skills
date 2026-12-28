-- Pictures: names of our own drawn and calculated pictures. The ids stand in PictureIds.luau (written by tools/build_place.py), more may come with Pictures.use(table).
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
	sim_flame_8x8 = "glow_soft", sim_burst_8x8 = "glow_soft", sim_smoke_8x8 = "glow_soft", sim_wisp_8x8 = "energy_noise", sim_ring_8x8 = "ring_thin", sim_galaxy = "vortex", sim_blade = "glow_soft", sim_slash1 = "slash_crescent", sim_slash2 = "slash_crescent", sim_slash3 = "slash_crescent", sim_slash4 = "slash_crescent",
	band_soft = "glow_soft", band_core = "spark_streak", band_fire = "energy_noise", band_water = "energy_noise", foam_lace = "ring_thin", puddle = "glow_soft", whirl = "ring_thin",
	disc_solid = "glow_soft", ring_wave = "ring_thin", dust_ring = "ring_thin", star_impact = "glint_star4", rays_burst = "ring_runes", nebula = "glow_soft", vortex = "ring_thin", frost_floor = "glow_soft", crack_floor = "",
}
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
