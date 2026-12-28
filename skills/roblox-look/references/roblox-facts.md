# Roblox facts this skill relies on

Checked against Roblox's creator docs repository (github.com/Roblox/creator-docs, 25 Nov 2026). If Studio disagrees, trust Studio, read the current page with the MCP `http_get` tool, and update this file.

## Lighting

- `LightingStyle`: `Realistic` ("the most advanced and realistic lighting and shadows Roblox can deliver") or `Soft` (flat, retro, softer). The shadow path also depends on `PrioritizeLightingQuality`. The older `Technology` property is deprecated and Studio-only, so don't set it.
- `EnvironmentDiffuseScale` and `EnvironmentSpecularScale` default to **0**. Raising them lets surfaces take the sky's color and gives shine something to reflect. The docs advise lowering `Ambient` and `OutdoorAmbient` when diffuse goes up.
- `ShadowSoftness` defaults to **0.2**; lower is crisper. It only applies in the `Realistic` style; `Soft` ignores it, and the validator warns when a Soft preset sets it.
- `ExposureCompensation` runs from −5 to 5 in stops (1 is twice as bright).
- `Ambient` defaults to black and `OutdoorAmbient` to 127, 127, 127. They set the color of shade indoors and outdoors. Outdoors, the shade you actually see is the brighter of the two in each color channel, so to darken it, lower both.
- `ColorShift_Top` tints light on surfaces facing the sun or moon. `ColorShift_Bottom` tints surfaces facing away.
- `ClockTime` plus `GeographicLatitude` replace a date. Latitude moves the sun and moon (and sets the season) without changing ClockTime.
- `Lighting:GetSunDirection()` and `Lighting:GetMoonDirection()` return directions from the origin, and keep pointing below the horizon after setting.

## Sky and clouds

- Six faces: `SkyboxBk`, `SkyboxDn`, `SkyboxFt`, `SkyboxLf`, `SkyboxRt`, `SkyboxUp`, which must be seamless with their neighbors. The docs don't say which way each face image is turned, so calibrate once (sky-and-matching.md).
- `SkyboxOrientation` (degrees, Y first) rotates the faces cheaply, but not the sun, moon and stars, and not reflections seen indoors.
- `SunAngularSize` defaults to 21 (0–60), and 0 hides the sun. `MoonAngularSize` and `StarCount` work the same way. `CelestialBodiesShown = false` hides all three.
- Dynamic 3D clouds are a `Clouds` object under `Workspace.Terrain` (`Enabled`, `Cover` 0–1, `Density`, `Color`). Wind moves them.

## Atmosphere and effects

- `Atmosphere`: `Density`, `Offset`, `Color`, `Decay`, `Glare`, `Haze`. Fog properties on Lighting are hidden while an Atmosphere exists.
- PostEffects in Lighting, each with `Enabled`:
  - `BloomEffect`: `Intensity`, `Size`, `Threshold`. Threshold 1 blooms only pure white.
  - `SunRaysEffect`: `Intensity`, `Spread` (keep in 0–1).
  - `ColorCorrectionEffect`: `Brightness` (−1 to 1), `Contrast`, `Saturation`, `TintColor` (multiplies).
  - `ColorGradingEffect`: `TonemapperPreset`, either `Default` or `Retro` (Roblox's pre-2019 tone curve, for a classic look).
  - `DepthOfFieldEffect`: `FarIntensity`, `NearIntensity`, `FocusDistance`, `InFocusRadius` (studs). Studio clamps `FocusDistance` to 200 and `InFocusRadius` to 50; the docs don't list those limits. It only draws on higher graphics levels.
- `Workspace.GlobalWind` moves terrain grass, dynamic clouds and particles. Particles follow it only with `WindAffectsDrag = true` and `Drag` above 0.
- `Terrain.Decoration` turns on animated grass on the Grass terrain material. `GrassLength` runs 0.1–1.
- `ParticleEmitter.Squash` above 0 stretches particles vertically (rain uses that with `Orientation = VelocityParallel`).

## Lights

- `Light.Shadows` makes a light cast shadows. It's the main cost, so set it false explicitly on fill and decorative lights.
- `SurfaceGui.Brightness` scales a GUI's light only when `LightInfluence` is 0. Use that for glowing screens and signs.

## Who can set what

- Everything this skill sets can be changed in the Edit datamodel. Lighting, effects, wind and grass can also change from a LocalScript at runtime; that's how zones work.
- `Workspace.StreamingEnabled` isn't scriptable; set it in Studio's Properties.
- `Model.ModelStreamingMode` can be set in Properties or from a server Script, never from a LocalScript.
- SurfaceAppearance and MaterialVariant texture maps need plugin-level access. `execute_luau` in the Edit datamodel can write them (checked in Studio 2026-11-30; the roblox-detail add-on covers this).

## Uploading images (sky faces)

- Upload as asset type **`Image`**, not `Decal`. A Decal upload creates a separate image, and texture properties need that image's ID.
- Through the Studio MCP server: `open_cloud_invoke` with `POST /assets/v1/assets` (multipart, files from a folder the user approved under MCP Permissions › Upload folders). Then poll `GET /assets/v1/operations/{id}` until done, and use `rbxassetid://<assetId>`.
- Needs a game that's been published to Roblox; an unpublished place can't upload. It also needs MCP Permissions with asset read and write, and the folder approved under Upload folders. Without those permissions, ask the user to bulk-import the folder in the Asset Manager, and find the IDs with `search_asset`.
- Uploads are permanent and moderated, so ask before each one.

## Studio MCP server

Built into Studio. Tools used here: `execute_luau` (Edit, Client or Server datamodel), `screen_capture` (optional camera position and look-at; can record video during a playtest), `inspect_instance`, `search_game_tree`, `get_console_output`, `start_stop_play`, `save_place` (never publishes), `search_asset`, and `open_cloud_invoke` after the user grants scopes. Every call takes a `studio_id` from `list_roblox_studios`.
