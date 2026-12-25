# From stiff parts to a living body (2026-12-25)

User about a boss film made of 15 rigid parts: "good, but the attacks are far too stiff and not fluid enough, I think it is the skeleton."
They were right. More poses or more effects do not help a body that cannot bend. Checked in our own film renderer, not in Roblox Studio.

## 1. The body must be able to bend
- Real bones with soft weights: 4 to 6 in the spine, 2 neck, head, jaw, ears, clavicle + 3 per arm, 4 per leg (animal legs have a hock), fingers, 8+ in the tail.
- Weight every vertex only to the chain it belongs to (arm skin never follows the spine by distance alone).
- Hard tufts of fur: whole tuft on ONE bone at its root, with a little lag. Smooth weights make them melt.
- The look at rest must stay identical. Compare a picture before and after.

## 2. How a hit is built
1. Load: hips go back and down, spine twists away, the striking arm goes behind the body, head stays on the target.
2. Release in order: hips, chest, shoulder, elbow, hand, claws. About 0.02-0.04 s between each. That delay is the fluid look.
3. The hit passes THROUGH the target. The hand never stops at the contact point.
4. Overshoot, tail and fur arrive late, then the body settles. The next hit starts out of that settling, never from the idle pose.
- Curves through the keys without a stop at every key (monotone cubic). Ease in/out per key = robot.
- Turn the palm into the swing. A hand that keeps its angle looks like a paddle.
- Head: stabilise it in world space. It looks at the target while the chest turns.

## 3. Feet and hands on the floor
- Foot contacts are planned steps with IK. Planted = fixed point in the world. Let go when the limb would stretch too far.
- Gait from distance travelled. Gallop: spine folds and opens once per stride, all four paws leave the floor.
- Print the slide in studs for every contact and accept only a very small one (ours: 0.14 studs for a 20-stud body).
- Take the footstep sounds from the same contact list. Then every paw is heard exactly when it lands.

## 4. Camera and light for a dark creature
- Follow a smoothed body centre, not the root and not the head. Check that head and claws stay inside the frame in every shot.
- Get close and low during combos. A wide shot hides the detail that was animated.
- Dark fur needs a rim light and a slightly stronger fill, or all folds disappear.
- Light trails only in the 0.1-0.3 s of a real strike, thin, from the claw tips. Always-on trails become white blobs.

## 5. Check
Make strips of 6 pictures per strike, 0.06-0.1 s apart. Each picture must differ in hips AND chest AND hand. If only the arm changes, it is stiff.

## 6. Two-legged bosses: use real recordings
Do not write poses for humanoid bosses by hand. Skill `real-motion`: recordings of people, feet pinned, weapon path solved, every frame checked. The elbow comes from the place of the hand (`natur.json`), the shoulder blade helps at most 24 degrees. For four-legged ones the rules above stay.
