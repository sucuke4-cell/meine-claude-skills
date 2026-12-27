# Boss models that look finished: method and mistakes from six bosses (2026-12-25)

Wreckwalker, Glacier Brute, Voltara, Gulpmaw, Monsoon Queen and Captain Gumball were built new in one go. This file holds what
worked and every mistake that cost a round. Read it before the first line of a new boss. Tools live in the private vault:
`Games/RainCatcher/design/bosse_v3/bau/` (`kit.py` hard parts, `ton.py` clay) and `film/` (`mensch.js` body, `kurve.js` snakes and
tentacles, `stoff.js` materials, `neu_bild.js` one picture frame for all bosses).

## 1. Which method for which part
| Part | Method |
|---|---|
| Living body, face, hands of a creature | **Clay** (`ton.py`): signed distances in a grid, `plus` melts, `weg` cuts, lips and rims with `saum` right after the cut, one closed skin at the end. Never single balls or tubes that touch |
| Skin over joints (belly, neck, soft arm) | ONE skin with its own weights per point. Two rigid pieces show a gap as soon as he bends |
| Snake, tentacle, tongue, hose | straight piece bent along a curve (`bahn`, `biege`). `pruef` must say: no folded inside, no body through body, belly does not roll |
| Fingers | chain per finger (`ketten`), weights end at the knuckles, else the palm waves |
| Cloth, coat, sail, petals | sheet with uv, pattern painted by uv, panels that hang on the bone they are tied to |
| Ropes, braid, chains | laid rope (three twisted strands), links from the real thickness. A smooth tube is not a rope |
| Straps, bands, frames | rays against the body, so they lie on the surface (`Skin.at`, `Skin.band`). Buckles are placed **on the strap by angle** |
| Ice, rock | cut planes on a body, bubbles and cracks in the shader, jagged. Snow only where the baked normal looks up |
| Pile of balls, coins, loot | let them fall one by one on the heap below (highest free place), then nothing floats and nothing cuts |
| Metal | dark base, bright worn edges from the baked curvature, dirt in the corners (AO). One gold for the whole boss |

## 2. Design
- One idea that explains every part (a shipwreck that stands up, a gumball machine that is the belly of an octopus). Every big part belongs to one attack.
- **Head bigger than you think** (1.15 to 1.3 times). On a phone the face is 40 pixels. Eyes and mouth must read from the hero camera.
- Three values: dark, middle, light. If the picture in grey is one soup, no detail helps. Neighbouring parts need different value, not only different colour.
- Two main colours and one accent. Everything in one hue looks like plastic, everything in many colours looks like noise.
- A big thing on the chest or the hip is only seen when beard, bow, coat and weapon leave it free. Open the chest to the camera.
- Rage changes the silhouette (glass broken, coat torn, second body), not only the colour of the light. Keep two signs of the old look.
- Left and right are not copies: peg leg, one torn sleeve, one gold tooth.

## 3. The six pictures, always the same set
Guard, attack, rage (own arena, own light, player in the picture), face, four sides, close-ups of hands and holds.
The attack picture shows **three things at once**: the face, the hand that does it, and the danger for the player (ground sign, flying thing).
- Warning sign on the floor: colour that the floor does not have. Red floor, so yellow and black.
- Weapon, mast, pan, raised arm: never across the face. Move the thing or the camera, never bend the body.
- Arena without contact shadow: figure seems to float. Measure the real floor with rays (plates lie .1 to .4 above each other), put the figure on it and a soft dark disc just above the highest plate. Test: paint the disc bright green once, then you see where it is hidden.
- Light beams, breath, steam, splinters, confetti: behind or beside the figure. In front they make it milky.
- White figure in a bright arena burns out: darker floor, own sky, limit the light. Black figure needs a warm key light.
- Additive white rings look like fog. Use coloured normal blending for heat, water and shock.

## 4. Mistakes that came back and their quick test
| Seen | Reason | Test or repair |
|---|---|---|
| part looks inside out, wrong pattern side | mirrored sheet: thickness and paint side depend on the direction of u | mirrored parts use `f(1 - u, v)`; look at the part alone from both sides |
| strange grey or white piece in the middle | clay pokes through a hard shell | list the points inside a box with bpy, cut the clay |
| stripes run in loops, spots swim | texture by world place, or absolute rest place on soft parts | texture by rest place; subtract the axis of the limb before using an angle |
| small loose parts glow | rim light on tiny things | `rim: 0` for everything under half a stud |
| balls, coins, drops black | instanced mesh without vertex colours | give the geometry white colours |
| cracks like wires, spots like a map of the world | smooth noise lines | jagged cells with few long lines; crossing waves for spots |
| arm like a boomerang | grip too near for the length of a soft arm | shorten the arm, two bulge points, long smoothing |
| arm thin and long | target too far | move the body, not the arm; soft arms get thinner when they stretch |
| hand beside the thing it holds | grip worked out before the final place of the body | work out with the final pose; measure `NOT HOLDING` |
| lamp or sign lies inside the plate | plate is curved | push along the normal of that point |
| egg flew away together with the pan | pattern for names too wide (`ei` also hit `eisen`) | end patterns at the word: `(ei\|dotter)(?![a-z])` |
| "part not found" in the magnifier | names are `Bone__material`, pattern ended with `$` | end with `_` |
| old picture although the code changed | render reused old frames (`KEEP=1`) | only keep frames when nothing changed |
| shader error with a whole number | `1*x` in GLSL when x is a float | write numbers with `toFixed(2)`; negative numbers in brackets |
| figure falls over in an attack pose | lean plus wide step | `koerper_check.py --poses`: BALANCE under .13; less lean, hip over the feet |

| feathers look like fish scales | few wide, round tiles | many narrow ones (half width about 1/5 of the length), pointed tip, fine barbs in the shader, two tones mixed |
| black bird looks grey | rim light and sky mirror too strong | base colour near .01, rim only at grazing angles, faint oil sheen (blue, violet, petrol) |
| folded wing sticks out | shoulder raised in the wrong frame | turn the shoulder first round the body axis (order ZXY), then fold: upper arm 1.15, elbow -2.45, wrist 2.5 |
| crumbs near a thin shell cut from clay | tiny islands of marching cubes | throw away pieces with few corners, look at the list of sizes first |
| face lost in a burst | sparks and drops cross it, beak points at the camera | keep a free circle round the head, turn a long beak 30 to 40 degrees to the side |

### A black figure that still reads
Dark figure = bright mist behind it, dark sky only at the top edge. One warm light on the body (weak point), everything else cold. Puddles that mirror the bright sky also need the dark mirror image of the figure, or they look like snow.

### An arm that turns into something else
Forearm, black water sheets round the wrist, then the tail of the animal, all along one line. The sheets lie on the side of the camera. Keep the big animal side-on; from the front its head hides the body.

### Night arena, thick smoke and close-ups (version 2 of the raven gentleman)
| Look | Cause | Repair |
|---|---|---|
| orange light turns green on black cloth | light clamped per channel, red is cut first | clamp by the largest channel: `LI*=min(1.,2.2/max(LI.r,LI.g,LI.b))` |
| smoke looks like fur | noise stretched too far, hard threshold | bend the space with large slow noise first, round billows (`abs(2n-1)`), only the last two octaves stretched, wide soft edge |
| smoke looks like separate balls | balls joined too tightly | smooth union of about 1.5 studs, many balls along a curve, threads winding round it |
| black smoke is a flat blob at night | too little light behind | strong moon colour + forward scatter, rim shows by itself; embers sit near the camera side of the cloud, shown only through noise |
| stripes on a flat floor from corner shadow | depth too rough at a flat angle | bias grows with the angle and the distance, fade far away |
| striped curtain flickers with dots | fine noise smaller than a pixel | fade the noise by `fwidth` to its mean |
| moon is a white disc | bright value blooms | square the moon colour, keep it below 1, craters lit from one side |
| talon ends blunt or twisted | strand helper loses its frame in a sharp bend | build it as a tube with a fixed side axis: angle runs 0 to 1.05 rad, radius `(1-v^1.9)^.8` |
| loose feathers look like pills | both sides the same width | bare quill, narrow front vane, wide back vane with three splits, bent shaft |
| crumbs only in the fine build | cut creases leave islands | run `teile_check` on the FULL build too, not only on `--quick`; `krumen=1500` |

`roblox/vfx-kit/tools/film/tiefe.js` holds the passes (corner shadow, smoke volume with its own shadow, lens blur); `core.js` takes `bump` in `std()` for cloth weave, folds, leather grain and stone. A mantle of feathers is built flat and hung by a small thread net with collision; in rage it is hidden and "becomes" the wings.

## 5. Order that saved time
Clay head first (face sheet, front and side) → body → hard parts → pose 0 in the studio → magnifier → three arena pictures small → checks (`koerper_check`, `teile_check`) → effects alone → large pictures → repair → send.
Run the arena small (scale .35) until the pose is right. Two jobs at a time, four cores. `node --check` after every edit by script.
