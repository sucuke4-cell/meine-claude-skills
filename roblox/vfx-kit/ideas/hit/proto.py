"""draft of a calmer hit: proto.py <recipe> <model> --tex folder   block hit, "element": fire, ice or nothing (magic in any colour)"""
import sys,os
K=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..'); src=open(K+'/tools/vfx_recipe.py').read().replace("HERE = os.path.dirname(os.path.abspath(__file__))",f"HERE = '{K}/tools'")
src=src.replace("\nR = json.load(","\nIDS.update(splinter_a='vfxkit://9001', splinter_b='vfxkit://9002')\nR = json.load(",1)
MY='''
def hit(b, c, dk, s, pw, am, sp):   # s = reach in studs
    x, y, z1 = b.get('at', [0, 3, -.9]); t = b.get('delay', 0); w = '#ffffff'; el = b.get('element'); f = dict(LockedToPart=False); fb = dict(FlipbookLayout=2, FlipbookMode=1, FlipbookBlendFrames=True); n = lambda k: max(1, round(k * am)); a = spot(x, y, z1); g = spot(0, .14, 0); hot = mix(shift(c, .03), w, .45); deep = shift(c, -.03, 1.1, .5)
    if el == 'fire': hot, c, deep = '#ffd27a', '#ff7a18', '#8a1f06'
    # 1) contact: two frames, small. It says "now", it is not the effect
    layer(a, 'contact', 'glow_soft', [mix(hot, w, .6), c], (.10, .10), 5, [[0, s * .20], [.4, s * .30], [1, s * .08]], [[0, 0], [1, .5]], 1.6 * pw, LightEmission=.8, ZOffset=2, burst=(1, t)); layer(a, 'warmth', 'glow_soft', c, (.28, .28), 5, [[0, s * .55], [1, s * .8]], [[0, .55], [1, 1]], .9 * pw, LightEmission=.8, ZOffset=1, burst=(1, t))
    layer(a, 'needles', 'spark_streak', [mix(hot, w, .5), c], (.10, .17), 5, [[0, s * .26], [.3, s * .2], [1, 0]], [[0, 0], [.5, 0], [1, 1]], 2.4 * pw, Orientation=2, Rotation=[0, 0], Speed=[s * 3.2, s * 6.5], SpreadAngle=[180, 180], Drag=8, Squash=[[0, 2.2], [1, 1]], ZOffset=1.5, burst=(n(13), t), **f)
    # 2) matter flies out of the point, mostly to the sides and up, so the middle is free again after a blink
    for k in range(7):
        q = (k + .5) / 7 * math.tau + .3; dx, dy = math.cos(q), max(-.12, math.sin(q) * .85 + .18); v = lie([dx, dy, -.15 if k not in (3, 5) else .3]); o = spot(x + dx * s * .05, y + dy * s * .05 + (.5 if dy < 0 else 0), z1 + (.9 if k not in (3, 5) else -.1), v); big = (.44, .24, .50, .26, .36, .20, .38)[k] * s; go = dict(Speed=[s * (1.7, 2.6, 1.9, 2.9, 1.6, 2.4, 2.1)[k]] * 2, Drag=5, Rotation=[k * 51 - 20, k * 51 + 20], RotSpeed=[-25, 25], Acceleration=[0, 2.2, 0], burst=(1, t + .015 * (k % 3)), **fb, **f); life = (.80 + .09 * (k % 4),) * 2; SZ = [[0, big * .35], [.12, big * .8], [.4, big * 1.05], [1, big * 1.25]]
        front = k in (3, 5); zo = 1.6 if front else -2.6
        if el == 'fire':
            m = k % 3 + 1; layer(o, 'fire body', f'blast_body{m}', w, life, 5, SZ, [[0, 0], [.6, .1], [1, 1]], 1, LightEmission=0, ZOffset=zo, **go); layer(o, 'fire heat', f'blast_heat{m}', '#ff9a3a', life, 5, SZ, [[0, .35], [.5, .6], [1, 1]], .9 * pw, LightEmission=1, ZOffset=zo + .05, **go)
        else:
            col = [mix(c, w, .82), mix(c, w, .55), mix(c, w, .25)] if el == 'ice' else [hot, c, deep, dk]; layer(o, 'burst', f'blast_smoke{k % 2 + 1}', col, life, 5, SZ, [[0, .05], [.35, .2], [1, 1]], (1.15 if el == 'ice' else 1.35) * pw, LightEmission=.12 if el == 'ice' else .35, ZOffset=zo, **go)
    if el != 'ice': layer(a, 'sparks', 'spark_streak', [mix(hot, w, .3), c, deep], (.35, .8), 5, [[0, .6], [.5, .4], [1, 0]], [[0, 0], [.7, 0], [1, 1]], 3.4 * pw, Orientation=2, Rotation=[0, 0], Speed=[s * 1.6, s * 4.2], SpreadAngle=[180, 180], Drag=3.2, Acceleration=[0, -16, 0], Squash=[[0, 1.2], [1, .4]], ZOffset=.8, burst=(n(24), t), **f)
    # 3) a thin pressure ring in the air and one on the floor: lines, no light
    layer(a, 'air ring', 'ring_wave', mix(c, w, .35), (.26, .26), 5, [[0, s * .12], [1, s * .5]], [[0, .2], [.4, .6], [1, 1]], 1.2 * pw, LightEmission=.4, ZOffset=-1.2, burst=(1, t + .02)); layer(g, 'floor ring', 'ring_wave', mix(c, w, .25), (.38, .38), 5, [[0, s * .15], [1, s * 1.1]], [[0, .1], [.5, .4], [1, 1]], 1.4 * pw, LightEmission=.4, Orientation=3, burst=(1, t + .05))
    layer(g, 'crack', 'crack_floor', [deep, dk, dk], (1.1, 1.1), 5, [[0, s * .18], [.10, s * .62], [1, s * .62]], [[0, 0], [.55, .15], [1, 1]], 1, LightEmission=0, Orientation=3, Rotation=[20, 20], ZOffset=.02, burst=(1, t + .03)); layer(g, 'crack light', 'crack_floor', [hot, c], (.42, .42), 5, [[0, s * .18], [.25, s * .62], [1, s * .62]], [[0, .1], [1, 1]], 1.1 * pw, LightEmission=.7, Orientation=3, Rotation=[20, 20], ZOffset=.04, burst=(1, t + .03))
    dust = mix('#8d93a6', c, .25) if el != 'fire' else '#6a5a50'
    for k in range(6): q = k / 6 * math.tau + .5; layer(spot(math.cos(q) * s * .12, 1.1, math.sin(q) * s * .12, lie([math.cos(q), .2, math.sin(q)])), 'dust', f'blast_smoke{k % 2 + 1}', [dust, mix(dust, dk, .5)], (.7, 1), 5, [[0, s * .08], [.3, s * .15], [1, s * .22]], [[0, .25], [.4, .45], [1, 1]], 1, LightEmission=0, Speed=[s * 1.0, s * 1.5], Drag=4, burst=(1, t + .05), ZOffset=-.4, **fb, **f)
    if el == 'ice':
        for k in range(12): q = k / 12 * math.tau + rnd.random() * .4; layer(spot(x, y, z1 + .2, lie([math.cos(q), math.sin(q) * .8 + .35, rnd.uniform(-.4, .2)])), 'splinter', 'splinter_' + 'ab'[k % 2], [w, w], (.55, .95), 5, FLAT(s * rnd.uniform(.06, .15)), [[0, 0], [.75, 0], [1, 1]], 1.25 * pw, LightEmission=.05, Orientation=2, Rotation=[0, 0], Speed=[s * rnd.uniform(1.2, 2.6)] * 2, Drag=2.2, Acceleration=[0, -22, 0], ZOffset=.6, burst=(1, t), **f)
        for k, (q, h) in enumerate(((-1.15, 2.6), (-.62, 1.7), (.55, 2.1), (1.2, 3.0), (2.5, 1.9), (-2.4, 1.6))):   # ice bites out of the floor round the feet, leaning outwards, unequal
            h *= s / 5.4; d = [math.sin(q) * .62, 1, math.cos(q) * .45]; l = math.sqrt(sum(v * v for v in d)); d = [v / l for v in d]; px, pz = math.sin(q) * 1.8, math.cos(q) * 1.5; layer(spot(px + d[0] * h * .42, d[1] * h * .42, pz + d[2] * h * .42, lie(d)), 'ice out of the floor', 'glacier_' + 'ab'[k % 2], [w, w], (1.15 + .05 * k,) * 2, 5, [[0, 0], [.07, h * .42], [.10, h * .56], [.14, h * .52], [.9, h * .52], [1, h * .4]], [[0, 0], [.82, 0], [1, 1]], 1.2 * pw, LightEmission=0, Orientation=2, Rotation=[0, 0], Speed=[.002, .002], ZOffset=.1, burst=(1, t + .04 + .012 * k))
    else:
        for k in range(8): q = k / 8 * math.tau + rnd.random(); layer(spot(x, .5, 0, lie([math.cos(q) * .7, 1, math.sin(q) * .7])), 'stones', 'flip_rock_4x4', [dust, mix(dust, dk, .5)], (.6, .95), 5, FLAT(s * rnd.uniform(.022, .055)), [[0, 0], [.8, 0], [1, 1]], 1, LightEmission=0, Rotation=[0, 360], RotSpeed=[-200, 200], Speed=[s * rnd.uniform(1.1, 2)] * 2, Acceleration=[0, -38, 0], burst=(1, t + .05), **f)
'''
src=src.replace("SIZE = dict(ground=16,",MY+"\nSIZE = dict(hit=9, ground=16,",1)
src+='''
if '--tex' in sys.argv: [shutil.copy(f'{K}/ideas/hit/new_o{k}.png', f'{t}/900{k}.png') for k in (1, 2)]
'''
src = 'K = ' + repr(K) + '\n' + src
exec(compile(src,'proto','exec'))
