# Aura and breath recipes (2026-12-28; our own code and pictures, technique learned from about 100 effects and 8 real Studio pictures)

## Build one in a minute
```json
{"name": "MyAura", "color": "#ff7a18", "dark": "#3a0800", "phone": false,
 "blocks": [{"block": "rim", "style": "fire", "level": "mythic"}]}
```
`style`: fire, shadow (black ink), tendrils (out of the back), storm, star, frost, holy. `level`: rare, epic, legendary, mythic, secret. `"phone": true` = half the pieces, each a little larger.
```bash
python3 $T/vfx_recipe.py my.json my_model.json --tex tex && python3 $T/aura_check.py my_model.json tex sheet.jpg
node $T/preview/play.mjs my_model.json tex out "r=4.6&at=0,3.1,0&studio=1" 1.7
```
`studio=1` = the honest view: colours add up and burn to white as in the real Studio (tuned on 8 Studio pictures). **Always judge brightness there**, the normal view is too kind.
Measured, final values (night, level secret, PC / phone particles alive): fire 254 / 143, shadow 263 / 148, storm 87 / 51, star 260 / 146, frost 274 / 154, holy 174 / 99. Burnt to white 0 to 2 %, figure covered 3 to 10 %. Six auras checked value by value as Luau. Not seen in Studio or on a phone yet.

**Fire and frost are new since 2027-01-02** (user: "feuer passt", "Eis 1 Gletscher"): fire = flames out of a 3D gas simulation, frost = glacier blocks. `"look": "puff"` brings the round clouds back. Alive PC / phone at secret: fire 126 / 72, frost 149 / 99. Outlines of all six styles differ on every level. Frost by day 32 to 38 % in `aura_check.py` and clearly visible all the same: more only came with a dark outline, and that looks like a cartoon. Another colour than orange: the white gas pictures are used by themselves; ice in far colours gets a tint and turns darker.
**Shadow is new too and has a sister `tendrils`** (2027-01-02, user: "Beide", ink a little smaller): alive PC / phone at secret 109 / 60 and 110 / 77. Tendrils need `fx:Emit()` at the start.
**Look at every aura from the front, the side and from behind** (`tools/preview/aura_sides.py`): the player sees his own figure from behind. Leaning pictures need `Orientation=2` and `lie(direction)`, never only `Rotation`.
Luau for these: `vfx_to_luau.py model.json rim_X.luau --name rim_X --pictures` (picture ids come from one module `Pictures`).

## Why it looks good
1. **Many small pieces, not a few big ones.** A piece is about as large as the limb is thick. Big soft clouds look like fog and burn to white where they overlap.
2. **Behind the body.** Big layers get `ZOffset` about -2, so the player stays visible; only thin things (sparks, one arc) may pass in front.
3. **Pieces by skin.** The rate follows the surface of the limb, otherwise the head is a torch and the torso is bare.
4. **It sticks while running:** `LockedToPart` for the flame, not for sparks and embers (they stay behind and show speed).
5. **Two layers make the look:** a dark or deep one outside and larger, a hot one inside and smaller. The hue turns with the heat (orange fire: yellow inside, red outside), it does not only get lighter.
6. **Three colours and one accent.** More colours = mud.
7. **A dark aura needs a bright second flame,** otherwise it is invisible at night.
8. **A higher level gets a new layer,** not only more of the same: rare flame, epic drifting motes, legendary accent, mythic taller flames, secret floor light and rays. Always look at the LOWEST level too: it is what most players own.
9. **Lines want a low rate, flames a high one.** Twenty lightning pieces at once are a ball of wool.

## How a material behaves (say it with movement, not only with colour)
| Material | Arrives | Moves | Ends |
|---|---|---|---|
| Fire | swells out of a point | rolls upwards, tears | cools: yellow, orange, red, smoke |
| Lightning | is there at once, does not travel | changes between 4 and 5 shapes, each held an uneven 2 to 6 frames of 1/24 s (see anime-effekte.md), big bends with small teeth | off, thin afterglow |
| Ice | grows, then stops | cold air sinks and creeps over the floor | breaks or stays as frost |
| Water | arcs with weight | falls, splashes, runs flat | drops, wet floor |
| Shadow | pulls the light in | creeps inward and upward, slow | sucks itself together |
| Holy | comes from above | calm, slow, straight | fades evenly |
| Stars | shimmer | drift slowly, never rise like fire | go out one by one |

## Breath attack (`FireBreath`, `FrostBreath`, `StormBreath`; logic in `roblox/vfx-kit/src/VfxKit/Breath.luau`)
`VfxKit.play("FireBreath", {character = c, target = pos})`; `color`, `accent`, `scale` change it. An Attachment called `Mouth` is followed, without it the front of the head. `job.data.open` (0 to 1) tells how far a jaw opens.
Clock: charge 0.7 s (sparks pulled in, light grows) -> 0.12 s quiet -> blast 1.4 s -> it runs dry from the mouth on -> gone at 3.4 s.
- Fire and frost fly, so the ground answers only when the stream arrives. Lightning is at the target in the same frame.
- Narrow and hot at the mouth, wide and cool at the end. The heart is the smallest layer.
- Light that breathes slowly, no strobe: while the lightning burns, the number of arcs stays even.
- Lightning = few BIG bends plus small teeth (`Lightning.strike`), a thin pale core and a soft coloured edge (`soft_band`). Only teeth look like a fuzzy laser, a hard edge looks like tape.
- Phone: half the particles, one side strand instead of four, fewer kinks, but the coloured edge stays, otherwise lightning is white by day.
Film it: `PICS=1 python3 tools/preview/record_effect.py FireBreath <luau> rec.js 2 tools/preview/directors/breath.js`, then `tools/cine/render.mjs`. (`DAY=1` = day, quality 1 = phone.)

## Too bright: what helps, in this order
1. Big layers: `LightEmission` 1 -> .15 to .35. They then cover instead of adding up. (`vfx_recipe.py` does this by itself for big loop layers, `"calm": false` switches it off.)
2. Fewer pieces on top of each other, smaller pieces. 3. A darker colour with more saturation. 4. Only then `Brightness`.
Bright and additive stay only thin things: sparks, arcs, glints. A picture on a black background needs `LightEmission` 1, otherwise black squares appear: give it real transparency instead.

## Pictures: fault -> repair (`python3 $T/picture_check.py <png>...`)
| Seen | Reason | Repair |
|---|---|---|
| Straight edge or a corner in the effect | shape touches the border of its frame | leave 6 % empty on every side |
| Dirty grey instead of colour | grey tones inside a picture that gets tinted | white shape, softness only in the transparency |
| It pops | the last frame is still full | the last 3 of 16 frames dissolve, torn from inside |
| Loop jumps | last frame does not fit the first | whole turns only, or cross-fade |
| Looks like a cotton ball | soft round blobs | hard torn edge, holes, small islands |
| All pieces look the same | one picture, no turning | random `Rotation`, `RotSpeed` both ways, or 4 variants |

## Traps in Roblox
- `Squash` and `VelocityParallel`: the LEFT side of a picture lies along the flight, so long sparks need `Rotation` -90.
- Particles that lie flat (`VelocityPerpendicular`) do not go together with `LockedToPart`.
- A copied emitter may keep its picture in `TextureContent` while `Texture` is empty: read both.
- Particles do not draw inside a ViewportFrame. Highlights are limited in number: never one per player aura.
- `FlipbookMode` OneShot plays once over the life of a piece, so life times decide the speed of a flame.
