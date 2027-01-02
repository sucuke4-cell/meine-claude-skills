# Shadow aura: two drafts, waiting for the user's choice (2027-01-02)
Why: levels rare and epic were nearly the same size (2 and 3 %), and the shadow still used the flat puffs the user had refused for fire ("viel zu sehr Cartoon"). **Nothing is built into the kit yet.**
- **A ink** (`shadowA`): heavy rolling ink, black clearly wider than the violet. **B tendrils** (`shadowB`): 2 to 9 tendrils out of the back whip in a closed loop, ink at their roots.
- Cover of the picture rare .. secret: today 2 3 4 5 7 %, A 14 20 25 31 37 %, B 5 8 12 20 25 %. Alive at secret, PC / phone: today 263 / 148, A 109 / 60, B 110 / 77. White 0 %.
- Run: `mkdir -p W/tex; ink3d.py ink W/tex/new_flip_ink1_4x4.png --seed 1; ... ink2 --seed 1 --mirror; ... ink3 --seed 2; ink3d.py arm W/tex/new_flip_arm1_4x4.png --seed 1 --n 96; ... arm2 --seed 2 --n 96; board.py W; sides.py W out.jpg shadowA:legendary shadowB:legendary`

## What was learned
1. **Light from behind makes black visible:** thin smoke lets light through and glows, thick smoke is black (`picture`). White = light in the sheet, the emitter gives the colour, LightEmission 0.
2. The same bright line all round is a neon outline and looks like a cartoon. Light only from above left.
3. Black at night needs a violet haze behind it; the black layer is the same ink in `dk`, bigger and further back.
4. **Look from behind.** A picture turned on the screen (`Rotation` = lean) points the wrong way as soon as the camera is behind the figure. `Orientation=2` and an attachment whose up axis points along the flame (`lie`) is right from every side. The finished fire had this fault, repaired.
5. A running loop on one particle: life = 2 loops, rate = 1 per loop, equal Lifetime, then both copies show the same picture and the change is not seen. The preview used to shift births at random: repaired in `player.js`.
6. Finer grid (`--n 88`) turned the ink into cauliflower, 72 flows better. Tendrils need 96 for clean edges.
When it is built in: `fx:Emit()` at the start for the tendrils (rate below 1), pictures ink1-3 and arm1-2 into `textures/`, phone and day check, Luau for five levels.
