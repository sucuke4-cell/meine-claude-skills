import sys; sys.path.insert(0, '/home/user/meine-claude-skills/video-studio/film3d')
from film_tools import *
def add_lights(S, k=1.):
    world((.07, .13, .30), .55 * k); s = light('SUN', (0, 0, 30), (6, -12, 0), .55 * k, (.50, .68, 1.), name='moon'); s.data.angle = .10; s.location = (-10, 26, 24); aim(s, (0, 0, 0))
    for i, (x, y) in enumerate(S.LAMPS): light('POINT', (x, y, 3.35 + (.1 if y > 18 else 0)), None, 230, (1., .60, .26), .10, f'lamp{i}')
    light('AREA', (2.5, 1.7, 2.46), (2.5, 1.7, 0), 20, (1., .76, .46), .5, 'booth'); light('POINT', (2.5, 1.7, 2.30), None, 95, (1., .72, .40), .07, 'booth2')
    for p, w in S.LIGHTS: light('AREA', p, (p[0], p[1], 0), 34, (1., .70, .38), .5, 'shop')
