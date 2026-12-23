"""fog1 sound: earshot effects, real orchestra (VSCO 2 CE, CC0), voices on top. Each sound bed only while its source is on screen. (now: the short preview)"""
import json, sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from foley import SR; from mixdown import finish_mix; from orchestra import S, score_to_mono
TL = json.load(open('timeline.json')); VO = TL['vo']; D = TL['duration']; n = int((D + .05) * SR); vs = lambda k: VO[k]['start']; ve = lambda k: vs(k) + VO[k]['dur']; sc = lambda n: next(x['start'] for x in TL['scenes'] if x['id'] == n)
CN, TK, LD, SRT, NM = [sc(x) for x in ('cans', 'take', 'ladder', 'street', 'name')]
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
bed('fogair', 0, CN, .030, .1, .3, 700); bed('crickets', 0, vs('morning') + .2, .008, .1, .9); add(load('roll', .8), .1, .30, .3, 1.); M0 = vs('morning') - .25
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
bed('birds', LD, SRT, .010, .2, .3); hs = 3.1 * .226 / 2
def walk(t0, t1, dist, f, g, r=1.):
    last = None
    for t in np.arange(t0, t1, 1 / 240):
        c = np.floor(dist(t) / hs)
        if last is not None and c != last: add(load(f, r + .06 * (c % 3))[:int(.45 * SR)], t - .01, g * (.9 + .2 * (c % 2)), 0, .1)
        last = c
walk(LD, LD + 2.1, lambda t: (t - LD) * .95, 'grass', .30); add(load('creak', .9), LD + 2.3, .18)
# ---------- 5 forgotten street
bed('fogair', SRT, NM, .018, .4, .3, 900); walk(SRT, vs('forgot') - .22, lambda t: (t - SRT) * .95, 'step', .26, .95); walk(ve('forgot') + .25, NM, lambda t: (t - SRT) * .95, 'step', .16, .95)
# ---------- 6 the pale boy
bed('fogair', NM, D, .014, .4, .5, 700); add(load('tin', .9), NM + .3, .20)
# ---------- score: A minor. music-box harp = the two children, low strings = the fog
S.seed(7); ev = []; N = lambda t, i, p, d, v, pan=0., at=.01: ev.append(dict(t=t, inst=i, pitch=p, dur=d, vel=v, pan=pan, attack=at))
def pad(t, d, ps, v=.12, inst='violas', at=.8): [N(t, inst, p, d, v, 0, at) for p in ps]
def harp(t0, notes, step=.5, v=.20): [N(t0 + i * step, 'harp', p, 1.7, v, .15) for i, p in enumerate(notes) if p]
pad(.1, 7.0, ('A2', 'E3'), .15, 'cellos', .7); pad(.6, 2.8, ('C5', 'E5'), .07, 'violins', 1.2); harp(.35, ['A4', 'E5', 'C5', 'B4', 'E5'], .52, .20); pad(M0 + .2, 3.4, ('Bb4', 'E5'), .08, 'violins_trem', 1.6); N(M0 + 1.75, 'timpani', 'A2', 1.8, .5); N(M0 + 1.7, 'horn', 'A2', 2., .18, .1, .3)
THEME = ['E5', 'C5', 'G4', 'A4', 'C5', None, 'D5', 'B4', 'G4', 'C5']; harp(CN + .2, THEME, .62, .24); pad(CN + .1, 3.4, ('C3', 'G3', 'E4'), .12); pad(CN + 3.4, 3.8, ('F3', 'A3', 'C4'), .12); N(vs('both') - .1, 'violin', 'E5', 1.7, .13, .1, .4)
pad(OFF + .1, 4.4, ('A2', 'Bb2'), .15, 'cellos', 1.2); pad(TK + .2, 3.0, ('E5', 'F5'), .07, 'violins_trem', 1.8); N(TK + 3.0, 'contrabass', 'A2', 2.6, .18, 0, .4)
for u in (0, .95): N(TK + 3.88 + u, 'timpani', 'A2', .7, .42)
harp(LD + .1, ['E5', 'C5', 'G4', None], .62, .20); pad(LD, 3.5, ('A2', 'E3'), .10, 'violas', .8); N(LD + 2.2, 'violin', 'B4', 1.4, .13, .1, .3)
pad(SRT, 8.2, ('A2', 'E3', 'C4'), .13, 'violas', 1.); pad(SRT + 2.2, 3.0, ('E5', 'A5'), .09, 'violins', 1.2); pad(vs('forgot') - .2, NM - vs('forgot'), ('F4', 'C5', 'A5'), .11, 'violins', .8); harp(SRT + .3, ['A4', 'C5', 'E5', 'A5', None, 'E5', 'C5'], .60, .20); N(vs('forgot') - .2, 'horn', 'C4', 2.2, .15, -.1, .4)
pad(NM, 2.2, ('F3', 'A3', 'C4'), .11, 'violas', .6); N(vs('who') - .1, 'violin', 'E5', 1.6, .13, .1, .4); pad(ve('who'), 1.6, ('A2',), .12, 'cellos', .5); pad(vs('say') - .3, D - vs('say') - .1, ('A2', 'E3', 'C4'), .14, 'violas', .8); harp(ve('say') + .1, ['E5', 'C5', 'G4', 'A4'], .45, .26); pad(ve('say') - .4, 2.0, ('E5', 'B5'), .09, 'violins', .9)
mus = score_to_mono(S.room(S.render(ev, dur=D + 1), size=.7, mix=.28), SR)[:n]; mus = np.pad(mus, (0, n - len(mus))); mus /= np.abs(mus).max(); t = np.arange(n) / SR; mus *= np.interp(t, [0, D - .7, D - .02, D], [1.3, 1.3, 0, 0]); mix += mus * .34
open('music_credits.txt', 'w').write('\n'.join(map(str, S.credits(sorted({x['inst'] for x in ev})))))
voice = np.zeros(n)
for k, v in VO.items(): x, sr = sf.read(v['file']); x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x); i = int(v['start'] * SR); j = min(n, i + len(x)); voice[i:j] += x[:j - i]
finish_mix(mix, voice, 'audio/mix.wav', SR, bed_db=-11.0, last_word_end=D - .1, fade=.05)
