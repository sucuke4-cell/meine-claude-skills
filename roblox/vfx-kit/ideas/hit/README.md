# A hit that does not blind: how it was found
**Done and built in (user: "Passt"):** block `hit` in `tools/vfx_recipe.py`, `treffer_fertig.jpg`. PC 114 to 137 layers, at most 213 to 282 particles alive; phone 67 to 75 layers, 108 to 142 alive, 19 to 21 pictures. White at most: night 8 %, day 13 % (limit 15). The draft scripts are gone, the block holds everything; numbers below are from the drafts.
**Round 2 (`proto.py`, `treffer_runde2.jpg`).** Round 1 (`proto_round1.py`, below) was refused: "viel zu wenig vfx und viel zu einfach". Now 114 to 137 layers from 27 to 33 pictures, in acts: pulled in (.24 s) -> contact -> first burst with three leaning rings -> .30 s later a second, higher burst out of the floor -> after-shocks. Own shapes per element: lightning that shoots out and climbs; tongues of fire, molten floor, embers; two waves of glacier blocks, splinters, snow.
- Flat star with a hard edge = cartoon: needles of light and dark instead. `nova_ink` shows a jagged comic rim **by day**: `blast_smoke` in dark instead. Always look by day.
- `flip_lash`, `flip_lick`, `flip_coldair` lie on their side: `Rotation` 90 when they stand along a direction.
- White: at night 9 % magic, 1.5 % fire and ice; by day up to 17 % in magic and fire for 3 to 5 frames (the floor there is pale itself). Flashes: 2 per second at most, allowed 3.
- Light on the floor: `LightEmission` .25 to .45 in the rings, else it adds up to white on a pale floor by day.

## Round 1
`python3 proto.py recipe.json model.json --tex folder`, block `hit`, `"element"`: `fire`, `ice` or nothing (magic in any colour). Pictures: `treffer_neu.jpg`, `vergleich.jpg` (old above).
Why the old `burst` was white: about ten additive layers over each other. Seen close, 35 % (plain) and 44 % (ice) of the picture were pure white, for 6 and 9 frames. New: 1.3 %, never over 15 %.
- **Order:** two frames of a small light with needles -> real matter (smoke and fire computed in 3D, blocks of ice) -> cracks and dust stay. Two thin pressure rings are lines, not light.
- **Matter is laid on normally, not additive.** Only the contact, the sparks and the thin lines glow.
- **The one who is hit stays visible:** big clouds lie fully behind the body (`ZOffset` -2.6), only two small ones in front (+1.6). Close to 0 a flat picture cuts through head and shoulder as a hard wedge.
- Clouds of unequal size and speed, else it is a wreath.
