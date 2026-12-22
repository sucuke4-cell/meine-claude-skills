# film_rt - film look in three.js with light baked in Blender
Roblox-style block figures (own design, no logos), real hair strands, living eyes, wet street with mirror image, rain, depth of field.
1. `FILM3D_WORK=<folder> bash film3d/setup.sh` (Blender as Python module + CC0 assets), then in that folder with `bv/bin/python`:
2. `bake_light.py 1024 24` (about 6 min, builds `set_phone1.py`, bakes light) -> `denoise_lm.py` -> `export_set.py`
3. `char_sdf.py ada` / `finn` (figures, 20 s each)
4. `node film_rt/still.mjs film_rt/scene_phone1.html heroes,town,call,slide 1080 1920` (pictures in `<work>/out`), `sheet.sh` = side by side
5. `node film_rt/speed.mjs <page> <shots> 864 1536 3` = real render time
Measured: baked light looks as good as the Cycles picture; 3 workers at 864x1536 = 2.1 s per frame -> 107 s at 24 fps is about 1.5-2.5 h.
Traps: every material with `onBeforeCompile` and numbers per figure needs its own `customProgramCacheKey` (else Ada gets Finn's hair cap over the face); block arms do not reach above the head, so nobody hangs from a rope with both hands: hook the umbrella and hold it with one hand beside the head.
