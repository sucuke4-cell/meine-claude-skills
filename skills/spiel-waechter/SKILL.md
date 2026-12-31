---
name: spiel-waechter
description: "The standing guard for every game task, used WITHOUT being asked, in every session: hunts faults, broken code and bugs, attacks the game itself as a cheater and scammer and repairs every hole, checks for lag and memory leaks with numbers, plays as a normal new and advanced player with own eyes, and ends with an honest report: what I would change, what is not good, what is untested. Use at the end of ANY change to a Roblox game (feature, window, number, boss, map, sound) and when the user says 'wie immer', 'schau nach Fehlern, Bugs, Cheating, Lagging, Betrug', 'versuch selber zu cheaten', 'spiel wie ein normaler Spieler', 'was würdest du ändern'."
---

# Spiel-Wächter: the user must never have to say it again

Made on 2026-12-31. The user had written the same wish under four orders in a row: look for faults, code, bugs, cheating, try to cheat yourself, lag, scams, play as a normal player, use your eyes, tell me what you would change. His words: "ich will, dass diese Sachen überall drinnen stehen, damit jede Sitzung es automatisch macht, ohne dass ich das sage."

**So this runs by itself.** Every game task has these seven rounds, also when the order names only one small thing. The size fits the change (a new text: rounds 1, 5, 7; a new reward: all seven). A round that was left out is named in the report with its reason. Never "all fine" without a number or a picture.

It does not replace the other skills, it calls them: `play-like-a-player`, `hud-lupe`, `eigene-augen`, `detail-lupe`, for bosses `boss-motion`.

## Round 1 · Faults and code
1. All automatic tests, side by side (Rain Catcher: `bash tools/studio/check_fast.sh`). Nothing red, no new type message.
2. Each new thing gets a test of its own. Prove the test: it must be red with the old code.
3. Look for what the change left behind: search the old name, number and text in code, tests, notes and pictures.
4. Console of a real play session: no red line, no warning of ours.

## Round 2 · Attack it (cheater and scammer)
Be the cheater. Do not read only, **do it** in the server test. For everything new, and for whatever it touches:

| Attack | Question |
|---|---|
| Send any message at any time | Every remote with nothing, text, NaN, infinity, minus, tables, 100 times a second: is anything paid, does anything stop? |
| Twice at once | Two messages in the same moment, or during a waiting call: paid twice? |
| Leave and come back | Does a pause, a timer, a limit or a bad roll start anew? Is something saved twice or lost? |
| Fill, empty, change, repeat | Can a counter be filled, emptied and filled? Weakest tool for the best luck? |
| Teleport, hover, stand still | Does the server believe the place of the player? Paid without the way? |
| Two accounts, idle friends | Is somebody paid for standing there? |
| Clock | Midnight, week change, device clock |
| Luck | Can one see the roll and avoid it? Is the shown chance the real one? |
| Pay with Robux | Paid twice, paid and nothing given, odds not shown. A wheel or egg with chances: show them |
| Scams between players | Names, trades, gifts, messages: can one player trick another? |
| **The honest player** | Does the protection hurt somebody with bad internet, a slow phone, or a mistake? |

Then the pace: how many minutes to the next goal before and after, for a new and a strong player. A reward that makes everything twice as fast is a fault too.

**Holes are repaired at once,** without asking, and each gets a test. After that a **fresh agent** gets only the code and the words "find how to cheat this", never my opinion. Judge each of its findings by following the code; real ones are repaired, wrong ones named.

## Round 3 · Lag
Numbers, not feelings. Rain Catcher: `tools/studio/lag_check.luau` (client: pictures, windows, leak; server: steps, traffic). `where_time_goes.luau` names the guilty part.

| Measured | Limit |
|---|---|
| Client, middle picture time | 17.5 ms (60 a second) |
| Client, 1 of 100 | 34 ms |
| Opening a window | 100 ms, second time |
| Server step, 1 of 100 | 20 ms |
| Instances after opening all windows twice | not more than after the first time (+30) |
| One value sent to everybody | only when it changed |

Studio on the laptop never gets under about 19 ms (client and server in one program): there compare with the table of the last time. The PC is faster than a phone: compare with the last numbers in `references/lag_numbers.md` and write the new ones there. Also ask: what runs every frame, what is never cleaned up when a player leaves, what stays on while nobody sees it?

## Round 4 · Bad net
Slow and lossy connection (Studio network simulator, or the delayed remotes of the server test): double taps, late answers, leaving during a payment, coming back into a fight.

## Round 5 · Play it as a player
Skill `play-like-a-player`: once with an empty account, once with a strong one, the thing itself from start to end, with real buttons. `hud-lupe` on all six devices. Ask at every step: do I understand it without explanation? Is it fun? Do I wait? What would I tell a friend?

**A bot that plays honestly finds what readers miss.** After every new protection let a bot play the thing with real legs and jumps (example `tools/studio/climb_bot.luau`): it must win, and the protection must never catch it. On the first evening it stood on the moon without a win: the minimum time per step was longer than a good jumper needs. An old fault nobody had seen.

## Round 6 · Own eyes
Skill `eigene-augen` for every picture that goes to the user, with a fresh reviewer. No picture without it.

## Round 7 · The report (always, also when nobody asked)
Short, simple German, in this order. `python3 scripts/bericht.py message.txt` says which part is missing.
1. **Neu:** what is different now, with a picture.
2. **Fehler:** found and repaired. None found: say what was looked at.
3. **Cheaten:** what I tried, what worked, what is closed.
4. **Ruckeln:** the numbers.
5. **Was ich als Spieler ändern würde:** two to four real suggestions, best first. Only built after a yes. Think each one through first: does it fit the principle of the thing in the WHOLE game? No exception for a single umbrella, world or item (user, 2026-12-31: a potion looks the same on every umbrella); otherwise drop it or change it for all.
6. **Was nicht so gut ist:** honest, also about my own work.
7. **Nicht getestet:** e.g. real phone, several real people.
8. **Dazugelernt** and the skills used.

Never promise "no faults left". Never invent a fault to have something to say.

## A shaky test is a fault too
A test that fails one time in three hides real faults. Do not run it again until it is green: write down in the failing run who was counted and why (several runs side by side), then repair the test or the game. After that five green runs in a row.

## After tests in the real game
Bring the save back BEFORE stopping (Rain Catcher: `_G.hudHome()` or Admin "restore") and read the number. On 2026-12-31 I stopped three times without it; the backup saved it.

## What is allowed without asking
- Yes: repair faults, cheating holes, lag; write tests.
- Ask first: new designs, new rewards or prices, uploads, anything that costs money or Robux, publishing.
- Robux things last: do not suggest them before the user begins.

## A fault the user still finds
The same day: a line in `play-like-a-player/references/found-bugs.md`, a checker or a test, and a question in the round that should have found it.
