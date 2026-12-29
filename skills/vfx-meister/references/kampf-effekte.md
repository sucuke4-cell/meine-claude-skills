# Fight effects with sound (2026-12-29)
115 own effects: 96 single ones (`roblox/vfx-kit/tools/combat_set.py`) and 19 moves (`combat_moves.py`). Learned from a pack with 92 effects (private, no licence): only what it does, never its pictures or values. Pictures `combat_textures.py`, sounds `combat_sounds.py`, Roblox module `combat_luau.py`.

## Make a new one of the same quality
1. **Say the job in one sentence:** who hits, with what, from where, how heavy. Look for the nearest of the 115 and start there.
2. **Three tones of one colour:** nearly white in the thin core, the colour in the shape, a dark one behind it. The dark one makes the shape readable by day.
3. **Order of a hit:** sign (thin, 2 frames) -> shape (the slash, claw, needle) -> answer of the ground (ring, cracks, dust) -> rest (sparks, smoke). Not everything at once: each step 40 to 90 ms later.
4. **One leading shape.** Everything else is smaller, darker or later. If you squint you must still see WHAT it is.
5. **Slash in front, body free:** the arc lies in front of the figure, glow and dome behind it. The figure stays visible in every frame.
6. **The end counts:** shapes get thinner or tear, they do not just fade. Dust slows down, rises, breaks into holes.
7. **Dust above the floor:** centre of a cloud at least .38 of its size above the ground, otherwise a hard cut line.
8. **Sound belongs to it.** Hit of the sound = first bright frame. Light effect -> short and high, heavy -> slower with an earth layer. An effect that charges gets a sound with a wind-up.

## Heavy pack -> light for phones without looking poor
| Weight | Instead |
|---|---|
| 60 to 300 emitters with a few pieces each | one picture that already holds the detail (claw, crack net, splash crown, flipbook) |
| glow by `Brightness` 50 to 1000 | thin core + coloured shape + dark twin, `Brightness` 1 to 4 |
| ten rings on top of each other | one torn ring that turns, one thin one behind |
| smoke from 80 pieces | 8 to 12 pieces with a 4x4 flipbook |
| long life times | the piece ends when its picture ends |
Goal: at most 80 pieces at once for a hit. `Quality` in the module takes away sparks first, the leading shape last.

## Check before sending
Sheet original above, ours below, same moments · 24 pictures a second through `scripts/flash_check.py` (at most 3 flashes a second) · by day and by night · `tools/smoke/pack_smoke.py` · sound sheet `hear`. Not possible in the cloud: Studio, a real phone, ears.

**Look (user, 2026-12-29):** effects for our games are drawn in our own hand. Photo-like fire and smoke only in games that look realistic. **No fixed model:** see "Every kind of effect" in `lernbuch.md`. `BlastOwn.luau` is one kind (glowing shapes), not the template for all.
