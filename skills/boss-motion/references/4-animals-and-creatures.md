# 4 Animals and invented creatures: numbers for the boss audit

**[M]** measured, page or paper read. **[A]** measured, seen only in an abstract or search summary. **[P]** advice from practitioners. **[E]** my calculation or estimate.

## 0. Master rule: size sets time

`k = sqrt(boss size / real animal size)`. Multiply the animal's times by k, divide its frequencies by k [E, from equal Froude number].

| Height | k | Leg | Step (foot to foot) | Leg pendulum, half swing | Easy walk | Breath by mass / by k | Blink | Fall from own height |
|---|---|---|---|---|---|---|---|---|
| 1.8 m | 1.00 | 0.95 m | 0.54 s | 0.80 s | 1.5 m/s | 3.4 / 3.5 s | 0.30 s | 0.61 s |
| 6 m | 1.83 | 3.2 m | 0.99 s | 1.46 s | 2.8 m/s | 8.8 / 6.3 s | 0.55 s | 1.11 s |
| 12 m | 2.58 | 6.4 m | 1.39 s | 2.07 s | 4.0 m/s | 15 / 8.9 s | 0.77 s | 1.56 s |
| 20 m | 3.33 | 10.6 m | 1.80 s | 2.67 s | 5.1 m/s | 22 / 11.5 s | 1.00 s | 2.02 s |

All cells [E]: leg 0.53 H, walk at Fr 0.25, mass 75 kg x (H/1.8)³, fall sqrt(2H/g). Real anchors:

- Breaths per second = 0.89 x M^-0.26 (Stahl, in [Worthington](https://cob.silverchair.com/jeb/article/161/1/533/6425/The-relationship-between-body-mass-and-ventilation)) [A]. Resting 4 t elephant: about 6/min ([SICB](https://sicb.org/?p=36984)) [A]; the formula gives 6.2.
- Asian elephant at 1.1 m/s: stride 2.3 s, foot down 73-76 % ([DOAJ](https://doaj.org/article/abf1bfe44a274aa391acf4118d295e77)) [A]. Its whole body never leaves the ground ([Hutchinson](https://cob.silverchair.com/jeb/article/209/19/3812/16362/The-locomotor-kinematics-of-Asian-and-African)) [A].
- T. rex tail swings by itself at 0.66 Hz, giving an easy walk of 1.28 m/s ([Naturalis](https://repository.naturalis.nl/pub/802229)) [A]. Heavy tails and necks set the step beat.
- Fr = v²/(g x leg): walk to run about 0.5, trot 1, gallop 2-3 ([Froude](https://en.wikipedia.org/wiki/Froude_number)) [M, secondary].
- Blink: gorilla 0.34 s, 29/min; human 0.40 s, 21/min; 71 primates 0.21 s ([PLOS](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0066018)) [M].

**Roblox trap.** Default gravity is 196.2 studs/s² = 54.9 m/s², 5.6 times real; realistic is 35 ([docs](https://create.roblox.com/docs/en-us/physics/units.md)) [M]. A 12 m boss then drops its own height in 0.66 s instead of 1.56 s and looks like a toy [E]. So "lower gravity feeling" means: go back **to** real gravity (35), not below it.

**How films cheat**
- Pacific Rim: 76 m robots should move at about 1/6 human speed ([Creative Bloq](https://www.creativebloq.com/3d/how-dream-team-artists-created-epic-robots-11410492)) [A]; sqrt(250/6) = 6.5 agrees. Exact speed looked boring, so they went faster, cut quickly, and damped the splashes ([CGW](https://www.cgw.com/Publications/CGW/2013/Volume-36-Issue-5-July-August-2013-/Go-Large.aspx)) [M].
- Godzilla: foot lifts slowly, accelerates downwards; constant speed looks robotic; extra frames before and after fast moves ([befores & afters](https://beforesandafters.com/2024/05/01/for-godzillas-walk-we-put-a-speedometer-on-his-feet-just-to-see-how-fast-they-go/)) [P].
- Rampage: a falling reference cube exposed wrong jump speeds; ripples after a stop run slowly ([VFX Voice](https://www.vfxvoice.com/weta-digital-gives-weight-to-the-giant-monsters-of-rampage/)) [P].
- Game rule [E]: attacks at 50-60 % of natural time; idle, breath, settle and falls at 80-100 %.

## 1. Toad

**Skeleton.** At most 9 vertebrae, no ribs, then a fused rod ([UCL](https://www.ucl.ac.uk/museums-static/obl4he/vertebratediversity/frogs_and_toads.html)) [A]. Hips come in three types: side-bending, fore-aft sliding, hinge ([2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10439368)) [A]. Rig: 2 stiff spine bones, 1 pelvis that slides and tips, legs of 4 parts (thigh, shin, long ankle, foot) [E].

| Phase (cane toad) | Real | 6 m boss, k 7.7 from 10 cm [E] |
|---|---|---|
| Start to lift-off | about 200 ms ([Cox](https://pmc.ncbi.nlm.nih.gov/articles/PMC5278434)) [M] | 1.5 s |
| In the air | mean 55 ms, up to 152 ([ICB](https://par.nsf.gov/servlets/purl/10077598)) [M] | 0.4-1.2 s |
| Arms brace before touch | about 100 ms (ICB) [M] | 0.8 s |
| Hop length | 14-39 cm, mean 25 ([JEB](https://cob.silverchair.com/jeb/article/218/19/3051/14209/Forelimb-kinematics-during-hopping-and-landing-in)) [A] | 1.5-4 body lengths |

- Hind legs fold **directly after lift-off** (71 of 71 hops). Nose up at take-off, down at landing. Only the hands land; the trunk stays off the ground and pivots over them; then the hind feet come down. Elbows bend as the hands leave, then stretch; longer hop = straighter elbow (ICB) [M].
- Arm direction matches flight direction at touch within 4 ± 8 degrees (Cox) [M].
- Water frog: landing force almost 3 x push force, landing under half as long as the push ([Nauwelaerts](https://repository.uantwerpen.be/docman/irua/3d1fd8/4569.pdf)) [M].
- Best take-off for distance: 35-55 degrees, model ([SICB](https://sicb.org/?p=34337)) [A].
- Hops in a row are **bounds**: roll over the hands, land on stretched hind feet, jump again without a stop ([Reilly](https://ui.adsabs.harvard.edu/abs/2015FuEco..29.1308R)) [A].
- Slow toads walk, faster ones hop ([Anderson](https://cob.silverchair.com/jeb/article-pdf/158/1/133/3284829/jexbio_158_1_133.pdf)) [A]. Step order LH-LF-RH-RF, 3 feet down [E].

**Tongue.** Out to 80 % of skull length, pulled back 87 % deep into the throat, whole meal under 2 s, mostly tidying up afterwards ([Florida Museum](https://www.floridamuseum.ufl.edu/science/a-hard-pillbug-to-swallow/)) [M]. Tip 2.5-4 m/s, almost straight ([Nishikawa](https://in.nau.edu/wp-content/uploads/sites/44/2018/08/Nishikawa-1999-ek.pdf)); leopard frog catches in under 0.07 s ([Georgia Tech](https://physics.gatech.edu/node/6454)) [A]. The jaw drop throws the tongue: mouth opens first.

**Eyes.** Leopard frog: sinking eyes help push; without them 4 swallows instead of 2.3 ([Levine](https://sicb.org/?p=34751)) [A]. Tongue and hyoid do the main work.

**Breath and voice.** Throat flutter about 90/min (species not named in the summary, [JEB](https://cob.silverchair.com/jeb/article-pdf/154/1/537/2458528/jexbio_154_1_537.pdf)) [A]; cane toad lung breaths only 1-2.5/min ([SciELO](https://www.scielo.br/j/bjb/a/WYTkdKB9tt44Nk8tK6DBLTL/?lang=en)) [M]. So: quick small throat, rare big flank breath. Asian toad call: 27 s, 11.7 pulses/s ([study](https://zoolstud.sinica.edu.tw/Journals/52/52-12.pdf)) [A]. Sac fills while flanks empty [E].

## 2. Eel / serpent

- 115-546 vertebrae ([count](https://vertebrate-zoology.arphahub.com/article_preview.php?id=101372)) [A]. Twist is tiny: 2.2 degrees per vertebra crawling, 2.9 maximum ([Moon](https://deepblue.lib.umich.edu/items/55b9f015-091e-4ee6-892b-6e0f6eb41980)) [A].
- Rig rule [E]: 240 vertebrae on 24 bones = 10 per bone, so **at most 25 degrees twist per bone**. Bend per bone = bone length / curve radius x 57; radius at least 1.5 body widths.
- Swimming eel: swing 0.08 body length at the tail tip, growing non-linearly from the head. On land the whole body waves and every part swings more ([Gillis](https://cob.silverchair.com/jeb/article/201/7/949/7910/Environmental-effects-on-undulatory-locomotion-in)) [A]. Wavelength 0.4-0.7 body length ([2023](https://www.nature.com/articles/s41598-023-41074-9)) [A].
- On land each part follows the track of the part before it [E].
- **Rearing:** king cobra lifts up to 1/3 and still moves forward ([NatGeo](https://www.nationalgeographic.com/animals/reptiles/facts/king-cobra)) [M]. Brown tree snake bridges at most 58 % horizontally, 82 % vertically ([news](https://westhawaiitoday.com/?p=92937)) [A]. So 2/3 of the body stays below as coil or wide S.
- **Strike:** peak speed after 22-208 ms, most vipers under 100, 0.9-3.5 m/s; cobra family slower. Rattlesnake is back in the coil at 130-160 ms. Jaw widest just before contact ([36 species](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12582407/fullTextXML)) [M]. 12 m eel from a 1 m snake (k 3.5): strike 0.25-0.35 s, return 0.5 s [E].
- Coil: strike, hold, 1-2 loops ([Constriction](https://en.wikipedia.org/wiki/Constriction)) [M]; boa and python bend mainly belly-inwards ([Mehta](https://sicb.org/?p=31467)) [A].
- Head: no snake measurement found. Hunters keep the head steady ([Sumida](https://justmakeanimation.com/5-anatomical-rules-for-animators-stuart-sumida/)) [P].
- Shedding: eyes cloud, snout rubs on something rough, skin tears at the head, snake squeezes forward out of it, skin turns inside out ([Iowa DNR](https://www.iowadnr.gov/news-release/2015-08-25/why-do-snakes-shed-their-skin)) [M].

## 3. Gorilla

- Arm bones 116 % of leg bones, human about 70 % ([index](https://en.wikipedia.org/wiki/Intermembral_index)) [A].
- Knuckle walk 0.6-1.0 m/s: stride 1.0-1.1 m in 1.1-1.7 s. Elbow **almost straight** while loaded; trunk pitch changes only 4-7 degrees ([2026](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13781622/fullTextXML)) [M].
- Hands and feet carry nearly equal peaks, feet slightly more ([2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12575676)) [A].
- Great apes switch between diagonal and lateral step order ([Duke](https://scholars.duke.edu/publication/1323507)) [A]: both are right, one per clip.
- **Chest beating:** 13.7 hits/s (9-18), burst 0.65 s (0.17-2.8), about 9 hits, only six males ([Wright](https://www.nature.com/articles/s41598-021-86261-8)) [A]. **Cupped hands, not fists**, on two legs ([MPI](https://www.mpg.de/16678047/0407-evan-gorillas-do-not-bluff-when-they-chest-beat-150495-x)) [M]. At 6 m: 7.5 hits/s, burst 1.2 s [E].
- Display: soft hoots, stand up just before the climax, tear or throw plants ([San Diego Zoo](https://ielc.libguides.com/sdzg/factsheets/westernlowlandgorilla/behavior)) [M]; ground slap, sideways run, charge that usually stops short ([secondary](https://biologyinsights.com/what-makes-a-silverback-gorilla/)) [A].

## 4. Wolf / werewolf

- The hock is the human heel, set high ([Digitigrade](https://en.wikipedia.org/wiki/Digitigrade)) [A].
- Dog at a walk: front legs 59 %, hind 41 % of the load ([data](https://pmc.ncbi.nlm.nih.gov/articles/PMC9950403/table/T3)) [A]. Upright, the hips must move forward over the toes [E].
- Malinois: walk 1.2-1.3 m/s, foot down 58-64 %; trot 2.3-2.5 m/s, 42 % ([2018](https://link.springer.com/10.1038/s41598-018-34310-0)) [A]. Arctic wolves travel at 8.7 km/h ([USGS](https://pubs.usgs.gov/publication/5222641)) [A], the same speed as this trot.
- Walk starts with a hind foot. Natural trot: hind foot lands about 1 frame before the opposite front foot. Breathe in airborne, out on landing ([Sumida notes](https://escapestudiosanimation.blogspot.com/2015/11/stuart-sumida-reveals-secrets-of.html)) [P].
- Confident: ears forward, tail up, stiff legs. Threat: ears up or out, snout wrinkled, teeth. Fear: ears flat, tail tucked. Early warning: small lip lift ([Living with Wolves](https://www.livingwithwolves.org/body-language-of-wolves/)) [M].
- Snarl order [E]: stare, nose wrinkle, lip lifts at the canines, jaw opens.

## 5. Tentacles, jellyfish, peacock

- **Reach:** a bend travels from base to tip with bell-shaped speed, peak about 0.3 m/s ([model](https://arxiv.org/pdf/2304.08413)) [A]. The arm also stretches, mean +57 %, range -12 to +180 % ([Hanassy](https://cris.huji.ac.il/en/publications/stereotypical-reaching-movements-of-the-octopus-involve-both-bend/)) [A].
- **Constant volume** [E]: thickness = 1/sqrt(length). Length 1.57 = 0.80 thick; 0.70 = 1.20. Our "shorten, no kink" rule is right, but **a shortened arm must get thicker**.
- **Fetch:** three temporary joints (base, middle, near the grip); the middle moves most ([phys.org](https://phys.org/news64837034.html)) [M].
- **Work split:** front arms explore, back arms move the body; bends mostly near the tip, stretching near the body ([2025](https://www.eurekalert.org/news-releases/1097645)) [M].
- **Crawl:** arms push by lengthening, each in its own direction, **without rhythm** ([Levy](https://cris.huji.ac.il/en/publications/arm-coordination-in-octopus-crawling-involves-unique-motor-contro/)) [A]. Two arms can walk while six do other things ([Huffard](https://sicb.org/?p=32416)) [A].
- **Davy Jones:** 46 tentacles, up to 40 parts each, joint motors make sine curls; slight sticking sells wetness ([CGW](https://www.cgw.com/Publications/CGW/2006/Volume-29-Issue-7-July-2006-/Yo-Ho-Ho-.aspx)) [M]. Doc Ock: lower arms are muscle, upper arms brain, body always balanced ([Chaos](https://blog.chaos.com/behind-the-scenes-of-spider-man-no-way-home)) [M].
- **Jellyfish:** adult moon jelly 0.24 ± 0.11 Hz ([preprint](https://arxiv.org/html/2604.14491v1)) [M, cited there]. After closing, the refilling bell adds 30 % distance for free ([Gemmell](https://resolver.caltech.edu/CaltechAUTHORS:20190422-155747277)) [A]. Queen: 3-5 s cycle, 1/4 close, 1/2 open, 1/4 glide; tentacles trail 0.3-0.6 s [E].
- **Peacock:** rattle 25.6 Hz, eyespots nearly still, loose barbs shimmer ([Dakin](https://doaj.org/article/b22b182cf68e41c09e6e8ec42c7facda)) [A]. 30 keys/s cannot show that: shimmer by texture, or rattle at 8-10 Hz [E].

## 6. Believable invented creatures

1. Bones first, each joint mapped to a real animal; then muscle **and fat**, often forgotten ([Sumida](https://justmakeanimation.com/5-anatomical-rules-for-animators-stuart-sumida/)) [P].
2. Study the source animals, not other people's animation ([rules](https://animationapprentice.blogspot.com/2018/06/the-five-rules-of-animal-anatomy.html)) [P].
3. Bigger = straighter legs, less bounce; big and too fast turns comical (both above) [P].
4. Start with story and how it lives (Whitlatch, [review](https://www.creativebloq.com/creatures/review-principles-creature-design-21619387)) [P].
5. Stone and wood: Weta's stone giants stayed rigid and lived from falling rock ([fxguide](https://www.fxguide.com/?p=38583)) [A]; Treebeard had abrupt, puppet-like moves ([AWN](https://www.awn.com/print/animationworld/two-towers-built-wetas-precious-mettle)) [A].
6. Golem recipe [E]: planks never bend or scale; gaps open up to 5 % of plank length; each piece starts 2-4 frames after its parent, stops hard, knocks back once; dust and creak at the stop.

**Common mistakes** [E]: constant speed; everything starts and stops together; sliding feet; human timing on a giant; extra arms without a shoulder; joints that stretch; no pose that could really stand.

## 7. Checks we can run on our bosses

World positions per frame; a foot is "down" below 2 % of height. All limits are [E] starting values.

**All**
- Slide of a foot that is down: under 1 % of height.
- Centre of mass over the support area in 95 % of standing frames.
- Fall curve: 28-45 studs/s², attacks up to 75.
- Step time / table value: walk 0.8-1.2, attack 0.5-1.0.
- Start spreads at least 3 frames from hip to tip.
- Bone length change under 1 % (tentacles excepted).

**Toad**
- Hands touch at least 2 frames before hind feet; belly stays off the ground.
- Hind legs start folding within 2 frames of lift-off.
- Trunk pitch up at lift-off, down at touch; arm to velocity under 15 degrees.
- Touch to lowest point under half of push time.
- Jaw opens before the tongue; tongue tip off a straight line under 5 %.

**Eel**
- Twist per bone within 25 degrees; radius at least 1.5 widths.
- Swimming: tail swing over 2 x head swing.
- Crawl: each bone under half a width from the head's old track.
- Raised share at most 1/3; show pose 1/2 with a coil below.
- Strike: neck S straightens; return 1.5-3 times slower.
- Head sway under 1/3 of neck sway.

**Gorilla**
- Arm/leg 1.1-1.2; loaded elbow within 15 degrees of straight.
- Trunk pitch range per stride 4-10 degrees.
- Chest: 6-9 hits/s at 6 m, 8-12 hits, hands alternate, palms cupped.

**Werewolf**
- Upright: centre of mass over the toes; hock never touches the ground.
- Foot down: walk 58-64 %, trot 40-45 %; diagonal feet within 2 frames.
- Ears and tail change before or with the snarl.

**Showman**
- Length x thickness² constant within 10 %.
- Reach: the largest bend moves from base to tip in order.
- No two arms in phase; tip 6-12 frames behind the base.

**Queen**
- Pulse 3-5 s, closing shorter than opening; eyespots move under 10 % of the fan edge.

**Golem**
- Plank scale fixed; gaps up to 5 %; overlap under 2 %.
- Neighbours never start on the same frame; stops within 2 frames.

## 8. Not found

Side bend per snake vertebra; toad hip slide in degrees; toad walking phases and blink time; snake head steadiness; vocal sac mechanics; coil time after a strike; wolf joint angles; sitting and two-legged gorilla data; a professional wood-golem breakdown; Schaller's original display list.
