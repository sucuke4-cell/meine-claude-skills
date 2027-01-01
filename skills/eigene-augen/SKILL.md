---
name: eigene-augen
description: "Own eyes: finds what is wrong in a picture BEFORE the user sees it. Lays guide lines over every picture, enlarges every region, compares the variants with each other and lets a FRESH reviewer, who does not know the builder's opinion, hunt for faults; everything found is repaired and looked at again. For everything that MOVES it looks like a person who plays: every moment enlarged, one thing followed at a time (weapon in the hand, feet, hit, warning, light, own figure, words). Use before EVERY picture, screen, HUD, menu, map, model or film frame that goes to the user, for every fight, boss, attack and animation, and when the user says 'wie hast du das nicht gesehen', 'du sollst Augen haben', 'selber erkennen', 'es ist nicht in der Mitte', 'das stört', 'die Waffe rutscht aus der Hand', 'wie ein Mensch schauen', 'auf jedes kleine Detail achten', 'ich erwarte Qualität' or circles something in a picture."
---

# Eigene Augen: the fault is found here, not by the user

Made on 2026-12-30. The user had to circle four plain faults in a row on pictures I had "looked at": boosts in the wrong place, an empty strip on the left, a water bar beside the middle, an empty strip under it. All tests were green each time.

**Why I missed them.** I looked for the thing I had just repaired and stopped when it was right. My checker measured with the same wrong idea as the code. And I knew why the bar stood to the right (I had moved it), so it looked "correct" to me. The user has no such reason, only eyes.

**The one rule: nobody approves their own picture.** The builder looks, then somebody who does not know the reasons looks, and only then the user.

## Does it move? Then first `references/mensch.md`
Fights, attacks, animations, effects and films: read `references/mensch.md` and go through its seven steps and its whole list. Still pictures and one picture per second hide exactly what a player sees: a weapon that slides, a foot that slips, a thing that pops. Tool: `scripts/film_augen.py` (`shown`, `sheet`, `jumps`, `pale`, `blind`).

## Order (every step, every time)
1. **Prepare.** `python3 scripts/augen.py out name=picture.jpg ...` makes for each picture `_lines` (red = exact middle, yellow = thirds, green = 3 % edge), `_parts` (six regions enlarged) and one `all.jpg` (everything under each other).
2. **Measure.** For a game screen: skill `hud-lupe` on every device, then `hud-lupe/scripts/compare_devices.py`. The same thing must have the same distance to the edge on every device.
3. **Look yourself**, at every file, with the eight questions below. Write an answer per picture. "Looks good" is not an answer.
4. **Fresh eyes.** Start a new agent (no fork: a fork knows the excuses). Give it the folder, what kind of screen it is, what cannot be changed, and the eight questions. **Never** tell it what was repaired, what you think or what the user complained about. It lists faults with place, pixels, repair and severity A/B/C.
5. **Judge every line.** Check it in the picture. A and B are repaired. C is repaired if it is cheap. What stays gets a written reason, and the user is told.
6. **New pictures, back to 1.** Stop when a round has no A and no B. Only then send.
7. **A fault the user still finds** becomes a question here, a limit in a checker, and a planted fault in its proof. The same day.

## The eight questions
1. **Middle:** is everything that belongs in the middle on the red line? Things pushed aside "to make room" are a fault: make them smaller instead.
2. **Empty strips:** left, right, top, bottom. Is there a strip on one device that the others do not have?
3. **In line:** do neighbours share an edge or a middle line?
4. **Touching:** does anything touch, cover or crowd something?
5. **Gaps:** equal inside a group, larger between groups?
6. **Readable:** is every word readable at real phone size, nothing cut?
7. **Size:** is the same kind of thing equally big?
8. **Difference:** put the variants under each other. What differs without a reason?

For things that move: the list in `references/mensch.md`. For figures, effects and films add the lists of `detail-lupe`; for the feeling of a whole game `play-like-a-player`.

## Repairs may not break something else
Every one of the four faults was the side effect of the repair before. After a repair ask: **what else moved?** Look at the whole picture on every device, not only at the repaired corner. A wish such as "bottom left" or "in the middle" stays valid for all later repairs: write the wishes of the user for this screen on a list and go through it each round.

Wishes for the Rain Catcher screen: boosts tight in the real corner at the bottom left · water bar in the middle and at the bottom · no empty strip on any edge · nothing on each other · smaller rather than moved · coins, goal, weather and present small in the corner at the top left on every device, the present under the goal and never beside it (30.12.2026) · phones at most four boosts, the rest as "+N" · a message never on FIGHT! (31.12.2026).

## Is the fresh reviewer any good? Test it
Give a second agent the same words and pictures with faults the user really found, under neutral names. Done on 2026-12-30 with three old pictures: it found the bar beside the middle, the strip under it and the strips at the sides, plus new ones (boosts glued to the Auto button, present glued to the goal). Three rounds were needed until no A was left. If it does not find them, the words of the task are too weak: sharpen them before trusting its "nothing found".
Done for films on 2027-01-01 with three old boss fights and `references/mensch.md`: told nothing, it named both slipping weapons (anchor, umbrella) as the worst fault, plus the bleached light. In the newest films it also reported hands that were right (a fist sliding along a staff that stands on the floor). So: each report is enlarged at 15 pictures a second before anything is repaired.
