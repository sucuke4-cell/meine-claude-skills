# Boss fights that do not feel the same (2026-12-25)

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
