---
name: roblox-look
description: Give any Roblox game a finished look with lighting, shadows, skybox, fog, color grading, post-processing (bloom, sun rays, depth of field) and ambient particles, from 47 style presets (brainrot, anime, classic Roblox, realistic day and night, dark fantasy, horror, cyberpunk and more) or one matched to a reference image. Describe a vibe and it suggests 3-5 named looks with optional side-by-side Studio screenshots. Tweak in plain words ("make it colder", "less fog"), snapshot and exactly restore the original lighting, save new looks as presets, compare in a test scene, blend looks by zone, and add a day/night cycle only on request. Use for Roblox lighting, graphics, shaders, skybox, atmosphere, mood, vibe or "make my game look better" requests in any genre. Not for scripting individual lights or gameplay effects. For materials and environment set dressing, use the vault skills roblox-realistic-graphics-materials and roblox-environment-art-worldbuilding as needed.
---

# Roblox look

Lighting, sky, air and camera are what make a Roblox game look finished, in any genre. This skill sets them from a preset, checks each step with screenshots, and can put the game's original look back exactly. It doesn't touch meshes or textures. This package does not include roblox-detail. For materials and environment set dressing, use the vault skills roblox-realistic-graphics-materials and roblox-environment-art-worldbuilding as needed.

Work in Studio through its built-in **Studio MCP server**: `execute_luau` (Edit datamodel) to apply, `screen_capture` with a custom camera to look, `open_cloud_invoke` to upload images. If it isn't connected, tell the user: in Studio open **Assistant**, then **…** › **Manage MCP Servers**, turn on **Enable Studio as MCP server**, and use **Quick connect** for Claude Code. Then quit and reopen Claude Code. If Claude Code isn't listed under Quick connect, restart Studio. A green indicator shows it's connected.

Without the MCP server, the user pastes each Edit script into Studio's command bar; every script prints its JSON result there. Client scripts can't go in the command bar: the user creates them as LocalScripts in StarterPlayerScripts.

Facts checked against Roblox's docs are in [roblox-facts.md](references/roblox-facts.md). Read it before changing anything.

## Ask first

Ask these together, unless already answered:

1. **What game and what feeling?** When the user describes a vibe rather than naming a preset, use **Preset Discovery Mode** ([discovery.md](references/discovery.md)): check the 47 presets in [presets.md](references/presets.md) first, suggest 3–5 distinct named interpretations with a line each on atmosphere, light and shadows, palette and post-processing, offer quick previews, and ask whether they want Studio screenshots of them side by side. For a plain genre, offer 2–3 matching presets (e.g. brainrot: `brainrot_pop`, `brainrot_candy`, `brainrot_neon`). A reference picture to match also works.
2. **Devices:** mostly phones, balanced, or PC-first? This picks the budget; the preset's budget is only a default.
3. **One look, or several?** For example a lobby and an arena, or a seasonal event. Several means zones ([zones-and-runtime.md](references/zones-and-runtime.md)). Don't offer a day/night cycle unless the user brings it up.

## Setup

- **Project folder:** keep files in a `look/` folder in Claude Code's working folder for this project (ask if that's the home folder): `look.json` (every change with old and new values, plus the fixed cameras and sky switches), `shots/`, `sky/`, `trials/`. If skies will be uploaded, the user approves this folder under MCP Permissions › Upload folders.
- **Two safety nets before the first change:** ask the user to save the place (File › Save, or Ctrl+S; Studio's version history can bring it back), and call `save_place` only if they ask you to. Then run `luau/snapshot_look.luau` with `NAME = "original"`. Tell the user both exist.
- **Fixed cameras:** pick 3–5 that show the game the way players see it: spawn or lobby, a busy play area, a shaded or dark spot, a wide view. Save each position and look-at point in `look.json`. Capture all of them now (the baseline) and after every pass.
- **Install the presets the game uses:** `python3 scripts/preset_to_luau.py <names> --out look/LookPresets.luau --installer look/install_presets.luau`, then run the installer with `execute_luau`. The installer replaces the whole LookPresets module, so always list every preset the game uses. `--all` (every preset in presets/, about 90 KB) is only for comparing many looks, and can't be combined with names.

## Apply a look, one pass at a time

Run `luau/apply_look.luau` with `PRESET` set, changing `PASSES` each time. After every pass, capture the fixed cameras and show before/after. Never stack passes unseen. Log each printed result in `look.json`.

1. **`light`.** Lighting style, brightness, environment light, shade colors, shadow sharpness. This is the biggest single change in any genre. Shadow sharpness only applies in the Realistic style.
2. **`time`.** Sets the preset's latitude, then searches ClockTime so the sun or moon reaches the preset's intended height, and reports `sun` (`wanted`, `got`, `clock`). Roblox's date model isn't documented, so stored clock times are starting points. To fix the stored preset with the user's approval: `python3 scripts/adjust_preset.py <name> --set lighting.ClockTime=<clock> --name <name>_trial`, then `save_preset.py`. For light that rakes across a specific street or path, run `luau/sun_search.luau` instead and skip `time` from then on.
3. **Sky.** `python3 scripts/make_sky.py <preset> --out look/sky/<preset> --sun-dir=<x,y,z>` paints six faces from the preset (no image model needed). sun_search prints `sky_arg`, ready to paste. Ask before uploading: each sky is 6 permanent, moderated assets, and uploads need a published game, MCP Permissions with asset read and write, and an approved upload folder. Then set the Sky faces and apply the `sky` pass (sun and moon size, stars, 3D clouds). For an AI-painted sky and the one-time orientation calibration, see [sky-and-matching.md](references/sky-and-matching.md).
4. **`air`.** Atmosphere haze and color.
5. **`camera`.** Bloom, sun rays, color grade, tonemapper, depth of field. Check bloom on the brightest things on screen.
6. **`wind` and `terrain`.** Global wind, and animated terrain grass where the map uses terrain grass.
7. **Fill lights**, if the preset has a `fill_lights` block: run `luau/fill_lights.luau` with `PRESET` set. It caps the count by budget (20, 40 or 60). Night looks use grid mode, and forests and interiors need `under_canopy`.
8. **Client scripts**, created as LocalScripts in StarterPlayerScripts: `luau/client/ambient_particles.client.luau` (always), `luau/client/dof_focus.client.luau` (only if the budget allows depth of field), and `luau/client/look_director.client.luau` for zones, events or a cycle. Without those, the director changes nothing. Studio's Edit-mode `screen_capture` may not draw local lights or particles, so judge fill lights and particles in a Play test (ask first if the game uses live DataStores).
9. **Audit.** Run `luau/audit.luau` with `BUDGET` set from the user's device answer. Fix what it reports, then capture at a low graphics level too.
10. **Finish.** Ask the user to save (File › Save, or Ctrl+S); call `save_place` only if they ask you to. Players only see the new look after File › Publish to Roblox.

## Tune, match, save

- **Plain-word changes** ("make it colder", "reduce the fog", "more dramatic shadows"): `python3 scripts/adjust_preset.py <preset> --adjust colder --adjust less_fog:0.5 --name <trial>` makes a trial look in `look/trials/` and prints every changed value. Apply it, show before/after from the same cameras, and keep it or restore. The recipes and phrasing table are in [discovery.md](references/discovery.md).
- **One-off values:** apply_look `OVERRIDES` (e.g. `{ ["ColorCorrectionEffect.Saturation"] = 0.35 }`). Log them.
- **Match a reference** (a screenshot from a game or film the user likes): capture the closest fixed camera, run `python3 scripts/look_stats.py shot.png --reference ref.png`, apply the suggested changes, capture again, and repeat until it's close (usually 2–3 rounds). The suggestions are nudges, not answers.
- **Compare options:** capture the same cameras under 2–4 presets, name them `<preset>__<camera>.png`, and run `python3 scripts/contact_sheet.py` to show a grid. For a fair comparison, build the Look Lab test scene in a new Baseplate place ([look-lab.md](references/look-lab.md)).
- **Saving a new preset needs the user's yes.** For a trial: `python3 scripts/save_preset.py look/trials/<trial>.json --name <name> --label "..." --mood "..." --genres ...` (validates, never overwrites without `--force`). For a look tuned by hand: run `luau/capture_look.luau` (it copies `particles`, `fill_lights` and `budget` from the active look), save its JSON, add `label`, `genres`, `mood`, `particles` if missing and a `sky_paint` block (copy the nearest preset's), then run `python3 scripts/validate_presets.py`.
- **Custom presets live in the skill's `presets/` folder.** Reinstalling the skill replaces that folder, so the user should keep a backup.

Some extreme presets (`film_noir`, `pitch_black`, `liminal_fluorescent`, `white_fog_town`, `toybox_miniature`) show validator warnings on purpose: their values sit outside the typical ranges to get the look.

## Day/night cycle (only on request)

Never install `luau/optional/day_night.server.luau` unless the user explicitly asks for a day/night cycle. When they do:

1. Ask which preset each phase (dawn, day, dusk, night) should use, suggesting a set from [zones-and-runtime.md](references/zones-and-runtime.md).
2. Install LookPresets with those presets.
3. Add the server script to ServerScriptService and set its `PHASES` (`fast = true` makes a phase pass quicker, `lights = true` turns NightLight lamps on). Add `luau/client/look_director.client.luau`.
4. Make one sky per phase with `python3 scripts/make_sky.py <preset> --out look/sky/<preset> --no-glow`, upload the faces (with the user's go-ahead), and put a Sky named after each preset in `ReplicatedStorage.LookSkies`. Roblox's own sun moves through the day, while a painted glow can't.
5. Tag street lamps and windows that should glow at night with `NightLight`. Fill lights placed at night are tagged automatically.

## Undo and restore

- **Back to the original look:** `luau/restore_look.luau` with the snapshot's `NAME`. It's exact: it puts back the saved effects, sky, clouds, fill lights and LookPresets module, removes the look's own `Look…` effects, and restores every value. The game's other effects stay. If the snapshot couldn't copy something, it refuses and says why (`FORCE = true` restores the rest anyway). Safe to run twice. Studio's version history (from the user's save) is the second net.
- **Undo a single pass:** paste that pass's printed `old` JSON into apply_look as `REVERT_JSON = [[<old JSON>]]`. It restores the values, removes the effects that pass created, and restores the active look. sun_search results undo the same way.
- **Added by hand, removed by hand:** client scripts, LookZones and LookSkies aren't part of the snapshot.
- When the user is done, offer to delete the snapshot (`DELETE_SNAPSHOT = true`). It sits in ServerStorage and does nothing in game.

## Budgets

| Budget | Shadow-casting lights | Fill lights | Depth of field | Particles per second |
| --- | --- | --- | --- | --- |
| mobile_first | about 4 | 20 | off | under 40 |
| balanced | about 10 | 40 | optional | under 120 |
| pc_high | about 24 | 60 | on | under 300 |

Glow comes cheaply from emissive or neon materials plus bloom. Keep `Shadows` off on decorative lights.

## Tests

`python3 tests/run_tests.py` checks the presets, the compiler, skies, stats, trial recipes and the Luau files' structure. Run it after editing presets or scripts. It can't run Luau; Studio is the only place that proves the scripts.

## What Roblox can't do

Reflections show only the sky. There's no volumetric light (sun rays and particles fake it), no bounce light (fill lights fake it), and no contact shadows (the add-on bakes them). Say so when asked for these, and offer the fake.


