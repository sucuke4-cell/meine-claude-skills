---
name: interiors
description: "Furnished rooms in one call for the user's three.js story videos (room_kit.buildRoom): kitchen, bedroom, classroom, throne hall, tavern, cave and living room with real multi-part furniture (fireplace with fire, bookshelves full of books, window with curtains and rod, paintings, plants, candles, chandelier, throne, banners, stove, cupboard with plates, tables, chairs, benches, barrels), a patterned rug, warm practical lights and named anchors (door, seat, table, fire, bed, throne). Use whenever a scene plays indoors, and when rooms look empty or boxy."
---

# Interiors

```js
import { buildRoom } from '../../shared/room_kit.js';
const R = buildRoom('tavern'); R.group.position.set(2400, 0, 0); scene.add(R.group);
// every frame: R.update(t)   (fire + candle flicker)
put(hero, 2400 + R.anchors.table.x, R.anchors.table.z, 0);
```
- **Kinds:** kitchen · bedroom · classroom · throne · tavern · cave · living. Size via `{w, d, h}`.
- **Placement:** build interiors far away from exteriors (x 2400+) and use `finish(…, { inside: true })`.
- **Lighting:** warm practicals are included. In dark rooms add the night lift (mood `whisper` / `night`).
- **Extending:** add your own furniture with the exported builders, or new ones following the object-craft rules.
- **Test:** `episodes/_rooms` (one room per second).

## Night windows as real mirrors + "no reflection" trick (aboard_full, 2026-11-30)
- At night a window is a mirror. Use `Reflector` from `three/addons/objects/Reflector.js` as the glass between frame bars: `new Reflector(new THREE.PlaneGeometry(w, h), { textureWidth: 1280, textureHeight: 192, color: 0x8a92a0, clipBias: 0.003 })`. A texture under ~1000 px wide looks blocky. Keep `mirror.visible = false` when the room is not on screen (it renders the scene a second time).
- **Someone without a reflection** (ghost, copy, vampire, twist ending): `camera.layers.enable(1)` once, then `obj.traverse(c => c.layers.set(1))` for that character. The main camera still sees them, but the Reflector's own camera only sees layer 0. Set them back with `layers.set(0)` in shots where they should reflect normally.
- Best framing for the reveal: behind the people, slightly to the side, so the camera sees the backs of the real people AND their faces in the glass. A missing face then reads at once. A red "?" sticker at the mirrored spot (x mirrored across the glass plane) makes it unmissable.
- **Seats face +z → the camera must stand IN FRONT of a row** (between that row's cushion and the next row's backrest), otherwise every shot shows the back of a seat. In a cabin/cinema/bus with rows, check this first in every interior shot.
- Separate interior sets far away (`IN = v3(3000, 0, 0)`) keep the exterior world out of frame. Close every corner without coplanar faces (end walls 0.24 narrower than the room, frame bars 0.01 thinner than the posts); glitch_check catches the rest.

## Kids + room_kit furniture (gifts1 / pets1, 2026-12-03)
- room_kit tables/chairs are scaled for ADULT avatars (kitchen table top ≈ 1.25 m). A kid (scale ≈ 0.3) sitting there disappears behind the table, and a coffee table in the middle of 'living' blocks every low shot.
- Hide them by position (`room.group.children` with x/z of the table/chairs) and give kids a low stool / the rug / a window seat; adults an armchair. Check the first still of every sitting kid.

## Lessons from the trend batch (2026-12-04)
- No transparent MeshPhysical glass panes in front of a window shot: it reflects the sky and washes the whole bay white (pink1). Use no pane.
- Mullions/bars right in front of where a character stands = a bar across the face. Keep only the outer frame, place people between bars.
- A screen that shows a live picture (jumbotron, TV, phone): second PerspectiveCamera → `WebGLRenderTarget` → screen `MeshBasicMaterial({ map:
  RT.texture, toneMapped:false })`; hide the screen while rendering the RT. Turn the screen face towards the camera (kisscam1: a side face stayed black).
- Arena / hall wides in 9:16: shoot from high in one stand towards the far stand, not from court level (court level = black void above).
