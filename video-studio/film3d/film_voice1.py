"""voice1 as a FILM: python film_voice1.py SHOT [scale] [spp] [every] [test t,t,..]
Every shot = a set with a locked camera + anim(t). The first frame is rendered whole (the plate), all other frames only inside the box where something moves
(Cycles border render, same light = no compositing tricks). Resumable: finished frames are skipped. film_cut.py puts frames, camera drift, rain and captions together."""
import sys, math, json, os, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); sys.argv += [''] * 0
import numpy as np, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
from film_tools import *
import cast_voice1 as K, set_voice1 as H
EP = H_ + '/../episodes/voice1/'; TL = json.load(open(EP + 'timeline.json')); MO = json.load(open(EP + 'mouth.json')); VO = TL['vo']; FR = '/home/user/v1work/frames/'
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
    f['blink'] = max(f.get('blink', 0), bl); f['wide'] = f.get('wide', 0) * (1 - bl); [f.__setitem__(q, f.get(q, 0) * (1 - .6 * bl)) for q in ('browInUp', 'browOutUp')]; C.set_face(**f)
    C.eb = getattr(C, 'eb', None) or [e.location.copy() for e in C.eyes]        # the eyeball sinks back while the lids close, so no white shows at the corners
    for e, b in zip(C.eyes, C.eb): e.location = b + Vector((0, .010 * bl, 0)); e.scale = (1 - .10 * bl,) * 3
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
    fn, a, b, kw = SHOTS[n]; S, chars, anim = fn(); W, Ht = int(1080 * SC), int(1920 * SC); cam = bpy.context.scene.camera; s = bpy.context.scene; R = s.render; settings(W, Ht, spp, kw.get('exposure', 0))
    if test:
        os.makedirs('/home/user/v1work/test', exist_ok=True)
        for u in test: anim(a + u); [print(C.name, [tuple(round(x, 3) for x in e.location) for e in C.eyes]) for C in chars]; bpy.context.view_layer.update(); d = shoot(f'/home/user/v1work/test/{n}_{u:.2f}.png'); print('TEST', n, u, round(d, 1), flush=True)
        sys.exit()
    D = FR + n + '/'; os.makedirs(D, exist_ok=True); F = sorted({*range(0, int(round((b - a) * 24)) + ev, ev), *(json.load(open(D + 'extra.json')) if os.path.exists(D + 'extra.json') else [])}); lo = np.array([1., 1.]); hi = np.array([0., 0.])
    for i in F[::2] + [F[-1]]: anim(a + i / 24); bpy.context.view_layer.update(); l, h = region(cam, kw['hot'](S) if 'hot' in kw else [], chars, W, Ht); lo = np.minimum(lo, l); hi = np.maximum(hi, h)
    lo = np.clip(lo - .02, 0, 1); hi = np.clip(hi + .02, 0, 1); box = [float(x) for x in (*lo, *hi)]; json.dump(dict(box=box, frames=F, w=W, h=Ht), open(D + 'meta.json', 'w')); print(n, 'box', np.round(box, 2), len(F), 'frames', flush=True)
    if not os.path.exists(D + 'plate.png'): anim(a); s.cycles.samples = spp * 4; print('plate', round(shoot(D + 'plate.png'), 1), flush=True); s.cycles.samples = spp
    R.use_border = True; R.use_crop_to_border = True; R.border_min_x, R.border_min_y, R.border_max_x, R.border_max_y = box
    for i in F:
        p = f'{D}f{i:04d}.png'
        if os.path.exists(p): continue
        anim(a + i / 24); bpy.context.view_layer.update(); d = shoot(D + 'tmp.png'); os.rename(D + 'tmp.png', p); print(n, i, round(d, 1), flush=True)
    print('DONE', n, flush=True)
