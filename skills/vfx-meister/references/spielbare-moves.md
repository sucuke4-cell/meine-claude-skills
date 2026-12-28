# Playable moves: from a sentence to a blow that feels expensive

For every attack, ultimate, trap, boss hit or spell that a PLAYER sees over his shoulder. (Films: `kino-sequenz.md`. Bosses: `boss-design.md` plus this page.)

Where the numbers come from. **[M]** = measured by us in our own preview, 2026-12-28. **[S]** = taken as a fact from a teaching pack that a colleague of the user owns (read as text, licence forbids passing it on, so nothing of it is in this repo: no code, picture, shape or sentence). [S] numbers were found by others in Studio and are good first tries, not proof. No mark = our own rule. **Nothing on this page was seen by us in Studio yet.**

## 1. Ten-second test: why does it look cheap?
Record the view over the shoulder and measure it while the effect is still rough:
```bash
Q="r=28&fov=70&pitch=16&w=640&h=360&cyc=9&at=0,6,0&floory=0&real=1"          # about 42 studs away, looking down
python3 $T/vfx_recipe.py my.json my_model.json --tex tex                       # recipe and model need different names
node $T/preview/play.mjs my_model.json tex night "$Q" 0-3.4@20                 # by day: "$Q&bg=176,190,200" into another folder
python3 $T/move_check.py night --fps 20 --hit .15 --day day --sheet sheet.jpg
```
| Line | What it asks | Aim |
|---|---|---|
| SIZE, TALL | how much of the screen the biggest moment fills | at least 10 %, good ones 20 to 33 %, two fifths of the height [S] |
| FLASH | does the white go away again | under 0.1 s |
| WAIT | longest standstill before the blow | under 1.2 s [S] |
| GROWTH | is the last of several blows the biggest | at least 1.25x, better 2x |
| ENDING | what lies there dead 1.5 s later | nothing, or it still moves |
| CUT OFF | does the best part leave the screen at the top | no |
| VANISH, FLICKER | something gone in one frame; flashes per second | spread the ends; never more than 3 per second |
| DAY | what is left in sunlight | at least half |

What it found on our own work [M]: the old `burst` with ice, fire or frost fills **8 to 9 %**: right for a quick sword hit, too little for a big attack. The new `blow` fills **26 %**, by day 16 %.
`real=1` draws `Size` as half the side, as two independent sources say Roblox does. Without it our quick preview shows everything half as big as it will be.

A clean result means "none of the usual mistakes". Beauty is still judged by eye, large, night and day.

## 2. Plan sheet: ten answers before the first layer
Example in brackets: a giant raindrop that falls on a boss.
1. **Key frame.** Which single still would you put on the thumbnail? (The drop bursts on his back.) Half of the working time goes there; it must stand long enough to be read, .4 s or more.
2. **Hero's action.** Name the muscle work: he pulls the clouds down with both fists. A key press is not an action.
3. **Substance.** One you could touch, plus three things about it that you had to look up. (Water: a falling drop is flat like a bun, not a teardrop. Its crown rises AFTER the hit. Its shadow is darker than its body.) "Energy" is not a substance.
4. **Weight class.** Feather, person, car or house? Part 4 depends on it.
5. **Impact frame.** List everything that changes in that one frame: shape, light, ground, target, sound.
6. **Pressure.** While it hangs there, which value climbs? (Shadow grows, puddles start to shake, wind gets louder.)
7. **Cause of death.** A verb the thing suffers: shatters, drains, dries, is swallowed. "Fades" is not a cause.
8. **Second 1.5 after the blow.** Make a drawing of the floor at that moment. Anything grey and motionless in it is a mistake.
9. **Way out** for the person it is aimed at.
10. **Ceiling.** Greatest height in studs, compared with the upper edge of the screen.

Seven different ingredients or more: split it into two moves. One main colour. Painted pictures cost memory again for every colour, ours are grey and cost it once.

Ideas: put an everyday verb on something that cannot obey it (iron the sea flat, unzip the sky). Skip anything a fan would recognise. Skip anything without one solid body in it. Used bodies, endings and colour pairs go on a list in the vault, so that the next move differs.

## 3. The clock
| Beat | Seconds [S] | Our note |
|---|---|---|
| Wind-up | .30-.45; giants to 1.2 | hero leans away from the target, puddles and dust already react |
| Strike | swing .14, touch .03-.10 | highest speed of everything |
| Crack or wave that runs to the target | .35, near or far | shoots off and brakes: at t = .056 s it has 42 % of the path behind it, at .22 s 88 % |
| Suspense | short | never two identical looking half seconds |
| Breath | .15-.35 | dim and quiet. Dimming starts .3 s earlier, light returns in .07 s |
| Finish | .2-.5 | new silhouette, double area. Along a line: 24 studs in .42 s |
| Rest | 1-3 | a hole may stay 7 s and needs 1.5 s to close |

- A series of hits is a staircase: spacing shrinks, damage to the floor adds up, the last step is a jump. Repeating one hit four times adds nothing after the first.
- Right before that jump: everybody still, half a second, energy flows towards the weapon.
- Charging goes in three stages, and each stage gets its own little thump.
- Keep the charge visible until the finish has really started. An empty screen in between kills the tension.
- Early hits use little smoke, otherwise the finish happens behind a curtain.
- Create the finish hidden, .2 s ahead. Creating it on the frame costs that frame.

## 4. Mass
- Rule of thumb [S]: size x 2 = duration x 1.4. Our werewolf and the Baron needed this too: big and quick reads as plastic.
- Sign list for HEAVY: slow start, no sudden stop, dent in the ground, tremor already on the way down, ground jumps up around it. For LIGHT: overshoot, drift, reacts to every gust, no tremor at all.
- Counter-swing first (.1-.3 s), overshoot last (5-12 %, one time).
- Delay from joint to joint .03-.08 s; the heavier, the more. Tips come last.
- Speed must be visible in stills: smear the quickest two or three frames, or stretch the body to 130 %.
- Random spread of 25 % or more on start, size, angle and speed. Give one side a head start of .03-.08 s, never use a mirror.
- Living things are never on pause: a prisoner struggles, a guard sways, a bystander shields his face.
- Uneven beats even: a heavy side and a thin side, largest piece four times the smallest.

## 5. The blow, layer by layer (this is our block `blow`)
`{"block":"blow","color":"#49c6ff","earth":"#7a5a3c","size":26}`, call `fx:Emit()`. Example `examples/ground-blow.json`. `size` = height of the thrown earth in studs, `at` = point on the floor, `stones` = number of big ones.

| Seconds | Layer | Rule behind it |
|---|---|---|
| 0-.08 | `contact`: white star plus soft glow | says "now". Two frames, never a lasting ball |
| 0-.42 | `ring`: hard thin front, torn streaks behind, white to colour; under it a dark twin | reaches far past the cracks (2.3 to 1.1). The dark twin is what you see by day |
| 0-1.5 | `earth`: one big torn picture, a darker one behind it, two smaller ones leaning out | few big pieces with folds of their own. Many small cards become popcorn |
| 0-.75 | `inner fire`: same shape, magic colour, inside the foot | light belongs IN the earth, not in front of it |
| 0-1.2 | `skirt`: 15 banks of dust roll out flat | low and wide, braked hard. Hides where pictures meet the floor |
| 0-1.45 | `stone`: 7 stones, sizes with many small and few big | flight is calculated, so each one really lands |
| .85-3.7 | `lying` and `dust` at every landing point | a stone that disappears in the air was never there. This one lies, then sinks |
| 0-3.4 | `crack` dark, `crack glow` cooling from white over the colour to dark | the only thing that may stay long, because it changes all the time |
| +.6-2.8 | `late`: four clouds out of the hole | begin when the earth falls; keep a little of the move's colour below |

Add in Luau, a recipe cannot do it: a lamp 9 studs above the floor that dies over .6 s, camera kick, people thrown at least 12 studs [S], body of the hero, sound with its loudest point on the frame.

Making it your own: ice keeps the stones and takes `earth` = pale blue grey, water leaves the stones out (`"stones": 0`) and takes a dark blue `earth`, lava uses nearly black earth with an orange `color`. An idea that is thin by nature (needle, thread) gets its size from the ANSWER of ground, water or air.
Longer sword fights: draw the trail as a filled area with one bright rim; mark each hit for .2 s with a spiky star and crossing cuts; let helpers attack from the far side, so the enemy is pushed back into view instead of out of it.

## 6. What to build it from
Ask in this order:
1. **Would it hurt your toe?** Then it is a mesh with a painted surface (dirt in corners, rubbed edges). In a recipe `flip_rock_4x4` stands in for it.
2. **Does it belong to the map?** Then clone floor parts with their own `Material` and `Color`.
3. **Is it long and thin** (cut, ray, jet)? Beam or ribbon with a drawn rim.
4. **Does it billow?** A calculated flipbook. Random emitters give only round puffs.
5. **Is it dust-sized?** Particles, smeared along the flight. For rain, petals or ash put a whole handful into one picture and use few particles.
6. **Everything else is light**: floor picture and lamp. Never leave this step out, an unlit effect looks like a sticker.

Good mix: one body, a couple of drawn layers around it, one layer of crumbs. Three rock meshes are enough for a landslide if turn and size vary.

**Own pictures:** `python3 $T/blast_textures.py out all` calculates them. Knobs that change the look: number of strands and cone width in `thrown()`, `--seed` for another ball of smoke. Checks for any picture: is there a dark, a middle and a light tone; can you tell where it came from; is the rim ragged; is the border of every frame empty; does it end in holes. Put the sheet on a grey background and check frame by frame.

## 7. Fire, smoke, dust
- Tones of fire from outside to inside: soot, full colour, pastel, almost white. Skip a tone and it turns to slime. Cold colours (blue, violet) look darker than they are: brighten their middle and let the creases go close to black. Green needs less help.
- `Brightness` 2.6 to 4 for fire; from 5 on orange turns yellow. Red and gold 1.5 to 1.8. `LightEmission` .08 to .5; near 0 when the picture has dark parts, they would become transparent [S].
- Light colours at half transparency turn muddy (the engine mixes linearly). So: opaque for 86-90 % of the life, then torn apart.
- Growing clouds get a milky shell when Roblox blends two flipbook frames of different size. Either all frames show the cloud equally large and `Size` grows, or `FlipbookBlendFrames` is off (20 pictures a second and more).
- Where a flame meets the ground it is hottest and roundish, and the ground glows. Ruler-straight or comb-like feet betray the card. Our cure: the lowest tenth of the picture is worn away raggedly.
- Large fires: 2-6 big parts, the ones at the ends about half as tall, slight tilt (3-7 degrees), the front one narrow. Little flames are only garnish, .1-.3 s later.
- Smoke enters .66 to 1.0 s late [S], reddish from underneath, sky-coloured on top. Dust at ground level is a flat bank. Tall round lumps look like little trees [M, our first two rounds].
- Thrown soil splits into strands (our `thrown()` uses 46). It may shine for the first tenth of a second, after that it is just soil, otherwise nobody can tell effect and object apart.
- Order in depth at the centre: light in front, rubble behind and slightly later.
- Jets and breath: layer the same scrolling texture, e.g. slow-broad-dark, medium, fast-narrow-pale. Length at least double the width, frayed tip.
- Lightning: keep the core tinted. White at full power is an office lamp.
- Ends must not be synchronous: spread the lifetimes, and give late smoke dark start colours or it looks like it ignites again.

## 8. Light
- Height of the lamp: 9 to 9.5 studs [S]. Below 5 the circle gets hard and every pebble glitters.
- Break up the circle with a ragged light picture on the ground.
- Check this one first when a good move still feels off: does the ground go dark while the flames above it are still alive?
- Fade lamps over .6 s. Darken a red one while it fades, pure transparency makes it pink.
- Sunlight [S]: ground glow down by 55-72 %, flash lamp up to 2.1 times.
- All running moves share one light budget, otherwise two ultimates next to each other bleach everything.
- Make dark characters visible with a glow or fire at their back, not with an outline.
- In daylight brightness needs a dark neighbour: soot, soil, or `ColorCorrection` down by .2 for the big second.

## 9. Floor
- Cracks: ours has 9 arms that wander, taper and fork at 20 to 57 degrees. Straight arms look stamped.
- A painted pit fails in the sun. Surround it with about 16 real plates cut from the floor's look, 14-40 degrees steep, thrown up in .16 s with a small overshoot [S].
- Heat shows as hairlines in black crust. Filled areas bleach to white.
- It leaves by closing or cooling, arm after arm.
- Ask for the ground before drawing: raycast down from the start point (it may be in the air) and outwards in some 40 directions (wall, stairs, bridge edge), then clip the size.
- Flat pictures: .05 to .1 studs between them, own `ZOffset` each, .2 to .5. Larger values move the picture visibly off its place.

## 10. What the engine does behind your back [S]
- `Size` counts from the middle to the rim. Test for the laptop, one minute: a part of 10 x 10 x 1 studs, beside it an emitter with `disc_solid`, `Size` 5. Equally wide = true.
- A beam cannot lie aslant to its path and ends in a hard line at the floor. Fade the foot in the picture, use many short straight pieces for a curve.
- The first use of a picture, mesh or light costs 50 to 85 ms. Show everything once, tiny, while loading.
- A picture nothing uses any more is dropped and flashes white when it comes back. Keep one emitter per picture alive.
- An object from a pool keeps its old colour and place for a moment. Reset every field.
- Changing `Color` on an emitter recolours what already flies.
- A particle born outside the screen is thrown away, also when its path leads into view.
- Glow maps are multiplied with the colour map: a black crack stays black however strong the glow.
- `PointLight.Brightness` 0 when created, then raise it. `EditableImage` at most 1024 pixels, and a player has room for roughly 80 MB of them.
- Do not write to `Lighting`; each player's own `ColorCorrection` is enough.
- Sparks: 8 to 44 studs a second, .4 to 1.25 s, stretched by about .5, leaning a little away from the camera. Stones: .26 + 1.2 x (random)^2.3 studs.

## 11. The player's camera
Typical values [S]: 17 studs from camera to hero, another 20-30 to the target, angle 20-27 degrees downwards. This view decides. Then the same from behind, once at 15 studs, once at 35.
- Nudge: at most 6 sideways, 5 up, 3.5 back, +6 degrees `FieldOfView`, all gone after 2 s. Apply after `RenderPriority.Camera`, undo before the next frame, else it adds up.
- Tall things: pull back 8-12 and lift 3-5, starting half a second ahead.
- Along the line of sight length is invisible. For rays, breath and waves move the camera 14-17 studs sideways.
- Nothing large directly behind the hero, it would cover the lens.
- A film shot is the exception: one per move, 1-1.6 s, .3 s ahead of the key frame, only with a long cooldown. When someone is thrown up, keep the camera fixed so that his height shows.
- Fade whatever comes nearer than 11 studs, invisible at 4. All of this needs an off switch in the settings.

## 12. Fair, fast, many people
- Time to react [S]: .35 s for a jump; to walk out .65 s + distance to the edge / 16. The warning is visible from its first frame.
- Prison: 6 s at most, short immunity afterwards. Suction weaker than walking speed, hunters at 85-95 % of it.
- The server owns place, range, hits and cooldown and rejects nonsense numbers; clients only draw. Tolerate .15-.2 s early clicks, remember a press for up to .6 s.
- Compute from (time since start, seed), never from the last frame. Late joiners and slow motion then work for free.
- Catching alone is no reward. Raise, squeeze briefly, drop, and the ground replies.
- Test list: two players at once, button mashing, late join, death in mid-move, target tiny / huge / gone, slope, wall, lowest graphics.
- Far away spectators get a small version.

## 13. Before it is shown
1. `move_check.py` clean, or one written reason per remaining FIX.
2. Four moments large and near, at night and in the sun. After that step through all frames.
3. Ask someone without explanation: what happened, and who did it?
4. Blind comparison with our best effect. Below 7.5 out of 10, or picked as the cheap one: back to work.
5. Change one thing per round and start with the worst. After three rounds without progress new pictures or another technique are needed, not other numbers.
6. No visible change after an edit: suspect the test. [M] In round 22 the recipe was overwritten by its own model, and three pictures showed the old state.
7. `detail-lupe`, then show.

## 14. Say no early, and offer something better
| Wish | Offer |
|---|---|
| sea or flood to swim in | a single solid wave that pushes people, afterwards wet ground |
| cape or hair that really blows on the avatar | banners and sheets in the world |
| creature with facial acting | part of it (hand, eye, shadow), or do it properly as a boss: `boss-monster-start` |
| destroy the whole map | one circle breaks and heals; sky and light change for everybody |
| a move out of an anime | its feeling in another substance with another ending |
