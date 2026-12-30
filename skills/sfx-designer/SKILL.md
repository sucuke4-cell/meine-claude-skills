---
name: sfx-designer
description: "Builds the user's OWN sound effects for effects, abilities, films and games: watches the picture frame by frame, takes many free everyday recordings (vacuum cleaner, zipper, ice, gong), bends, stretches, reverses and layers them until they are something new, puts every hit on its picture frame and measures the result. Every sound is a recipe file (JSON) and the skill keeps a learning book. Use when the user wants an own SFX, a sound for a VFX or ability, better impacts, or says 'Ton bauen', 'eigene Sounds', 'SFX üben'."
---

# SFX Designer: many everyday recordings become one new sound

User's wish (2026-12-24): "einfach sounds zusammen verbinden … und die so viel verändert dass wir eigene sfx bauen … als skill machen und daraus immer mehr lernen".
Tools: `video-studio/shared/sfx_designer.py` (missing, scan, render, hear, mux), `sfx_reel.py` (video "how it was made"). Eight worked recipes: `video-studio/shared/sfx_recipes/` (black_hole, glass_sky, star_burst, lamplighter = whole film, dash, landing, water_wave, level_up). Read `references/lernbuch.md` first, add a round after every job.

## 0. Sources: what we may use
- Allowed: BigSoundBank (CC0, search `https://bigsoundbank.com/search?q=zipper`, links end in `-s<number>.html`). **Never download its audio files with a program or an AI, not even one** (its robots.txt since 2026-12-24 and ai.txt say so). Pick the sounds, `sfx_designer.py missing lib <numbers>` prints the pages; the USER adds them to the favourites of a free account and downloads one zip, own recordings (phone microphone), own synthesis. Private Sonniss pack: only for the user's own videos and games, never the files or anything made from them in the public repo.
- **Changing a sound a lot does not make somebody else's recording ours.** Never take sound from TikTok, films, games or other creators, however much it is bent. Free sources first, then the change makes it unique.
- No paid services without asking. Audio files never go into this public repo, only recipes. The user's own recordings live in the private vault and are found automatically (see own library below).

## 1. Look before you listen
1. Pictures of the clip as a sheet with frame numbers, plus the biggest frame-to-frame changes. Write the beat sheet: time, what is seen, how big (1-5), what it is made of.
2. At most one or two short questions, only if unclear: style (game-like film sound is the default: real recordings + some magic) and whether there is music. Never add a bed of hiss, wind or hum without a visible source: the user dislikes it.

## 2. Five jobs for one hit
| Job | Time | Source ideas | Steps |
|---|---|---|---|
| crack | first 10-30 ms | explosion, firecracker, ice, whip | slower 0.5-0.6, low-pass 3-4.5 kHz |
| punch | 0-0.3 s | bass drum | speed 0.45-0.75, distort 5-8 dB half mixed, low-pass 1.5-2 kHz |
| weight | 0-1.5 s | tone falling 90 -> 35 Hz | light distortion so phones hear the overtones |
| body | 0-1 s | thunder, mirror, splash, wind | distort, band around 500 Hz, closing filter |
| tail and small things | 0.1-3 s | gong, cymbal, stones, glasses, paper | long reverb, grains, spread left and right |
Before the hit: something that climbs (reversed gong, wind with opening filter, pulses that get faster), then **50-180 ms of nothing**. That gap makes the hit big, not more volume.

## 3. Bend it until it is new (two steps minimum per layer, 4+ recordings per sound)
`speed` (number or curve: size and age), `stretch` (1-4x; above 3 it turns into a soft cloud), `pitch`, `reverse`, `sweep` (filter that opens or closes), `distort`, `grains` (a swarm of tiny pieces that gets denser), `resonate` (any noise sings a chord), `tame` (takes out clicks and knocks), `morph` (two sources melt into a third), `flange`, `echo`, `trem`, `loop`, `width`, `env`.
**Stop before it loses its name:** real materials (water, stone, cloth, wood) stay at speed 0.8-1.1, only magic goes further. If `hear` says "explosion" to water, take out drum and deep tone first.
Whole films: one small scale (5 notes) for everything that glows, quiet scenes at most about 15 dB under the hit so a phone still plays them, no two bright notes close together at the end (doorbell).
Everyday things that work: vacuum cleaner slow = pull of a hole; zipper stretched 8x = space tears; paper in grains = things fly past; ice at half speed = thick glass; fire = real crackling wood in front, flame and flutter 14 dB lower and dull (loud flame alone is heard as rain or eruption), speed 0.85-1.0; didgeridoo = floor hum; rope sliding slow = a room groans; wind through `resonate` = choir of light. More in the learning book.

## 4. The recipe
```json
{"title": "…", "length": 2.8, "lufs": -14, "names": {"2208": "ice cracking"}, "silence": [[1.6, 2.79]],
 "beats": [{"name": "glass bursts", "t": 0.833, "jump": 8, "duck": 10, "breath": 0.05, "climb": 0.42}],
 "layers": [{"name": "cracks", "sound": "GLASS SKY", "role": "they run and get faster", "at": 0.3, "gain": -19, "src": {"file": "2208", "start": 0.22, "dur": 0.3},
   "chain": [{"op": "speed", "x": 0.5}, {"op": "lp", "f": 3600}], "rep": {"times": [0.27, 0.36, 0.44], "speeds": [0.5, 0.62], "pan": 0.9, "rise": 1}, "room": 0.35, "fade": [0.002, 0.1]}]}
```
`hit: true` = its first loud moment lands on `at`; `ends: true` = it ends on `at` (risers); `duck: true` = steps back for the beats; `gain` = level of its loudest moment; `room` / `hall` = short / long reverb; `rep` = many plays, never twice the same.

## 5. Measure, never guess
`render` checks: loudness, peak, every hit within one frame of its picture, stands out from what came before, audible on a phone (above 200 Hz), the way there climbs, real silence, not sharp or hissing, mono, number of recordings. All must be ok. A failed check is fixed in the recipe; change a check only when it measures the wrong thing, and write that down.
Then `hear master.wav master.wav@1.6-4.2`: a recognition model says what it sounds like. "Explosion", "Breaking" are good. Animal, knock, typewriter, speech high in the list = change the layer (see the user's taste). It prints `| fine` or `| CHANGE: ...` for things the user dislikes. `compare a.wav b.wav ...` finds sounds of a set that are too much alike (above .97; two variants of one wing beat may be). `render` also says when a layer uses an almost silent piece of a recording: move `start`. It is a hint, not a pair of ears: say honestly that only the user can really listen.
Look at the wave picture: flat from the start = something begins too early.

## 6. The user's taste (always)
**"This sound is annoying" (2026-12-27): first search the code for everything that plays in that moment.** A boss win had four sounds at once with two different tunes. One sound per moment. Rewards that come often: 3-4 s, no drum roll, no cymbal, no cheering, under 3 % of the power at 2-6 kHz, about 8 LU quieter than the fight music's hits, and let the music fade 0.8 s before it starts.
Soft for the ear, no animal voices, no knocking or tapping, nothing squeaky, nothing that sounds like cheap AI, no endless hum or hiss. Ambience only with a visible source.

## 7. Hand over
Video with the picture (`mux`), or `sfx_reel.py` when the user should hear how it was made. For Roblox split it: way there, hit, tail as own files (the hit follows the animation), upload only after the user's OK. Text in videos English, talk German.

**Layers played live in Roblox** (own numbers of a layered player, 2026-12-29): `python3 scripts/takes.py *.ogg` measures when each file lands and its loudest 50 ms (`--luau` prints lines for a table).
- All layers of one hit land in the same moment: start each one `hit / speed` seconds earlier. When the game is late, skip the run-up and start at the hit.
- One layer leads (0 dB), the others 3-12 dB lower, each with its own range of tones. Bigger = slower, not louder.
- Things that repeat: 3 or more takes from a shuffled bag, small random speed (about 4 %), often = quiet, rare = loud.
- Own footsteps: switch off Roblox's own (`RbxCharacterSounds`), otherwise two play. Phones do not play deep tones: something above 200 Hz must carry the hit.

## 8. Learn (every time, without being asked)
Add a round to `references/lernbuch.md`: what was built, which source surprised, what failed and why, what the user said word for word, what is still weak. Good new layers become a line in the source table. "SFX üben" = take the weakest open point, build it, compare before and after.

## Own library: 177 sounds, anime style (`video-studio/shared/sfx_library.py`, 2026-12-29)
Look here first when a game or film needs a sound: fight, magic, weapons, movement, menu, places, music signs, monsters. 429 files, rebuilt after the user found the first library "ehrlich nicht gut". **Read `references/anime-toene.md` before writing a new one** (ten rules, what each sound looks like, faults and cures).
```bash
cd video-studio/shared && python3 sfx_designer.py missing lib $(python3 sfx_kit.py ids)    # which recordings the user still has to download, with links
python3 sfx_library.py list magic && python3 sfx_library.py build lib out                   # all, about 95 s on 4 cores: wav + ogg + report.json + complaints
python3 sfx_library.py build lib out slash_light heal weapons                               # names or groups
python3 sfx_library.py luau out SoundKit.luau                                               # Roblox module
```
- Group `kinds` (2026-12-29, now 3 sounds x 2): lightning from the sky, as current, from the ground (the three cuts moved to group `cuts`). Each is built from its own material, not one whoosh in six colours. Approved ("Ja passt").
- Group `arts` (2026-12-29, 6 sounds x 2): smoke, wind, cloth, sand, gravity, holy light. Lessons: wind built only from filtered noise was heard as crackle and eruption; real recordings (`bed('wind_cold')`, `bed('wind_plain')`) that walk around the head in stereo fixed that. Smoke has no treble on purpose. Gravity needs true silence before the hit. Holy light has no hit at all, only bells and voices. The user approved them ("mach weiter so", 2026-12-29).
- Group `wonders` (2026-12-29, 4 sounds x 2): plants, molten metal, sound, time. Lessons: green wood = stick-slip pulses through five resonances; **even pulses below 450 Hz are heard as a voice or a burp**, uneven ones with higher resonances as wood. A flower opens with one plucked note of the scale, each a step higher. Cooling metal = hiss that sinks, then single ticks that get rarer. A clap = three short bursts a few ms apart, louder than the tone that answers. A stopped world = tape stop, one clock, blows with everything above 420 Hz cut off and no room; at the snap they all come back bright. The listening model names the parts crack, bang, knock, breaking; the claps only as bang, not as clapping. The user approved them ("Ja passt", 2026-12-29).
- Group `marvels` (2026-12-29, 4 sounds x 2): mirror, raven swarm, big wave, shadow giant. Lessons: **a voice of an animal is searched, not guessed.** Hand-made raven calls were heard as quack or fart. 72 random throats, scored by the listening model, gave one that it names "Crow 0.45, Caw 0.43" (`caw` in `marvels.py`): pulses near 560 a second, beaten 56 times a second, bands at 1.2 and 2.6 kHz, 38 % air, falling by a third. The same search did not find wings; there the recording `wing_flap` lies under the drawn stroke. Glass that bursts: the recording must be 8 dB above the thump, otherwise the model hears music. A wave: water drawn away, roar, a breath of nothing under the lip, then two splashes from left and right. Limits: the crash of the wave and the wings are heard only as "sound effect", not as water or wings; the draining water is recognised (water, slosh). The user approved them ("Ja hast du gut gemacht", 2026-12-29).
- Group `cuts` (2026-12-29, 3 sounds x 2, replaces the first `cut_*` of `kinds`): sword of water, ink, crystal with acted figures. Lessons: **real water recordings must lie on top.** With drawn thump and blast in front the listening model heard "explosion, gunshot"; with `water_burst`, `impact_water`, `water_in` 5 to 6 dB above them it hears slosh and water. A swish that follows a long movement takes its pitch and loudness from the speed of the blade. Silence is a sound: 1.4 s with only drops on snow make one small click the loudest moment. Seven colours = seven notes of one chord, 38 ms apart. Limit: tearing paper is not recognised (26 random versions, all heard as static), the crystal part is (breaking 0.57). Not judged by the user yet. Approved by the user on 2026-12-30 ("Ja mach weiter").
- Group `bolts` (2026-12-30, 3 sounds x 2, replaces the first `bolt_*` of `kinds`): as long as the effects (4.7 / 3.9 / 4.5 s), every moment of `Bolts.TIMES` has its own sound. Thunder = hard bang, two weaker ones at +0.21 and +0.47 s, then the same bangs two octaves lower as an uneven roll. Current = many tiny snaps at uneven times (`spit`), only a little hum: with much hum the listening model heard music. Black thorns: the held breath in the middle is half as loud, a heartbeat stays, so the breaking hits harder. The listening model hears explosion and thunder-like bangs in `bolt_sky`, `bolt_arc` it still calls partly music. Nobody has listened with ears yet.
- Group `veils` (2026-12-30, 3 sounds x 2, replaces `art_smoke`, `art_wind`, `art_cloth`): smoke = breath, no bass and no click, otherwise the listening model calls it a gunshot; the only hard sound is the palm. Wind = noise through two narrow filters that climb while it turns round the head faster and faster, plus soft strokes for the hands. Silk = flaps that swell for 0.04 s and last 0.2 s at uneven times; short dry flaps in a row sound like a machine gun.
- Group `forces` (2026-12-30, 3 sounds x 2, replaces `art_sand`, `art_gravity`, `art_light` for the effects): sand = noise through a moving filter **broken into single grains** (`pour`), otherwise it is wind. Real silence before the burst (`gate`), single snaps of the user speeding up inside it. Gravity = pitch is weight: glides up while light, two octaves down when heavy. **Saws that glide sound like a car engine to the listening model**: use pure tones with a little shake (glass) and air plus `suck` for the hole. Light = blows into feathers (bang through a low-pass, no top), spears of the user's snap plus a bell, voices. Three quick low snaps in a row became "gunfire": hand claps are soft noise with 3 tiny flams.
- Group `speed` (2026-12-30, 1 sound x 2, `speed_run`): **slow time = the world through a low-pass** (420 Hz), the fast one stays sharp. A long sound that runs round the listener: `moves(y, pan points)`. Rain = single drops at own places (`rain`), a hiss alone sounds like a radio. Soles on wet stone = narrow noise that judders, no gliding saw. Blows that have not arrived yet: body below 520 Hz and the user's bang below 1300 Hz; later the same blows open.
- **The user's own recordings, use them every time a hit, shot, crack, spark, thunder or explosion is built** (`sfx_lib/own.py`, 2026-12-30, user: "Mach meine töne in den sfx skill rein damit du es für mehrere verwenden kannst"). Eight bangs, six snaps, one tail, one whip. This repo is public, so the files lie in the PRIVATE vault `Assets/Eigene Toene/` (`bausteine/` = pieces, `fertig/` = finished ogg). `own.py` finds them by itself when the vault is cloned beside this repo or in the home folder: **clone the vault first** (`add_repo`). Check: `python3 -c "from sfx_lib import own; print(own.DIR)"` in `video-studio/shared`. Without them it builds from the measured numbers.
  - `own('bang', v, pitch, sec=, t60=, lp=, hp=, drive=)` one piece, `bang(v, size)` three on top of each other, `snap(v)`, `fall(y, T, drop, t60)` shape of a slowed bang, **`place(y, v, mix)` puts ANY sound into the user's real street** (a bang outdoors is a picture of the room), **`thunder(v, dist, high, sec, n)`** a crooked lightning path of up to 2000 of the bangs.
  - Group `bangs` = 16 ready sounds x 2 to 4, need no other recording: cannon_shot, thunder_near, thunder_far, meteor_hit, bomb_buried, fist_giant, stomp_echo, gate_burst, rock_split, shield_shatter, rail_shot, spark_short, whip_wave, barrage, reverse_burst, firework. Approved by the user ("Ja passt", 2026-12-30), with the three `bolts`.
  - New recordings: `own_cut.py find new.mp4` lists all hits, good ones get a line in `P`, cut, save as FLAC in the vault, add the name to `TAKES`. Never use a piece with a voice. What to ask for: list in the vault folder. Video for listening: `own_reel.py <pieces> <finished> out.mp4`.
  - Lessons with numbers: `references/echte-aufnahmen.md`.
- Recipes: `sfx_lib/<group>.py`, parts: `sfx_lib/base.py` (`mat` = old text recipe from `sfx_kit/*.txt` as material, `bed` = the same for loops, `nb` moving noise, `air`, `blast`, `steel`, `chime`, `debris`, `growl`, `fire` ..), engine and synthesizer: `sfx_anime.py`, `sfx_synth.py`. New sound = one `@S(name, seconds, level, second of the hit, clip, takes)` function.
- Levels from loud to soft: final, heavy, normal, light, quiet, ui, soft, bed. The build complains about: wrong loudness, peak, mono loss, audible seam, late start, weak hit, cut end, dull, lost on a phone speaker.
- In the game: `SoundKit.play("slash_light", part)`; takes come from a shuffled bag, a wind-up is started earlier or skipped (`fromHit`). Which sound belongs to which fight effect: `roblox/vfx-kit/tools/combat_sounds.py`.
- Order for new ones: recipe -> `build` until no complaint -> look at the spectrogram beside the old one -> listening model (`hear`) -> only then a film. The audio files stay out of the repo.
**"Rework the sounds of this pack":** a pack with sounds from other games is only a list of ROLES (which moments need a sound, how long, how loud). Every sound is built new from free recordings; nothing of the pack goes into the result.

## Whole games (many sounds at once)
1. Read the code first: list every call of a sound, every attack with its warning, steps, waves and length. 2. Give every creature its own material and never let two share the loudest layer. 3. One file per attack with a `lead` (second of the hit), so the game starts it at `warning - lead` and stops it on cancel. 4. Things that repeat several times a second become a loop. 5. After building: similarity of all pairs, then `hear` over all files and look for animal, knock, doorbell, coin, siren, car. 6. Put groups on sound sheets (Roblox `PlaybackRegion`) because uploads are limited. 7. Show it with the real pictures of the game.

**One creature, one sheet (27.12.2026):** all voices, paws and claws of a boss in one `.ogg` (45 pieces, 55 s, 400 KB). A small module starts pieces by the clock of the move (squeezed when the warning is short) and paws by the real floor contact. Mouth sounds follow the head. When a move is cut, turn down over .15 s instead of stopping (no click). Check: print start, piece, loudness of every sound and mix the film from this list, then picture and game are the same.
