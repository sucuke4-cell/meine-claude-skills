# How strong community effects are built (measured on 9 finished effects, 1,179 emitters + 81 beams, 2026-12-23)
Names, texture ids and the original files are NOT here (makers' rights unclear); they are in the user's private vault under `Assets/VFX Vorlagen/`.

## The user asks for one of them, or "like this but blue"
(short form; the full way is in SKILL.md)
1. Vault → `Assets/VFX Vorlagen/VFX Vorlagen.md` picks the file. 2. `tools/vfx_to_luau.py` with `--hue/--scale/--mobile/--only`. 3. `tools/verify_luau.py`. 4. `tools/preview/play.mjs` → show picture/short video, wait for OK. 5. Studio on the laptop. Full commands: `roblox/vfx-kit/tools/README.md`.
New file from the user: same README, first line; look into its scripts before anything goes into a game.

## The user asks for something new: rules that make the difference
| Goal | How the pros do it |
|---|---|
| Rich look | 20-60 **different** layers, 14-58 textures; each layer alone is boring. Median rate 3-13 per s, life 0.7-2 s (aura) to 4 s (ice, calm) |
| One look | ONE colour family for everything (one hex or a sequence inside one hue); contrast comes from Brightness (median 5-12, single accents 50-150), not from other colours |
| Ground ring | 10-15 VelocityPerpendicular layers at one spot, speed about 0.001 (only gives the direction), size 0 → 12-40 growing, rate 3-10, life 1.2-1.6, ZOffset 0.001, 0.002 ... so they never flicker, LockedToPart |
| Soft in and out | Transparency 1 → 0 (at 0.4-0.5) → 1 in 75-90 % of all layers. Hard start only for bursts |
| Animated | 45-77 % of layers are flipbooks (4x4 or 8x8), OneShot over the life |
| Dark core / ink | LightEmission below 0 (-0.5 to -5) or black with LightEmission 0; needs a bright layer behind it. Pure additive layers alone look washed out |
| Aura on a body | The same 4-6 emitters on EVERY limb (they follow the animation) + ground stack + few big glows with ZOffset -1 to -2 behind the body |
| Storm / big ring | 17-18 invisible parts in a circle, each with the same 12 emitters and one rotation; Acceleration toward the middle |
| Black hole / suction | Size big → 0, black, VelocityPerpendicular, 600-900 deg/s, inward shape; bright background |
| Portal | 14 perpendicular rings of nearly the same size (6.5-14 studs) + centre glow behind + shards with Drag + smoke at the foot + 2 coloured lights |
| Curtains / streaks in the back | Very big particles (50+ studs), about 0.9 transparent, Brightness 5-15, ZOffset -5 |
| Lens flare | 8 flares in one spot, Squash -0.5, life 2, rate 2 (always about 4 alive = steady pulse) |
| Slow, heavy | TimeScale 0.15-0.5 on aura layers |
| Spell with hits | All emitters off, attributes EmitCount (1-5 big, 5-15 middle, 25-50 sparks) and EmitDelay; next shot +0.3 s, impact right after its shot; Drag 3-8 on sparks |
| Hit that reads | First 0.1-0.2 s one hard-edged star: dark twin (LightEmission 0, a bit bigger), colour, small white heart. Then torn ring + sparks, floor rings 0.05 s later and longest. Centre at chest height, only flat layers on the floor |
| Body on fire | Behind the limb: flames and glow (ZOffset -0.3 to -1). In front: dark soft tint 0.7, crawling fire edges 0.8, small flames 0.9 |
| Hole with depth | 4 spirals on parts 0.9 studs apart going back, each 20 % smaller, darker and faster; small bright light at the end; torn fire crown (2-3 turning against each other) on the front edge |
| Black hole | Black ball (ZOffset 0.4) between disc behind (-1.5) and thin light band in front (0.8); light ring just outside the ball; streaks and stones flying IN (ShapeInOut Inward) |
| Sword cut | Dark twin 12 % bigger, colour, white 45 % visible for half the time; straight line + sparks 0.04 s later; every cut bigger, new angle; star, debris and floor ring with the last cuts |
| Ice hit | After the star: frost flower on the floor, 5 crystal clusters 0.03 s apart (tall behind, small in front), stand 1 s, crumble; pale mist and slow snow |
| Fire hit | After the star: fireball with LightEmission 0 + bigger black twin behind, tongues flying out, floor ring of fire, then black smoke and slow embers |
| Floating pose | Body rises and sways on one sine, head 0.08, arms 0.14-0.2, legs 0.22-0.3 of the loop later; arms and legs never mirrored exactly |
| Pose | A floating idle of 4-8 s (114-121 keyframes) sells an aura as much as the particles |
Cost: 700-3,500 particles alive. Fine for a show-piece; in a game use `--mobile` (about 1/3) and max 1-2 such auras near each other.

## Pictures the strong ones use (draw own ones, `make_textures.py --set2`)
Blurred swirl arcs of many thin lines, torn wisp rings, puffs that break up, electric webs, branching bolts with a new shape every few frames, spiky impact rings, dust rings with sparkling points, ragged curtains, colour-split lens rings. Most are 4x4 flipbooks with an empty border.
Big layers: Brightness 0.6-3. Only tiny dots, streaks and bolts go to 9-30 or more; big layers that bright turn into a white blob.
Strip pictures (lightning_strip, energy_noise) are for Beams only: as particles they show square edges.

## Numbers of 110 strong effects (2026-12-23, 8+ points, at least 12 layers; median, in brackets the middle 60 %)
| | One-shot (49) | Loop / aura (61) |
|---|---|---|
| Layers | 58 (23-148) | 34 (18-74) |
| Different pictures | 28 (14-47) | 15 (11-27) |
| Life of a layer | 0.5 s, shortest 0.14, longest ~1 | 0.75 s, longest ~1.2 |
| Particles per layer (EmitCount) | 3, few layers up to 15 | - |
| Biggest : middle layer size | 3.3 : 1 | 4.1 : 1 |
| Layers with Drag | 53 % | 40 % |
| Flipbooks | 48 % | 47 % |
| LightEmission near 0 | 60 % | 51 % |
| LockedToPart | 15 % | 72 % |
| Points in the size curve | 6.5 (grows fast, brakes) | 3 |
| Brightness low / middle / high | 0.9 / 5 / 20 | 0.8 / 5 / 25 |
Read it as: a hit = MANY different pictures, each only 1-4 particles, short, shooting out and braking. An aura = few pictures that stick to the body.
What the best sheets have in common: one colour family + white core + dark smoke; one clear outline (dome, pillar, ring, crescent) that is readable even as a tiny picture; something that leaves the outline (spikes, shards).

## Cinematic moves (from 8 reference videos of 7-15 s, 2026-12-23)
| Part | Rule |
|---|---|
| Beats | quiet (0.3-0.8 s) → small star or spark on the hand → snap: everything opens in under 0.2 s → hero shot, slow camera (1.5-3 s) → one very close or very far shot → pull everything into one point → black or silence (0.3-0.5 s) → biggest burst → calm end |
| Camera | new shot every 0.5-2 s; low behind the hero = big, from above = pattern on the floor; the move goes on inside the shot, it never stands still |
| Impact frames | 1-3 frames pure black/white, then inverted, exactly on the hit, with shake and radial blur after it. Not more than 3-4 times per move |
| World | the whole world changes (sky, floor, light) with the snap: day → black, red or night. It changes back on a flash |
| Colours | 1 main colour + white core + dark; at most one accent (pink cracks, green lightning) |
| Hero | dark silhouette with a coloured edge light in front of the bright effect; never the brightest thing |
| Mirror floor | black glossy floor doubles every effect for free (Roblox: glass or a mirrored copy below the floor) |
| Black hole, big | halo facing the camera, tilted disc: back half, BLACK ball, thin white ring, front half; streak picture runs round the ring (UV scroll); the camera looks slightly down on the disc |
| Dark core stays dark | the glow is added after the picture, so a black ball alone turns grey. Take the bloom away inside the core (`K.post({ core: { p, r } })`), keep what flies in front. Roblox has no mask for Bloom: core as a big opaque black ball, ring brightness low, Bloom Threshold high |
| Trail round a core | figure eight in 3D (x = sin a, y = sin 2a, depth = cos a): back half under the core, front half over it; 1 wide ribbon + 4 hairs at different distance; head white, end violet (`K.orbit`). Roblox: two Beams or Trails, one behind and one in front |
| Fog | noise that bends noise (`K.mist`): cloud behind, whirl as the disc. Dark gaps must stay, otherwise you do not see it turn. Two bright sides, never even all round. Roblox: bake to a flipbook |
| Fire shapes | rolling cloud = round soft puffs, yellow in the folds, LightEmission near 0 (`flip_puff_fire`); explosion and ground flames = torn tongues that point along their flight (`flip_tongue_fire` with `stretch`; Roblox: Orientation VelocityParallel). Violet smoke BEHIND makes the orange stronger |
| Lightning | straight pieces with corners (`kink` 4-8), 2-5 side branches, new shape every 2 to 6 frames (24 fps), uneven; one thick bolt + one thin one, violet glow, white core |
| Silk | 3 layers behind, in and in front of the victim, holes in the picture, folds of 3 sizes; hair-thin light seams only on the hems; burns to loose golden loops |
| Sea | mesh with 4 sine waves, flat near the hero; long painted light lines; thin bright mist on the horizon. Roblox: EditableMesh or bones, or 2 scrolling textures |
| Flash | full white for 1-2 frames or none. Long half-white = grey |
| Second colour | one warm part (gold cup under the hole, dust at the sides) makes a violet or blue hole look deep |
| Light curves | rise x fall per part, each with its own times: arm first, light 0.1 s later, wave longer than the flash. Particles from a fixed seed, never new random numbers per frame |
| Magic circle | real thin 3D bars, not a picture: each ring its own part, pops up one after the other (0.08 s apart), own speed and direction; side faces in a darker second colour; a twin in the sky |
| Lightning | 3 sizes of zigzag noise on top of each other, new shape every 2 to 6 frames (24 fps), uneven, white core + wide coloured glow; thick bolts only for the hit |
| Fire wave | puffs born where the front is NOW, not all at one place; opaque fire (LightEmission near 0) keeps the drawing visible |
| Object cut in two | swap for two halves with a glowing inside picture, wait 0.3 s, then slide slowly |
| Big creature | show a part first (the eye), then the jump; the body is a tube on a path; something travels inside it (green light) so the eye follows |
| Water hit | torn crown of foam where the body breaks the surface, drops, flat foam ring; again where it dives in |

## A rated ice slam, step by step (8/10 from its owner; vfxmith, MIT; technique only)
- Little light: one PointLight, range 12, at most 0.8 in the wind-up, 3 at the hit, off after 0.55 s. White fills about 4 % of the picture at the hit and is gone 0.2 s later.
- Wind-up leads into the hit: a ring closes in while something falls, brightest on the frame before contact.
- The hit is made of shapes (dome for 0.11 s, star, about 20 thin speed lines), not of one ball.
- The hero object carries its own colours: crystals dark at the foot, light at the tip, facets lighter and darker in turn. Solid by daylight without any glow.
- **The break is the best moment:** each spike flashes white for 0.045 s, then falls into a stump and 3-7 shards that fly, land and stay. Breaks run from the middle outwards over 0.16 s, so one sees many small pops.
- What stays (frost, cracks, stumps) holds until 1.8 s, then fades slowly at first.
- Its weak points: plain ring, one-sided smoke lump, hard cut at the end.
- Crystals made with EditableMesh need a switch in the game settings: use a normal uploaded mesh in a real game.

## Checks for sharp and soft parts
- Look at dark shapes with the glow switched off first: the gaps must stay open. Then switch the glow on.
- Spark: small hard core, larger coloured haze. Dust: LightEmission 0, starts and ends invisible, grows.
- Something that turns around the body must pass in front, above and behind; one flat spinning disc has no depth.
- Portal that swallows the world: hide the floor just before the wave reaches it, change the sky only when the cloud fills the view.

## Mistakes already made
- Dropping "nearly transparent" layers for mobile removed the most visible background: transparency 0.94 x Brightness 15 IS visible. Doubles only count when size, blend and brightness match too.
- Turning blue into orange with the same darkness gives brown: lift dark steps (the tool does).
- A black centre inside bright rings turns grey-violet: the bloom of all rings adds up in it. Fewer/darker rings and a bigger hole, not "more black".
- Many crossing additive ribbons over a bright middle hide the shape: bright ribbons go around it.
- A lamp on a black mirror floor makes the floor yellow. Light the figure with edge light instead.
