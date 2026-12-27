# 6. Whole movesets (walk, run, jump, dash, climb, fly) from one long video
Learned on a 95 s video with 5687 frames, R6 and R15. Order of the scripts:

| Step | Script | What it does |
|---|---|---|
| 1 | `hud.py` -> `timeline_moveset.json` | every move with start, end, keys |
| 2 | `mv_calib.py`, `calflow.py` | chase camera from the floor lines |
| 3 | `mv_track.py` (`mvqueue.sh`) | pose per frame |
| 4 | `mv_heal.py`, `mv_gap.py`, `mv_phase.py`, `mv_lib.py`, `bridge.py`, `cross6.py`, `bank.py`, `flight.py`, `ledge.py`, `climbseed.py` | repairs, see table below |
| 5 | `travel.py`, `wallflow.py` | travel, turning and height from the moving floor / wall |
| 6 | `mvfull.py` | one clean continuous take with travel |
| 7 | `mvloops.py`, `mvloop2.py`, `mvpolish.py`, `mvcyc.py`, `mvcalm.py`, `mvclimb.py` | seamless loops |
| 8 | `mvrepair_loops.py`, `contactfix.py` | limbs out of the body, feet still |
| 9 | `mvshots.py` -> `export_moveset.py`, `build_blend.py` | clips -> .rbxmx, .csv, .blend |
| 10 | `qa_mv.py`, `qa_final.py`, `penet.py`, `slidecheck.py`, `fullvid.py`, `sheetvid.py` | numbers and videos |

## Repairs that worked (use the first one that fits)
| Problem | Cure |
|---|---|
| bad frames inside a repeating gait | **pose library**: all good frames of the same take become start guesses (`mv_lib.py`) |
| a few bad frames between good ones | `bridge.py`: interpolate, then refine only on the big view |
| one rig is good, the other is lost | carry the pose over: R6 -> R15 body, R15 -> R6 limbs (`bank.py`, `cross6.py`), then refine |
| red posts / painted boards look like body parts | mask long straight bars; use the undisturbed view only (`noinset`) |
| fitting on one view only looks perfect there, but the body stands too upright | the lean is invisible from behind: always keep the second view. Mask the disturbing objects by colour and distance from the middle (`POSTS=1`), fix the small camera (`OFFP`), start from clean poses of the same gait. Cost fell from 240 to 92-120 |
| body lying in the air, small view drifts | strong prior on the small camera (`flight.py`) |
| hands hidden at the ledge | hold position from the neighbours (`ledge.py`), report as estimated |
| the small camera swings (near a wall) | solve its angle again (`climbcam.py`) |

## Loops
- **Take one real cycle, not an average**, when the takes differ. An average over two cycles makes limbs switch sides half way.
- Choose the cycle by **jerk** (second difference of the pose), not by the largest step: a large step is often real speed.
- A direction the video hardly shows may be the **mirrored** opposite direction. Say so in the clip table.
- Speed belongs to the loop. Store studs/s next to every clip; in the game play it at `clip speed = walk speed / stored speed`.

## Mistakes that look fine in the picture, but are not
1. **Hidden limbs end up inside the body.** The camera cannot see them, so the cost does not complain. `penet.py` finds them, `hidden.py` turns them out (134 R6 and 72 R15 frames were more than 35 % inside; afterwards none above 15 %).
2. **Own stance lists hide sliding.** The check must not use the list the fix used. `slidecheck.py` looks at every frame with the sole on the floor and follows the corner that **carries the weight** (heel -> toe rolling is allowed). It found up to 20 % where the first check said < 1 %. `contactfix.py` cured it.
3. **Feet that skim the floor while swinging** count as sliding for the eye. Give them .045 studs of clearance.
4. **Flight height.** Floor flow only gives height *relative* to a known height. Anchor it on something known (take-off, platform + normal jump), never bend a flight so that both ends are on the floor: a hover 14 studs up came out below the ground. Check: horizontal speed must stay the same during a jump (24-25 studs/s here) - that proves the height scale.
5. **Travel in the air** is measured in camera heights: multiply by the current height.
6. **Head** (round, one colour): limit world lean (28 deg) and turn (48 deg) outside lying flight.
7. **A low cost on one view is no proof.** Compare the size of the figure and the lean in both views side by side.
8. **Climbing:** a hold only lasts while the limb really reaches it, so shorten holds until the hand moves < .045 studs. Then push everything out of the wall. An elbow that jumps to its other solution is turned over 8 frames (`unflip`).

## Traps in the numbers
- Rotation vectors near 180 deg jump: update them step by step (`R * exp(d)`), also in the IK.
- A largest-step check cannot tell speed from a glitch. Use the change of the step.
- Order of repaired pieces: later files win. Cut pieces so they do not overlap.
- `np.load` of an npz + fork = broken file handle: `dict(np.load(...))`.
- Many wall boxes make the renderer very slow: paint the stripes in the shader (`scene.py`, class 11).
