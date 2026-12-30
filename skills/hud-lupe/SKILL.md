---
name: hud-lupe
description: "Finds the mistakes on a game screen that a player sees at first sight, BEFORE the user sees them: icons on top of each other, spread out, in the wrong corner, under a thumb, off the screen, words too small or cut. Fills the screen with everything at once, measures it on six devices (small phone, phone, phone with a notch, two tablets, PC) and proves with built-in faults that the checker works. Use after EVERY change to a HUD, buttons, icons, boosts, pills or menus in a Roblox game, before any picture of it is shown, and for 'das liegt aufeinander', 'zu weit auseinander', 'nicht unten links', 'am Handy sieht das komisch aus', 'keine Fehler mehr'."
---

# HUD-Lupe: nobody sees a crooked screen before we do

Made on 2026-12-30. The user saw a phone picture with a present lying on the boosts and the boosts spread over a third of the screen: "sowas darf nicht passieren". All code tests were green. They never look at the picture.

## Order (never skip a step)
1. **Read the wish as a place.** "Bottom left" means the lowest free spot on the left, on every device. Write the place down before building. If a thumb is there, take the nearest free spot and say so.
2. **Fullest screen.** `_G.hudFull()`: all boosts, friends, weather, present, longest numbers. Then the emptiest: a new player with one boost. A half-full test hides the faults.
3. **Measure on six devices** with `scripts/hud_check.luau`: `iphone_7`, `samsung_galaxy_a06`, `iphone_17_pro`, `ipad_10th_generation`, `samsung_galaxy_tab_a9`, then PC (`StopSimulationAsync`). Switch only while play is stopped. About 35 s per device.
4. **Proof.** `_G.hudProof()` once per change of the checker: six faults are built in, all six must be found.
5. **Look at every picture yourself**, at full size, corner by corner: top left, bottom left, bottom middle, right side. Ask: What would a stranger ask "what is that?" about? Is one group one group? Does anything touch?
6. **Seen something the checker did not say? First teach the checker, then repair.** That is how the knob of the Auto button got into it.
7. `_G.hudHome()` before play stops. Delete the test module before saving.
8. **Only finished pictures go to the user.** A picture from the middle of the work is named "before" or not shown.

## What it measures
| Fault | Limit |
|---|---|
| two things on each other, with words and knobs that lean out | more than 2 px |
| off the screen | more than 2 px |
| under a thumb: Roblox' real stick and jump button | more than 2 px |
| group of icons in the wrong corner | middle right of 42 % of the width, or over 24 % of the height free under it |
| group spread out | wider than 32 % of the screen, or a hole over 30 % of one icon |
| words | under 9 points, or wider than their place |

The limits are our own. They fit Rain Catcher and are a start for other games.

## Another game
The file looks for a ScreenGui part called `RainHUD`, a group `Boosts` with children `Boost_<id>`, and an admin remote with `backup` and `restore`. Change those names at the top and the filling in `hudFull`. The measuring stays.

## Rules that came out of it
- Phones: the lower left corner belongs to the thumb. Small things stand **right of the stick on top of the bottom bar**, never over the stick in the middle of the left side.
- Place a group relative to a neighbour that is really there (the Auto button), not with a fixed number of pixels from the edge.
- Icons of one group: gap at most a third of an icon. Boxes exactly as wide as the step.
- Wait a moment before measuring: the game may put things back twice a second.

## What it does not see
Ugly colours, bad contrast on a bright background, windows (they have their own test), a real finger on real glass. For looks: `game-ui-design`. For the whole game: `play-like-a-player`.
