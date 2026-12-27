# Learning book: own sound effects

## What each source turned into (BigSoundBank number)
| Source | Change | Became |
|---|---|---|
| vacuum cleaner 0722 | tame, speed 0.24 -> 0.5, opening filter | pull of a black hole |
| vacuum cleaner 0722 | resonate D minor, tremolo 2 -> 11 Hz | dark choir in the hole |
| electric fan 0078 (very quiet, 72 % hum) | distort 14 dB, speed 0.6 -> 1.9, tremolo | spinning disc |
| zipper 3326 | stretch 8x, slow | space tears |
| newspaper 0671 | 70 grains, denser and denser | sheets fly into the hole |
| page 0363, whip 2949 | slow, wide, faster and faster | things rush past the ear |
| rope 1818 | stretch 3x, speed 0.42 | a room groans |
| gong 1485, 1482, 1484 | reversed, low-pass 2 kHz | pull towards a hit |
| ice 2208, 2206 | speed 0.4-0.6, distort 8 dB | cracks in thick glass |
| champagne glass 1591 | speed 0.35 | huge plate breaks |
| mirror 0387 + splash 1520 + firecracker 1997 | slow, low-pass | burst |
| thunder 3180, 3115 | hard distort, band around 500 Hz | body of an explosion |
| wind 0152 | distort, closing filter 4200 -> 250 Hz | wall of air after a blast |
| didgeridoo 0296 | low-pass 260-420 Hz | floor hum, breathing pulses |
| two wine glasses 1333 | half speed, echo | falling stars (few! many sound like a bell) |
| singing bowl 1109 (being rubbed) | speed 0.5 -> 1.0 | soap skin that grows, water that sings; speed down to 0.38 = big hum |
| water drop 1384, 1385 | speed 0.42-0.95, low-pass 2.6 kHz | bubbles are born, melt together (each deeper) |
| music box 1867 (c''), thumb piano 2285 (f') | speeds 1, 1.122, 1.26, 1.498, 1.682 (x 0.754 for 2285) | five-note scale that never sounds wrong: windows light up |
| splash 1519, 1520 | speed 0.95-1.0, `tame` | real water. Slowed to 0.5 + drum it became an explosion! |
| hand in the bath 0192 | speed 0.55 -> 1.15, pan left/right | water rope winds round |
| wind 0152 | speed 1.5 -> 2.1 -> 0.7, distort 9 | body rushes past |
| falling stones 1022, shovel 1305 | speed 0.5 | cobbles shift under a landing |
| gas stove 0057 | speed 0.62, low-pass | small flame catches |

| umbrella flap 1787, 1788, 1789 | speed 0.7-1.1, low-pass 3 kHz, soft start | umbrella opens and closes (hard start = "bang, slam") |
| metal grinding 2355 | speed 0.5, low-pass 1.4 kHz | hull of a ship bends. A stretched ROPE tone (1818) was heard as whale and cow! |
| snow steps 2890, 42 s | grains 0.22 s, speed 0.35-0.6 | wood fibres splinter. Grains of real wood (1267, 1299, 0223) were heard as knocking |
| hanging chains 0360, 0359 | speed 0.5, distort 6, low-pass 1.7 kHz | heavy anchor chain. Untreated = glass, coins, wind chime |
| ice 2205, 2206, 2208 | speed 0.5-0.7, low-pass 4.2 kHz | ice breaks. Faster or with champagne glass = "coin dropping" |
| sink 1028, mud 0495, bubbles 1074, 0183 | speed 0.4-0.8 | gulp, wet steps, fat creature without any animal voice |
| spring 2280, dice 0582, cork 0648 | speed 0.6-0.9 | giant gumballs, balls roll, pop |
| arc weld 0952, 0950, firecracker 1997 | speed above 0.9 | lightning, whip of electricity (below 0.7 = "grunt") |
| crow 3465 (long call 0.55-3.4 s) | speed 0.32-0.46, 15-26 Hz tremolo 0.55, low-pass 2.1 kHz, plus gurgle | deep wet voice of a raven lord, no bird any more |
| wing beats 0476 + flag snap 1790 + leather air 0152 | speed 0.36-0.5 | one beat of a giant wing (air, feathers, push). Fast and high (0.7) = small bird |
| waterfall 0219, 3 s | 5 Hz tremolo 0.35, end faded into start | water jet as a loop instead of a sound at every shot |

| burning branches 0987 | speed 0.9, low-pass 3.7 kHz | camp fire close by, the wood carries the fire |
| petrol fire 1340, 1341, 1342 | speed 0.85-1.0, distort, low-pass 1.5-4 kHz | flame jumps up; as a loop only very quiet |
| match 0004, fire foley 3322, fireplace 0031 | speed 0.6-0.85 | spark, first lick, fire further back |
| hand in the bath 0192 | speed 0.6-0.7, low-pass 2.6 kHz, soft start | a tail swishes through water |
| waterfall 0219 | speed 1.12, 7 Hz tremolo 0.22, fast fade | jet from a water gun |
| splash 1519, drops 1385 as 80 grains | speed 0.7-1.35 | jet hits leaves, drops rain down |

## What the references showed (5 videos, 2026-12-24, own measurements, nothing taken from them)
- A making-of: 254 layers for 17 s, 186 of them recordings, every hit on its frame, quiet parts about -25 dB and blasts -8 to -13 dB. The gap between quiet and loud is the effect. Blasts sit below 150 Hz for 1-1.5 s, small magic details at 2-5 kHz between them, something happens every 0.2-0.7 s.
- A foley artist recorded a metal plug that turns, a knife on wood and a plush toy, and made a creature of ink from it: about 9 tracks, one long quiet swell, short pairs cut to each move, a reversed riser that ends exactly on the change.
- A big power scene: the loudest hit is followed by a low boom that takes 1.5 s to fall, and nothing else plays meanwhile.

## Open / weak
1. All judgement here is measurement plus a recognition model; only the user listens. Round 1: "Alle drei passen", so its density, softness and the gap before the hit are the reference for new sounds.
2. `BLACK HOLE`: 32 layers, the way there is dense from start to end; more single events would tell more.
3. Whooshes, footsteps, landing, water and reward exist since rounds 2 and 3; user: "Alles passt", so they are a reference too. Fire and single game sounds came in round 7, a water film in round 8; user 2026-12-26: "Sounds passen", so they are a reference too; ice, creatures, electricity, candy and menus came in round 4 (user has not heard them yet).
4. No own microphone recordings yet (the user could record keys, paper, a door with the phone).
5. `earshot describe` crashes here for some files (segmentation fault); `sfx_designer.py hear` works.

## Rounds
- **2026-12-27, round 10 (voices of eight bosses, 13 to 14 pieces each, user has not heard it yet):** (1) One creature = one throat + one material, written down first in a table (drowned giant + water, ghost ship + wood and iron, frog + wet belly ..). Two of them (queen, eel) still came out too alike: the measured likeness (spectrum + envelope, every pair) found 24 pairs above .90; the fix was another throat, not another filter. (2) One throat in code: rank per kind (breath < pant < growl < hit, attack < roar < rage < end), a small sound never cuts a big one, .15 s fade, never the same take twice, a hurt cry only every 5 to 9 s. (3) Shouts hang on seconds of the attack or on another sound of the same attack, about .3 s before the hit: first the breath, then the fist. A test run through whole fights lists silence over 7 s, shouts that never come and doubles. (4) Old sounds that already were a voice must be muted, else he roars twice. (5) **The mouth follows the voice:** store the loudness 12 times a second as digits beside each piece and open the jaw with it, .08 s early; growls only a third as wide. Before that four of eight bosses roared with a closed mouth. (6) A mix of old sounds + voice can pass 1.0 after `tanh`: scale at the end.
- **2026-12-27, round 9 (voice and body of a werewolf, 45 sounds, user has not heard it yet):** (1) **Howl: keep the real recording in front.** A melody rebuilt with a voice tool was heard as "Siren", 20 % slower as "Whale, Car". The recording at speed .92 to .94 stays "Howl"; growl and low octave only 26 dB under it. (2) A phone plays nothing under 200 Hz: lift 260 to 3200 Hz of every growl and roar by 5 to 9 dB. (3) A paw with a hard first millisecond is a "Knock": 12 ms soft start, low tone, gravel and small claw ticks over it. (4) Cut the one loudest knock out of step recordings, many hold heel **and** toe. (5) Chain recordings are heard as "Coin" or "Chime": mostly stone rubbing, metal very quiet. (6) Roar = lion twice in two sizes + cat growl at speed .4 with 18 to 26 Hz rattle. (7) Paw times come as a list out of the film; landing hit its picture within 10 ms.
- **2026-12-26, round 8 (*Koi wakes a lotus*, 13 s, 35 layers from 10 recordings, `koi_film.json`, user: "Sounds passen"):** 11 of 11 checks at the first try because the water table above was used first and the times came from the film. The recognition model hears "Water, Drip, Slosh", then "Marimba" for the opening flower. Small waves are allowed because the pond is in the picture.
- **2026-12-26, round 7 (fire and nine single game sounds, user: "vergiss nicht auch sfx skills", afterwards "Sounds passen"):** (1) Fire: slowed or loud flame is heard as "rain", "tap" or "eruption"; crackling wood must lead. (2) Every recording has a silent start: make a 50 ms loudness table and start at the main sound (umbrella 1787 at .65 s, 1788 at .25 s, 1789 at .47 s). (3) `hear` used to print nothing when it failed: silence of a checker is not a pass. Now it says why. (4) Game sounds need a known `lead` and must be able to stop: fade 0.15 s, a hard stop clicks. (5) Crackle is sharp by nature: low-pass until the check for soft ears passes.
- **2026-12-26, round 6 (*Moonmoth wakes*, 15.6 s, 105 layers from 17 recordings, recipe `moonmoth.json`, user has not heard it yet):** (1) Wing beats: umbrella cloth at speed 0.6 with a soft start of 70 ms + a puff of wind + very quiet low tone, times read from the movement data. (2) The recognition model heard "knock, tap" at the slipping stones: single stone hits became 40 grains of falling stones and stretched ice, now "scrape". (3) A falling singing bowl was heard as "siren": keep its pitch still and low. (4) Pieces cut before the first sound of a recording are silence that gets blown up: run `scan` first and start at the first sound. (5) The first two seconds were 25 dB too quiet for a phone: +6 dB.
- **2026-12-26, round 5 (skill reel, 22.6 s: castle, dragon, sword fight; 115 layers from 40 recordings, user: "mach mit sfx effekte, die sind auch wichtig"):** (1) Step times and landing times are read from the motion data, not from the eye: every hit within 3 ms of its picture. (2) A clash of swords = bite (short, bright), body, weight (slow, dull), ring (long, quiet), low boom, falling sparks. Two clashes in one film: the second 10 % higher, else it sounds copied. (3) Dragon: three different throats at speed 0.6-0.75, no animal at normal speed, thunder on the same picture. (4) Real orchestra under it, pushed down by the hits (side chain), full silence 0.1-0.2 s before the kick and the last cut. (5) Weak: footsteps come from only 3 recordings. The recognition model (`hear`) was not installed in this container, so nothing "listened" to it. User after watching the film (2026-12-26): "das passt".
- **2026-12-24, round 4 (all sounds of a whole game: 186 for nine bosses, the player, menus, world; user: "die sounds für mein game wieder neu … alles schon analysieren"):** (1) first read the game code: which moment, how long the warning, how many steps, waves, seconds; then one file per attack = way + hit + everything after, `lead` = second of the hit. (2) Work with materials (`splash(t, gain, speed)`, `ice`, `chain`), not single recipes: 114 attacks in one sitting. (3) A similarity check of all pairs found what no single check sees: nine bosses had the same defeat (0.99), five water walls were the same. Fix: the common part 5-6 dB down, the own material up. (4) The recognition model over ALL files, then search for animal, knock, doorbell, coin, siren, car: found rope = whale, grains of wood = knocking, two close bell notes = doorbell. (5) Soften automatically: 2.5-6 kHz down until under 19 %. (6) Many sounds on one sheet with `PlaybackRegion`: 12 uploads instead of 186. (7) Hearing video with the real attacks: the boss modules run in the Luau mock, three.js draws them. Generator: private vault `Games/RainCatcher/design/spiel_sfx_v2`. Not heard by the user yet.
- **2026-12-24, round 2 (*The Lamplighter*, 29 s, 156 layers from 28 recordings):** a whole film instead of one hit. Three passes: (1) the quiet part was 25 dB under the loud part, on a phone nothing -> quiet scenes +4 to +7 dB; a splash peaked 0.4 s after the burst like a click -> `tame` + envelope. (2) The recognition model called the end "ding-dong, doorbell": two hard music box notes close together -> thumb piano, soft start 35 ms, slower and slower. (3) 24 of 24 checks. Idea that carries it: the same five notes for every light, alone at the start, a swarm in the middle, slow at the end.
- **2026-12-24, round 3 (dash, landing, water wave, level up, 2.4 s each):** water wave needed three passes: "Explosion 46 %" -> less drum "Explosion 68 %" -> recordings almost at normal speed, no deep tone, no hard first millisecond, -17 LUFS -> "Slosh, Water". **Lesson: bend a sound only as far as you still hear what it is made of. Water, stone, cloth and wood stay near speed 1; slow and distorted is for things nobody has ever heard.** Dash was heard as "whoosh", landing as "whoosh, bang, smash" at once.
- **2026-12-24, round 1 (black hole, glass sky, star burst on clips of our own film):** 88 layers from 32 recordings. Mistakes found by measuring: (1) star burst was called "ding, chime, tubular bells" by the recognition model: gong and glasses lay over the blast. Glasses -9 dB and only four, gong -6 dB, second blast and a wall of air added -> "Explosion, Bang". (2) First cracks were called "coin": too high and too short -> half speed, distortion. (3) Reversed layers started before the clip and hummed flat from second 0: the tool now warns. (4) "Faster and faster" piled the last repeats on top of each other (tool bug, fixed). (5) The way to the star sagged before the hit -> check `climb`. (6) The gap before a hit fooled the timing check, it now looks for the steepest rise. (7) Quick pulses with a bass drum are knocking -> soft didgeridoo breaths.
