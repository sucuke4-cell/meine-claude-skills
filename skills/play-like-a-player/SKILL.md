---
name: play-like-a-player
description: "Find mistakes and bugs BEFORE the user sees them: play the whole thing like a real player (boss fight, mini-game, shop, window, map, cut scene, menu), film it, measure it, repair the cause, play again. Contains the full list of real bugs we had with how each was found, repaired and avoided, rules with sources, a check that nothing is left over after a fight, a random player and a junk-message test. Use before anything in a Roblox game is called finished, after every bigger change, and for 'teste alles', 'schau nach Fehlern', 'Bugs', 'spiel es mal', 'stimmt was nicht', 'was kann man verbessern', 'fühlt sich nicht gut an'."
---

> **Before showing a picture: skill `eigene-augen`** (guide lines + a fresh reviewer who does not know what was changed).

# Play it like a player

User rule (2026-12-29): "Weil du als richtiger Spieler gespielt hast, hast du selber alles erkannt." The user must never be the first one to see a mistake. Model, code and single tests were all green, and still one played fight showed eight weaknesses. **Parts that work are not a game that works.** So: whole way, real view, real tools, real numbers.

Works for every system, not only bosses. Boss work starts in `boss-monster-start`; flicker in three.js videos is `glitch-guard`; a bug you cannot explain goes through `debugging-and-error-recovery`.

This skill is round 5 of **`spiel-waechter`**, which runs by itself after every change to a game (faults, cheating, lag, bad net, playing, own eyes, honest report).

## 1. The order of work
1. **Say what the player should feel and be able to do** in three sentences. Without that nothing can be "wrong".
2. **Failed already.** Before building, imagine it is live and players hate it. Write down ten reasons. Each reason becomes a check.
3. **Play it whole**, from the first step to the last window, with the equipment a real player has at that point. No admin help, no teleport into the middle.
4. **Film it and log it.** Film at the size a player sees. Log every hit, button, attack and wait with its time.
5. **Look at the film twice.** Small sheet for the flow, then full size: at least one frame per attack or window. Once without sound, once with sound only.
6. **Fill the table in section 2.** A feeling is a hint, a number is a finding.
7. **Is it the game or the tester?** (section 4) Only then repair.
8. **Repair the cause**, look for the same mistake in all brothers (other bosses, windows, worlds), write a test that fails without the repair.
9. **Play again and put the numbers side by side.** Before and after, same place, same equipment.
10. **Section 5 tests** (nothing left over, random player, junk messages), then the "finished" list in section 8.

Do not stop at the first good run. Play it at least: as a good player, as a beginner, on every difficulty, on a phone view, lost on purpose, left in the middle.

## 2. What to measure

| Question | Measure | Bad when | Usual repair |
|---|---|---|---|
| Can I act? | share of the time with an empty tank or a dead button | over 20 % (we had 27 to 49 %) | faster refill, cheaper shot, refill for good play |
| Is every button needed? | table: player skills against attacks; uses in one normal fight | a skill no attack asks for | an attack for it, early in the order |
| Do I see all he can do? | attacks seen against all he has; same order twice? | under 70 %, or a fixed order | shuffled bag, the special one in the first three |
| Is the warning long enough? | first readable frame to the last moment that still saves me, against the time the way out takes | under 1.0 s for children, or shorter than the way out | longer sign, smaller area, one safe side |
| Is it fair? | every hit: what was it, was it announced, was there a way out, was the attacker in the picture? | one hit without a sign or without an escape | sign first, ring or gap to escape |
| Can I mix up two attacks? | all wind-ups side by side, picture and sound | two share pose, colour or sound | own pose, own sound, own colour and shape |
| Do I wait? | seconds without danger and without a chance | over 25 %, scenes that cannot be skipped the second time | shorter ways, chance to hit, skip button |
| Is one much shorter or longer? | all bosses or games in one list, same player | one is half as long as the rest | health or toughness, then test again |
| Do I always see him? | share of frames with the boss outside the picture | over 5 % (phone: 58 % before the repair) | camera follows softly, a finger always wins |
| Do I always see myself? | frames with something between camera and figure; camera distance per frame | hidden longer than 0.3 s; nearer than 8 studs | glass, farther back, higher |
| Can I read the picture? | his outline against the background, grey picture | dark on dark; only colour tells the difference | rim light, outline, shape and icon as well |
| Can I read the numbers? | contrast 4.5 to 1 for text, 3 to 1 for large text; nothing on top of it | flashing bar, badge over the number | steady bar, plate behind the text, own place |
| Do hits feel strong? | my hit beside his, same picture | mine looks older or weaker | own water effect, sound, number, short flash |
| Is it too much? | flashes per second, share of the picture covered by effects | over 3 flashes a second; ten hits a second paint him white | gather hits, cap the brightness |
| Does everything close? | section 5 | anything stays | one cleaner per fight |
| Is it smooth? | longest frame, frames per second in the worst moment | under 30 on a phone, single frames over 100 ms | fewer lights and particles, build things before the fight |

Where the numbers come from: [references/sources.md](references/sources.md). Our own limits are marked there as our own.

## 3. The bugs we really had
[references/found-bugs.md](references/found-bugs.md): what the player saw, how it was found, the cause, the repair, how to avoid it. **Read it before building and go through it again before showing.** The causes in one line each:

- Two scripts write the same thing (camera, walking speed, light). One owner per thing, the others ask.
- Something is only closed on the good way out (win), not on lose, die, walk away, scene, rejoin.
- The client draws a thing somewhere else than the server hits, or the aim still points at the old marker of an old model.
- The server sees the player late. Every window for block and dodge needs that time added.
- A test measures a part and stays green, while the whole feels wrong. Or the test is broken and nobody looks.
- Something is removed and a hidden user of it changes quietly: another move, the balance, a text, a sound.
- One picture has an order: input, Roblox' camera, our camera, aim, light. Who asks too early sees something the player does not see.
- It was only looked at on a big screen, from one side, with the best equipment, by somebody who knows what comes.

## 4. Is it the game or the tester?
A player made of code makes his own mistakes. Before you repair the game:
- He uses only what a player has: walks with his own figure, presses the real inputs, sees a sign only after a reaction time (0.25 to 0.35 s), wears what players wear there.
- He judges the **whole way**, not only its end. Ours ran through the boss because only the last step was checked.
- He keeps the distance a player keeps. Ours hugged the feet, and the camera looked broken.
- **He must not help.** Ours turned the camera to the boss by itself and hid for weeks that on a phone nobody has a free thumb for that. Whatever the tester does for free, a player has to do.
- A lost fight is no proof of a bad boss, a won one is no proof of a good one. Read the list of hits.
- A film costs frames. Judge smoothness without recording.
- Change one thing at a time, otherwise you do not know what helped.

Play as five people: the careful one, the one who only attacks, the one who presses anything, the one who walks away and looks around, the one who hammers one button. Bad when one gets stuck, is bored or wins for free.

## 5. Four tests that find what nobody plans
The first three are in `scripts/`, own code, for a running play session in Studio. Delete the test modules before saving the place.

1. **Nothing left over** (`nothing_left.luau`): picture of the state before, picture after, list of differences: camera, view angle, speed, light, open windows, running sounds, effects, see-through parts, attributes, number of pieces. Run it after **win, lose, die, die in the middle of a scene, walk away, leave in the middle of a scene, start twice**. Never put a line on an ignore list: write down which value it must have (a camera that stayed with the dead figure hid there for weeks). The only good answer is "nothing left over".
2. **The random player** (`random_player.luau`): does anything in any order and checks rules after every action (money is a real number, camera back to normal outside, a scene ends, nobody is stuck). The same seed makes the same choices, so a break can be played again. At least three seeds, two minutes each, then one long run.
3. **Junk messages** (`RandomPlayer.junk()`): send every remote nothing, NaN, endless, negative, huge text, tables, wrong objects. Good: no error in the server console, money unchanged. `typeof` says "number" for NaN, so check `x == x` too.

4. **Somebody who did not write it reads the code.** Give an independent reviewer (an agent of its own, read only) the whole change and this list of questions: what survives the end, who writes this number too, what happens on a jump, with two players, on a phone, in first person, while streaming? Our reviewer found ten real mistakes after all tests were green. Check every finding yourself before repairing.

More for a game that goes live: two players with bad net (Studio has a network simulator and can start several clients), saving that fails on purpose, rejoin during a save, a purchase confirmed twice, one hour of play with the memory before and after, and "new errors since this version" after every release.

## 6. Change or remove something
- **Before removing: search every reader**, in game, tests, tools and texts, also for the attribute and the sound. We removed a power, and a catch move that quietly read it broke.
- After removing: measure the balance again. Ours moved by a quarter.
- Go through every text the player reads. A word for something that no longer exists is a bug.
- New model: does it carry the markers the old one had (aim point, chest, attributes)? Compare what is drawn with what the server and the aim use, as numbers.
- After a repair run **all** tests, not only the one beside it, and write down which failed before you started.
- The same mistake lives in the brothers. Repair the place all of them use, not ten copies.

## 7. Phone, always
- Two thumbs: one walks, one shoots. Everything else must happen by itself or wait.
- Play in the phone view with the camera a phone player has. Check: buttons at least 9 mm, the main ones 15 mm; nothing important in the lower corners or under a thumb; text 18 px and more; the boss in the picture.
- Roblox' own phone camera follows the walking direction and turns a change of the camera back at once. Turning only the shown picture (offset on top, handed back softly, at most about 125 degrees a second) works.
- No hover, no right mouse button, no key names in the texts.

## 8. Finished means
- [ ] played whole, by a good and a weak player, each difficulty, phone view, lost, died, left in the middle
- [ ] table of section 2 filled, before and after side by side, nothing in the "bad" column
- [ ] `found-bugs.md` gone through, brothers checked
- [ ] nothing left over, random player with three seeds, junk messages, foreign reader: clean
- [ ] all tests run, files and Studio compared, test things deleted, test account put back **before** play stops
- [ ] film watched in full size by the one who built it
- [ ] new lessons written into `found-bugs.md` (one row: seen, found, cause, repair, avoid)

**Say honestly what was not tested.** A phone view is no phone, one player is no server full of players, a measured sound was not heard. Name it instead of hoping.
