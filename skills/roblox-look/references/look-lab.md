# Look Lab: comparing presets on one scene

Judging presets on different maps is guesswork. The Look Lab is a fixed test scene, so every preset is shot against the same buildings, surfaces, skin tones and color chart.

## Build it

1. In Studio, make a **new Baseplate place** (File › New). Never build the lab inside a game.
2. Install the presets you want to compare: `python3 scripts/preset_to_luau.py <names> --out lab/LookPresets.luau --installer lab/install_presets.luau`, then run the installer with `execute_luau`. For a full tour, use `--all` instead of names (it can't be combined with them).
3. Run `luau/look_lab.luau` with `execute_luau`. It returns five cameras (position and look-at), which are also stored as attributes on the LookLab model.

## Tour the presets

For each preset on the shortlist:
1. Run `apply_look.luau` with `PRESET` set and all passes, including `time`.
2. Wait a second for lighting to settle, then `screen_capture` from each camera you're using, with the camera position and look-at from the lab.
3. Save the shots as `lab/<preset>__<camera>.png`.

Then run `python3 scripts/contact_sheet.py lab --out lab-compare.png` and show the grid. A shortlist of 4–8 presets with 3 cameras (wide, street, closeup) keeps it quick. All 47 presets across all five cameras is 235 captures, so only do that when asked.

The lab uses the place's default sky, so sky choice doesn't skew the comparison. The lab is a new, unpublished place, and an unpublished place can't upload images. So compare finalists without custom skies, or reuse sky asset IDs already uploaded from the published game (they're in its `look.json`). To see a new sky, open `make_sky.py`'s `preview_pano.png` instead.

## What each camera shows

| Camera | Look at |
| --- | --- |
| wide | Overall mood, shadow direction and length, fog depth, how the three buildings separate |
| street | The color chart: grays should read neutral unless the look is tinted on purpose. Also the neon sign's bloom, the glass tower, and the street lamp at night |
| interior | How dark indoors gets (Ambient) and whether the lamp pool reads |
| closeup | Skin tones (they shouldn't turn grey or green unless intended), and reflections on the chrome and gold spheres |
| horizon | How fast the atmosphere swallows the distance pillars, and the sky color |

For numbers, run `look_stats.py` on the street shots: the shadow and highlight color readings show a cast the eye can miss.
