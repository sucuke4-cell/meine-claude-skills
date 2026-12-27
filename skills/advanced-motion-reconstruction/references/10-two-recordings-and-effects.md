# 10. Two views can be two recordings, and how to copy effects
Lessons from the Kick Kick Slam (244 frames from the side, 244 from behind, R15). Status: used on **one** film, so treat the numbers as a starting point.

## 1. Two views of one move are often two recordings
Sign: the fit is good in each view alone, but no pose fits both, and the misfit is largest where the figure moves fastest. The film showed the same move recorded twice. Each recording has its own stutter (repeated frames, then a double step) and its own phase.
- `kicktime.py` finds repeated frames and the best shift per frame. `jointtime3.py` then solves the real time of every film frame per view **and** one sharp track together. `timeall.py` writes the times of all frames.
- Result here: shift up to 1.25 frames. Picture cost 102 when the track is laid beside the film evenly, 61 at the measured times. The pose was right, the clock was wrong.
- Do not average the two views: that blurs every hit. Keep hit stops hard.
- Comparison films show our motion at the time the film frame really shows, and the report says so. The delivered animation runs evenly (1 frame = 1/60 s).
- Frames without movement carry no time information. Their time is interpolated: say how many.

## 2. Contacts after a new track
`kfinal.py` pins the feet again, `kksslide.py` measures at the **real** contact point. A foot that turns on its toe "slides" at the sole centre (7 % here) and stands still at the toe (0.7 %). Always name the point that was measured.
`kneesoft.py` spreads single-frame joint snaps over the neighbours, but only where both films agree.

## 3. The opponent is an animation too
`dummy2.py` measures tilt and place per frame, `dummy3.py` fits one common hit reaction to all light hits and a fall for the last one. Between hits he stands perfectly still, that is what makes the hits feel hard. `export_kks.py` writes him as own R6 and R15 clips (all movement in the root joint) and the measured start distance.

## 4. Copying effects (`vfx3.py`, pictures with `vfxvid3.py`)
1. **Body first.** Effects start when the motion is final, because trails hang on the foot path.
2. **Clock:** order all film frames of both views on the real time axis, then write down per event: first frame, peak, end. Here: floor light on, star .9 frames later, opponent white after that.
3. **Colours:** measure them with a pass that knows which pixel belongs to which face (`calcol.py`). Looking at a picture is not enough, glow changes everything around it.
4. **Place:** a flash centre seen from two views can be triangulated. Rings: fit the height too. The wind rings hover 1.0 studs above the floor and share the centre of the crack web; my first guess was half a stud off and never matched both views.
   - `ringpolar.py` "unrolls" a flat ring: angle to the right, radius upwards. A brush stroke becomes a bar, so its tail and head angle can be read frame by frame. Check the picture scale first (here 720 pixels = 360 degrees), I misread it once.
5. **Floor marks:** turn the film floor to a view from straight above (`floormap.py`), then cracks and webs can be measured like on a map. Look at the **shape** there too: the film had angular plates of .8 to 1.8 studs with lines that are thick at the corners, thin in the middle, and long pointed branches outside. My first net was an even honeycomb. From the normal camera both looked "dark net", from above the difference was obvious.
   - `floordark.py` gives the share of dark, green and mint pixels per distance from the centre, film against ours, per frame. It also gives the fading curve: the web stayed bright 10 frames too long before I measured it.
   - Light: `floorlight.py` (light on the floor per distance and frame) and `hitlight.py` (per hit). Here only the green channel rose, with a straight fall over 8 studs for hits and 22 for the slam.
6. **One layer at a time** next to the film (`zoomfx.py`, both views, large crops). Order that worked: slash trail, flash, needles, rings, floor, smoke, stones, sparks.
7. **Random particles** (sparks, stones, shards, turn of the crack picture) differ between the two recordings. They cannot match in both. Copy number, size, speed, colour and life time, and say that in the report.
8. Drawing order matters: stones inside a crater have to be drawn after the glow, otherwise they vanish.

## 5. Last look: the eight worst frames
After the numbers fit, put 8 neighbouring frames around the biggest hit side by side at high zoom, film above, ours below, both views. That is where the missing layers showed: patchy green mist inside the ring, dozens of short black hair lines over the crater, a last glow at the foot. No number had complained about them.

## 6. Traps
- A ribbon that turns toward the camera needs one continuous side vector. Choosing the sign per point flips it in the middle of the arc and makes a kink that only one view shows. Carry the sign along the path.
- Look at **every** hit in **both** views at high zoom, not only at the biggest one. The kink sat in hit 4 from behind and had survived several rounds.
- Bright effects lie over the white flash of the opponent, dark ones turn pale under it. Mixing both the same way cuts off the star.
- Check Luau files with `luaucheck.sh` (Roblox' own compiler), plain Lua does not know the types.
- A helper called `mid` was hidden by a number called `mid`: use long names in big effect files.
- Delete the old picture before a test render. A failed run otherwise shows you yesterday's result.
- Rate the move **without** effects as well (`vfxvid3.py ... nofx`). Glow hides bad poses.
