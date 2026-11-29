---
name: object-craft
description: "Builds REAL objects instead of plain blocks in the user's three.js story videos: half-timbered houses with jettied upper floors, timber frames, recessed lit windows, shutters, flower boxes, dormers and chimneys; carts with spoked wheels, plank beds and shafts; barrels with staves and iron hoops; crates with braces; market stalls with striped awnings; stone wells, lanterns, fences, arched gates with portcullis, benches, tables, ladders, haystacks, signboards, bread and puffy cartoon clouds — plus cobblestone, stone-wall, roof-tile, plank and plaster textures (prop_kit.js). From a study of a stylised medieval-town story Short (used only as a quality benchmark, never copied). Use whenever a scene needs a building, vehicle, furniture or any named prop, and when the user says things look like blocks, boxes, fake, not real, not recognisable or 'not alive'."
---

# Object Craft — real objects, not blocks

Tool: `video-studio/shared/prop_kit.js` (import into `scene.js`). Test/showcase scene: `episodes/_propshow`.

## What the reference does (benchmark only — don't copy its town, characters or story)
Watched frame by frame (84 s stylised medieval-town short):
- **Houses read as houses from 50 m away**: white plaster + dark timber frame (posts, rails, diagonal braces), upper floor sticks out over the street (jetty), steep tiled roofs with dormers, chimneys that SMOKE, warm-lit windows, shutters, hanging signs.
- **Every vehicle/prop has its identifying detail**: the cart has big spoked wheels with a hub and an iron rim, a plank bed with side rails and shafts; barrels have hoops; the well has individual stones and a little roof; the gate is a stone arch with an iron grille.
- **Surfaces have scale**: cobblestones are individual irregular stones with dark gaps; the town wall has big blocks with mortar; floors are planks.
- **Sky is part of the set**: huge puffy cumulus clouds (white tops, slightly darker bellies), tinted pink for emotional beats.
- Characters can stay blocky — the WORLD around them is what feels rich.

## The rules
1. **A named object is never one box.** Build it from 5–40 parts. If the audience could not name it from its silhouette alone, add the identifying detail (spokes, hoops, beams, awning stripes, chimney).
2. **Depth, not paint.** Windows are recessed (frame bars + glass behind + sill + shutters), doors have a frame, a handle and a step, roofs overhang the walls, upper floors jut out. Flat textures alone look fake up close.
3. **Trim and contrast.** Dark timber on light plaster, white sills, iron hoops on wood, coloured shutters, flower boxes. Every big surface gets 2–3 colour accents.
4. **Texture at the right scale.** Use `TEX.cobble/stoneWall/roofTiles/planks/plaster`; set `repeat` so one stone ≈ 25–40 cm, one wall block ≈ 50–80 cm.
5. **Life on objects.** Chimney smoke (`life_kit.smoke(house.userData.chimneyTop)`), lit windows (`lit`), lantern glow, wheels that turn (`cart.userData.wheels[i].rotation.x = dist / wheelR`), portcullis that rises (`gate.userData.portcullis.position.y`).
6. **Soft edges where light hits.** `rbox()` (rounded box) for tables, counters and stones — the rim light catches the bevel, like the reference's toy look.
7. **Never a solid box in front of glass.** Window/door frames are 4 bars (`frame()`), glass sits behind them — a solid frame box hides the glass (the windows came out black on the first test).
8. **Trim floats 3–6 mm in front of the wall** (no z-fighting), and two crossing trims get different depths. Run `glitch_check.mjs`; the audit lists remaining touching faces (back faces against walls are harmless, visible overlaps are not).

## Builders (all: origin = ground centre, front = +z, metres, deterministic `seed`)
| Builder | Use for | Handy userData |
|---|---|---|
| `timberHouse({w,d,floors,wall,timber,roof,shutters,lit,dormers,flowers,stoneBase,seed})` | any old-town / village house | `chimneyTop`, `height`, `front`, `doorZ` |
| `cart({len,wid,wood,wheelR,sides,load:'hay'|'goods'})` | farm cart, market cart, getaway cart | `wheels`, `wheelR` |
| `wheel(r, spokes)` | carts, mills, wagons | axis = z |
| `barrel({h,r})` · `crate(s)` · `sack()` · `bread()` | docks, markets, cellars, kitchens | |
| `marketStall({w,d,stripe,goods:'veg'|'bread'})` | market squares | |
| `well({r})` · `lantern({wall})` · `fence(len)` · `bench(len)` · `ladder(h)` · `haystack(s)` · `signboard(text)` | streets, farms, squares | `lantern.userData.glass` (emissive) |
| `archGate({w,h,depth,bars})` | castle/town gates, dungeons | `portcullis` |
| `table({w,d,h})` · `chair()` | interiors | |
| `cumulus(seed, size, tint)` | big cartoon sky clouds | noBlock |
| `TEX.*` + `rbox()` + `frame()` | your own new objects | |

## Building a NEW object (when the kit has none)
1. Write down its 3 identifying features (e.g. a boat: pointed hull, ribs/planks, oar locks).
2. Block the silhouette with 3–6 parts, then add one level of detail per part (planks, rims, bolts, trims).
3. Give it 2 materials minimum (main + trim), one texture at real-world scale, and one moving or glowing piece if it fits the story.
4. Add it to `prop_kit.js` with a seed and a one-line comment so the next episode can reuse it.
5. Check a close-up still AND a 20 m still — it must read in both.

## Checklist before a render
- [ ] No named prop is a single box or a single cylinder.
- [ ] Houses: timber/trim, recessed lit windows, roof overhang, chimney (+ smoke), door with frame.
- [ ] Vehicles: real wheels (spokes/hub/rim), wheels roll with the movement.
- [ ] Ground and walls textured at the right scale (stones, planks, blocks — not flat colour).
- [ ] Sky has big clouds; tint them for mood beats.
- [ ] glitch_check: no visible z-fighting on the new props.

Related skills: `fine-details` (hair, grass, surface textures, grade), `big-worlds` (town layout around the hero set), `living-worlds` (birds, smoke, people), `glitch-guard`.
