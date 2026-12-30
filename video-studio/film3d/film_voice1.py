"""voice1 as a FILM: python film_voice1.py SHOT [scale] [spp] [every] [test t,t,..]
Every shot = a set with a locked camera + anim(t). The first frame is rendered whole (the plate), all other frames only inside the box where something moves
(Cycles border render, same light = no compositing tricks). Resumable: finished frames are skipped. film_cut.py puts frames, camera drift, rain and captions together."""
import sys, math, json, os, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); sys.argv += [''] * 0
import numpy as np, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
from film_tools import *
import cast_voice1 as K, set_voice1 as H
EP = H_ + '/../episodes/voice1/'; TL = json.load(open(EP + 'timeline.json')); MO = json.load(open(EP + 'mouth.json')); VO = TL['vo']; FR = (os.environ.get('FILM3D_WORK', '/home/user/v1work') + '/frames/')
vs = lambda k: VO[k]['start']; ve = lambda k: vs(k) + VO[k]['dur']; sc = lambda i: TL['scenes'][i]['start']; se = lambda i: TL['scenes'][i]['end']
def E(a, b, t): x = min(1, max(0, (t - a) / (b - a + 1e-9))); return x * x * (3 - 2 * x)
def over(a, b, t, k=.10): x = min(1, max(0, (t - a) / (b - a))); return E(a, b, t) + k * math.sin(math.pi * x) * x       # small follow-through
def mix(a, b, w): return {k: a.get(k, 0) * (1 - w) + b.get(k, 0) * w for k in {**a, **b}}
def track(t, keys):
    """[(time, pose dict, ease seconds)] -> blended pose"""
    p = keys[0][1]
    for (t0, q, d) in keys[1:]: p = mix(p, q, E(t0, t0 + d, t)) if t > t0 else p
    return p
def wob(t, s, f=.35): return .6 * math.sin(6.283 * f * t + s * 1.7) + .4 * math.sin(6.283 * f * 2.3 * t + s * 4.1)
def blink(t, times): return max([0.] + [math.exp(-((t - b) / .055) ** 2) if t < b else math.exp(-((t - b) / .085) ** 2) for b in times])
def mouth(key, t):
    m = MO[VO[key]['file'][6:-4]]; i = (t - vs(key)) * 24; n = len(m['jaw'])
    if i < 0 or i >= n - 1: return {}
    j = int(i); return {q: m[q][j] * (1 - i + j) + m[q][j + 1] * (i - j) for q in m}
def face(C, emo, talk=None, bl=0., gain=1.):
    f = dict(emo); talk = talk or {}
    for q, v in talk.items(): f[q] = max(f.get(q, 0), v * gain) if q != 'jaw' else f.get('jaw', 0) * (1 - min(1, 2 * sum(talk.values()))) + min(.8, v * gain * 1.5)
    if talk.get('press', 0) > .3: f['jaw'] *= 1 - talk['press']
    f['blink'] = max(f.get('blink', 0), bl); f['wide'] = f.get('wide', 0) * (1 - bl); f['squint'] = f.get('squint', 0) * (1 - bl); f['smile'] = f.get('smile', 0) * (1 - .5 * bl); [f.__setitem__(q, f.get(q, 0) * (1 - .6 * bl)) for q in ('browInUp', 'browOutUp')]; C.set_face(**f)
    C.eb = getattr(C, 'eb', None) or [e.location.copy() for e in C.eyes]        # the eyeball sinks back while the lids close, so no white shows at the corners
    if not hasattr(C, 'lid'): C.lid = K.mat(C.name + '_lid', K.lin('#c98d72' if C.name == 'eli' else '#bd8467'), .6); C.em = [[(o, list(o.data.materials)) for o in child(e) if o.type == 'MESH'] for e in C.eyes]
    shut = bl > .72; k = .0045 if shut else .010 * bl        # closed: the ball behind the lids turns skin coloured, so neither white nor a dark hole shows
    for e, b, em in zip(C.eyes, C.eb, C.em):
        e.location = b + Vector((0, k, 0)); e.scale = (1 - (.04 if shut else .10 * bl),) * 3
        for o, M_ in em:
            for i, q in enumerate(M_): o.data.materials[i] = C.lid if shut else q
def arms(C, a=17, el=8, side='LR'):
    for s in side: q = 1 if s == 'L' else -1; C.rot(f'upper.{s}', y=a * q, x=2); C.rot(f'fore.{s}', x=-el, y=4 * q); C.curl(s, 22, 14)
def body(C, t, seed, breath=.27, amp=1.):
    """breathing + weight shift; returns the small head sway to add"""
    b = math.sin(6.283 * breath * t + seed); C.rot('chest', x=-.9 * amp * b + C.base.get('cx', 0), z=C.base.get('cz', 0)); [C.rot(f'shoulder.{s}', y=(-1.4 if s == 'L' else 1.4) * amp * b + C.base.get('sh', 0) * (1 if s == 'R' else -1)) for s in 'LR']
    return wob(t, seed, .13) * .9 * amp, wob(t, seed + 3, .17) * .8 * amp
def head(C, p, sw, target): C.rot('neck', x=.35 * p.get('x', 0), z=.35 * p.get('z', 0), y=.3 * p.get('y', 0)); C.rot('head', x=.65 * p.get('x', 0) + sw[1], z=.65 * p.get('z', 0) + sw[0], y=.7 * p.get('y', 0)); C.look(target)
def head_pt(C, z=1.455): bpy.context.view_layer.update(); return C.arm.matrix_world @ C.arm.pose.bones['head'].matrix @ C.arm.data.bones['head'].matrix_local.inverted() @ Vector(C.G([[0, -.10, z]])[0])
def child(o): return [o, *o.children_recursive]
def inside(lamp=48, moon=1., fill=9):
    reset(); S = H.M(); m = H.materials(); H.hall(m, S); H.dress_hall(m, S, lamp); world((.016, .026, .052), 1.)
    light('AREA', (H.DX, -1.3, 3.4), (H.DX, 1.6, .2), 260 * moon, (.42, .60, 1), .8, 'moon'); light('AREA', (1.05, 4.2, 4.6), (1.0, 2.2, 1.2), 16 * moon, (.40, .56, 1), .8, 'upstairs'); light('AREA', (0, 5.4, 2.3), (0, 1.5, .8), fill, (.55, .68, 1), 1.4, 'fill'); return S, m
def lever(S, d): S.lever.rotation_euler = (0, math.radians(d), 0)
def rattle(t, t0): return -26 * (over(t0, t0 + .28, t) - E(t0 + .62, t0 + .80, t)) - 20 * (E(t0 + 1.0, t0 + 1.18, t) - E(t0 + 1.5, t0 + 1.75, t))
Q = .32; WARM = (1, .66, .38); COOL = (.42, .60, 1); SHOTS = {}
def shot(a, b, **kw): return lambda f: SHOTS.__setitem__(f.__name__, (f, a, b, kw)) or f

HX = .354       # lever x
C1, C2 = 1.55, 3.05
@shot(0, C1, exposure=.85, zoom=(1.0, 1.10), hot=lambda S: child(S.lever))
def a1():        # the handle moves
    S, m = inside(lamp=70, fill=3); light('AREA', (-.55, .95, 1.6), (HX, 0, 1.05), 5, WARM, .25); light('AREA', (.95, .7, .7), (HX, 0, 1.05), 2.5, COOL, .3)
    camera((.02, .72, 1.16), (HX - .055, 0, 1.10), 40, (HX, .05, 1.05), 2.8)
    return S, [], lambda t: lever(S, rattle(t, .05))
def eli_door(S, y=.60):
    C = K.eli(Q); C.base = dict(cx=5); arms(C, side='L'); C.arm.location = (.20, y, .012); C.arm.rotation_euler = (0, 0, math.radians(8)); return C
@shot(C1, C2, exposure=.75, zoom=(1.0, 1.05), focus=(.55, .45))
def a2():        # his hand goes to the lock - a hand lands on his shoulder
    S, m = inside(lamp=60, fill=5); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('dadoF2')]; C = eli_door(S, .47); D = K.mom(Q); D.base = dict(cx=10); arms(D, side='L'); D.arm.location = (.06, .93, .012); D.arm.rotation_euler = (0, 0, math.radians(4))
    h = C.ik('fore.R', (0, 0, 1), chain=2, pole=(-.25, .9, .2)); g = D.ik('fore.R', (0, 0, 1), chain=2, pole=(-.9, 1.3, .6)); p = head_pt(C)
    light('AREA', (-.75, .10, 1.55), p, 7, WARM, .35); rim(light('AREA', (.9, 1.2, 2.1), p, 9, COOL, .3)); camera((-1.02, .16, 1.24), (.17, .40, 1.12), 27, p, 3.2)
    def f(t):
        u = t - C1; lever(S, rattle(t, .05)); r = E(.0, .5, u); st = E(.62, .76, u)
        sw = body(C, t, 1); h.location = Vector((.02, .30, .92)); C.curl('R', 34 - 10 * r, 25, fingers=(.55, .8, 1.1, 1.3)); C.tip('R', h, Vector((HX - .012, .045, .985)) + Vector((-.06, .09, .035)) * st, (.42, -.9, .22), (.35, .1, -.9), 0, r)
        head(C, track(u, [(0, dict(x=6, z=-4), 0), (.70, dict(x=-6, z=-20, y=3), .40)]), sw, (HX, 0, .98) if u < .74 else (-.6, 1.1, 1.45)); face(C, track(u, [(0, dict(smile=.35, browOutUp=.2), 0), (.66, dict(wide=1, browInUp=.8, browOutUp=.4, jaw=.30), .12)]))
        body(D, t, 2); q = E(.32, .66, u); sh = C.arm.matrix_world @ C.arm.pose.bones['upper.R'].head; g.location = Vector((-.22, .98, .85)).lerp(sh + Vector((-.02, .115, .075)), q); D.curl('R', 10 + 22 * E(.58, .72, u), 25); D.hand('R', (.05, -1, -.12 - .25 * q), (.10, -.1, -1), q); head(D, dict(x=12), (0, 0), (HX, 0, 1.0)); face(D, dict(browInUp=.5, wide=.3))
    return S, [C, D], f
def rim(o): o.visible_glossy = False; return o
def pair(S, ye=1.0, gap=.32, xe=.20, xm=-.10):
    C = K.eli(Q); C.base = dict(cx=1); arms(C); C.arm.location = (xe, ye, .012); C.arm.rotation_euler = (0, 0, math.radians(-3))
    D = K.mom(Q); D.base = dict(cx=5); arms(D); D.arm.location = (xm, ye + gap, .012); D.arm.rotation_euler = (0, 0, math.radians(6)); return C, D
def on_shoulder(C, D, k, t):       # Mom's left hand rests on his right-hand (screen right) shoulder
    sh = C.arm.matrix_world @ C.arm.pose.bones['upper.R'].head; k.location = sh + Vector((-.03, .115, .085)); D.curl('L', 26 + 5 * math.sin(t * 1.3), 25); D.hand('L', (.05, -1, -.34), (0, -.1, -1))
C3 = se(0)
@shot(C2, C3, exposure=.55, zoom=(1.0, 1.06), focus=(.45, .36))
def a3():        # Mom stands BEHIND him, finger on her lips
    S, m = inside(lamp=60, fill=6); C, D = pair(S); p, q = head_pt(C), head_pt(D)
    g = D.ik('fore.R', (0, 0, 1), chain=2, pole=(-.75, 1.0, .5)); k = D.ik('fore.L', (0, 0, 1), chain=2, pole=(.7, 1.7, .7)); light('AREA', (-.9, .5, 1.75), q, 9, WARM, .3); light('AREA', (.75, .35, 1.9), p, 6, COOL, .35); rim(light('AREA', (.6, 2.3, 2.2), q, 14, COOL, .3)); camera((.06, .07, 1.60), (.03, 1.2, 1.29), 27, p.lerp(q, .5), 4.)
    def f(t):
        u = t - C2; sw = body(C, t, 1, .4, 1.3); body(D, t, 2)
        head(C, track(u, [(0, dict(x=-3, z=2), 0), (.35, dict(x=-20, z=-34, y=-6), .5), (1.55, dict(x=-2, z=2), .45)]), sw, q if .45 < u < 1.7 else (.2, 0, 1.4)); face(C, track(u, [(0, dict(wide=.9, browInUp=.8, browOutUp=.3, jaw=.2), 0), (.6, dict(wide=1, browInUp=1, browOutUp=.4, jaw=.34), .3), (1.7, dict(wide=.9, browInUp=.9, frown=.4, jaw=.06), .4)]), bl=blink(u, [.42, 1.62])); on_shoulder(C, D, k, t)
        head(D, track(u, [(0, dict(x=6, z=2), 0), (.3, dict(x=17, z=17), .4), (1.4, dict(x=8, z=5), .4)]), (0, 0), p if .3 < u < 1.4 else (.2, 0, 1.3)); r = E(.05, .5, u); mth = head_pt(D, 1.397); g.location = Vector((-.40, 1.10, 1.0)); D.curl('R', 82, 55, fingers=(.06, 1, 1, 1)); D.tip('R', g, mth + Vector((.004, -.022, .012)), (.16, .10, 1), (.55, .85, 0), 0, r)
        face(D, dict(oo=.35, browInUp=.6, wide=.55, frown=.1), bl=blink(u, [1.38]))
    return S, [C, D], f
C4 = ve('open2') + .35; C5 = vs('rule') - .35
@shot(C3, C4, exposure=.72, zoom=(1.0, 1.07), focus=(.5, .5), hot=lambda S: child(S.lever))
def b1():        # from behind: both stare at the door, the same sentence again
    S, m = inside(lamp=60, moon=.10, fill=8); C, D = pair(S, 1.15, .10, .02, -.42); k = D.ik('fore.L', (0, 0, 1), chain=2, pole=(-.1, 1.9, .7)); light('AREA', (-.8, 2.7, 1.9), (.2, .8, 1.0), 16, WARM, .3); rim(light('AREA', (.9, .5, 2.2), (0, 1.4, 1.2), 4, COOL, .3)); camera((-.05, 3.0, 1.42), (-.03, .4, 1.13), 30, (HX, 0, 1.05), 4.)
    def f(t):
        u = t - C3; lever(S, rattle(t, vs('open2') - .1)); sw = body(C, t, 1, .45); body(D, t, 2); on_shoulder(C, D, k, t)
        head(C, dict(x=1 + 3 * E(1, 1.3, u), z=4), sw, (HX, 0, 1.05)); head(D, track(u, [(0, dict(x=6, z=8), 0), (1.7, dict(x=8, z=30), .5)]), (0, 0), (HX, 0, 1.05)); face(C, dict(wide=1)); face(D, {})
    return S, [C, D], f
@shot(C4, C5, exposure=.42, zoom=(1.0, 1.06), focus=(.5, .36))
def b2():        # Mom tells him the one weakness
    S, m = inside(lamp=60, fill=5); C, D = pair(S); C.arm.location = (.27, .98, .012); D.arm.location = (-.04, 1.27, .012); D.base = dict(cx=8); p, q = head_pt(C), head_pt(D); light('AREA', (-.9, .55, 1.6), q, 8, WARM, .28); light('AREA', (.85, .3, 1.8), q, 6, COOL, .35); rim(light('AREA', (.55, 2.4, 2.2), q, 14, COOL, .3)); camera((.05, .08, 1.52), (.10, 1.2, 1.36), 36, q, 2.8); k = D.ik('fore.L', (0, 0, 1), chain=2, pole=(.7, 1.7, .7))
    w = vs('only')
    def f(t):
        sw = body(C, t, 1); s2 = body(D, t, 2); on_shoulder(C, D, k, t); door = Vector((.3, -.2, 1.2))
        head(C, track(t, [(0, dict(x=0, z=3), 0), (w + .5, dict(x=-17, z=-34, y=-6), .6)]), sw, door if t < w + .6 else q); face(C, track(t, [(0, dict(wide=.9, browInUp=.9, frown=.3, jaw=.05), 0), (w + 1.3, dict(wide=.9, browInUp=.7, browOutUp=.3, jaw=.14), .4)]), bl=blink(t, [w + .55, w + 2.0]))
        beat = 2.2 * sum(math.exp(-((t - w - z) / .16) ** 2) for z in (.35, 1.2, 1.95)); head(D, track(t, [(0, dict(x=5, z=8), 0), (w - .25, dict(x=12, z=24, y=-5), .4), (w + 1.55, dict(x=5, z=4), .5)]) | {}, (s2[0], s2[1] + beat), p if w - .1 < t < w + 1.6 else door); face(D, dict(browInUp=.55, wide=.25, frown=.12), mouth('only', t), blink(t, [w - .15, w + 1.62]))
    return S, [C, D], f
C6 = se(1)
@shot(C5, C6, exposure=1.0, zoom=(1.0, 1.10), focus=(.5, .5), rain=True, hot=lambda S: S.hot)
def b3():        # the neighbour house: dark, its front door wide open
    reset(); S = H.M(); m = H.materials(); H.wet(m.path); H.wet(m.road); H.porch(m, S); H.street(m, S); H.night(.5); light('SUN', (0, 0, 10), (3, 5.2, 0), .5, (.5, .66, 1), .03); H.neighbour(m, S); H.street_lamp(m, -4.2, -17.9, 2600); H.street_lamp(m, 6.4, -9.6, 1200)
    nd = bpy.data.objects['ndoor']; dw = nd.matrix_world.translation.copy(); bpy.context.view_layer.update(); dw = nd.matrix_world.translation; dx = .6 - H.DX
    light('SPOT', (dx - 1.6, -20.0, 3.0), (dx, -24.3, .8), 700, (1, .74, .46), .2, 'doorl', spot_size=.55, spot_blend=.8); H.bare_tree(m, 5.4, -22, 9, 3); H.bare_tree(m, -5.4, -23, 9.5, 5)
    camera((.10, -1.55, 1.62), (dx, -24.3, 1.75), 72); S.hot = child(nd)
    def f(t): nd.rotation_euler = (0, 0, -math.radians(98 + 9 * math.sin(6.283 * .19 * (t - C5) + .6)))
    return S, [], f

# ================= beats 2-9 =================
def hp(C, v): bpy.context.view_layer.update(); return C.arm.matrix_world @ C.arm.pose.bones['head'].matrix @ C.arm.data.bones['head'].matrix_local.inverted() @ Vector(C.G([list(v)])[0])
def clock_to(S, h, mi):
    for o in S.clock.children_recursive:
        if 'hours' in o.name: o.rotation_euler = (0, math.radians(((h % 12) + mi / 60 - 10.16) * 30), 0)
        if 'minute' in o.name: o.rotation_euler = (0, math.radians((mi - 9.6) * 6), 0)
CLK = dict(d=(8, 10), e=(8, 20), f=(8, 40), g=(9, 0), h=(9, 1), k=(9, 14), j=(9, 20))
def chain(S, w):
    """0 = hooked into the rail, 1 = hangs down from the holder on the frame"""
    if not hasattr(S, 'c0'): S.c0 = [(o.location.copy(), o.rotation_euler.copy()) for o in S.chain]
    a = S.c0[0][0]
    for i, (o, (p, r)) in enumerate(zip(S.chain, S.c0)): d = a + Vector((.004 * math.sin(i), 0, -.0135 * i)); arc = Vector((0, .05 * math.sin(math.pi * w) * i / 14, 0)); o.location = p.lerp(d, w) + arc; o.rotation_euler = (r[0], r[1] * (1 - w) + 1.57 * w, 0)
def hr(C, v): bpy.context.view_layer.update(); return C.arm.matrix_world @ C.arm.pose.bones['head'].matrix @ C.arm.data.bones['head'].matrix_local.inverted() @ Vector(v)       # rest-space point on Eli's head: eyes (+-.052, -.088, 1.23)
def nod(t, t0, a=7): return a * (E(t0, t0 + .16, t) - E(t0 + .16, t0 + .36, t)) + .7 * a * (E(t0 + .42, t0 + .56, t) - E(t0 + .56, t0 + .80, t))
FEAR = dict(wide=.9, browInUp=.85, browOutUp=.25, frown=.32, jaw=.10); CALM = dict(browInUp=.15, wide=.1); STILL = lambda t: None
# ---- the bedroom: bed, slatted closet behind it (open a crack), warm lamp
def bedroom(warm=26):
    reset(); S = H.M(); m = H.materials(); b = H.box; world((.014, .022, .045), 1.)
    wall = H.mat('bwall', H.lin('#5d7288'), .85, tex='floral_jacquard', scale=1.3, tint=dict(lo=.15, hi=.7, a=.72, b=1.12), nor=.3, coord='Object'); X0, X1, Y1, Z = -1.75, 1.65, 3.4, 2.5; cx0, cx1, cz = .34, 1.14, 1.98
    b('floor', (X0, -.2, -.05), (X1, Y1, 0), m.floor, 0); b('ceil', (X0, -.2, Z), (X1, Y1, Z + .1), m.ceil, 0); b('wl', (X0 - .1, -.2, 0), (X0, Y1, Z), wall, 0); b('wr', (X1, -.2, 0), (X1 + .1, Y1, Z), wall, 0)
    for a, c in (((X0, Y1, 0), (cx0, Y1 + .1, Z)), ((cx1, Y1, 0), (X1, Y1 + .1, Z)), ((cx0, Y1, cz), (cx1, Y1 + .1, Z))): b('wb', a, c, wall, 0)
    for a, c in (((cx0 - .09, Y1 - .025, 0), (cx0, Y1, cz + .09)), ((cx1, Y1 - .025, 0), (cx1 + .09, Y1, cz + .09)), ((cx0, Y1 - .025, cz), (cx1, Y1, cz + .09))): b('ct', a, c, m.trim, .005)
    b('cin', (cx0 - .04, Y1 + .7, -.03), (cx1 + .04, Y1 + .72, Z), m.black, 0); b('cinl', (cx0 - .04, Y1 + .1, 0), (cx0 - .02, Y1 + .7, Z), m.black, 0); b('cinr', (cx1 + .02, Y1 + .1, 0), (cx1 + .04, Y1 + .7, Z), m.black, 0); b('cinf', (cx0 - .04, Y1, -.03), (cx1 + .04, Y1 + .72, .004), m.black, 0); b('cinc', (cx0 - .04, Y1 + .1, cz), (cx1 + .04, Y1 + .72, cz + .02), m.black, 0)
    S.closet = H.slat_door(m, cx0 + .003, cx1 - .003, .012, cz - .003, Y1 - .018, 1, name='cl', hinge='R'); S.closet.rotation_euler = (0, 0, math.radians(17)); V, F = H.tube([(.03 - (cx1 - cx0) + .0, -.012, .98), (.03 - (cx1 - cx0), -.05, .98)], [.008, .017], 16); k = H.new_mesh('cknob', V, F, m.brass); k.parent = S.closet
    b('sk', (X0, Y1 - .018, 0), (cx0 - .09, Y1, .13), m.trim, .004); b('sk2', (cx1 + .09, Y1 - .018, 0), (X1, Y1, .13), m.trim, .004)
    # front wall with the bedroom door
    dx0, dx1, dz = -.30, .56, 2.04
    for a, c in (((X0, -.2, 0), (dx0, -.1, Z)), ((dx1, -.2, 0), (X1, -.1, Z)), ((dx0, -.2, dz), (dx1, -.1, Z))): b('wf', a, c, wall, 0)
    for a, c in (((dx0 - .10, -.1, 0), (dx0, -.075, dz + .10)), ((dx1, -.1, 0), (dx1 + .10, -.075, dz + .10)), ((dx0, -.1, dz), (dx1, -.075, dz + .10))): b('dt', a, c, m.trim, .005)
    h = S.bdoor = bpy.data.objects.new('bdoor', None); bpy.context.scene.collection.objects.link(h); h.location = (dx1, -.13, 0); W = dx1 - dx0 - .006; b('bleaf', (-W, -.02, .008), (0, .02, dz - .004), m.trim, .004, h)
    for z0, z1 in ((.18, .86), (1.02, 1.88)):
        for a, c in (((.12, z0), (W - .12, z0 + .022)), ((.12, z1 - .022), (W - .12, z1)), ((.12, z0), (.142, z1)), ((W - .142, z0), (W - .12, z1))): b('bm', (-c[0], .018, a[1]), (-a[0], .032, c[1]), m.trim, .005, h)
    V, F = H.tube([(-W + .06, .02, 1.0), (-W + .06, .055, 1.0), (-W + .06, .075, 1.0)], [.012, .012, .028], 20); o = H.new_mesh('bk', V, F, m.brass); o.parent = h
    b('cor', (-1.2, -1.6, 0), (1.4, -1.55, Z), m.wall, 0); b('corf', (-1.2, -1.6, -.05), (1.4, -.2, 0), m.floor, 0)
    # bed: head against the back wall
    bx0, bx1, by0 = -1.02, .06, 1.22; b('mat', (bx0, by0, .18), (bx1, Y1 - .10, .50), H.mat('sheet', H.lin('#cfc8b8'), .9, tex='cotton_jersey', scale=3, tint=dict(lo=.2, hi=.8, a=.85, b=1.05), nor=.5, coord='Object'), .05); b('bh', (bx0 - .05, Y1 - .09, 0), (bx1 + .05, Y1 - .03, 1.02), m.wood, .02); b('bf', (bx0 - .04, by0 - .05, 0), (bx1 + .04, by0, .60), m.wood, .015)
    bl = H.mat('blanket', H.lin('#3c5a78'), .95, tex='knitted_fleece', scale=2.2, sheen=.4, tint=dict(lo=.15, hi=.8, a=.62, b=1.2), nor=1.2, coord='Object'); nx, ny = 90, 110; V = []; rng = np.random.default_rng(3); ph = rng.uniform(0, 6.28, (14, 3)); fr = rng.normal(0, 1, (14, 2)) * [9, 7]
    for j in range(ny):
        for i in range(nx):
            x = bx0 - .10 + (bx1 - bx0 + .20) * i / (nx - 1); y = by0 - .02 + 1.38 * j / (ny - 1); q = min(x - bx0 + .02, bx1 - x + .02); z = .535 + .010 * sum(math.sin(f[0] * x + f[1] * y + p[0]) for f, p in zip(fr, ph)) * .5 + .0035 * math.sin(31 * x + 9 * y + 2 * math.sin(6 * y)) + .003 * math.sin(23 * y - 14 * x + 2 * math.sin(7 * x))
            for lx, lz in ((-.52, .10), (-.30, .10)): z += lz * math.exp(-((x - lx) / .085) ** 2) * E(by0 + .35, by0 + .75, y) * (1 + .8 * math.exp(-((y - 2.05) / .20) ** 2))
            z += .10 * E(2.25, 2.55, y) * math.exp(-((x + .41) / .28) ** 2); z = z if q > .03 else z - (.03 - q) * 3.2; V.append((x, y, z))
    F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; o = H.new_mesh('blanket', V, F, bl); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .022; q.offset = 1
    V, F = H.ico((-.45, 3.10, .66), (.36, .15, .20), 20); H.new_mesh('pillow', V, F, H.mat('pil', H.lin('#d9d2c2'), .9, tex='cotton_jersey', scale=3, tint=dict(lo=.2, hi=.8, a=.85, b=1.05), nor=.5, coord='Object'))
    H.model('hanging_picture_frame_02', (-1.42, Y1 - .015, 1.62), 0, .9); H.model('painted_wooden_nightstand', (-1.38, 3.08, 0), 0, 1.); H.model('wooden_bookshelf_worn', (1.40, 1.2, 0), -90, .85)
    # night lamp: paper moon
    H.new_mesh('moon', *H.ico((-1.38, 3.05, .76), (.13, .13, .13), 20), H.glow('moong', (1, .70, .38), 2.6)); light('POINT', (-1.33, 2.86, .86), None, warm, (1, .66, .36), .12, 'nl')
    # stars on a string above the bed
    for i in range(8): x = -1.45 + .20 * i; H.new_mesh('st', *H.ico((x, Y1 - .05, 2.12 - .10 * math.sin(math.pi * (i % 4.5) / 4.5)), (.018, .018, .018), 8), H.glow(f'stg{i}', (1, .74, .42), 9))
    return S, m
def eli_bed(S): C = K.eli(Q); C.base = dict(cx=6); arms(C, 14, 34); C.arm.location = (-.41, 2.62, -.14); C.arm.rotation_euler = (0, 0, math.radians(9)); return C
B2, B3 = sc(2), se(2); C7, C8, C9, C10 = vs('blue') - .22, vs('come') - .12, 21.75, 25.62
def bedcam(p, z=1.20, lens=37): camera((-.10, .86, z), (-.24, 2.7, .99), lens, p, 2.8)
@shot(B2, C7, exposure=.75, zoom=(1.24, 1.32), focus=(.02, .56), dip=1)
def c1():        # their game: knock on the bedroom door
    S, m = bedroom(); C = eli_bed(S); p = head_pt(C); light('AREA', (-1.15, 1.5, 1.6), p, 9, WARM, .4); light('AREA', (1.0, 1.4, 1.9), p, 4, COOL, .5); bedcam(p)
    def f(t):
        u = t - B2; sw = body(C, t, 1); k = E(.72, .95, u); head(C, track(u, [(0, dict(x=9, z=12), 0), (.78, dict(x=-3, z=-4, y=5), .25), (1.5, dict(x=2, z=-2, y=-4), .3)]), sw, (-.2, 1.9, .6) if u < .82 else (.10, -.1, 1.25)); face(C, track(u, [(0, dict(smile=.3), 0), (.8, dict(smile=.55, browOutUp=.7, wide=.35), .2), (2.1, dict(smile=.8, squint=.15, browOutUp=.4), .2)]), mouth('pass', t), blink(u, [.76]))
    return S, [C], f
@shot(C7, C8, exposure=.85, zoom=(1.0, 1.04), focus=(.5, .4), hot=lambda S: child(S.bdoor))
def c2():        # Mom's face in the door gap
    S, m = bedroom(); D = K.mom(Q); D.base = dict(cx=7); arms(D); D.arm.location = (-.13, -.36, 0); D.arm.rotation_euler = (0, 0, math.radians(176)); p = head_pt(D); light('AREA', (-.5, .9, 1.7), p, 9, WARM, .4); light('AREA', (.3, -1.2, 2.1), p, 7, COOL, .3); camera((-.16, 1.55, 1.36), (-.05, -.1, 1.38), 52, p, 3.2)
    def f(t):
        u = t - C7; S.bdoor.rotation_euler = (0, 0, math.radians(34 + 40 * E(.35, 1.0, u))); sw = body(D, t, 2); head(D, track(u, [(0, dict(x=4, z=-3, y=8), 0), (.9, dict(x=3, z=2, y=-3), .35)]), sw, (-.4, 2.5, .95)); face(D, dict(smile=.7, squint=.2, browOutUp=.35), mouth('blue', t), blink(u, [1.05]))
    return S, [D], f
@shot(C8, C9, exposure=.75, zoom=(1.32, 1.36), focus=(.02, .56), src_plate='c1')
def c3():        # "Come in, Mom!"
    S, m = bedroom(); C = eli_bed(S); p = head_pt(C); light('AREA', (-1.15, 1.5, 1.6), p, 9, WARM, .4); light('AREA', (1.0, 1.4, 1.9), p, 4, COOL, .5); bedcam(p)
    def f(t):
        u = t - C8; sw = body(C, t, 1, amp=1.6); head(C, track(u, [(0, dict(x=0, z=-3, y=-3), 0), (.12, dict(x=-9, z=2, y=5), .25), (.95, dict(x=8, z=8, y=8), .35)]), sw, (.10, -.1, 1.35)); face(C, dict(smile=1, squint=.35, browOutUp=.55), mouth('come', t), blink(u, [1.05]))
    return S, [C], f
@shot(C9, C10, exposure=.72, zoom=(1.0, 1.07), focus=(.55, .42))
def c4():        # the rule of the word; the closet behind them is open a crack
    S, m = bedroom(20); C = eli_bed(S); C.arm.rotation_euler = (0, 0, math.radians(-14)); C.arm.location.x = -.24; D = K.mom(Q); D.base = dict(cx=9); arms(D, 14, 30); D.arm.location = (-.70, 2.42, -.36); D.arm.rotation_euler = (0, 0, math.radians(38)); p, q = head_pt(C), head_pt(D)
    light('AREA', (-1.2, 1.2, 1.8), q, 8, WARM, .4); light('AREA', (1.0, 1.4, 1.9), p, 5, COOL, .5); camera((.08, .62, 1.20), (-.20, 2.7, 1.00), 32, p, 2.8); w = vs('never')
    def f(t):
        sw = body(C, t, 1); s2 = body(D, t, 2); head(C, track(t, [(0, dict(x=-4, z=-14, y=-5), 0), (w + 1.35, dict(x=-2, z=-16, y=2), .4)]), (sw[0], sw[1] + nod(t, w + 2.75)), q); face(C, track(t, [(0, dict(smile=.7, squint=.1, browOutUp=.3), 0), (w + .7, dict(smile=.10, browInUp=.55, wide=.45), .5)]), bl=blink(t, [w + .15, w + 1.9]))
        head(D, track(t, [(0, dict(x=9, z=16, y=5), 0), (w + 1.0, dict(x=12, z=20, y=-3), .4)]), s2, p if t < w + 2.9 else (.2, .3, 1.1)); face(D, track(t, [(0, dict(smile=.45, squint=.1), 0), (w + .9, dict(browInUp=.55, wide=.15, frown=.12), .4)]), mouth('never', t), blink(t, [w - .2, w + 1.05]))
    return S, [C, D], f
@shot(C10, B3, exposure=.95, zoom=(1.0, 1.16), focus=(.42, .46), hot=lambda S: child(S.closet))
def c5():        # only the dark crack
    S, m = bedroom(20); light('AREA', (-.6, 1.6, 1.9), (.5, 3.4, 1.2), 9, WARM, .5); camera((.05, 1.55, 1.25), (.50, 3.4, 1.18), 34, (.36, 3.4, 1.1), 4.)
    return S, [], lambda t: setattr(S.closet, 'rotation_euler', (0, 0, math.radians(17 - 7 * E(C10 + .75, C10 + 1.45, t))))
# ---- the storm goodbye
B4 = se(3); D1, D2, D3 = vs('wait') - .25, ve('wait') + .20, ve('wait') + 2.25
def night_out(m, S, k=1.): H.wet(m.path); H.porch(m, S); H.street(m, S); H.night(k); H.neighbour(m, S, open_door=False); H.street_lamp(m, -2.6, -9.6, 2600)
@shot(B3, D1, exposure=.62, zoom=(1.0, 1.05), focus=(.45, .36), rain=[(.17, .27), (.50, .27), (.45, .70), (.17, .80)], dip=1)
def d1():        # Mom at the open door, the storm behind her
    S, m = inside(lamp=60, moon=.3, fill=4); night_out(m, S); S.door.rotation_euler = (0, 0, math.radians(100)); chain(S, 1); D = K.mom(Q); arms(D); D.arm.location = (-.20, .55, .012); D.arm.rotation_euler = (0, 0, math.radians(172)); D.base = dict(cx=6); p = head_pt(D)
    light('AREA', (-.95, 1.7, 1.7), p, 11, WARM, .3); light('AREA', (.45, -.5, 2.2), p, 16, COOL, .3); light('POINT', (.40, -.80, 2.35), None, 24, (1, .68, .38), .05); camera((.20, 2.02, 1.27), (.03, .3, 1.32), 34, p, 2.8); w = vs('back')
    def f(t):
        sw = body(D, t, 2); head(D, track(t, [(0, dict(x=2, z=30, y=2), 0), (B3 + .22, dict(x=11, z=-6, y=-4), .4), (w + 1.0, dict(x=13, z=-9, y=4), .3)]), (sw[0], sw[1] + 2.5 * math.exp(-((t - w - 1.35) / .15) ** 2) + 2 * math.exp(-((t - w - .4) / .15) ** 2)), (.3, -1, 1.4) if t < B3 + .3 else (.22, 1.75, 1.12)); face(D, dict(browInUp=.5, wide=.2, smile=.18), mouth('back', t), blink(t, [B3 + .33, w + .95, w + 2.2]))
    return S, [D], f
def eli_hall(S, x=-.15, y=1.85, rz=-16, lamp=11, moon=3.2, lens=47, cam=(.16, .78, -.05), at=-.085, fs=2.):
    C = K.eli(Q); arms(C); C.base = dict(cx=2, cz=4, sh=4); C.arm.location = (x, y, .012); C.arm.rotation_euler = (0, 0, math.radians(rz)); p = head_pt(C)
    light('AREA', (.85, .75, 1.85), p, moon, COOL, .30); light('AREA', (-.95, 1.25, 1.42), p, lamp, WARM, .22); light('AREA', (.55, 2.9, 2.1), p, 4, COOL, .25); camera((cam[0], cam[1], p.z + cam[2]), (p.x + .03, p.y, p.z + at), lens, p, fs); return C, p
@shot(D1, D2, exposure=.45, zoom=(1.0, 1.04), focus=(.5, .4))
def d2():        # he nods: wait for the word
    S, m = inside(lamp=60, fill=3); C, p = eli_hall(S, x=-.10, y=1.75, rz=-6, lens=42); w = vs('wait')
    def f(t): sw = body(C, t, 1); head(C, dict(x=-9, z=5, y=3), (sw[0], sw[1] + nod(t, w + .95, 9)), (-.05, .4, 1.62)); face(C, track(t, [(0, dict(browInUp=.75, wide=.5, frown=.2), 0), (w + .85, dict(browInUp=.45, wide=.25, press=.25, smile=.12), .3)]), bl=blink(t, [w + .3, w + 1.35]))
    return S, [C], f
def eli_lock(S, x=.46, y=.37): C = K.eli(Q); C.base = dict(cx=6); arms(C, side='L'); C.arm.location = (x, y, .11); C.arm.rotation_euler = (0, 0, math.radians(-4)); return C, C.ik('fore.R', (0, 0, 1), chain=2, pole=(-.1, .9, .3))
TURN = Vector((HX + .002, .022, .955)); RAIL = Vector((.30, .012, 1.470))
def lockcam(): camera((-.36, .74, 1.30), (.34, 0, 1.21), 34, (.35, 0, 1.2), 4.)
def lockhand(C, h, P, w=1.): C.curl('R', 30, 22, fingers=(.45, .8, 1.1, 1.3)); C.tip('R', h, P, (.25, -.95, .12), (.35, .1, -.93), 0, w)
@shot(D2, D3, exposure=.8, zoom=(1.0, 1.05), focus=(.5, .45), hot=lambda S: child(S.turn) + S.chain)
def d3():        # lock, then the chain
    S, m = inside(lamp=60, fill=4); C, h = eli_lock(S); light('AREA', (-.4, 1.3, 1.8), (.3, 0, 1.2), 8, WARM, .3); light('AREA', (-.9, .5, 1.9), (.3, 0, 1.2), 5, COOL, .3); lockcam(); k0, k1 = ve('wait') + .95, ve('wait') + 1.4
    def f(t):
        S.turn.rotation_euler = (0, math.radians(90 * E(k0, k0 + .22, t)), 0); w = 1 - E(k1 - .05, k1 + .28, t); chain(S, w); body(C, t, 1); hold = S.c0[0][0]; P = TURN.lerp(hold + Vector((0, .02, -.17)), E(k0 + .24, k1 - .07, t)) if t < k1 - .05 else (hold + Vector((0, .02, -.17))).lerp(RAIL, E(k1 - .05, k1 + .28, t)); h.location = (.15, .3, .95); lockhand(C, h, P + Vector((0, .02 * (1 - E(D2, D2 + .4, t)), 0))); head(C, dict(x=8, z=-8), (0, 0), P); face(C, FEAR)
    return S, [C], f
@shot(D3, B4, exposure=.95, zoom=(1.0, 1.08), focus=(.5, .5), rain=True, still=True)
def d4():        # alone: one lit window in the rain
    reset(); S = H.M(); m = H.materials(); H.wet(m.path); H.wet(m.road); H.porch(m, S); H.street(m, S); H.night(1.); light('SUN', (0, 0, 10), (3.0, 5.2, 0), .55, (.50, .66, 1), .03, 'moon'); H.house_shell(m, S); H.hall(m, S); H.street_lamp(m, -4.4, -9.4, 900); H.bare_tree(m, 5.0, -4.4, 8, 3); H.bare_tree(m, -5.6, 2.5, 9.5, 5); H.grass_blades(m, (-7, -9), (7, -2.6), 60000)
    light('POINT', (DX_, 1.6, 2.2), energy=70, color=(1, .62, .30), size=.1); light('POINT', (.55, -.62, 2.42), energy=22, color=(1, .66, .36), size=.05); camera((1.9, -13.6, .35), (.18, 0, 2.95), 31); return S, [], STILL
DX_ = H.DX
# ---- clock inserts, the door, the peephole
def clockshot(h, mi):
    S, m = inside(lamp=60, fill=6); clock_to(S, h, mi); light('AREA', (-.4, 1.2, 2.1), (-.885, 0, 1.84), 5, WARM, .3); camera((-.66, .95, 1.80), (-.885, .02, 1.83), 52, (-.885, .02, 1.84), 2.8); return S, [], STILL
E1 = sc(4) + .85; E2 = vs('open3') + .75; E3 = ve('open3') + .15; E4 = ve('open3') + 1.2; E5 = ve('open3') + 3.4; B5 = se(4)
@shot(B4, E1, exposure=.7, zoom=(1.0, 1.05), still=True, dip=1)
def e1(): return clockshot(8, 20)
@shot(E1, E2, exposure=.42, zoom=(1.0, 1.05), focus=(.5, .4))
def e2():        # alone in the hall: a knock
    S, m = inside(lamp=60, fill=2); C, p = eli_hall(S); k = sc(4) + .9
    def f(t): sw = body(C, t, 1); head(C, track(t, [(0, dict(x=6, z=22, y=4), 0), (k + .04, dict(x=-3, z=12, y=2), .2)]), sw, (-.9, 1.2, 1.0) if t < k + .05 else (.30, 0, 1.24)); face(C, track(t, [(0, dict(browInUp=.3), 0), (k + .05, FEAR, .15), (vs('open3') + .1, dict(FEAR, wide=1, jaw=.22), .3)]), bl=blink(t, [k + .75]))
    return S, [C], f
def doorshot(lamp, z=1.30, y=2.5, lens=33): S, m = inside(lamp=lamp, moon=.7, fill=4); light('AREA', (-.6, 1.9, 1.9), (0, 0, 1.1), 7, WARM, .4); camera((-.02, y, z), (.02, 0, 1.12), lens, (.1, 0, 1.1), 4.); return S, m
@shot(E2, E3, exposure=.75, zoom=(1.0, 1.10), focus=(.5, .5), still=True)
def e3(): S, m = doorshot(45); return S, [], STILL       # nobody touches the door
def eli_peep(S, y=.42):
    C = K.eli(Q); C.base = dict(cx=5); arms(C); C.arm.location = (-.05, y, .045); C.arm.rotation_euler = (0, 0, math.radians(1)); return C
@shot(E3, E4, exposure=.72, zoom=(1.0, 1.06), focus=(.6, .4))
def e4():        # his eye goes to the peephole
    S, m = inside(lamp=55, fill=4); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('dadoF2')]; C = eli_peep(S); p = head_pt(C); h = C.ik('fore.R', (0, 0, 1), chain=2, pole=(-.8, .9, .5)); light('AREA', (-.75, .25, 1.7), p, 6, WARM, .3); rim(light('AREA', (.8, 1.1, 2.1), p, 7, COOL, .3)); camera((-1.0, .30, 1.30), (-.02, .24, 1.22), 27, p, 3.2)
    def f(t):
        r = E(E3 + .1, E4 - .25, t); C.arm.location.y = .46 - .13 * r; sw = body(C, t, 1); C.rot('chest', x=5 + 4 * r); C.curl('R', 8, 12); h.location = (-.24, .10, 1.10); C.tip('R', h, (-.22, -.012, 1.20), (.05, -.25, 1), (0, -1, -.1), 1); head(C, dict(x=-4 - 2 * r), sw, (-.05, -.2, 1.30)); face(C, dict(FEAR, jaw=.05))
    return S, [C], f
def peepcam():
    c = camera((H.DX, -.24, 1.32), (H.DX, -1.75, .30), 20); d = c.data; d.type = 'PANO'; d.panorama_type = 'FISHEYE_EQUISOLID'; d.fisheye_lens = 8.6; d.fisheye_fov = math.radians(178); d.sensor_width = 20.25; d.sensor_height = 36; d.sensor_fit = 'VERTICAL'
def porchset():
    reset(); S = H.M(); m = H.materials(); H.wet(m.path); H.wet(m.road); H.porch(m, S); H.street(m, S); H.night(.45); light('SUN', (0, 0, 10), (3.0, 5.2, 0), .55, (.50, .66, 1), .03, 'moon'); H.neighbour(m, S); H.street_lamp(m, -2.6, -9.6, 2600); H.house_shell(m, S, name='o'); light('POINT', (.40, -.80, 2.45), energy=30, color=(1, .68, .38), size=.05, name='porchl'); return S, m
YARD = [(.12, .27), (.88, .27), (.90, .43), (.60, .47), (.40, .47), (.10, .43)]
@shot(E4, E5, exposure=.9, zoom=(1.0, 1.05), focus=(.5, .5), rain=YARD, peep=True, still=True)
def p1(): S, m = porchset(); peepcam(); return S, [], STILL        # empty porch, dry mat
@shot(E5, B5, exposure=.5, zoom=(1.0, 1.0))
def e5():        # he backs away: he knows this trick
    S, m = inside(lamp=50, fill=3); C, p = eli_hall(S, x=-.05, y=.85, rz=172, lamp=0, moon=0, lens=48, cam=(.20, 2.45, .0), at=-.07); [setattr(o.data, 'energy', 0) for o in bpy.data.objects if o.type == 'LIGHT' and abs(o.location.x - .55) < .01]; light('AREA', (-.85, 1.75, 1.6), p, 9, WARM, .3); light('AREA', (.7, 1.9, 1.7), p, 1.2, COOL, .4)
    def f(t): u = t - E5; sw = body(C, t, 1, .4, 1.3); head(C, track(u, [(0, dict(x=2, z=-52, y=-3), 0), (.40, dict(x=1, z=3, y=3), .5)]), (sw[0] + 5 * math.sin(6.283 * 1.1 * u) * E(.85, 1.0, u), sw[1]), (0, 0, 1.3) if u < .5 else (.10, 2.4, 1.2)); face(C, dict(FEAR, frown=.45), bl=blink(u, [.52]))
    return S, [C], f
F1 = sc(5) + .62; F2 = vs('back2') + .85; F3 = ve('back2') + 1.4; F4 = ve('back2') + 4.2; B6 = se(5)
@shot(B5, F1, exposure=.7, zoom=(1.0, 1.04), still=True)
def f1(): return clockshot(8, 40)
@shot(F1, F2, exposure=1.0, zoom=(1.0, 1.08), focus=(.5, .55), still=True)
def f2():        # light under the door - and no feet in front of it
    S, m = inside(lamp=40, moon=.5, fill=3); light('AREA', (DX_, -.55, .16), (DX_, .4, .0), 50, (.62, .76, 1), .5, 'crack'); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('rug')]; S.door.location.z = .014; light('AREA', (-.7, 1.6, 1.4), (0, 0, .4), 7, WARM, .4); camera((-.20, 1.05, .10), (-.05, 0, .20), 36, (-.05, 0, .1), 4.); return S, [], STILL
@shot(F2, F3, exposure=.40, zoom=(1.0, 1.10), focus=(.5, .36))
def f3():        # it was listening when she left
    S, m = inside(lamp=45, fill=2); C, p = eli_hall(S, x=.0, y=1.5, rz=4, lamp=8, moon=4, lens=58, cam=(-.05, .42, .0), at=-.03, fs=2.); w = ve('back2')
    def f(t): sw = body(C, t, 1, .4, 1.3); head(C, track(t, [(0, dict(x=1, z=-4), 0), (w + .05, dict(x=-5, z=5, y=-4), .3), (w + .75, dict(x=2, z=2), .4)]), sw, (.2, 0, 1.24)); face(C, track(t, [(0, dict(FEAR, jaw=.12), 0), (w - .55, dict(FEAR, wide=1, browInUp=1), .3), (w + .10, dict(FEAR, wide=1, browInUp=1, jaw=.42), .12), (w + .7, dict(FEAR, jaw=.15), .4)]), bl=blink(t, [F2 + .55, w + .62]))
    return S, [C], f
@shot(F3, F4, exposure=.9, zoom=(1.12, 1.24), focus=(.5, .62), rain=YARD, peep=True, still=True, src='p1')
def p2(): pass
@shot(F4, B6, exposure=.85, zoom=(1.0, 1.05), focus=(.45, .5))
def f5():        # small in the hall, the dark stairs beside him
    S, m = inside(lamp=40, fill=3); C = K.eli(Q); arms(C); C.arm.location = (-.02, 1.05, .012); C.base = dict(cx=3); camera((-.28, 5.15, 1.30), (.12, 0, 1.22), 26, (0, 1, 1), 5.6); light('AREA', (-.7, 2.4, 2.0), (0, 1, 1), 5, WARM, .3)
    def f(t): u = t - F4; sw = body(C, t, 1); head(C, track(u, [(0, dict(x=0), 0), (.35, dict(x=1, z=-34), .6)]), sw, (0, 0, 1.2)); face(C, FEAR)
    return S, [C], f
# ---- nine o'clock
G1 = sc(6) + 1.72; G2 = ve('blue2') + 1.32; G3 = ve('blue2') + 2.75; B7 = se(6)
@shot(B6, G1, exposure=.7, zoom=(1.0, 1.08), still=True, dip=1)
def g1(): return clockshot(9, 0)
@shot(G1, G2, exposure=.45, zoom=(1.0, 1.08), focus=(.5, .4))
def g2():        # the word: he believes it
    S, m = inside(lamp=60, fill=3); C, p = eli_hall(S, x=-.12, y=1.70, rz=-8, lamp=13, lens=50); k, w = sc(6) + 2.0, ve('blue2')
    def f(t): sw = body(C, t, 1); head(C, track(t, [(0, dict(x=5, z=10), 0), (k + .05, dict(x=-3, z=2, y=-3), .2), (w + .1, dict(x=-6, z=0, y=5), .5)]), sw, (.25, 0, 1.24)); face(C, track(t, [(0, dict(browInUp=.4, wide=.1), 0), (k + .05, FEAR, .15), (w - .25, dict(wide=.7, browOutUp=.6, browInUp=.5, jaw=.18), .3), (w + .45, dict(smile=.75, squint=.2, browInUp=.6, jaw=.10), .5)]), bl=blink(t, [k + .6, w + .4, w + 1.0]))
    return S, [C], f
@shot(G2, G3, exposure=.8, zoom=(1.0, 1.05), focus=(.5, .45), hot=lambda S: child(S.turn) + S.chain, src_plate=None)
def g3():        # no, no, no: the chain comes off
    S, m = inside(lamp=60, fill=4); C, h = eli_lock(S); light('AREA', (-.4, 1.3, 1.8), (.3, 0, 1.2), 8, WARM, .3); light('AREA', (-.9, .5, 1.9), (.3, 0, 1.2), 5, COOL, .3); lockcam(); k = ve('blue2') + 1.6; S.turn.rotation_euler = (0, math.radians(90), 0)
    def f(t):
        w = E(k + .02, k + .42, t); chain(S, w); body(C, t, 1); hold = S.c0[0][0]; low = hold + Vector((0, .02, -.17)); P = RAIL.lerp(low, w) if t < k + .5 else low.lerp(TURN + Vector((0, .01, 0)), E(k + .55, k + .95, t)); h.location = (.15, .3, .95); lockhand(C, h, P + Vector((0, .05 * (1 - E(G2, k, t)), 0))); head(C, dict(x=8, z=-8), (0, 0), P); face(C, dict(smile=.4))
    return S, [C], f
@shot(G3, B7, exposure=.62, zoom=(1.0, 1.08), focus=(.55, .42))
def g4():        # hand on the lock, smiling
    S, m = inside(lamp=60, fill=5); chain(S, 1); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('dadoF2')]; C = eli_door(S, .40); h = C.ik('fore.R', (0, 0, 1), chain=2, pole=(-.25, .9, .2)); p = head_pt(C); light('AREA', (-.75, .10, 1.55), p, 7, WARM, .35); rim(light('AREA', (.9, 1.2, 2.1), p, 5, COOL, .3)); camera((-1.0, .20, 1.25), (.19, .33, 1.13), 29, p, 3.2); k = ve('blue2') + 3.2
    def f(t): S.turn.rotation_euler = (0, math.radians(90 - 28 * E(k, k + .3, t)), 0); sw = body(C, t, 1); h.location = (.05, .28, .9); lockhand(C, h, TURN); head(C, track(t, [(0, dict(x=5, z=-10), 0), (B7 - .32, dict(x=2, z=-22), .25)]), sw, (HX, 0, 1.0)); face(C, track(t, [(0, dict(smile=.75, squint=.15, browInUp=.4), 0), (B7 - .3, dict(smile=.2, browOutUp=.5, wide=.4), .2)]), bl=blink(t, [G3 + .5]))
    return S, [C], f
# ---- the phone call
def screen(name, on=1.):
    from PIL import Image, ImageDraw, ImageFont
    p = os.environ.get('FILM3D_WORK', '/home/user/v1work') + f'/{name}.png'; im = Image.new('RGB', (540, 1120), (16, 26, 44)); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype((os.environ.get('FILM3D_WORK', '/home/user/v1work') + '/lilita.ttf'), s)
    for y in range(1120): d.line((0, y, 540, y), fill=(18 + y // 60, 30 + y // 40, 58 + y // 22))
    d.text((270, 120), '9:01', font=F(64), anchor='mm', fill=(200, 215, 240)); d.ellipse((150, 250, 390, 490), fill=(176, 52, 60)); d.text((270, 372), 'M', font=F(150), anchor='mm', fill=(255, 240, 230)); d.text((270, 590), 'Mom', font=F(120), anchor='mm', fill=(255, 255, 255)); d.text((270, 690), 'calling...', font=F(54), anchor='mm', fill=(170, 190, 220)); d.ellipse((70, 880, 210, 1020), fill=(208, 60, 58)); d.ellipse((330, 880, 470, 1020), fill=(66, 178, 96)); im.save(p); return p
def phone_obj(st=3.):
    e = bpy.data.objects.new('phone', None); bpy.context.scene.collection.objects.link(e); b = mat_ = H.mat('phb', (.012, .012, .015, 1), .25); H.box('phbody', (-.037, -.077, -.0045), (.037, .077, .0035), b, .004, e)
    o = H.new_mesh('phscr', [(-.034, -.0705, .0038), (.034, -.0705, .0038), (.034, .0705, .0038), (-.034, .0705, .0038)], [(0, 1, 2, 3)], H.glow('phg', (1, 1, 1), st), smooth=False); o.parent = e; uv = o.data.uv_layers.new(name='u'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    nt = o.data.materials[0].node_tree; im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(screen('phone')); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'u'; nt.links.new(u.outputs[0], im.inputs[0]); nt.links.new(im.outputs[0], nt.nodes['Principled BSDF'].inputs['Emission Color']); return e
H1, H2 = vs('bridge') - .35, ve('bridge') + .75
@shot(B7, H1, exposure=.75, zoom=(1.0, 1.07), focus=(.5, .5), hot=lambda S: child(S.ph))
def h1():        # his phone lights up: Mom
    S, m = inside(lamp=30, fill=4); S.ph = phone_obj(1.6); tx, ty = HX0_ + .20, 1.86; S.ph.location = (tx, ty, .840); light('AREA', (tx, ty, .95), (tx, ty, 2), 1.2, (.6, .75, 1), .12); camera((tx + .34, ty + .02, 1.24), (tx + .01, ty, .845), 42, (tx, ty, .84), 2.8)
    def f(t): u = t - B7; bz = (E(.22, .27, u) - E(1.0, 1.1, u)); S.ph.rotation_euler = (0, 0, math.radians(90 - 6 + 2.2 * bz * math.sin(u * 60) + 3 * E(.25, 1.0, u)))
    return S, [], f
HX0_ = H.HX0
def eli_phone(S, **kw):
    C, p = eli_hall(S, **kw); ph = phone_obj(1.2); h = C.ik('fore.R', (0, 0, 1), chain=2, pole=(-.9, 1.6, .4)); return C, p, ph, h
def to_ear(C, ph, h, w=1.):
    a, b, c = hr(C, (-.140, -.012, 1.235)), hr(C, (-.122, -.105, 1.150)), hr(C, (-.40, -.03, 1.22)); up = (a - b).normalized(); out = (c - a).normalized(); ctr = a.lerp(b, .42) + out * .012; y = up; z = -out; z = (z - y * z.dot(y)).normalized(); x = y.cross(z); from mathutils import Matrix
    ph.matrix_world = Matrix.LocRotScale(ctr, Matrix((x, y, z)).transposed().to_quaternion(), None); C.curl('R', 40, 20, fingers=(.8, .9, 1, 1.1)); h.location = ctr + out * .05 - Vector((0, 0, .08)); C.tip('R', h, ctr + up * .035 + out * .016 + x * .02, up * .8 + x * .5, -out, 1)
@shot(H1, H2, exposure=.45, zoom=(1.0, 1.06), focus=(.5, .4))
def h2():        # the real Mom is still at the bridge
    S, m = inside(lamp=50, fill=2); C, p, ph, h = eli_phone(S, x=-.12, y=1.70, rz=-10, lens=46, lamp=9); w = vs('bridge'); light('POINT', p + Vector((-.16, -.10, -.02)), None, .35, (.55, .72, 1), .03)
    def f(t): sw = body(C, t, 1, .25, .7); head(C, track(t, [(0, dict(x=2, z=27, y=-5), 0), (w + 1.1, dict(x=0, z=22, y=-3), .5)]), sw, (.6, .9, 1.15) if t < w + 1.25 else (.45, 0, 1.24)); to_ear(C, ph, h); face(C, track(t, [(0, dict(smile=.55, browOutUp=.4, browInUp=.2), 0), (w + .75, dict(browOutUp=.4, browInUp=.5, wide=.4, jaw=.10), .4), (w + 1.7, dict(FEAR, wide=1, jaw=.2), .5)]), bl=blink(t, [w + .3, w + 1.3]))
    return S, [C], f
H3 = ve('word') + .32; FL = .55; H4 = H3 + 3 * FL
@shot(H2, H3, exposure=.38, zoom=(1.0, 1.12), focus=(.5, .36))
def h3():        # total silence. then he says it
    S, m = inside(lamp=40, fill=1.5); C, p = eli_hall(S, x=.0, y=1.5, rz=4, lamp=7, moon=4.5, lens=64, cam=(.10, .40, .02), at=-.02); w = vs('word')
    def f(t): sw = body(C, t, 1, .2, .6); head(C, track(t, [(0, dict(x=1, z=2), 0), (w + 1.0, dict(x=4, z=-3), .5)]), sw, (.15, 0, 1.22) if t < w + 1.55 else (.35, .3, 1.02)); face(C, track(t, [(0, dict(FEAR, wide=1, jaw=.12), 0), (w - .5, dict(FEAR, wide=.75, frown=.42, jaw=.05), .4)]), mouth('word', t), blink(t, [H2 + .7, w + 1.62]))
    return S, [C], f
@shot(H3, H3 + FL, zoom=(2.1, 2.2), focus=(.5, .66), src='p1', still=True, flash=1)
def i1(): pass
@shot(H3 + FL, H3 + 2 * FL, zoom=(1.0, 1.05), focus=(.5, .5), src='p1', still=True, flash=1, peep=True, rain=YARD)
def i2(): pass
@shot(H3 + 2 * FL, H4, zoom=(1.18, 1.32), focus=(.42, .46), src='c5', still=True, flash=1)
def i3(): pass
B8 = se(7)
@shot(H4, B8, exposure=.62, zoom=(1.0, 1.08), focus=(.5, .4))
def h5():        # he turns away from the front door
    S, m = inside(lamp=35, moon=.5, fill=3); C = K.eli(Q); arms(C); C.base = dict(cx=2); C.arm.location = (-.05, .80, .012); camera((-.08, 2.55, 1.28), (-.03, .8, 1.10), 40, (-.05, .8, 1.2), 2.8); q = Vector((-.05, .8, 1.24)); light('AREA', (-.9, 1.7, 1.6), q, 9, WARM, .3); light('AREA', (.75, 1.9, 2.2), q, 6, COOL, .3); k = ve('word') + 2.7
    def f(t): u = t - H4; r = E(.35, 1.75, u); r0 = E(.10, 1.25, u); sw = body(C, t, 1); C.arm.rotation_euler = (0, 0, math.radians(-172 * r)); C.arm.location.z = .012 + .008 * math.sin(math.pi * r) ** 2; head(C, track(t, [(0, dict(x=1, z=-60 * (r0 - r)), 0), (k + .1, dict(x=-9, z=-12 - 60 * (r0 - r), y=-3), .5)]), sw, (-.1, 2.6, 1.2) if t < k + .12 else (.9, 3.2, 2.5)); face(C, track(t, [(0, dict(FEAR), 0), (k + .05, dict(FEAR, wide=1, browInUp=1, jaw=.28), .25)]), bl=blink(t, [H4 + 1.1]))
    return S, [C], f
# ---- upstairs
def stairs(open0=8, lamp=26):
    S, m = inside(lamp=lamp, moon=.3, fill=1.5); y = 6.45; z = 2.86; b = H.box; x0, x1 = .74, 1.46
    for a, c in (((.6, y, z), (x0, y + .1, 5.2)), ((x1, y, z), (1.55, y + .1, 5.2)), ((x0, y, z + 1.98), (x1, y + .1, 5.2))): b('uw', a, c, m.wall, 0)
    for a, c in (((x0 - .08, y - .02, z), (x0, y, z + 2.06)), ((x1, y - .02, z), (x1 + .08, y, z + 2.06)), ((x0, y - .02, z + 1.98), (x1, y, z + 2.06))): b('ut', a, c, m.trim, .004)
    h = S.up = bpy.data.objects.new('updoor', None); bpy.context.scene.collection.objects.link(h); h.location = (x1, y + .04, z); b('ul', (-(x1 - x0) + .004, -.02, .008), (0, .02, 1.975), m.trim, .004, h)
    for z0, z1 in ((.18, .84), (1.0, 1.82)): b('up', (-.60, -.030, z0), (-.12, -.018, z1), m.trim, .010, h)
    b('ub', (-.4, y + 1.6, z), (2.6, y + 1.65, 5.2), H.mat('ubw', H.lin('#5d7288'), .9), 0); b('uf', (-.4, y, z - .05), (2.6, y + 1.65, z), m.floor, 0); b('uc', (-.4, y + .1, 5.0), (2.6, y + 1.65, 5.05), m.ceil, 0); light('POINT', (.72, y + .9, z + .9), None, 42, (1, .62, .30), .12, 'bl'); light('AREA', (1.08, 1.2, 4.6), (1.08, 4.2, 2.6), 14, COOL, .8, 'st'); h.rotation_euler = (0, 0, math.radians(-open0)); return S, m
I1 = ve('come2') + .22; I2 = ve('come2') + 2.42; B9 = se(8)
@shot(B8, I1, exposure=1.1, zoom=(1.0, 1.10), focus=(.5, .36), hot=lambda S: child(S.up) + [o for o in bpy.data.objects if o.name.startswith('landing')], dip=0)
def k1():        # dark stairs; the bedroom door opens by itself
    S, m = stairs(3); camera((1.02, .42, 1.12), (1.09, 6.4, 3.62), 33, (1.1, 5, 3.4), 5.6)
    return S, [], lambda t: setattr(S.up, 'rotation_euler', (0, 0, math.radians(3 + 47 * E(sc(8) + 1.65, sc(8) + 3.0, t))))
@shot(I1, I2, exposure=.55, zoom=(1.0, 1.07), focus=(.5, .4))
def k2():        # hand over his mouth
    S, m = inside(lamp=30, moon=.5, fill=2); C, p = eli_hall(S, x=-.10, y=2.35, rz=-2, lamp=8, moon=5, lens=45, cam=(.30, 1.20, -.06), at=-.09); h = C.ik('fore.R', (0, 0, 1), chain=2, pole=(-.9, 2.0, .5)); k = sc(9) - .6
    def f(t):
        u = t - I1; sw = body(C, t, 1, .5, 1.4); r = E(.05, .42, u); C.arm.location.y = 2.30 + .22 * E(.9, 2.0, u); head(C, track(u, [(0, dict(x=-12, z=22, y=3), 0), (1.45, dict(x=2, z=34, y=-3), .4)]), sw, (1.0, 3.6, 3.0) if u < 1.5 else (.9, 3.7, 1.1)); C.curl('R', 14, 10); M_ = hr(C, (.074, -.176, 1.166)); h.location = p + Vector((-.25, -.16, -.25)); ax = hr(C, (1, .02, .16)) - hr(C, (0, 0, 0)); bk = hr(C, (0, 1, 0)) - hr(C, (0, 0, 0)); C.tip('R', h, M_, ax, bk, 1, r); face(C, dict(FEAR, wide=1, browInUp=1, press=r, jaw=.12 * (1 - r)), bl=blink(u, [1.42]))
    return S, [C], f
def lastset(lamp=5, eli=True):
    S, m = inside(lamp=lamp, fill=0, moon=.3); C = None
    if eli: C = K.eli(Q); C.base = {}; arms(C); C.arm.location = (.915, 3.43, 0); C.arm.rotation_euler = (0, 0, math.radians(188))
    p = Vector((.915, 3.51, 1.236)); light('SPOT', (.40, 5.2, 1.55), p, 90, (.62, .76, 1), .05, 'eyes', spot_size=.42, spot_blend=.9); light('AREA', (-.75, 1.5, 2.2), (.25, .0, 1.0), 9, (1, .74, .48), .3, 'doorfill'); S.beam = light('SPOT', (DX_ - .5, -2.6, 2.9), (DX_ + .5, 2.6, .3), 0, (1, .88, .70), .10, 'headlights', spot_size=1.0, spot_blend=.5); camera((.635, 4.72, p.z + .02), (.635 + .045, 3.6, p.z - .035), 30, p, 5.6); return S, m, C, p
@shot(I2, B9, exposure=.8, zoom=(1.0, 1.04), focus=(.5, .5), box=(0, 0, 1, 1))
def k3():        # the cupboard closes, headlights sweep through the hall
    S, m, C, p = lastset(eli=False); c = ve('come2') + 2.6
    def f(t): u = (t - I2) / (B9 - I2); S.slat.rotation_euler = (0, 0, math.radians(-62 * (1 - over(I2 + .02, c + .10, t, .02)))); S.beam.data.energy = 5500 * math.sin(math.pi * min(1, max(0, u))) ** 1.2; S.beam.location = (DX_ - 1.6 + 3.2 * u, -3.2, 1.35); aim(S.beam, (DX_ + 1.0 - 2.0 * u, 1.0, 2.85))
    return S, [], f
# ---- the real Mom
J1 = ve('real') + .55; J2 = vs('blue3') - .02; J3 = ve('come3') + .12; END = TL['duration']
@shot(B9, J1, exposure=.95, zoom=(1.0, 1.05), focus=(.5, .5), rain=[(.12, .27), (.36, .27), (.34, .45), (.10, .43)], peep=True, box=(.28, .28, .74, .82))
def j1():        # the same picture - and now someone stands there: wet prints on the mat
    S, m = porchset(); D = K.mom(Q); arms(D); D.base = dict(cx=5); D.arm.location = (DX_ + .01, -1.02, 0); D.arm.rotation_euler = (0, 0, math.radians(180)); wetm = H.mat('wetp', (.012, .010, .008, 1), .06)
    for i, (x, y) in enumerate(((-.10, -1.90), (.09, -1.62), (-.10, -1.40), (.09, -1.30))):
        for c, r in (((DX_ + x, y, .012 if y > -1.17 else -.0185), (.042, .062, .0015)), ((DX_ + x, y - .10, .012 if y > -1.17 else -.0185), (.034, .036, .0015))): H.new_mesh('print', *H.ico(c, r, 10), wetm)
    S.mat.data.materials.clear(); S.mat.data.materials.append(H.mat('matwet', H.lin('#54401c'), .45, tex='hessian_230', scale=4, tint=dict(lo=.1, hi=.8, a=.45, b=1.35), nor=1.5, coord='Object'))
    bt = H.mat('boot', H.lin('#1c2a33'), .22); bpy.context.view_layer.update()
    for s in 'LR':
        f_ = D.arm.data.bones[f'foot.{s}']; a = f_.head_local; o = H.new_mesh('boot', *H.ico((a.x, a.y - .075, .045), (.060, .160, .055), 14), bt); o.parent = D.arm; V, F = H.tube([(a.x, a.y, .04), (a.x, a.y, .16), (a.x, a.y + .005, .30)], [.055, .056, .066], 18); o = H.new_mesh('boot', V, F, bt); o.parent = D.arm
    p = head_pt(D); light('AREA', (DX_ + .1, -.30, 1.75), p, 5, (1, .72, .45), .25); w = vs('real'); peepcam()
    def f(t): u = t - B9; sw = body(D, t, 2, .55, 2.2); D.arm.location.y = -1.02 - .34 * (1 - E(0, 1.5, u)); D.arm.location.z = .010 * abs(math.sin(6.283 * 1.2 * u)) * (1 - E(1.2, 1.6, u)); head(D, track(t, [(0, dict(x=10, z=12), 0), (w - .3, dict(x=-2, z=-3, y=4), .3), (w + .55, dict(x=0, z=4, y=-3), .3)]), sw, (DX_, -.1, 1.30)); face(D, dict(browInUp=.75, wide=.4, smile=.1, jaw=.16), mouth('real', t), blink(t, [B9 + .6, w + .5, w + 1.9]))
    return S, [D], f
def eyes_shot(t0, t1, shake):
    S, m, C, p = lastset(); C.rot('head', z=-14, x=-2); S.turn.rotation_euler = (0, math.radians(90), 0); S.chainoff = chain(S, 1); return S, m, C, p
@shot(J1, J2 + .02, exposure=.8, zoom=(1.35, 1.40), focus=(.10, .47))
def j2():        # he shakes his head, no sound comes out
    S, m, C, p = eyes_shot(0, 0, 1)
    def f(t): u = t - J1; head(C, dict(x=-2, z=-10 + 7 * math.sin(6.283 * 1.5 * u) * E(.05, .3, u)), (0, 0), (-.6, 3.62, 1.12)); face(C, dict(wide=1, browInUp=1, browOutUp=.3))
    return S, [C], f
@shot(J2 + .02, J3, exposure=1.1, zoom=(1.18, 1.36), focus=(.52, .33), still=True)
def j3():        # his own voice, from the open door upstairs
    S, m = stairs(62); camera((1.02, .42, 1.12), (1.09, 6.4, 3.62), 33, (1.1, 5, 3.4), 5.6); return S, [], STILL
K_ = ve('come3') + .45
@shot(J3, END, exposure=.8, zoom=(1.0, 1.10), focus=(.35, .47), box=(0, .25, 1, .92))
def j4():        # last image: her key turns
    S, m, C, p = eyes_shot(0, 0, 0); S.beam.data.energy = 1500; light('AREA', (DX_, -.30, .02), (DX_, .6, 0), 14, (1, .9, .75), .5, 'crack')
    def f(t): u = t - J3; S.turn.rotation_euler = (0, math.radians(90 - 90 * E(K_, K_ + .35, t)), 0); lever(S, -34 * E(K_ + .9, K_ + 1.15, t) + 34 * E(K_ + 2.4, K_ + 2.8, t)); S.door.rotation_euler = (0, 0, math.radians(7 * E(K_ + 1.1, K_ + 2.3, t))); body(C, t, 1, .3, .4); near = E(vs('end2') - .2, vs('end2') + .15, t); head(C, dict(x=-2, z=-14 + 9 * near), (0, 0), (-1.0, 3.62, 1.12) if t < vs('end2') else (.55, 5.4, 1.24)); face(C, dict(wide=.85 + .15 * E(K_, K_ + .2, t), browInUp=1, browOutUp=.3), bl=blink(t, [J3 + 1.9, J3 + 4.4, vs('end2') - .05]))
    return S, [C], f

def region(cam, obs, chars, W, Ht):
    s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); lo = np.array([1., 1.]); hi = np.array([0., 0.]); L = list(obs)
    for C in chars: L += [o for o in bpy.data.objects if o.parent and o.type in ('MESH', 'CURVES') and (o.parent == C.arm)]
    for o in L:
        if o.type not in ('MESH', 'CURVES'): continue
        e = o.evaluated_get(dg)
        for c in e.bound_box:
            p = w2c(s, cam, o.matrix_world @ Vector(c))
            if p.z > .05: lo = np.minimum(lo, (p.x, p.y)); hi = np.maximum(hi, (p.x, p.y))
    return lo, hi
def settings(w, h, spp, ex):
    s = bpy.context.scene; c = s.cycles; s.render.resolution_x = w; s.render.resolution_y = h; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 10; c.transmission_bounces = 4; c.sample_clamp_indirect = 3; c.blur_glossy = .8; c.caustics_reflective = c.caustics_refractive = False; c.seed = 3
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = ex; s.render.image_settings.file_format = 'PNG'; s.render.use_persistent_data = True
def shoot(path):
    t = time.time(); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); return time.time() - t
if __name__ == '__main__':
    n = sys.argv[1]; SC = float(sys.argv[2] or .6667); spp = int(sys.argv[3] or 12); ev = int(sys.argv[4] or 2); test = [float(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
    fn, a, b, kw = SHOTS[n]; S, chars, anim = fn(); n[0] in CLK and hasattr(S, 'clock') and clock_to(S, *CLK[n[0]]); W, Ht = int(1080 * SC), int(1920 * SC); cam = bpy.context.scene.camera; s = bpy.context.scene; R = s.render; settings(W, Ht, spp, kw.get('exposure', 0))
    if test:
        os.makedirs((os.environ.get('FILM3D_WORK', '/home/user/v1work') + '/test'), exist_ok=True)
        for u in test: anim(a + u); [print(C.name, [tuple(round(x, 3) for x in e.location) for e in C.eyes]) for C in chars]; bpy.context.view_layer.update(); d = shoot(os.environ.get('FILM3D_WORK', '/home/user/v1work') + f'/test/{n}_{u:.2f}.png'); print('TEST', n, u, round(d, 1), flush=True)
        sys.exit()
    D = FR + n + '/'; os.makedirs(D, exist_ok=True)
    if kw.get('still'):
        if not os.path.exists(D + 'plate.png'): anim(a); s.cycles.samples = spp * 4; print(n, 'still', round(shoot(D + 'plate.png'), 1), flush=True)
        print('DONE', n, flush=True); sys.exit()
    F = sorted({*range(0, int(round((b - a) * 24)) + ev, ev), *(json.load(open(D + 'extra.json')) if os.path.exists(D + 'extra.json') else [])}); lo = np.array([1., 1.]); hi = np.array([0., 0.])
    for i in ([] if 'box' in kw else F[::2] + [F[-1]]): anim(a + i / 24); bpy.context.view_layer.update(); l, h = region(cam, kw['hot'](S) if 'hot' in kw else [], chars, W, Ht); lo = np.minimum(lo, l); hi = np.maximum(hi, h)
    lo = np.clip(lo - .02, 0, 1); hi = np.clip(hi + .02, 0, 1); box = list(kw['box']) if 'box' in kw else [float(x) for x in (*lo, *hi)]; json.dump(dict(box=box, frames=F, w=W, h=Ht), open(D + 'meta.json', 'w')); print(n, 'box', np.round(box, 2), len(F), 'frames', flush=True)
    if not os.path.exists(D + 'plate.png'): anim(a); s.cycles.samples = spp * 4; print('plate', round(shoot(D + 'plate.png'), 1), flush=True); s.cycles.samples = spp
    R.use_border = True; R.use_crop_to_border = True; R.border_min_x, R.border_min_y, R.border_max_x, R.border_max_y = box
    for i in F:
        p = f'{D}f{i:04d}.png'
        if os.path.exists(p): continue
        anim(a + i / 24); bpy.context.view_layer.update(); d = shoot(D + 'tmp.png'); os.rename(D + 'tmp.png', p); print(n, i, round(d, 1), flush=True)
    print('DONE', n, flush=True)
