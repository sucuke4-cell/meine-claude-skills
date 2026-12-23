# film_rt - film look in three.js with light baked in Blender
Roblox-style block figures (own design, no logos), real hair strands, living eyes, wet street with mirror image, rain, depth of field.
1. `FILM3D_WORK=<folder> bash film3d/setup.sh` (Blender as Python module + CC0 assets), then in that folder with `bv/bin/python`:
2. `bake_light.py 1024 24` (about 6 min, builds `set_phone1.py`, bakes light) -> `denoise_lm.py` -> `export_set.py`
3. `char_sdf.py ada` / `finn` (figures, 20 s each)
4. `node film_rt/still.mjs film_rt/scene_phone1.html heroes,town,call,slide 1080 1920` (pictures in `<work>/out`), `sheet.sh` = side by side
5. `node film_rt/speed.mjs <page> <shots> 864 1536 3` = real render time
Measured: baked light looks as good as the Cycles picture; 3 workers at 864x1536 = 2.1 s per frame -> 107 s at 24 fps is about 1.5-2.5 h.
Traps: every material with `onBeforeCompile` and numbers per figure needs its own `customProgramCacheKey` (else Ada gets Finn's hair cap over the face); block arms do not reach above the head, so nobody hangs from a rope with both hands: hook the umbrella and hold it with one hand beside the head.

## Second set: fog1 (night/day, real fog)
`export FILM3D_WORK=/home/user/fogwork FILM_SET=fog1` (folder with links to `ph` and `bv`), then `bake_light.py 1024 24` (about 19 min, two light maps per group: night and `_day`), `denoise_lm.py`, `export_set.py`, `char_sdf.py nora`, `char_sdf.py teddy`, `still.mjs film_rt/scene_fog1.html heroes,street,can,ladder,forgotten,name 1080 1920`.
`makeStage({ dry: true, lamps, ground })`: no rain/river, volume fog in `S.fog` (front = where the wall of fog begins, thick, mist, all, clr = clearing around a person, box0/box1 = room without fog), `S.day(true)` = day light, figure shadows on the set, `S.U.uBlob` = soft contact shadow under feet, `actor.pale.value` = ghost look.
Traps: walls seen from inside need normals to the inside or they get the light of the outside; rooms need many more samples (`SPP`).

## Fights without words: `action_kit.js` (2026-12-23, example `episodes/practice1`)
Slow-motion clock, body tracks with nailed feet, comic impact frames from the real figures, bursts, smoke, camera shake. How to use it: skill `wordless-action-film`. Figures `juno` and `brakk` (`char_sdf.py`), stage = the fog1 night street. `foot_check.mjs` works when `film.js` returns the feet while `window.DRY` is set.

## Drawn look and fight poses (2026-12-23)
`anime_look.js` = drawn face, hair locks, stitched clothes, ink edge on top of the `actor.js` figures. `fight_moves.js` = fight poses as words. `action_kit.js` got flames, ink stars, after images, flying cloth, glowing eyes, broken pieces that stay and breathing. Examples: `episodes/drill_*`. Rules: skill `wordless-action-film`.

`motion_check.mjs <episode>` measures every picture without rendering (figures inside each other, jumps, hidden face, camera jerks). Helpers in `action_kit.js`: `spread`, `clear`, `smooth`, `bodies`, `overlap`.
