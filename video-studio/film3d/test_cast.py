import os
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from film_tools import *; import cast_voice1 as K, time, bpy
who = sys.argv[1]; q = float(sys.argv[2]) if len(sys.argv) > 2 else .5; O = (os.environ.get('FILM3D_WORK', '/home/user/v1work') + '/out/')
reset(); t = time.time(); C = getattr(K, who)(q); print('build', round(time.time() - t, 1)); world((.30, .33, .40), .6)
import numpy as np
h = C.G([[0, -.05, 1.46]])[0]; H = float(C.G([[0, 0, 1.613]])[0][2]); print('height', H)
light('AREA', (h[0] - .9, h[1] - 1.1, h[2] + .7), h, 22, (1, .86, .7), .5); light('AREA', (h[0] + 1, h[1] + .9, h[2] + .6), h, 26, (.6, .75, 1), .5)
fl = K.new_mesh('floor', [(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [(0, 1, 2, 3)], K.mat('fl', (.25, .23, .22, 1), coord='Object'))
C.arm.pose.bones['head'].rotation_mode = 'XYZ'
views = sys.argv[3].split(',') if len(sys.argv) > 3 else ['front', 'q', 'full']
for v in views:
    if v == 'front': C.set_face(); C.look((0, -3, h[2])); camera((0, h[1] - 1.05, h[2]), h, 75); render(O + f'{who}_front.png', 640, 760, 16)
    if v == 'q': C.set_face(smile=.9, squint=.25, jaw=.25, browOutUp=.3); C.look((.3, -3, h[2])); camera((.72, h[1] - .78, h[2] + .02), h, 75); render(O + f'{who}_q.png', 640, 760, 16)
    if v == 'fear': C.set_face(wide=1, browInUp=1, jaw=.35, frown=.4, browOutUp=.3); C.look((.3, -3, h[2])); camera((-.4, h[1] - .95, h[2] + .02), h, 75); render(O + f'{who}_fear.png', 640, 760, 16)
    if v == 'blink': C.set_face(blink=1, smile=.5); C.look((0, -3, h[2])); camera((-.2, h[1] - .95, h[2] + .02), h, 75); render(O + f'{who}_blink.png', 640, 760, 16)
    if v == 'side': C.set_face(); C.look((0, -3, h[2])); camera((1.05, h[1], h[2]), h, 75); render(O + f'{who}_side.png', 640, 760, 16)
    if v == 'full': C.set_face(smile=.3); C.look((0, -3, h[2])); camera((.9, -3.0, H * .62), (0, 0, H * .5), 45); render(O + f'{who}_full.png', 640, 1000, 16)
