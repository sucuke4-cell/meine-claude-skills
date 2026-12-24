# Any picture: vehicles, buildings, animals, people, monsters, food, furniture, props

`scripts/any_to_3d.py` turns pictures of one thing from several sides into one closed, textured model. It needs almost no hand work: a config of four lines gives a first model in about a minute (no GPU). `views.c` must sit next to it (gcc is needed). Same Python packages as in SKILL.md.

**Always build from real art.** The pictures ARE the model: colours, seams, scratches and outlines come straight from them. Never stand in your own quick drawing or plain shapes for a missing side, it always looks wrong. Make art for the missing sides first.

## 1. Get art of every side
The user gives one picture or an idea. Make front, side, back and top of the same thing on their image generator (Meta.ai in their signed-in built-in browser: free, 2048 x 1152). One picture per side, all in ONE chat, so it stays the same object. This gave 4 usable pictures out of 4 for a car photo:

- First message, with the user's picture attached: "Create an image, landscape 16:9: the exact same <thing> as in my photo, now seen in STRICT SIDE PROFILE FACING LEFT, whole <thing> from front to back. Keep <the 5 or 6 things that make it special>. Photorealistic, orthographic side view, whole <thing> in frame with margin, plain flat light grey background, even flat lighting, no floor, no shadow, no text."
- Then: "Create an image, landscape 16:9: the exact same <thing> again, now seen STRAIGHT FROM BEHIND, perfectly centred and symmetrical, ..." (same ending)
- Then: "... now seen from DIRECTLY ABOVE, top-down plan view, the FRONT pointing LEFT, ..." (same ending)
- Then: "... now seen STRAIGHT FROM THE FRONT at <middle> height, orthographic. Keep the face/front EXACTLY as in my photo: <describe each feature and where it sits in the picture>. ..." (same ending)

Replace "Photorealistic" with the style of the user's picture. Use a medium grey background for white things. For animals add: "standing still, legs straight down, left and right legs exactly behind each other in the side view". Redo a picture that shows two sides at once.

**People and characters with legs**: one sheet is enough and keeps them the same person (worked on the first try): "Create an image, landscape 16:9: an anime character model sheet with exactly three views of the same original character in a row, evenly spaced, not touching: LEFT = straight front view, MIDDLE = strict side profile facing left, RIGHT = straight back view. Same size, same height, same pose, feet on the same ground line. The character: <DESCRIPTION>. Standing straight in an A-pose: arms straight and held 35 degrees away from the body, legs straight and slightly apart with a clear gap of background between them. Clean game-ready 3D anime style with soft cel shading, plain flat light grey background, orthographic, even flat lighting, no floor, no shadow, no text, no labels, no extra poses." Start from `examples/anything/anime_character.json`: its `limits` put upper arm, forearm and fist where the side view shows them, its `hide` keeps the arm off the jacket behind it and the side face off the front face.

**Attach the user's picture.** The page has an `input[type=file]`. Cut the object out on light grey, save it as a WebP about 288 px wide, quality 30 (3 to 4 KB is enough), print it as base64 with a checksum, then in the page: decode it, compare the checksum, draw it on a canvas at 1152 px, `toBlob`, make a `File`, put it in a `DataTransfer`, set `input.files` and dispatch a bubbling `change` event. A thumbnail shows up in the message box.

**Get the results out.** The download button opens a save dialog on their PC, so do not use it. Reload the chat page (new pictures show as broken until then), scroll it once so every picture loads, cover the page with your own canvas, draw one piece of the picture at 1:1 and take a `zoom` capture of the pane; the file lands in the workspace. Let the pieces overlap by 10 px and leave the rest of the canvas light grey, because a strong colour next to the picture bleeds into its edge. Remove the canvas afterwards.

## 2. Config
```json
{"name": "car", "kind": "hard", "height": 1.5, "top_front": "left",
 "views": {"front": "front.png", "side": "side.png", "back": "back.png", "top": "top.png"}}
```
or one sheet: `{"name": "boy", "kind": "soft", "height": 5, "sheet": "boy.png", "order": ["front", "side", "back"]}` (views are read left to right, then row by row).

- `views`: `front`, `side` (used for both sides), `back`, `top`, and if needed `side2`, `bottom`. Two are enough to start, but without `top` a boxy thing gets blank upper faces.
- `side_faces`: `left` (default) or `right`. `top_front`: where the front points in the top picture: `down` (default), `left`, `right`, `up`. Check it on the grid, a wrong one ruins the model.
- `kind`: `hard` (vehicles, buildings, machines, furniture: exact outlines, crisp edges), `soft` (people, animals, monsters, plush: rounded, limbs become round). With one picture only: `round` (bottles, pots, lamps: spun round the middle, `"axis": "x"` for lying ones), `flat` (signs, coins, badges, shields: `depth` = thickness as a share of the size, `bevel`), `puff` (a cushion shape from one front picture; last resort).
- `round`: 0 to 1, how much corners melt. `hard` 0 to 0.1 (0.05 suits cars), `soft` 0.7.
- `height` or `length` (studs), `tris` (200000), `texture` (4096), `light` (triangle count for an extra low-poly copy), `rough`, `metal`, `glow` (see characters.md), `relief` `[fine, broad]` (`[1, .6]` for photos, so reflections do not become dents).

Run `--grid` first and look at every `grid*.png`: purple must be background only. Then build and look at `<name>_sheet.jpg` (pictures, model from the same sides, four other angles).

### The user's own picture on top
`original` lays the real picture over the generated one, so that side is their picture and not a copy of it:
`"original": {"image": "photo.png", "view": "front", "outline": [[x, y], ...], "points": [[photo x, photo y, view x, view y], ...]}`
`outline`: rough polygon round the object when the background is busy; it snaps to the real edge. `points`: 25 to 40 matching spots: outer corners, eyes (left, right, top, bottom), mouth, windows, and the outline all the way round. Look at `original_on_front.png`; add points where something looks bent. `skip`: polygons where the generated picture stays.
`check`: a picture to compare with from its own angle, written to `<name>_check.jpg` (picture, model, both on top of each other). Give `check_yaw` `[0, 40]` (0 = seen from the front, 90 = from the side, plus or minus) when you know roughly where it was taken from.

### Fixing things
All numbers are pixels of the picture you read them off. `--preview` draws them.
- `boxes`: `{"top": [x0, y0, x1, y1]}` when something sticks out in one picture but not in the others (mirrors, a hat brim, a tail): the box of the body alone, so the views line up.
- `add` / `sub`: `{"side": [polygon]}` corrects an outline where the pictures disagree (front lip lower in one picture than in the other).
- `limits`: `{"view": "side", "poly": [...], "range": [a, b], "mirror": true}`: inside that polygon the model only exists between a and b, read off the other picture (for `side`: x in the front picture; for `front`: x in the side picture; for `top`: y in the front picture). Wheels below the body, car mirrors (else they run along the whole side), a tail, a snout, arms. `mirror` does both sides.
- `carve`: `{"view", "poly" or "at" + "r", "depth"}` presses in (mouth, windows, wheels 10 to 15 px) or, negative, pushes out; `"dome": true` rounds it (eyes, lamps).
- `tubes`: `{"pts": [[front x, y, side x, radius], ...], "mirror": true}` for antennas, horns, handles.
- `hard_parts` / `soft_parts`: regions that should not follow `kind`.
- `hide`: `{"view": "side", "at" + "r" or "poly"}` keeps that bit of a picture off the model: a side-view eye next to the front one, headlights that show in both the front and the top picture. With `"inside": x` (front picture) it only counts for the body nearer to the middle than x: use it for an arm drawn in front of the body.
- `edge` / `rim`: how many pixels of the outline colour to drop. `"edge": 5, "rim": 0` for drawings with black outlines.
- `inner_holes`: `false` when white or light clothes would be cut out as background; then only background that reaches the picture border counts, plus `gaps`.
- `patch`: `{"top": ["side", [x0, y0, x1, y1]]}` covers upper faces with a clean piece of another picture when there is no top view.
- `gaps`, `not_holes`, `cut`, `keep`, `bg_tolerance`, `hole_min`: cut-out fixes, as in the other scripts.

## 3. What comes out
`<name>.blend`, `<name>.glb` (one mesh), `<name>_roblox.glb` (same model in blocks under 20,000 triangles, no visible seams), `<name>_light.glb`, the colour texture, sheets and `info.json`. Good outline scores: 0.97 or more for front, side and top; the back is often 0.90, because the generator never draws two outlines exactly alike and the model has one.

Tell the user plainly: undersides and anything no picture shows are filled in with nearby colour; both sides use the same side picture, so writing is mirrored on the far side; windows and interiors are painted on, not see-through; wheels, doors and jaws are part of one skin and do not move on their own.

## Whole scenes and maps
One picture of a room or street is many models. List the things in it, make the sides of each one as above, build them one by one, then place them by the picture.
