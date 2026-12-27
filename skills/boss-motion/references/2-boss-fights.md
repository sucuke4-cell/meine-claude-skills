# Boss animation: rules with numbers

Labels: **M** = measured or published, **P** = said by a professional, **G** = my own guess (start value, tune by eye).
"(abstract)" = I read only the abstract or a search extract, not the full text. H = boss height. Player = 5 studs.

## 1. Attack structure

- **M** Reaction time averages about 325 ms (skilled) to 350 ms (unskilled). A second possible answer adds about 50 %, three answers about double it. [WPI, over 150 people](https://web.cs.wpi.edu/~claypool/papers/reaction-time/paper.pdf)
- **G** With 6 to 7 attacks the player must first recognise which one it is, so about 0.7 s of clear warning is the floor, plus running time and network delay.
- **P** Best warning length is about 1 to 1.5 s. Above 2 s players count instead of react. Example: 60 frames for a swipe, 80 for a smash (1.0 and 1.33 s if 60 fps). [Combat designer](https://gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer)
- **P** Dark Souls 3 analysis: five phases (opening pose, signal, attack, end pose, return). Signal plus attack at least 340 ms, end pose at least 170 ms, bait pose at least 240 ms. Hitbox live only 2 to 4 frames. Return is normally the longest phase. [Analysis](https://www.gamedeveloper.com/game-platforms/anatomy-of-an-enemy-attack-in-dark-souls-3)
- **P** Two tells that each look clear can still blur together if they share motion or sound (both raise a claw). Compare them in pairs. [Same designer](https://gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer)
- **P** Bigger attack = longer wind-up; hold the strong pose after the swing. [Cooper, Game Anim](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games) Beasts: held anticipation, then a quick snap. [Creative Assembly animator](https://80.lv/articles/a-look-at-beast-animation)
- **P** The open moment must last at least one full player combo, plus the way to the boss. [Same designer](https://gamedeveloper.com/design/opinion-boss-design---tips-from-a-combat-designer)
- **M** Hit-stop: Monster Hunter heavy hit 13 frames (World) and 15 (Rise) at 60 fps, about 0.22 to 0.25 s, fan count. [GamePro](https://www.gamepro.de/artikel/monster-hunter-wilds-beta-waffen-hitstop,3422275.html) Smash Ultimate: damage × 0.65 + 6 frames, maximum 30. [SmashWiki](https://www.ssbwiki.com/Hitlag) Fighting games: roughly 9 light, 11 medium, 13 hard. [Sonic Hurricane](https://sonichurricane.com/?p=1043)
- **P** During hit-stop shake the victim, let the shake fade, let the attacker creep on slightly. [Sakurai summary](https://nintendowire.com/news/2022/12/12/this-week-in-sakurai-12-5-12-11-fine-tuning-hit-stop-and-cheating-the-system/)

**G** Start table (seconds):

| Phase | light | heavy | giant |
|---|---|---|---|
| Tell, first movement to damage | 0.7–0.9 | 1.0–1.3 | 1.3–1.8 |
| of this, held pose (still drifting) | 0.15–0.25 | 0.3–0.5 | 0.4–0.7 |
| Strike | 0.12–0.2 | 0.2–0.3 | 0.25–0.45 |
| Hit-stop on contact | 0.05–0.08 | 0.1–0.15 | 0.15–0.25 |
| End pose | 0.2–0.3 | 0.4–0.6 | 0.6–1.0 |
| Return (open) | 0.4–0.6 | 0.8–1.2 | 1.5–2.5 |

## 2. Weight and size

- **M** People judge size from step rhythm: slower steps look bigger, and size follows the inverse square of step frequency (pendulum law). [Jokisch & Troje 2003, demo page](https://www.biomotionlab.ca/size-and-speed-demo/)
- **P** Film does not go fully physical: for 240 ft robots 1/7 speed was "correct" but judged boring. [Cartoon Brew](https://cartoonbrew.com/feature-film/pacific-rim-uprising-toys-motion-capture-helped-bring-giant-robots-life-157425.html) The team slowed motion capture by at least 50 %, depending on camera: slower from human eye level with a wide lens, faster close up. [Animation supervisor J. Stewart](https://www.linkedin.com/pulse/big-heavy-animation-jeremy-stewart/) (read as [PDF copy](https://res.cloudinary.com/hrsvcp9vu/image/upload/v1641252319/production-TjoCZY/35240892f15b6625b626/BIG___HEAVY_ANIMATION___LinkedIn.pdf)) Weta also moved its titans slightly faster than their size suggests. [befores & afters](https://beforesandafters.com/2024/04/27/weta-fx-artists-on-the-punk-suko-gangster-skar-king-and-cat-like-shimo-they-crafted-for-godzilla-x-kong-the-new-empire/)
- **G** Playback speed for human recordings = (H/5)^-0.3. Physics would be (H/5)^-0.5. Suggested (physics): 17 studs 0.69 (0.54), 25 studs 0.62 (0.45), 40 studs 0.54 (0.35), 60 studs 0.47 (0.29).
- **P** Do not only slow the clip. Starts must be extra slow (inertia), stops long (momentum), direction changes laboured. When one part hits the ground, the rest keeps sinking slowly. Small plates and loose parts move faster; this speed contrast shows scale. [Stewart](https://www.linkedin.com/pulse/big-heavy-animation-jeremy-stewart/)
- **P** Big creatures may move fast, but need time to gain and lose speed. After a sudden stop the ripple through the body must be slow. [Weta, D. Clayton](https://www.vfxvoice.com/weta-digital-gives-weight-to-the-giant-monsters-of-rampage/)
- **M** Default Roblox gravity (196.2 studs/s²) is about 5.6 times the realistic 35. [Roblox units](https://create.roblox.com/docs/physics/units) (search extract) **G** A body drop of 10 studs takes 0.76 s at 35, only 0.32 s at 196. Body drops shorter than the second value look like a toy.
- **P** Foot contact: body shudder on impact, knee gives in, out, in again. [80.lv](https://80.lv/articles/a-look-at-beast-animation) Weight must be over one foot before the other lifts; slower cadence needs more side-to-side shift. [W. Gilbert](https://newsletters.animationmentor.com/newsletter/0308/feature_geek.html)
- **P** Beast footsteps: camera shake with low frequency and higher amplitude. [Dead Mage](https://gamedeveloper.com/programming/the-role-of-animations-in-hit-effects)
- **P** Slowness alone was not enough for the colossi: effects, scenery and camera angle had to show size too. [Team Ico interview](https://glitterberri.com/?p=3489)
- **G** Small-puppet signs: everything starts and stops together, all parts equally fast, instant full speed, dead stop, stiff knee, quick turns, sliding feet.

## 3. Behaviour between attacks

- **P** Melee games average one enemy attack every 2 to 3 s; waiting enemies move around, idle or taunt. [Study of melee games](https://gamedeveloper.com/design/enemy-design-and-enemy-ai-for-melee-combat-systems) **G** For one giant with long returns: one attack start every 4 to 6 s, 3 to 4 s in rage.
- **P** Next attack chosen by distance and by what was used before. [Boss design](https://gamedeveloper.com/design/the-impact-of-dark-souls-on-boss-design) Randomise pauses only between fixed limits. [I. Everin, AAA enemy designer](https://signalsandlight.substack.com/p/how-does-enemy-attack-timing-work)
- **P** Turning too fast kills weight, turning too slowly lets the player hide behind. [Guerrilla](https://gamedeveloper.com/design/making-i-horizon-zero-dawn-i-s-machines-feel-like-living-creatures) **G** 30 to 60°/s, always with steps; up to 45° per step pair; beyond 60° offset play a turn clip.
- **P** Rotation toward the target is updated only in chosen windows of an attack. [Everin](https://signalsandlight.substack.com/p/how-does-enemy-ranged-and-melee-combat) **G** Full tracking in the tell, fade to zero 0.25 to 0.35 s before damage, none during strike and return.
- **M** Eyes and head: head starts between 100 ms before and 100 ms after the eyes; above 30° a head-first turn is about 3 times more likely; human eyes reach 45 to 55°; a 24° shift uses at most 50°/s head speed, eyes saturate near 500°/s. [Gaze model](https://pages.cs.wisc.edu/~bilge/pubs/2012/ICMI12-W-Andrist.pdf)
- **P** Look-at is safe to about 60 to 70°; beyond that turn the body. [Vulkan guide](https://docs.vulkan.org/tutorial/latest/Advanced_glTF/Procedural_Animation_IK/07_conclusion.html) Example split over three joints, neck to head: 0.2 / 0.3 / 0.5; always smooth the target. [Same guide](https://docs.vulkan.org/tutorial/latest/Advanced_glTF/Procedural_Animation_IK/05_look_at.html)
- **G** For giants: order eyes, head, chest, hips, feet, each 0.1 to 0.25 s later; head at most 25 to 40°/s; add a 3 to 5° dead zone and look away for 1 to 2 s now and then.
- **P** The colossi stared into the distance and craned toward the player only at a chosen moment; that made them alive. [Ueda](https://glitterberri.com/?p=3489)
- **P** A single idle loop is noticed after about 90 s; use 2 to 4 variations. [MocapOnline](https://mocaponline.com/blogs/mocap-news/idle-animation-loop) **G** Our fights last 80 to 120 s, so one loop is not enough. Breath 5 to 8 s calm, 2 to 3 s tired, on its own clock.
- **P** Small hits: additive shake on top of the running clip. Real hit reaction: starts very fast, ends slowly, and matches the hit direction. [Dead Mage](https://gamedeveloper.com/programming/the-role-of-animations-in-hit-effects) **G** Flinch 3 to 8° on chest and head, 0.2 to 0.4 s, at most one per 0.5 s; full stagger only at planned thresholds, 2.5 to 5 s.
- **P** Before the end, show the boss clearly beaten (one knee, out of breath), then a spectacular death. [Boss structure](https://www.gamedeveloper.com/design/boss-battle-design-and-structure)

## 4. Transitions

- **P** Normal blend time 0.2 s [Holden](https://theorangeduck.com/page/dead-blending) (known faults: knee pops, floaty motion, foot slide); idle variations 0.15 to 0.25 s [MocapOnline](https://mocaponline.com/blogs/mocap-news/idle-animation-loop).
- **M** One fixed blend time is wrong: best lengths ran from 5 to 35 frames (0.17 to 1.17 s), and 96 % preferred the fitted length over a fixed 0.33 s for walking, idling and turning. Viewers notice about 0.27 s difference. [Wang & Bodenheimer](https://eecs.vuse.vanderbilt.edu/People/bobbyb/pubs/sca2004wb.pdf)
- **G** Giants: 0.3 to 0.5 s between calm clips, 0.2 to 0.3 s into a tell, 0 to 0.08 s into a hit reaction.
- **M** Matching only the pose leaves a visible speed jump. Inertialization stores pose difference and velocity, fades them with a fifth-degree curve and limits overshoot. [Gears of War 4](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Bollo_High-Performance-Animation-in-Gears-of-War-4.pdf)
- **M** Enter walk loops at the matching foot phase: left foot minus right foot, measured along the walking direction. [Same paper](https://history.siggraph.org/wp-content/uploads/2022/09/2017-Talks-Bollo_High-Performance-Animation-in-Gears-of-War-4.pdf)

## 5. The 12 principles, short

Sources: **P** [Cooper](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games), [Totten](https://www.gamedeveloper.com/game-platforms/12-principles-for-game-animation). Numbers are **G**.

- Squash: do it with poses (knees, spine), bone length change at most 20 % (**P** [source](https://gamedeveloper.com/art/more-than-movements-solving-animation-problems)).
- Overlap: hips, chest, upper arm, forearm, hand. Human 1 to 3 frames each at 30 fps, giants 2 to 5 (0.07 to 0.17 s).
- Ease: tell slow in and slow out; strike accelerates to contact; end pose long ease out.
- Arcs: curved, broken only at contact.
- Timing: a strike needs at least 3 visible frames.
- Moving hold: drift 2 to 5 % in the last direction. Four sources of life: momentum, breath, eye darts, head support (**P** [AnimSchool](https://blog.animschool.edu/tag/moving-holds/)).
- Staging: silhouette readable from the real player camera.
- Exaggeration equal across all nine bosses.
- Asymmetry, no twinning.

## 6. Review passes

No official studio checklist found. Combined from [five-stage pipeline](https://gamedeveloper.com/art/more-than-movements-solving-animation-problems), [Lango topics](https://www.scribd.com/document/370809455/Animation-Checklist) and sections above.

1. **Pose:** silhouette, balance, emotion in a still picture.
2. **Timing:** tell length, contrast, pauses.
3. **Weight:** hips path, foot load, settle.
4. **Arcs:** hips, head, hands.
5. **Contact:** no slide, no sinking, effect on the same frame.
6. **Overlap and offsets.**
7. **Transitions,** in the game, from every state.
8. **Life:** eyes, breath, variation.
9. **Polish,** at real camera distance. Repeat the loop until no new fault appears.

## Checks we can run on our bosses

Thresholds are **G** unless marked. Calibrate on our best clip first.

1. **Tell length:** first hand or head movement over 5 % H until damage: 0.7 to 2.0 s.
2. **Tell difference:** joint positions of every attack pair, 0.7 s before damage: average distance at least 8 % H. Also black silhouettes on one contact sheet.
3. **Contrast:** peak hand speed in the strike at least 5 times its average in the tell.
4. **Contact sync:** hand stops, sound, shake, damage within 0.05 s.
5. **Part order:** time of peak speed hips, chest, arm, hand; steps of 0.05 to 0.17 s. All in one frame = puppet.
6. **Settle:** hips still move 0.2 to 0.6 s after contact; no main bone from full speed to zero in one frame except the striking hand.
7. **Foot slide:** viewers notice slides under 21 mm on human characters (**M**, [abstract](https://unpaywall.org/10.2312%2FSCA%2FSCA11%2F287-294)), about 1.2 % of body height. Limit per contact 1 % H: 0.17 studs at 17, 0.6 at 60. Sinking at most 0.5 % H.
8. **Balance:** body centre over the feet; outside for at most 0.5 s.
9. **Body drop:** duration at least √(2 × height / 196); better close to √(2 × height / 60).
10. **Turning:** body yaw over 10° while both feet stay planted = fault. Rate below 60°/s.
11. **Look-at:** calm and in tells, head within 25° of the player; neck offset at most 60°.
12. **Tracking lock:** no yaw change in the last 0.25 s before damage.
13. **Pops:** bone turns over 15° in one 60 fps frame outside strikes, or speed jumps 3 times at a clip change.
14. **Dead freeze:** all bones nearly still over 0.3 s = fault.
15. **Loops:** same clip never three times in a row; attack gaps vary by at least 20 %.
16. **Twinning:** left and right arm curves over 0.95 alike for most of a clip.
17. **Size rhythm:** step time against the speed table in section 2; bigger boss = slower step.
