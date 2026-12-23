"""fog1 sound: earshot effects, real orchestra (VSCO 2 CE, CC0), voices on top. Each sound bed only while its source is on screen. (whole film)"""
import json, sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from foley import SR; from mixdown import finish_mix; from orchestra import S, score_to_mono
TL = json.load(open('timeline.json')); VO = TL['vo']; D = TL['duration']; n = int((D + .05) * SR); vs = lambda k: VO[k]['start']; ve = lambda k: vs(k) + VO[k]['dur']; sc = lambda n: next(x['start'] for x in TL['scenes'] if x['id'] == n)
CN, TK, LD, SRT, NM, PO, BD, VC, DW, WR, BK, MO, EN = [sc(x) for x in ('cans', 'take', 'ladder', 'street', 'name', 'post', 'beds', 'voice', 'dawn', 'wrong', 'book', 'mom', 'end')]
def load(f, rate=1.):
    x, sr = sf.read(f'sfx/{f}.wav'); x = x.mean(1) if x.ndim > 1 else x; x = np.interp(np.arange(0, len(x), sr / SR * rate), np.arange(len(x)), x); return x / (np.abs(x).max() + 1e-9)
mix = np.zeros(n); flt = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x)
def add(x, t, g=1., fi=0, fo=.02):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    i = int(t * SR); k = max(0, -i); i = max(i, 0); j = min(n, i + len(x) - k)
    if j > i: mix[i:j] += x[k:k + j - i] * g
def loop(x, d):
    f = int(.4 * SR); x = x[int(.2 * SR):-int(.2 * SR)]; w = np.ones(len(x)); w[:f] = np.sin(np.linspace(0, np.pi / 2, f)); w[-f:] = np.cos(np.linspace(0, np.pi / 2, f)); out = np.zeros(int(d * SR) + 2 * len(x)); p = 0
    while p < d * SR + f: out[p:p + len(x)] += x * w; p += len(x) - f
    return out[f:f + int(d * SR)]
def bed(f, t0, t1, g, fi=.3, fo=.3, low=None):
    x = loop(load(f), t1 - t0); x = flt(x, low, 'low') if low else x; add(x / np.sqrt(np.mean(x ** 2)), t0, g, fi, fo)
# ---------- 1 the wall of fog: low air, crickets that stop, lamps that go out
bed('fogair', 0, PO, .030, .1, .3, 700); bed('crickets', 0, vs('morning') + .2, .008, .1, .9); add(load('roll', .8), .1, .30, .3, 1.); M0 = vs('morning') - .25
add(load('roll', .65), M0 + .2, .5, .3, 1.)
for i in range(4): add(load('click', .8 + .05 * i), M0 + .95 + i * .2, .30)
add(load('boom', .7), M0 + 1.75, .45)
# ---------- 2 tin cans: small knocks and the string
bed('crickets', CN, ve('both') + .6, .006, .3, .3); add(load('cloth', 1.2), CN + .08, .3); add(load('tin'), CN + .35, .35); add(load('twang', 1.4), CN + .5, .12); add(load('tin', 1.2), ve('gn2') + .1, .14); add(load('cloth'), ve('bear') + .2, .25)
OFF = CN + 8.0; add(load('click'), OFF, .5)
# ---------- 3 the fog takes the tree house; two pulls
bed('fogair', OFF - .3, TK + 3.1, .034, .5, .1, 800); add(load('roll', .7), TK + .1, .45, .5, 1.); add(load('creak', .8), TK + 1.0, .35); add(load('creak', .65), TK + 2.1, .4)
for u in (0, .95): add(load('twang', .75), TK + 3.86 + u, .55); add(load('tin', .9), TK + 3.92 + u, .30); add(load('cloth', 1.1), TK + 3.9 + u, .14)
# ---------- 4 morning
bed('birds', LD, VC, .010, .2, .3); hs = 3.1 * .226 / 2
def walk(t0, t1, dist, f, g, r=1.):
    last = None
    for t in np.arange(t0, t1, 1 / 240):
        c = np.floor(dist(t) / hs)
        if last is not None and c != last: add(load(f, r + .06 * (c % 3))[:int(.45 * SR)], t - .01, g * (.9 + .2 * (c % 2)), 0, .1)
        last = c
walk(LD, LD + 2.1, lambda t: (t - LD) * .95, 'grass', .30); add(load('creak', .9), LD + 2.3, .18)
# ---------- 5 forgotten street
bed('fogair', SRT, NM, .018, .4, .3, 900); walk(SRT, vs('forgot') - .22, lambda t: (t - SRT) * .95, 'step', .26, .95); walk(ve('forgot') + .25, NM, lambda t: (t - SRT) * .95, 'step', .16, .95)
# ---------- 1b postman: birds, steps on stone, paper, the name fades
bed('birds', PO, CN, .011, .3, .3); hs2 = 3.1 * .285 / 2
def walk2(t0, t1, d0, v, f, g, r=1., h=hs2):
    for i in range(int((d0 + (t1 - t0) * v) / h) + 1):
        t = t0 + (i * h - d0) / v
        if t0 <= t < t1: add(load(f, r + .05 * (i % 3))[:int(.4 * SR)], t - .01, g * (.9 + .2 * (i % 2)), 0, .1)
walk2(PO, PO + 2.09, 0, 1.35, 'step', .30, .85); AW = ve('noname') - 1.35; walk2(AW, CN, 0, 1.35, 'step', .20, .85); add(load('paper', 1.1), PO + 1.9, .30); add(load('sparkle', .8), PO + 2.3, .16); add(load('paper'), AW - .35, .22)
# ---------- 4 beds
bed('birds', BD, LD, .006, .3, .2, 3500); add(load('cloth'), BD + .1, .22); add(load('cloth', .9), vs('why') - .5, .14); add(load('creak', 1.3), BD + .9, .08)
# ---------- 5a the voice in the can, the string tears it away, she runs
bed('fogair', VC, SRT, .012, .3, .3, 600); JK = ve('whoa') + .42; GR = JK + 1.25
for u in (.75, 1.15): add(load('twang', 1.1), VC + u, .22)
add(load('tin'), VC + 1.5, .22); add(load('twang', .7), JK - .02, .60); add(load('tin', .85), JK + .10, .42); add(load('burst', 1.2), JK, .35); add(load('tin', .7), JK + .34, .30); add(load('cloth'), JK + .62, .35); add(load('burst', .8), GR + .9, .45, .3, .4)
def runs(t0, t1, U, f, g, v=3.1, r=1.05): walk2(t0, t1, 0, v, f, g, r, 3.1 * U * 1.35 / 2)
runs(GR, SRT, .226, 'grass', .40)
# ---------- 6 the pale boy
bed('fogair', NM, DW, .014, .4, .5, 700); add(load('tin', .9), NM + .3, .20)
# ---------- 7 the sun is coming
bed('fogair', DW, WR, .032, .2, .3, 800); add(load('roll', .6), DW + .1, .5, .3, 1.); add(load('boom', .6), DW + 1.7, .45); add(load('burst', .6), DW + 1.75, .35)
for i in range(3): add(load('click', .8), DW + .55 + i * .2, .25)
# ---------- 8 wrong names: every time a lamp goes out
bed('fogair', WR, vs('teddy2') + .28, .014, .3, .1, 600)
for i, k in enumerate(('ben', 'max', 'leo')): add(load('click', .9 - .1 * i), ve(k) + .12, .55); add(load('boom', .9 - .12 * i), ve(k) + .13, .20 + .08 * i)
add(load('sparkle', .9), vs('teddy') - 1.2, .16); LON = vs('teddy2') + .28; add(load('shimmer'), LON - .05, .55, .02, .8); add(load('burst', .9), LON - .02, .55); add(load('click', 1.2), LON, .35); add(load('cloth'), LON + .9, .35)
# ---------- 9 run, the names, the houses
bed('fogair', BK, vs('finch'), .026, .2, .6, 800); runs(BK, BK + 1.75, .226, 'step', .34, 3.3); runs(BK + .06, BK + 1.75, .168, 'step', .22, 3.3, 1.25); add(load('paper'), BK + 2.0, .30); add(load('paper', 1.1), vs('wrote') + 1.3, .18)
def house(t, r=1., g=1.): add(load('burst', r), t - .05, .60 * g); add(load('boom', r), t + .16, .62 * g); add(load('creak', r * .7), t + .05, .20 * g); add(load('shimmer', 1.1 * r), t + .1, .22 * g, 0, .5)
house(ve('abel') - .15, .95); house(ve('rossi') - .15, 1.05); R3 = ve('finch') + .02
for i, d in enumerate((.12, .48, .86)): house(R3 + d, 1 + .08 * i, .85)
bed('birds', R3 + 1.0, EN, .013, .8, .3)
# ---------- 10 mom
t0 = ve('mteddy') + .22; runs(t0, t0 + .75, .19, 'step', .30, 3.0); add(load('cloth'), t0 + .74, .45)
# ---------- 11 the fog stops
bed('fogair', EN, vs('gn3') - .95, .028, .2, .2, 700); add(load('roll', .7), EN, .40, .2, 1.); add(load('sparkle'), EN + 1.7, .20); add(load('cloth'), vs('gn3') - .8, .16); bed('crickets', vs('ask') - .85, D, .009, .3, .6); bed('fogair', vs('ask') + .55, D, .010, .3, .5, 600)
# ---------- score: A minor. music-box harp = the two children, low strings = the fog
S.seed(7); ev = []; N = lambda t, i, p, d, v, pan=0., at=.01: ev.append(dict(t=t, inst=i, pitch=p, dur=d, vel=v, pan=pan, attack=at))
def pad(t, d, ps, v=.12, inst='violas', at=.8): [N(t, inst, p, d, v, 0, at) for p in ps]
def harp(t0, notes, step=.5, v=.20): [N(t0 + i * step, 'harp', p, 1.7, v, .15) for i, p in enumerate(notes) if p]
pad(.1, 6.9, ('A2', 'E3'), .15, 'cellos', .7); pad(.6, 2.8, ('C5', 'E5'), .07, 'violins', 1.2); harp(.35, ['A4', 'E5', 'C5', 'B4', 'E5'], .52, .20); pad(M0 + .2, 3.4, ('Bb4', 'E5'), .08, 'violins_trem', 1.6); N(M0 + 1.75, 'timpani', 'A2', 1.8, .5); N(M0 + 1.7, 'horn', 'A2', 2., .18, .1, .3)
THEME = ['E5', 'C5', 'G4', 'A4', 'C5', None, 'D5', 'B4', 'G4', 'C5']; harp(CN + .2, THEME, .62, .24); pad(CN + .1, 3.4, ('C3', 'G3', 'E4'), .12); pad(CN + 3.4, 3.8, ('F3', 'A3', 'C4'), .12); N(vs('both') - .1, 'violin', 'E5', 1.7, .13, .1, .4)
pad(OFF + .1, 4.4, ('A2', 'Bb2'), .15, 'cellos', 1.2); pad(TK + .2, 3.0, ('E5', 'F5'), .07, 'violins_trem', 1.8); N(TK + 3.0, 'contrabass', 'A2', 2.6, .18, 0, .4)
for u in (0, .95): N(TK + 3.88 + u, 'timpani', 'A2', .7, .42)
harp(LD + .1, ['E5', 'C5', 'G4', None], .62, .20); pad(LD, 3.5, ('A2', 'E3'), .10, 'violas', .8); N(LD + 2.2, 'violin', 'B4', 1.4, .13, .1, .3)
pad(SRT, 8.2, ('A2', 'E3', 'C4'), .13, 'violas', 1.); pad(SRT + 2.2, 3.0, ('E5', 'A5'), .09, 'violins', 1.2); pad(vs('forgot') - .2, NM - vs('forgot'), ('F4', 'C5', 'A5'), .11, 'violins', .8); harp(SRT + .3, ['A4', 'C5', 'E5', 'A5', None, 'E5', 'C5'], .60, .20); N(vs('forgot') - .2, 'horn', 'C4', 2.2, .15, -.1, .4)
pad(NM, 2.2, ('F3', 'A3', 'C4'), .11, 'violas', .6); N(vs('who') - .1, 'violin', 'E5', 1.6, .13, .1, .4); pad(ve('who'), 1.6, ('A2',), .12, 'cellos', .5); pad(vs('say') - .3, DW - vs('say') + .2, ('A2', 'E3', 'C4'), .14, 'violas', .8); harp(ve('say') + .1, ['E5', 'C5', 'G4', 'A4'], .45, .26); pad(ve('say') - .4, 2.0, ('E5', 'B5'), .09, 'violins', .9)
# postman: almost nothing, one lonely violin when the name goes
pad(PO, 3.0, ('A3', 'E4'), .08, 'violas', .8); harp(PO + .3, ['A4', None, 'C5', None], .55, .16); N(PO + 2.3, 'violin', 'E5', 1.5, .12, .1, .5); N(PO + 3.0, 'violin', 'Eb5', 1.4, .10, .1, .5); pad(vs('noname') - .1, 2.6, ('A2', 'E3'), .13, 'cellos', .5); N(vs('noname'), 'timpani', 'A2', 1.2, .22)
# beds: warm, with one wrong note
harp(BD + .2, ['C5', 'E5', 'G5', 'E5'], .5, .18); pad(BD, 3.4, ('C3', 'G3', 'E4'), .10); pad(vs('always') - .1, 2.6, ('A2', 'Eb3'), .11, 'cellos', .5)
# voice in the can
pad(VC, 2.6, ('A2',), .13, 'cellos', .8); pad(vs('far') - .1, 2.4, ('E5', 'F5'), .07, 'violins_trem', .7); harp(ve('far') + .05, ['E5', 'C5'], .32, .15)
for i in range(int((SRT - JK) / .23)): N(JK + i * .23, 'cellos', ['A2', 'A2', 'C3', 'A2', 'D3', 'A2', 'E3', 'D3'][i % 8], .22, .26 + .010 * i, 0, .01)
N(JK, 'timpani', 'A2', 1., .55); N(GR, 'timpani', 'A2', 1., .5); pad(GR, SRT - GR, ('E4', 'A4'), .14, 'violins', .4)
# the sun
pad(DW, 4.4, ('A2', 'Bb2'), .17, 'cellos', .5); pad(DW + .3, 4.2, ('Bb4', 'E5'), .11, 'violins_trem', 1.5); N(DW + 1.7, 'timpani', 'A2', 1.8, .55); N(DW + 1.6, 'horn', 'Bb2', 2.4, .18, .1, .3)
# wrong names: a clock in the low strings, each name a step down
for i in range(int((vs('old') - .6 - WR) / .45)): N(WR + i * .45, 'contrabass', 'A2', .3, .22, 0, .01)
for k, p in (('ben', ('C4', 'E4')), ('max', ('B3', 'D4')), ('leo', ('A3', 'C4'))): pad(ve(k) + .05, 1.2, p, .13, 'violas', .1); N(ve(k) + .12, 'timpani', 'A2', .9, .34)
pad(vs('old') - .4, 3.4, ('F3', 'A3', 'C4'), .09, 'violas', .8); N(vs('old'), 'violin', 'C5', 1.6, .12, .1, .5); harp(ve('orbear') + .35, ['E5', None, 'C5', None, 'G4', None, 'A4'], .24, .22)   # the theme of the two cans comes back, very slow
# he has his name again
N(LON, 'timpani', 'C3', 1.6, .55); pad(LON, 3.9, ('C3', 'G3', 'E4'), .20, 'violas', .12); pad(LON, 3.9, ('G4', 'C5', 'E5'), .17, 'violins', .15); harp(LON, ['E5', 'C5', 'G4', 'A4', 'C5', 'E5', 'G5', 'C6'], .30, .28); N(LON + .1, 'horn', 'C4', 3., .22, -.1, .2)
# run and the names: every house one step up
for i in range(int(1.7 / .23)): N(BK + i * .23, 'cellos', ['A2', 'A2', 'C3', 'A2', 'D3', 'A2', 'E3'][i % 7], .22, .30, 0, .01)
pad(BK + 1.8, vs('abel') - BK - 1.6, ('F3', 'A3', 'C4'), .12, 'violas', .5); harp(BK + 2.1, ['C5', 'E5', 'D5', 'B4', 'G4', 'C5'], .45, .20)
for k, lo, hi in (('abel', ('F2', 'C3', 'A3'), ('A4', 'C5')), ('rossi', ('G2', 'D3', 'B3'), ('B4', 'D5'))): t = ve(k) - .12; pad(t, 1.9, lo, .20, 'cellos', .06); pad(t, 1.9, hi, .17, 'violins', .08); N(t, 'timpani', lo[0].replace('2', '2'), 1.4, .6); N(t, 'horn', lo[2], 1.7, .22, .1, .08)
for d in (.12, .48, .86): N(R3 + d, 'timpani', 'C3', 1.4, .6)
L_ = MO - R3 + 1.0; pad(R3 + .1, L_, ('C2', 'G2', 'C3'), .22, 'cellos', .08); pad(R3 + .1, L_, ('E4', 'G4', 'C5'), .19, 'violins', .10); pad(R3 + .1, L_, ('G3', 'E4'), .17, 'violas', .1); N(R3 + .1, 'horn', 'C4', 1.4, .28, -.1, .08); N(R3 + 1.5, 'horn', 'G4', 2.0, .28, -.1, .1); harp(R3 + .5, ['C5', 'E5', 'G5', 'C6', 'G5', 'E5', 'C5', 'E5'], .26, .28)
pad(MO + .3, EN - MO, ('F3', 'A3', 'C4'), .14, 'violas', .5); N(vs('mteddy') + .2, 'violin', 'A5', 1.8, .15, .1, .4); N(vs('mteddy') + 1.4, 'violin', 'G5', 1.4, .15, .1, .3)
# last evening: the first theme, now it ends at home
pad(EN, 2.2, ('A2', 'E3'), .13, 'cellos', .5); harp(EN + 1.9, THEME, .56, .24); pad(EN + 2.0, 3.0, ('C3', 'G3', 'E4'), .12); pad(vs('gn4'), 2.6, ('F3', 'A3', 'C4'), .12); pad(vs('ask') - .8, D - vs('ask') + .7, ('C3', 'G3', 'E4'), .13, 'violas', .5); harp(vs('ask') + .7, ['E5', 'C5', 'G5', 'C6'], .5, .24)
mus = score_to_mono(S.room(S.render(ev, dur=D + 1), size=.7, mix=.28), SR)[:n]; mus = np.pad(mus, (0, n - len(mus))); mus /= np.abs(mus).max(); t = np.arange(n) / SR; mus *= np.interp(t, [0, D - .7, D - .02, D], [1.3, 1.3, 0, 0]); mix += mus * .34
open('music_credits.txt', 'w').write('\n'.join(map(str, S.credits(sorted({x['inst'] for x in ev})))))
voice = np.zeros(n)
for k, v in VO.items(): x, sr = sf.read(v['file']); x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x); x = flt(x, [420, 3600], 'band') * 1.5 + .10 * x if k == 'far' else x; i = int(v['start'] * SR); j = min(n, i + len(x)); voice[i:j] += x[:j - i]
finish_mix(mix, voice, 'audio/mix.wav', SR, bed_db=-11.0, last_word_end=D - .1, fade=.05)
