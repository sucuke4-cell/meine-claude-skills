"""Draft of two shadow auras: proto.py <recipe> <model> --tex folder ; styles shadowA (ink) shadowB (tendrils). Pictures come from ink3d.py, folder in SHADOW_TEX."""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.abspath(H + '/../..'); src = open(K + '/tools/vfx_recipe.py').read().replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = '{K}/tools'")
NEW = ['new_flip_ink1_4x4', 'new_flip_ink2_4x4', 'new_flip_ink3_4x4', 'new_flip_arm1_4x4', 'new_flip_arm2_4x4']; T = os.environ['SHADOW_TEX']
src = src.replace("\nR = json.load(", "\nIDS.update({n: f'vfxkit://{9001 + i}' for i, n in enumerate(%r)})\nR = json.load(" % NEW, 1)
MY = '''
def aura(b, c, dk, s, pw, am, sp):
    st = b['style']; n = LEVEL[b.get('level', 'legendary')]; q, big = QUIET[n]; w = '#ffffff'; ph = .55 if R.get('phone') else 1; wide = 1.16 if ph < 1 else 1; lit = mix(c, w, .30); deep = shift(c, -.03, 1.1, .6)
    g = (.58 + .10 * n) * wide; AL = [[0, 1], [.2, .06], [.65, .12], [1, 1]]; I1, I2, W1, A1, A2 = NAMES
    def ink(x, y, z0, h, lean, tx, rate=2.2, zo=-2.2, life=(1.1, 1.6), tr=0, col=None, br=1.5, le=0):   # the picture stands on its foot; lean = degrees to the left
        h *= g; r = math.radians(lean); a = spot(x - math.sin(r) * h * .36, y + math.cos(r) * h * .36, z0, lie([-math.sin(r), math.cos(r), 0]))   # Orientation 2: the foot stays at the body from every side. A turn on the screen is wrong as soon as you look from behind
        layer(a, 'ink', tx, col or [c, mix(c, dk, .35), mix(c, dk, .8)], life, rate * q ** .4 * ph * am, [[0, h * .7], [.4, h * .86], [1, h]], [[u, 1 - (1 - v) * (1 - tr)] for u, v in AL], br * pw, LightEmission=le, Orientation=2, Rotation=[-9, 9], RotSpeed=[-7, 7], Speed=[.15 * sp, .6 * sp], ZOffset=zo)
    def arm(x, y, z0, h, lean, k, zo=-2.5, fps=13):   # one tendril = one picture that keeps running, two lives overlap so it never blinks
        h *= g; r = math.radians(lean); a = spot(x - math.sin(r) * h * .40, y + math.cos(r) * h * .40, z0, lie([-math.sin(r), math.cos(r), 0]))
        layer(a, 'tendril', (A1, A2)[k], [c, mix(c, dk, .2)], (32 / fps, 32 / fps), fps / 16, h, [[0, 1], [.3, 0], [.7, 0], [1, 1]], 1.05 * pw, LightEmission=0, Orientation=2, Rotation=[0, 0], ZOffset=zo, FlipbookMode=0, FlipbookFramerate=[fps, fps])
        layer(a, 'tendril dark', (A1, A2)[k], [dk, dk], (32 / fps, 32 / fps), fps / 16, h * 1.05, [[0, 1], [.3, 0], [.7, 0], [1, 1]], 1, LightEmission=0, Orientation=2, Rotation=[0, 0], ZOffset=zo - .1, FlipbookMode=0, FlipbookFramerate=[fps, fps])
    layer(spot(0, 4.5, 1.2), 'light behind', 'flip_smoke_4x4', [c, deep], (1.6, 2.2), 3.2 * ph, [[0, 4.6 * g], [1, 6.8 * g]], [[0, 1], [.35, .55], [1, 1]], 1.15 * pw, LightEmission=.25, RotSpeed=[-12, 12], ZOffset=-3.8)   # violet haze behind everything: only in front of light can black be seen at night
    def black(x, y, h, lean, tx, rate=2.6): ink(x, y, .7, h * 1.08, lean, tx, rate, -3, (1.3, 1.9), 0, [dk, dk, dk], 1)   # the same ink without light, bigger and behind: the dark must be wider than the glow
    if st == 'shadowA':
        for m, (x, y, h, l, t) in enumerate(((-.6, 4.2, 5.6, 2, I1), (.6, 4.2, 5.6, -2, I2), (-1.5, 2.9, 4.2, 14, I1), (1.5, 2.9, 4.2, -14, I2), (0, 4.6, 6.6, 0, W1))): black(x, y, h, l, t)
        for m, (x, y, h, l, t) in enumerate(((0, 4.5, 4.6, 0, W1), (-1.4, 3.5, 3.5, 2, I1), (1.4, 3.5, 3.5, -2, I2), (-.7, 4.3, 4.3, 0, I1), (.7, 4.3, 4.3, 0, I2), (-.2, 5, 5.4, 0, W1), (0, 3.6, 5, 0, W1))):
            if m < (3, 3, 5, 7, 7)[n - 1]: ink(x, y, .45, h, l, t, zo=-2.4 - .01 * m)
        for m, (x, y, h, l) in enumerate(((-1.95, 2.9, 2.2, 22), (1.95, 2.9, 2.2, -22), (-1.1, 1.2, 1.9, 20), (1.1, 1.2, 1.9, -20), (-2.05, 2.3, 1.7, 30), (2.05, 2.3, 1.7, -30), (-.6, 5, 2.4, 10), (.6, 5, 2.4, -10))):   # the lower ones drip DOWN from the hands
            if m < (2, 4, 6, 8, 8)[n - 1]: ink(x, y, .25, h, l, (I1, I2)[(x > 0) ^ (abs(l) > 90)], 2.2, -1.9, (.9, 1.3))
    else:
        for x, h, l, t in ((-.9, 4.2, 6, I1), (.9, 4.2, -6, I2)): black(x, 3.4, h, l, t)
        G = ((1, -.9, 3.4, 5.6, 34, 1), (1, .9, 3.4, 5.1, -40, 0), (2, .3, 4.2, 5.2, -6, 0), (3, -1.1, 2.9, 5, 74, 1), (3, 1.1, 2.9, 5.4, -66, 0), (4, -.5, 4, 7, 16, 1), (4, .6, 4, 6.6, -22, 0), (5, -1, 2.3, 4.6, 92, 0), (5, 1, 2.4, 4.3, -96, 1))   # seen from the front x runs to the left: picture 0 curls to the left, so it belongs to x > 0
        for m, (lv, x, y, h, l, k) in enumerate(G):
            if lv <= n: arm(x, y, .7, h, l, k, fps=(12, 10, 13, 11)[m % 4])
        for m, (x, y, h, l) in enumerate(((-1.3, 3.5, 2.6, 16), (1.3, 3.5, 2.6, -16), (0, 4.5, 2.6, 0), (-1.9, 2.5, 2.2, 24), (1.9, 2.5, 2.2, -24), (-1, .9, 2, 20), (1, .9, 2, -20))):
            if m < (2, 3, 5, 7, 7)[n - 1]: ink(x, y, .3, h, l, I2 if x > 0 else I1, 2, -1.9)
    layer(spot(0, .12, 0), 'floor ink', 'flip_smoke_4x4', [dk, dk], (1.8, 2.6), 5 * ph, [[0, 2 * g], [1, 7.4 * g]], SOFT(.85), 1, LightEmission=0, Orientation=3, RotSpeed=[-16, 16], ZOffset=-1.2)
    if n >= 3: layer(spot(0, .16, 0), 'floor light', 'flip_coldair_a_4x4', [c, deep], (1.6, 2.2), 2.4 * ph, [[0, 3 * g], [1, 7 * g]], SOFT(.35), 1.1 * pw, LightEmission=.2, Orientation=3, RotSpeed=[-25, 25], ZOffset=-1.1)
    if n >= 2:   # light is pulled IN: streaks run to the body
        for x, y in ((-3.4, 4.6), (3.4, 4.6), (-3.4, 2.2), (3.4, 2.2), (0, 7.2))[:n + 0]:
            v = [-x, 3.2 - y, 0]; layer(spot(x * g, y, .4, lie(v)), 'pulled light', 'spark_streak', [c, mix(c, w, .6)], (.5, .8), 1.5 * n * ph * am, [[0, 0], [.4, .2], [1, .05]], [[0, .2], [1, .1]], 2.6 * pw, Orientation=2, Rotation=[0, 0], LockedToPart=False, Speed=[3, 4.5], SpreadAngle=[24, 24], ZOffset=-1.5)
'''.replace('NAMES', repr(tuple(NEW)))
src = src.replace("SIZE = dict(hit=9,", MY + "\nSIZE = dict(aura=1, hit=9,", 1)
src = src.replace("if os.path.exists(f'{KIT}/textures/{n}.png')]", f"if os.path.exists(f'{{KIT}}/textures/{{n}}.png')]; [shutil.copy(f'{T}/{{n}}.png', f'{{t}}/' + i.split('/')[-1]) for n, i in IDS.items() if n.startswith('new_')]")
exec(compile(src, 'proto', 'exec'))
