---
name: building-expert
license: MIT
description: Rebuild a building from one reference image as real, editable Blender geometry that matches the reference camera 1:1, then show it as a viewport preview (solid dark-gray clay, black wireframe, neutral gray background, floor grid, square image) and save a .blend. Use when someone gives a screenshot/photo/render of a building or structure and wants it modeled in Blender, or re-rendered from the same angle with a clay/wireframe look.
---

# Building expert: image → matched 3D model in Blender

Turn one reference picture of a building into real, editable mesh geometry. Get the camera right first, then model, then keep checking against the reference until the edges line up.

**Never restyle, filter or trace the reference picture.** The user wants real geometry (see `prompts.md`). Don't go looking for an existing model file either: build it.

## What you need

- Blender running with the Blender MCP add-on (`execute_blender_code`). Tested on Blender 5.2.
- A Python with `numpy`, `scipy` and `opencv-python-headless` for measuring. A throwaway venv works: `python3 -m venv venv && venv/bin/pip install numpy scipy opencv-python-headless`.
- The reference image, copied as `ref.png` into the folder you run `cmp.py` / `zoomcmp.py` / `gridref.py` from.

## Workflow

### 1. Set up a scene without touching the user's work
- Look at the file first (path, dirty flag, objects).
- Make a new scene (`bpy.data.scenes.new("Shrine")`) and build into a `Shrine_Model` collection with sub-collections (Base, Deck, Hall, Roof, Gate…). The build script deletes and recreates only that collection, so you can re-run it as often as you like.
- Check once that a viewport render (`bpy.ops.render.opengl(view_context=True)` with a `temp_override` of the VIEW_3D area) includes the overlays: grid, axes, wireframe. In Blender 5.2 it does, so this is how you produce the preview.

### 2. Measure the reference (`scripts/gridref.py`)
- `gridref.py ref.png x0 y0 x1 y1 scale out.png` crops and zooms with a labelled pixel grid. Read the coordinates of corners, column edges, ridge ends, eave corners, railing posts and stair stringers off these crops.
- Boost contrast when a region is ambiguous (`cv2.convertScaleAbs`).
- Fit lines automatically where you can: the red and green floor-axis lines (pick pixels by color), and the row of rafter-end squares (connected components). These lines are your most accurate vanishing-point cues.

### 3. Solve the camera from vanishing points
- The red X axis and the green Y axis lie on z=0. Their vanishing points sit on the horizon, and the point where they cross is the world origin (that's also where the 3D cursor is drawn).
- Check that vertical edges stay vertical. A tall post that is plumb means pitch ≈ 0 and roll ≈ 0, so the horizon row = principal-point row.
- A cropped viewport screenshot is **not** centered on the principal point. Solve `cx`, `cy` and convert them to Blender `shift_x` / `shift_y`.
- Orthogonal vanishing points give the focal length: `(vx − cx)(vy − cx) + f² = 0`.
- Fix the camera height `H` to set the scale (absolute scale is arbitrary). Then run a joint least-squares fit (`scripts/solve.py`) over the camera (`f, cx, yaw, Cx, Cy`) plus the model dimensions (center X, bay widths, deck size and height, stair width and run, slab extents, ridge, gate posts). Add symmetry assumptions such as "deck, stairs and columns share one center line". Aim for an RMS under about 2 px.
- Drop any group of points that leaves the fit under-determined. A single straight line with four free parameters diverges.
- `scripts/cam2.py` loads the solution and gives you `proj`, `on_x`, `on_y`, `on_z` and `on_plane` back-projection, so you can turn any pixel into meters on a known plane. Use it for heights (a front-wall row → z), post spacing, roof base and gable planes, and pendant positions.

### 4. Build parametric geometry (`scripts/build_shrine.py`)
- Put every dimension in a constants block at the top, in meters (+Y = back, front faces −Y).
- The `MB` bmesh builder has `box`, `cbox`, `frustum`, `lbox` (box in a local wall frame), `beam` (an oriented box between two points), `cyl` (with a taper option), and `grid_solid` (a closed shell between two point grids, used for curved roofs and boards). Each component becomes one named object.
- Topology: build from quads, use n-gons only for cylinder caps, use 12–16 cylinder segments, and add grid rows only where there's curvature. Merge shared hip edges with `remove_doubles` so the roof is one closed shell.
- Model hidden sides properly: back wall, far gable, back railing, every roof side. The model has to hold up from any angle.
- Japanese-style details that were needed: concave upper gable roof (sag × sin(πt)), upturned verge strips, eave corner upsweep (`SORI·t²` over the last 3 m), hip roof between the eave rectangle and the inner rectangle, rafters cut on the hip diagonal, bracket sets (daito, crossed arms, small blocks, outward arms to the eave purlin), lattice windows, a paneled door with a frieze, a tilted plaque, crescent ridge ornaments in the XZ plane, gable faces with battens, curved barge boards, and a small two-post gate with a gable roof.

### 5. Compare against the reference and fix
- Render at the reference resolution with light clay (`CLAY=(0.8,)*3`), then run:
  - `cmp.py render.png out.png` → reference | render | 50% blend | reference edges in magenta over the render.
  - `zoomcmp.py render.png x0 y0 x1 y1 scale out.png` → a zoomed overlay next to the matching reference crop.
- Fix whatever doesn't line up (profile curves, heights, tilt direction, pendant positions), rebuild and render again. Three to four rounds were enough.
- Watch for perspective traps. A point closer to the camera moves *away* from the principal point. So when the top of a plaque appears shifted right, it is leaning back, not forward. Curve shapes (convex or concave) need slope measurements from a zoomed crop, not an eyeball guess.

### 6. Final look and delivery (`scripts/render_cmp.py`)
- Set `RES`, `OUT`, `CLAY`, `BG` as globals before `exec`. The script sets the camera (sensor fit HORIZONTAL, lens = f/W·36, shifts), switches to SOLID / STUDIO / SINGLE color, turns on the wireframe overlay (threshold 1.0, opacity 1.0), floor grid and X/Y axes, hides the cursor, extras, text and gizmos, deselects everything, and renders.
- Final look used: `CLAY=(0.12,0.12,0.12)`, `BG=(0.14,0.14,0.14)` (viewport background color, linear), 1080×1080. A square image with horizontal sensor fit keeps the reference's horizontal field of view and adds sky and floor evenly above and below.
- Render one extra angle (for example back-left) to confirm the hidden geometry is closed.
- Leave the viewport in camera view, then `save_as_mainfile` the .blend next to the preview PNG.

## Gotchas learned
- Base slab top at exactly z=0 z-fights with the floor grid. Raise it about 1 cm.
- Real temple soffits are much flatter than the roof surface on top. If rafter undersides show as a band *below* the rafter ends, the rafters are nearly level and the roof mass is thick.
- The reference's crop offset (principal point) matters more than the focal length for getting edges to line up.
- Keep the user's own scene untouched. Build in a new scene and say that the default scene is still in the file.

## Files
- `prompts.md`: the two prompts and why the first approach was rejected.
- `scripts/build_shrine.py`: full parametric build (run inside Blender: `exec(open(path).read())`). Needs a scene named `Shrine`.
- `scripts/render_cmp.py`: camera, viewport look and render. Needs a camera object `ShrineCam` and the globals `RES, OUT, CLAY, BG`.
- `scripts/solve.py`, `scripts/cam2.py`, `scripts/sol.npy`: camera and dimension solver, plus back-projection helpers.
- `scripts/gridref.py`, `scripts/cmp.py`, `scripts/zoomcmp.py`: measuring and comparison tools (they read `ref.png` from the current folder).
- `example/`: final 1:1 preview and the saved `.blend` (reference and overlay picture left out in this copy).
