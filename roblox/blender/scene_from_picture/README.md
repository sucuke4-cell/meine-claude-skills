# Scenes and stud models in Blender (own work, bpy without a window)
- `kit3.py` small parts: box, stick, lathe, blob, materials, lamps, camera, CPU render. `post3.py` glow and colours: `python post3.py in.exr out.jpg W H [bloom=.35 sat=1.05 con=1.05]` (numpy, scipy, Pillow, ffmpeg)
- `witch_corner.py <orig|oben|nah> <scale> <samples>`: the witch corner of Rain Catcher rebuilt from ONE screenshot. Every place comes from `TiltCamera` in `skills/bild-zu-3d/kit/scene_camera.py`.
- `stud_frog.py <angle> <pixels> <samples>`: a pet in stud style (whole studs, own stud tile made with numbers).
Output folder: environment variable `OUT`. Example: `OUT=/tmp/x <bpy python> witch_corner.py orig 0.67 20` (about 12 s on 4 cores).
