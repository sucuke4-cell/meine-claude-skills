"""scene_kit/clock.py - one clock for a whole film scene (Blender, sound programs, any Python). Same names and numbers as clock.js.
Everything seen is a function of the film time t: any picture renders alone, in any order, by several programs at once."""
import math
sat = lambda x: min(1., max(0., x))
def span(t, a, b): return (1. if t >= b else 0.) if b <= a else sat((t - a) / (b - a))
def smooth(u): u = sat(u); return u * u * (3 - 2 * u)
def soft(u): u = sat(u); return u ** 3 * (10 + u * (6 * u - 15))
def out(u, p=3): return 1 - (1 - sat(u)) ** p
def into(u, p=3): return sat(u) ** p
def over(u, k=1.6): v = sat(u) - 1; return 1 + v * v * ((k + 1) * v + k)
def ramp(t, a, b): return smooth(span(t, a, b))
def win(t, a, b, fi, fo): return 0. if t < a or t >= b else min(ramp(t, a, a + fi), 1 - ramp(t, b - fo, b))
def decay(t, a, half): return 0. if t < a else .5 ** ((t - a) / half)
def steps(t, times, len=.09): return sum(out(span(t, a, a + len)) for a in times) / _len(times)
_len = len
def hash(a, b=0): x = math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return x - math.floor(x)
def wave(x, seed): i = math.floor(x); f = smooth(x - i); return (hash(i, seed) * (1 - f) + hash(i + 1, seed) * f) * 2 - 1
def mix(a, b, u):
    if isinstance(b, (list, tuple)): return [x + (y - x) * u for x, y in zip(a, b)]
    return a + (b - a) * u if isinstance(b, (int, float)) else (a if u < .5 else b)
def thrown(p, v, a, g=9.8, floor=0., up=2):
    """a thrown thing: starts at p with speed v, falls, stays on the floor"""
    if a <= 0: return list(p)
    h = p[up] - floor; end = 0. if h <= 0 and v[up] <= 0 else (v[up] + math.sqrt(v[up] ** 2 + 2 * g * max(h, 0))) / g; s = min(a, end)
    return [max(floor, x + v[i] * s - g * s * s / 2) if i == up else x + v[i] * (s + (.12 * out((a - end) / .4) if a > end else 0)) for i, x in enumerate(p)]
def spiral(p, c, u, turns=1.5, plane=(0, 1)):
    """sucked in: circles that get narrower and faster"""
    i, j = plane; k = 1 - into(u, 2.2); a = turns * 2 * math.pi * into(u, 1.7); x, y = p[i] - c[i], p[j] - c[j]; q = [d + (v - d) * k for v, d in zip(p, c)]
    q[i] = c[i] + (x * math.cos(a) - y * math.sin(a)) * k; q[j] = c[j] + (x * math.sin(a) + y * math.cos(a)) * k; return q


class Scene:
    """Scene(name=, length=, shots=[dict(name, from_, to, view=lambda u, t: dict(pos, at, fov, roll), subject=lambda t: (x, y, z))], looks=, kicks=, rumbles=, flashes=, blacks=, tempo=, cues=)
    The camera and rhythm check lives in clock.js: write to_json() and run  node check.mjs scene.json"""
    def __init__(s, **k):
        s.looks = s.kicks = s.rumbles = s.flashes = s.blacks = s.tempo = s.cues = (); s.__dict__.update(k); s.cues = sorted(s.cues, key=lambda c: c["at"]); s.table = None
        if s.tempo:
            T = [0.]
            for i in range(math.ceil(s.length * 480)): T.append(T[-1] + s.speed((i + .5) / 480) / 480)
            s.table = T
    def speed(s, t):
        v = 1.
        for p in s.tempo: e = p.get("ease", .15); v = mix(v, p["speed"], win(t, p["from_"], p["to"], e, e))
        return v
    def world(s, t):
        if not s.table: return t
        x = max(0, t) * 480; i = min(math.floor(x), len(s.table) - 2); return s.table[i] + (s.table[i + 1] - s.table[i]) * (x - i)
    def shot(s, t): return next((q for q in reversed(s.shots) if t >= q["from_"]), s.shots[0])
    def view(s, t): q = s.shot(t); return {"fov": 40, "roll": 0, **q["view"](span(t, q["from_"], q["to"]), t)}
    def shake(s, t):
        x = sum(k["power"] * decay(t, k["at"], k["half"]) for k in s.kicks) + sum(r["power"] * win(t, r["from_"], r["to"], r.get("fadeIn", .3), r.get("fadeOut", .3)) for r in s.rumbles)
        x = min(x, 1.2) ** 2; return [wave(t * 14, i + 1) * x for i in range(5)]
    def look(s, t):
        a, b, u = {}, {}, 1.
        for l in s.looks:
            if t >= l["at"]: a, b, u = b, l["look"], ramp(t, l["at"], l["at"] + l["fade"])
        return {k: mix(a[k], b[k], u) if k in a and k in b else b.get(k, a.get(k)) for k in {**a, **b}}
    def flash(s, t): return max([0.] + [f["power"] * win(t, f["at"], f["at"] + f["len"], min(.03, f["len"] * .2), f["len"] * .75) for f in s.flashes])
    def black(s, t): return any(b["from_"] <= t < b["to"] for b in s.blacks)
    def at(s, t): return {"t": t, "world": s.world(t), "shot": s.shot(t)["name"], "cam": s.view(t), "shake": s.shake(t), "look": s.look(t), "flash": s.flash(t), "black": s.black(t)}
    def to_json(s, path, fps=60):
        """the camera of every picture as numbers, for check.mjs and for sound programs"""
        import json
        S = []
        for q in s.shots:
            n = max(3, round((q["to"] - q["from_"]) * fps)); T = [q["from_"] + (q["to"] - q["from_"]) * i / n for i in range(n + 1)]
            S.append({"name": q["name"], "from": q["from_"], "to": q["to"], "flows": q.get("flows", False), "cam": [{"fov": 40, "roll": 0, **q["view"](i / n, t)} for i, t in enumerate(T)], "subject": [list(q["subject"](t)) for t in T] if q.get("subject") else None})
        fix = lambda L: [{("from" if k == "from_" else k): v for k, v in d.items()} for d in L]
        json.dump({"name": s.name, "length": s.length, "shots": S, **{k: fix(getattr(s, k)) for k in ("looks", "kicks", "rumbles", "flashes", "blacks", "tempo", "cues")}}, open(path, "w"), default=list)


def apply_camera(cam, s, unit=.05):
    """Blender: puts the calculated view into a camera object (z up). fov = vertical angle in degrees"""
    from mathutils import Vector, Matrix, Euler
    c, k = s["cam"], s["shake"]; d = Vector(c["at"]) - Vector(c["pos"]); R = d.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    cam.matrix_world = Matrix.Translation(c["pos"]) @ R @ Matrix.Rotation(math.radians(c["roll"] + k[4] * 1.6), 4, "Z") @ Euler((k[3] * .02, k[2] * .02, 0)).to_matrix().to_4x4() @ Matrix.Translation((k[0] * unit, k[1] * unit, 0))
    cam.data.sensor_fit = "VERTICAL"; cam.data.angle = math.radians(c["fov"])
