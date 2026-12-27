# 3. From raw poses to good motion
**Smoothing** (`clean.py`, `mvclean.py`): robust local quadratic regression, frame by frame. Weight = time kernel x confidence (low cost = high weight) x outlier weight `1/(1+(e/rob)^2)`. Quadratic, so peaks (kick, snap) keep their height; a plain average would make them soft. Rotations: regress `log(R_ref^-1 R)`. Depth gets a wider kernel because one view hardly sees it.

**Loops** (`mvclean.loop`): find the period T by comparing the pose with itself T frames later (part directions, not angles). Then run the *same regression over the phase of the cycle*. All visible cycles are averaged and the seam closes by construction. Never cut and cross-fade by eye.

**Foot contacts** (`footlock.py`): mark stances (sole low, sole speed near zero, or equal to minus the travel speed). During a stance the sole position is the median, heading changes slowly. Hip-knee-ankle by two-bone IK:
`x = (A^2 - B^2 + D^2) / 2D`, `h = sqrt(A^2 - x^2)`, `knee = hip + e x + pole h`.
- Leg almost straight -> the knee side is undefined and flips. Fix: average the pole vector over neighbours, weighted by how bent the knee is (`poles()`).
- Do not start a stance too early: it pulls the kicking leg. Blend in/out over 3 frames.
- R6 has no knee: hold the sole, let the leg slide in the hip, and raise the body only as much as needed (`r6conv.py`).
- Feet under the floor: push up along the direction that moves the least in the picture (`raise_dir`).

**Body mechanics to check on every attack** (from the reference, not from taste): hips start 1-3 frames before the kicking leg; torso leans against the leg; support foot pivots, does not slide; arms go against the hips; fastest frame is the one before contact; after contact the limb brakes over 3-6 frames; landing = feet, then hips down, then chest, then arms.

**Transitions:** keep the end pose of A and the start pose of B from the video when it shows the change. Otherwise blend with matched feet: change clips when the same foot is down.

**Techniques only on demand:** anticipation, overshoot, smear and hit-stop go in only where the reference has them.
