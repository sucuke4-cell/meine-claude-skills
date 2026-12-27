# 11. Good average, still wrong: turned parts, hidden pelvis, light arcs
Lessons from round 4 (both jobs). Every number in the report was already green and the pictures still had visible faults.

## 1. "How far is the face away?" does not see a turned part
A torso can lie on the right spot and still lean 17 degrees too much. The shift test (`qa_pic.py`, `qa_kkspic.py`) moves a face until it fits and never turns it.
- `qa_rot.py KIND` (moveset) and `qa_rotpic.py film.mp4` (finished comparison film) also **turn** every coloured face, 4 degree steps, and list frames with 8 degrees or more.
- Before calling a listed frame a fault, solve that one part again for **both** cameras. In 10 of 10 leg frames checked, the common best was within 4 degrees of our pose: the single view had been misleading.
- Report both numbers. Say how many frames stay over the limit.

## 2. The pelvis hides behind the shirt
When the leg does not fit, do not only search the leg. In frames 31-38 of the kick the pelvis was up to 29 degrees wrong, and thigh, knee and foot had been bent to make up for it. `kpelvis.py` lets pelvis and legs move together, chest and head stay where they are (root shift takes up the difference). `kpelcalm.py` keeps the change quiet where the body stands nearly still.

## 3. Knees and elbows are not perfect hinges
In fast moments the film shows a small twist (median under 1 degree, up to about 5). `kfree.py` allows it at a price. It lowers the picture cost by about 4-6 %, but it also adds shiver.
`kcalm2.py old new out` keeps the **change**, not the pose, and smooths it by the speed of the joint itself: wide window when the joint rests, almost none in a strike. Two thirds of the gain stayed, the shiver went back to the old value. Pin the feet again afterwards (`kfinal.py`).

## 4. A number needs its frame of reference
"Largest turn per frame" was 58 degrees in the joint (thigh against hip) and 86 degrees in space (lower leg, because the hip turns too). Both are right. Always write which one.

## 5. Two faces in one plane
The game draws chest over hips where both lie in the same plane. `rig.over()` makes parts 0.8 % bigger or smaller **for the picture only**, otherwise the comparison shows a wrong colour patch that is no pose fault.

## 6. The arc after a round kick is a flat circle that stands still
It looks like a trail that hangs on the foot, but it is not: the arc appears whole at the hit and then stays in the room.
- `ringfit.py`: click 6 to 12 points on the arc in both recordings, it solves centre, tilt and radius of one flat circle (use the real time of each film frame and the camera shake). Reached: 0.9 to 2.4 pixels rms.
- It does not fade, it gets **thinner**: bright core in the middle, black tips with a fine green line.
- End the foot trail within one frame after the hit, otherwise two arcs cross.
- Stars that hang in the air: triangulate them from both views, residual under 5 pixels = same star, over 15 = two different ones (random particles).

## 7. Sparks
- Compare the **spread** (`sparkstat.py`: how many green pixels per distance and direction, film against ours) before drawing prettier shapes.
- Life of a leaf: long, slim, mint hot core at first; later short, saturated green, thin black tails; then small diamonds that sink slowly.
- Directions from a random generator clump and cross each other. Spread them evenly over the sphere, then add a little noise.
- Check which colour order the canvas uses (BGR here). Yellow-green instead of mint was only that.

## 8. Look at floor effects from straight above
In the camera picture a cracked floor looks "about right" for a long time. Unrolled to a view from above (`webcmp.py dir out.jpg frames height`), film and rebuild side by side, the wrong shape is obvious at once.
- Take the median over 12 frames while the pattern stands still: everything that moves in front of it disappears and the pattern is readable.
- Broken glass (`glass.py`) = straight rays with thin tips, short crooked rungs, some broken off, panes that are bright on one side only, black patches between them. Curved, evenly spaced rungs make a spider web.
- Then compare **shares** per ring (dark, green, mint: `floordark.py`), not single lines: the pattern itself is random.
- Never let several workers create the same texture file at once: write it under an own name, then rename.

## 9. Work habits that saved the result
- Never reuse a module name for two versions: a background job imported the wrong one.
- After a change on one part, re-check the parts that hang on it: feet on the floor, slide, limb in body.
- Films that take hours: wait until body **and** effects are final, then render once.
