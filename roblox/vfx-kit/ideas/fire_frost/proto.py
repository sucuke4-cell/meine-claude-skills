"""draft of four new looks: proto.py <recipe> <model> --tex folder ; styles fireA fireB frostA frostB"""
import sys,os
K=os.path.abspath('../..'); src=open(K+'/tools/vfx_recipe.py').read().replace("HERE = os.path.dirname(os.path.abspath(__file__))",f"HERE = '{K}/tools'")
NEW=['new_flip_tongue_a_4x4','new_flip_tongue_b_4x4','new_flip_feather_4x4','new_spikes_a','new_spikes_b']
src=src.replace("\nR = json.load(","\nIDS.update({n: f'vfxkit://{9001 + i}' for i, n in enumerate(%r)})\nR = json.load("%NEW,1)
MY='''
def out(x, y, zz, v):   # a spot on the body whose up axis points along v
    return spot(x, y, zz, lie(v))
def aura(b, c, dk, s, pw, am, sp):
    st = b['style']; n = LEVEL[b.get('level', 'legendary')]; q, big = QUIET[n]; w = '#ffffff'; ph = .55 if R.get('phone') else 1; wide = 1.16 if ph < 1 else 1; HARD = [[0, .25], [.1, 0], [.8, 0], [1, 1]]; top = n - 1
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
