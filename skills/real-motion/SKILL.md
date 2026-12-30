---
name: real-motion
description: "Makes bosses, monsters and characters move like REAL people: takes real recordings of humans (CMU motion capture, free also for paid work), puts them on any skeleton, plants the feet, brings the weight over the feet, computes the way of a two-handed weapon that real arms can swing, lets lanterns, braids and cloth swing by themselves and checks EVERY frame for impossible bodies (elbow, shoulder out of the body, twist, wrist, falling over, sliding feet, weapon through the body, jumps). Use it for every attack, walk, strike, fall or fight of a boss or creature, before a pose is invented by hand, and when the user says 'steif', 'unnatürlich', 'der Arm ist komisch', 'Bewegungen sollen realistisch sein', 'alles flüssig', 'ergibt keinen Sinn'."
---

# Real motion: do not invent movements, take them from real bodies

Made on 2026-12-25. The user circled an arm: the elbow stood at head height, the hand at the hip, the shoulder ball had left the body. The pose had been bent by hand until the **camera** saw the arm. The checker said "ok" because it only measured visibility.

**Three rules**
1. **No invented strike.** Start with a recording of a real person who does something with the same purpose (table below). Only timing, size and weapon are ours.
2. **Never bend a body for the camera.** If an arm is hidden, move the camera or take another moment of the movement.
3. **Every frame is measured**, then looked at. A clean number list replaces no look, a good look replaces no numbers.

## Order of work
1. **Purpose first.** Write one line per attack: who is hit, where he stands, how tall he is, how he can escape. (A sweep at chest height of a 17-stud giant flies over a 5-stud player: nonsense. It has to mow low, the player jumps.)
2. **Pick recordings** and look at them: `python3 tools/sheet.py out.png clip.bvh:start:end` draws stick figures.
3. **Retarget** (`tools/retarget.py`): `Body(joints.json).track(clip, turn)` gives a pose for every moment. `mix(a, b, w, wl, wr)` crosses from one clip to the next, the left and right foot at different moments = real steps.
4. **Time curve** instead of plain slow motion: long load, the strike keeps almost its real speed, long stop. A giant feels heavy because of the pauses, not because of a slow strike. Add deep knees (1 to 1.5 studs) when he loads and lands.
5. **`plant`** pins feet that carry weight and lifts the free foot. **`balance`** brings the weight back over the feet (bosses have wider hips than people).
6. **Weapon** (`tools/waffe.py`): give wishes (direction at the strike, tip on the floor at the hit), the solver finds the way for all frames together: hands where real people reach, straight wrists, shaft outside trunk, head and legs, smooth. Never write the weapon path by hand.
7. **Things that hang** (`pendulum`): lantern, tassel, braid, cloth get their own swing from the point they hang on.
8. **Check:** `python3 tools/koerper_check.py bones.json joints.json --weapon Name`. Repair until only grazes of a few hundredths remain.
9. **Look:** sheet with 6 moments per strike from the front, the side and the hero camera. Then the player: does he react in time, does the blade pass where he was?
10. Effects, camera and sound use the **same numbers** (blade trail = true way of the tip, dust and steps = contact times, impact = hit time).

## Recordings that worked (subject_clip)
| Movement | Clip | Seconds |
|---|---|---|
| wide two-handed swing | `124_07` | 1.6–3.4 |
| chop from above, body bends into it | `79_01` | 2.0–4.8 |
| sword in the right hand, three cuts | `02_09` | cuts at 2.07, 4.17, 6.4 |
| gets up from the back | `140_03`, `140_08`, `140_04`, `139_18` | start at the moment the back lies still |
| gets up from the front | `140_01`, `140_02`, `139_16` | same |
| repeated chopping | `80_71` | all |
| one-handed sword | `02_08` | all |
| heavy person walks | `17_08`, `17_09` | 0–4 |
| tired, dragging walk | `104_41` | all |
| long pole held wide, sweeping | `13_23`, `80_61` | all |
| stands and breathes (loop) | `140_06` | cut 6 to 7 s where start and end look alike |
| squats, sets something down | `69_70` | all |
| washes or wrings something with both hands | `02_10` | all |
| crouches with hands low, rises | `02_06` | start of the clip |
| ducks away | `139_09` | the dive |
| throws overhand (spear, ball) | `124_01` | release at 3.72 s, wind-up from 3.2 s |
| calm walk | `02_01` | all |
| three fast punches | `14_02` | hits at 20.99, 21.18, 21.39 |
| jump kick | `90_05` | kick at 2.27 |
| holds one hand out | `14_24` | all |
| run up | `09_01` | all |
| opens both arms, then drops | `05_06` | 0.6–1.13 |
| slow lunge that pushes with both hands (tai chi) | `12_04` | 62–72 |
| lands from a jump, rises | `02_04` | 1.13–2.5 |
| one hard punch | `143_23` | 2.47–2.63 |

A walk as an endless loop (`17_09`): cut one full pair of steps, turn it straight, take the forward way out of the hips and give it back as speed, mix the last .3 s into the start.

Load: `bash tools/laden.sh folder 124_07 79_01 …`. Raw recordings stay in the scratch folder, not in the repo.

## Measured from real people (34 000 arm poses, 32 clips)
- **The chain:** hips turn first, chest 0.04 s later, first hand 0.10 s, second hand 0.12 s. In the chop: hips .95 → chest 1.02 → hands 1.04. Everything at once looks like a robot.
- Hips against chest: up to 50 to 57 degrees in the load of a wide swing, only 14 when chopping wood.
- **Hand below the shoulder → the elbow is never above the shoulder** (0.00 % of all frames).
- The elbow is decided by the place of the hand, with only about 16 degrees of freedom. So it is read from `tools/natur.json`, not chosen.
- The shoulder blade helps from 30 degrees on, one third of the way (2:1), at most 24 degrees. More tears the shoulder out of the body.
- In the swing the back heel lifts and the foot turns on its ball, the front leg gets straight and stops the body.

## In a figure with its own skeleton code
Pass `natur` (the table) to the arm solver and leave `pole` out. Example: private vault `bosse_v3/film/mensch.js`, `echt/warden_moves.py`, `echt/bewegung.js`, `warden_szene.js`. New boss = new `*_moves.py` with other clips, everything else stays.

## Mistakes already made
- Average of elbow **positions** is noise when the arm is nearly straight. Average the **side** the elbow points to.
- Palm side taken from the blade's direction flips by 180 degrees when the blade turns. Take it from the thumb (thumb to the blade).
- Knee direction fixed to "front of the figure" bends knees sideways in a side stance. Use the middle of hips and foot.
- Gravity of 9.8 for a giant: lanterns turned over. A stud of a giant is small, use about 60 to 130.
- Solver started from an old answer can get stuck. If one moment stays bad, delete the cache and start fresh.

## Bodies without legs, soft arms
- `koerper_check.py` also takes snakes and floating figures (no `LegL` in the joints file): leg, foot and balance checks are left out, the rest stays.
- Snakes, tentacles, tongues: check the curve itself (tightest bend, roll of the belly, distance to itself). A soft arm that is too long for its target gets shorter, never a kink.
- Attack pose that fails BALANCE: take away lean first, then put the hip over the middle of the feet. Do not move the feet to where they look good.

## Whole films with many recordings (eight bosses)
- One take per beat, borders exactly on camera cuts; inside a take `mix` with the feet one after the other. Then `roblox/vfx-kit/tools/film/boss/boss.sh bones <film> <out> "<cuts>" 0-15 15-30 …`: it lists every jump that is not a cut.
- Animals: take a person who **plays** that animal (CMU subjects 54, 55 and neighbours: bear, gorilla, frog, cobra, dragon). Dance bosses: arabesque, curtsey, waltz turns, Indian dance. Clown and showman: cartoon walk, stirring dough (= crank), conducting (= moving cups), baseball (= frying pan), belly laugh. Falling on the back: a gymnast sits down and rolls.
- Tentacles: the hand of the recording gives the wish place, a spring (w 8 to 15, damping .4 to .6) follows it, the wrap side is chosen once per grip and stays (`wahl`), grip place reached by gliding .3 to .5 s before the grab.
- Crouching clips flip the yaw and pitch of the feet between two frames: take the smaller turn, smooth over 5 frames, then plant.
- Neck nearly upright and head turned by angles flips the chest: turn with quaternions, not with a yaw/pitch pair.

## Learning a gait from a video (27.12.2026)
- Cut one stride into 16 frames, write down which paw touches when, how high hips and head are, how the back bends. Feed only these numbers as curves over the phase (0 to 1). Check: sheet of own strides beside the reference, foot sliding 0.
- Every contact time goes into a list for the sound.

## From film to live game code (27.12.2026)
- Plan the next step when a paw lifts, never while it stands. A turn or a new target makes a quick in-between step, no slide.
- Smooth everything that can switch in one frame: hip height, hit reaction, shoulder at release, finger height above the floor.
- Run the same move at 20, 30, 60, 100 and 144 fps and compare the bones with the film version.

## Block figures in a game (MoveKit, 28.12.2026)
- `roblox/move-kit/tools/acting.py` turns recordings into 14 short poses with key frames (`Recorded.luau`) for R15 and R6. Feet have their own places and are solved with two bones, hands get finger poses, the eyes look at the target before the body turns.
- Block bodies are short and thick: take about 70 % of the recorded bend of the back, else the chest goes through the hips. Without a waist (R6) the hips take most of it.
- **Somebody who is hit:** fold round the blow (.1 to .3 s), open, tip onto the back while flying, arms wheel, legs run on air, land on the back, shake the head, get up like in the recording. Never one frozen flying pose.
- **A blend must not pass through standing.** The next pose starts with weight 0, so keep drawing the old one under it for .14 s. The mistake is only one frame long: look at pictures .05 s apart round every landing.

- **Two figures for an effect picture:** `roblox/vfx-kit/tools/preview/bodies.py` (joints, planted feet, reaches for the contact point, scarf that swings) and `figure.js` (draws them). A kick that did not read got a goal for the foot; the recording kept hips and arms.

## Credit (keep it with every copy)
The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. (CMU: free for research and commercial projects.) BVH conversion mirror: github.com/una-dinosauria/cmu-mocap.

**Find the strike in a recording:** `tools/schlag.py a.bvh` lists the fastest moments of hands and feet and says whether the limb is stretched; `tools/ruhig.py` finds the calm parts. **R6 moves inside a Roblox file, without Studio:** `roblox/vfx-kit/tools/kfseq.py file.rbxlx sheet.jpg` measures and draws every KeyframeSequence.
