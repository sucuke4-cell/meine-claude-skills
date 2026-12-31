---
name: hud-lupe
description: "Finds the mistakes on a game screen that a player sees at first sight, BEFORE the user sees them: icons on top of each other, spread out, in the wrong corner, under a thumb, off the screen, words too small or cut. Fills the screen with everything at once, measures it on six devices (small phone, phone, phone with a notch, two tablets, PC) and proves with built-in faults that the checker works. Use after EVERY change to a HUD, buttons, icons, boosts, pills or menus in a Roblox game, before any picture of it is shown, and for 'das liegt aufeinander', 'zu weit auseinander', 'nicht unten links', 'am Handy sieht das komisch aus', 'keine Fehler mehr'."
---

# HUD-Lupe: nobody sees a crooked screen before we do

Made on 2026-12-30. The user saw a phone picture with a present lying on the boosts and the boosts spread over a third of the screen: "sowas darf nicht passieren". All code tests were green. They never look at the picture.

## Order (never skip a step)
1. **Read the wish as a place.** "Bottom left" means the real corner, on every device, phones too. Never move it because it seems better: if something is in the way, make the thing smaller, or ask. (30.12.2026: I put the boosts beside the thumb stick instead and only mentioned it. The user had to say it a third time.)
2. **Fullest screen.** `_G.hudFull()`: all boosts, friends, weather, present, longest numbers. Two rains at the same time make the weather sign its widest: put a small LocalScript into StarterPlayerScripts that calls `RainUI.setStatus` every frame (a `require` from the command side gets its own copy and changes nothing on the screen). To open windows and show messages on the real screen: `Games/RainCatcher/tools/studio/window_remote.luau` in the vault. Also look at the other places with their own signs (Cloud Garden). Then the emptiest: a new player with one boost. A half-full test hides the faults.
3. **Measure on six devices** with `scripts/hud_check.luau`: `iphone_7`, `samsung_galaxy_a06`, `iphone_17_pro`, `ipad_10th_generation`, `samsung_galaxy_tab_a9`, then PC (`StopSimulationAsync`). Switch only while play is stopped. About 35 s per device.
4. **Proof.** `_G.hudProof()` once per change of the checker: eleven faults are built in, all eleven must be found. It refuses to run while a real fault is there: a real one would make every built-in one look "found".
   **Compare the devices:** `_G.hudNumbers("name")` on each, all lines into one file, `python3 scripts/compare_devices.py file`. Its `--proof` holds the four faults the user really found.
5. **Skill `eigene-augen`:** guide lines, enlarged regions and a fresh reviewer who knows nothing. And **look at every picture yourself**, at full size, corner by corner: top left, bottom left, bottom middle, right side. Ask: What would a stranger ask "what is that?" about? Is one group one group? Does anything touch?
6. **Seen something the checker did not say? First teach the checker, then repair.** That is how the knob of the Auto button got into it.
   **Windows too:** `_G.hudWindows()` opens twelve windows and measures if each stands in the middle (needs `window_remote.luau`; about 20 s). Five windows of Rain Catcher stood too far right until a fresh reviewer saw it (31.12.2026).
7. `_G.hudHome()` before play stops. Delete the test module before saving.
8. **Only finished pictures go to the user.** A picture from the middle of the work is named "before" or not shown.

## What it measures
| Fault | Limit |
|---|---|
| two things on each other, with words and knobs that lean out | more than 2 px |
| off the screen | more than 2 px |
| under a thumb: Roblox' real stick and jump button | more than 2 px (icons of the corner row: up to 60 % of their height at the stick's lower edge) |
| group of icons in the wrong corner | more than 4 % of the width beside it, or more than 5 % of the height free under it |
| group spread out | wider than 32 % of the screen, or a hole over 30 % of one icon |
| empty strip on the left (coins, goal, status) or on the right (menu buttons) | more than 4 % of the width from the real edge |
| water bar beside the middle | more than 1 % of the width |
| empty strip under the water bar | more than 7 % of the height |
| words | under 9 points, or wider than their place |

The limits are our own. They fit Rain Catcher and are a start for other games.

## Another game
The file looks for a ScreenGui part called `RainHUD`, a group `Boosts` with children `Boost_<id>`, and an admin remote with `backup` and `restore`. Change those names at the top and the filling in `hudFull`. The measuring stays.

## Rules that came out of it
- Phones: under Roblox' stick there is a free strip about 45 px high, left of the bottom bar. One low row of small icons with the number on the picture fits there; taps go through to the stick. Many at once: smaller icons, and the whole bar gets a little smaller. **It never leaves the middle** (30.12.2026: I had pushed it aside, the user saw it at once).
- Place a group relative to a neighbour that is really there (the Auto button), not with a fixed number of pixels from the edge.
- **Measure from the real glass, not from the safe area.** Phones with a camera hole keep about 62 px free on the left. The whole left side hung on that strip and the checker measured from the same wrong edge, so it said OK. The user had to circle it in red. The backdrop layer (`ScreenInsets.None`) knows the real edge. The user wants the edge; on a real phone the round corner or the camera may cover a little, so say that.
- **Phones show at most four boosts**, the ones with a clock first, the rest as "+N" (label `More`); tablets and PC show all (user, 31.12.2026). Seven small ones could not be read.
- Compare the devices with each other: if one phone looks tidy and the next has an empty strip, that is a fault.
- **After moving a button, tap it.** On phones with a camera hole the test click of Studio (`user_mouse_input`) lands beside the target: add `gui.AbsolutePosition.X - backdrop.AbsolutePosition.X` to x and leave y as it is. Check with `UserInputService.InputBegan` where it landed before calling a button broken.
- Small numbers on a bright ground: a dark glass plate behind the row. Between two groups leave a gap you can see, count parts that lean out (lever).
- Never one icon alone in a new row: make them a little smaller.
- Icons of one group: gap at most a third of an icon. Boxes exactly as wide as the step.
- Wait a moment before measuring: the game may put things back twice a second.

## What it does not see
Ugly colours, bad contrast on a bright background, windows (they have their own test), a real finger on real glass. For looks: `game-ui-design`. For the whole game: `play-like-a-player`.
