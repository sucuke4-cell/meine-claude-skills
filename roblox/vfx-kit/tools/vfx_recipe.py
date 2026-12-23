#!/usr/bin/env python3
"""vfx_recipe.py <recipe.json> <model.json> [--tex folder]: our OWN effect from building blocks + our own uploaded textures (no rights problem).
The model works with preview/play.mjs, vfx_score.py, vfx_to_luau.py and verify_luau.py. --tex copies our textures there for the preview.
Recipe: {"name":"VioletStorm","color":"#8a4dff","dark":"#12002e","seed":1,"blocks":[{"block":"ground","size":16}, {"block":"limbs"}, ...]}
Every block takes: color, power (brightness x), size (studs), amount (rate x), speed. Raw layer: {"block":"layer","at":[x,y,z],"tex":"shard", <any ParticleEmitter property>}.
Blocks: ground limbs glow sparks embers smoke curtain flare storm suction portal lightning slashes burst"""
import json, sys, re, os, math, random, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(HERE)
KNOWN = re.findall(r'^\t(\w+) = "(?:rbxassetid://(\d+))?"', open(KIT + '/src/VfxKit/Textures.luau').read(), re.M); IDS = {n: 'rbxassetid://' + i if i else f'vfxkit://{k}' for k, (n, i) in enumerate(KNOWN)}   # vfxkit:// = drawn, not uploaded yet: preview only
R = json.load(open(sys.argv[1])); rnd = random.Random(R.get('seed', 1)); I = {}; ONE = [1, 0, 0, 0, 1, 0, 0, 0, 1]
rgb = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
mix = lambda a, b, k: '#' + ''.join('%02x' % round((x * (1 - k) + y * k) * 255) for x, y in zip(rgb(a), rgb(b)))
def add(cls, name, parent, **p):
    i = len(I) + 1; I[i] = dict(id=i, cls=cls, parent=parent, kids=[], props=dict(Name=name, **p))
    if parent in I: I[parent]['kids'].append(i)
    return i
def part(name, parent, pos, size, tr=0): return add('Part', name, parent, CFrame=dict(pos=pos, rot=ONE), size=size, Transparency=tr, Color3uint8=[.62, .64, .7])
ROOT = add('Model', R.get('name', 'Effect'), 0); HRP = part('HumanoidRootPart', ROOT, [0, 3, 0], [2, 2, 1], 1)
LIMB = {n: part(n, ROOT, p, s) for n, p, s in (('Torso', [0, 3, 0], [2, 2, 1]), ('Head', [0, 4.6, 0], [2, 1, 1]), ('Left Arm', [-1.5, 3, 0], [1, 2, 1]), ('Right Arm', [1.5, 3, 0], [1, 2, 1]), ('Left Leg', [-.5, 1, 0], [1, 2, 1]), ('Right Leg', [.5, 1, 0], [1, 2, 1]))}
def spot(x, y, z, rot=ONE, name='Spot'): return add('Attachment', name, HRP, CFrame=dict(pos=[x, y - 3, z], rot=rot))
def turn(a): c, s = math.cos(a), math.sin(a); return [c, 0, s, 0, 1, 0, -s, 0, c]
IN = [[0, 1], [.45, 0], [1, 1]]; SOFT = lambda o: [[0, 1], [.45, 1 - o], [1, 1]]; GROW = lambda s: [[0, 0], [.13, s * .15], [.5, s * .56], [1, s]]; FLAT = lambda s: [[0, s], [1, s]]
z = [0.]
def layer(at, name, tex, color, life=(1, 1), rate=5, size=2., tr=IN, power=5., **p):
    z[0] += .001; c = color if isinstance(color, list) else [color, color]; burst = p.pop('burst', None)
    size = FLAT(size) if isinstance(size, (int, float)) else size; tex = tex if tex in IDS else sys.exit(f'unknown texture {tex}; we have: {", ".join(IDS)}')
    d = dict(Texture=IDS[tex], Color=[[k / (len(c) - 1), *rgb(h)] for k, h in enumerate(c)], Lifetime=list(life), Rate=rate, Size=[[*k, 0][:3] for k in size], Transparency=[[*k, 0][:3] for k in tr], Brightness=power, LightEmission=1, LightInfluence=0, ZOffset=z[0], Speed=[.001, .001], SpreadAngle=[0, 0], Orientation=0, EmissionDirection=1, LockedToPart=True, Rotation=[0, 360], RotSpeed=[0, 0], Acceleration=[0, 0, 0], Drag=0, TimeScale=1, Squash=[[0, 0, 0], [1, 0, 0]], FlipbookLayout=2 if 'flip' in tex else 0, FlipbookMode=1 if 'flip' in tex else 0, FlipbookBlendFrames='flip' in tex and 'bolt' not in tex, FlipbookFramerate=[1, 1], Enabled=not burst, AttributesSerialize=dict(EmitCount=burst[0], EmitDelay=burst[1]) if burst else {})
    d.update({k: ([list(x) if isinstance(x, (list, tuple)) else x for x in v] if isinstance(v, (list, tuple)) else v) for k, v in p.items()}); return add('ParticleEmitter', name, at, **d)
def ground(b, c, dk, s, pw, am, sp):
    a = spot(*b.get('at', [0, .12, 0])); f = dict(Orientation=3); w = '#ffffff'
    layer(a, 'ink', 'nebula', dk, (1.6, 2), 3 * am, GROW(s * 1.15), SOFT(.85), 1, LightEmission=0, RotSpeed=[-30, 30], **f)
    layer(a, 'wash', 'glow_soft', c, (1.4, 1.6), 3 * am, GROW(s * 1.2), SOFT(.4), .8 * pw, **f)
    for k, (t, g, r, o, p0, rs) in enumerate((('swirl_ring', 1, 1.4, .7, 1.6, 60), ('swirl_arc', .9, 2.4, .8, 2.2, 220), ('swirl_arc', .62, 2.6, .8, 3.2, -300), ('flip_wisp_ring_4x4', 1.05, 2, .9, 2, 40), ('flip_wisp_ring_4x4', .6, 2.4, .9, 3, -70), ('flip_shock_4x4', .75, 1.2, .5, 1.5, 20), ('dust_ring', 1.2, 2, 1, 9, 30), ('dust_ring', .8, 2, 1, 13, -45), ('web_electric', .85, 2.2, .6, 2.4, 25), ('web_electric', .5, 2.2, .7, 4, -35), ('nebula', .9, 2, .45, 1.4, 50), ('rays_burst', .7, 1.5, .4, 2, 90), ('ring_thin', 1, .9, .7, 3, 0))):
        layer(a, f'ring{k}', t, mix(c, w, .08 * (k % 4)), (1.2, 1.6), r * am, GROW(s * g), SOFT(o), p0 * pw, RotSpeed=[rs * sp * .7, rs * sp], **f)
    if b.get('runes'): layer(a, 'runes', 'ring_runes', mix(c, '#ffffff', .25), (3, 3), 1, FLAT(s * .55), SOFT(.6), 2.2 * pw, RotSpeed=[35 * sp, 35 * sp], **f)
def limbs(b, c, dk, s, pw, am, sp):
    for n, i in LIMB.items():
        q = .6 if n == 'Head' else 1
        layer(i, 'dark smoke', 'flip_smoke_4x4', dk, (.8, 1.3), 5 * am, [[0, .8 * s], [1, 2 * s]], SOFT(.55), 1, LightEmission=0, LockedToPart=False, Speed=[.5, 1.5], Acceleration=[0, 3 * sp, 0], RotSpeed=[-60, 60], ZOffset=-.6)
        layer(i, 'flame', 'flip_flame_4x4', c, (.5, .9), 8 * am * q, [[0, 1.2 * s], [1, 2.4 * s]], SOFT(.75), 2.6 * pw, Rotation=[-15, 15], LockedToPart=False, Speed=[1, 2.5], Acceleration=[0, 7 * sp, 0], RotSpeed=[-20, 20], ZOffset=-.3)
        layer(i, 'dots', 'glow_soft', mix(c, '#ffffff', .5), (.8, 1.8), 6 * am, [[0, .18 * s], [1, 0]], [[0, 0], [1, 0]], 14 * pw, LockedToPart=False, Speed=[.3, 1.2], SpreadAngle=[180, 180], Acceleration=[0, 4 * sp, 0], Drag=.6)
        layer(i, 'crackle', 'flip_bolt_4x4', mix(c, '#ffffff', .4), (.25, .45), 1.6 * am, [[0, 1.6 * s], [1, 2 * s]], [[0, 0], [1, .4]], 5 * pw, ZOffset=1)
        layer(i, 'front flame', 'flip_flame_4x4', c, (.45, .8), 6 * am * q, [[0, .9 * s], [1, 1.9 * s]], SOFT(.7), 2 * pw, Rotation=[-15, 15], LockedToPart=False, Speed=[.6, 1.6], Acceleration=[0, 5 * sp, 0], ZOffset=.9)
        layer(i, 'skin', 'flip_skin_4x4', c, (.7, 1.1), 4 * am, 2.5 * s * q, SOFT(.9), 2.6 * pw, RotSpeed=[-15, 15], ZOffset=.8)
        layer(i, 'tint', 'glow_soft', dk, (1, 1), 4, 3 * s * q, SOFT(.55), 1, LightEmission=0, ZOffset=.7)
        layer(i, 'shell', 'glow_soft', c, (.8, 1), 3, 2.6 * s * q, SOFT(.35), 1.6 * pw, ZOffset=-1)
def glow(b, c, dk, s, pw, am, sp):
    a = spot(*b.get('at', [0, 3, 0])); layer(a, 'big glow', 'glow_soft', c, (2, 2), 2, s * 1.4, SOFT(.22), 1.3 * pw, ZOffset=-2); layer(a, 'inner glow', 'glow_soft', mix(c, '#ffffff', .2), (1.4, 1.4), 3, s * .7, SOFT(.25), 2 * pw, ZOffset=-1.6); layer(a, 'rays', 'rays_burst', c, (1.8, 1.8), 1.5, s * 1.3, SOFT(.4), 1.6 * pw, RotSpeed=[-25, 25], ZOffset=-1.8); layer(a, 'wisps', 'flip_wisp_ring_4x4', c, (1.2, 1.6), 1.5 * am, s * .95, SOFT(.6), 2.4 * pw, RotSpeed=[-60, 60], ZOffset=-1.7)
def sparks(b, c, dk, s, pw, am, sp):
    a = part('SparkZone', ROOT, b.get('at', [0, 2, 0]), [s, 4, s], 1); f = dict(LockedToPart=False)
    layer(a, 'streaks', 'spark_streak', mix(c, '#ffffff', .3), (.5, 1), 14 * am, [[0, .9], [1, .2]], IN, 10 * pw, Orientation=1, Rotation=[0, 0], Speed=[4 * sp, 11 * sp], Drag=1, Squash=[[0, .6], [1, 1.4]], **f)
    layer(a, 'glints', 'glint_star4', mix(c, '#ffffff', .6), (.4, .8), 5 * am, [[0, 0], [.4, 1.3], [1, 0]], [[0, 0], [1, 0]], 12 * pw, Speed=[.2, 1], **f)
    layer(a, 'shards', 'shard', [mix(c, '#ffffff', .3), c], (1, 2), 5 * am, [[0, 0], [.2, .45], [1, 0]], [[0, 0], [1, 0]], 5 * pw, Speed=[1, 4 * sp], RotSpeed=[-200, 200], Drag=.8, Acceleration=[0, 1.5, 0], **f)
def embers(b, c, dk, s, pw, am, sp): layer(part('EmberZone', ROOT, b.get('at', [0, 1, 0]), [s, 1, s], 1), 'embers', 'glow_soft', [mix(c, '#ffffff', .6), c], (1.5, 3), 16 * am, [[0, 0], [.1, .22], [1, 0]], [[0, 0], [1, 0]], 16 * pw, LockedToPart=False, Speed=[1, 4 * sp], SpreadAngle=[25, 25], Acceleration=[.6, 2, 0], Drag=.4)
def smoke(b, c, dk, s, pw, am, sp): layer(spot(*b.get('at', [0, .6, 0])), 'smoke', 'flip_smoke_4x4', b.get('color', dk), (1.6, 2.6), 9 * am, [[0, s * .25], [1, s * .7]], SOFT(.7), pw, LightEmission=0, LockedToPart=False, Speed=[2, 5 * sp], SpreadAngle=[80, 80], Drag=1.5, RotSpeed=[-40, 40])
def curtain(b, c, dk, s, pw, am, sp):   # torn cloth left and right; open in front and behind so the figure is always free
    N = b.get('parts', 10); gap = math.radians(b.get('gap', 42))
    for k in range(N):
        h = N // 2; n = (k // h) * math.pi - math.pi / 2 + gap + (math.pi - 2 * gap) * (k % h) / max(1, h - 1); q = .75 + .45 * rnd.random(); a = spot(math.cos(n) * s * .85, s * .5 * q, math.sin(n) * s * .85, name='Curtain'); f = dict(Orientation=1, Rotation=[0, 0], Squash=FLAT(.45))
        layer(a, 'cloth dark', 'flip_curtain_4x4', dk, (2, 2.8), 1.2 * am, s * q, SOFT(.75), 1, LightEmission=0, ZOffset=-2.2, **f)
        layer(a, 'cloth', 'flip_curtain_4x4', mix(c, dk, .35), (1.6, 2.4), 1.6 * am, s * .95 * q, SOFT(.5), pw, LightEmission=.3, ZOffset=-2, **f)
        layer(a, 'cloth lit', 'flip_curtain_4x4', c, (1.2, 1.8), .8 * am, s * .8 * q, SOFT(.45), 1.6 * pw, ZOffset=-1.8, **f)
def flare(b, c, dk, s, pw, am, sp):
    a = spot(*b.get('at', [0, 3.2, 0]))
    for k, (t, g, q, p0) in enumerate((('glow_soft', 1.5, -4, 3), ('glint_star4', 1, -.5, 6), ('spark_streak', 1.6, 0, 5), ('glow_soft', .35, 0, 10))): layer(a, f'flare{k}', t, mix(c, '#ffffff', .15 * k), (2, 2), 2, s * g, SOFT(.5), p0 * pw, Rotation=[90, 90] if t == 'spark_streak' else [0, 0], Squash=FLAT(q), ZOffset=1 + k * .01)
def storm(b, c, dk, s, pw, am, sp):
    N = b.get('parts', 14)
    for k in range(N):
        n = k * math.tau / N; P = [math.cos(n) * s, b.get('height', 9), math.sin(n) * s]; t = [-math.sin(n), 0, math.cos(n)]; ac = [-math.cos(n) * 4 * sp, 0, -math.sin(n) * 4 * sp]; i = part('Storm', ROOT, P, [3, 1.5, 3], 1); I[i]['props']['CFrame']['rot'] = turn(-n)
        layer(i, 'dark cloud', 'nebula', dk, (1.6, 2.2), 4 * am, s * .65, SOFT(.8), 1, LightEmission=0, LockedToPart=False, EmissionDirection=2, Speed=[4 * sp, 6 * sp], Acceleration=ac, RotSpeed=[-30, 30], ZOffset=-1)
        layer(i, 'lit cloud', 'nebula', c, (1.4, 2), 2.4 * am, s * .5, SOFT(.4), 1.2 * pw, LockedToPart=False, EmissionDirection=2, Speed=[5 * sp, 8 * sp], Acceleration=ac, RotSpeed=[-60, 60])
        layer(i, 'bolt', 'flip_bolt_4x4', mix(c, '#ffffff', .5), (.2, .4), .7 * am, s * .5, [[0, 0], [1, .3]], 12 * pw)
        layer(i, 'web', 'web_electric', mix(c, '#ffffff', .2), (.5, .9), .8 * am, s * .45, SOFT(.7), 5 * pw, RotSpeed=[-20, 20])
        layer(i, 'puff', 'flip_smoke_4x4', mix(dk, c, .35), (1.2, 1.8), 2 * am, [[0, s * .2], [1, s * .45]], SOFT(.8), 1.2 * pw, LightEmission=.2, LockedToPart=False, EmissionDirection=2, Speed=[4 * sp, 7 * sp], Acceleration=ac)
        layer(i, 'dust', 'glow_soft', mix(c, '#ffffff', .5), (.8, 1.6), 5 * am, [[0, 0], [.2, .3], [1, 0]], [[0, 0], [1, 0]], 14 * pw, LockedToPart=False, EmissionDirection=2, Speed=[6 * sp, 12 * sp], SpreadAngle=[25, 25], Acceleration=ac)
        layer(i, 'wind', 'spark_streak', mix(c, '#ffffff', .2), (.6, 1), 3 * am, 2.4, IN, 5 * pw, LockedToPart=False, Orientation=2, Rotation=[0, 0], EmissionDirection=2, Speed=[12 * sp, 18 * sp], Acceleration=ac, Squash=FLAT(1.3))
def suction(b, c, dk, s, pw, am, sp):
    a = spot(*b.get('at', [0, 5, 0])); SHR = lambda g: [[0, s * g], [1, 0]]
    for k, t in enumerate(('swirl_arc', 'swirl_arc', 'nebula', 'flip_wisp_ring_4x4', 'swirl_ring', 'dust_ring')): layer(a, f'suck{k}', t, dk if k % 2 == 0 else c, (.8, 1.2), 5 * am, SHR(1.5 - .12 * k), SOFT(.85), 1 if k % 2 == 0 else 2.2 * pw, LightEmission=0 if k % 2 == 0 else 1, RotSpeed=[500 * sp, 800 * sp], Orientation=0 if k < 3 else 3, EmissionDirection=1)
    layer(a, 'core', 'glow_soft', '#000000', (1, 1), 6, s * .5, SOFT(1), 1, LightEmission=0, ZOffset=.4); layer(a, 'rim', 'ring_thin', mix(c, '#ffffff', .4), (1, 1), 4, s * .42, SOFT(.9), 12 * pw, ZOffset=.5)
    i = part('SuckZone', ROOT, b.get('at', [0, 5, 0]), [s * 1.5] * 3, 1); layer(i, 'specks', 'glow_soft', mix(c, '#ffffff', .4), (.6, 1), 30 * am, [[0, .3], [1, 0]], [[0, 0], [1, 0]], 10 * pw, Shape=1, ShapeStyle=1, ShapeInOut=1, Speed=[s * .7, s], LockedToPart=False)
def portal(b, c, dk, s, pw, am, sp):
    a = spot(*b.get('at', [0, 5, 3])); f = dict(Orientation=3, EmissionDirection=5); w = '#ffffff'
    layer(a, 'hole', 'glow_soft', dk, (1.5, 2), 5, s * 1.25, SOFT(1), 1, LightEmission=0, **f); layer(a, 'inside', 'nebula', mix(c, dk, .45), (1.5, 2), 3, s * .85, SOFT(.6), pw, RotSpeed=[-60, -30], **f); layer(a, 'inside web', 'web_electric', c, (1, 1.6), 2, s * .7, SOFT(.6), 1.6 * pw, RotSpeed=[20, 50], **f); layer(a, 'inside stars', 'dust_ring', mix(c, w, .5), (2, 2.5), 2, s * .8, SOFT(.9), 9 * pw, RotSpeed=[20, 40], **f)
    for k in range(11): layer(a, f'rim{k}', ('swirl_arc', 'flip_wisp_ring_4x4', 'swirl_arc', 'swirl_ring')[k % 4], mix(c, w, .015 * k), (.6, 1.1), 2.2 * am, s * (1 + .025 * k), SOFT(.8), (.6 + .4 * (k % 4)) * pw, RotSpeed=[(-1, 1)[k % 5 > 1] * 90 * sp * (1 + k % 3)] * 2, **f)
    layer(a, 'back glow', 'glow_soft', c, (1.5, 1.5), 3, s * 2, SOFT(.3), pw, ZOffset=-2); layer(a, 'sparks out', 'spark_streak', mix(c, w, .5), (.4, .8), 14 * am, [[0, .9], [1, .1]], IN, 12 * pw, LockedToPart=False, Orientation=2, Rotation=[0, 0], Speed=[6 * sp, 16 * sp], SpreadAngle=[180, 180], Drag=2)
def lightning(b, c, dk, s, pw, am, sp):
    i = part('BoltZone', ROOT, b.get('at', [0, 3, 0]), [s, s * .6, s], 1)
    for k in range(3): layer(i, f'bolt{k}', 'flip_bolt_4x4', mix(c, '#ffffff', .3 * k), (.2, .45), 2 * am, s * (.45 + .2 * k), [[0, 0], [.6, .1], [1, 1]], (3 + 2 * k) * pw)
def slashes(b, c, dk, s, pw, am, sp):
    i = part('SlashZone', ROOT, b.get('at', [0, 4, 0]), [s * .5] * 3, 1)
    for k in range(3): layer(i, f'slash{k}', ('slash_crescent', 'swirl_arc', 'swirl_arc')[k], mix(c, '#ffffff', .25 * k), (.25, .45), 2 * am, [[0, s * .4], [1, s * (.7 + .15 * k)]], [[0, .2], [.5, 0], [1, 1]], (5 + 5 * k) * pw, RotSpeed=[-300 * sp, 300 * sp])
    layer(i, 'cut line', 'spark_streak', mix(c, '#ffffff', .6), (.1, .2), 3 * am, s * .9, [[0, 0], [1, .6]], 14 * pw)
def burst(b, c, dk, s, pw, am, sp):   # a hit: call fx:Emit(). "at" = where it lands (chest height 3); rings and cracks lie on the floor below it
    x, y, z1 = b.get('at', [0, 3, 0]); a = spot(x, y, z1); g = spot(x, .12, z1); t = b.get('delay', 0); w = '#ffffff'; f = dict(LockedToPart=False); OUT = lambda q: [[0, q * .25], [.18, q * .75], [1, q]]; n = lambda k: max(1, round(k * am)); GO = [[0, 0], [.45, .1], [1, 1]]
    # 1) two frames of a clear shape: dark star, coloured star, small white star
    layer(a, 'star ink', 'star_impact', dk, (.2, .2), 5, [[0, s * .8], [.4, s * 1.15], [1, s * 1.2]], [[0, 0], [.6, 0], [1, 1]], 1, LightEmission=0, Rotation=[0, 0], ZOffset=1.9, burst=(1, t))
    layer(a, 'star', 'star_impact', c, (.17, .17), 5, [[0, s * .7], [.4, s], [1, s * .85]], [[0, 0], [.7, 0], [1, 1]], 1.6 * pw, LightEmission=.4, Rotation=[14, 14], ZOffset=2, burst=(1, t))
    layer(a, 'star white', 'star_impact', mix(c, w, .8), (.1, .1), 5, [[0, s * .55], [1, s * .3]], [[0, 0], [1, .3]], 1.6 * pw, LightEmission=.6, Rotation=[0, 0], ZOffset=2.1, burst=(1, t))
    # 2) opens into torn rings, a puff and sparks
    layer(a, 'ring star', 'flip_shock_4x4', mix(c, w, .25), (.35, .4), 5, OUT(s * 1.25), [[0, .1], [1, 0]], 1.7 * pw, ZOffset=1.5, burst=(2, t + .06)); layer(a, 'swirl', 'swirl_arc', c, (.3, .45), 5, OUT(s * 1.2), GO, 2 * pw, RotSpeed=[400, 700], ZOffset=1.2, burst=(2, t + .04)); layer(a, 'rays', 'rays_burst', mix(c, w, .3), (.2, .28), 5, OUT(s * 1.7), GO, 1.8 * pw, ZOffset=1, burst=(1, t)); layer(a, 'glow', 'glow_soft', c, (.35, .35), 5, OUT(s * 1.5), [[0, .55], [1, 1]], 1.2 * pw, ZOffset=-1, burst=(1, t)); layer(a, 'crackle', 'flip_bolt_4x4', mix(c, w, .4), (.2, .4), 5, s * .7, [[0, 0], [1, .5]], 4 * pw, ZOffset=1.6, burst=(3, t + .08))
    layer(a, 'sparks', 'spark_streak', mix(c, w, .5), (.3, .8), 5, [[0, 1.3], [1, .1]], [[0, 0], [.7, 0], [1, 1]], 12 * pw, Orientation=2, Rotation=[0, 0], Speed=[20 * sp, 60 * sp], SpreadAngle=[180, 180], Drag=5, Squash=FLAT(1.2), burst=(n(34), t), **f)
    layer(a, 'dots', 'glow_soft', mix(c, w, .6), (.6, 1.4), 5, [[0, .35], [1, 0]], [[0, 0], [1, 0]], 30 * pw, Speed=[6 * sp, 24 * sp], SpreadAngle=[180, 180], Drag=3, Acceleration=[0, -6, 0], burst=(n(26), t), **f)
    layer(a, 'debris', 'shard', [c, dk], (.7, 1.3), 5, [[0, .8], [1, 0]], [[0, 0], [1, 0]], 3 * pw, Speed=[14 * sp, 30 * sp], SpreadAngle=[80, 80], Acceleration=[0, -40, 0], Drag=1.5, RotSpeed=[-400, 400], burst=(n(18), t), **f)
    layer(a, 'smoke', 'flip_smoke_4x4', dk, (.7, 1.3), 5, [[0, s * .15], [1, s * .55]], SOFT(.8), 1, LightEmission=0, Speed=[8 * sp, 18 * sp], SpreadAngle=[180, 180], Drag=4, burst=(n(9), t + .05), **f)
    # 3) the floor answers a moment later and stays longest
    for k in range(3): layer(g, f'wave{k}', ('ring_thin', 'swirl_ring', 'flip_wisp_ring_4x4')[k], mix(c, w, .15 * k), (.4 + .15 * k,) * 2, 5, OUT(s * (1.7 - .3 * k)), GO, (1.8, 1.8, 2.4)[k] * pw, Orientation=3, burst=(1, t + .05 + .04 * k))
    layer(g, 'crack', 'web_electric', c, (1, 1.4), 5, OUT(s * 1.1), [[0, 0], [.6, .2], [1, 1]], 3 * pw, Orientation=3, burst=(2, t + .05)); layer(g, 'dust ring', 'dust_ring', mix(c, w, .4), (.8, 1.2), 5, OUT(s * 1.7), [[0, 0], [.5, .1], [1, 1]], 9 * pw, Orientation=3, RotSpeed=[60, 90], burst=(2, t + .05))
    layer(g, 'floor smoke', 'flip_smoke_4x4', dk, (.9, 1.6), 5, [[0, s * .2], [1, s * .6]], SOFT(.7), 1, LightEmission=0, Speed=[10 * sp, 20 * sp], SpreadAngle=[90, 90], Drag=4, burst=(n(8), t + .08), **f)
SIZE = dict(ground=16, limbs=1, glow=9, sparks=9, embers=10, smoke=9, curtain=16, flare=9, storm=16, suction=9, portal=10, lightning=8, slashes=10, burst=9)
for b in R['blocks']:
    k = b['block']; c = b.get('color', R.get('color', '#4aa8ff')); dk = b.get('dark', R.get('dark', mix(c, '#000000', .85)))
    if k == 'layer': e = {x: v for x, v in b.items() if x not in ('block', 'at', 'tex', 'color', 'name')}; layer(spot(*b.get('at', [0, 3, 0])), b.get('name', 'layer'), b['tex'], c, **{dict(Lifetime='life', Rate='rate', Size='size', Transparency='tr', Brightness='power').get(x, x): v for x, v in e.items()}); continue
    if k not in SIZE: sys.exit(f'unknown block {k}; blocks: {", ".join(SIZE)}')
    globals()[k](b, c, dk, b.get('size', SIZE[k]), b.get('power', 1), b.get('amount', 1), b.get('speed', 1))
json.dump(dict(roots=[ROOT], inst=I), open(sys.argv[2], 'w')); E = [v['props'] for v in I.values() if v['cls'] == 'ParticleEmitter']; miss = sorted({n for n, i in IDS.items() if i.startswith('vfxkit') and any(p['Texture'] == i for p in E)}); print(R.get('name'), len(E), 'layers;', 'not uploaded yet: ' + ', '.join(miss) if miss else 'all pictures uploaded')
if '--tex' in sys.argv:
    t = sys.argv[sys.argv.index('--tex') + 1]; os.makedirs(t, exist_ok=True); [shutil.copy(f'{KIT}/textures/{n}.png', f'{t}/' + i.split('/')[-1]) for n, i in IDS.items()]
