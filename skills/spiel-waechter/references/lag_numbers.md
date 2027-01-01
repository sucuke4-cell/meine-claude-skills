# Lag numbers of Rain Catcher (compare before saying "it runs smoothly")

Measured with `Games/RainCatcher/tools/studio/lag_check.luau` in Studio on the user's laptop. Client and server run in ONE program there, so 19 ms is the floor of this laptop, not of a phone. Compare only with this table.

| Date, version | View | Where | median | 1 of 100 | longest | instances | memory |
|---|---|---|---|---|---|---|---|
| 2026-12-31, 161 | iPhone 7 | town, standing | 18.9 ms | 22.7 | 32.7 | 21,571 | 6.1 GB (all of Studio) |
| 2026-12-31, 161 | iPhone 7 | town, in the rain | 18.9 ms | 22.6 | 25.3 | 24,031 | 6.2 GB |
| 2026-12-31, 161 | iPhone 7 | fight with the Drencher, shooting | 19.1 ms | 24.0 | 52.1 | 24,121 | 5.7 GB |
| 2026-12-31, 161 | server | one player in the rain | 19.0 ms | 24.0 | 43.3 | 50,335 | |

Windows, second time: 22 to 55 ms, Diary 78 ms. After opening twelve windows twice: 23,277 and again 23,277 instances = no leak.
Sent to everybody per second, one player in the rain: Mine 1.1 x, Water 3.9 x, Worth 3.9 x, together about 135 bytes.

## Causes found (2026-12-31), look for the same kind again
| Seen | How found | Repair |
|---|---|---|
| The whole screen was worked out again for every drop (about 50 JSON texts, up to 10 times a second; 0.22 ms on the laptop) | reader follows every attribute signal to its end | water draws only the tank; `LiveKit.json` keeps the table until the text changes |
| Every tap sent the whole save (28 values) | list of what a remote handler does | a tap sends two numbers, the rest comes with the tick |
| Far players and those behind the camera moved at full rate on phones | asked for each loop: is there a phone branch, a distance? | every third picture with the summed time |
| Things nobody sees kept moving (tank during a fight) | asked: what stays on while hidden? | the loop returns when hidden |
| A bar written every picture though news come ten times a second | compare the rate of the news with the rate of the drawing | drawn when news can be there |
## 2027-01-01, version 177 (nothing else running, iPhone 7 view, Studio)
| Where | Pictures per second | Draw calls |
|---|---|---|
| town, looking at the square | 50 to 52, steady | 704 |
| Frost Peak / Splash Carnival | 59 to 60 | not read / 257 |

The town is slower because of the scenery: all of Storm Coast is in view behind it. Signs, lights, shadows, the duck tour: each switched off, no clear gain. Not repaired (a question of the look, for the user).
Windows, both rounds: median 17 to 21 ms, longest 81 ms (Boosts), no leak (35,278 and 35,278 instances).
Boss fights, PC view: median 22 to 27 ms; repeated without load Drencher p99 35.8, Monsoon Queen p99 33.6. With checks or screenshots running beside them p99 went to 60 to 72: never compare such numbers.
