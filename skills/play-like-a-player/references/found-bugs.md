# Bugs we really had

One row per bug: what the player saw, how it was found, the cause, the repair, how to avoid it. Newest lessons are added at the end of their block. Numbers are from our own fights.

## The fight itself
| Seen | Found by | Cause | Repair | Avoid |
|---|---|---|---|---|
| I press shoot and nothing comes | share of the fight with an empty tank: 27 to 49 % | refill planned for short fights | refill faster, dodging gives water: 4 to 16 % | measure "can I act" for every fight |
| The umbrella block is never needed | uses of each button in one fight: 0 | the only blockable attack came at place 5, the fight was over before | special attack among the first three | table skills against attacks |
| After two fights I know him by heart | list of attacks, twice the same | fixed order | shuffled bag, never the same twice in a row | compare the order of two fights |
| He dies before he gets angry | the rage scene never appeared in the film | health and damage changed at different times | health checked against real damage, both halves have a length | test: both halves are seen |
| One boss falls in 24 s, the others need 60 | all fights side by side in one list | his toughness was never adjusted to the new water | toughness 1.7 to 2.5: 39 s with the strongest umbrella | always look at the whole family, not at one |
| I was hit and there was no way out | every hit written down with its reason | area larger than the way a player can walk in the time | longer sign, smaller area or a safe ring | time of the sign against the time of the way, for every attack |
| I dodged and was still hit | hits with "seen", "where", "walking" | the server sees the player about 0.3 s late | server looks at the place he had, windows 0.35 s | add the delay to every window |
| I wait and watch | share of time without danger and chance | long walks of the boss, scenes that cannot be skipped | shorter ways, skip after the first time | measure waiting |
| A new reward never comes | whole fights counted: how often is the bar full? 0 times in the short ones | only the rule was tested, not how often it happens in one fight | ordinary hits count a little too: 1 to 2 times in every fight | after every new reward: count it in whole fights of every boss |
| On the harder levels his arms come after his blow | time of the drawn blow against the time of the real one, per level: 1.16 s apart | the recorded movement ran at the pace of level one | movement runs at the pace of the level | check every level, not only the first |
| One attack pays five times | list of all rewards with times | paid per catch, a long rain is caught again and again | once per attack | a reward needs an owner: one attack, one pay |
| Going out and in again fills the tank | the random player | entering gives a full tank | the old value is kept for a while | try every reset: leave, die, travel |

## Camera and picture
| Seen | Found by | Cause | Repair | Avoid |
|---|---|---|---|---|
| Suddenly I am inside the boss, a coat or a pillar | camera distance per frame, share of hidden frames | Roblox moves the camera near when something is between | own fight camera: farther, higher, body turns to glass | count the frames, do not trust the eye |
| The picture trembles | two camera scripts in the list of frame steps | both write the camera, one after the other | one owner, the other one asks `active()` | list all frame steps and who writes what |
| On the phone the boss is out of the picture (58 %) | same fight without a tester who turns the camera | both thumbs are busy | the picture follows softly, a finger wins: 0 % | the tester does nothing a player cannot do |
| The picture snaps when I walk out of a fight | largest turn in one frame: 17 degrees | the offset was taken away by a share per frame | at most 126 degrees a second, never by share alone | measure the way back too, not only the way in |
| After losing, the camera looks into a house | angle between camera and figure, frame by frame | my camera put its last picture back over the new one | `reset()` whenever somebody is put somewhere else | every jump of the player starts the camera anew |
| The camera nods when I jump | reading: "is he under me?" was asked against my own height | jump = he seems to have dived | compare with the floor | never measure against something that moves |
| The picture jumps when I look down | reading: "first person" was guessed from the flat distance | steep view looks like first person | real distance | ask for the thing itself, not for a sign of it |
| Roof and two lamps hang in the air | film in full size | the post turned to glass, its lamps did not | parts with the same name close together fade together | things of several pieces fade as one |
| A coloured blot lies over half of the sky | film in full size, while looking for something else | a lantern right at the camera was glass, but a glowing one still shows at 14 % | the nearer to the camera, the clearer (98 %) | test see-through with the brightest thing, right before the lens |
| My own umbrella hides the boss | share "hidden by my figure" | effect drawn at full strength right before the camera | softer near the camera | measure what covers him, own things too |
| Black boss before a black sky | grey picture | light only from above | rim light, outline, light behind him | look at a grey picture |
| He is only a white spot | film in full size | ten hits a second, each one flashes | hits gathered, brightness capped | test with the fastest weapon |
| His outline flickers | film frame by frame | switched on and off by a limit | switch on and off with a gap between the limits | two limits instead of one |
| After my death the camera stands far away, for good | die in every place where the game holds the camera, then ask: whose figure does it look at? | the camera was held by a scene (Scriptable) when the new figure came; Roblox then keeps the old figure as CameraSubject | on CharacterAdded: CameraSubject = the new Humanoid | rule for the random player: the camera looks at my own living figure |
| A gate post fills the picture when I zoom out | film with the camera at 40 studs | the list of things that turn to glass had a size limit | limit raised, the bigger the thing the clearer | test the nearest and the farthest zoom |
| Standing close, a big effect makes everything white | flash check on the phone film: 4 a second | the effect is born between boss and lens | nearer than some studs it turns to glass, less light | film every effect from far and from very close |
| A thrown anchor fills half of the picture | film, one frame in five | the list "may stand before me" was meant for something else and too broad | near the lens every big loose piece turns to glass | exceptions as narrow as possible |
| After the win I look out of the inside of the boss | film of the end, not only of the fight | he falls asleep where the camera stands | the camera keeps away from the sleeper | always film 5 s longer |
| Falling drops look like flat plates | one frame, zoomed | the picture follows the speed, from above it lies flat | picture always upright to the camera | look at particles from three heights |
| The effect at his chest is not to be seen | effect alone, then with him | it is inside the body | use the point where the water really lands | never place an effect at the middle of a body |

## Display
| Seen | Found by | Cause | Repair | Avoid |
|---|---|---|---|---|
| I cannot find my hearts | asking: where do I look in this second? | they sat in the bar of the boss | below, beside the water | own things near the own figure |
| Health numbers cannot be read | film on the phone view | a badge (DOWNPOUR) lay on top, the bar flashed at every hit | badge below, steady bar | every state of a window at the same time: all badges on |
| Damage numbers peek out behind the name of the attack | film in full size | both wanted the same place in the middle | the numbers ask the display for room and go beside it | list all things that may appear in the middle and let them all appear at once |
| The hint names something I do not see anywhere | reading every text as a stranger | a name from the code | words for what is on the screen | every word in a hint must be visible |
| A window or the fight buttons stay open | leave in the middle, lose, die | closing was only written for winning | one place that closes all, asks "am I still in the fight?" every frame | test every way out |
| The big word is gone, the small line under it still stands there | picture one second later | two texts with their own times | same time for both | things that belong together share one number |
| The game does not look like the picture that was approved | picture and film side by side | colours and places written from memory | numbers taken from the picture | lay the approved picture beside the first film |
| The new line in the shop is hidden by the umbrella | clicking EVERY item in the real game | model and stars lie over the text; the window test has no model | own layer above the model | the window test replaces no look at the real window |
| The longest line is cut off | width measured with the real font | size was chosen for a short line | size for the longest line | measure all lines, not one |
| A pale thing before a pale wall | the same round of clicks | one background for all things | darker glow behind pale things | look at the palest and the darkest item |
| A sign lies on the walking stick | phone view | place was chosen on the big screen | other side on phones | draw both thumbs into the picture |

## Code
| Seen | Found by | Cause | Repair | Avoid |
|---|---|---|---|---|
| I walk slowly for ever | speed after the fight | umbrella and boots both write the speed | one script owns the speed, others set a wish | one owner per thing |
| The water flies past the wolf | film with the new model | his marker for "aim here" stayed at the old place, the new model has another one | aim uses the drawn chest | new model: compare drawn place and aim place as numbers |
| On the phone the water picks another target than the one in the middle | reading the order of one frame | the aim was asked before my camera made the picture | first picture, then aim | what the player sees decides |
| A giant damage number although nobody hit | reading: what else changes his health? | a friend left, health is fitted to the number of players | when the maximum changes, count anew | every value has more than one reason to change |
| A window stays open although I am in another world | the random player | "too far away" was only asked while the boss still waited, and one jump skipped the zone | too far = always close | test with jumps (travel, death), not only with walking |
| A short stutter every two seconds in one fight | reading: loop in a loop over 177 pieces | everything compared with everything | groups by name, only when pieces changed | count: pieces times pieces |
| The boss becomes solid in front of me | reading: who else writes this number? | his blinking eyes set it back | write it every frame while needed | one owner, or write it every frame |
| Another move broke after a power was removed | the move test | it read a value of the power | own value | search all readers first |
| A test was red for days and nobody knew | running all tests, not only the new one | only the neighbouring test was run | base list of known notes, everything else is an error | all tests after every change |
| A test fails sometimes | the same test three times | it waited a fixed time | wait for the event with a limit | never a plain wait in a test |
| Studio has other code than the files | size and hash of every script compared | pasted by hand | one transfer, then compare all | compare before saving |
| The test account had other money | the number before and after | play was stopped before the account was put back | put back first, look at the number, then stop | fixed order, every time |
| 187 errors in one fight | error counter per fight | a new thing got a name that already existed in the model | own clear name | search a name before you use it |
| Rings are blocks | zoom on the effect | searching by name found a bone, not the mesh | search by name AND kind | after loading, check the kind |
| A new effect works with nine bosses of ten | all bosses played | the oldest one is built differently | reads both ways | always test the oldest thing |
| A cheater hovers over the boss and still hurts him | a client script that holds the figure 28 studs up and shoots | hits on him were judged as if on the ground, his own shots were not | shots stop counting after 2.5 s in the air, except while the boss himself lifts players | check both directions: what he takes AND what he gives |

## Test player
| Seen | Found by | Cause | Repair | Avoid |
|---|---|---|---|---|
| He runs to and fro through the boss | drawn way in the film | only the end of the way was judged | the whole way counts | judge ways, not points |
| He stands at the feet, camera looks broken | distance to the boss | aim was the middle of the arena, not the boss | aim is the drawn chest | keep the distance people keep |
| He falls out of the world beside an arena | the random player, one seed of three | my own test jump put him 40 studs outward, behind the invisible wall | walked and jumped from the entrance in seven directions: a player always stays inside, so only the test jump was changed | a find of the random player is repeated by real walking before the game is changed |
| He uses the best equipment and is too fast | speed against a normal player | test account owns everything | wears what a player has there | list: what does a player own at this point |
| Blocking never counts | attempts against catches: 9 to 0 | he let go when the sign vanished, the hit came a second later | holds until 1.3 s after the sign | count attempts and successes, zero is a warning |
| A real bug stayed hidden for weeks | reading the list of differences that are "normal" | "camera subject" stood on the ignore list, because it changes after every death | taken off the list, a rule asks for the right value instead | never ignore a line, ask what it must be |
| The camera freezes after every tool call | log with times: my code ends with Custom, 0.04 s later it is Scriptable | the Studio tool keeps the camera at the start of a call and puts it back at the end | long checks run inside the game (task.spawn), waiting is done on the server | before calling it a bug: does it also happen when no tool is running? |
| Tests of other things turn red after one number was changed | which test, at which second? | simulated time shifted and a random event fell into another test | number back; the test should set its own weather | tests set everything they depend on |
| A number hangs in the corner for the whole film | asked: who draws it? | my own stand-in for a friend used a second copy of the module, nobody cleaned up after it | none in the game; the film was cut | a find can come from your own test: prove it before you repair |
| The test says "worn", but he wears the old one | read the attribute after equipping | the test account does not own this umbrella | reported as not tested | check that the setup really took place |
| "That strange sound is still there when I join" (user, third time) | log every Sound that plays from the first second: name, id, volume, peak | the search went through code of the boss win; the loading screen, a toast, the world bell and a HUD sound each rang by themselves | nothing sounds behind the loading screen, no jingle for 8 s after it, a test guards it | a sound complaint is checked by a log of what really plays, in every situation (join, win, travel), never by searching for one id |
| Purple stripes over the icons | is it in the game or in my preview? | the preview program marked missing pictures and the sheet was shown anyway | stand-in drawings, the program says NOT READY TO SHOW | look at every picture before it goes out |
| A card or banner lies on the words of the tutorial | played as a brand-new account, a picture after every step; again while a special event runs | every popup only knew itself | popups wait while the guide speaks, cards wait for banners | list everything that can pop up and try each pair |
| A place opens its window by itself in the tutorial, later it does not | kept playing after the tutorial | the guide opened it, not the place | standing still on it always opens it, once until the player leaves | what the tutorial teaches must stay true |
| Using the right equipment pays less | reading which item the reward formula takes | reward used the item in the hand at the last hit | the best owned item counts | rewards never depend on what is worn at the end |
| Finished daily quests are gone at midnight | question: what happens when the clock turns while something waits? | the new day replaced the old list | the rest is paid when the day changes, once | every reset: first pay what is finished |
| A timed prize runs out while the player is away | same question for leaving | end time was a clock time | time away is added on return | count playing time |
| A red "!" never goes away | rich account after skipping items | any affordable item counted | only what helps, or what is new since the last look | a badge must have an end |
| The figure cannot get out of a canal | real space key: jumps out at once | my script set Humanoid.Jump, the control module overwrites it each frame | none in the game | test jumping with real keys |
| Old tests turn red after a new test | left out one new part at a time | simulated clock was set back later, sleeping loops slept on | jump the clock by whole event lengths | never let test time run backwards |
| First clicks do nothing | compared click place with the picture | picture pixels are not mouse units | measured the scale once | check one known button first |
| Lost exactly at the goal of a climbing game ("No result") | a player made of code jumped into the goal with speed | the "too far away" limit was 75, the goal is 74 away, a jump is higher | limit well above goal plus jump, a test that arrives with a jump | for every goal: goal + jump + far side must be inside the limit |
| The arrow trail points through houses for one target | asked for the path from every target to every other, in the world where it is loaded | the target was the middle of a solid box, no path ends there | aim some steps in front of it | test every pair of targets, never only one |
| Drops land beside a round basin | same rain in every world | field was treated as a square | as a circle | walk each field shape, not one |
| Windows on a small phone use 3/4 of the height | smallest phone in the simulator, list of all buttons with their size | the whole strip of Roblox's own buttons was left free | grow into it, bigger invisible touch areas | measure button sizes on the smallest phone |
| The tester stands still or gets stuck, the game is fine | same path with the game's own agent size | the control module overwrites Humanoid:Move each frame; my path used wider shoulders | move right after the controls (render step Input + 1), same agent size as the game | first suspect the tester, then the game |
| A window helper called from the test does nothing | read the state from the test | the test gets its own copy of a ModuleScript | press the real buttons | never trust module state read from outside |
| My own title hangs over the face of the boss in the first half second | picture at the very start of a fight, then the time of every change | only the server hid it, on its next round | the own screen hides it at once | look at the first second of everything, not only the middle |
| A touch area stays small although the code makes it bigger | read size of the button on the simulated phone | built before the screen size was known | set when the window opens | measure on the device, never trust the code |
| A menu button disappears again after buying and rejoining | reviewer read the unlock rule | the rule looked at coins, and coins go down | look at what was bought or won | unlock rules only from things that never get smaller |
| A text sends a new player to a button that is not there yet | searched all toasts and cards for window names | buttons became hidden, the texts did not know | show the text only when the button exists, or unlock it with the text | after hiding any button: list every text that names it |
| A new icon row lies on another part of the screen, only on phones | list of all overlapping HUD boxes, with ALL boosts, weather and the present at once | only one icon was tested | put the present beside the goal | test the fullest screen on every device, not the empty one |
| A value set in a test is gone after one second | read it on the client later | the server publishes the save again | use the real action (drink the potion) or the admin tool | never fake a server value from the server's attribute |
| Icons spread out over the middle of the left side instead of bottom left (phone) | the user saw it on a picture from the middle of the work | the row was placed over the stick with a wide fixed step; no test looks at places | stands on the Auto button, close together | skill `hud-lupe` after every HUD change, on six devices |
| Bought twice with a fast double tap on a slow phone | five quick taps on BUY with 330 ms delay | the server bought "the next one" on every message | the button sends the level it wants, the server refuses any other | every buy or upgrade message names what it wants |
| Hovering under the height of a jump, or leaving the arena, avoids every hit of a boss | played the cheater with the server test | the server believed the place the player told | time in the air is counted, stepping out costs more each time | for every hit ask: how does a cheater never get it, and does an honest player with 400 ms still pass? |
| Two rains at once make the sign wider than a quarter of the phone | two rains started in the admin | the names were joined in one line | one line for each rain | show every sign with its longest and its double content |
| A cheater taken off the boards still became champion of the week | read every place that uses the list of scores | only the board looked at the block list, the crowning did not | crowning takes the best one who is not blocked | after blocking somebody ask: which other rewards read the same numbers? |
| Pouring water away and filling again counted for the weekly board | played the cheater with two umbrellas | progress was counted on the way in, never taken back | what is thrown away is taken off again | for every counter: can it be filled, emptied and filled without the real work? |
| The reward for a beaten boss came only after his last scene (about 15 s) | asked "what if the connection breaks right now?" at every step of the fight | paying and closing the arena were one step | paid the moment his health is 0, the scene follows | for every reward: when exactly is it saved, and what can happen before? test `tools/smoke/beaten.py` |
| A heart lost for "moving" right after being frozen, though standing still | test with a figure that is frozen and set free | the old place was not kept up to date while frozen | the place is followed all the time | after every pause (freeze, stun, coming back) check the first tick |
| Jumping from ring to ring with a teleport in the flying game | played the cheater with the server test | only the time since the last ring counted, with much credit | way divided by the fastest honest speed, credit only while standing | a speed check needs the honest maximum in one place, used by game and server |
| At the goal of the climb, but no win | a bot that climbs with real jumps | the server wanted 0.6 s for a step, a good jumper needs 0.45 s: his flag did not count | 0.3 s, and the way between is checked instead | limits of a protection come from the fastest honest player, measured, not guessed |
| From flag to flag through the air: gold in 9 s | fresh reader as a cheater, then the server test | only the time between flags counted | nobody moves faster than his legs, else back to the last flag (not lost: a bad connection is no cheat) | for every goal: what is checked on the way? |
| A luck boost does nothing for fast players | reader worked out the filling time of every umbrella | 15 s pause between two chances, a load fills in 6 to 14 s | the long pause only for an umbrella far below the best one | two boosts together: does one take the effect of the other away? |
| Water thrown away counted for a title and the World Master | after closing one counter: which others count the same? | only the weekly board was corrected | all three | one counter closed: search all others |
