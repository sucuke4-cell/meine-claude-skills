# 2. Pose extraction: analysis by synthesis
Pose trackers for humans fail on block characters. Instead: render the rig, compare with the video, correct the pose, repeat.

- **Model** (`rig.py`): boxes with parent, joint points C0/C1, forward kinematics `W_i = W_p R_i`, `T_i = T_p + W_p c0_i - W_i c1_i`.
- **Renderer** (`render.py`, numba, no GPU): ray-box per pixel -> class image (6 colours, skin, letter).
- **Cost:** blurred class images, observed vs rendered, `sum w (r-o)^2`, plus priors: hinge limits, hand/foot/head near rest, previous pose. The blur (sigma 3 -> 1 px) makes the cost smooth; go coarse to fine (scale .25 -> .5).
- **Solver:** Gauss-Newton with numeric Jacobian. Rotations are updated on the manifold: `R <- R exp(d)`. Damping goes up when a step does not help.
- **Local minima are the main problem** (box colours repeat, L/R legs look alike). Cures that worked:
  1. random limb search (`limbs()`): hundreds of leg/arm guesses, keep 5, shrink the noise;
  2. always also try *left/right swapped* limbs;
  3. two start guesses per frame: last pose and last pose + 0.8 x last change;
  4. closed-form size/centre correction (`rescale()`): the coloured blob's height gives depth. Cost fell from 250+ to 70-100 when the character started walking;
  5. fit from both time directions and join at the cheapest frame (`link.py`).
- **R6 legs leave the joint.** Good R6 animators slide the leg block up and forward to fake a bent knee. With rigid joints the fit jumps (leg pitch +45 to -58 degrees in one frame). Let R6 limbs translate (prior weight 2.5-6 per stud^2 instead of 40) and search translations too -> cost 80-130 fell to 50-65.
- **Head:** a head is nearly round, so its yaw is unstable. Read it from nose and eyes (`headinfo.py`) or keep it near the torso.
- **Show it.** After each run lay the render beside the video for 8-12 frames. A low cost is not proof.
