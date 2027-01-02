# Shadow auras: ink and tendrils (built into the kit 2027-01-02)
The user chose both: "Beide aber mach A aura bissien kleiner weil ist zu groß". The pictures here with A and B are the drafts, `fertig_stufen.jpg` is the final state.
- **ink** = `"style": "shadow"`, **tendrils** = `"style": "tendrils"` in `tools/vfx_recipe.py` (`rim_shadow`). `"look": "puff"` brings the old clouds of shadow back.
- Pictures: `tools/shadow_textures.py <folder>`. View from the front, the side and behind: `tools/preview/aura_sides.py out.jpg shadow:legendary tendrils:secret`.
- Ink is .78 of the draft's size (edge pieces .87, they must still reach past the arm). Cover from behind, rare .. secret: draft 14 20 25 31 37 %, now 9 12 16 20 23 %; tendrils 5 7 12 19 24 %. Alive at secret, PC / phone: ink 109 / 60, tendrils 110 / 77.
- Not seen in Studio or on a phone. Five pictures are not uploaded yet.

## What was learned
1. **Light from behind makes black visible:** thin smoke lets light through and glows, thick smoke is black (`picture`). White = light in the sheet, the emitter gives the colour, LightEmission 0.
2. The same bright line all round is a neon outline and looks like a cartoon. Light only from above left.
3. Black at night needs a violet haze behind it; the black layer is the same ink in `dk`, bigger and further back.
4. **Look from behind.** A picture turned on the screen (`Rotation` = lean) points the wrong way as soon as the camera is behind the figure. `Orientation=2` and an attachment whose up axis points along the flame (`lie`) is right from every side. The finished fire had this fault, repaired.
5. A running loop on one particle: life = 2 loops, rate = 1 per loop, equal Lifetime, then both copies show the same picture and the change is not seen. The preview used to shift births at random: repaired in `player.js`.
6. Finer grid (`--n 88`) turned the ink into cauliflower, 72 flows better. Tendrils need 96 for clean edges.
7. The tendrils need `fx:Emit()` at the start: one birth a round means 1.3 s of waiting otherwise.
8. Light and roots that stand 1 stud behind the body float beside it in the side view: keep them within half a stud, ZOffset does the rest.
