# Zones, events and changing looks in game

apply_look.luau runs while editing in Studio and is saved with the place. To change the look while people play, use `luau/client/look_director.client.luau`. Each player's screen blends on its own, which also means different players can see different looks.

When a player joins, the director records the place's own look once: every value it might change, which effects exist, and the sky. It then picks the look in this order:

1. a zone the camera is inside
2. an event look: the Lighting attribute `EventLook`
3. the day/night cycle's current phase, if the optional cycle script runs
4. the LookZones `DefaultPreset` attribute
5. the place's own look, exactly as recorded at join

With none of 1–4 present it changes nothing, so it's safe to include. If a zone, event or phase names a preset that isn't in LookPresets, the director keeps the current look and warns once in the output.

## Zones (lobby, arena, dungeon, shop)

1. Install every preset the game will use (`python3 scripts/preset_to_luau.py <names> ... --installer`). The installer replaces the whole module, so list them all. They live in `ReplicatedStorage.LookPresets`, which clients can read.
2. Create `workspace.LookZones`, a Folder or a Model, holding invisible boxes: `Anchored` on, `CanCollide`, `CanQuery`, `CanTouch` and `CastShadow` off, `Transparency` 1. Give each box a string attribute `LookPreset` and, where boxes overlap, a number attribute `Priority`. Higher wins; on a tie, the box whose name comes first alphabetically wins.
3. With `StreamingEnabled`, use a Model and set its `ModelStreamingMode` to `Persistent`, in Properties or from a server Script (never a LocalScript), so every zone exists on every client. The director waits up to 5 seconds for it at join.
4. On LookZones, optionally set `DefaultPreset` (the look outside every zone) and `BlendSeconds` (default 2). Without `DefaultPreset`, leaving a zone blends back to the place's own look, including its sky and fog.
5. Add `luau/client/look_director.client.luau` as a LocalScript in StarterPlayerScripts.
6. For a different sky per zone, put Sky objects named after presets in `ReplicatedStorage.LookSkies`. They swap instantly when a zone starts, because sky faces can't blend. The place's own sky is kept aside and comes back when a look without its own sky is active.

Numbers, colors and vectors tween smoothly, and ClockTime goes the short way around midnight. Switches turn on at the start of a blend and off at the end, and a newer blend cancels an older one's pending switches. An effect the place didn't have takes its preset values at once, so it doesn't flash from engine defaults. The director sets Lighting's `ActiveLook` attribute, and ambient_particles.client.luau follows it, so the air changes with the zone.

## Events and seasons

Install the event preset (for example `halloween_spooky`) alongside the others. For a whole-game event, a server script sets the Lighting attribute `EventLook` to the event preset. Every client blends to it, even while a day/night cycle runs. Zones still win inside their boxes. To end the event, clear the attribute (`Lighting:SetAttribute("EventLook", nil)`).

## Day/night cycle (optional, only when asked)

Add this only when the user asks for a day/night cycle. `luau/optional/day_night.server.luau` goes in ServerScriptService. It moves the time of day for everyone, and the director on each client blends to each phase's look.

- `PHASES`: a start hour and a preset for each phase, for example dawn at 5.5, day at 7.5, dusk at 17.5 and night at 19.5. Flags per phase: `fast = true` makes that phase pass `NIGHT_SPEED` times quicker, and `lights = true` turns lights tagged `NightLight` on during it.
- `DAY_MINUTES` is the real minutes for a full 24 in-game hours. `START_TIME` sets the starting hour, and `LATITUDE` fixes the sun's path (nil keeps the place's own).
- `BLEND_SECONDS` is how long each phase change blends on clients (default 20).
- Control it with Lighting attributes on the server: `CyclePaused = true` freezes the clock (events, cutscenes), and `CycleTime = 6.5` jumps to that hour once.
- The script sets `CycleRunning` on Lighting, so clients leave ClockTime and GeographicLatitude to the server and only blend everything else.
- Zones keep their own look through the cycle, which suits interiors and dungeons. The sun still moves inside them, because the clock belongs to the cycle.
- Fill lights placed at night are tagged `NightLight` automatically, so the cycle turns them off by day.
- Give each phase its own sky in `ReplicatedStorage.LookSkies`, made with `python3 scripts/make_sky.py <preset> --out look/sky/<preset> --no-glow`. Roblox's own sun moves through the day, while a painted glow stays where it was painted.

Suggested phase sets. Every preset in a set uses the Realistic lighting style, so nothing snaps between phases:

| Game | Dawn | Day | Dusk | Night |
| --- | --- | --- | --- | --- |
| Brainrot | `synthwave_sunset` | `brainrot_pop` | `synthwave_sunset` | `brainrot_neon` |
| Realistic | `dawn_mist` | `clear_day_real` | `golden_hour_real` | `clear_night_real` |
| Fantasy MMO | `high_fantasy` | `high_fantasy` | `eternal_dusk` | `dark_fantasy_moonlit` |
| Cozy | `cozy_autumn` | `clear_day_real` | `cozy_autumn` | `clear_night_real` |

## Performance

Blending is a handful of tweens on one client. Zone checks run 4 times a second against box parts, which is cheap for dozens of zones. The cycle updates ClockTime 10 times a second on the server. `LightingStyle` can't blend, so it switches at once; keep zone and phase presets on the same style when you can, and screenshot the switch if they differ.
