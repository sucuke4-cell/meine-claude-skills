"""draft of four new looks: proto.py <recipe> <model> --tex folder ; styles fireA fireB frostA frostB"""
import sys,os
K=os.path.abspath('../..'); src=open(K+'/tools/vfx_recipe.py').read().replace("HERE = os.path.dirname(os.path.abspath(__file__))",f"HERE = '{K}/tools'")
NEW=['new_flip_tongue_a_4x4','new_flip_tongue_b_4x4','new_flip_feather_4x4','new_spikes_a','new_spikes_b','new_flip_lash1_4x4','new_flip_lash2_4x4','new_flip_lick1_4x4','new_ice1','new_ice2','new_hoar1','new_g1','new_g2','new_o1','new_o2','new_flip_fall1_4x4','new_flip_fall2_4x4']
src=src.replace("\nR = json.load(","\nIDS.update({n: f'vfxkit://{9001 + i}' for i, n in enumerate(%r)})\nR = json.load("%NEW,1)
MY='''
def out(x, y, zz, v):   # a spot on the body whose up axis points along v
    return spot(x, y, zz, lie(v))
def fire_mix(c, dk, sp, pw, am, n, q, big, ph, wide):   # A and B together: many licks that close to a point, and a few big flames that whip out. All pictures come out of a 3D fire
    w = '#ffffff'; top = n - 1; g = big * (.72 + .07 * n) * wide; t1, t2, t3 = ('new_flip_lash1_4x4', 'new_flip_lash2_4x4', 'new_flip_lick1_4x4'); warm = ['#ffffff', '#ffe2c4', '#ff9a66']; AL = [[0, 1], [.16, .12], [.62, .2], [1, 1]]
    def flame(x, y, z0, h, lean, tx, rate, tr=0, zo=-2, col=warm, le=.55, life=(.62, .9), br=1.5):
        r = math.radians(lean); d = [-math.sin(r), math.cos(r), 0]; a = spot(x + d[0] * h * .36, y + d[1] * h * .36, z0)
        layer(a, 'flame', tx, col, life, rate * q ** .5 * ph * am, [[0, h * .62], [.35, h * .74], [1, h * .84]], [[u, 1 - (1 - v) * (1 - tr)] for u, v in AL], br * pw, LightEmission=le, Squash=[[0, .5], [1, .5]], Orientation=0, LockedToPart=True, Rotation=[lean - 7, lean + 7], RotSpeed=[-9, 9], Speed=[.5 * sp, 1.5 * sp], EmissionDirection=1, FlipbookStartRandom=False, ZOffset=zo)
    for x, y, h, l in ((0, 4.6, 4.3, 0), (-.9, 3.9, 3.7, 15), (.9, 3.9, 3.7, -15), (-1.75, 3.2, 3.1, 24), (1.75, 3.2, 3.1, -24)): flame(x, y, .45, h * g, l, (t1, t2)[(x > 0) ^ (abs(x) > 1)], 5.5, .05, -2.4, ['#ffd9bd', '#ff9a66', '#e0481e'], .35, (.75, 1.1), 1.25)   # the mane, redder and behind
    for x, y, h, l in ((-.45, 4.5, 2.7, 4), (.45, 4.5, 2.7, -4), (-1.3, 3.8, 2.3, 7), (1.3, 3.8, 2.3, -7), (-1.95, 3.1, 1.9, 10), (1.95, 3.1, 1.9, -10), (-1.95, 2.0, 1.7, 9), (1.95, 2.0, 1.7, -9), (-1.05, .7, 1.9, 8), (1.05, .7, 1.9, -8)): flame(x, y, .3, h * g, l, (t3, t1, t2)[int(abs(x * 7 + y * 3)) % 3], 6, 0, -1.9)   # the licks on the edges of the body
    for x in (-1.5, 1.5, 0): flame(x * .9, 4.0 if x else 5.05, -.5, 1.25 * g, 0, t3, 2.2, .5, .1, warm, .7, (.45, .7), 1.1)   # thin flames IN FRONT on shoulders and hair: the fire sits on the body, not behind it
    layer(spot(0, 3.4, .8), 'glow', 'glow_soft', [c, c], (.5, .9), 3 * ph, [[0, 6.5 * g], [1, 7.2 * g]], [[0, 1], [.4, .86], [1, 1]], 1.2 * pw, LightEmission=1, LockedToPart=True, ZOffset=-3.4)
    layer(spot(0, 6.6, .5), 'smoke', 'flip_smoke_4x4', ['#3a2a26', '#241c1c'], (1, 1.6), 3.2 * q * ph, [[0, 1.3], [1, 4]], SOFT(.26), .7 * pw, LightEmission=0, LockedToPart=False, Speed=[2.4 * sp, 3.6 * sp], SpreadAngle=[16, 16], RotSpeed=[-25, 25], ZOffset=-2.8)
    if n >= 2: layer(part('Zone', ROOT, [0, 3.8, .2], [3.8, 4.6, 1.4], 1), 'embers', 'spark_streak', ['#ffb04a', '#ff4a0c'], (.6, 1.4), 9 * top * ph, [[0, .06], [.15, .2], [.7, .14], [1, 0]], [[0, 0], [.8, 0], [1, 1]], 3 * pw, LightEmission=1, Orientation=2, Rotation=[0, 0], LockedToPart=False, Speed=[2 * sp, 5.5 * sp], SpreadAngle=[32, 32], Acceleration=[.8, 2, 0], Drag=.8, ZOffset=-.4)
def frost_mix(c, dk, sp, pw, am, n, q, big, ph, wide):   # clear crystals with hoar frost grown over them, cold air falls
    w = '#ffffff'; top = n - 1; g = big * (.72 + .07 * n) * wide; POP = [[0, 0], [.05, .72], [.10, 1.05], [.15, 1], [.92, 1], [1, .97]]; AL = [[0, 0], [.88, 0], [1, 1]]
    G = ((-1.45, 3.95, -.42, 3.1), (1.5, 3.95, .55, 2.5), (-.35, 4.8, -.1, 2.2), (.62, 4.7, .34, 1.6), (-1.95, 3.0, -1.0, 1.9), (1.95, 3.1, 1.05, 2.2), (-1.95, 2.0, -1.5, 1.1), (1.95, 2.0, 1.45, 1.4), (-1.0, .7, -1.25, 1.2), (1.0, .55, 1.3, .8))
    for k, (x, y, t, h) in enumerate(G):
        h *= 1.12 * g; d = [math.sin(t), math.cos(t), .16]; a = spot(x + d[0] * h * .36, y + d[1] * h * .36, .28 + .04 * (k % 3), lie(d)); v = dict(Orientation=2, LockedToPart=True, Rotation=[0, 0], Speed=[.002, .002]); b = spot(x + d[0] * h * .30, y + d[1] * h * .30, .34, lie(d))
        layer(a, 'crystal', ('new_ice1', 'new_ice2')[k % 2], [w, mix(c, w, .75)], (2.6, 3.4), .62, [[u, s * h] for u, s in POP], AL, 1.22 * pw, LightEmission=.06, ZOffset=-2.1, **v)
        if k in (0, 1, 3, 4, 5, 7): layer(b, 'hoar', 'new_hoar1', [w, mix(c, w, .6)], (2.4, 3.2), .6, [[0, 0], [.12, h * .88], [.9, h * .96], [1, h * .96]], [[0, 0], [.8, .05], [1, 1]], 1.0 * pw, LightEmission=.08, ZOffset=-2.4, **{**v, 'Rotation': [6, 16] if x > 0 else [-16, -6]})
        layer(a, 'deep', ('new_ice1', 'new_ice2')[k % 2], ['#0b2c63', '#0b2c63'], (2.6, 3.4), .62, [[u, s * h * 1.07] for u, s in POP], [[0, .25], [.88, .25], [1, 1]], 1, LightEmission=0, ZOffset=-2.6, **v)
    for x, y in ((-1.5, 3.4), (1.5, 3.4), (-.6, 1.2), (.6, 1.2), (0, 4.6)): layer(spot(x, y, .3), 'cold falls', 'flip_smoke_4x4', [mix(c, w, .65), c], (1.1, 1.7), 5 * q * ph, [[0, .9], [.4, 1.8], [1, 3]], SOFT(.30), 1.3 * pw, LightEmission=.2, LockedToPart=False, Speed=[.2, .5], Acceleration=[0, -2.2 * sp, 0], Drag=.5, ZOffset=-1.5, RotSpeed=[-25, 25])
    layer(spot(0, .3, 0), 'cold floor', 'flip_smoke_4x4', [mix(c, w, .4), c], (1.4, 2.2), 6 * q * ph, [[0, 1.6], [1, 6]], SOFT(.36), 1.2 * pw, LightEmission=.15, Orientation=3, LockedToPart=False, RotSpeed=[-20, 20], ZOffset=-1)
    layer(spot(0, 3.4, .8), 'glow', 'glow_soft', [c, c], (.9, 1.4), 2.5 * ph, [[0, 6.2 * g], [1, 6.8 * g]], [[0, 1], [.5, .88], [1, 1]], 1 * pw, LightEmission=1, LockedToPart=True, ZOffset=-3.4)
    if n >= 2: layer(part('Zone', ROOT, [0, 4, 0], [4.8, 3.4, 2.4], 1), 'ice dust', 'glow_soft', [w, c], (1.2, 2.2), 7 * top * ph, [[0, 0], [.2, .07], [1, 0]], [[0, .2], [1, .2]], 1.6 * pw, LightEmission=1, LockedToPart=False, Speed=[.1, .4], Acceleration=[.15, -1.2, 0], ZOffset=.1)
def ice_new(st, c, dk, sp, pw, am, n, q, big, ph, wide):
    w = '#ffffff'; top = n - 1; g = big * (.72 + .07 * n) * wide; still = dict(Orientation=2, LockedToPart=True, Rotation=[0, 0], Speed=[.002, .002]); cold = mix(c, w, .6)
    GROW = [[0, 0], [.05, .8], [.08, 1.04], [.11, 1], [.94, 1], [1, .98]]; AL = [[0, 0], [.92, 0], [1, 1]]
    def fall(x, y, z0, h, lean, rate, tr=.45, zo=-1.2):   # cold air is heavy and pours down
        r = math.radians(lean); a = spot(x + math.sin(r) * h * .3, max(y - h * .32, h * .68), z0); k = int(abs(x * 5 + y)) % 2
        layer(a, 'cold air', ('new_flip_fall1_4x4', 'new_flip_fall2_4x4')[k], [cold, c], (.9, 1.4), rate * q ** .5 * ph, [[0, h * .6], [1, h * .85]], [[0, 1], [.25, tr], [.6, tr + .1], [1, 1]], (1.15 if st == 'iceA' else .8) * pw, LightEmission=.15, Squash=[[0, .45], [1, .45]], Orientation=0, LockedToPart=True, Rotation=[lean - 8, lean + 8], RotSpeed=[-8, 8], Speed=[.3 * sp, .8 * sp], EmissionDirection=4, ZOffset=zo)
    if st == 'iceA':   # few, big, unequal: two glacier blocks grow out of the back over the shoulders, small ones sit ON the shoulder and the arm
        for x, y, t, h, tx, z0, zo in ((-1.2, 3.3, -.50, 3.9, 'new_g2', .7, -2.4), (1.15, 3.2, .44, 3.3, 'new_g1', .7, -2.4), (-1.5, 2.2, -1.12, 2.1, 'new_g1', .6, -2.2), (1.5, 2.1, 1.2, 1.7, 'new_g2', .6, -2.2), (1.62, 3.98, .22, .95, 'new_g1', -.15, .1), (-1.66, 3.98, -.3, 1.25, 'new_g2', -.1, .1)):
            h *= g; d = [math.sin(t), math.cos(t), .12]; a = spot(x + d[0] * h * .42, y + d[1] * h * .42, z0, lie(d))
            layer(a, 'glacier', tx, [w, w], (4, 4.4), .46, [[u, s * h] for u, s in GROW], AL, 1.25 * pw, LightEmission=0, ZOffset=zo, **still)
        for x, l in ((-1.6, -8), (1.6, 8)): fall(x, 3.2, -.2, 2.6 * g, l, 2.6, .5, -.6)
    else:              # a cold wind: air pours down the body, broken ice hangs in it and slowly turns
        for x, y, h, l, z0 in ((-1.7, 4.3, 4, -12, .4), (1.7, 4.3, 4, 12, .4), (-.6, 5.5, 4.2, -14, .5), (.6, 5.5, 4.2, 14, .5), (-1.1, 2.6, 3.2, -16, .4), (1.1, 2.6, 3.2, 16, .4)): fall(x, y, z0, h * g, l, 4, .3, -2.2)
        for x, y, h, t, z0, k in ((-2.9, 4.5, 1.9, -.25, .5, 0), (2.8, 3.6, 2.2, .20, .5, 1), (-2.7, 2.1, 1.3, -.5, -.4, 1), (2.35, 5.3, 1.25, .45, .4, 0), (-1.75, 5.75, 1.0, -.15, .5, 1), (2.5, 1.5, .95, .6, -.5, 0)):
            h *= g; d = [math.sin(t), math.cos(t), 0]; a = spot(x * g, y, z0, lie(d)); layer(a, 'splinter', ('new_o1', 'new_o2')[k], [w, w], (2.4, 3), .8, [[0, h * .2], [.12, h], [.9, h], [1, h * .9]], [[0, 1], [.12, 0], [.85, 0], [1, 1]], 1.25 * pw, LightEmission=0, ZOffset=.1 if z0 < 0 else -1.5, **{**still, 'Speed': [.10, .16]})
    for x, y in ((-.8, 1.75), (.8, 1.75)): layer(spot(x, y, 0), 'low fog', 'flip_smoke_4x4', [mix(c, w, .7), c], (1.2, 1.9), 4.5 * q * ph, [[0, .8], [.4, 1.5], [1, 2.1]], SOFT(.30), 1.2 * pw, LightEmission=.15, LockedToPart=False, Speed=[.2, .6], SpreadAngle=[80, 80], Acceleration=[0, -.35 * sp, 0], Drag=.6, ZOffset=-.6, RotSpeed=[-25, 25])
    layer(spot(0, .25, 0), 'floor fog', 'flip_smoke_4x4', [mix(c, w, .5), c], (1.5, 2.3), 6 * q * ph, [[0, 2], [1, 7]], SOFT(.42), 1.2 * pw, LightEmission=.15, Orientation=3, LockedToPart=False, RotSpeed=[-20, 20], ZOffset=-1)
    if n >= 2: layer(part('Zone', ROOT, [0, 5, 0], [5.6, 2.5, 3], 1), 'snow', 'glow_soft', [w, mix(c, w, .5)], (1.6, 2.6), 10 * top * ph, [[0, 0], [.15, .05, .025], [.8, .045, .02], [1, 0]], [[0, .25], [1, .4]], 1.5 * pw, LightEmission=.6, LockedToPart=False, Speed=[.1, .4], Acceleration=[.35, -1.1, 0], ZOffset=.1)
def aura(b, c, dk, s, pw, am, sp):
    st = b['style']; n = LEVEL[b.get('level', 'legendary')]; q, big = QUIET[n]; w = '#ffffff'; ph = .55 if R.get('phone') else 1; wide = 1.16 if ph < 1 else 1; HARD = [[0, .25], [.1, 0], [.8, 0], [1, 1]]; top = n - 1
    if st == 'fireM': return fire_mix(c, dk, sp, pw, am, n, q, big, ph, wide)
    if st in ('iceA', 'iceB'): return ice_new(st, c, dk, sp, pw, am, n, q, big, ph, wide)
    if st == 'frostM': return frost_mix(c, dk, sp, pw, am, n, q, big, ph, wide)
    if st[:4] == 'fire':
        hot, deep = mix(shift(c, .065), w, .25), shift(c, -.045, 1.1, .68); up = dict(Orientation=1, LockedToPart=True, RotSpeed=[0, 0], EmissionDirection=1)
        if st == 'fireA':   # many licks that stand on shoulders, arms, head and legs and all run to a point above the head
            F = [(x, y, l, r) for x, y, l, r in ((-1.75, 3.5, 1.9, 9), (1.75, 3.5, 1.9, -9), (-1.2, 4.2, 2.5, 7), (1.2, 4.2, 2.5, -7), (-.55, 4.9, 2.9, 4), (.55, 4.9, 2.9, -4), (0, 5.1, 3.3, 0), (-1.95, 2.4, 1.6, 12), (1.95, 2.4, 1.6, -12), (-1.0, .9, 1.4, 10), (1.0, .9, 1.4, -10), (-1.05, 2.0, 1.5, 8), (1.05, 2.0, 1.5, -8))]
            for k, (x, y, l, r) in enumerate(F):
                h = l * big * (.72 + .07 * n) * wide; a = spot(x, y + h * .22, .35); rr = 4.2 * q ** .5 * ph * am
                layer(a, 'edge', 'new_flip_tongue_a_4x4', [c, deep], (.5, .75), rr, [[0, h * .86], [.4, h], [1, h * .9]], HARD, 1.15 * pw, LightEmission=.15, Rotation=[r - 7, r + 7], Speed=[.9 * sp, 1.6 * sp], ZOffset=-2.3, **up)
                layer(a, 'heart', 'new_flip_tongue_a_4x4', [hot, hot, c], (.42, .62), rr, [[0, h * .55], [.4, h * .64], [1, h * .5]], HARD, 1.3 * pw, LightEmission=.4, Rotation=[r - 5, r + 5], Speed=[.5 * sp, 1 * sp], ZOffset=-1.9, **up)
        else:   # few big flames that whip back like a mane
            F = ((0, 4.9, 4.4, 0), (-.95, 4.1, 3.9, 20), (.95, 4.1, 3.9, -20), (-1.7, 3.1, 3.1, 36), (1.7, 3.1, 3.1, -36), (-1, 1.5, 2.2, 16), (1, 1.5, 2.2, -16))
            for x, y, l, r in F:
                h = l * big * (.72 + .07 * n) * wide; t = math.radians(r); a = spot(x - math.sin(t) * h * .22, y + math.cos(t) * h * .2, .45); rr = 4 * q ** .5 * ph * am; d = lie([-math.sin(t), math.cos(t), .25])
                a = spot(x - math.sin(t) * h * .24, y + math.cos(t) * h * .24, .5, d); v = dict(Orientation=2, LockedToPart=True, Rotation=[-6, 6])
                layer(a, 'edge', 'new_flip_tongue_b_4x4', [c, deep], (.55, .85), rr, [[0, h * .85], [.4, h], [1, h * 1.02]], HARD, 1.15 * pw, LightEmission=.15, Speed=[1.2 * sp, 2 * sp], ZOffset=-2.3, **v)
                layer(a, 'heart', 'new_flip_tongue_b_4x4', [hot, hot, c], (.45, .7), rr, [[0, h * .5], [.4, h * .62], [1, h * .5]], HARD, 1.3 * pw, LightEmission=.4, Speed=[.3 * sp, .8 * sp], ZOffset=-1.9, **v)
        zn = part('Zone', ROOT, [0, 3.4, 0], [3.6, 4.4, 1.6], 1)
        if n >= 2: layer(zn, 'embers', 'spark_streak', [mix(hot, w, .4), c], (.5, 1), 3.2 * top * ph, [[0, .1], [.2, .34], [1, 0]], [[0, 0], [1, 0]], 3.2 * pw, Orientation=2, Rotation=[0, 0], LockedToPart=False, Speed=[3 * sp, 6.5 * sp], SpreadAngle=[20, 20], Drag=1, ZOffset=-.5)
    else:
        ice, deep = mix(c, w, .72), shift(c, .05, 1.05, .55); G = ((-1.6, 3.95, -.75, .9), (1.6, 3.95, .75, .9), (-.75, 4.5, -.42, 1), (.75, 4.5, .42, 1), (0, 5.05, 0, 1.05), (-2.0, 2.9, -1.15, .8), (2.0, 2.9, 1.15, .8), (-1.9, 2.0, -1.5, .6), (1.9, 2.0, 1.5, .6), (-.95, 1.0, -1.35, .55), (.95, 1.0, 1.35, .55))
        for k, (x, y, t, l) in enumerate(G[:{1: 5, 2: 7, 3: 9, 4: 11, 5: 11}[n]] if n < 4 else G):
            l *= (1, 1.28, .8, 1.12, .7)[(k * 2) % 5] if st == 'frostA' and k not in (4,) else 1.1; h = l * (2.25 if st == 'frostA' else 2.0) * big * (.74 + .07 * n) * wide; d = [math.sin(t), math.cos(t), .22]; v = dict(Orientation=2, LockedToPart=True, Rotation=[0, 0], Speed=[.002, .002])
            POP = [[0, 0], [.05, h * .8], [.09, h * 1.06], [.14, h], [.9, h], [1, h * .94]]; AL = [[0, 0], [.86, 0], [1, 1]]
            if st == 'frostA':   # needles of clear ice that shoot out, stand, and break
                a = spot(x + d[0] * h * .30, y + d[1] * h * .30, .30, lie(d)); tx = ('new_spikes_a', 'new_spikes_b')[k % 2]
                layer(a, 'ice dark', tx, [deep, deep], (2.2, 2.7), .85, [[u, z2 * 1.13] for u, z2 in POP], AL, 1 * pw, LightEmission=0, ZOffset=-2.6, **v)
                layer(a, 'ice', tx, [ice, c], (2.0, 2.5), .85, POP, AL, 1.25 * pw, LightEmission=.12, ZOffset=-2.2, **v)
            else:   # hoar frost: feathers with needles at 60 degrees
                a = spot(x + d[0] * h * .34, y + d[1] * h * .34, .30, lie(d))
                layer(a, 'rime shade', 'new_flip_feather_4x4', [deep, deep], (1.8, 2.4), 1.3, h * 1.12, [[0, 0], [1, 0]], 1 * pw, LightEmission=0, ZOffset=-2.6, **{**v, 'Rotation': [-9, 9]})
                layer(a, 'rime', 'new_flip_feather_4x4', [ice, c], (1.7, 2.3), 1.5, h, [[0, 0], [1, 0]], 1.3 * pw, LightEmission=.25, ZOffset=-2.2, **{**v, 'Rotation': [-9, 9]})
        for x, y in ((-1.4, 3.2), (1.4, 3.2), (0, 2.4), (-.5, .9), (.5, .9)):   # cold air is heavy: it runs DOWN the body and out over the floor
            layer(spot(x, y, .3), 'cold falls', 'flip_smoke_4x4', [mix(c, w, .55), c], (1, 1.4), 6 * q * ph, [[0, .9], [.4, 1.7], [1, 2.7]], SOFT(.34), 1.25 * pw, LightEmission=.15, LockedToPart=False, Speed=[.2, .5], Acceleration=[0, -2.2 * sp, 0], Drag=.5, ZOffset=-1.6, RotSpeed=[-25, 25])
        layer(spot(0, .3, 0), 'cold floor', 'flip_smoke_4x4', [mix(c, w, .35), deep], (1.4, 2), 7 * q * ph, [[0, 1.4], [1, 5.6]], SOFT(.42), 1.2 * pw, LightEmission=.15, Orientation=3, LockedToPart=False, RotSpeed=[-20, 20], ZOffset=-1)
        if n >= 3: layer(part('Zone', ROOT, [0, 4, 0], [4.6, 3, 2.4], 1), 'flakes', 'emoji_sparkle' if 0 else 'glint_star4', [w, c], (1, 1.8), 3.5 * top * ph * .6, [[0, 0], [.3, .24], [1, 0]], [[0, 0], [1, 0]], 2.2 * pw, LockedToPart=False, Speed=[.1, .4], Acceleration=[0, -1.3, 0], ZOffset=.2)
'''
src=src.replace("SIZE = dict(ground=16,",MY+"\nSIZE = dict(aura=1, ground=16,",1)
src=src.replace("if os.path.exists(f'{KIT}/textures/{n}.png')]","if os.path.exists(f'{KIT}/textures/{n}.png')]; [shutil.copy(f'tex/{n}.png', f'{t}/' + i.split('/')[-1]) for n, i in IDS.items() if n.startswith('new_')]")
exec(compile(src,'proto','exec'))
