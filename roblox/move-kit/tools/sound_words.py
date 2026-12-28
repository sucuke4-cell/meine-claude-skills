"""Words of sound: every material as a small group of layers made from real recordings (BigSoundBank.com, CC0; the number is the number there).
t = second of the hit, g = level in dB, k = size (small = big and slow), p = left/right."""
import itertools
_n = itertools.count()
class Ls(list): pass  # L, H and TONE give a list with one layer, so everything adds up with +
def S(x): return {'op': 'speed', 'x': x}
def LP(f): return {'op': 'lp', 'f': f}
def HP(f): return {'op': 'hp', 'f': f}
def ENV(*p): return {'op': 'env', 'points': [list(q) for q in p]}
def SW(*p): return {'op': 'sweep', 'f': [list(q) for q in p]}
def DI(d, m=.5): return {'op': 'distort', 'drive': d, 'mix': m}
def W(x): return {'op': 'width', 'x': x}
def TAME(p=.7): return {'op': 'tame', 'p': p}
def ST(x): return {'op': 'stretch', 'x': x}
REV = {'op': 'reverse'}
def GR(dur, n, size=.08, speed=(.7, 1.3), dens=None, seed=1): return {'op': 'grains', 'dur': dur, 'n': n, 'size': size, 'speed': list(speed), 'density': dens or [[0, 1], [dur, 1]], 'seed': seed}
def LOOP(dur, join=.25): return {'op': 'loop', 'dur': dur, 'join': join}
def L(f, a, d, at, g, *ops, **kw):  # one layer
    r = {'name': f'l{next(_n)}', 'at': max(0, at), 'gain': g, 'src': {'file': f, 'start': a, 'dur': d}, 'chain': list(ops)}; r.update(kw); return Ls([r])
def H(f, a, d, t, g, *ops, **kw): return L(f, a, d, t, g, *ops, **{'hit': True, 'fade': [.002, min(.4, d * .5)], **kw})
def TONE(f0, f1, d, at, g, **kw): return Ls([{'name': f'l{next(_n)}', 'at': max(0, at), 'gain': g, 'src': {'gen': 'tone', 'f': [[0, f0], [d * .35, (f0 + f1) * .42], [d, f1]], 'dur': d, 'partials': [[1, 1], [2, .25]]}, 'chain': [DI(4, .4), ENV((0, 0), (d * .3, -5), (d, -40))], 'fade': [.004, d * .5], **kw}])

# ---- the way to the hit
def wind(t, d, g=-14, k=1., p0=0., p1=0.):  # air that climbs and ends right before the hit
    return [L('0152', 21.5, d * 2.4, t - .03, g, S([[0, .8 * k], [d, 1.9 * k]]), SW((0, 260), (d * .6, 900), (d, 3000)), ENV((0, -40), (d * .55, -14), (d * .9, 0), (d, -3)), ends=True, pan=[[0, p0], [d, p1]], fade=[.05, .03])]
def swish(t, g=-12, k=1., p=0., f='0572', a=7.42): return [H(f, a, .7, t, g, S(k), LP(3800), pan=p, fade=[.01, .25])]  # something long moves past
def suck(t0, d, g=-12, k=1.):  # everything is pulled in, stops at once
    return [L('0722', 6, d, t0, g, TAME(), S([[0, .24 * k], [d, .55 * k]]), SW((0, 250), (d * .7, 900), (d, 2200)), ENV((0, -40), (d * .3, -14), (d * .92, 0), (d, -6)), pan=[[0, -.5], [d * .5, .5], [d, 0]], fade=[.1, .03]),
            L('0152', 5, d * 1.6, t0, g - 5, S([[0, .7], [d, 1.5]]), SW((0, 400), (d, 2600)), ENV((0, -40), (d * .9, 0), (d, -8)), W(1.7), fade=[.1, .03])]
def groan(t0, d, g=-16, k=1.): return [L('2355', .3, 1.3, t0, g, ST(max(1, d * .42)), S(.5 * k), LP(1400), fade=[d * .25, d * .3], room=.3), L('2890', 42, 1.2, t0, g - 5, GR(d, int(d * 16) + 4, .22, (.35 * k, .6 * k), [[0, .2], [d * .7, 1], [d, .3]], seed=int(t0 * 10) + 2), LP(1500), fade=[d * .25, d * .3], room=.3)]  # the hull bends: slow metal and wood fibres. A rope tone sounded like an animal, single pieces like knocking
def drumroll(t, d=1., g=-15): return [L('2400', 2 - d, d - .02, t - .02, g, S(1.0), LP(2600), ENV((0, -24), (d * .8, -3), (d - .02, 0)), ends=True, fade=[.05, .02])]
# ---- weight
def thud(t, g=-7, k=.75, tone=True): return [H('2340', 0, 1.4, t, g, S(k), DI(6), LP(1300), fade=[.002, .5])] + ([TONE(105 * k + 20, 42, .7, t, g - 4)] if tone else [])
def stone(t, g=-9, k=.62, p=0.): return [H('1022', 16.48, 1.1, t, g, S(k), LP(3800), pan=p, room=.25)]
def rubble(t, d=1., g=-20, k=.8, n=26): return [L('1022', 11.6, 6, t, g, GR(d, n, .09, (.55 * k, 1.1 * k), [[0, 1], [d, .05]]), LP(3400), room=.3, fade=[.01, d * .5])]
def boom(t, g=-8): return [H('1808', 0, .3, t, g, S(.42), DI(7), LP(2400), fade=[.002, .3]), L('3180', .2, 2.4, t, g - 5, S(1.1), {'op': 'band', 'f': 420, 'oct': 2.6}, ENV((0, 0), (.3, -5), (1.6, -45)), fade=[.004, .6], room=.2)]
def thunder(t, g=-7, k=1.25): return [H('3184', 14.22, 2.6, t, g, S(k), DI(6, .4), LP(3600), ENV((0, 0), (.4, -5), (1.7, -40)), fade=[.002, .8], hall=.15)]
def gust(t, d=1., g=-14): return [L('0152', 22, d * 1.4, t, g, S(1.2), DI(7, .4), SW((0, 3600), (d, 320)), ENV((0, -8), (.06, 0), (d, -40)), W(1.8), fade=[.02, d * .5])]
# ---- water
def splash(t, g=-6, k=.95, big=True, p=0.):
    o = [H('1520', .08, 1.6, t, g, TAME(.8), S(k), LP(4800), fade=[.002, .9], room=.2, pan=p)]
    return o + ([H('1519', .05, 1.9, t + .015, g + 1, TAME(.8), S(k * .97), LP(4600), W(1.6), fade=[.004, 1], room=.2), H('1521', .1, 1.7, t + .05, g - 4, TAME(), S(k * 1.02), LP(4200), pan=.3, fade=[.004, .9])] if big else [])
def splish(t, g=-14, k=1., p=0.): return [H('1530', .06, 1, t, g, TAME(.6), S(k), LP(4200), pan=p, fade=[.002, .5], room=.2)]
def pour(t, d=1.2, g=-14, up=.12): return [L('0219', 12, d + .4, t, g, S(.92), SW((0, 3600), (d, 900)), ENV((0, -40), (up, 0), (d * .5, -5), (d, -45)), W(1.7), fade=[.03, d * .4], room=.15)]
def rainwall(t0, d, g=-13, mid=.5): return [L('0219', 24, d * 1.2 + .3, t0, g, S([[0, .8], [d * mid, 1.05], [d, .85]]), SW((0, 900), (d * mid, 3600), (d, 700)), ENV((0, -34), (d * mid, 0), (d, -34)), W(1.8), fade=[.1, .3]),
                                            L('0265', 20, d + .5, t0, g - 1, S(1.), SW((0, 600), (d * mid, 2600), (d, 500)), ENV((0, -34), (d * mid, 0), (d, -36)), W(1.9), fade=[.1, .3])]
def gurgle(t0, d=1., g=-14, k=.6): return [L('0183', 8, d * k + .2, t0, g, S(k), LP(1300), fade=[.08, d * .35], room=.2)]
def bubbles(t0, d=1., g=-18, n=22, sp=(.5, 1.1)): return [L('1074', 10.6, 18, t0, g, GR(d, n, .09, sp, [[0, .4], [d * .8, 1], [d, .5]]), LP(3200), room=.25, fade=[.02, .15])]
def bubblepop(t, g=-13, k=.8, p=0., i=0): return [H('1074', [1.46, 10.72, 15.5, 17.96, 19.2, 23.04][i % 6], .3, t, g, S(k), LP(3000), pan=p, room=.3, fade=[.002, .12])]
def drops(t, n=4, g=-22, step=.13, p=.8): return [H('1384', 11.55, .4, t, g, LP(2500), rep={'times': [t + step * i * (1 + .25 * i) for i in range(n)], 'speeds': [.7, .95, .6, .82, 1.05], 'pan': p}, room=.4, fade=[.003, .15])]
# ---- ice and snow
def ice(t, g=-8, k=.6, p=0.): return [H('2206', .12, 1, t, g, S(k), DI(5, .4), LP(4600), pan=p, room=.2), H('2208', .2, .7, t + .01, g - 5, S(k * .85), LP(3400), pan=-p, room=.2), H('1299', 3.68, .5, t + .005, g - 6, S(k * .7), LP(2600), pan=p, room=.2)]
def shards(t, d=.8, g=-20, n=22, k=.8): return [L('2205', .2, 1.3, t, g + 2, GR(d, n, .08, (.55 * k, 1.05 * k), [[0, 1], [d, .08]]), LP(4200), room=.3, fade=[.004, d * .5]), L('1642', 2, 4, t, g - 1, GR(d, n, .08, (.4 * k, .75 * k), [[0, 1], [d, .08]], seed=4), LP(3600), W(1.5), room=.3, fade=[.004, d * .5])]
def icegrow(t0, d, g=-16, n=34, k=.8): return [L('2205', .2, 1.3, t0, g, GR(d, n, .07, (.5 * k, 1.05 * k), [[0, .15], [d * .7, .6], [d, 1]]), LP(4400), room=.25, pan=[[0, -.5], [d, .5]], fade=[.05, .04])]
def snow(t, g=-12, k=.8, p=0.): return [H('0208', 3.7, .5, t, g, S(k), LP(2600), pan=p, fade=[.004, .2]), H('2890', 42.05, .5, t, g - 4, S(k), LP(3400), pan=p, fade=[.004, .2])]
def snowroll(t0, d, g=-12, mid=.5): return [L('0208', .5, d * .6, t0, g, TAME(.8), S(.55), LOOP(d, .2), SW((0, 400), (d * mid, 2200), (d, 400)), ENV((0, -34), (d * mid, 0), (d, -36)), W(1.6), fade=[.1, .3]),
                                            L('0152', 30, d * 1.1, t0, g - 3, S(.9), SW((0, 300), (d * mid, 1700), (d, 260)), ENV((0, -34), (d * mid, 0), (d, -36)), W(1.9), fade=[.1, .3]), L('1022', 11.6, 8, t0, g - 7, GR(d, int(d * 14), .1, (.45, .8), [[0, .1], [d * mid, 1], [d, .1]]), LP(1800), fade=[.1, .3])]
# ---- wood, metal, ship
def wood(t, g=-9, k=.7, p=0.): return [H('1299', 3.68, .5, t, g, S(k), LP(4200), pan=p, room=.2), H('1300', .14, .6, t + .012, g - 3, S(k * .85), LP(3800), pan=-p, room=.2)]
def planks(t, d=.8, g=-18, n=16): return [L('2890', 42, 1.2, t, g + 3, GR(d, n + 14, .24, (.35, .62), [[0, 1], [d, .08]], seed=n), LP(2400), W(1.6), room=.3, fade=[.004, d * .5]), L('1022', 16.4, 2, t, g + 2, S(.5), LP(1800), ENV((0, 0), (.3, -6), (min(3, d), -34)), room=.25, fade=[.004, .5]), H('1300', .14, .6, t, g + 2, S(.5), LP(2200), room=.2)]
def barrel(t, g=-9, k=.8, p=0.): return [H('0223', 1.08, .7, t, g, S(k), LP(2600), pan=p, room=.15), H('1299', 3.7, .4, t + .01, g - 5, S(k * .95), LP(4200), pan=p)]
def chain(t, g=-14, k=.8, d=1.1): return [H('0360', .2, 1.4, t, g - 3, S(.7 * k), DI(6, .6), LP(1700), room=.12), H('0359', 2.2, d, t + .03, g - 5, S(.65 * k), DI(6, .6), LP(1500), room=.12)]
def clank(t, g=-12, k=.6, p=0.): return [H('1771', .05, .6, t, g, S(k), LP(3400), pan=p, room=.3)]
def cannon(t, g=-6, p=0.): return [H('1807', 0, .2, t, g, S(.34), DI(8), LP(2200), pan=p, fade=[.002, .2], hall=.12), H('2338', 0, 1, t, g - 2, S(.7), LP(900), fade=[.002, .4])]
def creak(t0, d=.8, g=-20, k=.6): return groan(t0, d, g + 1, k * 1.8)
# ---- lightning
def zap(t, g=-9, k=.9, p=0., i=0): return [H('0952', [2.74, 2.94, 3.4, 8.14][i % 4], .3, t, g, S(k), DI(5, .4), LP(4400), pan=p, room=.25, fade=[.002, .16]), H('1997', 0, .3, t, g - 4, S(k * .55), LP(3200), pan=p, room=.25, fade=[.002, .15])]
def arc(t0, d, g=-16, k=.7, trem=14): return [L('0950', .4, 3, t0, g, TAME(.5), S(k), LOOP(d, .3), LP(3200), {'op': 'trem', 'f': trem, 'depth': .45}, ENV((0, -30), (d * .2, -3), (d * .8, 0), (d, -30)), fade=[.06, .12], pan=[[0, -.6], [d * .5, .6], [d, -.6]])]
def hum(t0, d, g=-20): return [L('2118', 2, d * .8 + .3, t0, g, S([[0, .7], [d, 1.1]]), LP(1500), ENV((0, -34), (d * .9, 0), (d, -24)), fade=[.1, .05])]
# ---- claws, shadow
def claw(t, g=-9, k=.9, p=0.): return [H('2576', .44, .5, t, g - 3, S(k * .7), LP(4600), pan=p, room=.2, fade=[.004, .25]), H('0671', 12.52, .5, t + .01, g, S(k * .8), LP(3600), pan=p, fade=[.003, .25]), H('0573', 9.3, .6, t - .02, g - 1, S(k * 1.1), LP(3000), pan=-p, fade=[.02, .25])]
def growl(t0, g=-13, k=.42, d=1.05): return [L('1881', 0, d, t0, g, S(k), LP(2200), fade=[.12, .6], room=.2)]
def mist(t0, d=1.2, g=-16): return [L('0747', 22, d * .5, t0, g, TAME(.7), S(.45), SW((0, 500), (d * .3, 1900), (d, 400)), ENV((0, -30), (d * .25, 0), (d, -36)), W(1.9), fade=[.05, .3], hall=.2)]
def paws(t, n=5, g=-17, step=.11): return [H('1837', .5, .3, t, g, LP(1500), rep={'times': [t + i * step for i in range(n)], 'speeds': [.62, .7, .58, .66], 'pan': .5}, fade=[.004, .12])]
# ---- glass, magic
SCALE = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21]
def box(t, i=0, g=-15, base=0, p=0., f='1867'): s = SCALE[i % 10] + base; return [H(f, .04 if f == '1867' else .08, 1.6, t, g, S(2 ** (s / 12)), LP(4600), pan=p, room=.3, hall=.12, fade=[.006, .8])]
def kal(t, i=0, g=-13, base=0, p=0.): return box(t, i, g, base - 5, p, '2285')
def pearl(t, g=-15, k=.8, p=0.): return [H('2240', .03, .9, t, g, S(k), HP(200), LP(4600), pan=p, room=.35, fade=[.003, .4])]
def glint(t, g=-20, k=.6, p=0.): return [H('1333', 0, .6, t, g, S(k), HP(220), LP(5200), {'op': 'echo', 's': .11, 'n': 3, 'fb': .45}, pan=p, hall=.25, fade=[.004, .3])]
def shimmer(t0, d=1., g=-22, k=.45): return [L('2088', .2, d * k + .3, t0, g, S(k), HP(220), LP(5600), fade=[d * .3, d * .4], hall=.3)]
def sing(t0, d, g=-18, a=.5, b=1.): return [L('1109', 13, d * max(a, b) + .3, t0, g, S([[0, a], [d, b]]), LP(1900), ENV((0, -30), (d * .7, 0), (d, -22)), hall=.2, fade=[.06, .1])]
def snap(t, g=-9, k=.8, p=0.): return [H('1787', .3, .7, t, g, S(k), LP(3200), pan=p, room=.15, fade=[.004, .3]), H('1788', .14, .4, t, g - 2, S(k * 1.1), LP(3600), pan=p, fade=[.002, .2])]  # an umbrella opens
def ribbon(t, g=-10, k=.8, p=0.): return [H('2950', .15, .35, t, g - 2, S(k * .7), LP(3800), pan=p, room=.25), H('0573', 9.3, .6, t - .03, g, S(k * 1.3), LP(3600), pan=p, fade=[.02, .25])]
# ---- soft and round
def boing(t, g=-13, k=.8, p=0., f='2280'): return [H(f, .08, .9, t, g, S(k), LP(2800), pan=p, room=.15, fade=[.004, .4])]
def pop(t, g=-11, k=.8, p=0.): return [H('0648', .2, .3, t, g, S(k), LP(3200), pan=p, room=.2, fade=[.001, .1]), H('0551', .7, .4, t, g - 6, S(k * .6), LP(2600), pan=p, fade=[.002, .2])]
def gum(t, g=-10, k=.75, p=0.): return [H('0495', [2.0, 3.28, 7.18][int(t * 10) % 3], .5, t, g, S(k), LP(2400), pan=p, fade=[.004, .25])]
def balls(t0, d=1., g=-17, n=24, k=.9): return [L('0582', 18.1, 2, t0, g, GR(d, n, .09, (.6 * k, 1.15 * k), [[0, 1], [d, .15]]), LP(3000), room=.2, fade=[.01, d * .3])]
def crank(t0, d=.8, g=-16, k=1.): return [L('1674', 4.4, d * k, t0, g, S(k), LP(3000), ENV((0, -10), (d * .8, 0), (d, -3)), fade=[.03, .04])]
def blow(t0, d, g=-14): return [L('1130', .4, d * .9 + .2, t0, g, S([[0, .6], [d, 1.1]]), LP(2200), ENV((0, -16), (d * .9, 0), (d, -4)), fade=[.06, .03])]
def tada(t, g=-13): return [H('3263', 2.3, .75, t, g, S(.75), LP(2600), W(1.3), room=.25, hall=.15, fade=[.012, .35]), H('3263', 2.3, .75, t, g - 5, S(1.122 * .5), LP(1800), room=.2, hall=.15, fade=[.012, .35])]
def crowd(t0, d=1.8, g=-18): return [L('0019', 4, d + .2, t0, g, TAME(.5), S(.95), LP(3600), ENV((0, -30), (d * .3, 0), (d, -36)), W(1.8), fade=[.1, d * .4])]
def firework(t, g=-8, k=.6, p=0.): return [H('1808', 0, .3, t, g, S(k), DI(5), LP(3000), pan=p, room=.3, hall=.12, fade=[.002, .2]), L('1278', 26, 1.2, t + .05, g - 13, TAME(), S(.8), LP(5200), ENV((0, 0), (.3, -8), (1.1, -40)), pan=p, fade=[.02, .4])]
def spin(t0, d, g=-12, n=2, k=1.):  # something long turns round you: passes n times per second round the ears
    o = []; m = max(1, int(d * n))
    for i in range(m): o += [H('0572', 7.42, .75, t0 + (i + .5) / n, g - 3 * abs(i - m / 2) / m, S(k * (.85 + .1 * (i % 3))), LP(2800), pan=.7 if i % 2 else -.7, fade=[.06, .3])]
    return o
def wavering(t0, every, n, speed_s=2., g=-11, make=None):  # n rings race outwards, each one after the other
    o = []
    for i in range(n): o += make(t0 + i * every, g - 1.2 * i)
    return o
def coins(t0, d=.5, g=-16, n=10, sp=(.9, 1.3)): return [L('0193', 14.7, 2.2, t0, g, GR(d, n, .1, sp, [[0, .6], [d, 1]]), LP(5600), room=.2, fade=[.004, .15])]
def coin(t, g=-13, k=1., p=0.): return [H('0339', .06, .5, t, g, S(k), LP(5200), pan=p, room=.2, fade=[.002, .25])]

def flat(x):  # [L(...), H(...)] and L(...) + H(...) become one plain list of layers
    return [x] if isinstance(x, dict) else [d for y in x for d in flat(y)]
