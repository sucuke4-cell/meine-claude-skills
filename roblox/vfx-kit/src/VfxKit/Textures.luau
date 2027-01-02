--!strict
-- Textures: our own VFX textures (made by tools/make_textures.py, white/greyscale so colour comes from code).
-- After uploading each PNG in Studio (Asset Manager / Bulk Import) paste its id here: "rbxassetid://123".
-- "" = not uploaded yet: the kit then falls back to safe placeholders (default particle, plain neon shapes)
-- and says so once in the output. Never invent ids.
local Textures = {}

Textures.ids = {
	glow_soft = "rbxassetid://81942951803126", -- round soft glow, 256
	glint_star4 = "rbxassetid://122578504510899", -- 4-point star glint
	spark_streak = "rbxassetid://119797909105449", -- thin stretched spark
	ring_thin = "rbxassetid://103591573946565", -- thin soft ring (shockwaves, halos)
	ring_runes = "rbxassetid://77075872540663", -- rune circle for ground symbols / RNG halos
	slash_crescent = "rbxassetid://97079858059794", -- crescent slash card
	smoke_puff = "rbxassetid://129376299999373", -- textured puff, lighter top
	lightning_strip = "rbxassetid://73444821021063", -- jagged bolt for Beams (TextureMode Stretch)
	energy_noise = "rbxassetid://91192963672476", -- wavy energy for Beams/Trails (Wrap + TextureSpeed)
	star_field = "rbxassetid://104392579741925", -- tiny stars for cosmic auras
	shard = "rbxassetid://111634088747576", -- ice/crystal shard sprite
	flip_explosion_4x4 = "rbxassetid://120308590035424", -- 1024 flipbook, Grid4x4
	emoji_sparkle = "rbxassetid://99997690080652", -- cartoon sparkle (brainrot tier)
	-- for StarPull, NOT uploaded yet (from textures/, coloured on purpose)
	hole_disc_a = "", -- bright disc around a black hole, seen from the front
	hole_disc_b = "", -- the same disc a moment later (second layer)
	-- for StarEye: come with the model (Modelle/StarEye.glb), nothing to upload one by one
	sky_px = "", sky_nx = "", sky_py = "", sky_ny = "", sky_pz = "", sky_nz = "", -- nebula, six sides
	fall_wall_a = "", fall_wall_b = "", -- streaks of colour around the fall
	eye_whole = "", eye_iris = "", eye_pupil = "", eye_open = "", eye_lids = "", -- the eye: whole, layers, eight steps of opening
	star_ring = "", scope_view = "", question = "", dark_soft = "", ring_fine = "", water_dark = "", water_glint = "",
	-- second set, drawn 2026-12-23, NOT uploaded yet (upload on the laptop, then paste the ids)
	swirl_arc = "", -- blurred crescent of many thin arcs
	swirl_ring = "", -- full ring of blurred arcs
	rays_burst = "", -- light rays out of a point
	web_electric = "", -- electric web
	dust_ring = "", -- ring of sparkling dust
	nebula = "", -- torn cloud
	flip_smoke_4x4 = "", -- puff that breaks up
	flip_flame_4x4 = "", -- tongue of fire
	flip_wisp_ring_4x4 = "", -- ring of wisps
	flip_bolt_4x4 = "", -- branching lightning
	flip_shock_4x4 = "", -- spiky impact ring
	star_impact = "", -- comic hit star with sharp spikes
	flip_curtain_4x4 = "", -- torn cloth of energy
	flip_skin_4x4 = "", -- fire edges crawling over a body
	vortex = "", -- spiral arms into a hole
	disc_streak = "", -- orbit lines, hollow middle
	flip_crown_4x4 = "", -- ring of fire tongues
	flip_slash_4x4 = "", -- sword cut that sweeps and tears
	disc_solid = "", -- filled disc with a clean edge
	flip_ice_4x4 = "", -- ice crystals out of the ground
	frost_floor = "", -- frost flower on the floor
	flip_fireball_4x4 = "", -- billowing fireball
	-- third set, computed 2026-12-28 by tools/blast_textures.py, NOT uploaded yet (grey light and dark is in the picture)
	flip_blast_4x4 = "", -- earth thrown up out of the ground
	flip_billow_4x4 = "", -- heavy ball of smoke that rolls
	flip_rock_4x4 = "", -- broken stone, one full turn (loop)
	crack_floor = "", -- wandering cracks with a hole, seen from above
	ring_wave = "", -- pressure wave, hard thin front, torn streaks behind
	-- fourth set, drawn 2026-12-28 for StarTideAura, NOT uploaded yet
	galaxy_arms = "", -- a galaxy from above
	star_river = "", -- the milky way as a ribbon (Beams, runs without a seam)
	tide_foam = "", -- shore of a round lake
	tide_pool = "", -- the lake itself, a dark sheet
	comet = "", -- falling star, head on the right
	star_panel = "", -- one of eight cloths of the umbrella of stars
	-- fifth set, drawn 2026-12-28 for auras that hug the body, NOT uploaded yet
	soft_band = "", -- soft light around a beam (every lightning uses it)
	flip_puff_4x4 = "", -- shapeless lick of fire, made to overlap
	flip_arcs_4x4 = "", -- nest of thin lightning, a new path in every picture
	flip_stardust_4x4 = "", -- cloud with twinkling stars (loop)
	flip_mist_4x4 = "", -- cold breath with ice needles
	-- sixth set, simulated 2026-12-29 by tools/blast3d.py, NOT uploaded yet (4 x 4, coloured on purpose: leave the emitter white)
	blast_body1 = "", -- fire that turns to soot, normal blending
	blast_body2 = "",
	blast_body3 = "",
	blast_heat1 = "", -- only the glow of the same pictures, additive, exactly on top
	blast_heat2 = "",
	blast_heat3 = "",
	blast_smoke1 = "", -- rolling smoke, pale: tint it (smoke, dust, sand, snow)
	blast_smoke2 = "",
	-- seventh set, drawn 2026-12-29 by tools/nova_textures.py, NOT uploaded yet: explosions in our own style, white and grey, tint them
	nova_ink1 = "", -- the whole cloud (tint: dark)
	nova_ink2 = "",
	nova_ink3 = "",
	nova_body1 = "", -- where it burns (tint: the colour)
	nova_body2 = "",
	nova_body3 = "",
	nova_core1 = "", -- hot heart (nearly white, additive)
	nova_core2 = "",
	nova_core3 = "",
	nova_cloud1 = "", -- smoke and dust in clear tones
	nova_cloud2 = "",
	flip_starburst_4x4 = "", -- spiky hit star that flies apart
	flip_ringburst_4x4 = "", -- ring with teeth
	ring_spikes = "", -- thin ring with light spikes
	ring_wind = "", -- torn ring of wind
	burst_shards = "", -- splinters flying out
	-- eighth set, drawn 2026-12-29 by tools/cut_textures.py, NOT uploaded yet: small things
	ink_splat = "", -- thrown blot for the floor
	pixel = "", -- hard little square
	ring_line = "", -- clean thin ring (aura_textures.py)
	disc_glow = "", -- small disc with a halo
	star_uneven = "", -- impact star with uneven spikes (combat_textures.py)
	crack_web = "", -- net of cracks
	drop_long = "", -- drop that flies
	smoke_curl_a = "", -- drawn smoke that is eaten to curls, 4 x 4 (first versions, code is in git before Forces.luau)
	smoke_curl_b = "",
	gale_body = "", -- whirl of wind from the side, 4 x 4, closed loop
	gale_ring = "", -- strokes that run around
	leaf = "",
	cloth_body = "", -- one piece of cloth, upright
	cloth_trim = "", -- its gold pattern
	cloth_tail = "", -- the end, cut like a swallow tail
	cloth_tail_trim = "",
	cloth_scrap = "", -- torn piece
	sand_wave_a = "", -- real grains: a wave rears up, bends, pours down, 4 x 4
	sand_wave_b = "",
	sand_patch = "", -- sand on the floor
	lens_ring = "", -- light bent around a black hole
	accretion = "", -- disc of light threads from above
	pull_lines = "", -- strokes that fall into the middle, 4 x 4
	seal_dawn = "", -- seal for the floor
	shaft = "", -- one shaft of light, upright
	feather = "",
	vine_bark = "", -- round stem with thorns, upright, closes (Wonders.luau)
	leaf_unfold = "", -- a leaf rolls out and dries, 4 x 4
	bloom = "", -- a bud opens and lets its petals go, 4 x 4
	petal = "",
	metal_crown = "", -- crown of liquid metal rises, 4 x 4
	metal_cool = "", -- the same crown gets a skin, 4 x 4
	metal_still = "", -- and stands as steel
	molten_pool = "", -- from above, 4 x 4
	magma_crack = "", -- upright, closes
	press_arc = "", -- front of a pressure wave, flies to the right
	chladni_1 = "", -- sand on a sounding plate
	chladni_2 = "",
	chladni_3 = "",
	tone_ring = "", -- ring whose line is a sound wave
	clock_dial = "",
	clock_hand = "", -- turns around the middle
	gear = "",
	time_shell = "",
	frozen_hit = "", -- a blow that stands still
	mirror_shard = "", -- piece of mirror with polished edges, for beams with four free corners (Marvels.luau, all in colour)
	mirror_sheen = "", -- streaks of light over a whole mirror
	silver_lip = "", -- upper edge of liquid silver
	raven_wing = "", -- shoulder at the top, front edge left
	raven_top = "", -- body from above, beak at the top
	raven_side = "", -- body from the side, beak left
	raven_fly = "", -- two beats of the wings, 4 x 4
	raven_feather = "",
	wave_face = "", -- wall of water, crest at the top
	wave_streak = "", -- water pulled up the wall, closes upwards
	wave_lip = "", -- the falling edge with foam fingers
	foam_sheet = "", -- net of foam on the floor
	foam_burst = "", -- white water thrown up, 4 x 4
	shade_smoke = "", -- black smoke with a violet edge, 4 x 4
	shade_pool = "", -- shadow with arms on the floor
	shade_rag = "", -- strip of a torn cloak
	water_sheet = "", -- thin water on a floor
	shade_arms = "", -- arms come out of the floor, 4 x 4
	-- twelfth set, drawn 2026-12-29 by tools/blade_textures.py, NOT uploaded yet: sword cuts (Cuts.luau)
	river_band = "", -- water that follows a blade, closes along the way, crest at the right
	river_torn = "", -- the same water a moment later: ropes and drops
	river_line = "", -- threads of light on it
	brush_a = "", -- stroke of a big wet brush, from the first touch to the dry bristles
	brush_b = "", -- a second one, narrower
	brush_half = "", -- the first stroke cut in two, torn side left
	brush_drip = "", -- ink that hangs and runs down
	ink_bloom = "", -- ink that spreads and thins out, 4 x 4
	seal_red = "", -- stamp of the painter (own sign)
	crystal_a = "", -- tall crystal, tip at the top
	crystal_b = "", -- a second one
	crystal_crack = "", -- light in its cracks
	crystal_shard = "", -- 16 different splinters, 4 x 4, still
	prism_net = "", -- net of coloured light on the floor
	ray_soft = "", -- a ray that gets wide
	-- thirteenth set, drawn 2026-12-29 by tools/bolt_textures.py, NOT uploaded yet: lightning (Bolts.luau), in colour unless it says grey
	sky_leader_lo = "", -- one flash in its true order, lowest 16 x 16 studs: the feeler with all its branches
	sky_leader_up = "", -- 32 x 32 studs above it
	sky_main_lo = "", -- the strike on the same way
	sky_main_up = "",
	sky_again_lo = "", -- a weaker strike after it
	sky_beads_lo = "", -- the channel falls into beads
	fern_scorch = "", -- grey: burnt fern (Lichtenberg figure) for the floor
	arc_a = "", -- four shapes of one current between two points
	arc_b = "",
	arc_c = "",
	arc_d = "",
	plasma_4x4 = "", -- ball of current, a loop
	thorn_a = "", -- black lightning that stands like a thorn, tip at the top
	thorn_b = "",
	thorn_c = "",
	thorn_vein_a = "", -- grey: light in its cracks and on its rim
	thorn_vein_b = "",
	thorn_vein_c = "",
	thorn_bits = "", -- 16 different splinters, 4 x 4, still
	rift_floor = "", -- the same black lightning flat on the floor
	rift_vein = "", -- grey: its light
	-- fourteenth set, drawn 2026-12-30 by tools/veil_textures.py, NOT uploaded yet: smoke, air, silk (Veils.luau), all in colour
	veil_puff_a = "", -- 4 x 4: a ball of smoke with depth, ends as threads (light from the upper left: turn it only a little)
	veil_puff_b = "",
	veil_limb_a = "", -- a piece of smoke with round ends, for the men of smoke
	veil_limb_b = "",
	veil_trunk = "",
	veil_head = "",
	veil_curl = "", -- 4 x 4: a push to the right goes through smoke, both sides roll up
	veil_curl_l = "", -- the same to the left
	veil_floor = "", -- fog on the floor from above
	veil_eyes = "",
	veil_thread = "", -- one last thread
	gust_wall = "", -- strokes of air, closes along its length: wall of a whirl
	gust_line = "", -- one stroke of air (long and narrow, for beams)
	gust_band = "", -- the same without ends, closes along its length
	gust_dash = "", -- the same in a square, for particles
	gust_skirt = "", -- dust at the foot of a whirl from above
	silk_face = "", -- red silk with woven gold, closes along its length
	silk_back = "", -- its golden lining
	silk_end = "", -- the end with a fringe
	silk_end_back = "",
	-- fifteenth set, drawn 2026-12-30 by tools/force_textures.py, NOT uploaded yet: sand, gravity, holy light (Forces.luau), all in colour
	dune_flow = "", -- running sand, closes on all sides
	dune_veil = "", -- the same torn into strands, closes along its length
	dune_pit = "", -- floor of the pit from above, turns inwards
	dune_still = "", -- ripples on calm sand
	dune_puff_a = "", -- 4 x 4: a ball of sand that falls apart into grains
	dune_puff_b = "",
	hole_core = "", -- black hole with truly bent light (every ray computed)
	hole_swirl = "", -- 4 x 4, closes: the hot clumps in its disc
	press_floor = "", -- floor broken in steps by weight
	dawn_plume = "", -- long wing feather, tip at the bottom
	dawn_covert = "", -- short cover feather
	dawn_lance = "", -- spear of light, point at the bottom
	dawn_gate = "", -- clouds open round a light, from below
	dawn_rose = "", -- light of a church window on the floor
	volt_m1 = "", -- speed lightning (tools/speed_textures.py): pieces of a bolt that fit to each other, magenta
	volt_m2 = "",
	volt_m3 = "",
	volt_v1 = "", -- violet
	volt_v2 = "",
	volt_c1 = "", -- ice blue
	volt_web = "", -- hot branches on the ground
	volt_scorch = "", -- the same place, burnt
	volt_track = "", -- track of a glowing sole
	volt_hit = "", -- splinters of light of a blow
	volt_skin = "", -- 4 x 4: arcs that crawl over a body
	toy_note_a = "", -- toys (tools/toy_textures.py): one note, white with a dark edge
	toy_note_b = "", -- two notes under one beam
	toy_twist = "", -- candy twist of light, closes along its length
	toy_shine = "", -- light on a ball of glass: two windows and the bright edge
	toy_pine = "", -- small fir tree with snow
	toy_flakes = "", -- 4 x 4: single flakes, for snow in a glass and in the air
	toy_confetti = "", -- 4 x 4: paper bits that turn, white (colour comes from the emitter)
	toy_star_floor = "", -- star of light on the floor
	orch_violin = "", -- orchestra (tools/orchestra_textures.py): violin from the front, 1 : 2
	orch_cymbal = "", -- struck side of a cymbal, turned bronze
	orch_clef = "", -- treble clef in gold
	orch_fan = "", -- sound that leaves a horn, runs to the right
	orch_hall = "", -- rings that shiver
	stars_chart = "", -- stars (tools/stars_textures.py): sky map on the floor
	stars_claw = "", -- four rakes of a paw, fresh end on the right
	stars_ripple = "", -- rings on water that carry light
	stars_star = "", -- a star with fine rays
	card_back = "", -- cards (tools/preview/cards_ideas.py): the back of every card
	card_flame = "", -- with their names on them
	card_frost = "", -- same
	card_bolt = "", -- same
	card_shield = "", -- same
	card_twin = "", -- same
	card_n0 = "", -- plain cards of the deck
	card_n1 = "", -- same
	card_n2 = "", -- same
	card_n3 = "", -- same
	thread_red = "", -- threads (tools/puppet_textures.py), closes along its length
	thread_loop = "", -- five turns round an arm
	thread_circle = "", -- a circle sewn into the floor
	thread_needle = "",
	thread_bits = "", -- 4 x 4: ends of thread
	thread_snip = "", -- the cut
	paper_page = "", -- paper (tools/paper_textures.py)
	paper_tumble = "", -- 4 x 4: a page turns round, loop
	paper_crane = "", -- 4 x 4: a crane beats its wings, loop
	paper_scrap = "", -- 4 x 4
	paper_star = "", -- a hit as folded paper
	paper_floor = "", -- creases
	del_ask = "", -- delete (tools/delete_textures.py): the window, four pictures 1024 x 640
	del_run = "",
	del_hang = "",
	del_undo = "",
	del_cursor = "",
	del_code = "", -- white: invented signs
	del_bits = "", -- 4 x 4, white: squares break into squares
	del_ring = "", -- white: a hollow square
	del_ghost = "", -- white: a square with a bright edge
	-- fire and ice auras, computed in 3D 2027-01-02 (tools/flame_textures.py, tools/ice_textures.py), coloured on purpose, NOT uploaded yet
	flip_lash_a_4x4 = "", -- tall flame out of burning gas
	flip_lash_b_4x4 = "", -- a second one
	flip_lick_4x4 = "", -- small flame
	flip_coldair_a_4x4 = "", -- the same gas in white, pours down (turned by 180 degrees: a flame in any colour)
	flip_coldair_b_4x4 = "",
	glacier_a = "", -- cluster of clear ice blocks
	glacier_b = "", -- a second one, leans the other way
	-- shadow auras, computed in 3D 2027-01-02 (tools/shadow_textures.py), white light on black, NOT uploaded yet
	flip_ink_a_4x4 = "", -- rolling black ink, light shines through from behind
	flip_ink_b_4x4 = "", -- the same, leans the other way
	flip_ink_c_4x4 = "", -- goes straight up
	flip_tendril_a_4x4 = "", -- one whipping tendril, closed loop: play as Loop
	flip_tendril_b_4x4 = "", -- curls the other way
	splinter_a = "", -- a flying piece of the same ice, two points
	splinter_b = "",
}

local warned: { [string]: boolean } = {}

-- Pictures that came along with an imported model (see Props.pictures): used only while no uploaded id is written down above.
function Textures.offer(name: string, id: string)
	if id ~= "" and (Textures.ids[name] == nil or Textures.ids[name] == "") then
		Textures.ids[name] = id
	end
end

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
