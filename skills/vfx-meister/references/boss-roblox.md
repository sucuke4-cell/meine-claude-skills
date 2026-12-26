# From a boss film to a boss that can run in Roblox (first pilot: The Drencher, 2026-12-25)

Code and example: private vault `Games/RainCatcher/design/bosse_v3/roblox/` (`README.md` there is for the user). General parts, use them for every boss: `spiel_modell.py` (light model, baking),
`packen.py` (movements), `luau/ClipRig.luau`, `luau/BossHost.luau` (server), `luau/BossView.luau` (client), `laufen.py` (runs Luau with a small stand-in for Roblox), `vorfuehrung.py` + `spiel_film.js`
(the real code as a film), `ton_spiel.py` (sound from the events). **Everything was checked on the computer only, never in Studio.** Say that to the user every time.

## 1. Order
1. **Light model** (`kit.SPIEL`): under 20,000 triangles per mesh, at most 4 bones per point, 7 meshes by material. 162,000 became 32,750. Shape stays, small things go into the pictures.
2. **Bake** colour, normal, rough, glow from the film model. View: 4 sides, both sleeves from near, plain colour, normals.
3. **Movements**: the takes of the film, thinned out per bone (allowed error: .3 degrees for trunk and legs, .45 for arms, .9 for fingers), packed as text. 89 s (19 movements, body and giant) = 190 kB of Luau (limit 200,000 characters per module: two modules).
4. **World** (pure sums, server and client): where every umbrella, boat, wave is at second t. **Fight** (server): which attack, who is hit, when open. **Show** (client): draws all of it out of (job, t).
5. Tests: `rig.luau` (bones), `bots.luau` (fair?), `netz.luau` (delay, late guest, size of the mail). Then the replay film. Then look, repair, repeat.

## 2. The rules that made it smooth
- The server never moves a model. It sends "attack X began at server time Y" (a whole fight: about 8 kB per player). The client draws every frame new. A late guest sees the right picture at once.
- One-time things (drops, sound, shaking) start when their moment passes, and only if it passed less than .4 s ago.
- Change of a movement: mix the bones for .3 to .5 s, but let the **feet step over** one after the other to their new place. A plain mix makes them slide.
- Feet that carry weight are held in the world (foot lock), the knee follows by two-bone sums.
- Weapon thrown: the grip changes softly over .16 s between "in the fist" and "in the air".
- Judge a hit by the moment the player saw: .3 s + ping behind. Else clean jumps count as hits.
- Never the same attack twice in a row, also when a rule replaces one (somebody hides at his feet).

## 3. Mistakes and their quick test
| Seen | Reason | Test or repair |
|---|---|---|
| holes in a sleeve | hidden faces were cut by rays against four-sided faces; the exported triangles bend the other way | triangulate first, then cut; never cut islands of up to 6 faces inside a seen surface; count small loops in the edge (`loch.py`) |
| grey spot in the middle of a round water sheet | all points of the picture meet in the middle, small versions of the picture mix it | lay the middle flat (a cap with its own flat piece of picture) |
| cap or bottom missing | corner order looks inwards | turn every piece outwards by its normals after building (`face_out`) |
| water crown looks like thorns | points made of triangles | a bent sheet, fingers and loose drops as see-through picture, `alphaMode: BLEND` in the GLB |
| ring of waves shows steps | every piece had its own height and was too short for the outer edge | neighbours share the height at the seam (lean the piece), length = 2 (r + depth) tan(180/n) |
| giant without legs sinks, his foot stays and is open at the top | foot hangs on the root bone, root stays on the floor | when the hips are deeper than 3 studs, the root goes with them |
| giant falls through the world | fall formula had no end time | print the lowest and fastest bone per attack (`vorfuehrung.py` does) |
| attack goes on although he has no life left | next step only asked at the end of a job | stop as soon as nothing shown is still in the air; nobody is hurt any more |
| cutscene camera in a flower bed, behind a sign, inside a player | arena and places of the players not known | low cameras stay inside the ring, else go up over the beds (9 studs); players on a bow of 19 studs; view every cut with players |
| head behind the life bar | bar covers the top 11 to 20 percent | frame the head below it |
| he trembles while he is sprayed | the small wince began anew with every drop | at most one wince in 1.4 s |
| bots are hit although they jump right | their own forecast had too big steps | forecast with the same small steps as the hit check, else the test blames the attack |
| big water sheet is there or gone in one frame | drawn as soon as its height was over 0 | everything grows out of a place and goes back into one; `boss.sh pop` on the finished frames |
| body flashes up for one frame when one model is swapped for the other | a time test (`t < rise - 0.02`) and the clip change did not fall into the same frame | ask the thing itself (which clip is on?), never two clocks for one moment |
| weapon hangs in the air when its owner sinks, then jumps to the new body | the swap handled the body only | everything he holds goes down with him and comes up with him; open the floor and make a splash at the place where it breaks through |
| new splash is cut off just before the next hit | the mix goes quiet before every big hit | no quiet moment before a hit that has a lead-in; look at the wave picture of every place you changed |
| black hooks under a flying lid | piece copied from his shield, with the straps for his arm | look at every borrowed piece from **below** and alone |
| he pushes the players to the edge, no room, camera too near | he walks after the nearest one, bots stood stubbornly in front of him | walk goal: middle of the arena and 17 studs away; bots walk round to the open side; print place and distance at the start of every attack |
| one player who only stands there makes the fight dull (two attacks only) | throw not possible to the nearest one, so always the substitute | look for **any** player who stands right for this attack, substitute only if there is none; count how often every attack came |
| bots shake | full speed to the goal | speed gets less near the goal |

## 4. What the bots have to show
Three players: one stands (must be hit by **every** attack), one dodges after .35 s, one after .6 s. They only know what is drawn on the floor and never run faster than 16 studs a second.
Good = eight whole fights with different seeds, the two who dodge get at most one hit in four fights (reached here: 2 hits in 8). Every attack must come about equally often. If not: is the warning too short, is a second danger in the way out, or does the bot itself plan badly?

## 5. Replay film
`vorfuehrung.py` writes down everything the Show puts into the world (bones, pieces, drops, sounds, camera), `spiel_film.js` draws it with the **game** files. It found mistakes that all number tests had missed (giant under the world, foot left behind, camera in the flowers).
Tell the user what it is: "drawn from the real game code, not recorded in Roblox".

## 6. Still to be seen in Studio (list it for the user)
Import of bones and weights, `Model:ScaleTo` with bones, see-through water pieces, speed on a real phone.

## 7. Lessons from boss 2 and 3 (one recipe for every boss)
What stays the same for every boss: fight base, show base, clip player, host, view, tests, film, sound mixer. New per boss: World (pure sums), Fight (which attack, who is hit), Show (picture), loose pieces, cameras.

| Seen | Reason | Test or repair |
|---|---|---|
| fine parts (nails, chain links, hair) have holes or black spots after baking | hundreds of tiny islands in the picture | join fine pieces first, then bake; keep the corners of the mesh **with** the picture (npz), never unwrap again |
| bake ends with "Killed" | 15 GB of memory, three bakes at the same time | at most two; write the GLB (about 200 s) in the background |
| a mesh has more than 20,000 triangles | fur and ropes | thin out per bone and material, look at it from the distance of the player |
| something big stands before the lens (lantern, mirror, post) | cameras do not know the pieces | pieces fade out near the camera (gone at 7 to 9 studs, whole at 11 to 13); write down where posts stand **before** placing cut-scene cameras; film from the middle of the arena outwards |
| a thing hangs in the air after the boss has burst | one function hid the mesh, another one showed it again in every frame | only one place decides if a mesh is seen; look at the last five seconds densely (4 pictures a second) |
| boss turns on the spot when a clip with another direction begins | the clip ends turned or beside the root | after every attack take the root from the end of the clip, mix .3 to .5 s with steps |
| cut scene begins in a normal attack | a number in the job had the name of a flag (`cut`, `turn`, `rage`) | reserved names stay reserved |
| test players run into walls or do not find the safe place | they only know danger fields | the World gives them walls (`block`), a hint and a wish |
| a wave is hit by its own reversal at once | it turned without a warning | every danger that changes its way is shown .9 s before |
| all test fights look the same | the seed 1, 2, 3 .. gives almost the same first random number | multiply the seed with a big prime first; count how often every attack came |
| run looks jerky | cycle finder took the two halves of one step | look for a cycle of 15 to 31 frames in the recording of the run, mix 5 frames |
| painted highlight looks like a white lump | highlight on a small piece of glass | highlights small, or leave them to the light |
| network test needs too long | 100 bones, 60 pictures a second | 30 pictures a second are enough for the test |

Order that saved time: World and Fight first with test players (seconds per try), then pieces and Show, then single pictures of every attack, then the whole film once.

## 8. Lessons from boss 4 (The Glacier Brute)
| Seen | Reason | Test or repair |
|---|---|---|
| boss jumps for one frame in the middle of a clip | the clip goes over a cut of the film, two recordings meet there | print the biggest bone step per frame of every clip; split the clip at the border of the recordings |
| a piece of the floor is there in the sums but not in the picture | the piece was missing in the list of solid things (`solid`) | pieces picture and one wide picture of every attack before the film |
| "picture is full" when the effect pieces are made | many big pieces in one picture | several pictures (one per kind: ice, rock, snow, floor) |
| the fight ends in the middle of a long scene | a danger that is always there (`always`) counted as "still in the air" | dangers with `always` do not count for the end of the fight |
| two seconds of the film show only a wall of ice | the camera stood outside the wall that closed | look at the whole film as a sheet with two pictures a second; for attacks that close around the players film from above until they open |
| the network test says "phone is late" | news on the way counted as an error | allow news that are younger than .45 s |
| machine starts again in the middle of a long film | nothing | keep the frames, delete the newest three, go on (`KEEP=1`) |
| packing a finished film takes minutes | film is packed twice (once by the renderer, once with sound) | pack the frames **once**, together with the sound |

## 9. Lessons from boss 5 (Voltara, a body of 78 studs that crawls)
- **A very long body is a way, not a pose.** Server and phones share one module (`<Boss>Body`): a list of places, "how far is she on it" as a sum of time, and for every bone a place on that way (`rig.lead(self, bone)`). The clips only move the neck, the arms and the jaw. Bends have a smallest radius, so she never folds.
- **Players change the attack with their water:** the server sees it, sends one small event with the time, and server and phones change *their copy of the job in the same way* (`World.short(job, t)`). Never send the new job.

| Seen | Reason | Test or repair |
|---|---|---|
| warning signs hardly visible, white | the picture of the piece was grey and only tinted | signs and warnings carry their real, strong colour in the picture itself |
| glowing parts look dull in the preview | the material did not arrive (name of an Enum) | check once in the picture that every Neon part glows |
| see-through body has black spots | a shadow value above 1 became "not a number" in the colour sum | clamp every baked value to 0..1 before colours are made of it |
| hips stop at one height | places are packed in 16 bits, he went higher | the packer gets a `span`, a test compares the highest point |
| a mirrored line disappears | negative size of a part | turn it instead, sizes are always positive |
| the camera of a cut scene stands behind the fence | he turned round before the scene, the scene is seen from his front | search the whole circle for a free place, keep inside `out` |
| film shows an attack that was cut off by an event with the old movement | the list of movements was compared by number | compare the movement itself, a list can change |
| `t >= 3.4` misses by nothing | seconds are sums of small steps | own times always with `t >= x - 1e-4` |
| the film file is twice as big as the others | much rain and lightning | `-crf 28 -maxrate 6500k`; the picture stays clear |

## 10. Lessons from boss 6 (Gulpmaw, swallows the players)
- **Skin that stretches is a number, not a feeling.** Move the finished model through every clip and measure how much each edge grows (`dehn.py`: longest edge now / in rest). Above about 6 times it looks like chewing gum. Repair: let the weights of two neighbour bones flow over a wider strip of skin (`WEICH = {'Beine': 80}` in `stoff.py`), then measure again. Here 12 to 18 times became 4 to 6 times.
- **Heavy and short legs: hop, do not walk.** A walk of a human on a toad slides. A hop is honest: both feet leave the floor, the way is only made in the air (`World.arc/pace` with `rig.hops`), dust and sound at the landing.
- **Players that are carried** (sucked in, lifted by a bubble, swallowed): every phone moves its own character (`BossBody.new` with the sums `push`, `floor`, `block`). The server only checks that nobody is faster or farther than the sums allow.
- **A room inside the boss** is a second arena at the same place: list what is hidden, what is shown, and when the screen is black; test `floor` with the falling player.
- **Look players up by key** (`World.key(id)` = "p1"), never by number: a list that travels over the net changes its order.

| Seen | Reason | Test or repair |
|---|---|---|
| thighs turned by half a turn between two pictures | the bone may twist freely about its own long axis | the packer keeps the twist near the one of the picture before |
| the lamp on the rod lies beside its rod | the chain was led bone by bone, the last one was not | lead the whole chain, also the thing that hangs on it |
| camera of an event looks at the wrong second | the job data in the film are those of the start | ask the sound list for the real moment (`ctx.snd(name, from, to)`) |

## 11. Lessons from boss 7 (Monsoon Queen, dances and has no legs)
- **Look at the turn of the hips of every clip before you use it.** Dancers turn all the time: a calm-looking piece of a recording made her whirl twice around while she only waited. Print heading per half second. Waiting and walking: less than 30 degrees. Search calm windows with a program (`ruhig.py`: heading, way of the hands, highest speed).
- **The next movement begins where the last one ended**: place **and** heading (`Fight:after(root, clip)`, `World.next`). Two headings that are 180 degrees apart make the mix flip from one side to the other in one picture. The test prints the biggest step of both hands: a value above 3 studs per picture is a flip, not a fast arm.
- **Light cones and glow discs veil the whole picture.** Twelve weak cones on top of each other are one white fog. Per effect at most two layers that cover the figure, and look at the picture without them once.
- **Ribbons, belts and rings that wind round a figure need an up direction of their own** (`rope(…, lean)`), otherwise the flat side turns to the camera edge-on and the ribbon vanishes. Put their centre on the hips, not on the root: a dancer leans.
- **Elbows of long thin arms need a soft zone of weights** (at least the width of the arm on both sides), otherwise the sleeve breaks like cardboard.
- **Quiet moments need a visible reason for the sound that stays.** Silence of zero sounds like a mistake; the visible rain, very soft, carries the pause.

## 12. Lessons from boss 8 (Captain Gumball, eight arms, tools, party games)
- **A test player must really play every rule to the end.** The golden gumball was never thrown back in all the test fights, because the clever player waited for a value nobody set. Check per attack: solved once, failed once, stood still once. A second set of players that does it **wrong on purpose** (runs at the red light, leaves the circle) proves that every attack can hit.
- **An attack that never hits the one who stands still is decoration.** Aim the way of a bouncing ball: try 40 directions, count how near each comes to the player it means, take the best.
- **Tools live in the show, not in the clip.** Stick, pan, lamp and trumpet are own pieces; the show puts them into the arm with a spring and tells the arm where to go. So the same recording can hold four different things.
- **Arms without bones in the recording** (tentacles): one plan per arm (where to, how strong, which bend), springs in between, and one hook that is called once per picture **before** all arms are laid.
- **Thin curls (moustache) need as many bones as an arm** and weights by the distance along the curl, not through the air. Otherwise the curl folds onto itself.
- **Cloth and other height fields: check every triangle, not the mean.** 85 of 1008 triangles of a curtain were turned round and shone like bright strips. Sign of the normal per point, turn of the corners per triangle.
- **Fire that is only white has too much glow.** Several cards on top of each other add up. Glow about 0.15, strong orange in the paint, and look at it on a **bright** floor.
- **A boss that doubles over needs the camera from the side**, 25 studs away, otherwise his hat fills the lens.
- **Film cuts follow what happened** (the sound event "coins", "ouch"), not a time that was planned: the moment depends on the players.
- **After deleting baked parts:** paint first (`TEIL=<Part> FERTIG=1`), then write the model (`FERTIG=1`).

## 13. Test place for Studio without any upload
Goal: the user opens one file, presses Play and one button, and sends one picture of a report. One `.rbxl` per boss (all in one file = far too big and slow).
- **Models inside the file:** pack meshes and pictures of the GLB small (zstd, base64, StringValues below 200 000 letters, every piece a multiple of 4 letters), rebuild them on the client with `EditableMesh` (bones, weights) and `EditableImage`, freeze with `CreateDataModelContentAsync`, fall back to the editable mesh. Studio only, unpublished place only (`game.PlaceId == 0`), the scripts do nothing elsewhere.
- **PNG or JPEG cannot be read by Luau:** an own small codec (8 x 8 DCT, whole-size colour planes) gave 36 to 43 dB at a quarter of the PNG size and unpacks a 1024 picture in under 0.1 s.
- **One anchored part per rig.** Two anchored parts are never one assembly: the weld between them switches off, and skinned meshes only share bones while they are joined. Anchor the part with the bones, weld the rest to it (`Massless`), test with `AssemblyRootPart`.
- **`Weld` with its own `C0` instead of `WeldConstraint`** when the model is put together outside of the world: the constraint had bugs there.
- **Lune writes and reads real `.rbxl` files.** The strongest check without Studio: open the finished file, run its server and client script against each other in a small stand-in, compare every property that is set and every Enum with Roblox's own list, play whole fights, then compare the unpacked meshes with the GLB corner by corner.
- **Test the test:** put two wrong properties and one wrong anchor in on purpose; the check has to find all three. An `errors` line in the report must turn the run red as well, or errors that the report catches go unseen.
- A new helper in a shared module: look first whether the name exists (`ClipRig.hold` did, and the later one silently wins in Luau). The linter says `DuplicateFunction`.
- With one player some attacks never come (throws need somebody who stands right). In the watch mode give the boss a place in front of him instead.
- What no script can measure: whether the skin follows the bones. Ask the user for a picture in motion, and give a button with the other way of joining the bones.
- Particles cannot use an EditableImage: take `rbxasset://textures/particles/...` for the test and say so.

## 14. From the finished fight into a running game (hand-over package)
Goal: another session with Studio builds it in without asking anything.
- **20 MB per file is the limit for uploads** (Open Cloud Assets guide). Check it before writing the guide. Normal maps as PNG are the biggest block: JPEG q92 without colour subsampling, then colours of 2048 with q88, only then 1024, face last. Compare skin, bones and weights byte for byte and look at both pictures side by side.
- **A switch per boss, all off.** The game stays as it is until somebody turns one on, and one word brings the old boss back. If a model or the code is missing, the old boss stays and the output says what is missing.
- **Small hooks at fixed lines instead of a patch of whole files**, with `--check` and `--out`. It then fits before or after the packages of others. Test it on a copy of today's game **and** on a copy with the waiting packages; the order that works goes into the guide.
- **Keep the owner of hearts, reward, saving.** The new code brings the fight, the old service keeps the rest. Look for everything that counts something at the old places (hits, dodges, blocks for a winner card), otherwise it silently stays zero.
- **Run the game's own server and client files against the new fight** in the stand-in, with fixed plans: whole fight, freeze, late player, far away and back, empty arena, everybody out, test buttons, server hangs, an error in the middle. Reward exactly once.
- **Freeze powers stop both sides at the same moment** (one message with time and length) and never inside a cut scene.
- **The importer may turn the axes of every mesh** (here 180 degrees). Do not guess: compare the area-weighted middle of the skin with the middle of its box, vote over all pieces, write the turn as an attribute that the drawing code reads.
- **Sounds as one sheet per boss** (all takes in a row, a table with start and length): 8 uploads instead of 200, and one id to enter.
- The guide needs: order, list of files with the place for every id, how to check, how to undo, what is a proposal, what nobody has tested yet. The text the user pastes names the permission to upload in one own sentence, so the user can delete it; say so.
