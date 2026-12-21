--!strict
-- Textures: our own VFX textures (made by tools/make_textures.py, white/greyscale so colour comes from code).
-- After uploading each PNG in Studio (Asset Manager / Bulk Import) paste its id here: "rbxassetid://123".
-- "" = not uploaded yet: the kit then falls back to safe placeholders (default particle, plain neon shapes)
-- and says so once in the output. Never invent ids.
local Textures = {}

Textures.ids = {
	glow_soft = "", -- round soft glow, 256
	glint_star4 = "", -- 4-point star glint
	spark_streak = "", -- thin stretched spark
	ring_thin = "", -- thin soft ring (shockwaves, halos)
	ring_runes = "", -- rune circle for ground symbols / RNG halos
	slash_crescent = "", -- crescent slash card
	smoke_puff = "", -- textured puff, lighter top
	lightning_strip = "", -- jagged bolt for Beams (TextureMode Stretch)
	energy_noise = "", -- wavy energy for Beams/Trails (Wrap + TextureSpeed)
	star_field = "", -- tiny stars for cosmic auras
	shard = "", -- ice/crystal shard sprite
	flip_explosion_4x4 = "", -- 1024 flipbook, Grid4x4
	emoji_sparkle = "", -- cartoon sparkle (brainrot tier)
}

local warned: { [string]: boolean } = {}

function Textures.get(name: string): string
	local id = Textures.ids[name]
	if id == nil then
		warn("[VfxKit] unknown texture name: " .. name)
		return ""
	end
	if id == "" and not warned[name] then
		warned[name] = true
		print("[VfxKit] texture '" .. name .. "' not uploaded yet: using a placeholder")
	end
	return id
end

return Textures
