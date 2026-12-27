# 9. When the fit stays bad: check what it can see
Lessons from the last round of the first big job (whole moveset, 5687 frames, R6 + R15). The search was not weak. It was **blind**.

## 1. Look at the input before blaming the search
`obsee.py KIND poses.npz '[frames]' out.png` shows, for both views, the colours the fit really sees next to the own pose. Found that way:
| Blind spot | Sign | Cure |
|---|---|---|
| faces in full sun turn pale (red -> salmon, green -> mint) and fell out of every colour class | limbs that point at the sun sit wrong | `mvcam.sunlit()`: pale tones go back to their face |
| grey undersides were "background" | feet and hands seen from below are free | own class 6, weight .7 |
| soft shadow edges on the floor counted as white | body pulled towards its own shadow | cut them out in `refit.obsm` |
| penalty on detached R6 limbs too strong | crouch with the legs in front of the body never found | only punish offsets over .18 studs, weakly |

Result on the R6 crouch: picture distance 2.5 -> 1.33 without any change in the search itself. A new measure gives new numbers: **never compare costs from before and after a change of the measure.**

## 2. Wide search for wrong valleys
`chjump.py KIND in out "range(a,b,6)" limit`: big turns per limb, random throws (also detached shoulders and hips), starts from one gait cycle away and from the mirrored half cycle. Half resolution first, then full. `polall3.sh` does it on every 6th frame and fills the rest. Work in pieces of 600 frames: all pictures at once need about 15 GB.

## 3. A shot camera has presets
The small view was fitted as one free camera. Its horizon was 10 px off in the tunnel, although the feet matched. Measured frame by frame (`smallpath.py`), then with common constants (`smallfit2.py`), it turned out simple: it always looks at **one point above the feet from one distance**; only heading and height change (open ground 155 deg / 4.85 studs, tunnel 180 deg / 4.37 studs). `smallpar.py` holds it in one place.
- Feet that match say nothing about tilt. Check the horizon and far poles too.
- Start the search at the measured heading of that frame. A start 25 degrees off ended in random cameras with a cost that looked "a bit better".

## 4. Light of a ViewportFrame
`litcal.py` + `litfit2.py` measure it from thousands of faces with known direction: ambient .75, diffuse .60, highlight .33^37, own sun direction (not the one of the main view). With it the rebuilt small view has the same pale faces as the original. Set props have their own colours there (`scene2.PALX`): read them from the picture.

## 5. Choose loops by picture, not by calmness
A loop picked for the smallest seam or the calmest curve is often the most boring step of the take. `loopcost.py` lays every loop back over the film: a loop may not be worse than the solved take itself. Mirrored halves and smoothing are kept only if this number does not get worse.

## 6. Head from the nose
`nose.py` -> `nosecal.py` -> `headapply.py` -> `headqa.py`. The red nose gives the viewing direction. Calibrate the measurement on **own renders with known heads**, otherwise a constant tilt stays in.

## 7. Learn the colour classes from the film itself
Hand-made colour limits and a clean-up filter (3x3 opening) removed every strip thinner than 3 pixels: the side of an arm, a foot seen from the edge. In the wide main view that is most of the information about twist. `seelearn.py poses_A poses_B step` takes the poses that already fit, reads which colour every face really has in the film, and writes a table (colour -> class) per view. `seecls.py` uses it; pieces that do not touch the body are dropped instead of filtering small ones. Do it once the poses are roughly right; repeat only if classes look wrong in `obsee.py`.

## 8. A wrong pixel must cost something
A pure distance measure grows with the square of a small shift, so errors under about 4 pixels cost almost nothing. `fastch.py` adds a fixed price `MU` (2.5) for every pixel with the wrong class. This pulled edges and letters exactly onto the original.
- Size of printed letters: measure on the same film (`letterfit6.py`). Too small letters in the own texture push the whole face.

## 9. Judge with outlines, not with side-by-side pictures
`overlay.py KIND 'mv/pre_%s.npz' '[frames]' out.png` draws the outlines of the rebuild on the original, both views. Two pictures next to each other look equal long before they are. Look at every kind of move, not at the average.
- Always both views at the same frame. A pose that is perfect in one view can be wrong in depth.

## 10. Unroll the set
- `polar.py`: floor unrolled around the centre -> number of dashes per ring, length and width of the spokes are simply counted.
- `wallsharp.py` + `walltrack.py`: a sharp wall picture is stacked from many frames, then each frame is registered on it. That measures the climbing path **independently of the body**; here it agreed within about 0.1 studs.
- `camcheck.py`: change each camera value alone; if the cost has its minimum at the current value, stop working on the camera.

## 11. Stubborn frames
`NT=4 chjump.py KIND in out "[frames]"` throws more. If a frame stays bad while its neighbours are good, it usually has a hidden limb or a post in front of it: leave it to the smoothing (it counts less there) and list it in the report.

## 12. A half hidden limb jumps: search a path, not single pictures
One picture often allows two places for a hidden leg. The best single-frame answer then flips between them and the smoothing mixes both into a third, wrong one. `pathfix.py KIND in out 2` collects every place the limb takes in the neighbouring frames, searches each one in each frame and takes the cheapest **path through time** (Viterbi: picture cost + price for a jump). R6: 457 jumps -> about 190, and the picture cost went *down*. Run it before smoothing.
- `lossby.py KIND raw.npz smooth.npz '[frames]'` tells which body part the smoothing made worse.

## 13. Smooth first, then sharpen only the hits
`mvsmooth.py` -> `snap.py KIND raw smooth out`: where the smoothed pose is clearly worse, that body part goes back towards a lightly smoothed version (window 1.3 frames), softly in time. Going back to the raw single frames brings the shaking back (`rough.py` shows it: third difference .035 -> .068; with the light level only .040).

## 14. Do not repair the original
The build step pushed limbs out of the torso above 15 % overlap. The original pulls the leg up to about 22 % into the torso in every running step (R6). The "repair" moved that leg by 30 degrees and one stud. Now only overlaps over 38 % are treated as errors. Rule: **before a clean-up step changes something, look whether the original does the same every cycle.** Check every build step with `buildcost.py`.

## 15. Loops of directions that are shown for one step only
The first 8 frames of a new direction still turn from the direction before; start and end do not fit.
- `seamloop.py`: keep the film frames, spread only the difference between end and start softly over the first 8-16 frames (offset closure). A cross-fade between two different poses gives a hitch; the opposite direction mirrored did not fit at all here (`oppsee.py`: left and right are different animations).
- `kinkfix.py`: short soft curve over a single limb that still jumps. `stepsee.py` lists the worst change per loop, `loopsee.py` lays one loop over the film frame by frame.

## 16. A knee in the floor is a leg problem, not a body problem
In a deep crouch the original puts the shin up to 0.16 studs into the floor. Lifting the whole figure until nothing is below the floor moved the complete body away from the film (picture cost +0.48). `kneeup.py` changes only hip, knee and ankle of that leg, softly over time, foot stays: cost +0.11, still nothing in the floor. Same idea at the wall: `wallout.py` leads a swinging foot around the wall, `wallsee.py` shows how deep hands and feet go in film and loop.

## 17. The fit hides what it is not allowed to see
Sign: a hand sits deep in the body (penetration check) although the film looks clean. Reason here: the grey end of an arm was read as background, so the solver bent the forearm into the torso to make that end disappear.
- `labsee.py KIND frame poses.npz out.png` puts film, read colours and our colours next to each other. **Look at this first when a pose is wrong but the cost is good.**
- `armtry.py KIND frame LeftArm` throws one limb thousands of times: if the right pose costs more than the wrong one, the picture reading is broken, not the search.
- The rule "a white piece must touch the colours with 30 % of its edge" threw away square arm ends (they touch with one side = 20-25 %): 18 % (R6) and 23 % (R15) of the frames. `seecls.body` now keeps neutral grey pieces.
- After such a change: `recost.py` gives every old pose its new cost. Only frames that got worse need a new search (`greyfix.sh`), the others just a polish.

## 18. Limbs that jump although every single picture fits
Three different reasons, three tools. Order: `unswap.py` → `jumpmid.py` → `trackfix.py`.
1. **Left and right are swapped for a few frames (R6).** Both legs are the same block, so each picture is perfect, but in Roblox the legs fly through each other. `unswap.py` keeps or swaps per frame and takes the calmest path through the whole film. Here: 5 places, 29 frames. R15 had none (check: would the swap make the step smaller?).
2. **One to five frames in a wrong valley.** `jumpmid.py` starts from the middle of the good neighbours (limb alone, all jumping limbs together, whole figure), hands good finds on to the frames beside and then takes the best path of old and new. Example R6 landing: leg jumped by 122° in one frame, now −76 → −40 → −8 → +11°, picture cost 2.78 → 1.89.
3. **A limb was lost for 10-20 frames** (hidden behind the body, always at the same point of the climbing round). `trackfix.py` follows it frame by frame, forwards from the last good and backwards from the next good frame, and joins both.
- A turn of the body can jump too: look at the root turn per frame, not only at the limbs.
- Give every periodic movement its period (`PER`, `CLP` in `chjump.py`): only then the search looks at the same moment one round earlier or later. Climbing was forgotten first.

## 19. Measuring how close it is
`qa_pic.py KIND [step]` measures **both** views with the measured camera: found parts, shift in pixels and % of body height, outline overlap, share of equal colours. Check the mean direction of the shifts as well: a fixed offset would be a camera error, not a pose error. The older `qa_mv.py` uses the first rough camera, do not compare its numbers with these.

## 20. A knee that bends the wrong way
The picture cannot say how a hidden shin is bent. R15, climbing over the ledge: the thigh was right, but the shin was bent up to 46 degrees **forwards** for 13 frames, and the cost was good.
- `chpolish.bendwrong` measures how far a knee or elbow is bent the impossible way and adds a penalty (.02 per degree over 8). It is part of every search now. Check every result once: `bendwrong` over all frames must be close to 0.
- With the penalty the tracker found a straight leg, but the thigh still jumped 62 degrees in one frame. Two quite different answers cost nearly the same (1.83 and 1.92). Then the picture alone cannot decide.
- `hidebridge.py` tries a calm transition between the two seen ends and keeps it only if the picture does not object.
- `hideguide.py` searches close to a natural guide (key angles you give for thigh / knee / foot); the picture still counts. **Always mark such frames as estimated in the report.**

## 21. Last look before the report
- `limbjumps.py KIND poses.npz`: which limbs and which body turns still jump, per frame.
- `slidefix.py KIND [limit]`: holds single contacts of the whole take that still slide more than the limit. Look at "foot moved at most": a contact that needs more than about 0.1 studs is a pose problem, leave it.
- `worst.py KIND`: frames with the lowest agreement (from `qa_pic.py`). Look at them with `overlay.py`. If the worst are close to the median, there is no hidden bad place left.

## 22. Do not reuse a file name
A new helper called `bridge.py` replaced an older `bridge.py` in the work folder. Check first: `ls scripts/NAME.py`.

## 23. A limb the body hides: use the other side as a guide
R6 climbing: the raised left leg is completely behind the body. The search found a different leg every time, it flipped by up to 186 degrees in one frame.
- `legtwo.py a.npz b.npz 'Left Leg' '[(lo,hi)]'` puts two solutions next to each other in the frame of the torso.
- The right leg does the same half a round later (34 frames) and there it can be seen. `mirrorlimb.py` mirrors it, bends the ends into what is seen and searches close to it; the picture still counts. Picture cost only +0.04, biggest step 53 degrees (the real fast swing). Mark as **estimated from the mirrored side**.
- Only for movements that really are symmetric. Test first: does the mirrored limb fit the seen frames before and after (value "fits the seen ends")?

## 24. Head direction: use the nose and the neck, not the outline of the head
First way: nose minus centre of the head outline. The outline search slipped 10 px on sand with the colour of the head, and the head looked 25 degrees too high. The check "head against the measured direction" did not show it, because the measurement itself was wrong.
- **Honest test:** `nosepx.py KIND`: distance between our drawn nose and the nose in the film in pixels. Always check the result in the picture, never against the intermediate value it was made from.
- `nosesolve.py KIND`: the neck point comes from the body (fits well), yaw and pitch are turned until our nose lies on the film nose. Camera from the side: only nodding can be seen, the turn stays straight. Looking up steeply: outline roll is not used.
- A fixed shift of the whole head (1-2 px, outline and nose say the same) is taken out with two independent hints: outline shift, and "looks straight ahead on average while going forwards".
- Result, worst 1 % of the frames: R6 16.6 -> 6.8 px, R15 10.2 -> 4.9 px.
- `headapply.py` starts from `mv/old/nohead/`: run `slidefix.py` **after** it again.

## 25. Checks of the finished files
- `timeshift.py KIND`: lays our pose of the frames i-3..i+3 over film frame i. The best shift is the time error (here 0.01 and 0.02 frames).
- `blendcheck.py` (Blender python) and `rbxcheck.py`: open the finished files and compare them with the calculation. Read the log of every export: one export stopped with an error and the old file would have stayed there unnoticed.

## 26. The solve is right, the build bends it: always compare the finished take with the solve
Found late, only by looking at the final film: in deep crouches a leg was twisted by 20 degrees, although the solved pose was right. The averages (0.9 % of body height) did not show it.
- **`qa_limb.py KIND`**: share of wrong-coloured pixels per limb and view, with a list of the worst stretches. Normal is 0.1-0.5 %, from 1.5 % on look at the picture. This finds a single twisted leg that every average hides.
- **`builddiff.py KIND full.npz solve.npz`**: how far did the build steps turn each part away from the solve? **`stagediff.py`**: which step was it?
- Cause 1: the foot lock rebuilt the leg as a pure hinge. The real leg has a small sideways turn in the knee (7-12 degrees); as a pure hinge the whole leg turned by up to 28 degrees although the foot moved only .02 studs. Now `legkeep.py`: shortest rotation of thigh and shin, the twist stays, zero movement gives the same pose.
- Cause 2: "nothing below the floor" lifted the knee. The film itself lets the edge of the shin dip up to .15 studs into the floor in deep crouches. Now .06 is allowed (`SHINTOL`).
- Cause 3: contacts were held over a long wander (up to .3 studs). Now .14 (`CUT`): a foot that still settles is not a contact yet.
- **Tested and rejected:** moving the whole body to keep the standing foot still (`bodydrift.py`). The picture got clearly worse (.453 -> .486), so the body was right.
- Rule: after every build step measure the picture again, not only the foot slide.

## 27. The last hidden limbs: bend like a hinge, and look for moves that smoothing slowed down
- **Hidden forearm in the body** (36 % at the climb to the right): first try "turn it out by the smallest angle in any direction" bent the elbow 70 degrees sideways. Rejected. An elbow or knee may only bend like a hinge. `hingeout.py`: for every frame the bend is chosen by picture cost + depth in the body, then the path is made smooth. Result 10 %, picture even a little better, bend 42-110 degrees. `hingeloop.py` does the same for a seamless loop.
- **Smoothing slows down a very fast move:** at a landing the shin folded up about two frames too late, frames before and after were right. Find it: cost of the smoothed solve minus cost of the raw solve, averaged over 5 frames, look at the top places with `cand2.py` (finished take | raw solve next to the film). Repair: `trackfix.py` for these few frames, then `splicelegs.py` puts only this limb into the finished take (soft ends). No full rebuild needed.
- **Is the second camera late?** `viewshift.py` measures the best time shift of each view alone. Here 0.00 frames for both, so a small difference in a fast dash is no camera delay.
- `exportall.sh` = finished take -> clips -> Roblox files, zips, Blender files (with the whole take as 112th action), checks. Always use it: by hand the zips once stayed old and the whole take was missing in the .blend.
- `finale2.sh` renders the R6 and R15 half of the comparison film separately and joins them, so one body can be corrected without rendering the other again.
