# 1. Video analysis and camera calibration
**First, always:** read every frame, not samples. `ffprobe` for size, fps, frame count; look for hard cuts (mean frame difference) and for split screens (several rigs or views in one picture).

1. **Timeline.** If the video shows keys on screen (HUD), read them per frame (`hud.py`): exact start frame of every move, for free. Otherwise mark contacts by hand (first frame of each hit flash, foot down, take-off, landing).
2. **Coloured, lettered faces are the best marker you can get.** Every face = one colour + one letter -> which side of which part is seen, and whether it is mirrored. Classify pixels into colour classes (`classify` in `fit.py`, `cls2.py`) before anything else; lighting changes the brightness, not the class.
3. **Are two views the same take?** Compare event frames (flash frames, foot contacts) in both views. In kick.mp4 view 2 is view 1 + 244 frames, exactly the same animation -> both views are fitted together. If the times differ, treat them as two takes.
4. **Camera.** Pinhole model: focal length, position, rotation. Sources, best first: floor grid (known cell size; `gridl.py`, `camsolve.py`), horizon line (gives the pitch), a standing character of known size, vanishing points of boxes. Refine camera and pose together over 5-10 frames (`calib2.py`), then **freeze** the camera.
   - Projection used here: `x = cx + f*X/Z`, `y = cy + f*Y/Z` in camera axes (y down). A wrong y sign was a real bug; test with a point you know.
   - A chase camera that follows the character gives the motion **relative to the character root**, which is just what a Roblox animation needs. World travel then comes from the stance feet.
5. **Honesty.** Write down what is not visible: a leg behind the body, frames under a flash, depth along the view ray. Mark those values as estimated.
