# Presets

47 looks ship in `presets/`. Each one sets lighting, sky, clouds, atmosphere, camera effects, wind, grass and ambient particles, plus a painted-sky recipe and a device budget. Treat every preset as a starting point: apply it, look at it, tune it.

Render them to compare: `python3 scripts/preview_presets.py --out catalog.png` (sky and palette only; the real look needs Studio screenshots).

The "Time" column is the intended sun or moon height. apply_look's `time` pass searches the clock to reach it, because Roblox's date model isn't documented and the stored clock times are only starting points.

## Catalog

### Brainrot and bright stylized

| Preset | Look | Good for | Budget | Time | Air |
| --- | --- | --- | --- | --- | --- |
| `brainrot_pop` | Sunny, saturated and loud. Colors pop off a deep blue sky, shade is soft lavender instead of gray, and rare items glow. | brainrot, simulator, tycoon, obby, hangout | mobile first | sun 50° | sparkles |
| `brainrot_candy` | Soft pastel pinks and lilacs, gentle shadows, a dreamy pink haze, and petals in the air. | brainrot, simulator, hangout, pet game, kawaii | mobile first | sun 42° | petals |
| `brainrot_neon` | Night lobby lit by neon. Deep purple air, glossy floors, strong bloom and cyan sparkles. | brainrot, obby, hangout, club, arcade | balanced | moon 45° | sparkles |
| `toybox_miniature` | Bright saturated colors with blur near and far, so the world looks like a tabletop model. | toy, simulator, tycoon, kids, brainrot | balanced | sun 70° | none |
| `classic_roblox` | The old Roblox look: flat even light, clean colors, no fog and no effects. | classic, obby, retro, hangout, tycoon | mobile first | sun 55° | none |
| `clean_high_key` | White, bright and crisp: clean surfaces, sharp shadows, a few strong accent colors. | parkour, obby, minimal, sci-fi, puzzle | balanced | sun 55° | none |
| `lowpoly_clean` | Calm, clean and flat: soft pastel gradient sky, no clutter, gentle contrast. | low poly, minimal, puzzle, casual, obby | mobile first | sun 45° | none |
| `anime_summer` | Hard bright summer light, deep blue sky and towering white clouds, crisp shadows. | anime, slice of life, school, battle, open world | balanced | sun 60° | none |
| `storybook_day` | Warm afternoon in a picture book: soft gold light, gentle shade, painterly clouds. | adventure, rpg, story, cozy | balanced | sun 32° | dust |
| `cozy_autumn` | Warm late-afternoon light, amber leaves drifting, soft and calm. | cozy, farming, village, story | balanced | sun 18° | petals |
| `tropical_beach` | Blazing sun, turquoise water light, white sand glare, short sharp shadows. | beach, island, summer, surf, survival | balanced | sun 70° | none |
| `dreamcore_haze` | Overexposed pastel haze and a soft glow on everything: a dream you can't place. | dreamcore, liminal, surreal, exploration, hangout | mobile first | sun 60° | sparkles |
| `synthwave_sunset` | Pink-orange sunset, purple shade and cyan highlights: the 80s outrun look. | retro, 80s, racing, vaporwave, hangout | balanced | sun 4° | none |

### Realistic

| Preset | Look | Good for | Budget | Time | Air |
| --- | --- | --- | --- | --- | --- |
| `dawn_mist` | Early morning: peach light low in the sky, cool blue shade, a soft lifting mist. | realistic, adventure, survival, fishing, open world | balanced | sun 8° | dust |
| `clear_day_real` | Neutral, natural midday light: true colors, realistic shadow contrast, a light blue haze. | realistic, open world, roleplay, racing, military | balanced | sun 55° | none |
| `golden_hour_real` | Low warm sun, long crisp shadows and a warm haze. | realistic, city, roleplay, open world, racing | pc high | sun 11° | dust |
| `clear_night_real` | Cool moonlit night that stays readable: blue shade, a soft glow around the moon, stars. | realistic, city, roleplay, open world | balanced | moon 40° | none |
| `after_rain_real` | Cool damp air, soft sun through thinning clouds, glossy wet ground. | realistic, city, roleplay, horror lite | pc high | sun 25° | none |
| `rainy_day` | Steady rain under a dark grey sky: cool, dim and wet. | realistic, city, horror lite, drama, roleplay | balanced | sun 25° | rain |
| `overcast_moody` | Flat gray sky, soft shadows, muted colors. Serious and heavy. | realistic, survival, war, drama, horror lite | balanced | sun 30° | none |
| `desert_noon` | Scorching overhead sun, bleached colors, hot dusty haze. | desert, western, survival, racing, egypt | balanced | sun 75° | dust |
| `winter_snow` | Bright cold day: blue shade, white glare, drifting snow. | winter, christmas, survival, ski, event | balanced | sun 20° | snow |
| `western_sepia` | Dusty low gold sun, dry haze and a sepia-toned grade. | western, cowboy, desert, roleplay, frontier | balanced | sun 14° | dust |
| `competitive_clear` | Readable above all: neutral daylight, gentle shadows, no blur, little fog, honest colors. | shooter, pvp, competitive, battle royale, sports | mobile first | sun 60° | none |

### Interiors

| Preset | Look | Good for | Budget | Time | Air |
| --- | --- | --- | --- | --- | --- |
| `cozy_interior` | Warm indoor light: golden lamps, soft shade, late sun through the windows. | roleplay, house, school, cafe, hangout | mobile first | sun 30° | dust |
| `torchlit_dungeon` | Cold dark stone broken by warm pools of torchlight and drifting embers. | dungeon, rpg, mmo, cave, horror lite | balanced | moon 30° | embers |
| `liminal_fluorescent` | Flat sickly-yellow office light from everywhere, no sun, almost no shadows. | liminal, backrooms-style, horror, mystery, exploration | balanced | sun 60° | dust |

### Cinematic

| Preset | Look | Good for | Budget | Time | Air |
| --- | --- | --- | --- | --- | --- |
| `teal_orange_cinematic` | Warm orange light against teal shadows with punchy contrast: the blockbuster grade. | cinematic, action, shooter, heist, roleplay | balanced | sun 18° | dust |
| `film_noir` | Black and white, hard single-direction light, deep shadows. | noir, detective, mystery, horror, cinematic | balanced | sun 12° | none |

### Fantasy

| Preset | Look | Good for | Budget | Time | Air |
| --- | --- | --- | --- | --- | --- |
| `high_fantasy` | Majestic warm sun, golden god rays, rich greens and a luminous haze. | fantasy, rpg, mmo, adventure | balanced | sun 35° | dust |
| `enchanted_forest` | Emerald shade, soft mist, sun breaking through leaves, glowing motes drifting. | fantasy, forest, adventure, fairy, rpg | balanced | sun 35° | spores |
| `celestial_heaven` | High-key white and gold, a soft glow on everything, pastel sky above the clouds. | fantasy, heaven, sky islands, simulator, event | balanced | sun 65° | sparkles |
| `arcane_twilight` | Violet and blue dusk, glowing motes, everything faintly magical. | fantasy, magic, wizard, rpg, mystery | balanced | sun -2° | spores |
| `dark_fantasy_moonlit` | Cold blue moonlight, deep fog, crisp moon shadows, warm torches standing out. | dark fantasy, mmo, rpg, souls-like, medieval | balanced | moon 20° | spores |
| `eternal_dusk` | The sun just under the horizon forever: bruised orange and violet sky, long shadows, embers. | dark fantasy, mmo, rpg, post-apocalyptic | balanced | sun 2° | embers |
| `volcanic_inferno` | Red-black sky, ash in the air, hot orange light from below. | fantasy, boss arena, dungeon, survival | balanced | sun 4° | embers |

### Horror and dystopia

| Preset | Look | Good for | Budget | Time | Air |
| --- | --- | --- | --- | --- | --- |
| `horror_fog` | Dense sickly fog, almost no sky, desaturated and dim. You can't see far, on purpose. | horror, survival horror, mystery | balanced | moon 25° | ash |
| `white_fog_town` | Thick pale fog and faded colors; you can only see a few meters. | horror, mystery, survival horror, psychological | balanced | sun 40° | ash |
| `pitch_black` | Almost no light at all: only flashlights, lamps and glowing things show the way. | horror, survival horror, stealth, flashlight | balanced | moon 20° | dust |
| `halloween_spooky` | Purple night, huge orange moon glow, playful-spooky rather than scary. | halloween, event, horror lite, candy | mobile first | moon 30° | fireflies |
| `post_apocalyptic_dust` | Brown-grey dust and a washed-out sun; everything tired and dry. | post-apocalyptic, survival, zombie, war | balanced | sun 30° | dust |
| `toxic_wasteland` | Sickly green haze, a dim yellow sun, floating spores. | post-apocalyptic, survival, zombie, sci-fi | balanced | sun 25° | spores |
| `industrial_amber` | Harsh sodium-amber light, cold blue-grey shade and smoky air. | industrial, sci-fi, factory, underground, retro-futurism | balanced | moon 30° | ash |

### Sci-fi and special

| Preset | Look | Good for | Budget | Time | Air |
| --- | --- | --- | --- | --- | --- |
| `cyberpunk_rain` | Rainy neon night: magenta and cyan light on wet streets, heavy haze. | cyberpunk, sci-fi, city, roleplay, shooter | pc high | moon 30° | rain |
| `scifi_station` | Clean cool light, glossy surfaces, bright accent lights, a starfield outside. | sci-fi, space, shooter, lab | balanced | moon 60° | none |
| `alien_planet` | Wrong-colored sky, tinted fog and two-tone light: clearly not Earth. | sci-fi, space, exploration, survival | balanced | sun 28° | spores |
| `underwater` | Blue-green murk, light from above, bubbles rising. | underwater, ocean, mermaid, submarine | balanced | sun 60° | bubbles |

**Picking by genre:**
- Brainrot and simulators start with `brainrot_pop`, then `brainrot_candy` (softer), `brainrot_neon` (night lobby) or `toybox_miniature` (tilt-shift tabletop).
- Obbies: `brainrot_pop`, `classic_roblox`, `clean_high_key` or `lowpoly_clean`.
- Anime games: `anime_summer`. Story and adventure: `storybook_day` or `cozy_autumn`.
- Realistic roleplay and cities: `clear_day_real`, `golden_hour_real` or `after_rain_real`, with the roblox-detail add-on (scans and weathering for full realism). Mornings: `dawn_mist`. Nights: `clear_night_real`.
- Roleplay houses, schools and cafés: `cozy_interior`. Dungeons and caves: `torchlit_dungeon`.
- Shooters, PvP and anything competitive: `competitive_clear` (no blur, little fog, readable shade).
- Weather: `rainy_day`, `winter_snow`. Westerns: `western_sepia`.
- Cinematic: `teal_orange_cinematic`, or `film_noir` for black and white.
- Fantasy: `high_fantasy` and `enchanted_forest` by day, `arcane_twilight` for magic, `dark_fantasy_moonlit` or `eternal_dusk` for MMOs and RPGs.
- Liminal and backrooms-style games: `liminal_fluorescent` or `dreamcore_haze`.
- Horror: `pitch_black` (flashlight games), `white_fog_town`, `horror_fog`, or `halloween_spooky` for events.
- Classic Roblox nostalgia: `classic_roblox`, which uses Roblox's own Retro tonemapper.
- Sci-fi: `scifi_station`, `alien_planet`, `cyberpunk_rain`, `industrial_amber`.

Names describe the look, not a game or studio, so presets can be shared publicly.

## Format

One JSON object per file; `name` must match the file name. Colors are `"#RRGGBB"`, vectors `[x, y, z]`, ranges `[low, high]`. `scripts/look_schema.py` is the source of truth, and `scripts/validate_presets.py` checks files against it.

| Section | Sets | Fields |
| --- | --- | --- |
| `name`, `label`, `genres`, `mood`, `notes` | text for people | `name`: lowercase letters, digits and underscores |
| `based_on`, `changes` | where a trial or captured look came from and how it was changed | written by adjust_preset.py and capture_look.luau |
| `budget` | device budget the audit uses | `mobile_first`, `balanced`, `pc_high` |
| `lighting` | Lighting | LightingStyle, PrioritizeLightingQuality, Brightness, ExposureCompensation, EnvironmentDiffuseScale, EnvironmentSpecularScale, Ambient, OutdoorAmbient, ColorShift_Top, ColorShift_Bottom, ShadowSoftness, GlobalShadows, ClockTime, GeographicLatitude |
| `sun` | sun_search targets | body (`sun`/`moon`), elevation, angle_to_main_axis |
| `sky` | Sky | CelestialBodiesShown, SunAngularSize, MoonAngularSize, StarCount, SkyboxOrientation |
| `clouds` | Terrain Clouds | Enabled, Cover, Density, Color |
| `atmosphere` | Atmosphere | Density, Offset, Color, Decay, Glare, Haze |
| `bloom`, `sun_rays`, `color_grade`, `depth_of_field` | BloomEffect, SunRaysEffect, ColorCorrectionEffect, DepthOfFieldEffect | Enabled plus each effect's own properties. Depth of field: FocusDistance up to 200 and InFocusRadius up to 50 (Studio's clamps) |
| `tonemapper` | ColorGradingEffect | Enabled, TonemapperPreset (`Default`, or `Retro` for the pre-2019 Roblox look) |
| `wind` | Workspace | GlobalWind |
| `terrain` | Terrain | Decoration (animated grass), GrassLength |
| `sky_paint` | make_sky.py recipe (zenith, horizon, ground and glow required; cloud_color and cloud_shade when clouds are on) | zenith, horizon, ground, glow colors; glow_size, glow_strength, horizon_height; clouds (`none`, `puffy`, `toon`, `wispy`, `storm`, `streaks`), cloud_cover, cloud_color, cloud_shade, cloud_scale; stars, star_color; bands; seed; panorama_prompt |
| `particles` | ambient_particles.client (all fields required unless kind is `none`) | kind (`none`, `dust`, `sparkles`, `embers`, `snow`, `fireflies`, `ash`, `bubbles`, `petals`, `rain`, `spores`), rate, color, size, lifetime, light_emission, light_influence |
| `fill_lights` | fill_lights.luau | enabled, mode (`shade`/`grid`), brightness, color, range, spacing, under_canopy |

Leave out anything a look shouldn't touch. An `"Enabled": false` effect is switched off if it exists and isn't created if it doesn't.

`ShadowSoftness` only applies with `LightingStyle` `Realistic`; Roblox ignores it in `Soft`, and the validator warns.

## Make and share your own

1. Tune the look in Studio (by hand, with OVERRIDES, by matching a reference, or with Discovery Mode trials).
2. For a trial, save it with `python3 scripts/save_preset.py look/trials/<trial>.json --name <name> ...` after the user approves. For a look tuned by hand, run `luau/capture_look.luau` and save the JSON as `presets/<name>.json`.
3. Add `label`, `genres`, `mood`, `sky_paint` (copy the nearest preset's block and adjust the colors), and `particles` if the capture didn't bring them from the active look.
4. Run `python3 scripts/validate_presets.py presets/<name>.json` and `python3 scripts/preview_presets.py <name> --out check.png`.
5. Share the single JSON file. Anyone with this skill can drop it in `presets/` and use it.

Custom presets live in the skill's `presets/` folder. Reinstalling the skill replaces that folder, so keep a backup of your own presets.
