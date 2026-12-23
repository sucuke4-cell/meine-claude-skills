# Working method for shots (from the user's Film-Atelier package, checked and shortened 2026-12-23)

The package rebuilds seven shots of three foreign films in Blender/C#. We use the METHOD, never those scenes or figures.

## One line per shot before building
From-to picture | what the figure expects, notices, what changes | front, middle, far | start pose, wind-up, contact, overshoot, rest, late parts | light | sound | what must be true to accept it.

## Real cut or flash?
Look at pictures F-3, F-1, F, F+1, F+3, F+8. If F+3 shows the old outline again, it was a flash or an impact frame, not a cut.

## Camera
- Wrong size relation between front and back: move the camera. Right relation, wrong crop: change the lens.
- Distance = f_px * width / width_in_picture, with f_px = W / (2 tan(angle/2)).
- Compare at 0, 25, 50, 75, 100 % of the shot. Never blend a camera across a cut.
- Fix the set and camera first, then the figure. Never tune both at once.

## Movement
- Large steps between pictures = fast. Contact comes in with speed (u squared), the give-back has its own short curve. Not the same S-curve on every joint.
- Pattern for 36 pictures at 60 fps: 0-7 weight on one foot, 8-12 shoulders turn away, 13-19 hand speeds up, 20 contact, 21-24 gives way, 25-31 shoulder comes back, 32-35 cloth and hair run out.
- Blink: upper lid does the work. Shock: hold, eyes open, then neck and shoulders.
- Grip: before contact the hand leads, during contact the thing follows the hand, at release it keeps place and speed.
- Three key poses must be readable as black shapes. Correct the line of the body before adding effects.

## Material start values (roughness)
Metal 0.25-0.45, cloth 0.65-0.9, glazed ceramic 0.16-0.3. Check the picture in grey: face, clothes and background need three different values.

## Accept only after
Silent once, with sound once, at quarter speed once, then single pictures at start, turn, contact, recovery, both sides of every cut and end.
