#!/usr/bin/env python3
"""vfx_recipe.py <recipe.json> <model.json> [--tex folder]: our OWN effect from building blocks + our own uploaded textures (no rights problem).
The model works with preview/play.mjs, vfx_score.py, vfx_to_luau.py and verify_luau.py. --tex copies our textures there for the preview.
Recipe: {"name":"VioletStorm","color":"#8a4dff","dark":"#12002e","seed":1,"blocks":[{"block":"ground","size":16}, {"block":"limbs"}, ...]}
Every block takes: color, power (brightness x), size (studs), amount (rate x), speed. Raw layer: {"block":"layer","at":[x,y,z],"tex":"shard", <any ParticleEmitter property>}.
Blocks: rim (aura that hugs the body: "style" fire, shadow, storm, star, frost, holy, "level" rare epic legendary mythic secret; "phone": true at the top = lighter) ground limbs glow sparks embers smoke curtain flare storm suction portal lightning slashes burst (element: ice, fire) blow (a whole hit as big as a house, earth and stones) combo pose (style: float, power, cast)"""
import json, sys, re, os, math, random, shutil, colorsys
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
def ease(c):   # two-point growth of a burst -> fast out, soft stop in 7 points (measured in 110 strong effects: they use 6-12 points, not 2)
    if len(c) != 2 or c[1][1] <= c[0][1]: return c
    return [[t, round(c[0][1] + (c[1][1] - c[0][1]) * (1 - 2 ** (-9 * t)) / (1 - 2 ** -9), 4)] for t in (0, .07, .15, .27, .45, .7, 1)]
CALM = R.get('calm', True); THIN = ('spark_streak', 'glint_star4', 'flip_bolt_4x4', 'flip_arcs_4x4', 'web_electric', 'lightning_strip', 'dust_ring', 'star_field', 'ring_thin')
def layer(at, name, tex, color, life=(1, 1), rate=5, size=2., tr=IN, power=5., **p):
    z[0] += .001; c = color if isinstance(color, list) else [color, color]; burst = p.pop('burst', None)
    size = FLAT(size) if isinstance(size, (int, float)) else size; size = ease(size) if burst else size; tex = tex if tex in IDS else sys.exit(f'unknown texture {tex}; we have: {", ".join(IDS)}')
    d = dict(Texture=IDS[tex], Color=[[k / (len(c) - 1), *rgb(h)] for k, h in enumerate(c)], Lifetime=list(life), Rate=rate, Size=[[*k, 0][:3] for k in size], Transparency=[[*k, 0][:3] for k in tr], Brightness=power, LightEmission=1, LightInfluence=0, ZOffset=z[0], Speed=[.001, .001], SpreadAngle=[0, 0], Orientation=0, EmissionDirection=1, LockedToPart=True, Rotation=[0, 360], RotSpeed=[0, 0], Acceleration=[0, 0, 0], Drag=0, TimeScale=1, Squash=[[0, 0, 0], [1, 0, 0]], FlipbookLayout=2 if 'flip' in tex else 0, FlipbookMode=1 if 'flip' in tex else 0, FlipbookBlendFrames='flip' in tex and 'bolt' not in tex, FlipbookFramerate=[1, 1], Enabled=not burst, AttributesSerialize=dict(EmitCount=burst[0], EmitDelay=burst[1]) if burst else {})
    d.update({k: ([list(x) if isinstance(x, (list, tuple)) else x for x in v] if isinstance(v, (list, tuple)) else v) for k, v in p.items()})
    if CALM and not burst and d['LightEmission'] == 1 and max(k[1] for k in d['Size']) > 1.4 and tex not in THIN: d['LightEmission'] = .35; d['Brightness'] = min(d['Brightness'], 1.25)   # big glowing layers pile up to pure white in Studio (measured 2026-12-28): let them cover instead of add, then the colour stays
    return add('ParticleEmitter', name, at, **d)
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
        layer(i, 'rise', 'spark_streak', mix(c, '#ffffff', .35), (.35, .7), 2.2 * am, [[0, .5 * s], [.3, 1.5 * s], [1, .2 * s]], SOFT(.9), 5 * pw, LockedToPart=False, Orientation=2, Rotation=[0, 0], Speed=[5 * sp, 12 * sp], SpreadAngle=[12, 12], Drag=2.5, Squash=[[0, 1], [1, 2.4]], ZOffset=.95)
        layer(i, 'shell', 'glow_soft', c, (.8, 1), 3, 2.6 * s * q, SOFT(.35), 1.6 * pw, ZOffset=-1)
LEVEL = dict(rare=1, epic=2, legendary=3, mythic=4, secret=5); QUIET = {1: (.42, .84), 2: (.6, .9), 3: (.8, .95), 4: (1, 1), 5: (1.1, 1.06)}   # rarity: (particles, size). A high level gets MORE LAYERS, not only more of the same
def shift(h, d, sat=1, val=1):   # same colour, other hue: fire goes yellow in the core and red at the edge, never just lighter and darker
    hh, l, s = colorsys.rgb_to_hls(*rgb(h)); return '#' + ''.join('%02x' % round(255 * min(1, max(0, x))) for x in colorsys.hls_to_rgb((hh + d) % 1, min(1, l * val), min(1, s * sat)))
def lie(v):   # a turn whose up axis points along v
    l = math.sqrt(sum(q * q for q in v)); u = [q / l for q in v]; h = [0, 0, 1] if abs(u[2]) < .9 else [1, 0, 0]; x = [u[1] * h[2] - u[2] * h[1], u[2] * h[0] - u[0] * h[2], u[0] * h[1] - u[1] * h[0]]; l = math.sqrt(sum(q * q for q in x)); x = [q / l for q in x]; w = [x[1] * u[2] - x[2] * u[1], x[2] * u[0] - x[0] * u[2], x[0] * u[1] - x[1] * u[0]]
    return [x[0], u[0], w[0], x[1], u[1], w[1], x[2], u[2], w[2]]
def far(c, h): a = colorsys.rgb_to_hls(*rgb(c)); d = abs(a[0] - h) % 1; return min(d, 1 - d) > .09 or a[2] < .2   # another colour than the picture itself has
def rim_fire(c, hot, deep, n, q, big, s, pw, am, sp, ph, wide):   # flames out of a 3D gas simulation: licks on the edges of the body, a redder mane behind, thin ones in front. Each level adds flames
    g = big * s * (.60 + .09 * n) * wide / (.95 if n == 3 else big); tint = far(c, .07); k4 = min(1, .55 + .15 * n); AL = [[0, 1], [.16, .12], [.62, .2], [1, 1]]; grey = ('flip_coldair_a_4x4', 'flip_coldair_b_4x4')
    def flame(nm, x, y, z0, h, lean, tx, rate, tr=0, zo=-2, col=('#ffffff', '#ffe2c4', '#ff9a66'), le=.55, life=(.62, .9), br=1.5):
        h *= g; r = math.radians(lean); a = spot(x - math.sin(r) * h * .36, y + math.cos(r) * h * .36, z0); turned = 180 if tint else 0
        if tint: tx = grey[tx != 'flip_lash_a_4x4']; col = (hot, c, deep)
        layer(a, nm, tx, list(col), life, rate * q ** .5 * ph * am, [[0, h * .62], [.35, h * .74], [1, h * .84]], [[u, 1 - (1 - v) * (1 - tr)] for u, v in AL], br * pw, LightEmission=le, Squash=FLAT(.5), Rotation=[lean - 7 + turned, lean + 7 + turned], RotSpeed=[-9, 9], Speed=[.5 * sp, 1.5 * sp], ZOffset=zo)
    A, B, L = 'flip_lash_a_4x4', 'flip_lash_b_4x4', 'flip_lick_4x4'
    for m, (x, y, h, l, t) in enumerate(((0, 4.6, 4.3, 0, B), (-.9, 3.9, 3.7, 15, A), (.9, 3.9, 3.7, -15, B), (-1.75, 3.2, 3.1, 24, B), (1.75, 3.2, 3.1, -24, A))):
        if n >= (2, 3, 3, 3, 3)[m]: flame('mane', x, y, .45, h, l, t, 5.5, .05, -2.4, ('#ffd9bd', '#ff9a66', '#e0481e'), .35, (.75, 1.1), 1.25)
    for m, (x, y, h, l) in enumerate(((-.45, 4.5, 2.7, 4), (.45, 4.5, 2.7, -4), (-1.3, 3.8, 2.3, 7), (1.3, 3.8, 2.3, -7), (-1.95, 3.1, 1.9, 10), (1.95, 3.1, 1.9, -10), (-1.95, 2, 1.7, 9), (1.95, 2, 1.7, -9), (-1.05, .7, 1.9, 8), (1.05, .7, 1.9, -8))):
        if m < (4, 8, 10, 10, 10)[n - 1]: low = y < 2.5; flame('lick', x, y, .3, h, l, (L, A, B)[int(abs(x * 7 + y * 3)) % 3], 6, 0, -1.9, **(dict(le=.12, br=1.3, col=('#ffc98f', '#ff9a5a', '#e8591e')) if low else {}))   # low flames stand in front of a pale floor by day: they cover, they do not add up to white
    for x, y in ((-1.35, 4), (1.35, 4), (0, 5.05))[:3 if n >= 3 else 0]: flame('front', x, y, -.5, 1.25, 0, L, 2.2, .5, .1, le=.7, life=(.45, .7), br=1.1)
    if n >= 4:
        for x, y, h, l in ((-.45, 5, 4.6, 7), (.45, 5, 4.6, -7)): flame('crown', x, y, .6, h, l, A if x < 0 else B, 4, .15, -2.6, ('#ffc9a4', '#ff8048', '#c8321a'), .3, (.8, 1.2), 1.2)
    if n >= 3: layer(spot(0, 6.6, .5), 'smoke', 'flip_smoke_4x4', ['#3a2a26', '#241c1c'], (1, 1.6), 3.2 * q * ph, [[0, 1.3], [1, 4]], SOFT(.26), .7 * pw, LightEmission=0, LockedToPart=False, Speed=[2.4 * sp, 3.6 * sp], SpreadAngle=[16, 16], RotSpeed=[-25, 25], ZOffset=-2.8)
    if n >= 2: layer(part('RimZone', ROOT, [0, 3.8, .2], [3.8, 4.6, 1.4], 1), 'embers', 'spark_streak', [mix(c, '#ffe08a', .45), c, deep], (.6, 1.4), 7 * (n - 1) * ph * am, [[0, .06], [.15, .2], [.7, .14], [1, 0]], [[0, 0], [.8, 0], [1, 1]], 3 * pw, Orientation=2, Rotation=[0, 0], LockedToPart=False, Speed=[2 * sp, 5.5 * sp], SpreadAngle=[32, 32], Acceleration=[.8, 2, 0], Drag=.8, ZOffset=-.4)
def rim_ice(c, hot, deep, n, q, big, s, pw, am, sp, ph, wide):   # glacier: few, big, unequal blocks out of the back, small ones on shoulder and arm, cold air that pours down. Never a ring of equal spikes
    w = '#ffffff'; g = s * (.66 + .085 * n) * wide; cold = mix(c, w, .6); tint = mix(c, w, .35) if far(c, .56) else w; GROW = [[0, 0], [.05, .8], [.08, 1.04], [.11, 1], [.94, 1], [1, .98]]; AL = [[0, 0], [.92, 0], [1, 1]]; still = dict(Orientation=2, Rotation=[0, 0], Speed=[.002, .002], LightEmission=0)
    G = ((1, -1.2, 3.3, -.50, 3.9, 'glacier_b', .7, -2.4), (1, 1.15, 3.2, .44, 3.3, 'glacier_a', .7, -2.4), (2, -1.66, 3.98, -.3, 1.25, 'glacier_b', -.1, .1), (2, 1.62, 3.98, .22, .95, 'glacier_a', -.15, .1), (3, -1.5, 2.2, -1.12, 2.1, 'glacier_a', .6, -2.2), (3, 1.5, 2.1, 1.2, 1.7, 'glacier_b', .6, -2.2), (4, -.75, 3.7, -.27, 3.5, 'glacier_a', .9, -2.7), (5, .95, 3.5, .33, 4.3, 'glacier_b', .95, -2.8))
    for lv, x, y, t, h, tx, z0, zo in G:
        if lv > n: continue
        h *= g * (1.02 if n == 1 else .92 if n == 2 and lv == 1 else 1); d = [math.sin(t), math.cos(t), .12]; a = spot(x + d[0] * h * .42, y + d[1] * h * .42, z0, lie(d))
        if h > 1.5: layer(a, 'deep ice', tx, [shift(c, .03, 1.1, .50)] * 2, (4, 4.4), .46, [[u, v * h * 1.035] for u, v in GROW], [[0, .35], [.92, .35], [1, 1]], 1, ZOffset=zo - .15, **still)   # dark behind light: without it ice is gone against a day sky
        layer(a, 'ice', tx, [tint, tint], (4, 4.4), .46, [[u, v * h] for u, v in GROW], AL, 1.18 * pw, ZOffset=zo, **still)
    for x, y, h, l in ((-1.6, 3.2, 2.6, -8), (1.6, 3.2, 2.6, 8), (-1.3, 4.3, 3, -14), (1.3, 4.3, 3, 14))[:0 if n == 1 else 2 if n < 4 else 4]:
        h *= g; r = math.radians(l); a = spot(x + math.sin(r) * h * .3, max(y - h * .32, h * .68), -.2 if y < 4 else .5); layer(a, 'cold air', 'flip_coldair_' + 'ab'[x > 0] + '_4x4', [cold, c], (.9, 1.4), 2.6 * q ** .5 * ph * am, [[0, h * .6], [1, h * .85]], [[0, 1], [.25, .5], [.6, .6], [1, 1]], 1.15 * pw, LightEmission=.15, Squash=FLAT(.45), Rotation=[l - 8, l + 8], RotSpeed=[-8, 8], Speed=[.3 * sp, .8 * sp], EmissionDirection=4, ZOffset=-.6 if y < 4 else -2.9)
    for x in (-.8, .8): layer(spot(x, 1.75, 0), 'low fog', 'flip_smoke_4x4', [mix(c, w, .7), c], (1.2, 1.9), 4.5 * q * ph * am, [[0, .8], [.4, 1.5], [1, 2.1]], SOFT(.30), 1.2 * pw, LightEmission=.15, LockedToPart=False, Speed=[.2, .6], SpreadAngle=[80, 80], Acceleration=[0, -.35 * sp, 0], Drag=.6, ZOffset=-.6, RotSpeed=[-25, 25])
    if n >= 3: layer(spot(0, .25, 0), 'floor fog', 'flip_smoke_4x4', [mix(c, w, .5), c], (1.5, 2.3), 6 * q * ph * am, [[0, 2], [1, 7]], SOFT(.42), 1.2 * pw, LightEmission=.15, Orientation=3, LockedToPart=False, RotSpeed=[-20, 20], ZOffset=-1)
    if n >= 2: layer(part('RimZone', ROOT, [0, 5, 0], [5.6, 2.5, 3], 1), 'snow', 'glow_soft', [w, mix(c, w, .5)], (1.6, 2.6), 9 * (n - 1) * ph * am, [[0, 0], [.15, .05, .025], [.8, .045, .02], [1, 0]], [[0, .25], [1, .4]], 1.5 * pw, LightEmission=.6, LockedToPart=False, Speed=[.1, .4], Acceleration=[.35, -1.1, 0], ZOffset=.1)
def rim(b, c, dk, s, pw, am, sp):   # aura that hugs the body: many small pieces BEHIND every limb, so the figure stays free. "style": fire, shadow, storm, star, frost, holy; "level": rare .. secret
    st = b.get('style', 'fire'); n = LEVEL[b.get('level', R.get('level', 'mythic'))]; q, big = QUIET[n]; s *= big; w = '#ffffff'; sty = dict(fire=(.052, -.04), shadow=(.03, -.03), storm=(.03, -.035), star=(-.06, .05), frost=(-.05, .04), holy=(.015, -.03)); up, dn = sty.get(st) or sys.exit('rim: style is one of ' + ', '.join(sty))
    hot = b.get('hot', mix(shift(c, up), w, .22)); deep = b.get('deep', shift(c, dn, 1.1, .72)); f = dict(LockedToPart=True, Rotation=[0, 360]); HARD = [[0, .15], [.12, 0], [.75, .1], [1, 1]]; ph = .55 if R.get('phone') else 1; wide = 1.16 if R.get('phone') else 1
    made = st in ('fire', 'frost') and b.get('look') != 'puff'   # "look": "puff" = the round clouds used until 2027-01-02
    if made: (rim_fire if st == 'fire' else rim_ice)(c, hot, deep, n, q, big, s / big, pw, am, sp, ph, wide)
    for name, i in (LIMB if not made else {}).items():
        x, y, zz = I[i]['props']['size'] if name != 'Head' else (1.25, 1.25, 1.25); a = 2 * (x * y + y * zz + x * zz) / 10 * q * am * ph * .74; s1 = s * wide * 1.12   # as many pieces as the limb has skin
        body = lambda nm, tex, col, rate, life, size, em, br, z1, rise, **k: layer(i, nm, tex, col, life, rate * a, [[0, size[0] * s1], [.35, size[1] * s1], [1, size[2] * s1]], k.pop('tr', HARD), br * pw, LightEmission=em, ZOffset=z1, Speed=[.4 * sp, 1.1 * sp], Acceleration=[0, rise * sp, 0], RotSpeed=[-35, 35], **{**f, **k})
        if st == 'fire':
            body('fire edge', 'flip_puff_4x4', [c, deep], 24, (.6, .95), (1.05, 1.3, 1.0), .15, 1.1, -2.3, 2.6); body('fire', 'flip_puff_4x4', [hot, hot, c], 26, (.5, .8), (.74, .9, .6), .35, 1.25, -1.9, 2)
        elif st == 'shadow':
            body('dark', 'flip_puff_4x4', [dk, dk], 24, (.7, 1.1), (1.15, 1.45, 1.15), 0, 1, -2.4, 2); body('burning edge', 'flip_puff_4x4', [hot, c, deep], 26, (.45, .75), (.72, .86, .55), .5, 1.35, -1.8, 2)
        elif st == 'storm':
            body('charge', 'flip_puff_4x4', [deep, dk], 15, (.5, .8), (.9, 1.15, 1), .25, .8, -2.2, .8, tr=[[0, .5], [.7, .65], [1, 1]]); body('arcs', 'flip_arcs_4x4', [c, deep], 15, (.22, .4), (1.75, 1.85, 1.85), .85, 2.1, -1.2, 0, tr=[[0, 0], [1, 0]]); body('hot arcs', 'flip_arcs_4x4', [mix(hot, w, .4), hot], 2.2, (.12, .22), (1, 1, 1), 1, 3, .4, 0, tr=[[0, 0], [1, 0]])
        elif st == 'star':
            body('night', 'flip_puff_4x4', [dk, dk], 15, (.8, 1.2), (1.15, 1.4, 1.15), 0, 1, -2.5, .5); body('cloud', 'flip_stardust_4x4', [deep, c, deep], 19, (.9, 1.4), (1.4, 1.7, 1.8), .4, 1.45, -2, .3, tr=IN); body('stars', 'flip_stardust_4x4', [mix(hot, w, .5), hot], 7, (.9, 1.5), (1.3, 1.5, 1.6), .9, 1.8, -1.4, .2, tr=IN)
        elif st == 'frost':
            body('ice cloud', 'flip_puff_4x4', [deep, shift(deep, .02, 1, .8)], 13, (.8, 1.2), (1, 1.32, 1.15), 0, 1, -2.5, -.5, tr=[[0, .4], [.5, .1], [1, 1]]); body('cold', 'flip_mist_4x4', [c, mix(c, deep, .5)], 20, (.8, 1.2), (1.2, 1.6, 1.8), .15, 1.3, -2.2, -.9, tr=SOFT(1)); body('breath', 'flip_mist_4x4', [mix(hot, w, .4), c], 18, (.6, .9), (.85, 1.15, 1.25), .4, 1.6, -1.8, -1.2, tr=SOFT(.95))
        else:   # holy: a thin line of light around the body, no fire
            body('halo', 'glow_soft', [c, deep], 13, (.7, 1), (1.35, 1.45, 1.35), .45, 1.05, -2.3, 0, tr=SOFT(.62)); body('line', 'glow_soft', [hot, c], 30, (.5, .7), (.62, .68, .6), .6, 1.35, -1.6, 0, tr=SOFT(.85))
        if n >= 4 and st in ('fire', 'shadow') and name in ('Torso', 'Head', 'Left Arm', 'Right Arm'): body('tall flame', 'flip_puff_4x4', [c, c, deep], 15, (.6, .95), (.7, .72, .2), .3, 1.15, -2.5, 4.6)   # copies the BRIGHT flame, a tall dark one is a black blob
        if n >= 2 and st != 'storm': layer(i, 'motes', 'glow_soft', [mix(hot, w, .5), c], (.8, 1.5), 1.6 * a, [[0, 0], [.2, .085 * s1], [1, 0]], [[0, 0], [1, 0]], 3.4 * pw, ZOffset=.2, LockedToPart=False, Speed=[.4, 1.4], SpreadAngle=[70, 70], Acceleration=[0, (-1.2 if st == 'frost' else 2) * sp, 0], Drag=.8)
    z1 = part('RimZone', ROOT, [0, 2.6, 0], [4.4, 5, 2.6], 1); k = q * am * ph; g = dict(LockedToPart=True, Rotation=[0, 0])
    if n >= 3 and not made:   # one accent that fits the element
        if st in ('fire', 'shadow'): layer(z1, 'embers', 'spark_streak', [mix(hot, w, .4), c], (.4, .8), 9 * k, [[0, .1], [.2, .3], [1, 0]], [[0, 0], [1, 0]], 3.2 * pw, Orientation=2, Rotation=[-90, -90], LockedToPart=False, Speed=[2.5 * sp, 6 * sp], SpreadAngle=[24, 24], Drag=1.2, Squash=[[0, .5], [1, .9]], ZOffset=-.5)
        elif st == 'frost': layer(z1, 'ice', 'shard', [mix(c, w, .7), c], (1, 1.8), 7 * k, [[0, 0], [.2, .17], [1, .08]], [[0, 0], [.8, .1], [1, 1]], 1.7 * pw, LightEmission=.4, Rotation=[0, 360], RotSpeed=[-140, 140], LockedToPart=False, Speed=[.2, .8], Acceleration=[0, -2.2, 0], ZOffset=-.4)
        else: layer(z1, 'glints', 'glint_star4', [mix(hot, w, .6), hot], (.35, .7), (6 if st != 'storm' else 3) * k, [[0, 0], [.4, .42 * s], [1, 0]], [[0, 0], [1, 0]], 3 * pw, ZOffset=.6, Speed=[.1, .5], **g)
    if n >= 5:   # top level: light on the floor and slow rays behind the back
        layer(spot(0, .1, 0), 'floor light', 'glow_soft', c, (1.4, 1.4), 2.5, 3.6 * s, SOFT(.42), .9 * pw, Orientation=3, LightEmission=.5); layer(spot(0, 3.2, .8), 'back rays', 'rays_burst', [c, deep], (2.4, 2.4), 1.2, 3.9 * s, SOFT(.4), 1.1 * pw, LightEmission=.6, RotSpeed=[-14, 14], ZOffset=-3)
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
        h = N // 2; n = (k // h) * math.pi - math.pi / 2 + gap + (math.pi - 2 * gap) * (k % h) / max(1, h - 1); q = .75 + .45 * rnd.random(); a = spot(math.cos(n) * s * .85, s * .5 * q * 1.4, math.sin(n) * s * .85, name='Curtain'); f = dict(Orientation=1, Rotation=[0, 0], Squash=FLAT(.45))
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
    # the ceiling: big slow spiral over everything (depth), light from inside, wind down to the floor
    H = b.get('height', 9); a = spot(0, H + 2.5, 0, name='Ceiling'); f = dict(Orientation=3); w = '#ffffff'
    for k, (t, g, r, o, p0, rs, col, le) in enumerate((('vortex', 3.2, 1.4, .8, 1, 30, dk, 0), ('vortex', 2.8, 1.6, .4, 1.2, 45, c, .8), ('dust_ring', 2.8, 1.4, .8, 7, 60, mix(c, w, .5), 1))): layer(spot(0, H + (3.5, 1.5, 4.5)[k], 0, name='Ceiling'), f'ceiling{k}', t, col, (2, 2.8), r * am, s * g, SOFT(o), p0 * (pw if le else 1), LightEmission=le, RotSpeed=[rs * sp] * 2, **f)
    
    for k in range(7):   # far slow bank of clouds: bigger, darker and higher than the ring, lit from inside now and then
        n = (k + .5) * math.tau / 7; e = spot(math.cos(n) * s * 1.35, H + 2 + 2.5 * (k % 2), math.sin(n) * s * 1.35, name='Bank'); g = s * (1.25 + .3 * (k % 3) / 2)
        layer(e, 'bank dark', 'nebula', mix(dk, c, .12), (3, 4), 1.6 * am, g, SOFT(.85), 1, LightEmission=0, RotSpeed=[-9, 9], ZOffset=-7); layer(e, 'bank lit', 'nebula', mix(c, dk, .35), (2.4, 3.4), 1 * am, g * .85, SOFT(.45), 1.1 * pw, LightEmission=.5, RotSpeed=[-14, 14], ZOffset=-6.5); layer(e, 'bank flash', 'web_electric', mix(c, w, .4), (.25, .5), .35 * am, g * .7, SOFT(.8), 4 * pw, ZOffset=-6)
        layer(e, 'bank under', 'flip_smoke_4x4', mix(dk, c, .25), (2, 3), 1 * am, [[0, g * .4], [1, g * .8]], SOFT(.8), 1, LightEmission=0, Acceleration=[0, -.8, 0], LockedToPart=False, ZOffset=-5.5)
    layer(a, 'big bolt', 'flip_bolt_4x4', mix(c, w, .7), (.2, .35), .8 * am, s * 1.5, [[0, 0], [1, .5]], 4 * pw, ZOffset=1)
    e = spot(0, .15, 0, name='Floor'); layer(e, 'floor light', 'glow_soft', c, (1.6, 1.6), 3, s * 2, SOFT(.3), pw, **f); layer(e, 'floor wind', 'swirl_arc', mix(c, w, .1), (1, 1.6), 2.4 * am, GROW(s * 2), SOFT(.4), 1.5 * pw, RotSpeed=[200 * sp, 300 * sp], **f); layer(e, 'floor dust', 'dust_ring', mix(c, w, .4), (1.4, 2), 2 * am, GROW(s * 2.2), SOFT(.8), 7 * pw, RotSpeed=[60, 90], **f)
def suction(b, c, dk, s, pw, am, sp):   # black hole: black heart, thin light ring, hot flat disc with a band across the front, light and stones falling in
    P = b.get('at', [0, 6, 0]); a = spot(*P); w = '#ffffff'; ti = math.radians(b.get('tilt', 0)); d = spot(*P, rot=[math.cos(ti), -math.sin(ti), 0, math.sin(ti), math.cos(ti), 0, 0, 0, 1], name='Disc'); f = dict(Orientation=3); deg = math.degrees(ti); hot = mix(c, w, .6)
    layer(a, 'dark halo', 'glow_soft', '#000000', (1.5, 1.5), 4, s * 2.6, SOFT(.7), 1, LightEmission=0, ZOffset=-3); layer(a, 'halo', 'glow_soft', c, (1.5, 1.5), 3, s * 2.2, SOFT(.3), pw, ZOffset=-2.8)
    for k, (t, g, r, o, p0, rs, col) in enumerate((('disc_streak', 2.3, 3, .9, 1.6, 160, c), ('disc_streak', 1.9, 3, .9, 2.4, 260, mix(c, w, .3)), ('disc_streak', 1.5, 3, .9, 3.4, 380, hot), ('vortex', 2.7, 2, .6, 1.2, 110, mix(c, dk, .3)), ('swirl_arc', 1.7, 2.4, .8, 3, 520, hot), ('dust_ring', 2.8, 2, 1, 8, 90, hot))):
        layer(d, f'disc{k}', t, col, (1, 1.4), r * am, s * g, SOFT(o), p0 * pw, RotSpeed=[rs * sp] * 2, ZOffset=-1.5 + .01 * k, **f)
    for k in range(2): layer(a, f'bent light{k}', ('swirl_ring', 'disc_streak')[k], (hot, c)[k], (.8, 1.1), 3, s * (1.04 + .5 * k), SOFT(.8), (2.4, 1.1)[k] * pw, RotSpeed=[(90, -60)[k] * sp] * 2, ZOffset=-.6 - .1 * k)
    layer(a, 'heart', 'disc_solid', '#000000', (1, 1), 5, s * .8, [[0, 0], [1, 0]], 0, LightEmission=0, ZOffset=.4); layer(a, 'light ring', 'ring_thin', mix(c, w, .75), (1, 1), 4, s * .8, SOFT(.9), 2 * pw, ZOffset=.6)
    for k in range(3): layer(a, f'band{k}', 'spark_streak', (c, hot, w)[k], (.6, .9), 4, s * (.95 - .1 * k), SOFT((.7, .8, .7)[k]), (1.2, 1.8, 2)[k] * pw, Rotation=[90 - deg] * 2, Squash=FLAT((2, 2.3, 2.6)[k]), ZOffset=.8 + .01 * k)
    for k, (t, g, col, le) in enumerate((('swirl_arc', 2.6, c, 1), ('vortex', 2.9, dk, 0), ('swirl_arc', 2.2, hot, 1))): layer(a, f'suck{k}', t, col, (.9, 1.3), 2 * am, [[0, s * g], [1, s * .5]], SOFT(.55), 1.4 * pw if le else 1, LightEmission=le, RotSpeed=[450 * sp, 650 * sp], ZOffset=-2 + .01 * k)
    i = part('SuckZone', ROOT, P, [s * 2.4] * 3, 1); g = dict(Shape=1, ShapeStyle=1, ShapeInOut=1, LockedToPart=False); layer(i, 'streaks in', 'spark_streak', hot, (.6, .9), 16 * am, [[0, 0], [.3, 1.1], [1, .2]], IN, 9 * pw, Orientation=2, Rotation=[0, 0], Speed=[s * 1.0, s * 1.3], Squash=FLAT(1.2), **g); layer(i, 'stones in', 'shard', [c, '#000000'], (.9, 1.2), 6 * am, [[0, 0], [.2, .7], [1, .1]], [[0, 0], [1, 0]], pw, LightEmission=0, RotSpeed=[-300, 300], Speed=[s * .8, s], **g)
def portal(b, c, dk, s, pw, am, sp):   # a hole with depth: torn burning edge in front, spiral rings that get smaller behind it
    P = b.get('at', [0, 5, 3]); a = spot(*P); w = '#ffffff'; back = 1 if P[2] >= 0 else -1; f = dict(Orientation=3, EmissionDirection=5)
    layer(a, 'hole', 'glow_soft', dk, (1.5, 2), 6, s * 1.3, SOFT(1), 1, LightEmission=0, **f); z[0] += .02
    for k in range(4):   # tunnel
        q = 1 - .2 * k; e = spot(P[0], P[1], P[2] + back * .9 * (k + 1), name='Tunnel'); layer(e, f'tunnel dark{k}', 'glow_soft', dk, (1.5, 2), 3, s * q * .9, SOFT(.6), 1, LightEmission=0, **f); layer(e, f'tunnel{k}', 'vortex', mix(c, dk, .15 + .15 * k), (1.6, 2.2), 2.4, s * q * 1.02, SOFT(.75), (1.5 - .2 * k) * pw, RotSpeed=[(90 + 50 * k) * sp] * 2, **f); layer(e, f'tunnel line{k}', 'swirl_arc', c, (.8, 1.2), 1.8 * am, s * q * .95, SOFT(.6), 1.6 * pw, RotSpeed=[(200 + 60 * k) * sp] * 2, **f)
    layer(e, 'far light', 'glow_soft', mix(c, w, .75), (1.2, 1.2), 3, s * .3, SOFT(.8), 3 * pw, **f); layer(e, 'far star', 'glint_star4', mix(c, w, .6), (.6, .9), 2, s * .4, IN, 4 * pw, Rotation=[0, 0], **f)
    layer(a, 'specks in', 'dust_ring', mix(c, w, .3), (1.2, 1.8), 1.6 * am, [[0, s * 1.05], [1, s * .3]], SOFT(.9), 6 * pw, RotSpeed=[60 * sp, 120 * sp], **f)
    for k, (t, g, r, o, p0, rs, col) in enumerate((('flip_crown_4x4', 1.55, 2.6, .9, 1.1, 40, c), ('flip_crown_4x4', 1.4, 2.2, .8, 1.8, -60, mix(c, w, .15)), ('flip_crown_4x4', 1.7, 1.6, .7, 1, 25, mix(c, dk, .4)), ('swirl_arc', 1.12, 2.4, .8, 2.2, 260, c), ('swirl_arc', 1.05, 2, .8, 3, 380, mix(c, w, .25)), ('flip_wisp_ring_4x4', 1.35, 2, .8, 2, -90, c), ('swirl_ring', 1.08, 2, .7, 1.4, 120, mix(c, w, .1)))):
        layer(a, f'edge{k}', t, col, (.7, 1.1), r * am, s * g, SOFT(o), p0 * pw, RotSpeed=[rs * sp] * 2, **f)
    layer(a, 'back glow', 'glow_soft', c, (1.5, 1.5), 3, s * 2.3, SOFT(.28), pw, ZOffset=-6); layer(a, 'light on floor', 'glow_soft', c, (1.2, 1.2), 3, s * .9, SOFT(.0) if P[1] > s else SOFT(.25), pw, ZOffset=-5)
    layer(a, 'crackle', 'flip_bolt_4x4', mix(c, w, .4), (.2, .4), 1.6 * am, s * 1.3, [[0, 0], [1, .4]], 3 * pw, ZOffset=.6)
    layer(a, 'sparks out', 'spark_streak', mix(c, w, .5), (.4, .8), 14 * am, [[0, .9], [1, .1]], IN, 12 * pw, LockedToPart=False, Orientation=2, Rotation=[0, 0], Speed=[8 * sp, 20 * sp], SpreadAngle=[180, 180], Drag=2)
def lightning(b, c, dk, s, pw, am, sp):
    i = part('BoltZone', ROOT, b.get('at', [0, 3, 0]), [s, s * .6, s], 1)
    for k in range(3): layer(i, f'bolt{k}', 'flip_bolt_4x4', mix(c, '#ffffff', .3 * k), (.2, .45), 2 * am, s * (.45 + .2 * k), [[0, 0], [.6, .1], [1, 1]], (3 + 2 * k) * pw)
def slashes(b, c, dk, s, pw, am, sp):
    i = part('SlashZone', ROOT, b.get('at', [0, 4, 0]), [s * .5] * 3, 1)
    for k in range(3): layer(i, f'slash{k}', ('slash_crescent', 'swirl_arc', 'swirl_arc')[k], mix(c, '#ffffff', .25 * k), (.25, .45), 2 * am, [[0, s * .4], [1, s * (.7 + .15 * k)]], [[0, .2], [.5, 0], [1, 1]], (5 + 5 * k) * pw, RotSpeed=[-300 * sp, 300 * sp])
    layer(i, 'cut line', 'spark_streak', mix(c, '#ffffff', .6), (.1, .2), 3 * am, s * .9, [[0, 0], [1, .6]], 14 * pw)
def element(b, c, dk, s, pw, am, sp):   # extra layers of a hit: "element": "ice" or "fire"
    x, y, z1 = b.get('at', [0, 3, 0]); a = spot(x, y, z1); t = b.get('delay', 0); w = '#ffffff'; f = dict(LockedToPart=False); n = lambda k: max(1, round(k * am))
    if b['element'] == 'ice':
        g = spot(x, .14, z1); layer(g, 'frost', 'frost_floor', mix(c, w, .45), (1.6, 1.9), 5, [[0, s * .3], [.12, s * 1.5], [1, s * 1.7]], [[0, 0], [.6, .1], [1, 1]], 1.8 * pw, LightEmission=.6, Orientation=3, burst=(1, t + .04))
        for k in range(5):   # crystals: a ring behind and beside, one smaller in front
            m = (k + .5) * math.tau / 5 + .3; q = s * (.95 if math.sin(m) > -.3 else .6) * (.85 + .3 * rnd.random()); e = spot(x + math.cos(m) * s * .44, q * .47, z1 + math.sin(m) * s * .36, name='Ice'); h = dict(Orientation=1, Rotation=[0, 0])
            layer(e, 'ice dark', 'flip_ice_4x4', mix(dk, c, .3), (1.5, 1.5), 5, q * 1.05, [[0, 0], [.9, 0], [1, 1]], 1, LightEmission=0, ZOffset=-.05, burst=(1, t + .03 + .03 * k), **h); layer(e, 'ice', 'flip_ice_4x4', mix(c, w, .3), (1.5, 1.5), 5, q, [[0, 0], [.9, .05], [1, 1]], 1.5 * pw, LightEmission=.15, burst=(1, t + .03 + .03 * k), **h)
        layer(a, 'mist', 'flip_smoke_4x4', mix(c, w, .6), (1.2, 2), 5, [[0, s * .2], [1, s * .7]], SOFT(.28), 1, LightEmission=.4, Speed=[4, 10], SpreadAngle=[180, 20], Drag=3, burst=(n(8), t + .08), **f); layer(a, 'snow', 'glow_soft', mix(c, w, .8), (1.2, 2.4), 5, [[0, .22], [1, .1]], [[0, 0], [.7, .2], [1, 1]], 6 * pw, Speed=[3, 14], SpreadAngle=[180, 180], Drag=3, Acceleration=[0, -2.5, 0], burst=(n(34), t + .1), **f)
    if b['element'] == 'fire':
        layer(a, 'ball smoke', 'flip_fireball_4x4', mix(dk, '#000000', .5), (1.1, 1.3), 5, [[0, s * .4], [.2, s * 1.1], [1, s * 1.5]], [[0, .1], [.5, .25], [1, 1]], 1, LightEmission=0, Acceleration=[0, 5, 0], ZOffset=1.8, burst=(1, t + .05), **f); layer(a, 'ball', 'flip_fireball_4x4', [mix(c, w, .5), c, mix(c, dk, .45)], (.7, .85), 5, [[0, s * .35], [.2, s * 1.05], [1, s * 1.3]], [[0, 0], [.6, .1], [1, 1]], 1.15 * pw, LightEmission=0, Acceleration=[0, 4, 0], ZOffset=2.2, burst=(1, t + .05), **f)
        layer(a, 'tongues', 'flip_flame_4x4', [mix(c, w, .3), c], (.35, .7), 5, [[0, s * .2], [.4, s * .5], [1, s * .3]], [[0, 0], [.6, .2], [1, 1]], 2.2 * pw, Orientation=2, Rotation=[0, 0], Speed=[14 * sp, 26 * sp], SpreadAngle=[75, 75], Drag=3, ZOffset=1.2, burst=(n(9), t + .06), **f); layer(a, 'embers', 'glow_soft', [mix(c, w, .5), c], (1.2, 2.6), 5, [[0, .35], [1, .05]], [[0, 0], [.7, .2], [1, 1]], 14 * pw, Speed=[4, 20], SpreadAngle=[80, 80], Drag=2, Acceleration=[0, 4, 0], burst=(n(30), t + .1), **f)
        layer(a, 'black smoke', 'flip_smoke_4x4', '#0c0908', (1.6, 2.4), 5, [[0, s * .3], [1, s * .9]], SOFT(.65), 1, LightEmission=0, Speed=[3, 9], SpreadAngle=[60, 60], Drag=2, Acceleration=[0, 6, 0], ZOffset=-.5, burst=(n(8), t + .25), **f)
        g = spot(x, .14, z1); layer(g, 'fire ring', 'flip_crown_4x4', c, (.7, .7), 5, [[0, s * .5], [.3, s * 1.7], [1, s * 2.3]], [[0, 0], [.6, .1], [1, 1]], 1.8 * pw, LightEmission=.6, Orientation=3, burst=(2, t + .05)); layer(g, 'scorch', 'nebula', '#0c0503', (2, 2), 5, [[0, s * .5], [.1, s * 1.4], [1, s * 1.5]], [[0, .1], [.7, .2], [1, 1]], 1, LightEmission=0, Orientation=3, ZOffset=-.2, burst=(2, t + .05))
STYLE = dict(   # degrees: x+ = forward/up for arms and legs, back for torso and head; z = out to the side; last three = move in studs
    float=dict(rise=1.7, wave=.28, time=3.2, Torso=(8, 0, 0), Head=(-14, 0, 5), **{'Right Arm': (-14, 0, 38), 'Left Arm': (-20, 0, -32), 'Right Leg': (-22, 0, 7), 'Left Leg': (6, 0, -5)}, sway=6),
    power=dict(rise=-.12, wave=.05, time=1.6, Torso=(-10, 0, 0), Head=(-10, 0, 0), **{'Right Arm': (-18, 0, 28), 'Left Arm': (-18, 0, -28), 'Right Leg': (14, 0, 16), 'Left Leg': (4, 0, -16)}, sway=3, shake=1.2),
    cast=dict(rise=1.1, wave=.2, time=2.8, Torso=(4, 24, 0), Head=(-4, -20, 0), **{'Right Arm': (96, 0, 6), 'Left Arm': (-24, 0, -30), 'Right Leg': (-10, 0, 6), 'Left Leg': (-30, 0, -4)}, sway=4))
JOINT = {'Torso': ('RootJoint', [0, 0, 0], [0, 0, 0], [-1, 0, 0, 0, 0, 1, 0, 1, 0]), 'Head': ('Neck', [0, 1, 0], [0, -.5, 0], [-1, 0, 0, 0, 0, 1, 0, 1, 0]), 'Right Arm': ('Right Shoulder', [1, .5, 0], [-.5, .5, 0], [0, 0, 1, 0, 1, 0, -1, 0, 0]), 'Left Arm': ('Left Shoulder', [-1, .5, 0], [.5, .5, 0], [0, 0, -1, 0, 1, 0, 1, 0, 0]), 'Right Leg': ('Right Hip', [1, -1, 0], [.5, 1, 0], [0, 0, 1, 0, 1, 0, -1, 0, 0]), 'Left Leg': ('Left Hip', [-1, -1, 0], [-.5, 1, 0], [0, 0, -1, 0, 1, 0, 1, 0, 0])}
def pose(b, c, dk, s, pw, am, sp):   # looped R6 body animation: "style": float, power or cast. Limbs follow the body a little later, so it never looks stiff
    S = STYLE[b.get('style', 'float')]; L = S['time'] / sp; mul = lambda a, q: [sum(a[3 * i + k] * q[3 * k + j] for k in range(3)) for i in range(3) for j in range(3)]; T = lambda m: [m[3 * j + i] for i in range(3) for j in range(3)]
    def rot(x, y, zz):
        a, e, g = map(math.radians, (x, y, zz)); X = [1, 0, 0, 0, math.cos(a), -math.sin(a), 0, math.sin(a), math.cos(a)]; Y = [math.cos(e), 0, math.sin(e), 0, 1, 0, -math.sin(e), 0, math.cos(e)]; Z = [math.cos(g), -math.sin(g), 0, math.sin(g), math.cos(g), 0, 0, 0, 1]; return mul(Z, mul(Y, X))
    for n, (jn, c0, c1, m) in JOINT.items(): add('Motor6D', jn, HRP if n == 'Torso' else LIMB['Torso'], Part0=dict(ref=HRP if n == 'Torso' else LIMB['Torso']), Part1=dict(ref=LIMB[n]), C0=dict(pos=c0, rot=m), C1=dict(pos=c1, rot=m))
    seq = add('KeyframeSequence', R.get('name', 'Effect') + 'Pose', ROOT, Loop=True); N = 24 if 'shake' in S else 16; lag = {'Torso': 0, 'Head': .08, 'Right Arm': .14, 'Left Arm': .2, 'Right Leg': .22, 'Left Leg': .3}
    for k in range(N + 1):
        t = k / N; kf = add('Keyframe', 'Keyframe', seq, Time=round(t * L, 5)); mk = lambda n, up, W, d: add('Pose', n, up, Weight=1, EasingStyle=0, EasingDirection=0, CFrame=dict(rot=mul(T(JOINT[n][3]), mul(W, JOINT[n][3])), pos=[sum(JOINT[n][3][3 * i + j] * d[i] for i in range(3)) for j in range(3)])); hrp = add('Pose', 'HumanoidRootPart', kf, Weight=0, EasingStyle=0, EasingDirection=0, CFrame=dict(pos=[0, 0, 0], rot=ONE)); up = hrp
        for n in JOINT:
            v = math.sin(math.tau * (t - lag[n])); v2 = math.sin(math.tau * (t - lag[n]) + 1.3); x, y, zz = S[n]; q = S['sway'] * (.35 if n in ('Torso', 'Head') else 1); j = S.get('shake', 0) * (1 if k % 2 else -1) * (0 if k in (0, N) else 1); side = 0 if n in ('Torso', 'Head') else math.copysign(1, zz)
            i = mk(n, up, rot(x + q * v2 + j * .6, y, zz + q * .7 * v * side + (j if side else 0)), [0, (S['rise'] + S['wave'] * v) * s if n == 'Torso' else 0, 0]); up = i if n == 'Torso' else up
def burst(b, c, dk, s, pw, am, sp):   # a hit: call fx:Emit(). "at" = where it lands (chest height 3); rings and cracks lie on the floor below it
    x, y, z1 = b.get('at', [0, 3, 0]); a = spot(x, y, z1); g = spot(x, .12, z1); t = b.get('delay', 0); w = '#ffffff'; f = dict(LockedToPart=False); OUT = lambda q: [[0, q * .2], [1, q]]; n = lambda k: max(1, round(k * am)); GO = [[0, 0], [.45, .1], [1, 1]]
    # 1) two frames of a clear shape: dark star, coloured star, small white star
    layer(a, 'star ink', 'star_impact', dk, (.2, .2), 5, [[0, s * .8], [.4, s * 1.15], [1, s * 1.2]], [[0, 0], [.6, 0], [1, 1]], 1, LightEmission=0, Rotation=[0, 0], ZOffset=1.9, burst=(1, t))
    layer(a, 'star', 'star_impact', c, (.17, .17), 5, [[0, s * .7], [.4, s], [1, s * .85]], [[0, 0], [.7, 0], [1, 1]], 1.6 * pw, LightEmission=.4, Rotation=[14, 14], ZOffset=2, burst=(1, t))
    layer(a, 'star white', 'star_impact', mix(c, w, .8), (.1, .1), 5, [[0, s * .55], [1, s * .3]], [[0, 0], [1, .3]], 1.6 * pw, LightEmission=.6, Rotation=[0, 0], ZOffset=2.1, burst=(1, t))
    # 2) opens into torn rings, a puff and sparks
    layer(a, 'ring star', 'flip_shock_4x4', mix(c, w, .25), (.35, .4), 5, OUT(s * 1.25), [[0, .1], [1, 0]], 1.7 * pw, ZOffset=1.5, burst=(2, t + .06)); layer(a, 'swirl', 'swirl_arc', c, (.3, .45), 5, OUT(s * 1.2), GO, 2 * pw, RotSpeed=[400, 700], ZOffset=1.2, burst=(2, t + .04)); layer(a, 'rays', 'rays_burst', mix(c, w, .3), (.2, .28), 5, OUT(s * 1.7), GO, 1.8 * pw, ZOffset=1, burst=(1, t)); layer(a, 'glow', 'glow_soft', c, (.35, .35), 5, OUT(s * 1.5), [[0, .55], [1, 1]], 1.2 * pw, ZOffset=-1, burst=(1, t)); layer(a, 'crackle', 'flip_bolt_4x4', mix(c, w, .4), (.2, .4), 5, s * .7, [[0, 0], [1, .5]], 4 * pw, ZOffset=1.6, burst=(3, t + .08))
    layer(a, 'sparks', 'spark_streak', mix(c, w, .5), (.3, .8), 5, [[0, 1.3], [1, .1]], [[0, 0], [.7, 0], [1, 1]], 12 * pw, Orientation=2, Rotation=[0, 0], Speed=[20 * sp, 60 * sp], SpreadAngle=[180, 180], Drag=5, Squash=[[0, 2], [.5, .8], [1, 0]], burst=(n(26), t), **f)
    layer(a, 'spikes', 'spark_streak', mix(c, w, .35), (.18, .34), 5, [[0, s * .55], [.3, s * .4], [1, 0]], [[0, 0], [.6, .1], [1, 1]], 5 * pw, Orientation=2, Rotation=[0, 0], Speed=[45 * sp, 95 * sp], SpreadAngle=[180, 180], Drag=9, Squash=[[0, 2.6], [1, 1.2]], ZOffset=1.4, burst=(n(9), t + .02), **f)
    layer(a, 'spikes ink', 'spark_streak', dk, (.22, .4), 5, [[0, s * .5], [1, s * .15]], [[0, 0], [.6, .1], [1, 1]], 1, LightEmission=0, Orientation=2, Rotation=[0, 0], Speed=[35 * sp, 80 * sp], SpreadAngle=[180, 180], Drag=9, Squash=[[0, 2.4], [1, 1]], ZOffset=.9, burst=(n(7), t + .02), **f)
    layer(a, 'dots', 'glow_soft', mix(c, w, .6), (.4, 1.1), 5, [[0, .35], [1, 0]], [[0, 0], [1, 0]], 30 * pw, Speed=[6 * sp, 24 * sp], SpreadAngle=[180, 180], Drag=3, Acceleration=[0, -6, 0], burst=(n(26), t), **f)
    layer(a, 'debris', 'shard', [c, dk], (.7, 1.3), 5, [[0, .8], [1, 0]], [[0, 0], [1, 0]], 3 * pw, Speed=[14 * sp, 30 * sp], SpreadAngle=[80, 80], Acceleration=[0, -40, 0], Drag=2.5, RotSpeed=[-400, 400], burst=(n(18), t), **f)
    layer(a, 'smoke', 'flip_smoke_4x4', dk, (.5, 1), 5, [[0, s * .15], [1, s * .55]], SOFT(.8), 1, LightEmission=0, Speed=[8 * sp, 18 * sp], SpreadAngle=[180, 180], Drag=4, burst=(n(9), t + .05), **f)
    # 3) the floor answers a moment later and stays longest
    for k in range(3): layer(g, f'wave{k}', ('ring_thin', 'swirl_ring', 'flip_wisp_ring_4x4')[k], mix(c, w, .15 * k), (.4 + .15 * k,) * 2, 5, OUT(s * (1.7 - .3 * k)), GO, (1.8, 1.8, 2.4)[k] * pw, Orientation=3, burst=(1, t + .05 + .04 * k))
    layer(g, 'crack', 'web_electric', c, (.6, .9), 5, OUT(s * 1.1), [[0, 0], [.6, .2], [1, 1]], 3 * pw, Orientation=3, burst=(2, t + .05)); layer(g, 'dust ring', 'dust_ring', mix(c, w, .4), (.55, .8), 5, OUT(s * 1.7), [[0, 0], [.5, .1], [1, 1]], 9 * pw, Orientation=3, RotSpeed=[60, 90], burst=(2, t + .05))
    layer(g, 'floor smoke', 'flip_smoke_4x4', dk, (.6, 1.1), 5, [[0, s * .2], [1, s * .6]], SOFT(.7), 1, LightEmission=0, Speed=[10 * sp, 20 * sp], SpreadAngle=[90, 90], Drag=4, burst=(n(8), t + .08), **f)
    if b.get('element'): element(b, c, dk, s, pw, am, sp)
def lie(v):   # a turn whose up axis points along v
    l = math.sqrt(sum(q * q for q in v)); y = [q / l for q in v]; h = [1, 0, 0] if abs(y[0]) < .8 else [0, 0, 1]; cr = lambda a, d: [a[1] * d[2] - a[2] * d[1], a[2] * d[0] - a[0] * d[2], a[0] * d[1] - a[1] * d[0]]; z1 = cr(h, y); l = math.sqrt(sum(q * q for q in z1)); z1 = [q / l for q in z1]; x = cr(y, z1); return [x[0], y[0], z1[0], x[1], y[1], z1[1], x[2], y[2], z1[2]]
def blow(b, c, dk, s, pw, am, sp):   # the heavy hit, seen from 40 studs. size = height of the thrown earth in studs, "at" = point on the FLOOR, "earth" = colour of the ground, color = the magic in it. fx:Emit()
    global layer; full = layer; half = lambda v: v / 2 if isinstance(v, (int, float)) else [[k[0], *[i / 2 for i in k[1:]]] for k in v]   # all sizes here are real studs; Roblox draws Size as half the side
    def layer(at, name, tex, color, life, rate, size, *q, **p): return full(at, name, tex, color, life, rate, half(size), *q, **p)
    try: blow_layers(b, c, dk, s, pw, am, sp)
    finally: layer = full
def blow_layers(b, c, dk, s, pw, am, sp):
    x, y, z1 = b.get('at', [0, 0, 0]); t = b.get('delay', 0); w = '#ffffff'; e = b.get('earth', '#7a5a3c'); ed = mix(e, '#0a0706', .62); el = mix(e, '#fff3e0', .42); g = spot(x, y + .1, z1); f = dict(LockedToPart=False); up = dict(Orientation=1, Rotation=[0, 0]); n = lambda k: max(1, round(k * am)); GO = [[0, 0], [.55, .12], [1, 1]]; TORN = [[0, 0], [.86, 0], [1, 1]]
    # 1) contact: two frames, small and white. It says "now", it is not the effect
    a = spot(x, y + s * .1, z1); layer(a, 'contact', 'star_impact', w, (.08, .08), 5, [[0, s * .5], [1, s * .34]], [[0, 0], [1, .2]], 3 * pw, LightEmission=.7, Rotation=[0, 0], ZOffset=7, burst=(1, t)); layer(spot(x, y + s * .22, z1), 'contact glow', 'glow_soft', c, (.2, .2), 5, [[0, s * .8], [1, s * .6]], [[0, .62], [1, 1]], 1.1 * pw, ZOffset=5, burst=(1, t))   # high and near enough that the floor does not cut it into half a ball
    # 2) the tall thing: one big torn picture, a darker one behind it, two smaller ones beside, the magic burning inside its foot
    for k, (dx, q, tilt, dt, col, life, zo) in enumerate(((0, 1.1, 0, 0, ed, 1.55, -1), (-.17, .74, -24, .03, mix(e, ed, .45), 1.3, -.5), (.2, .66, 27, .05, mix(e, ed, .3), 1.2, -.4), (0, 1, 0, .01, [el, e, mix(e, ed, .3)], 1.45, 0))):
        o = spot(x + dx * s, y + s * q * (.485 if not tilt else .40), z1 - .1 * s * abs(dx), name='Earth'); layer(o, f'earth{k}', 'flip_blast_4x4', col, (life / sp, life / sp), 5, s * q, TORN, 1.5 if k == 3 else 1.1, LightEmission=.06, **{**up, 'Rotation': [tilt, tilt]}, ZOffset=zo, burst=(1, t + dt), **f)
    o = spot(x, y + s * .3, z1, name='Earth'); layer(o, 'inner fire', 'flip_blast_4x4', [mix(c, w, .75), c, mix(c, dk, .4)], (.75, .75), 5, s * .62, [[0, 0], [.45, .15], [1, 1]], 3.2 * pw, LightEmission=.45, ZOffset=.6, burst=(1, t), **up, **f)
    # 3) stones: flight is calculated, so each one really lands, throws dust and lies there before it sinks
    G = 92.
    for k in range(b.get('stones', 7)):
        m = k * 2.399 + rnd.uniform(-.35, .35); T = rnd.uniform(.85, 1.45) / sp; R0 = s * rnd.uniform(.32, .85); q = s * (.045 + .07 * rnd.random() ** 1.8); v = [math.cos(m) * R0 / T, G * T / 2, math.sin(m) * R0 / T]; V = math.sqrt(sum(i * i for i in v)); h = spot(x, y + q * .4, z1, lie(v), 'Throw'); L = spot(x + math.cos(m) * R0, y + q * .32, z1 + math.sin(m) * R0, name='Land'); col = mix(e, '#8f8a86', rnd.uniform(.1, .55)); fr = 16 * max(1, round(T * 20 / 16)) / T   # whole turns: it lands on the picture it will lie on
        layer(h, f'stone{k}', 'flip_rock_4x4', col, (T, T), 5, q * 2, [[0, 0], [1, 0]], 1.5, LightEmission=.02, Speed=[V, V], Acceleration=[0, -G, 0], FlipbookMode=0, FlipbookFramerate=[fr, fr], FlipbookBlendFrames=False, FlipbookStartRandom=False, Rotation=[k * 50, k * 50], burst=(1, t), **f)
        layer(L, f'lying{k}', 'flip_rock_4x4', col, (1.5 + .12 * k,) * 2, 5, [[0, q * 2], [1, q * 1.7]], [[0, 0], [1, 0]], 1.35, LightEmission=.02, FlipbookMode=0, FlipbookFramerate=[0, 0], FlipbookBlendFrames=False, Rotation=[k * 50, k * 50], Acceleration=[0, -1.1 * q, 0], burst=(1, t + T), **f)
        layer(L, f'dust{k}', 'flip_billow_4x4', el, (.7, 1), 5, [[0, q * 1.2], [.4, q * 3], [1, q * 4]], [[0, .15], [.4, .4], [1, 1]], 1.2, LightEmission=.05, Speed=[5, 11], SpreadAngle=[85, 85], Drag=4, Rotation=[0, 360], RotSpeed=[-60, 60], burst=(3, t + T), **f)
    layer(spot(x, y + .5, z1), 'gravel', 'flip_rock_4x4', [el, e], (1, 1.6), 5, [[0, s * .022, s * .014], [1, s * .022, s * .014]], [[0, 0], [1, 0]], 1.4, LightEmission=.02, Speed=[s * 1.1, s * 2.4], SpreadAngle=[52, 52], Acceleration=[0, -G, 0], FlipbookMode=0, FlipbookFramerate=[14, 30], FlipbookBlendFrames=False, FlipbookStartRandom=True, burst=(n(34), t), **f)
    # 4) the floor: a hard ring twice as wide as the hole, a skirt of dust rolling out, cracks that glow and cool
    layer(g, 'crack', 'crack_floor', mix(e, '#050303', .86), (3.4, 3.4), 5, [[0, s * .2], [.02, s * 1.02], [.03, s * 1.08], [1, s * 1.1]], [[0, 0], [.72, .05], [1, 1]], 1, LightEmission=0, Orientation=3, Rotation=[0, 0], ZOffset=.2, burst=(1, t)); layer(g, 'crack glow', 'crack_floor', [w, mix(c, w, .3), c, mix(c, dk, .6)], (1.9, 1.9), 5, [[0, s * .2], [.03, s * 1.0], [1, s * 1.05]], [[0, 0], [.35, .1], [1, 1]], 3.4 * pw, LightEmission=.5, Orientation=3, Rotation=[0, 0], ZOffset=.3, burst=(1, t))
    layer(g, 'ring', 'ring_wave', [w, mix(c, w, .4), c], (.42, .42), 5, [[0, s * .4], [1, s * 2.3]], GO, 2.6 * pw, LightEmission=.45, Orientation=3, ZOffset=.4, burst=(1, t)); layer(g, 'ring shadow', 'ring_wave', mix(e, '#050303', .8), (.5, .5), 5, [[0, s * .36], [1, s * 2.22]], [[0, .1], [.5, .35], [1, 1]], 1, LightEmission=0, Orientation=3, ZOffset=.3, burst=(1, t + .02)); layer(g, 'ring dust', 'ring_wave', el, (.75, .75), 5, [[0, s * .3], [1, s * 1.95]], [[0, .1], [.5, .35], [1, 1]], 1.2, LightEmission=.1, Orientation=3, ZOffset=.35, burst=(1, t + .03))
    N = n(15)
    for k in range(N):
        m = k * math.tau / N + rnd.uniform(-.11, .11); h = spot(x + math.cos(m) * s * .16, y + s * .1, z1 + math.sin(m) * s * .16, lie([math.cos(m), .1, math.sin(m)]), 'Skirt'); q = rnd.uniform(.8, 1.2)
        layer(h, f'skirt{k}', 'flip_billow_4x4', [el, e, mix(e, ed, .35)], (.95 * q, 1.25 * q), 5, [[0, s * .16], [.35, s * .42 * q], [1, s * .6 * q]], [[0, .05], [.75, .1], [1, 1]], 1.25, LightEmission=.05, Speed=[s * 1.7 * q, s * 1.9 * q], Drag=4.5, Acceleration=[0, 1.6, 0], Rotation=[-70, 70], RotSpeed=[-30, 30], Squash=FLAT(-.18), burst=(1, t + .02), **f)
    # 5) sparks now, smoke later: the smoke keeps the colour of the magic low down and moves off to one side
    layer(a, 'sparks', 'spark_streak', mix(c, w, .5), (.3, .8), 5, [[0, s * .07], [1, .1]], [[0, 0], [.7, 0], [1, 1]], 9 * pw, Orientation=2, Rotation=[0, 0], Speed=[s, s * 3], SpreadAngle=[75, 75], Drag=2.5, Acceleration=[0, -50, 0], Squash=[[0, 1.6], [1, .3]], burst=(n(30), t), **f); layer(a, 'embers', 'glow_soft', [mix(c, w, .6), c], (1.3, 2.8), 5, [[0, .3], [1, .06]], [[0, 0], [.7, .2], [1, 1]], 12 * pw, Speed=[4, s], SpreadAngle=[70, 70], Drag=2, Acceleration=[1.5, 3, 0], burst=(n(26), t + .15), **f)
    for k in range(4): h = spot(x + (k - 1.5) * s * .12, y + s * (.13 + .07 * k), z1 + s * .06 * (-1) ** k, name='Late'); layer(h, f'late{k}', 'flip_billow_4x4', [mix(mix(e, el, .15), c, .24 - .06 * k), mix(mix(e, ed, .25), c, .1), mix(e, ed, .6)], (1.7 + .25 * k,) * 2, 5, [[0, s * .34], [.3, s * .66], [1, s * 1.05]], [[0, 1], [.18, .1], [.6, .3], [1, 1]], 1.15, LightEmission=.06, Speed=[s * (.05 + .035 * k),] * 2, Acceleration=[1.8, .5, 0], Rotation=[k * 17 - 25] * 2, RotSpeed=[-12, 12], ZOffset=-.6, burst=(1, t + .62 + .07 * k), **f)
def combo(b, c, dk, s, pw, am, sp):   # three sword cuts, each bigger: call fx:Emit(). "times" = seconds of the cuts, "angles" = how each one lies
    P = b.get('at', [0, 3.6, -1]); w = '#ffffff'; A = b.get('angles', [-25, 200, 90]); a = spot(*P); f = dict(LockedToPart=False)
    for k, t in enumerate(b.get('times', [0, .22, .5])):
        g = s * (.85 + .2 * k); r = [A[k % len(A)]] * 2; L = .34 + .06 * k; H = [[0, 0], [.7, 0], [1, 1]]
        layer(a, f'cut ink{k}', 'flip_slash_4x4', dk, (L * 1.25,) * 2, 5, g * 1.12, H, 1, LightEmission=0, Rotation=r, ZOffset=.8, burst=(1, t)); layer(a, f'cut{k}', 'flip_slash_4x4', c, (L,) * 2, 5, g, H, 1.8 * pw, LightEmission=.15, Rotation=r, ZOffset=1, burst=(1, t)); layer(a, f'cut white{k}', 'flip_slash_4x4', mix(c, w, .8), (L * .5,) * 2, 5, g * .99, [[0, .45], [.4, .65], [1, 1]], 1.2 * pw, LightEmission=.5, Squash=FLAT(-.12), Rotation=r, ZOffset=1.1, burst=(1, t))
        layer(a, f'cut glow{k}', 'swirl_arc', c, (L,) * 2, 5, g * 1.05, SOFT(.5), 1.6 * pw, Rotation=[r[0] + 200] * 2, RotSpeed=[500, 500], ZOffset=.5, burst=(1, t)); layer(a, f'line{k}', 'spark_streak', mix(c, w, .8), (.14, .14), 5, [[0, g * .4], [1, g * .95]], [[0, 0], [1, .8]], 4 * pw, Rotation=[r[0] + 90] * 2, Squash=FLAT(2.2), ZOffset=1.2, burst=(1, t + .05))
        layer(a, f'sparks{k}', 'spark_streak', mix(c, w, .5), (.25, .6), 5, [[0, 1.1], [1, .1]], [[0, 0], [1, 0]], 14 * pw, Orientation=2, Rotation=[0, 0], EmissionDirection=5, Speed=[18 * sp, 45 * sp], SpreadAngle=[70, 70], Drag=5, Squash=FLAT(1.2), burst=(max(1, round((9 + 6 * k) * am)), t + .04), **f); layer(a, f'dots{k}', 'glow_soft', mix(c, w, .6), (.5, 1), 5, [[0, .28], [1, 0]], [[0, 0], [1, 0]], 26 * pw, EmissionDirection=5, Speed=[6 * sp, 20 * sp], SpreadAngle=[80, 80], Drag=3, burst=(max(1, round((7 + 5 * k) * am)), t + .04), **f)
    layer(a, 'last star', 'star_impact', mix(c, w, .5), (.14, .14), 5, [[0, s * .3], [1, s * .55]], [[0, 0], [1, .6]], 1.6 * pw, LightEmission=.5, Rotation=[20, 20], ZOffset=1.3, burst=(1, t + .03)); layer(a, 'last crackle', 'flip_bolt_4x4', mix(c, w, .4), (.2, .4), 5, s * .6, [[0, 0], [1, .6]], 3 * pw, ZOffset=1.2, burst=(2, t + .08)); layer(a, 'last debris', 'shard', [c, dk], (.5, 1), 5, [[0, .5], [1, 0]], [[0, 0], [1, 0]], 2.5 * pw, EmissionDirection=5, Speed=[14 * sp, 30 * sp], SpreadAngle=[70, 70], Acceleration=[0, -40, 0], RotSpeed=[-400, 400], burst=(max(1, round(12 * am)), t + .04), **f)
    e = spot(P[0], .12, P[2]); layer(e, 'last wave', 'swirl_ring', c, (.45, .45), 5, [[0, s * .3], [.2, s], [1, s * 1.5]], [[0, 0], [1, 1]], 1.8 * pw, Orientation=3, burst=(1, t + .06)); layer(e, 'last dust', 'flip_smoke_4x4', dk, (.7, 1.2), 5, [[0, s * .12], [1, s * .4]], SOFT(.7), 1, LightEmission=0, Speed=[8, 16], SpreadAngle=[90, 90], Drag=4, burst=(8, t + .06), **f)
SIZE = dict(ground=16, limbs=1, rim=1, glow=9, sparks=9, embers=10, smoke=9, curtain=16, flare=9, storm=16, suction=6, portal=10, lightning=8, slashes=10, burst=9, blow=26, combo=8, pose=1)
for b in R['blocks']:
    k = b['block']; c = b.get('color', R.get('color', '#4aa8ff')); dk = b.get('dark', R.get('dark', mix(c, '#000000', .85)))
    if k == 'layer': e = {x: v for x, v in b.items() if x not in ('block', 'at', 'tex', 'color', 'name')}; layer(spot(*b.get('at', [0, 3, 0])), b.get('name', 'layer'), b['tex'], c, **{dict(Lifetime='life', Rate='rate', Size='size', Transparency='tr', Brightness='power').get(x, x): v for x, v in e.items()}); continue
    if k not in SIZE: sys.exit(f'unknown block {k}; blocks: {", ".join(SIZE)}')
    globals()[k](b, c, dk, b.get('size', SIZE[k]), b.get('power', 1), b.get('amount', 1), b.get('speed', 1))
json.dump(dict(roots=[ROOT], inst=I), open(sys.argv[2], 'w')); E = [v['props'] for v in I.values() if v['cls'] == 'ParticleEmitter']; miss = sorted({n for n, i in IDS.items() if i.startswith('vfxkit') and any(p['Texture'] == i for p in E)}); print(R.get('name'), len(E), 'layers;', 'not uploaded yet: ' + ', '.join(miss) if miss else 'all pictures uploaded')
if '--tex' in sys.argv:
    t = sys.argv[sys.argv.index('--tex') + 1]; os.makedirs(t, exist_ok=True); [shutil.copy(f'{KIT}/textures/{n}.png', f'{t}/' + i.split('/')[-1]) for n, i in IDS.items() if os.path.exists(f'{KIT}/textures/{n}.png')]
