# SceneKit

Cutscenes for any Roblox game, driven by one clock. How to use it: `skills/roblox-scene-kit/SKILL.md`.

- `src/SceneKit/`: `Scene` (clock, camera, cues, skip), `Look` (light), `Pool` (parts), `Tracks` (animations), `Check` (finds mistakes), `Ease` (curves).
- `demo/SkyGate.luau`: 11 s example without uploads. `demo/Stage.luau`: grass and a hero, only for the storyboard.
- `tools/`: `run.py` (test, check, dump), `storyboard.py` (pictures).

The tests use the Roblox stand-in of `roblox/vfx-kit`. Not tested in Roblox Studio yet.
