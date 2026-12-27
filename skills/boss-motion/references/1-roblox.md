# Roblox animation, skeletons, collision: rules for our nine bosses (27 Dec 2026)

Tags: **[D]** Roblox documentation or announcement, **[S]** Roblox staff in a forum thread, **[E]** developer/animator experience (not official), **[G]** my own guess, test it.
Links: `CD/` = https://create.roblox.com/docs/en-us/ , `DF/` = https://devforum.roblox.com/t/

## 1. Skinned meshes and cost

**Mesh and rig**
- Max 20,000 triangles per mesh, max 4 bones per vertex, no weights on the root bone, root at 0,0,0, bone scale 1. [D] CD/art/modeling/specifications . More than 4 gives spikes. [S] DF/2483885
- Bone and mesh names must all be unique. A bone with no weight is not imported. Model in a neutral pose, not pre-curled. [D] CD/resources/beyond-the-dark/custom-characters
- Few joints, only where movement is needed; Roblox's creature demo has 1 joint in the main body, the rest in tentacles and jaws. [D] same page
- No official limit for bones per mesh found. Comparison: an "advanced" avatar has 15 + up to 37 joints. [D] CD/avatar/character-bodies/specifications . Our 212 is about four times that.
- Automatic RenderFidelity switches detail at 250 and 500 studs. [D] CD/reference/engine/enums/RenderFidelity

**Writing bones**
- Write `Bone.Transform` only. Changing a bone's `CFrame`/`WorldCFrame` every frame makes an Animator rebuild the whole rig. [S] DF/4115334
- `WorldCFrame` returns the REST position. Read `TransformedWorldCFrame` for the animated one. [D] CD/reference/engine/classes/Bone
- No bulk method exists. Staff prototyped one: no measurable gain, because the cost is processing after the write. So the only lever is **fewer writes**. [S] DF/1337793
- Cost: about 0.002 ms per write on a Ryzen 3700X. [E] DF/2650723 . 212 bones = about 0.4 ms there; phones maybe 3 to 5 times more [G].
- One developer: 2,000 moving bones "borderline" 60 fps on PC, 290 "probably" fine on phones (not measured). [E] DF/2528802
- Resting bones were reported to cost render time too (2020, no fix announcement found). [E] DF/954296 . So removing bones may help more than freezing them [G].
- `Bone.Transform` is "ReadSafe": it cannot be written in parallel. Do maths in Actors, then synchronize and write. [D] CD/reference/engine/classes/Bone , CD/scripting/multithreading .
- Write in `PreSimulation` (documented for Motor6D; last Luau event before transforms apply). [D] CD/performance-optimization/microprofiler/task-scheduler

**Model setup**
- A moving skinned model WITHOUT a Humanoid gets its render clusters rebuilt while moving. Roblox's "highly effective" workaround: put a Humanoid in the model, then profile (costs memory). [D] CD/performance-optimization/improve
- Size and other property changes can also rebuild clusters; `updateInvalidatedFastClusters` over 4 ms is the warning sign. [D] same page. So no per-frame colour, size or transparency changes on the body [G].
- Pool bosses, but not at 1e6 to 1e9 studs: skinned meshes then "explode". 1e4 studs was much better, not perfect. [E] DF/3935163

**Culling, shadows, streaming**
- Bones never change collision or physical shape. [D] CD/art/modeling/rigging
- Meshes vanishing when bones are far from their vertices: reported, cause unconfirmed. [E] DF/2445493 . How the cull box of a skinned mesh is computed: no official statement found. **Test it.**
- A fully transparent skinned part can make the whole model vanish at the screen edge. [E] DF/3607367
- Occlusion culling for skinned meshes: rolled out for clients in 2025, not in Studio at that time. [S] DF/3932215
- Shadows are off below graphics quality 4. Docs advise no shadows on moving objects where possible. [D] CD/performance-optimization/improve
- SLIM (automatic far models) excludes animated models; NPC support planned for early 2027. [D] CD/workspace/streaming/slim , DF/4880208
- Phone budget for a whole scene: 500,000 triangles, 500 draw calls. [S] DF/3127146

**Script or Animator?**
- Since 29 April 2026 the engine throttles Animators by distance, screen size and load, also for client-only characters. `PreferLodEnabled=false` is only a hint. Claimed: 25 to 30 % less animation CPU in crowds. [D] DF/4568218
- Our script is outside this, so we must build our own level of detail [G]. Others also skip the Animator for speed. [E] DF/4603494

## 2. IK, joints, graphs, easing

- **Joint upgrade:** avatars move from Motor6D to AnimationConstraint; forced for all games planned "by end of the year". Not our bones, but check every script that touches PLAYER `Motor6D`, `C0` or `C1`. [D] DF/4656414
- **Animation Graphs:** live since 15 July 2026 (Blend1D/2D, masks, additive layers). [D] DF/4739840 . State machines are still beta. [D] DF/4921939 . Official root motion: mid 2027. [D] DF/4880208
- **IKControl** works on Bones, needs a Humanoid or AnimationController with an Animator, has Pole, Weight, Priority and SmoothTime (default 0.05 s). [D] CD/reference/engine/classes/IKControl . No reason to switch from our solver [G]; copy the ideas: pole target, joint limits (docs: wrist cone 80 degrees), slight smoothing. [D] CD/animation/inverse-kinematics
- **Priorities:** Core, Idle, Movement, Action to Action4; per joint, higher wins until weights reach 1. [D] CD/reference/engine/enums/AnimationPriority .
- **Easing:** old `Cubic` has a known reversed-direction bug; use `CubicV2`. [D] CD/reference/engine/enums/PoseEasingStyle .
- **Curves:** stay with quaternions; converting to Euler cannot be undone and risks gimbal lock. [D] CD/animation/curve-editor

## 3. Faces

- FaceControls drives a hidden facial rig made at import. The face bones are then NOT reachable by script. [D] CD/reference/engine/classes/FaceControls
- Needed: head mesh, root face joint under the head joint, one pose per frame, exact FACS names (`Frame0`, `Frame1`...), mouth and eye bags, preferably under 50 face joints. [D] CD/art/characters/facial-animation/create-basic-heads
- On a one-mesh monster without a Humanoid: **not documented, not found**.
- Advice [G]: keep normal bones for our bosses: jaw, 2 brows, lids, eyes, 2 lip corners, tongue (10 to 14 bones). Works with our clips.

## 4. Collision with big animated bosses

**Facts**
- Roblox recommends own collision from invisible simple parts; Box is cheapest. [D] CD/performance-optimization/improve
- Roblox's own creature demo moves parts each frame with `part.CFrame = bone.TransformedWorldCFrame * offset` in `PreSimulation`. [D] CD/resources/beyond-the-dark/custom-characters . The standard answer for hitboxes too. [E] DF/1622066
- Long limbs: one part between two bones, length = distance. [E] DF/2020021
- Moving a part costs about 0.023 to 0.03 ms, over ten times a bone write, so keep the number small. [E] DF/2620118
- A part moved by CFrame does not carry players. [E] DF/1162431 . `Touched` does not fire from CFrame moves. [D] CD/workspace/collisions
- Flinging: usually a much heavier UNANCHORED enemy; fix = collision group that ignores players. [E] DF/3164867 . Another cause: hitboxes welded to the player. [E] DF/3273350
- Ownership cannot be set on anchored parts. [D] CD/physics/network-ownership . Client-only anchored parts avoid the topic [G].
- `Blockcast`, `Spherecast`, `Shapecast` miss parts that ALREADY overlap at the start; `GetPartsInPart` finds them. Limits: block 512 studs, sphere radius 256, distance 1024. `GetPartBoundsInBox` tests only bounding boxes. [D] CD/reference/engine/classes/WorldRoot
- Camera: a part blocks it only with transparency below 0.25 AND CanCollide on. (Roblox's own script, public mirror) https://github.com/MaximumADHD/Roblox-Client-Tracker/blob/roblox/scripts/PlayerScripts/StarterPlayerScripts/PlayerModule.module/CameraModule/ZoomController/Popper.lua . So with CanCollide off the camera can go INSIDE the boss; invisible parts do not stop it.

**Recommended build [G, from the facts above]**
1. Boss mesh: CanCollide, CanTouch, CanQuery all off.
2. 8 to 16 invisible anchored client-only blocks/balls (feet, shins, thighs, hips, chest, head, forearms, hands), placed from bones in `PreSimulation`, after the pose is written.
3. Slow parts (standing feet, hips): CanCollide on. Fast parts (hands, weapon, tail): CanCollide **off**.
4. Fast parts push softly by sums: closest point on a capsule (two bones + radius), player moved out sideways only, at most 30 to 40 studs/s, never down.
5. Knockback is a set velocity from the hit logic, never physics overlap.
6. No standing on the boss: ball-shaped tops, or slide off after 0.3 s.
7. Water shots: raycast only against these parts (Include filter), not the mesh.
8. Server: keep the sums, but use hand/foot positions from the SAME clip time (small table per attack, 10 to 20 samples/s); lenient for latency. [E] DF/3002930
9. Camera: push it out of a chest/hip capsule. Avoid fading the mesh (cluster rebuild, vanishing bug).

## 5. Professional versus amateur

**What Roblox animators say**
- No "twinning": not all bones keyed on the same frame. Offset parts; overlap everywhere except the root. [E] DF/225752
- Limbs move in arcs, not straight lines. [E] DF/225752 , DF/1293802
- Order: wind-up, hold, fast swing, overshoot, settle. [E] DF/3091970
- Punch very fast, stop abruptly, return slowly. [E] DF/2042214
- The body follows the arm 1 to 2 frames later. [E] DF/1741255
- Weak hits come from easy recovery: show effort AFTER the hit. [E] DF/1875328
- Idle loops long enough that nobody notices the repeat; watch each for 30 s. [E] DF/1025384 , DF/224230
- From Skullgirls (non-Roblox): silhouette first; even 1 frame of anticipation helps; 1 overshoot frame adds power. [E] https://80.lv/articles/tips-on-making-fluid-and-powerful-animations

**Timings**

| Thing | Value | Source |
|---|---|---|
| Player punch wind-up | 0.2 to 0.3 s, active 0.4 to 0.5 s | [E] DF/4213276 |
| The Strongest Battlegrounds M1 startup | 9 to 15 frames (0.15 to 0.25 s if 60 fps) | [E, fan site] https://rblxguide.com/games/the-strongest-battlegrounds/updates/best-character-for-beginners |
| Signal + attack, minimum | 0.34 s (Dark Souls 3 analysis) | [E] https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3 |
| Damage window | 2 to 4 frames | same |
| End pose before return | at least 0.17 s | same |
| Hit-stop light / medium / heavy | about 9 / 11 / 13 frames at 60 fps (fighting games) | [E] https://sonichurricane.com/?p=1043 |

**Starting values for our bosses [G]** (phone, touch, latency, giant size)
- Light 0.5 to 0.7 s wind-up, heavy 0.9 to 1.3 s, ultimate 1.5 to 2.5 s; the last 0.1 to 0.2 s is a near-still hold.
- Strike 0.10 to 0.20 s, impact hold 0.08 to 0.15 s, recovery 0.8 to 1.5 s (shooting window).
- Hit-stop only on the boss pose (4 to 8 frames), never on player controls.
- Small screens: the wind-up must clearly change the outline.
- Bigger = slower: a 60-stud boss needs about 1.9 times the step time of a 17-stud one (square root of size, pendulum rule).

## 6. Checks we can run on our bosses

1. **Weights:** max influences 4, root weights 0, bones without weight = 0, triangles per mesh at most 20,000.
2. **Bone budget:** list bones that move less than 1 degree and 0.05 studs in ALL clips; remove or merge. Goal: at most 120 moving bones on phones [G].
3. **Write cost:** time our loop per boss on a real phone. Goal: 1.5 ms average, 3 ms worst [G]. Skip bones that changed less than 0.1 degree.
4. **Own level of detail:** near = every frame; far (body under about 25 % of screen height) = 30 updates/s, no fingers/face; off-screen = hips and attack bones only [G].
5. **MicroProfiler:** `updateInvalidatedFastClusters` under 4 ms; compare with and without a Humanoid in the model.
6. **Code search:** no per-frame writes of Bone `CFrame`/`WorldCFrame`, body `Size`, `Color`, `Transparency`; no pool position beyond 1e4 studs.
7. **Culling:** in each extreme pose (arm stretched, jump, death) keep only the moved limb on screen. Limb gone = fail.
8. **Collision fit:** at 20 poses per attack, distance from proxy to visible surface at most 5 % of boss height; hit area versus visible limb error at most 1.5 studs.
9. **Fling test:** player at the feet, in the hand path, between the legs, through all attacks: never above 60 studs/s without planned knockback, never below the floor.
10. **Camera test:** back to the boss, back to the wall, full circle: 0 frames with the camera inside the body.
11. **Feet:** foot slide while planted under 0.1 studs per frame; foot height error under 0.2 studs.
12. **Twinning:** per attack, share of bones whose speed peak lies in the same frame. Over 60 % = robotic. Expected order: hips, chest, upper arm, forearm, hand, each 1 to 3 frames later.
13. **Arcs:** hand path in the strike deviates at least 8 % of its length from a straight line.
14. **Attack phases:** measure them from hand speed; compare with section 5. Damage within 2 frames of the visible hit.
15. **Outline:** black wind-up silhouettes at 200 px side by side; each attack recognisable.
16. **Dead time:** no bone chain completely still for over 0.5 s in idle; blinks 3 to 6 s apart, irregular.

Thresholds in this section without a source above are my starting values [G], not standards.
