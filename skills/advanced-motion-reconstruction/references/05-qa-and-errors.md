# 5. Quality checks and known errors
Measure, then look. Never invent a percentage.

| Check | Script | Target |
|---|---|---|
| planted foot sliding, % of body height | `feet.py`, `kicklock.py` | < 1 % |
| floor penetration | `feet.py` | 0 |
| biggest turn change frame to frame | `smoothness.py` | only at real hits |
| picture offset per part (local registration against the video) | `qa_kick.py` | report median and p90 |
| loop seam | `mvloops.py` | same size as a normal frame step |
| export round trip | `export_rbx.check` | < 1e-6 |
| video beside video, 100 / 50 / 25 % | `kickvid.py ... cmp` | watched, not assumed |

**Limits of the picture offset:** hidden parts give no value, a search radius caps it, same colours can match wrongly. Always give the share of parts that were measured.

| Symptom | Cause | Cure |
|---|---|---|
| figure too big / small, cost jumps | depth lost | `rescale()` |
| leg jumps front to back in 1 frame | L/R swap, or R6 leg that left the joint | swap test, allow translation |
| knee flips | leg nearly straight | averaged pole vector |
| head spins | round head, no features | yaw from nose/eyes |
| kick looks soft | smoothing too wide | quadratic kernel, sigma <= 1.5 frames |
| kick leg pulled down | stance window too early | start it at the real contact |
| picture shows an old state | file not rewritten yet | new file name, check the time |

**Speed (4 CPU cores, no GPU):** fit 2-3 s per frame and rig, so 1 s of 60 fps video = about 2.5 min on one core. Test on 60 frames first. One process per core with BLAS/numba threads = 1. Save every 20 frames.
