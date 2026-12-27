# 7. Second measurement: how to get from "good" to "very close"
What was learned when the first rebuild already looked right, but was not close enough. Do these steps **before** building loops.

## 1. Measure every camera, for every frame
- A small second view (inset, mirror, replay window) is often **not** fixed. Solve its angle and offset per frame first (`calcam.py`, `campath.py`, `campath2.py`), then the poses.
- A fitted camera offset can **hide a wrong pose**: body and camera move together and the cost stays low. Use a landmark the body does not touch (horizon, hills, posts: `hills.py`, `camtrack.py`).
- Two recordings of the same take stutter independently. Scan the time shift of each view alone (`lagscan.py`, `timescan.py`), correct it, then compare.

## 2. The shadow is a third camera
A hard sun shadow on a flat floor shows the figure **from the sun**. It answers what both cameras cannot: how high a foot really is.
1. `shcal3.py KIND solve.npz step`: solves floor height, sun direction and how much the soft edge shrinks the shadow. Check the floor height against idle soles.
2. `refit3.py`: refines each pose with both views + shadow. A pose is only taken when pictures **and** shadow together improve.
3. Mask everything grey that is not shadow (key display, painted lines), or the fit walks towards it.

**Never press the feet onto the floor "because feet belong there".** The first build did. The shadow proved that this walk really hovers .3-.5 studs at push-off, and the pressing had pulled the whole body out of place. Only soles that stand still go to 0. Nothing goes below the floor.

## 3. Pose search that does not get stuck
- Strict cost: edges and colours **per body part**, in both views (`refit2.py`). A big part must not hide the error of a small one.
- White undersides and printed letters count: they tell which way a face points.
- Wrong valley? Jump: mirror the limb, take the pose of the same gait one cycle later, take the other rig's pose (`hop.py`, bank files). Keep the best after a short refine.
- An unreachable goal makes the search run forever: compare with the running median of the neighbours.

## 4. Smooth by picture, not by taste
`mvsmooth.py` tries five window widths for every body part and frame and keeps the widest one that does **not** make the pictures worse. Hits stay sharp, slow parts get calm (jitter about 7x smaller, picture cost +0.3 %).

## 5. Rebuild without spoiling it
After every build step, run the picture cost again (`buildcost.py`). It found three harmful steps here:
| Step | Damage | Cure |
|---|---|---|
| lowest sole always forced to the floor | cost .77 -> .96 | keep measured height, correct only a slow drift (max .04) |
| whole sole pinned flat | leg turned away from the video | hold only the corner that carries the weight (`contactfix.py`) |
| lifting the whole body when one sole dips below the floor | body hops | bend only that leg |

## 6. Look
- `strip.py`, `zoompair.py`, `footzoom.py`, `builtview.py`: original, solve and build side by side, at the **worst** frames, not at nice ones.
- Match sun, shadow and floor colours of the comparison film to the original (`colfit.py`, `sunaz.py`). Otherwise the eye sees the light, not the motion.
- Soft effects: compute them per pixel. Rings made of few triangles show bands.
