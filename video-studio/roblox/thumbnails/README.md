# Rain Catcher thumbnails (Blender Python, Cycles on CPU)
`python rain_boss.py lo out.png` = 640x360 test in about 10 s, `hi` = 1920x1080 in about 3 min. `kit.py`: block hero (pose by limb direction), starter umbrella, drops, sky, lights, render. Needs bpy 5.3 and the private vault (path `VA` in kit.py). `post.py` reads h1..h3.png and writes JPGs plus a phone-size sheet.
Lessons: hide area lights from reflections on water; never stack coplanar stones (black stripes); keep one giant prop fully in frame; turn off compositing when opening an existing .blend.
