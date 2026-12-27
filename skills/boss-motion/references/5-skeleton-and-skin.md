# 5 Skeleton and skin weights: how it is built and tested

Research 2026-12-27, web only. Labels: **[M]** measured in a paper, **[D]** official documentation, **[O]** opinion or teacher, **[C]** own calculation (test tube, Python), **(E)** page refused automated reading, only the search extract was read.

## 1. What auto-riggers do

- **Meshy** [D]: you set about 12 markers (chin, shoulders, elbows, wrists, groin, knees, ankles). Humanoid, four-legged "dog", beta "Smart Rig" for the rest (GLB only, no animation library). Best in T/A pose with gaps between limbs. **No face bones, no tail physics**. Own help lists: bad limb deformation when proportions are not human, clipping, wrong bones. https://docs.meshy.ai/en/webapp/guides/3d-model/rigging
- Meshy API [D]: 9 name templates (Mixamo is default), fingers optional and only for clearly separated fingers, no fingers on quadrupeds, limit 380,000 triangles (web guide says 300,000), output GLB/FBX. No bone list, no word on twist or corrective bones. https://docs.meshy.ai/en/api/v2/rigging
- **For us** [O]: our skeletons already have more than Meshy gives (jaw, cloth, chains). Missing: twist, helpers, face, testing.
- **Mixamo** [D](E): two-legged only; extra limbs, wings, tails, big hair, asymmetry or loose parts may fail. https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html
- **AccuRIG 2** [D]: 19 body joints plus fingers; hard-surface binding and weight editing only in the paid version. https://www.cgchannel.com/2025/07/rig-and-animate-3d-characters-for-free-with-accurig-2-0/ (E), https://actorcore.reallusion.com/static-page/auto-rig/pre_page/accurig/accurig.html
- **Tripo** [D](E): biped, quadruped, hexapod, octopod, avian, serpentine, aquatic. https://developers.tripo3d.com/en/docs/animations-rig
- **How papers place joints**: RigNet predicts joints, then a tree; UniRig and SkinTokens write the skeleton as a token sequence. Weights come from bone-to-point attention, often helped by distance measured *inside* the body. https://arxiv.org/html/2504.12451 , https://ar5iv.labs.arxiv.org/html/2005.00559

**Quality measures used** [M]

| Measure | Meaning | Good values |
|---|---|---|
| J2J / J2B / B2B | average distance joint-joint, joint-bone, bone-bone against an artist rig | RigNet 3.9 / 2.4 / 2.2; TokenRig (2026) 2.9 / 2.0 / 1.5 (all x 0.01 of model size, same data set) |
| Skin L1 | mean weight error | 0.015 (TokenRig) to 0.043 (RigNet), same data set |
| Deformation distance | vertex error over 10 random poses | 0.0043 (Puppeteer) to 0.0087 (voxel binding) |
| E_def | each joint turned 30 degrees, worst vertex error | shows "sticking" that weight numbers miss |

Sources: https://arxiv.org/html/2602.04805 , https://arxiv.org/html/2508.10898v1 , https://arxiv.org/html/2608.11272

- These need an artist rig as truth, which we do not have. **SkinTokens also uses four scores without truth**: joints fill the body, bones lie inside the mesh, every vertex bound and at most 4 bones, edges do not stretch in about 5 random poses. We can copy those (last section). https://arxiv.org/html/2602.04805
- Known faults of AI rigs [M]: weights bleed onto separate pieces, fingers over-smoothed, ears and horns missed.
- Artist rigs average only 1.3 to 2.0 bones per vertex [M], derived from table 1 there.

## 2. Joint placement and bone axes

- Limb: first a straight line shoulder-hand and hip-ankle, then a *slight* bend at elbow and knee, so the bend direction is clear [D](E). https://docs.blender.org/manual/en/dev/addons/rigify/bone_positioning.html
- Elbow: towards the back, near the surface. Shoulder: middle of the joint, slightly higher and further out than the armpit line. Clavicle: starts near the body centre, slightly in front. Test: elbow above the head, hands meet behind the back [O]. https://www.sites.google.com/site/mayariggingwiki/rigging-notes/rig-fundamentals/joint-placement
- Hip: thigh starts further forward than the spine base; pelvis bone at the tailbone height. Thigh and shin about equal length. Spine: halfway between body centre and back. Head joint: at the lower edge of the ear. Thumb: about 45 degrees to the fingers; joints high in the finger; palm bone at least for the little finger [O]. Same source.
- Animal hind leg: three bones of similar length, first and third parallel [O].
- Jaw hinge: slightly in front of and below the ear [O](E). https://origin-www.lynda.com/Maya-tutorials/Getting-jaw-pivot-right/2833037/2996104-4.html . On wide opening the real pivot slides forward, so add a small forward shift [M](E). https://studios.disneyresearch.com/?p=38499
- Spine: one bone for stiff zones (pelvis, ribcage, head), two for flexible zones (belly, neck) [D](E). Rigify page above.
- Axes: one axis always runs along the bone; elbow and knee turn around **one** axis only [O]. https://www.pluralsight.com/resources/blog/software-development/rigging-guideline-artist-whats-important-good-rig
- Fingers: recalculate roll for the whole finger together, thumb separately [D](E). Rigify page above.
- Roblox [D]: root at 0,0,0 and **without weights** (Studio drops them), bone scale 1, rotation 0, max 4 bones per vertex, max 20,000 triangles per mesh, symmetry where possible. https://create.roblox.com/docs/en-us/art/modeling/specifications.md , https://create.roblox.com/docs/en-us/art/modeling/skin-a-humanoid-model.md

## 3. Deformation quality

**Why skin collapses.** Roblox-style linear skinning mixes matrices. Between two bones with relative turn d the skin keeps only cos(d/2) of its thickness: 60 deg 87 %, 90 deg 71 %, 120 deg 50 %, 180 deg 0 % [C]. The 180-degree case is shown in Kavan's course, which also says **repainting weights cannot repair twist collapse; extra bones can** [M]. https://www.skinning.org/direct-methods.pdf

**The fix is proven and fits our limits** [M]: Kavan 2009 adds a few "blend bones" that turn part of the way. **10 to 15 extra bones for the whole character** cut the error to 3 to 5 % (5 to 8 % on unseen motion); still max 4 weights, average influences 1.3 to 2.0. Shoulders bring the largest gain. On a bent and twisted tube: plain 61.5 %, one half bone 24.5 %, several 4.6 %. https://users.cs.utah.edu/~ladislav/kavan09automatic/kavan09automatic.pdf

**Rule**: at most 36 degrees between neighbouring bones keeps 95 % thickness, 52 degrees keeps 90 % [C].

| Case | Extra bones | Thickness [C] |
|---|---|---|
| Forearm twist 80 deg | none / 2 at 1/3 and 2/3 | 77 % / 97 % |
| Twist 90 deg | none / 1 / 2 / 3 | 71 / 92 / 97 / 98 % |
| Elbow or knee bend 120 deg | none / one half bone / two | 50 / 87 / 94 % |

A Blender add-on seller reports nearly the same: 50 % to 89 % at 120 degrees [M, vendor](E). https://superhivemarket.com/products/joint-fix/docs

**Twist bones**
- Epic places the two upper-arm twist bones at 1/3 and 2/3 of the length [D]. https://dev.epicgames.com/documentation/metahuman/metahuman-stylized-character-body-rig-editing
- UE5 Manny: two twist bones per limb part, as **leaf bones** of the limb, not chained [O](E). https://www.reallusion.com/FeedBackTracker/Issue/Inconsistent-twist-bone-hierarchy-in-Unreal-Engine-skeletons
- Follow value = position along the bone (middle = 50 %) [D]. https://cascadeur.com/help/rig/advanced_rigging/advanced_rigging_techniques/twist_bones
- Forearm measures twist from the **wrist**, upper arm from the **shoulder** [D]. https://dev.epicgames.com/documentation/metahuman/authoring-swing-and-twist-in-maya?lang=en-US . In practice [C]: forearm twist bone gets +f x hand twist (f = 1/3, 2/3); upper-arm and thigh twist bone gets -(1-f) x own twist, so skin at shoulder and hip does not wring. Skin weights along the limb: by position, linear between the two neighbouring bones (2 per vertex).

**Helper bones**
- Elbow, knee, shoulder, hip: one extra bone in the joint that turns half the bend. Source engine games did this (TF2 Engineer's knee pads turn about half) [D](E). https://developer.valvesoftware.com/wiki/$proceduralbones
- **No repainting needed** (Kavan 2009, table 2): child weight w at a joint; with a half bone H: if w <= 0.5: parent 1-2w, H 2w; otherwise H 2-2w, child 2w-1. Never more than 2 bones there.
- Roblox has **no bone scaling** (staff, 2023) https://devforum.roblox.com/t/changes-to-meshpart-size-in-a-rig-makes-it-stutter/2219409 ; Bone.Transform holds position and rotation only https://create.roblox.com/docs/en-us/reference/engine/classes/Bone.md . Bulge muscles by moving helpers outward, and bake helper keys into every clip.
- Suggested set per boss [O]: 2 forearm, 2 upper arm, 2 thigh, 1 elbow, 1 knee, 1 shoulder, 1 hip per side = 20 bones; start with forearm, shoulder, elbow, knee (10).

**Edge loops** [O](E): three per elbow or knee as a minimum; one loop collapses. No universal layout exists. https://www.tripo3d.ai/blog/explore/smart-mesh-joint-loops-placement-for-elbows-and-knees , https://polycount.com/discussion/comment/2642414/ . With a half bone put one ring exactly in the joint, one each side [C].

## 4. Weight painting

- **Heat** (Blender automatic): good on one clean closed body; fails ("no solution") on open, self-intersecting or non-manifold meshes [M]. https://arxiv.org/html/2406.00238
- **Voxel distance**: accepts open and intersecting pieces, but bones must lie inside and near parts (hand and hip) merge [D][M]. https://help.autodesk.com/cloudhelp/2017/ENU/Maya/files/GUID-5EFDB81B-E332-4D6C-B1BB-0B989AD2F2C7.htm , https://arxiv.org/html/2608.11272
- **Bounded biharmonic**: smooth, needs a volume mesh; slightly worse than voxel in one test (0.0061 against 0.0057) [M]. https://ar5iv.labs.arxiv.org/html/2005.00559
- **Delta mush**: bind every vertex to one bone, smooth the posed mesh, put the rest detail back; can be baked to normal weights from key poses [D]. https://github.com/duncanskertchly/dm2skin (E). Only Maya tools found; in Blender we can solve it ourselves: Corrective Smooth as target, then least squares per vertex with max 4 weights [C, plan].
- Order: prune weights below 0.01, keep the 4 largest, normalise [D](E). https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/SkeletalMeshModifiers/USkinWeightModifier
- **Hard parts** (metal, planks, buttons, horns, teeth): whole piece 100 % on one bone [O](E). Copying body weights onto metal makes it bend like skin. https://forums.nexusmods.com/topic/5827987-rigging-brand-new-armours-in-outfit-studio-%C3%A2%E2%82%AC%E2%80%9C-help
- **Tight clothes**: copy from the body only where the nearest point is closer than 5 % of the size and normals differ under 30 degrees; fill the rest smoothly [D](E). https://mitsuaki0321.github.io/maya-fake-tools/en/rig/robust_weight_transfer.html
- **Skirts and coats**: never nearest-bone, that tears down the middle. Blend pelvis with both thighs, about 50/50 in the middle, more pelvis at the waist; test knee-up, squat, walk [O]. https://www.getly.store/store/3dsuperstaff-mv3co0xx/posts/skirts-and-coat-tails-tearing-in-a-squat-how-auto-rig-weights-handle-loose-clothing

## 5. Test procedure

- Turn one joint at a time, then full poses; extreme poses first, in-betweens after [D]. Epic page above.
- Poses [O](E): squat, touch toes, arms crossed, high kick, reach across, spine C-shape, wrist turn, head turn. https://www.tripo3d.ai/blog/explore/ai-3d-model-generator-creating-rig-controls-and-ik-systems
- Human limits in degrees [M]: elbow 0/140, forearm 80/80, wrist 60/60 and side 20/30, shoulder forward 180, back 50, sideways 180, turn 90/90, hip forward 100 (others 130), back 30, sideways 40/20, turn 40/50, knee 0/150, foot down 20, up 30 (others 40/20), neck 60/75, side 45, turn 80, trunk forward 45-50, back 25, side 25, turn 30. https://wikem.org/wiki/Joint_ROM_(Table)
- Look for: thickness loss, wringing, skin stuck to the wrong bone, bent metal, holes, clipping.

## 6. Face with few bones

- Game tutorial [O]: about 30 bones: lips 10, lids 4 (at the eye centre), brows 6, nose 2 (sneer), cheeks 4, jaw, tongue. Lower lip bones belong to the jaw, the rest to the head. https://design.tutsplus.com/articles/game-character-creation-series-kila-chapter-7-facial-rigging-with-joints--cg-32181
- Roblox [D]: under 50 face joints; example head has 8 lid bones and 2 eyes. https://create.roblox.com/docs/en-us/art/characters/facial-animation/create-basic-heads.md . Its 17 required poses are a good expression checklist (eyes closed, inner brow up, cheeks up, lip corners up and down, lower lip down, pucker, jaw drop ...). https://create.roblox.com/docs/en-us/art/characters/facial-animation/facs-poses-reference.md
- Film-like speech needs far more (12 to 16 lip bones, about 100 in all) [O]. https://80.lv/articles/animating-speech-mastering-facial-rigging-guidelines-for-game-developers
- **Proposal for a monster, 19 to 21 bones** [O]: jaw 1, eyes 2, upper lids 2, lower lids 2, brow inner 2 and outer 2, nose sneer 2, lip corners 2, upper lip 1 to 2, lower lip 1 to 2 (child of jaw), tongue 2. Snarl = sneer up + inner brow down + upper lip up + lower lid up.

## Checks we can run on our bosses

v = rest vertex, w = weights, B_b(t) = pose matrix x inverse rest matrix, R_b its rotation. Formulas for 4, 5 and 7 were tested on a tube. **Limits are our proposal; calibrate on the best boss first.**

**Rest pose**
1. Weights: |sum w - 1| < 0.001; count(w > 0) <= 4; none below 0.01; root = 0; unbound vertices = 0.
2. Wrong side: vertex at x > 2 % of height with w > 0.02 on a bone of the other side. Far bone: w > 0.05 and distance(v, bone) > 2 x distance to nearest bone.
3. Joint placement: sample 10 points per body bone, >= 95 % inside the mesh (ray parity). Centring: rays at right angles to the bone, |a-b|/(a+b) < 0.4. Mirror error left/right < 1 % of height. Bone matrix columns length 1 +- 0.001. Hinge axis within 10 degrees of the normal of (hip, knee, ankle).

**Per frame**
4. **Exact skin collapse (most useful)**: M = sum w_b R_b; s = smallest singular value of M. s is the local thickness (equals cos(d/2)). Warn s < 0.85, error s < 0.70. Report the bone pair with the largest weights; it names the joint needing a twist or half bone.
5. Edge stretch: q = posed length / rest length. Outside joint zones 0.9 to 1.1. In joints q > 2 warn, q > 2.5 error (a *good* tube at 90 degrees already reaches 1.7 to 2.0, and inner edges shrink to 0.1 to 0.5, so do not judge small q there). Ignore edges shorter than 0.2 % of height. Score: 1 / (1 + mean over poses of max(1, q)).
6. Hard pieces: connected islands tagged hard. Fit one rigid motion (Kabsch); RMS error / island size < 0.5 %. Weight difference inside an island = 0. **Bridge**: a small island whose vertices have different main bones = error.
7. Twist: q_rel = parent^-1 x child relative to rest; twist = 2 atan2(q_vec . axis, q_w), swing = rest. Compare with the table in 5; twist in elbow or knee > 10 degrees = error. Twist step between neighbouring bones > 36 degrees = add a bone.
8. Bone length: |child - parent| / rest within 0.999 to 1.001, except bones allowed to move (jaw, helpers, cloth).
9. Triangles: area ratio < 0.05 or > 4; flipped when posed normal . (R_main x rest normal) < 0 outside inner bends.
10. Self-intersection: Blender BVHTree.FromObject on the posed mesh, tree.overlap(tree), remove neighbour pairs and pairs already present in rest; plot count per frame. Expect false alarms at touching faces. https://docs.blender.org/api/5.3/mathutils.bvhtree.html
11. Gap: hard piece to skin, distance to nearest body point, posed minus rest < 0.5 % of height.
12. Export loss: deform once with all weights, once with the final 4; max difference < 0.3 % of height.

**Test clip (one for all bosses)**: rest; each joint alone to both limits of table 5 (12 frames out, 12 back), neighbours at rest; then squat, high kick, arms overhead, arms crossed, forearm turned 80 degrees, trunk turned, jaw wide open, every face bone; then all existing boss clips. Output per boss: the 10 worst (frame, joint, value) with a picture of each. **Order of repair**: joints, hard pieces, twist and half bones (weights by formula), smoothing, face.
