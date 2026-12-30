---
name: detail-lupe
description: "Checks EVERY single part and EVERY single effect layer of the user's figures, bosses, props, maps, VFX and films under a magnifier BEFORE a picture or video is sent, fixes what is wrong and repeats until nothing is left. Renders each body part from 2 to 4 sides (face, beard, each hand, wrists, arms, weapon, cloth, feet), measures hidden or missing arms, hands that do not really hold the weapon, floating pieces, bent wrists, parts under the floor or cut off by the frame, looks at every particle layer alone, and says which other skill to use for which part. Use it for EVERY visual thing before sending, and when the user says 'achte auf Details', 'Kleinigkeiten', 'der hat keinen Arm', 'sieht komisch aus', 'die Hand ist komisch', 'schlechte Qualität', 'richtiges Meisterwerk', 'prüf jedes Teil' or circles something in a screenshot."
---

> **Pictures for the user go through `eigene-augen` too** (guide lines + a fresh reviewer who does not know what was changed).

# Detail-Lupe — nothing leaves without a look at every part

Made on 2026-12-25 after the user circled an arm and a beard: "Ich hab dir mehrmals gesagt, dass du auf Details und Kleinigkeiten achten sollst." The faults were visible in pictures that had already been "checked". Looking at a whole picture is **not** a check. The eye goes to the good parts.

**The one rule: no picture, model or film goes to the user before the list is empty.** The list is written down (scratch file), every part has a verdict, and after every repair the check runs again on a **new** render.

## Order of work
1. **Pick the skills first** (table below) and read them before building, not after the complaint.
2. **Build.** Every part gets its own design idea and shape. A part made from copies of one simple shape in a row (sticks, balls, plates) is a placeholder, not a part.
3. **Is the body possible?** `real-motion/tools/koerper_check.py` for every pose (`--poses`) and every frame of a movement. Only then visibility. **Visible is not the same as right: never bend a pose for the camera, move the camera.** Also measure (`tools/teile_check.py`) in every hero pose, with the final position, turn and camera.
4. **Magnifier** (`tools/lupe.js`): every part alone from 2 to 4 sides, open the sheet, write one line per part: what is wrong, or "ok".
5. **Effects alone:** switch on one layer at a time, once far, once near.
6. **Whole picture at full size** with the questions at the end of this file.
7. Repair all, go back to 3. Usually 3 to 5 rounds. Stop when a full round finds nothing.
8. Send. Say honestly what was wrong, what was only checked in renders and what is untested in Studio.

## Which skill for which part
| Part | Skill |
|---|---|
| A whole new boss | `vfx-meister` → `references/boss-models.md` (method per part, mistakes with tests) |
| Anatomy, body, muscles, skeleton motion | `creature-craft` (`references/skeleton-motion.md`), `werewolf-build`, `shard-beasts` |
| Hands, grip, props | `vfx-meister` → `references/boss-design.md` "Hands", `hand-props` |
| Real objects, roofs, weapons, furniture | `object-craft`, `bild-zu-3d` |
| Hair, fur, cloth, soles, small life | `fine-details`; in the vault `bosse_v3/bau/kit.py`: `lock`, `braid`, `fur`, `hand`, `sheet` |
| Materials, light | `threejs-materials`, `threejs-lighting`, `world-realism` |
| Effects, particles, attacks | `vfx-meister`, `roblox-vfx`, `roblox-vfx-flipbook` |
| Two figures in one fight (bodies or blades inside each other) | `video-studio/blender_film/pair_check.py` |
| Movement from a video | `advanced-motion-reconstruction` |
| Movement | **`real-motion`** (first), `boss-motion`, `motion-director`, `body-motion`, `fight-choreo` |
| Camera, cuts | `shot-guard`, `auto-frame`, `cuts-and-camera`, `cinematic-lens` |
| Sound | `sfx-designer`, `sound-design` |
| Flicker, broken surfaces | `glitch-guard` |
| Reference pictures | `get-references` (method only, never copy 1:1) |

## Tools
**`tools/lupe.js`** (three.js, any figure whose meshes have names like `HandR__steel`):
```js
import lupe from './lupe.js';
const PARTS = [['right hand', /^(HandR|FR|TR)/, ['front', 'side', 'inner', 'back']], ['beard', /^Jaw__frost/, ['front', 'side']]];
const L = lupe(F, figure, PARTS, () => yaw);   // F = { THREE, V3, R, cam, look }
L.show(i);                 // puts the camera on tile i; L.tiles.length = number of tiles
L.visible(scene);          // per part: pixels, share that is not covered, share outside the frame
L.dump({ visible, bend, grip, holds: [['R', 'Glaive']], mayHide: ['loot'], mayCut: [], mayFloat: ['Brolly'], mustShow: { face: .4, beard: .35 } });
```
`bend` = wrist angle in degrees, `grip` = how far the hand missed its target, `holds` = which hand must touch which bone. Working examples in the private vault: `bosse_v3/film/warden_bild.js` and `drencher_bild.js` (`BOSS=lupe`, `BOSS=fx`, `DUMP=file`).

**`tools/teile_check.py dump`** (numpy + scipy, 5 to 15 s per pose): `NOT HOLDING`, `HIDDEN`, `CUT`, `FLOATS`, `LIMB OFF`, `WRIST`, `UNDER THE FLOOR`, `TWIN` (left and right differ), `NEEDLES`, `EMPTY`. Every line is repaired or gets a written reason (`mayHide`: shield arm behind the shield). It does **not** see ugliness. A clean result replaces no look.

Speed: render the sheets in two halves at the same time, small scale (.6) for the round, full size only for the last look.

**Effect films with figures** (`roblox/vfx-kit/tools/preview`): `bodies_check.py` finds trunks inside each other, joints under the floor and jerks before filming. `effect_film.sh lupe film.mp4 <hit seconds>` prints flashes and loudness and puts **every** picture around the hits on one sheet. A sheet with one picture every .3 s hides faults that last one frame.

## What to look for, part by part
- **Silhouette:** in every hero picture count: two arms, two legs, head, weapon. Can a stranger point at each in one second? Dark arm in front of dark body or behind a bright weapon = not there.
- **Shoulder armour and face:** in a strike the shoulder comes forward and its armour slides over eyes or beard. Take the shoulder back, tilt the armour, move the camera in front of the face (`mustShow`).
- **Hands:** three joints per finger, thumb closes, fist sits on the handle, wrist straight, one piece from sleeve to knuckles. No tassel, ornament or strap in front of the hand.
- **Beard, hair, fur:** strands start in a mass, bend, get thinner and end in different lengths; layers; one flow direction. Never a row of straight sticks, never alternating colours like a fence. It must not cover another main feature (clock, eyes, emblem).
- **Face:** eyes readable from the hero camera, mouth, no plate cutting through another.
- **Armour and plates:** lower edge stands out, upper edge tucks under the next plate. A zigzag line between two colours = two surfaces cut through each other.
- **Flat discs, dials, signs:** nothing in the same plane. A strange dark or brown patch = two faces fighting for the same place.
- **Snow, moss, dirt:** one soft cover with thickness that follows the shape and leaves the shape visible. Never loose balls or pebbles.
- **Cloth:** falls from a seam, no leg comes through, folds have a reason.
- **Feet:** on the floor in every pose, heel up means turning around the ball of the foot, not around the heel.
- **Weapon:** full length in the frame, thickness fits the hand, head does not cover the shoulder or the face.
- **Rings, rivets, bands:** each has a place and touches the body; three rings on one wrist is clutter.
- **Flashes:** every film or effect with hits goes through `../vfx-meister/scripts/flash_check.py` at 60 pictures a second. FAIL = repair before sending. Exactly 3 = say it.
- **One picture jumps:** `../vfx-meister/scripts/frame_spikes.py film.mp4 sheet.jpg` lists the eight pictures that differ most from both neighbours, with the place. Look at the sheet: real hits are in it too. Loops: add `--loop`.
- **Contact with the floor:** a soft dark spot under every foot, stick and heavy thing. Without it the figure floats. Paint the spot bright green for one test picture to see whether the floor hides it.
- **Back side:** same care as the front.

## Effects: every layer alone
Particles, trail, ring, shards, ground marks, smoke, light. For each: Is the shape readable? Soft edges and fading ends (no hard cut at the end of a trail)? Does it start where the attack starts (blade, hand, mouth)? Light core, body colour, dark contrast? Does it touch the ground with a mark, dust or snow? Different sizes and turns? Does it wash out the figure? Pieces that fly must be closed from all sides (no flat cut-off top). Glow, breath, beams and splinters stay beside or behind the face. A ground warning needs a colour the floor does not have. Symbols must be right (a clock has XII, numbers in the right order).

## Movement
First `real-motion`: movement from real recordings, `koerper_check.py` clean on all frames. Ask per attack: who is hit, how high, how does he escape? Then:
Films: whole film as sheets with a picture every .4 s, plus `roblox/vfx-kit/tools/film/boss/boss.sh near` (finds everything that runs through the lens), plus `boss.sh pop` (something appears or vanishes in one frame), plus big frames of every camera.
Look at every 3rd frame of each attack as a sheet, plus: feet do not slide, the hand stays on the weapon in **all** frames (dump at 5 or more moments per attack), body parts follow one after another, hair and cloth follow later, no pose stands completely still.

## Last look at full size
1. What would the user circle with a red pen? Repair exactly that.
2. Which part is the weakest now? If the answer comes at once, it is not finished.
3. Is something only there because it was easy to build?
4. Does it still match the idea of the character and the wishes in `mein-assistent/entscheidungen.md`?

## Lessons
Add every new complaint to `references/lernbuch.md`: what the user saw, why it was missed, what now finds it. Extend the tool when a number could have found it.
