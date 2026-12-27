# 8. Rebuild the place, then the pose has nowhere to hide
The step from "looks similar" to "lies on top of the original". Figure, path and cameras are solved in the **real map** of the video, not in a made-up floor.

## 1. The painted floor is a GPS
1. Find what never moves: tile joints, rings, spokes, letters, walls, poles. One joint distance gives the scale (here 10 studs), check it with a known speed or jump height.
2. `loc3.py KIND`: finds place and heading in every frame from these lines alone. `tiles.py`: tile joints when no ring is in view. `edge3.py`: the border of the floor. `wall3.py` + `wallmap.py`: height from the wall picture (a texture put together from the film itself).
3. `pathfuse.py KIND`: one path from all of it. Sharp starts (dash) are searched as a sharp start; never smooth across take-off, landing or dash.
4. A gap without landmarks (here: running on the top of a bare wall) is **calculated** from both ends: speed x viewing direction. Write down the closing error and call it calculated.
5. Results to expect: raw minus smooth .01 studs median, .04 at 90 %. Real speeds come out as round numbers (14 / 25 / 34 / 6.5). If they do not, the scale is wrong.

## 2. The second camera hangs on the same map
- Fit field of view, height, distance and tilt of the small view on the world lines **and** the figure (`smallworld.py`).
- Its angle moves with a rule (here: runs exponentially towards 0, +25 or -77 degrees). Write the rule once (`campath3.py`) instead of one free angle per frame: a free angle hides wrong poses.
- Check with something far away (flag poles, `flagyaw.py`). A picture scan gave wrong angles of 1-2 degrees; the poles showed it.

## 3. Draw the place
`world3d.py` (floor, wall, tunnel, blocks, flags) + `pano.py` (sky and hills put together from the film) + `scene2.py` (ray caster). Then original and rebuild can be compared as whole pictures (`fullvid.py`). A wrong place shows at once, because floor lines no longer meet.

## 4. Last polish directly on the picture
`chpolish.py KIND in.npz out.npz a b step`:
- Value = outline and colour distance of both views + shadow on the floor. No model of "how a body should stand" except joint limits.
- Moves one body part at a time, big steps first; every key frame starts from several neighbours; in-between frames start from the middle of both neighbours.
- `fastch.py` gives the same number about 3x faster. Only the picture part around the body is looked at.
- Typical gain here: 2.5 -> 2.0 (R6), 1.7 -> 1.4 (R15); lying flight 2.7 -> 1.5.
- **Free the head in lying poses.** A pull to the straight neck makes a flying figure look at the floor, the original looks ahead.
- Lying or upside-down poses: start from a hand-made straight body, not from the last standing pose.

## 5. Traps
| Trap | Sign | Cure |
|---|---|---|
| wrong place, right picture | small view needs strange arms | check place with `photo.py` (floor lines around the feet) |
| old path in old poses | dash jumps one frame early | `convz.py` converts poses to the new path, solve only `fit/changed_KIND.npy` again |
| two scale factors | speeds 1-2 % off | one factor K for the figure, map stays 1.0 |
| wall texture with the own shadow in it | dark ghost on the wall | even out every column (`world3d.wallpic`) |
