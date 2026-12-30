---
name: boss-motion
description: "Rules with numbers for skeletons and movement of Roblox bosses, monsters, animals and people: how an attack is built (sign, wind-up, strike, stop, way back) and measured, how to audit a finished creature bone by bone, repair its recordings, add missing bones to a finished model, make it breathe, look at the player, blink and show feelings, give arms and legs a fair collision, and what a phone can carry. Built from a web search with sources (27 Dec 2026) and from a real audit of nine bosses. Use whenever a boss, creature or NPC gets a skeleton, an animation or a repair, when an attack is made, timed or looks weak, when movement looks stiff, slides, floats, twists or snaps, when hands or feet go through the floor, when a player gets stuck in or flung by a boss, or when the user asks for a rig like Meshy."
---

# Boss motion: skeleton, movement, life, collision

The user's rule: a boss has to move like a living being, down to the last detail. A model that looks good and moves wrongly counts as broken.
Division of work: `real-motion` = where movements come from (recordings of people). `creature-craft` = building the body. `blender-rigging` = rigging by hand in Blender. **This skill = the numbers, the audit, the repair and the living layer on top.**
Look things up in `references/` (eight reports with sources): 1 Roblox engine, 2 boss fights, 3 human bodies, 4 animals and invented creatures, 5 skeleton and skin, 6 procedural life with formulas, 7 how an attack moves and how to measure it, 8 how creatures and giants attack (one part per kind of boss). Read only the one you need. **Any attack: 7 first, then the part of 8 for that creature.**

## The ten rules
1. **Slow = big.** Time grows with the square root of size. Playback of a human recording for a giant of height H (player = 5): speed about (H/5)^-0.3. Starts slow, stops late, small parts quicker than big ones.
2. **Order in every strike:** hips, chest, upper arm, forearm, hand, each 0.05 to 0.17 s later. Everything at the same moment = puppet. Left and right arm never alike.
3. **Attack = wind-up, short hold, strike, stop, long return.** From the first movement to the damage 0.7 to 0.9 s (light), 1.0 to 1.3 (heavy), 1.3 to 1.8 (giant). The strike 0.12 to 0.45 s with at least three visible pictures. The return is the longest part.
4. **A wind-up is an outline.** Black silhouettes of all attacks at 200 px side by side: each one must be recognisable.
5. **Joints have limits.** Knee and elbow bend one way (0 to about 140), wrist 60 / 60 / 30, head 40 to 45 % of a head turn, the rest in the neck. No single spine bone does more than 60 % of a bend.
6. **What carries weight stands still.** Slide of a planted foot or hand under 1 % of the height, nothing under the floor, the body's middle above the feet.
7. **He turns with steps,** 30 to 60 degrees a second, never spins on the spot, never turns in the last 0.25 s before the damage.
8. **He sees you.** Eyes first, head after, chest last; hold the aim before the strike; look away 1 to 2 s now and then. Never stare like a turret.
9. **Nothing stands still for half a second.** Breath (in : out about 1 : 1.5 to 2), slow noise per bone, weight shift every 8 to 20 s, blink every 4 to 6 s (closing 0.1, opening 0.2).
10. **Every hit is a small shake on top of the running movement,** not a new clip. A big wince only for big moments.

## Work order for a finished boss
1. **Audit, no repair yet.** One helper per one or two bosses. Dump all bones 30 times a second out of the real game code (whole fight, calm players), then measure: joint limits, jumps from picture to picture, floor, sliding, frozen time, what both hands do, where the head points, distance of hands to the own body. After that look at pictures of every attack from the player's side. Table sorted by *how much a player sees it*: move, second, number, exact repair.
2. **Find the source of a fault before repairing it.** Three real ones: recordings read in the wrong order froze walk and idle of the rage phase; a big prop position was cut off silently; a piece that had broken came back because only a picture, not the state, was changed.
3. **Repair in the recording, by code, repeatable:** small functions per clip (add an angle with soft begin and end, hold, smooth, hips lower, hand to a place, shift one bone in time). Never by hand in a file that gets built again.
4. **Fades that get interrupted:** if a new movement starts while the last fade still runs, keep the mixed pose of the last picture and go on from there. Dropping it lets the hands jump by 1 to 3 studs. **First picture of a new attack:** the root of the boss often turns there while his body does not. Everything remembered in the space of the root (head for the look, wrist drag, springs) must be turned with it, else the head twitches 6 to 9 degrees. An endless idle that is ordered again just goes on, it does not restart. A hand that leaves the floor lets go of its bend slowly (4 rad/s), put down it follows fast (12 rad/s).
5. **Say the rest live:** breathing, look, blink, fingers, shake are never in the recording.
6. **Then the model:** missing bones and bad weights are added to the finished model, its look stays the same to the last digit.
7. **Look again** at every repaired moment, then the whole fight as a film, old next to new.

## Attacks (learned while 65 attacks of nine bosses were repaired, 27 Dec 2026)
1. **A sign before every attack, 0.9 s ahead, in the last walk.** Each attack has its own small gesture (scrape, look up, pat the belly, hand to the weapon). Seven signs of one boss have to differ as black outlines; a boss that stoops makes them look alike, so use height and side.
2. **Gather : strike = 3 : 1.** Hips move away from the target first, short trembling hold, strike with u^2 to u^3 (weapon) or fastest just before contact (bare fist), a stop of 0.05 to 0.12 s in contact (scaled with weight), body goes on 2 to 3 pictures, long way back.
3. **Clip, damage zone, sound and sparks share one number.** Write the contacts of every attack into a list (second, bone, floor or player) and measure: is the hand there, is it fast, is it on the floor? Drops that came 0.5 s before the thunder were found that way, not by eye.
4. **What he holds has to be seen in his hand.** Names of held things must be the same in recording and show, upper and lower case included: one letter hid an anchor and a mast for weeks without any error message. Let a check compare both lists; measure the distance from the thing to the middle of the fist.
5. **Own blows go back into his body** (the arm stops, chest and head get the shake), a miss gets an own ending (empty snap, looks at the empty hand).
6. **One feint per boss at most,** and only in an attack that is already known.
7. **Order:** first round as written so everybody learns it, later mixed from a bag, never the same twice, two similar ones kept apart.
8. **Fair:** warned at least 0.75 s before the damage (0.3 s hit even a perfect test player), aim fixed 0.25 s before, after a heavy attack an opening of 0.8 to 1.5 s.
9. **Feet:** the body turns by steps between two blows; frozen or floating poses slide most (47 % -> 8 % by pinning the foot).
10. **Look at every attack with everything on:** arena, players, zones, sparks, 9 pictures over the whole length. Faults that numbers did not show: hands without forearms after a change of skin, a sparkle in front of the face, a zone under the body.

## Twitches: the last strict check (27 Dec 2026)
Films at normal speed hide a joint that jumps for one single picture, the user still feels it as "komisch". After everything else is done, measure every joint against the bone before it, picture by picture (30 a second):
1. **A joint has to gather speed.** Limit the change of the turning speed, not the speed: about 390 rad/s per second, for all limbs and fingers, as the **very last step** of the pose (after foot pinning, hands on the floor, held things). Elbows went from 140 degrees in one picture to at most 40, and no strike moved by more than 0.03 s. Clear the memory at a hard cut.
2. **Ropes, tentacles, hair, tongues, sails:** their direction is mostly right, but the side they show is worked out anew in every picture and flips as soon as the strand is straight or folds back. Carry the side on from the last picture by the shortest turn and let it follow softly (at most 5 rad/s). One boss had 13,341 flips in a fight, afterwards 28. When the root of the figure turns, turn the memory with it.
3. **Twist bones and a forearm that rolls with the hand:** an angle jumps from +180 to -180. Keep the nearer one of the two and limit its speed.
4. **Feet that lift and touch again at once** keep the place where they are seen.
5. **Movement and camera of a cut need the same clock** (same tiny tolerance), else the new pose shows for one picture in the old camera.
6. Jumps out of water, holes, shells: blend the height over 0.3 s instead of switching it.
7. Not every big number is a fault: camera cuts, hit-stops and really fast strikes (three pictures getting faster) stay. Look at the pictures before and after before repairing.

## Skeleton
- Meshy, Mixamo and the like give a body skeleton without face, tail, cloth or helper bones and only work with human-like bodies. A code skeleton with jaw, cloth and chains is already better; what is missing in practice: **face, half bones, twist bones, testing**.
- Skin between two bones keeps only cos(half the angle) of its thickness: 90 degrees = 71 %, 120 = 50 %. Repainting cannot repair that, **bones can**. Half bone in a joint (takes half of the bend): 120 degrees = 87 %. Two twist bones in the forearm: 77 % becomes 97 %.
- Half bone without repainting: weight w of the child at the joint: w <= 0.5: parent 1-2w, half 2w; else half 2-2w, child 2w-1.
- Hard pieces (horn, metal, plank, button) hang 100 % on one bone. A soft body that is meant to be closed needs closed edges: look for open rims at throat, armpits, belt.
- Face with few bones: jaw, 2 brows, upper lids, eyes that turn, throat or cheeks. If the brows are separate lumps of the mesh already, a new leaf bone is enough. A head bent 10 degrees down reads as an angry brow.
- Roblox: 20,000 triangles per mesh, 4 bones per point, root without weights, unique names.

## Life on top (all of it small)
| Layer | Start value |
|---|---|
| Breath | chest back 1.5 degrees, head gives back 70 %; giant 4 to 5 s, tired x 2.5 |
| Look | neck 0.2 / 0.3, head 0.5 of the angle; at most 60 to 70 degrees, 25 to 60 degrees a second for giants; off in strike, roar, fall |
| Noise | sines of 3.1, 4.7, 7.3 s x size factor, 0.6 to 1 degree, fingers 2 to 3 |
| Small hit | 3 degrees, 2.5 Hz, damping 0.45, over in half a second; roll at most 2 |
| Feelings | in 0.12 s, out 0.5 s; angry: brows down and in, lids 60 to 70 % open; pain: shut 0.2 s; tired: lids half, jaw with the breath; glad when a player is hit |
| Voice | jaw follows the loudness, he breathes in before he shouts |

## Collision
- The skinned mesh collides with nothing. Limbs as **capsules** (two bones and a radius) calculated on the player's own machine: whoever is inside slides out **sideways only**, at most 26 studs a second, 40 for fast limbs, never up, never down, never outside of the arena, off in cut scenes. Damage stays with the server.
- Radius from the mesh: 80 to 90 % line of the distances of the points to the bone line, not the maximum (armour spikes).
- Two limbs that push a player to and fro (he stands between the legs) make him tremble: as soon as the push turns round, he goes one way for 0.35 s, out from the middle of the boss.
- The round body in the middle and the limbs share one speed limit, else both pushes add up.
- Test: a player who walks into the nearest limb for 2.5 s and stands still for 2.5 s, through a whole fight, also in the second half of the boss. Good: 0 pictures outside, 0 thrown up, deepest rest under 1 stud, trembles 0 % while he stands still.

## Roblox facts that cost time
- Write only `Bone.Transform`, read `TransformedWorldCFrame`. Roughly 0.002 ms per write: fewer writes is the only lever; skip fingers and face when he is small on the screen.
- A moving skinned model without a Humanoid may get its clusters built again and again: check `updateInvalidatedFastClusters` in the MicroProfiler (LibMP, `require("@rbx/LibMP")` in Studio). Measured with our Brute (73 bones, all moving, no Humanoid): built only when the model appears, `updateBones` is tiny. No Humanoid needed.
- No colour, size or transparency changes per frame on the body.
- Roblox gravity (196) is 5.6 times real gravity: a giant that falls with it looks like a toy. Let him fall with 28 to 45, attacks up to 75.

## Faults found in nine finished bosses (look for these first)
Hands flat but wrist folded 120 degrees when the arm presses on the floor · hands under the floor in low poses · head through the floor in a leap · the same bow at every end of a walk · turning on the spot without steps · hand flips when the holding stops · both hands mirror each other · chest drum too fast to read · frozen rage walk · broken weapon whole again · hands inside the own gown or belly · neck bent in one joint · tentacle bends everywhere at once instead of a travelling bend · jaw not following the head · blink rhythm like a clock · a wince at every drop of damage.

## Learned on the tenth boss (Baron Blackrain, 27.12.2026)
- **A joint that flips in a recording** (the elbow turns 90 degrees from one picture to the next, common when an arm crosses the body): smoothing only smears it. Take the pose before and the pose after (about 0.5 s apart), draw one soft arc between them, then smooth the seam.
- **A throw:** do not move the moment of release to the hand, move the hand: warp the clip in time until its fastest picture is the release (within 0.03 s). The effect code keeps its number.
- **A foot that lifts and touches again at once** (he stops in the middle of a step): lock it where the player SEES it, not where the clip wants it. Otherwise it jumps more than a stud in one picture.
- **Read the measuring tool before you repair:** "finger 120 degrees" was the sum of three joints of a closed fist, "talons 88 degrees turned" was a planned spin. Look at the pictures of that second first.
- **Roblox takes at most 20 MB per model file.** Weigh the pictures early: relief maps as PNG and one big picture with holes (wings, fur) make up most of it. Relief as JPEG q92, the picture with holes at 1280 wide with colour steps of 3: from 37 to 19 MB, no difference to see side by side.
- **Preview film with the very file that will be uploaded,** not with the bigger master.
- **Rain, wind and hum beds:** measure the loudness of every second of the finished film. A quiet place in a recording makes a hole nobody hears while mixing. Use overlapping pieces.

### Second round with strict checks (27.12.2026): everything was green and still wrong
- **Measure with the real skin and with your own list of contacts,** never with the list the repair used. Per contact add up the way of the corner of the sole that carries the weight, in % of the height (target under 1). It found 14 to 24 % in the fall of a boss that all other checks had passed.
- **He falls and kneels:** let the legs reach for their final places while he is still in the air (0.4 s before the landing). If the pose is only blended in after the touch-down, both feet slide into it and sink into the floor.
- **One picture alone against its neighbours** (turn of this picture minus the middle of the ones before and after) finds a joint that snaps over. A limit on the largest step does not: it cannot tell speed from a fault.
- **Two attacks look alike before the hit?** Change the outline, not the angle: one hand high and one low instead of both up; legs drawn up before a dive. Compare all pairs 0.45 s before the first damage.
- **Whoever calls something down must pull it down:** the hand moves with the falling rain and is low when it lands, not 0.3 s later.
- **Look at him from behind, from above and from the side, and at the half second of every explosion.** A light mesh that is only scaled up becomes a yellow egg: use a few big soft glowing particles for the flash. A cloud made of a mesh looks like a stone: soft particles round it.
- **Cut scene cameras and changed movements:** whoever changes a pose must look at the cameras of that second again. A close-up from above drove straight through the hat after he had learned to bow. Safe: lower than his chin, in front and to the side, about one body height away, light and face in one picture. One look at every 1.4 s of the finished film finds it.

### Third round, after real videos and measured tables (28.12.2026)
- **Tentacles, hair, tongue, sails: blend the direction of every piece, never its place.** Two poses blended by place cut the corner: the arm folds up for one picture. Going piece by piece from the root with blended directions took one boss from 4,105 folded pictures in a fight to 441.
- **A floor rule needs an off switch.** "Never under the floor" held a boss waist-deep in a portal he should dive through. Give the rule a weight over time. After every such change compare the height of the hips before and after for every attack: it finds this in seconds.
- **A strike or bite gets faster until it touches.** Braking before the contact (a soft curve at both ends) takes the force away. The slow part belongs in front of the strike and behind it.
- **Toes stay flat until the push-off, knees come out in a crouch, a foot that stands really stands.** Clips start where he already stands, else he slides into the first pose.
- **Fingers need about 0.1 s from open to closed.** Faster reads as a flicker.
- **Several bosses must not share one walk.** Same recording, different body: stiff legs and swaying trunk for heavy armour, sinking into every step for a giant.
- **Gallop:** real dogs keep each paw down for only 22 to 24 % of the stride, then fly gathered. Too long on the floor looks like crawling at speed. Shorten the contact and lengthen the stride together, else the legs swing less.
- **Toad:** the jaw opens in two steps, a little before the tongue leaves and wide while it comes back. In a hop the hind legs push, the arms hang for a moment, then catch him.
- **Dancer:** eyes and head stay with the audience, then snap round in the last quarter of the turn. A curtsy goes head, chest, knees, and back in the other order.
- **Belly laugh:** about 2 bounces a second, chest and belly first, head after.
- **Look at every scene of the before/after film yourself.** All numbers were green while the diving boss was wrong. Show fine movement with a calm camera and no effects, big attacks in the arena.
- **Play whole fights with only the hips** (pose x root, 30 pictures a second, a player who runs around, several seeds side by side): 15 seconds per fight, and it finds the one step in fifty where the body drops at once. Cause here: the depth in a hole came from yes or no. Let it come from many points around the feet and from how far each floe is under water.
- **An angle that is asked anew in every picture tips over at half a turn.** A snake that looked along her way turned 125 degrees in one picture. Count the angle along the way from the moment when she looks along it, and choose the side her body goes, not the shorter one. Measure the turn of the hips per picture, not only their place.
- **Big things in front of the camera** (a torn-out floe, a post, a wreck) turn to glass on this player's own screen (about 88 % clear, quick in, soft out). In a cut scene they are gone for that shot. Only solid things: never waves and rings (a danger must be seen), never what the boss holds, never what surrounds him, never the cups of a guessing game. Write down during a whole fight what became glass and read that list: it showed three wrong ones.
- **Code that adds to the camera every frame** must stop when somebody else holds the camera (`CameraType.Scriptable`), else the steps add up and it flies away.
- **The Luau program does not start** (Windows Smart App Control): leave the protection on. Run the same checks inside Roblox Studio in Edit and read the result from Studio's own log file (vault: `pruefen/werkzeug/lauf_in_studio.luau`).

Example with all tools: private vault `Games/RainCatcher/design/bosse_v3/roblox/` (`nacharbeit.py`, `skelett.py`, `luau/ClipLife.luau`, `luau/BossBody.luau`, `pruefen/`, `baron/streng.py` = the strict checks), notes in `Rain Catcher/42 Skelett und Bewegung`.

**Is an attack fair?** The vault tool `Games/RainCatcher/design/bosse_v3/roblox/pruefen/karte.py` draws the danger of every attack from above (red = hits now, orange = warning, dark = safe) out of the real game code. Look at it for every new or changed attack.
