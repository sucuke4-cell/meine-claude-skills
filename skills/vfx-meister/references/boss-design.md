# Boss fights that do not feel the same (2026-12-25)

Building the model and the pictures: `boss-models.md` (method per part, six pictures, table of mistakes with tests).

User: every boss unique, no ability used twice, not the same structure, completely different attacks in rage at half health,
a cutscene on entry and on rage, attacks must fit the creature (a werewolf has no water attack), details and fluidity.

## 1. Find out why they feel alike
List every attack of every boss with its mechanic, not its name. If all are ring / line / circle / wave / orbs, new colours
will not help. Give each boss ONE verb of its own: hunt, tilt, turn mirrors, break the floor, attract/repel, swallow, dance, play.

## 2. Plan per boss
1. The verb. The whole fight teaches it.
2. Four or five attacks that all come from the creature's body, tool or place. Test: "Could another boss do this?" Yes = cut it.
3. One attack that goes wrong when the player is clever (claws stuck, horns in the ice). That is the time to shoot.
4. Rage: the body changes shape AND the arena changes (flooded, tilted, broken, dark). Old attacks never come back.
5. Entrance: calm place, one odd detail, reveal, name. 8-12 s the first time, 3 s later, skippable, no damage.
6. Compare all mechanics in one table. Clashes hide: two bosses with copies of themselves, two with "stand still now".
   Compare names with a script, mechanics by reading.

## 3. Show it before any game code
One boss as a full film with sound, the others as three stills (entrance, attack, rage) in their real arena with their real model.
Stills: hero beside the boss, never in front; what the player does must be readable without the label; one light mood per phase.

## 4. What went wrong while building it
- A body made of soft see-through puffs disappears in rain and fog. A cloud creature needs solid balls; puffs only at the edge.
- Decals vanish on tiled arenas: tiles differ by about 0.2-0.4 studs. Measure the floor with rays, put decals at the 80 % height + 0.3.
- Fog cards: fade by camera distance and when seen edge-on, else hard stripes.
- Warning paths need a colour that is not the floor colour (red path on a red floor = invisible; warm white works).
- Lightning or rain between camera and boss hides him: keep them behind or at the side.
- Leg swing must follow the distance walked, not the time; then feet do not slide.
- Text in films: paint it on the frames that need it, then encode. Eleven overlay streams in ffmpeg took over 2 minutes, painting 24 s.
- A boss made of rigid parts looks stiff however good the effects are. Bend the body first: `creature-craft/references/skeleton-motion.md`.

## New boss body: lessons (2026-12-25, Rime Warden and Drencher)
- Every big part must belong to one attack (tank on the back → flood, manhole lid → geysers, umbrella → boomerang, mirrors → beam). No decoration without a story.
- Give each boss its own surface and colour family. Bright water with white veins reads as ice, so water stays dark with thin glowing lines.
- Cloth: folds as |sin|^0.55 look like creases, plain sine rings look like muscles. Coat = short upper part plus 5–6 separate hanging panels that knees and wind can push.
- Melted skins (voxel remesh): build them with the arms stretched out. If a hand touches the body in the rest pose, it melts to it and tears later.
- Rage form: keep one or two signs of the old body (hat, mouth) so it is clearly the same boss.
- Check from front, 3/4, side, back and face before any arena picture; look for swapped lining, parts poking through shields, and cropped weapons.

### Hands that hold something (user complaint 2026-12-25: fist looked like a lump)
- Three joints per finger, two for the thumb. Two finger joints cannot close around a handle.
- Fist angles that work: about 1.05 / 1.0 / 1.05 rad per joint; thumb goes across the palm, then lies along the fingers.
- Keep the wrist nearly straight: bring the forearm forward so hand and forearm point the same way. A hanging arm with a horizontal fist breaks the wrist and the sleeve swallows the thumb.
- Free grip length must be longer than the hand; no cloth or hem over the fingers.
- Claws sit over the fingertip like a thimble (slightly wider). Same radius as the finger gives ragged flickering edges.
- Always render the hand close from 4 sides before sending any picture.
- Blender speed: read all vertex positions and normals first, then write colours in one go. Writing while reading made one build take over 2 minutes, now 2 seconds.
- The user can see working pictures too. Judge the wrist itself (sleeve → wrist → glove), not only the fingers.
- Wrist bend: measure it, keep it under about 20 degrees. In the solver, turn the fist around the handle until it points along the forearm, and let it lie up to 25 degrees across the handle (`auto` in the vault's `film/mensch.js`, `G.hold`). If it is still bent, the forearm runs parallel to the handle: move the hand forward, not the wrist.
- Glove = one piece from flared rim to knuckles. No skin strip in the gap, no flat plate on a round back of the hand (bend the plate with the same formula).
- Handle thickness and finger length must match: a thin stick in a giant hand leaves empty loops. Thicken the handle and shorten the fingers.
- **Before sending any boss picture: skill `detail-lupe`** (every part and every effect layer alone, `teile_check.py` in every pose). Work out grips with the final position and turn of the body, otherwise the hand grabs into the air.
- **Movement and poses of bosses: skill `real-motion`.** Still pictures are moments out of a checked movement, not separate poses. Trail, dust, cracks and sound use the same numbers as the movement (true way of the blade tip, contact times of the feet). Armour on the shoulder must not fold up with the shoulder blade, it hides the face.
