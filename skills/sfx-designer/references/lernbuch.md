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

## What the references showed (5 videos, 2026-12-24, own measurements, nothing taken from them)
- A making-of: 254 layers for 17 s, 186 of them recordings, every hit on its frame, quiet parts about -25 dB and blasts -8 to -13 dB. The gap between quiet and loud is the effect. Blasts sit below 150 Hz for 1-1.5 s, small magic details at 2-5 kHz between them, something happens every 0.2-0.7 s.
- A foley artist recorded a metal plug that turns, a knife on wood and a plush toy, and made a creature of ink from it: about 9 tracks, one long quiet swell, short pairs cut to each move, a reversed riser that ends exactly on the change.
- A big power scene: the loudest hit is followed by a low boom that takes 1.5 s to fall, and nothing else plays meanwhile.

## Open / weak
1. All judgement here is measurement plus a recognition model; only the user listens. Round 1: "Alle drei passen", so its density, softness and the gap before the hit are the reference for new sounds.
2. `BLACK HOLE`: 32 layers, the way there is dense from start to end; more single events would tell more.
3. No whooshes for fast moves, no footsteps, no creature, no water magic yet.
4. No own microphone recordings yet (the user could record keys, paper, a door with the phone).
5. `earshot describe` crashes here for some files (segmentation fault); `sfx_designer.py hear` works.

## Rounds
- **2026-12-24, round 1 (black hole, glass sky, star burst on clips of our own film):** 88 layers from 32 recordings. Mistakes found by measuring: (1) star burst was called "ding, chime, tubular bells" by the recognition model: gong and glasses lay over the blast. Glasses -9 dB and only four, gong -6 dB, second blast and a wall of air added -> "Explosion, Bang". (2) First cracks were called "coin": too high and too short -> half speed, distortion. (3) Reversed layers started before the clip and hummed flat from second 0: the tool now warns. (4) "Faster and faster" piled the last repeats on top of each other (tool bug, fixed). (5) The way to the star sagged before the hit -> check `climb`. (6) The gap before a hit fooled the timing check, it now looks for the steepest rise. (7) Quick pulses with a bass drum are knocking -> soft didgeridoo breaths.
