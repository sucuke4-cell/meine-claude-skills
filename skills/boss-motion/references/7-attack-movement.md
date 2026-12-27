# How an attack moves, and how to measure it

M = measured/published, P = said by a professional, G = own guess, (x) = seen only in a search extract. **O = measured by me on our own recorded fights** (8 bosses, 49 attacks, working copy of 27 Dec, 19:40-19:51, 30 pictures a second). [n] = link at the end. H = height of the boss. "30: 6" = 6 pictures at 30 fps. Not repeated here: tell table, hit-stop per weight, turning order, spring formulas, size rule (see `2-boss-fights.md`, `3-human-bodies.md`, `6-procedural-life.md`).

## 1. The attack as a curve

### Six parts
| Part | What the body does | Length (big boss) | Curve |
|---|---|---|---|
| 1 Gather | hips go first and AWAY from the target, then chest, arm, hand; eyes stay on the player | 0.7-1.3 s G | ease out: fast start, slow end, `1-(1-u)^3` |
| 2 Moving hold | everything creeps 2-5 % further back, chest fills with air | 0.15-0.7 s (weight) | `u^2`, never a flat line |
| 3 Strike | hips stop, chest passes, arm passes, hand comes last | 0.20-0.45 s | `u^2` to `u^3`, see below |
| 4 Contact | hand/weapon stops in ONE picture on ground; the body does not | 1 picture + hit-stop | step |
| 5 Follow and settle | chest and hips sink 2-4 % H further, bounce back once, 30-60° past the middle for a swing P [1] | 0.3-0.9 s G | damped spring, 1 overshoot |
| 6 Way back | feet first find their place, then hips up, chest, arm; head looks for the player before the arms are home | 0.8-1.5 s heavy P [1] | ease in-out, parts 0.05-0.15 s apart |

**Gather : strike is about 3 : 1.** Golf pros need 0.73 s back and 0.26 s down (2.8 : 1); weak players fail because the strike is too SLOW (0.38-0.43 s), not the gather M [2].
**Order in the strike** (share of the strike length T before contact): tennis hips -0.23 T, chest -0.18 T M [3]; ball pitch hips about -0.65 T, chest -0.5 T M(x) [4]. For us (G, between both): **hips -0.5 T, chest -0.3 T, upper arm -0.2 T, elbow -0.1 T, hand/weapon 0.** T = 0.3 s: 0.15 / 0.09 / 0.06 / 0.03 / 0 s. Each part also gets faster than the one before it: baseball hips 714°/s, shoulders 937°/s M [5].

### Two kinds of strike: do not mix them
- **Weapon, tail, falling arms: fastest AT contact.** A hammer is still gaining speed when it lands M [6]. In golf the hands already brake from half to two thirds of the way down while the club head gets faster M [2]. So: wrist and elbow slow down early, the tip whips through.
- **Bare fist, claw push: fastest just BEFORE contact.** A good straight punch lands with 78 % of its top speed (7.16 -> 5.56 m/s) M [7].

Ready formulas (u = 0..1 over the strike, s = share of the way):
- weapon / slam: `s = u^n`. End speed = n x mean speed. n = 2 heavy, 3 normal, 4 whip tip.
- fist: `s = 1.2245*u^3 - 0.2245*u^9` (top speed at u = 0.88, 78 % at contact; my own maths, checked).

**How far it jumps in the last picture** (maths; share of the way):
| T | pictures 30 / 60 fps | n=2 | n=3 | n=4 |
|---|---|---|---|---|
| 0.10 s | 3 / 6 | 56 / 31 % | 70 / 42 % | 80 / 52 % |
| 0.20 s | 6 / 12 | 31 / 16 % | 42 / 23 % | 52 / 29 % |
| 0.30 s | 9 / 18 | 21 / 11 % | 30 / 16 % | 38 / 20 % |
| 0.45 s | 14 / 27 | 14 / 7 % | 20 / 11 % | 26 / 14 % |

Over about 40 % in one picture the eye sees a jump, not a blow (G). So: phones at 30 fps need T >= 0.2 s with n = 3, or n = 2, or a trail/smear that fills the gap.

### Table per attack type
Times are for a boss of 17-25 studs. Human numbers are M, the boss times are G (human x 1.5-2.2, then fitted to the frame data of heavy fighters: active 2-3 pictures, way back 0.55-0.8 s at 60 fps, M [8]).

| Attack | Real numbers | Gather + hold | Strike (30/60) | Curve and look |
|---|---|---|---|---|
| Hammer, two hands | giant hammer in a fighter: start 40, active 2-5, end 33 pictures at 60 M [8] | 1.0-1.3 + 0.3-0.5 | 0.25-0.35 (8-10/15-21) | u^3; knees bend while it falls, hips sink 0.08 H; hammer stays down 0.3-0.5 s, lifted with the legs |
| Axe, side cut | - | 0.9-1.2 + 0.25 | 0.25 (8/15) | u^3 on an arc; rear foot -> front foot; blade goes 30-60° past |
| Throw | front foot down to release 0.145 s M(x) [4]; step 83 % of body height M [9] | 0.8-1.1 + 0.15 | 0.25-0.3 (8-9/15-18) | step lands FIRST, then hips, chest, arm; let go at 95-100 % |
| Fist | whole delivery 0.36 ± 0.18 s M(x) | 0.6-0.9 + 0.15 | 0.2 (6/12) | fist formula; other fist pulls back to the hip; back in 0.4 s |
| Claw | - | 0.6-0.8 + 0.15 | 0.15-0.2 (5-6/9-12) | arc from high outside to low inside; wrist leads, claws trail 1-2 pictures |
| Bite / snap | snake strike 0.02-0.2 s (known note) | 0.5-0.8 + 0.2 | 0.12-0.18 (4-5/7-11) | jaw is widest at 60-80 % of the way M(x) [10], closes in the last 2 pictures; head shakes after |
| Tail whip | long tail tips about 30 m/s in a model M [11] | 0.8-1.1 + 0.2 | 0.3 (9/18) | wave: every tail bone 0.03-0.05 s after the last; n rises 2 -> 4 to the tip; hips turn first |
| Slam from above | as hammer | 1.0-1.4 + 0.4 | 0.25-0.4 (8-12/15-24) | arms follow a falling chest; hands stop, elbows bend out, chest falls 2-3 pictures more |
| Sweep (long) | - | 0.9-1.2 + 0.3 | 0.5-0.9 (15-27/30-54) | even speed in the middle (player must read it), ease in 20 %, out 25 %; body turns with it |
| Charge | brake way 40-48 % of the run-up M [12] | 0.7-1.0 (scrape, lean) | run 0.8-1.5 | first 2 steps slow; stop = 2-3 braking steps + slide; see part 2 |
| Jump and landing | known note | crouch 0.4-0.7 | air = 2*v/g | feet first, then knees, hips, chest, arms: 0.04-0.06 s apart |
| Grab | hand widest at 60-70 % of the way, fastest at 31-50 % M(x) [10]; active 3 pictures, miss end 28-30 at 60 M [8] | 0.8-1.0 | 0.35 (10/21) | early top speed, slows down, then the fingers close in 2-3 pictures; a miss = closes on air, looks at the empty hand |
| Spit / roar | cough = breathe in, short lock, burst, top flow very early M(x) [13] | 0.7-1.0 breath + 0.15 lock | burst in 2-3 pictures | chest swells, neck back; head shoots forward 1-2 pictures BEFORE the thing leaves; belly in |
| Beam | - | 0.9-1.3 | on in 1-2 pictures | body is pushed back 0.02-0.05 H and leans in against it; end: slack for 0.4 s |
| Summon | - | 0.8-1.2 | 0.3-0.4 | hands go up slowly, STOP, short down beat = the moment it appears |

**The thing must leave the hand on time.** People notice a release picture that is wrong by 20 ms, not by 10 ms; overarm they see "too early" more, underarm "too late" M [14]. So: start the flying part at the hand bone's own place in that picture, not at a fixed point.

## 2. Weight and feet
1. **Step into the hit.** The front foot stands BEFORE the hand is fastest. In a good cross punch it carries 61 % of the weight at contact M [15]; in batting it pushes 123 % of body weight M [5]. The stiff front leg is the wall over which the body turns.
2. **Hips path (standing blow), G:** back 0.05-0.10 H and down 0.03-0.05 H in the gather; forward 0.15-0.25 H and down 0.06-0.10 H in the strike; stop 2-4 pictures before contact; then back over the middle.
3. **Other arm** goes the opposite way at the same time and starts 1-2 pictures earlier; it stops when the chest stops. An arm that hangs still makes the blow look like a crane.
4. **Middle of the body:** standing still = above the feet; in the strike it may leave them if a foot is already on its way M(x) [16].
5. **A charge cannot stop at once.** People need 2.4 m after a 5 m run and 7.9 m after 20 m; the hardest push is in the first 0.05 s of a step, up to 2.7 x a normal step M [12]. First braking step: hips and knees bend most. Steps 2 and 3: body lower, foot far in front, shin leaning back M [17]. Boss (G): brake 0.5-0.9 s, 2-3 deep prints, chest leans BACK 10-20°, then nods forward once.
6. **A miss looks different.** On ground: same stop, dust, he pulls the weapon out (0.3-0.5 s). In air: nothing stops him, so the chest turns 20-40° further, a catching step follows, 0.3-0.5 s longer way back (G; a missed heavy blow leaves 1-2 s open P [1]).
7. **A hit body part gives way:** hit-stop for boss + weapon only, with a tiny drift, never a full freeze P(x) [18].
8. **Movement and turning only in marked windows** (step in the gather, not in the strike), otherwise the feet slide P [19].

## 3. Does the damage come when and where the hand comes?
**What the eye accepts:** effect 0-70 ms after contact looks like cause (x); from 100 ms it gets weaker, at 200 ms it is two things M [20]. Late is better than early. Rule for us: **picture of contact = first "hot" picture, -1 to +2 pictures at 30 fps.**

**How studios do it**
- Points along the weapon; each picture test a ball/capsule from the OLD to the NEW place. Example: 9 points on a great sword; if a point moves more than its own width in one picture, in-between poses are needed. A turned box swept straight leaves gaps in the fan P [21].
- Only on during the strike; every player can be hit once per swing P [21]. Active time in games: 2-4 pictures at 60 M [8]; the volume is often bigger than the weapon P (known note).
- Damage should run with the animation, not with the button: an early sword game started it on click and visible hits missed P(x) [22].
- Tests: draw the volume in the game, play at 1/4 speed, watch from above.

**For us** (server decides with floor zones, the picture comes from the start time; keep it):
1. The hand must land INSIDE the zone, in the middle for a disc, along its line for a strip. Zone from above = shadow of the weapon path + 0.5-1 stud (G).
2. While a zone is hot, something must be seen there (hand, wave, fire, ring). Our discs are hot for 0.15-0.25 s O: keep dust and glow bright exactly that long, then drop them in 2 pictures.
3. A ring or wave starts under the hand in the contact picture, not before.
4. **Network:** 50-150 ms delay is normal. One big studio hides the first 100 ms of every attack so all players see the same length; a 0.4 s attack then leaves only 0.2 s, and hardly anybody reacts faster P [23]. We judge at the moment the player saw (0.3 s + ping): right idea, leave it. Warning time never below 0.7-0.8 s for a fast blow without an earlier body sign (G from [23] + dodge time).
5. **Turning towards the player:** full until 60 % of the gather, fade out, locked 0.25-0.35 s before damage (known note). One maker saw his boss turn in mid-swing and hit side-dodgers; switching "follow" off fixed it P(x) [24]. Eyes and head may follow 0.1 s longer than the hips (G); that also shows that he is now committed.

**Our warning times O:** 145 zones, middle 1.12 s, 10 % are under 0.72 s. Most short ones are things that travel (rings, bubbles, waves, 0.3-0.8 s) and have their way as extra time. A disc with only 0.50 s warning is too short: it needs a body sign 0.3 s before the circle, or 0.7 to 0.8 s.

## 4. The feeling of the hit
Order in time (t = 0 is contact; G unless marked):
| When | What |
|---|---|
| -0.25...-0.05 s | whoosh rises with the speed curve; air streak on the weapon |
| 0 (same picture) | hot zone, flash 1-2 pictures, sound impact (click + body + short sub all on the same instant P [25]), shake starts, hand stops |
| 0...+0.03 | crack picture at full size, ring starts, stones fly |
| +0.03...+0.10 | hit-stop ends, chest and hips sink on, dust opens (fast first, 70 % of its size in 0.15 s) |
| +0.1...+0.5 | small second stones, cloth, jaw, belly wobble; tail of the sound |
| +0.5...+2 | dust thins out, crack fades slowly |

- **Hit-stop** is one of three things that separate good from bad fight games (with sound and camera). Light 7, heavy about 10 pictures at 60; without it people cannot tell light from heavy or hit from miss M [26]. In a test 0.37-0.39 s was the mean of "pleasant", from 0.54 s it was unpleasant, and changing lengths beat one fixed length M [27]. Ours 0.05-0.25 s stays right for a fight with many players; long stops give others a free moment P [18]. Shake of the body during the stop: sideways on the ground, up-down in the air, big at first and zero at the end P [18].
- **Catch up:** after the stop play 1.3-1.6 x faster until the clock is right again (0.12 s stop = 0.2-0.4 s, G). The server time never changes.
- **Camera shake:** `shake = trauma^2`, offset = noise x shake, trauma falls evenly P [28]. A known ready Roblox set: small bump strength 2.5, in 0.1 s, out 0.75 s; explosion strength 5, in 0, out 1.5 s M [29]. For us: near the hit 0.4-0.8 studs and <= 1°, fade out with distance to 0 at 60-80 studs, 0.3-0.5 s long, first push in the direction of the blow (slam = down, side cut = sideways; this tells more than random shake M [26]). Max one big shake every 1.5 s; small ones do not add above trauma 0.8 (G).
- **Comfort:** slow swaying of the picture at 0.2-0.4 Hz makes people sick most M [30], so no slow camera waves. Read `GuiService.ReducedMotionEnabled` M [31]: then shake 0-20 %, no zoom, no blur. Never more than 3 flashes a second over 20 % of the screen, no full red flashes M [32].
- **Too much is as bad as nothing** (3,018 players: none and extreme were both worse than medium and high) M [33]. Phone: one flash, one ring, 6-12 stones, 1-2 dust clouds per hit; no second full-screen effect at the same time (G).
- **Sound against picture:** people notice sound 45 ms early or 125 ms late; 90/185 ms is the limit M(x) [34]. Old Bluetooth phone tests gave 150-300 ms and more M(x) [35]: the hit must also be clear without sound. several versions of each impact against tiredness P [36] (3-5, G); whoosh pitch follows the weapon speed P [36].
- **Rumble:** Roblox has `HapticEffect` with types such as GameplayCollision (strong, dies quickly) and own curves in ms M [37]. Slam = Collision once; never during the tell; off with the player's setting (G).

## 5. Attack strings
1. **Last pose = first pose.** The follow-through of hit 1 is the gather of hit 2 (right arm low on the left -> backhand). Do not go back to the idle in between. Blend 0.1-0.15 s, hips never stop (G).
2. **Hits in a string are smaller:** real punches in a series are slower than single ones (7.5-8 against 9.3 m/s) M [38]. Make hits 1 and 2 smaller, the last one big with its own full gather.
3. **Rhythm:** easy string = even beat (1-2-3). Hard string = heavy first, then two quick; only later in the fight and after the player knows the easy one P [39]. Gap between damage times: >= 0.45 s for a small dodge, >= 0.7 s when the players must change direction (G).
4. **Delay without being unfair:** change only the HOLD (not the strike), by +0.25 to +0.5 s, only in a pose that differs from the quick version (arm higher, other foot in front, other sound). The strike after it is always the same length. Never random without limits: random time needs a very clear hold pose P [40]. Players complain about many delays and strings with no sign of whether they go on P(x) [41]; very long strings with tiny openings were criticised P [42].
5. **Feint:** after a fake on one side a real blow on the SAME side about 0.6 s later is answered clearly slower, even by trained boxers M [43]. So: real blow on the other side, or >= 1.0 s later. A feint shows no zone and stops the hips (hips tell the truth, hands lie).
6. **End sign:** the last hit of a string ends in a tired pose that comes nowhere else (weapon stuck, head low, breath out) and gives the opening. A string that goes on ends with a tense pose, eyes up.
7. **Announce in the idle:** 0.5-1 s before the gather a small own gesture (looks at the anchor, licks the lips, taps the watch). One gesture = one attack.
8. **How often open:** small attack 0.6-0.9 s, big attack or string 1.5-2.5 s, about 20-35 % of the fight time (G; the clean source numbers in `2-boss-fights.md` fit).

## 6. Metrics, ready to program
Common: `P[bone](t)` = place, `R[bone](t)` = turn, 30 fps; `rel` = place in the hips frame / H; `v` = length of the difference per second; `w(bone)` = turn speed in °/s; `t0` = `from` of the zone. "Part" = the part that really hits (hand, tip, jaw, tail, foot): **write it down per attack.** My trial took the fastest arm; that is wrong for tongue, tail, bubbles and waves. Ranges are G, set with our own values (O: 10 / 50 / 90 % of our attacks) and the sources above. No single number predicts what people like (each alone 0.14-0.44, together about 0.9 M [44]): use all of them + the film.

| # | Metric | Formula | Good | Bad | Ours O |
|---|---|---|---|---|---|
| 1 | Hit time | `tc` = first picture after top speed with v < 0.2*vmax (ground) or picture of vmax (swing through); `dt = tc - t0` | -0.03...+0.07 s | under -0.10 or over +0.10 s | 12 of 49 within ±0.2 s (rough, see "Part") |
| 2 | Hit place | `min over zone squares |part.xz(t0) - square| / H` | <= 0.08 | > 0.20 | many 0.02-0.3 |
| 3 | Order | `tau(b) = argmax w(b) - tc` for hips, chest, arm, elbow, hand; `spread = max - min` of chest..hand | rising order, spread 0.08-0.25 s | spread <= 0.034 (all in one picture) or reversed | 11 of 49 all in one picture |
| 4 | Speed at contact | `v(part, tc-1 picture) / vmax` | weapon >= 0.9; fist 0.7-0.9 | < 0.5 (floats in) | - |
| 5 | Pictures of the blow | number of pictures with v > 0.5*vmax around the top, 30 fps | 3-7 (sweep 10-25) | <= 1 (jump) or >= 10 (floats) | 2 / 5 / 9 |
| 6 | Gather : strike | `(t start strike - t start gather) / (tc - t start strike)`; start strike = v > 0.1*vmax for good | 2.5-5 | < 1.5 | - |
| 7 | Living hold | mean v of the part in the calmest 0.2 s before the strike / vmax | 0.01-0.06 | < 0.003 (dead) or > 0.2 (no hold) | 0.08 / 0.20 / 0.77 H/s |
| 8 | Smoothness | chest, fixed window 1.0 s ending 0.2 s before t0: `LDLJ = -ln( T^3/vmax^2 * sum(|jerk|^2)*dt )` | > -8 | < -10 | -9.4 / -8.4 / -7.2 |
| 9 | Jump of one picture | `d(i) = |rel(i)-rel(i-1)|`; jump if d > 0.06 and both neighbours < 0.35*d | none | any d > 0.10 | 15 found |
| 10 | Foot slide | foot planted = height < lowest 5 % + 0.012 H in 2 pictures; share of these with v.xz > 0.06 H/s | <= 5 % | > 20 % | 3 / 9 / 21 % |
| 11 | Balance | `c = sum(m*P)`; masses hips .25 chest .25 spine .1 head .08 thighs .06, knees, arms .03, elbows .02, hands, feet .01; distance of c.xz to the line between the feet / H, both feet down | <= 0.12 | > 0.20 for > 0.2 s outside the strike | 0.07 / 0.13 / 0.18 |
| 12 | Own tell | mean over 8 joints (chest, head, arms, elbows, hands; add jaw, tail, weapon) of `|relA - relB|` at t0 - 0.7 s, every pair of attacks of one boss | >= 0.15 | < 0.07 | 0.06 / 0.18 / 0.55 |
| 13 | Outline | mask from the player's camera at t0 - 0.7 s; `IoU = same / all pixels` of two attacks | <= 0.65 | >= 0.85 | not tested |
| 14 | Lock | turn of the hips around the up axis from t0 - 0.25 to t0 | <= 3° (planned spins excepted) | > 10° | many < 5° |
| 15 | Settle | time from contact until chest v < 0.04 H/s for 3 pictures | 0.3-0.9 s | < 0.07 (freezes) or > 1.5 | 0.27 / 1.07 / 3.37 |
| 16 | Arc | way of the part in the strike / straight distance | 1.1-1.6 | < 1.03 (robot) for a swing | - |
| 17 | Sound and shake | `ts - tc` | 0...+0.05 s | < -0.045 or > +0.125 s | - |
| 18 | Braking | `d stop / d run-up`, and pictures from top speed to 10 % | 0.3-0.5; 15-27 | stop in < 6 pictures | - |
| 19 | Let go | `|thing(first picture) - hand| / H` and time against the hand's top speed | < 0.03; ±0.017 s | > 0.08; > 0.033 s | - |

**Check of the smoothness formula** (own test, 1.2 s way, 30 fps): one perfect move -5.1, two moves in a row -7.8, a stop in the middle -8.3, a small jump of 8 % -8.8, trembling of 0.4 % -8.2. The published value for one perfect move is -5.2 M [45]. It depends on window length and picture rate: always compare 1.0 s windows at 30 fps. SPARC (second formula there) gives -1.4 for a perfect move, -2.3 for two, -2.7 for three; it does not see small trembling, so take LDLJ for trembling and SPARC for "stop and go".
Other foot rule from a published test: contact height under 0.05 m, slide faster than 0.2 m/s M [46].

**How to use it:** (1) list part, zone and `t0` per attack; (2) run 9, 10, 1, 2 first (real faults), then 3, 5, 7, 15 (life), then 12, 13 over all pairs; (3) every red number: look at the film at that second before changing anything.

## Ten most important findings
1. The hand must arrive when the zone gets hot: -1 to +2 pictures. From 0.1 s apart the eye sees two things.
2. Gather : strike about 3 : 1. A weak blow comes from a slow strike, not from a short gather.
3. Hips, chest, arm, elbow, hand: top speeds one after the other (0.5 / 0.3 / 0.2 / 0.1 / 0 of the strike). About one in five of ours has them all in one picture.
4. Weapons are fastest at contact, bare fists a little before (78 % left at contact).
5. At 30 fps a strike under 0.2 s is only a jump; give it 6 pictures or a trail.
6. Front foot down before the blow; hips stop first; hands stop on the ground but the chest falls on for 2-4 pictures.
7. A charge needs 2-3 braking steps and 40-48 % of the run-up in people; a giant may not stop in one picture.
8. Lock the turning 0.25-0.35 s before damage; delay only the hold; strike length always the same.
9. Hit-stop, sound and a shake in the direction of the blow in the SAME picture make the weight; medium beats extreme.
10. Seven attacks need seven different bodies 0.7 s before damage: distance >= 0.15 H. Measure every pair.

### Not sure
- No study found for heavy axe or sledgehammer swings, and none for braking of big animals: these rows are G.
- No published order in ms for flash, ring and dust, or for whoosh before impact: the time table in part 4 is G.
- No published number for "how different must two tells look"; 0.15 H and the outline limits are mine.
- How far timing errors of a hit reaction lower belief is proven (Hoyet 2012), but I could not open the numbers.
- Cough phases, grab opening, sound limits and Bluetooth delays come from search extracts.
- Bare PMC numbers = pmc.ncbi.nlm.nih.gov/articles/<number>. My trial used the fastest arm as "part" and a working copy that was still changing; metrics 4, 6, 13, 16-19 have not been run yet.

## Links (opened unless marked x)
1 mocaponline.com/blogs/mocap-news/sword-melee-animation-guide · 2 arxiv.org/pdf/1001.1137 · 3 jssm.org/jssm-09-643.xml-Fulltext · 4 x PMC3445080, PMC9950989 · 5 doi.org/10.2519/jospt.1995.22.5.193 (abstract) · 6 frontiersin.org/articles/10.3389/fncom.2017.00045/full · 7 pmc.ncbi.nlm.nih.gov/articles/PMC9798280 · 8 ultimateframedata.com/ganondorf, /king_dedede, /king_k_rool · 9 ojs.ub.uni-konstanz.de/cpa/article/view/4377/4069 · 10 x PMC2077906, PMC6013217, PMC4686280 · 11 doi.org/10.1038/s41598-022-21633-2 (abstract) · 12 PMC9474351 · 13 x PMC4598583 · 14 arxiv.org/html/2208.02166 · 15 PMC7739747 · 16 x arxiv.org/pdf/2502.04483 · 17 PMC13408429 · 18 sourcegaming.info/2015/11/11/thoughts-on-hitstop-sakurais-famitsu-column-vol-490-1/ · 19 signalsandlight.substack.com/p/how-does-enemy-ranged-and-melee-combat · 20 PMC3708160; x peerj.com/articles/17449 · 21 discussions.unity.com/t/thoughts-on-implementing-precise-framerate-safe-melee-weapon-collisions/658962 · 22 x moddb.com/news/developer-blog-1-hit-detection · 23 ubisoft.com/en-us/game/for-honor/news-updates/9OPowoU28h2YRO8zSvw5z/testing-grounds-how-attacks-are-changing · 24 x zaklev.itch.io/slimegeon/devlog/516760/the-second-boss · 25 violetrecording.com/how-to-design-weapon-sounds · 26 arxiv.org/pdf/2208.06155 · 27 scitepress.org/publishedPapers/2024/124614 · 28 docs.rs/bevy/0.17.3 (2d_screen_shake) · 29 github.com/Sleitnick/RbxCameraShaker · 30 doi.org/10.1177/0018720812469046 (abstract) · 31 create.roblox.com/docs/reference/engine/classes/GuiService · 32 learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/118 (117 = shake) · 33 x-mol.com/paper/1307980428882448384 (abstract) · 34 x ITU-R BT.1359 · 35 x soundguys.com/android-bluetooth-latency-22732 · 36 = 25 · 37 create.roblox.com/docs/reference/engine/classes/HapticEffect · 38 doi.org/10.1080/14763141.2010.547590 (abstract) · 39 gamedeveloper.com/design/enemy-design-in-death-of-a-wish · 40 signalsandlight.substack.com/p/how-does-enemy-attack-timing-work · 41 x automaton-media.com/en/news/20220316-10577 · 42 kotaku.com/elden-ring-shadow-of-erdtree-dlc-boss-difficulty-combos-1851560177 · 43 doi.org/10.1016/j.humov.2023.103092 (abstract) · 44 arxiv.org/html/2505.23301v1 · 45 monalysa.readthedocs.io/en/latest/smoothness.html · 46 research.nvidia.com/labs/sil/projects/kimodo/docs/benchmark/metrics.html
