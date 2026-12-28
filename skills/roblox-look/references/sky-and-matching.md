# Skies, and matching a reference

## Where the sun is

The sky's painted sun or moon has to sit where Roblox's is. After the `time` pass, read the direction in Studio with `print(game:GetService("Lighting"):GetSunDirection())` (use `GetMoonDirection()` for a night look). If you ran sun_search instead, it prints `sky_arg`, ready to paste. Always write it with an equals sign, `--sun-dir=<x,y,z>`, so a negative first number isn't read as a new option.

## Three ways to get a sky

1. **Painted from the preset (default, no image model).** Run `python3 scripts/make_sky.py <preset> --out look/sky/<preset> --sun-dir=<x,y,z>`. It computes the six faces directly from the preset's `sky_paint` block, so faces are sharp and meet exactly. It also writes `preview_pano.png` to show the user first. Change the colors, cloud style or seed in a copy of the preset to vary it. For a day/night cycle, add `--no-glow` so no sun is painted in, because Roblox's own sun moves while a painted one can't.
2. **Painted by an image model.** Use the preset's `panorama_prompt`, and add the sun or moon elevation from the time pass ("the sun in the exact center, about N degrees above the horizon"). Generate several and let the user pick. Then run `python3 scripts/pano_to_skybox.py pano.png --out look/sky/<name> --sun-dir=<x,y,z> --below-horizon fade --fix-seam 3`. Read `sky-report.json`: if the painted sun's elevation is more than 5° off, nudge ClockTime or regenerate. Use an image-generation tool, if you have one; otherwise stick to option 1.
3. **Keep the default sky.** Only for looks that are lit entirely indoors. The audit warns otherwise, because the default sky stays midday blue at every hour.

## Uploading

Ask before uploading. Each sky is six permanent assets, and Roblox moderates every image. Uploads need:

- a game that's been published to Roblox (File › Publish to Roblox), because an unpublished place can't upload;
- MCP Permissions in Studio with asset read and write turned on;
- the sky folder approved under MCP Permissions › Upload folders.

Upload the six faces with `open_cloud_invoke` as `Image` assets (not Decal), then set `SkyboxBk`, `SkyboxDn`, `SkyboxFt`, `SkyboxLf`, `SkyboxRt` and `SkyboxUp` from the report's file list. Note the asset IDs in `look.json` so the sky can be reused without uploading again.

## Orientation calibration (once per project)

Roblox doesn't document which way each face image is turned. Run `python3 scripts/pano_to_skybox.py --calibrate --out look/sky/calibration`, upload and apply it, then `screen_capture` looking front (−Z), right, back, left, straight up and straight down. Each face shows its property name with an arrow pointing to its own top. The horizon line and yellow direction lines must meet across every edge, and FRONT must sit toward −Z.

Fix anything off with `--swap-lr`, `--mirror`, `--up-rot` or `--dn-rot`. If every face reads correctly but FRONT points somewhere other than −Z, turn the whole sky with `--yaw <degrees>`. Save the switches that work in `look.json` and pass the same ones to make_sky.py and pano_to_skybox.py from then on.

## Matching a reference image

1. Pick the fixed camera closest to the reference: same kind of shot, similar subject distance, no UI on screen.
2. `python3 scripts/look_stats.py shot.png --reference ref.png` reports brightness, contrast (in stops), saturation (relative to lightness), shadow and highlight color, and clipping, then suggests:
   - **ExposureCompensation change**, in stops. Apply it first.
   - **ColorCorrection Contrast and Saturation changes**, added to the current values.
   - **TintColor**, measured on the most neutral pixels. It tends to under-shoot, which is why the loop repeats.
   - **Shade direction**: which way to move OutdoorAmbient and Ambient. The shade you see is the brighter of the two in each color channel, so lowering only one may change nothing.
3. Apply with apply_look `OVERRIDES`, capture again, and measure again. Stop when the changes get small or the user is happy, usually after 2–3 rounds. Big brightness gaps are often the sun (Brightness, time of day) rather than exposure, so check the scene's light direction against the reference too.
4. Save the result with capture_look.luau as a new preset, once the user says yes.
