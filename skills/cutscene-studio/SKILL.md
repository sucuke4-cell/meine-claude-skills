---
name: cutscene-studio
description: "Our OWN cutscene workshop for Roblox: one small file per scene (people, camera shots, slow motion, effects, sounds, light), storyboard, mistake checker, finished film with sound without Studio, and a test place to open. No advertising, no foreign code. Use for 'cutscene', 'Zwischensequenz', 'Szene mit Figuren', 'Boss-Auftritt', 'Intro', 'epische Szene', 'mach mir einen Film fürs Spiel', 'Kampfszene in Roblox', or when an effect or aura shall be shown in a film."
---
# Cutscene Studio

Kit: `roblox/cutscene-studio/` (read its `README.md`: all words of a scene file). It stands on our kits `scene-kit` (clock, light, skip), `move-kit` (figures, shapes, effects, sounds) and, if wanted, `vfx-kit` (auras).
Examples: `scenes/MoonCatch.luau` (a story with humor, 30 s), `scenes/StarTide.luau` (shows an aura, 15 s).

## Which skill
- People who walk, act, grab, plus effects and sound: **this one**.
- Only a camera flight or an unlock moment without actors: `roblox-scene-kit`.
- A film for the channel without Roblox: `film-scene-kit`, `film-director`.

## Rules
1. **No advertising. Ever.** No Discord, no links, no "made by", no foreign names or logos: not in the scene, not in object names, descriptions, console texts or the final message. A credit only where a licence demands it, and then in the README, not in the picture. `check` looks for it.
2. **Own ideas and own code.** Do not take scenes, choreographies or lines from packages of others. Craft (timing, camera, weight) may be learned.
3. Ask about humor before a new story. Show the storyboard first, build the film after the OK (not needed when the user already said yes to the scene).
4. Texts in the game are English. No red blood, no Roblox logos.
5. The server decides when a scene starts and what the player gets. A skip must never cost him anything.

## Way of working
```bash
cd roblox/cutscene-studio; export LUAU=<luau> SOUNDS=<folder of move-kit/tools/sounds.py>
python3 tools/studio.py new    BridgeFall            # a small scene that already runs
python3 tools/studio.py board  BridgeFall board.jpg  # three pictures of every shot
python3 tools/studio.py check  BridgeFall            # camera, rhythm, silence, sound, advertising
python3 tools/studio.py test   BridgeFall            # to the end, skipped, stopped: nothing stays behind
python3 tools/studio.py still  BridgeFall s.jpg 3.2,4.1 --size 960x540
python3 tools/studio.py film   BridgeFall film.mp4   # about 25 s of computing per second of film: in the background
python3 tools/studio.py place  BridgeFall            # out/BridgeFall.rbxlx, open in Studio, press Play
```
1. **One sentence first:** what happens, what does the player feel? Then name the moments in seconds in one line (`local STOP, HIT, END = ...`) and hang everything on these names.
2. **Bodies before effects.** Every blow has a preparation (0.3 to 0.6 s against the direction), a fast strike, a reaction, a rest. Hips lead, arms follow.
3. **Camera:** change size and angle at every cut. One idea per shot. Show how big something is by putting the small person next to it.
4. **Weight** comes from: silence before the blow, slow motion after it (not before), ground that answers, light that changes, a body that gives way.
5. **Look at every shot at full size** with `detail-lupe`: faces, hands on things, feet on the floor, effects cut off by the ground.
6. An effect that sits on a person: `effects = { { at = 1.2, to = 13, name = "StarTideAura", who = "hero" } }`.

## Learned here
- A beam may only be bent smoothly if its pieces share the same edge and direction at the joint. Otherwise dark hairlines appear.
- `FaceCamera` ribbons fold into a hard line where they run towards the camera. A ribbon round a body stands better like the wall of a bowl (`FaceCamera = false`, width half up, half outward).
- Flat pictures on the floor: all on ONE height, order only with `ZOffset` (0.01 to 0.05). Different heights draw a light line round the shoes.
- An umbrella of beams closes without gaps when both `CurveSize` values move the cloth outward by a third of the radius each.
- A pose word that nobody reads is silent. After writing a gesture look at a still of it.

## Honest state (2026-12-28)
Checked with an imitation of Roblox (types, compile, played to the end, skipped, stopped). **Never opened in Studio, not on a phone.** Films come from our preview; light in Roblox looks plainer. Until the pictures are uploaded, simpler ones stand in.
