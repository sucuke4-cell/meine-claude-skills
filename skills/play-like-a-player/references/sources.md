# Where the rules come from

Looked up on 2026-12-29. **F** = fact or guideline in the source, **O** = opinion of one author or studio, **C** = our own conclusion or measurement. Most pages were read through a tool that shortens them: open the page before you quote a sentence.

## Testing with players
- Play as five extreme types (careful, all-in, random, wanderer, masher). O, unity.com/blog/how-to-playtest-your-first-video-game
- How bad is it? Start at "low", one step up for every yes: Is it needed to go on? Did somebody have to help? Does it happen again next time? Three times yes = repair first. O, gamesuserresearch.com/find-usability-issues-in-games-with-playtests
- Two testers already help; six for each kind of player is better, children counted alone. O, gamesuserresearch.com/how-many-players-do-i-need-for-a-playtest
- Average numbers hide the extremes: read the worst runs. F, Valve GDC 2009 slides on playtesting
- Most players press something within ten seconds; a hint comes right after that. F, create.roblox.com/docs/production/game-design/onboarding-techniques
- First fun within five minutes. F, create.roblox.com/docs/production/analytics/retention

## Boss fight
- Warning 1 to 1.5 s feels right, over 2 s players start to count. O, gamedeveloper.com "Boss design: tips from a combat designer"
- Children of 9 to 12 need about 0.5 s to choose between two sides (F, PMC6805945), 0.75 to 0.9 s to notice a circle at the edge of the view (F, Frontiers fnhum.2022.967081). These are averages. So under 1.0 s is suspect for our players (C).
- Every skill of the player needs an attack that asks for it: make a table. O, gamedeveloper.com "Boss battle design and structure"
- The gap to hit back must be long enough for one whole burst, without the walk to the boss. O (first source above) and C
- Two attacks may not share arm movement or sound. O, same source
- A third death at the same boss is a warning. O, gamedeveloper.com "Rule of 3 deaths in a boss fight"
- Hits from somebody outside the picture: forbid, make rare, or announce. O, signalsandlight.substack.com

## Camera, picture, feeling
- Roblox moves the camera near when a part with transparency under 0.25 is between it and the figure; the mode "Invisicam" makes the part see-through instead. F, create.roblox.com/docs/workspace/camera
- Large enemies are a known camera problem: go farther back, make things see-through. O, gamedeveloper.com, record of third-person camera problems
- Do not take the camera away while the player aims, do not change the view angle fast. O, John Nesky's camera talk
- Contrast 4.5 to 1 for text, 3 to 1 for large text. F, Xbox accessibility guideline 102. Never colour alone. F, 103. Text at least 18 px on PC. F, 101. Buttons 9 mm (Google) to 15 mm (Xbox). F, 107. Automatic camera and shaking can be switched off. F, 117. Not more than three flashes a second over a fifth of the picture. F, 118. Never promise "safe for epilepsy".
- Medium effects are better than none and better than extreme ones. F, study by improbable.com on an action game
- A stop at a hit stays short; for many small shots nearly none. O, Sakurai, and C

## Roblox code
- Equal frame priorities run in any order: camera 200, figure 300. List all of them. F, Enum.RenderPriority, RunService
- `CharacterAdded` comes before the figure stands in the world. F, Player reference
- A changed attribute may arrive before or after a message. Send what is needed inside the message. F, scripting/attributes and C
- Never `InvokeClient`: a player who does not answer stops the server thread. F, scripting/events/remote
- Pieces that are streamed out hang at nil and come back, changes made only on the client can be lost. F, workspace/streaming
- `CanQuery = false` works only when `CanCollide` is off. F, BasePart reference
- Time shared by server and client: `workspace:GetServerTimeNow()`. F, Workspace reference
- NaN has the type "number". Check type, range, place, right and speed of every message on the server. F, scripting/security
- Saving: one order per key, a lock against two servers, and when loading failed never save. F, cloud-services/data-stores
- Purchases: look up the receipt, give, note, save, only then "granted". F, MarketplaceService reference

## Methods
- Random player with a seed: same seed, same events. F, Android "monkey"; O, gamesfromwithin.com (found large bugs quickly)
- Rules that must hold after every step. F, hypothesis.readthedocs.io, stateful tests
- Never a plain wait in a test, wait for an event with a limit; and playing by hand stays necessary: automatic tests found about half of the critical bugs. O, Riot Games 2016
- Failing test before the repair, so the bug cannot come back. O, Rare (Sea of Thieves) and C
- "It has failed, why?" before building. F, pre-mortem
- What was the change that broke it? Halve the list of versions: 675 versions need about ten steps. F, git bisect
- After a bad bug: all causes, no blame, what prevents it. F, sre.google postmortem chapter

## Tools in Studio
Device view, Network Simulator (3G preset), several clients by script (StudioTestService), simulated input (VirtualInput), MicroProfiler, error report "new errors since". F, create.roblox.com/docs/studio

## Not found, so measured by ourselves (C)
Share of waiting time, number of attacks per boss, safe turning speed of a camera on a flat screen, when a big thing must turn to glass. Our numbers: waiting under 25 %, dead button under 20 %, boss outside the picture under 5 %, camera at most 125 degrees a second by itself.
