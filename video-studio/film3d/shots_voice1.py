import os
import sys, math, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from film_tools import *; from mathutils import Vector
import cast_voice1 as K, set_voice1 as H, post, bpy
from char_kit import lin
O = (os.environ.get('FILM3D_WORK', '/home/user/v1work') + '/out/'); which = sys.argv[1]; SC = float(sys.argv[2]) if len(sys.argv) > 2 else .5; Q = float(sys.argv[3]) if len(sys.argv) > 3 else .4; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 24
def go(name, **kw):
    e = kw.pop('exposure', 0.); look = kw.pop('look', 'AgX - Medium High Contrast'); render(O + name + '_raw.png', int(1080 * SC), int(1920 * SC), SPP, look, e); post.finish(O + name + '_raw.png', O + name + '.jpg', **kw)
def inside(lamp=48, moon=1., fill=9):
    reset(); S = H.M(); m = H.materials(); H.hall(m, S); H.dress_hall(m, S, lamp); world((.016, .026, .052), 1.)
    light('AREA', (H.DX, -1.3, 3.4), (H.DX, 1.6, .2), 260 * moon, (.42, .60, 1), .8, 'moon'); light('AREA', (1.05, 4.2, 4.6), (1.0, 2.2, 1.2), 16 * moon, (.40, .56, 1), .8, 'upstairs'); light('AREA', (0, 5.4, 2.3), (0, 1.5, .8), fill, (.55, .68, 1), 1.4, 'fill'); return S, m
def outside(lamp=1500):
    reset(); S = H.M(); m = H.materials(); H.wet(m.path); H.wet(m.road); H.porch(m, S); H.street(m, S); H.night(1.); light('SUN', (0, 0, 10), (3.0, 5.2, 0), .55, (.50, .66, 1), .03, 'moon'); return S, m
def arms_down(C, a=17, elbow=8):
    for s, q in (('L', 1), ('R', -1)): C.rot(f'upper.{s}', y=a * q, x=2); C.rot(f'fore.{s}', x=-elbow, y=4 * q); C.curl(s, 22, 14)
def face_pt(C): bpy.context.view_layer.update(); return C.arm.matrix_world @ C.arm.pose.bones['head'].matrix @ C.arm.data.bones['head'].matrix_local.inverted() @ Vector(C.G([[0, -.10, 1.455]])[0])
def rain_out(near=True, seed=1):
    k = lambda p: p[1] < -2.35 or p[2] > 3.3 + .4 * p[1]
    H.rain('rainm', (-7, -13, -.6), (7, -2.3, 9), 15000, seed, ln=.17, r=.0007, st=.55, keep=k); H.rain('rainf', (-16, -30, -.6), (16, -13, 12), 14000, seed + 1, ln=.22, r=.0013, st=.5)
if which == 'hall':
    S, m = inside(); camera((-.28, 5.15, 1.30), (.12, 0, 1.22), 26); go('hall', exposure=.75)
if which == 'house':
    S, m = outside(); H.house_shell(m, S); H.hall(m, S); H.street_lamp(m, -4.4, -9.4, 900); H.bare_tree(m, 5.0, -4.4, 8, 3); H.bare_tree(m, -5.6, 2.5, 9.5, 5); H.grass_blades(m, (-7, -9), (7, -2.6), 60000)
    light('POINT', (H.DX, 1.6, 2.2), energy=70, color=(1, .62, .30), size=.1); light('POINT', (.55, -.62, 2.42), energy=22, color=(1, .66, .36), size=.05, name='porchl'); rain_out()
    camera((1.9, -13.6, .35), (.18, 0, 2.95), 31); go('house', exposure=.85, bloom=.7)
if which == 'eli':
    S, m = inside(lamp=60, fill=2); C = K.eli(Q); arms_down(C); C.arm.location = (-.15, 1.85, .012); C.arm.rotation_euler = (0, 0, math.radians(-16)); C.rot('head', z=12, x=-1, y=5); C.rot('chest', z=5, x=2); C.rot('shoulder.L', y=-5); C.rot('shoulder.R', y=5); C.set_face(browInUp=.70, browOutUp=.25, wide=.85, frown=.30, jaw=.16); p = face_pt(C); C.look((.50, .0, 1.24))
    light('AREA', (.85, .75, 1.85), p, 3.2, (.42, .60, 1), .30, 'moonface'); light('AREA', (-.95, 1.25, 1.42), p, 11, (1, .66, .38), .22, 'lampface'); light('AREA', (.55, 2.9, 2.1), p, 5, (.42, .60, 1), .25, 'rim'); camera((.16, .78, p.z - .05), (p.x + .03, p.y, p.z - .085), 47, p, 2.0); go('eli', exposure=.40, bloom=.25)
if which == 'mom':
    S, m = inside(lamp=60, fill=5); C = K.mom(Q); arms_down(C, 16); C.arm.location = (-.18, 1.35, .012); C.arm.rotation_euler = (0, 0, math.radians(168)); C.rot('head', z=-12, x=3, y=-5); C.set_face(smile=.70, squint=.24, browInUp=.30, browOutUp=.15); p = face_pt(C); C.look((-.02, 2.9, 1.42))
    light('AREA', (-.95, 2.4, 1.7), p, 13, (1, .68, .40), .30, 'lampface'); light('AREA', (.55, .45, 2.2), p, 18, (.45, .62, 1), .3, 'rim'); light('AREA', (.6, 2.6, 1.6), p, 3, (.55, .70, 1), .5, 'soft'); camera((.05, 2.62, p.z - .04), (p.x, p.y, p.z - .105), 47, p, 2.2); go('mom', exposure=.38, bloom=.25)
if which == 'peep':
    S, m = outside(); H.night(.45); H.neighbour(m, S); H.street_lamp(m, -2.6, -9.6, 2600); H.house_shell(m, S, name='o'); light('POINT', (.40, -.80, 2.45), energy=30, color=(1, .68, .38), size=.05, name='porchl'); rain_out(seed=4)
    for o in bpy.data.objects:
        if o.name.startswith('owall') or o.name.startswith('owf'): pass
    c = camera((H.DX, -.24, 1.32), (H.DX, -1.75, .30), 20); d = c.data; d.type = 'PANO'; d.panorama_type = 'FISHEYE_EQUISOLID'; d.fisheye_lens = 8.6; d.fisheye_fov = math.radians(178); d.sensor_width = 20.25; d.sensor_height = 36; d.sensor_fit = 'VERTICAL'
    go('peep', exposure=.75, bloom=.6, vig=0, peep=lambda a, x, y: post.peephole(a, x, y))
if which == 'last':
    S, m = inside(lamp=5, fill=0, moon=.3); C = K.eli(Q); arms_down(C); C.arm.location = (.915, 3.43, 0); C.arm.rotation_euler = (0, 0, math.radians(188)); C.rot('head', z=-14, x=-2); C.set_face(wide=.8, browInUp=1, browOutUp=.3); p = face_pt(C); C.look((-1.0, 3.62, 1.12)); print('eye', p)
    S.turn.rotation_euler = (0, math.radians(38), 0); S.lever.rotation_euler = (0, math.radians(-14), 0)
    sp = light('SPOT', (.40, 5.2, 1.55), (p.x, p.y, p.z), 90, (.62, .76, 1), .05, 'eyes', spot_size=.42, spot_blend=.9); light('SPOT', (H.DX - .5, -2.6, 2.9), (H.DX + .5, 2.6, .3), 2600, (1, .88, .70), .10, 'headlights', spot_size=1.0, spot_blend=.5); light('AREA', (-.75, 1.5, 2.2), (.25, .0, 1.0), 9, (1, .74, .48), .3, 'doorfill'); light('AREA', (H.DX, -.30, .02), (H.DX, .6, 0), 14, (1, .9, .75), .5, 'crack')
    camera((.635, 4.72, p.z + .02), (.635 + .045, 3.6, p.z - .035), 30, p, 5.6); go('last', exposure=.75)
