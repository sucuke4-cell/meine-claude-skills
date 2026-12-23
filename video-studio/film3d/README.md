# film3d — animated-film look with Blender Cycles (free)

First used for **voice1**. Real light (path tracing), real faces (expressions + mouth shapes), strand hair, cloth, wet streets. No blocks.

```bash
bash setup.sh                                            # once per session
$FILM3D_WORK/bv/bin/python shots_voice1.py eli 0.6667 1 56   # shot, size (1 = 1080x1920), hair amount, samples
```
| File | What |
|---|---|
| `char_kit.py` | character from the CC0 "stylized body": sculpt, proportions, rig, face keys (jaw smile frown oo ee press browInUp browOutUp browDown blink wide squint …), eyes, teeth, brows, lashes, hair, garments |
| `cast_voice1.py` | Eli and Mom |
| `set_voice1.py` | hall, stairs, slatted cupboard, porch, street, neighbour house, rain, clouds, puddles |
| `shots_voice1.py` | the approved preview shots (camera + light per shot) |
| `film_tools.py`, `post.py` | camera/lights/render, and bloom, vignette, grain, peephole glass |
| `film_voice1.py`, `f.sh` | animated shots: set + locked camera + `anim(t)`; renders plate + moving box |
| `film_cut.py` | in-betweens to 24 fps, film finish, rain, captions, mp4 with sound |
| `test_cast.py` | quick character sheet: `test_cast.py eli .4 front,fear,blink,full` |

Lessons
- Test at size 0.35–0.4 and 24 samples (15–30 s per picture); only final stills go bigger.
- Never put more than 2 renders side by side on 4 cores.
- The peephole must look DOWN: the doormat is a story clue and has to be in the picture.
- Last shot: camera on the +y side of the cupboard; the front door is visible past the wall edge only with the camera at x ≈ 0.63.
- Licences: Blender Studio human base meshes (CC0), Poly Haven (CC0).
