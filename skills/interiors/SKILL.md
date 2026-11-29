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
