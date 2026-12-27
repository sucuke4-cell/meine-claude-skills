# A whole boss film (45 to 70 s): order, checks and every mistake from eight films (2026-12-25)

Films: Drencher, Wreckwalker, Rime Warden, Glacier Brute, Voltara, Gulpmaw, Monsoon Queen, Captain Gumball. Movement from real recordings (`real-motion`), sound from our own words
(`sfx-designer`). Engine and scenes: private vault `Games/RainCatcher/design/bosse_v3/film/` (`<boss>_film.js`, `echt/`). Checks as commands: `roblox/vfx-kit/tools/film/boss/boss.sh`.

## 1. Order that worked
1. **Plan as a table**, one row per beat: what he wants, which attack, how the player sees it coming, how he escapes, camera, cut time, sound. First seconds empty or quiet, then the
   reveal (never the whole boss at once: foot, hand, eyes, then all), title pose, 3 to 4 attacks, **silence**, rage scene, 3 new attacks, end with a last look (an eye opens, a hat floats).
2. **Attacks grow out of the thing he is.** Gumball machine: RED LIGHT, SHELL GAME, FRYING PAN TENNIS. Ballroom queen: her skirt throws the waves. If the name fits another boss too, it is not good enough.
3. **Takes** (`<boss>_moves.py`): one recording per beat, for non-human bodies a person who plays that animal. Take borders lie **exactly** on camera cuts.
4. `boss.sh bones`: jumps only on camera cuts. `koerper_check.py` clean.
5. Hands, tentacles, weapons, then cameras, then effects, then light. After every step sheets.
6. **Whole film as 3 sheets** (`boss.sh all`, every .4 s) + 12 to 20 big frames + `boss.sh near`. Repair, repeat. Only then the big render. After it `boss.sh pop`: finds water, props or light that appear or vanish in one frame.
7. Sound from the same event times; contacts from the animation (`window.CONTACT`). Titles as JSON. Loudness about -16 LUFS, true peak under -1 dBFS.
8. Look at finished frames at 9 moments, then send.

## 2. Camera
| Seen | Reason | Repair |
|---|---|---|
| picture is one yellow wall for .3 s | the player ran through the camera | `boss.sh near` over the whole film; it finds what 1 frame per second does not show |
| camera inside a head, a mouth, a duck | place guessed | print real places (`boss.sh probe`), then set the camera |
| boss has no face in a low shot | camera under a tall figure | go back, or up to the height of the chest, look at the chin |
| posts, props, flying things before the lens | arena not known | move the thing behind the next cut, push flying pieces off the lens (`if distance < 4: skip`) |
| tiny player in a high wide shot | camera shows the place, not the story | follow him with long smoothing (mean of 9 places over 1 s) |
| title pose: player's head covers the boss | hero straight in front | camera 6 to 10 studs to the side |
| closing mouth fills the lens | fade too late | fade 4 frames earlier |
Every 1.2 to 2.5 s a new angle, change size and height, never two similar shots in a row. Wide lens (60 to 66) for size, 46 to 52 for faces and the end.

## 3. Light
- A **dark** opening still needs: one soft light on the front of the hero (the light has to move with him, else he walks past it and turns black), a rim, something behind him (moon, stars, mist). Flat blue behind a gate looks unfinished.
- Spot light with `decay 0`: intensity about 1 to 2, not thousands. Lamp close to the hero burns him out. Hemisphere light low in the morning.
- Rage: own colour and own light, but skin, balls, ducks must not clip. Limit in the shader: `1.12 * (1. - exp(-light * .95))`.
- A golden or yellow thing in yellow surroundings is invisible: bigger, on a hill, own spot light, **a drawing on it** (star, rings), camera from the free side.
- "He goes dark" means rim, glow, eyes and lamp get dark too.
- White flash over the picture at most .035 for lightning; a real white frame only once in the film.

## 4. Movement
- Soft arms: a tip that follows a plan with springs, a fixed choice which way they wrap (searching new in every frame flips), glide to the grip point **before** the grab, never appear there.
- Swimming, walking in deep things: throw a few pieces up where the legs are, a wave that he really rides (time the crest to him).
- Crouching recordings flip foot yaw and pitch: smooth them, then plant.
- "Lies on his back" needs pitched and lowered hips. A buried boss needs clip planes under the floor.
- Head and neck at most 20 to 25 degrees each when mouth and skin are one piece.
- Strike pose: print where the tips are. A wave, dust and sound start at that place, at that time.

## 5. Effects
| Looks like | Reason | Repair |
|---|---|---|
| soap bubble at a face | glow ring | small soft glows |
| beads on a string | slow drops, jet from dots | tapered tube + few drops |
| ice needles | splash with long thin parts | shorter, rounder, more sizes |
| square curtain | water crown scaled up | a surge made for that size |
| cracks swim beside the glass | glass is an egg, crack on a ball | measure the box, or put branches at the place where the main line really is; branches start after the main line is there |
| crack like white rope | width in angle | about 1/80 of the radius, 3 levels, main lines first |
| holes in a flood of balls | one of the 3 detail pools is full | a full pool hands on to the next one |
| hat without band, no brows | a copy of a model part took only some materials | list all materials of the part, copy all |
| NaN, thing gone | line with 0 length, path asked before its start time | min 3 pieces, clamp the time |
| wave too low to read | height guessed | hero's height x 1.5 at least |
| ground sign invisible | same colour as floor | yellow and black, turning, fills until the hit |

| smoke like hard fur balls | every ball of the smoke equally dense | density per ball: it fades in and out by age, the shell is soft, total density limited |
| smoke swallows the boss when he comes back | big old balls | more, smaller, short-lived balls (life under 1 s) |
| sparks like yellow rice | one size near and far | thickness and length grow with camera distance, thin near the lens |
| loose feathers like rulers | same width from root to tip | bare quill, vane grows slowly over the first third, three splits that follow the barbs, pointed tip |
| long ribbon with a corner | place and height each linear | one easing for the drop (cosine), one for the way out (power 1.6), width turned sideways while it falls |
| bird hangs under its wire | offset guessed, not scaled with the bird | compute the toes in the sitting pose, offset = that value x size of the bird |

## 5b. Night films with a huge moon (Baron Blackrain, 27.12.2026)
- The moon belongs to the shot: give the camera a point the moon must stand behind (`m`), not a direction. The boss then always has a bright outline although he is black.
- Black figure on black night works with three things: moon behind him, wet shine lines, one warm light on the body (cage). No extra blue.
- Everything small that comes nearer than about 2.5 studs to the lens is left out (feathers, drops, sparks), else a black blur fills the picture.
- A shot longer than 2.5 s without a new thing gets split: hero low from the front, boss face from above, then wide again.
- Boss drift: print hip place every .5 s before the first picture. A whirl or a flight walked him 12 studs away from all planned cameras.

## 6. Sound
- Bird boss, but the user does not like animal voices: only calls the player needs (first one, call order) stay, soft and low; the rest are wing beats, coat, water.
- Words that the user already said yes to, only put in new places. A tiny band from those words (harp, brass, drum) makes a boss his own; it **stops dead** when the story stops (RED LIGHT, before the rage).
- Cut everything that still rings at the silence: `ENV` on the key **`chain`**. .06 s breath before each big hit. Count of layers does not matter (1000), levels do: quiet scenes -25, hits -8 dB.
- Contacts of feet from the animation; hits set by hand must not double them: filter.
- Never call an own variable like a sound word (`S W L H ST LP`).

## 7. Renderer
- Checks in parallel: `render.mjs` starts 4 browsers by itself. Four checks at once = 16 browsers = nothing finishes. Give each `1` worker (last number). Bones only: switch cloth off (`leicht`), 480 skeletons then take under a minute.
- Frames in parts, `KEEP=1` only when nothing changed. Whole film first tiny (.28), else a crash at second 50 costs an hour. The picture tool shows the old sheet when a render failed: read the "n frames" line.
- `//` comment inside one-line code swallows the rest. Constants used before their line crash only at run time.
- 4 cores, software light: 66 s in 1280x720 takes about an hour. Meanwhile write sound, titles, notes.

## Loose pieces near the lens (2026-12-27, Baron film)
A single falling feather 5 studs in front of the camera looked like a long tail hanging under a raven behind it. Fix: per shot a minimum lens distance for loose pieces (`quills.weit = 14` in close-ups). Always look at close-ups every 3rd frame, a sheet every 12th frame shows it only by luck. Re-render only that shot: delete its frames, start the render with `KEEP=1`.
