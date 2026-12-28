# Preset Discovery Mode

Use this whenever the user describes a feeling instead of naming a preset ("eerie but cozy swamp village", "bright summer obby but not cartoony"), and for natural-language edits like "make it colder" or "less fog". Nothing in the game changes until the user asks for screenshots, the game is restored afterward, and nothing is saved as a preset without a clear yes.

## 1. Read the description

Pull out what it says about time of day, weather, mood, color temperature, contrast, how dark it may get, genre and devices. If something important is missing (for example "how dark can it get and still be playable?"), ask one short question. Don't run an interview.

## 2. Check the existing presets first

Scan the catalog in presets.md (47 looks, including interiors like `cozy_interior` and `torchlit_dungeon`, mornings with `dawn_mist`, and `competitive_clear` for readable PvP). If one or more presets already fit, say so plainly and lead with them. A new variant is only worth making when nothing fits or the user wants something in between.

## 3. Suggest 3–5 distinct interpretations

Make them genuinely different: vary time of day, warm versus cool, fog, contrast or saturation. Don't offer five shades of one look. Each one is either an existing preset or a variant (an existing preset plus adjustments). Give each a descriptive name, never a game or studio name, and four short lines:

- **Atmosphere:** the feeling and what the air does
- **Light and shadows:** sun or moon height, how hard the shadows are, how dark shade gets
- **Palette:** the 2–3 colors that lead
- **Post-processing:** bloom, grade, depth of field, particles

Example for "eerie but cozy swamp village":
1. **Lantern bog** (`enchanted_forest` + darker, warmer, more fog): green dusk mist, warm lanterns against cool shade, soft shadows, fireflies.
2. **Grey heron morning** (`overcast_moody` + colder + more fog): pale, still, muted; nearly shadowless; slow ash-like motes.
3. **Witchlight** (`arcane_twilight` + less glow): violet dusk, deep blue shade, glowing spores.

## 4. Offer quick previews

Without Studio, `python3 scripts/preview_presets.py <names or trial .json paths> --out look/discovery/previews.png` shows each candidate's sky and palette in a few seconds. Offer that first. It's a preview of colors, not of the real lighting. Words can help too ("like a foggy harbor at dawn"), but don't present screenshots of other games as the target.

## 5. Ask before touching Studio

Ask: "Want Studio screenshots of these applied? I can use the Look Lab (a neutral test scene in a separate place) or your game." Only go on with a yes.

## 6. Make the variants and shoot them

1. **Snapshot first, always:** run `luau/snapshot_look.luau` with `NAME = "before_discovery"`. If one already exists, restore it rather than overwriting it.
2. **Write each variant** as a trial file: `python3 scripts/adjust_preset.py <base> --adjust <recipe>[:amount] ... --name <variant> --label "<Name>" --mood "<one line>"`. Trials go to `look/trials/`; presets/ is never touched.
3. **Install them for the session:** `python3 scripts/preset_to_luau.py <existing names> look/trials/<v>.json ... --out look/discovery/LookPresets.luau --installer look/discovery/install.luau`, then run the installer.
4. **For each candidate, in turn:** run `luau/restore_look.luau` with `NAME = "before_discovery"` and `KEEP_PRESETS_MODULE = true`, then `apply_look.luau` with that `PRESET` and all passes. Wait a second, then `screen_capture` from the same cameras every time (the Look Lab's saved cameras, or the project's fixed cameras in `look.json`). Save the shots as `look/discovery/<variant>__<camera>.png`.
   Restoring between candidates matters: otherwise an effect one variant turned on would leak into the next.
5. **Restore the game:** `restore_look.luau` with `NAME = "before_discovery"` and `KEEP_PRESETS_MODULE = false`. That also puts the game's own LookPresets module back, or removes the session one if the game had none.
6. **Compare:** `python3 scripts/contact_sheet.py look/discovery --out look/discovery/compare.png`, and show it with one line per variant on what to look at.

The sky stays as the game's own during the comparison, so the lighting is judged on equal terms. For the finalist, offer `make_sky.py`.

## 7. Pick, combine, refine

- **Pick:** apply that variant for real (snapshot, then the normal pass-by-pass flow in SKILL.md).
- **Combine:** `adjust_preset.py <a> --mix <b>:0.5 --name <ab>` blends two looks. Numbers and colors interpolate, and switches follow the bigger share.
- **Refine:** map the user's words to recipes (below), make `<name>_v2`, and shoot only it against the previous version with the same cameras.

## 8. Save only after approval

When the user clearly says to keep it: `python3 scripts/save_preset.py look/trials/<v>.json --name <final_name> --label "..." --mood "..." --genres ...`. It validates, refuses to overwrite, and keeps the record of what the look was based on and changed. Without that yes, trials stay in `look/trials/` and the game stays restored.

When the session is over, offer to delete the snapshot (`restore_look.luau` with `DELETE_SNAPSHOT = true`). If a new preset was saved and the game should use it, recompile and reinstall LookPresets.

## Natural-language edits

`python3 scripts/adjust_preset.py --list` prints every recipe. Common phrasing:

| The user says | Recipe |
| --- | --- |
| colder, icier, bluer / warmer, cozier, golden | `colder` / `warmer` |
| brighter / darker, dimmer | `brighter` / `darker` |
| more fog, mistier, hazier / clearer, less fog | `more_fog` / `less_fog` |
| punchier, more contrast / softer, flatter | `more_contrast` / `less_contrast`, or `punchier` |
| more colorful / muted, washed out | `more_saturated` / `less_saturated` |
| sharper or crisper shadows / softer shadows | `sharper_shadows` / `softer_shadows` |
| more dramatic shadows, moodier light | `dramatic_shadows` |
| brighter shade, less harsh | `flatter_light` |
| more glow, dreamier glow / less glow | `more_glow` / `less_glow` |
| god rays / fewer rays | `more_sun_rays` / `less_sun_rays` |
| longer shadows, lower sun / shorter shadows | `lower_sun` / `higher_sun` (the `time` pass then finds the matching clock) |
| later or earlier in the day | `later` / `earlier` |
| more or less dust, snow, sparkles | `more_particles` / `less_particles` |
| moodier / dreamier / punchier overall | `moodier` / `dreamier` / `punchier` |
| miniature, tilt-shift, toy-like blur | `tilt_shift` (depth of field: high graphics only) |
| no blur, sharper for phones or PvP | `no_depth_of_field` |

Strength: `:0.5` for "a bit", `:2` for "much". If no recipe fits, set values directly with `--set section.Field=value` and explain why. For an edit to a look that's already in a game, snapshot first, apply the trial, and show before/after from the same cameras. Keep it or restore it on the user's word.
