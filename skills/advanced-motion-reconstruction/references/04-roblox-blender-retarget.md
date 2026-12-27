# 4. Roblox, Blender, retargeting
**Roblox** (`export_rbx.py`): writes a KeyframeSequence `.rbxmx`. `Transform = C0^-1 Part0^-1 Part1 C1`; R6 joints have turned axes (RootJoint/Neck 90 degrees about x, shoulders and hips +-90 about y), R15 joints are axis-aligned. Every export is read back and compared (error must be < 1e-6). Import in Studio: right click the folder > *Import from File*, then Animation Editor > *Load*. Priorities: Idle < Movement < Action < Action2.
- Clips are relative to the HumanoidRootPart. Travel (walk, dash, jump arc) belongs to the game script; otherwise the server and the animation fight each other.
- Markers (`Hit1`, `Slam`, `FootL`) carry the measured frame. Damage, camera shake and effects listen to them.

**Blender** (`build_blend.py`, `blend_atlas.py`): armature with one bone per part, head at the joint, boxes bone-parented, one Action per clip, timeline markers. The script measures the joint error after building (was 7e-7 studs). bpy has its own Python: no numba there, so the script swaps in a dummy.

**R6 <-> R15 is not a copy.** R15 -> R6: torso = upper torso turn plus part of the hip turn; arm = line shoulder->hand; leg = line hip->sole, length difference goes into sliding the leg in the hip. Check planted feet again afterwards. If the video shows both rigs, fit both separately (done for the moveset).

**Other creatures and bosses:** write the creature as boxes in `rig.py` (name, size, parent, joints), give each box a colour texture taken from the video, run the same solver. More legs = same foot-lock per leg. EXPERIMENTAL: only tested on R6/R15 so far.
**Boss timing starting values** (not from this reference, adjust to the game): wind-up 25-45 frames, contact 1-2, hold 3-6, recovery 30-60; bigger body = slower start, same contact sharpness.
