"""From pixels to places: rebuild a whole SCENE (room, square, bay) from one picture.
World: x right, y away from the camera, z up. Camera at (0, 0, h), level, lens shift instead of tilt.
  c = SceneCamera(width, height, horizon=345, focal=900, h=6)
  c.floor(px, py, z=0)   point that stands on a floor of height z -> (x, y, z)
  c.at(px, py, y)        point whose distance y is known (top of the same object) -> (x, y, z)
  c.pixel(x, y, z)       back into the picture (check your parts with this)
  c.blender()            lens in mm (36 mm sensor), shift_y; camera rotation (90, 0, 0) degrees
  horizon((x1,y1,x2,y2), (x3,y3,x4,y4))   two parallel floor edges -> their meeting point (x, y); y = horizon
  t = TiltCamera(width, height, horizon=215, h=8)   Roblox screenshot: camera looks down, walls lean. focal comes from the 70 degree
      field of view of Roblox (fov=...). Same floor / at / pixel / blender(). y = distance along the ground. t.at_x(px, py, x) = known side wall.
      Check: extend a leaning wall edge down to the picture middle, its distance from the middle times the horizon's distance must be about focal * focal.
  height_from(feet, head, size)     Roblox figure of known size (about 5.2 studs) -> camera height h and distance
  python scene_camera.py  = self-test
"""
import math


def horizon(a, b):
    x1, y1, x2, y2 = a; x3, y3, x4, y4 = b
    k = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(k) < 1e-6: raise ValueError('edges are parallel in the picture: they give no horizon')
    p, q = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return (p * (x3 - x4) - (x1 - x2) * q) / k, (p * (y3 - y4) - (y1 - y2) * q) / k


class SceneCamera:
    def __init__(s, width, height, horizon, focal, h, centre=None):
        s.w, s.hh, s.yh, s.f, s.h = width, height, horizon, focal, h
        s.xc = width / 2 if centre is None else centre

    def floor(s, px, py, z=0.0):
        if (s.h - z) * (py - s.yh) <= 0: raise ValueError('this pixel cannot lie on that floor (wrong side of the horizon)')
        y = s.f * (s.h - z) / (py - s.yh)
        return (px - s.xc) * y / s.f, y, z

    def at(s, px, py, y):
        return (px - s.xc) * y / s.f, y, s.h - (py - s.yh) * y / s.f

    def pixel(s, x, y, z):
        return s.xc + x * s.f / y, s.yh + (s.h - z) * s.f / y

    def blender(s):
        # sensor_fit must be HORIZONTAL. Pixel y counts down, so a horizon below the middle needs a positive shift.
        return {'lens': s.f / s.w * 36, 'shift_x': (s.w / 2 - s.xc) / s.w, 'shift_y': (s.yh - s.hh / 2) / s.w, 'sensor_fit': 'HORIZONTAL'}



class TiltCamera:
    def __init__(s, width, height, horizon, h=1.0, fov=70.0, centre=None):
        s.w, s.hh, s.h = width, height, h; s.f = height / 2 / math.tan(math.radians(fov / 2)); s.xc = width / 2 if centre is None else centre
        s.p = math.atan((height / 2 - horizon) / s.f)          # > 0 = looks down

    def ray(s, px, py):
        u, v, c, n = (px - s.xc) / s.f, (s.hh / 2 - py) / s.f, math.cos(s.p), math.sin(s.p)
        return u, c + v * n, v * c - n

    def _hit(s, r, k):
        if k <= 0: raise ValueError('this pixel cannot lie there (behind the camera or wrong side of the horizon)')
        return r[0] * k, r[1] * k, s.h + r[2] * k

    def floor(s, px, py, z=0.0):
        r = s.ray(px, py); return s._hit(r, (z - s.h) / r[2] if r[2] else -1)

    def at(s, px, py, y):
        r = s.ray(px, py); return s._hit(r, y / r[1])

    def at_x(s, px, py, x):
        r = s.ray(px, py); return s._hit(r, x / r[0] if r[0] else -1)

    def pixel(s, x, y, z):
        c, n, q = math.cos(s.p), math.sin(s.p), z - s.h; d = y * c - q * n
        if d <= 0: raise ValueError('point is behind the camera')
        return s.xc + s.f * x / d, s.hh / 2 - s.f * (y * n + q * c) / d

    def height_from(s, feet, head, size):
        a, b = s.ray(*feet), s.ray(*head); d = size / (b[2] / b[1] - a[2] / a[1]); s.h = -a[2] / a[1] * d; return s.h, d

    def blender(s):
        return {'lens': s.f / s.w * 36, 'shift_x': (s.w / 2 - s.xc) / s.w, 'shift_y': 0.0, 'sensor_fit': 'HORIZONTAL', 'rotation_x': math.pi / 2 - s.p}


if __name__ == '__main__':
    c = SceneCamera(1536, 864, 345, 900, 6)
    for p in [(-26, 45, 0), (10, 20, 1.5), (3, 80, 0)]:
        q = c.floor(*c.pixel(*p), z=p[2]); r = c.at(*c.pixel(*p), p[1])
        assert max(abs(a - b) for a, b in zip(p, q)) < 1e-9 and max(abs(a - b) for a, b in zip(p, r)) < 1e-9
    e = [c.pixel(-5, 10, 0) + c.pixel(-5, 30, 0), c.pixel(5, 10, 0) + c.pixel(5, 30, 0)]
    x, y = horizon(*e); assert abs(y - 345) < 1e-6 and abs(x - 768) < 1e-6
    try: c.floor(100, 100); raise SystemExit('missing error')
    except ValueError: pass
    t = TiltCamera(1200, 674, 215, 8)
    for p in [(-6, 12, 0), (4, 30, 5), (-9, 9, 11)]:
        q = t.pixel(*p)
        for r in (t.floor(*q, z=p[2]) if p[2] != 8 else p, t.at(*q, p[1]), t.at_x(*q, p[0])): assert max(abs(a - b) for a, b in zip(p, r)) < 1e-9
    a, b = t.pixel(1, 12, 0), t.pixel(1, 12, 5.2); t.h = 1; r = t.height_from(a, b, 5.2); assert abs(r[0] - 8) < 1e-9 and abs(r[1] - 12) < 1e-9
    print('scene_camera ok', c.blender())
