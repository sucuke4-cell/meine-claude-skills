"""phone1 sound: earshot effects, real orchestra (VSCO 2 CE, CC0), voices on top. Rain only as a quiet bed while it is on screen (whole preview is rain)."""
import json, sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from foley import SR; from mixdown import finish_mix; from orchestra import S, score_to_mono
TL = json.load(open('timeline.json')); VO = TL['vo']; D = TL['duration']; n = int((D + .05) * SR); vs = lambda k: VO[k]['start']; ve = lambda k: vs(k) + VO[k]['dur']; sc = lambda i: TL['scenes'][i - 1]['start']; E = ve('only'); HK = vs('gotyou') - .22
def load(f, rate=1.):
    x, sr = sf.read(f'sfx/{f}.wav'); x = x.mean(1) if x.ndim > 1 else x; x = np.interp(np.arange(0, len(x), sr / SR * rate), np.arange(len(x)), x); return x / (np.abs(x).max() + 1e-9)
bp = lambda x, a, b, o=2: sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x); mix = np.zeros(n)
def add(x, t, g=1., fi=0, fo=.02):
    x = x.copy(); a, b = int(fi * SR), int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    i = int(t * SR); j = min(n, i + len(x)); k = max(0, -i); i = max(i, 0)
    if j > i: mix[i:j] += x[k:k + j - i] * g
def loop(x, d): x = x[int(.3 * SR):-int(.3 * SR)]; f = int(.25 * SR); out = np.zeros(int(d * SR) + len(x)); p = 0; w = np.ones(len(x)); w[:f] = np.sin(np.linspace(0, np.pi / 2, f)); w[-f:] = np.cos(np.linspace(0, np.pi / 2, f))
# simple crossfade loop
def loop(x, d):
    f = int(.4 * SR); x = x[int(.2 * SR):-int(.2 * SR)]; w = np.ones(len(x)); w[:f] = np.sin(np.linspace(0, np.pi / 2, f)); w[-f:] = np.cos(np.linspace(0, np.pi / 2, f)); out = np.zeros(int(d * SR) + 2 * len(x)); p = 0
    while p < d * SR + f: out[p:p + len(x)] += x * w; p += len(x) - f
    return out[f:f + int(d * SR)]
def env(pts): t = np.arange(n) / SR; return np.interp(t, *zip(*pts))
# rain: outside full, inside the booth muffled
rain = loop(load('rain'), D + .1)[:n]; rain /= np.sqrt(np.mean(rain ** 2)); ins = (vs('call') - .55, ve('finn') + .15); inside = env([(0, 0), (ins[0] - .02, 0), (ins[0], 1), (ins[1], 1), (ins[1] + .02, 0), (D, 0)]); mu = sosfilt(butter(2, 900, 'low', fs=SR, output='sos'), rain); mix += (rain * (1 - inside) * .020 + mu * inside * .026) * env([(0, .6), (.3, 1), (E + 1.2, 1), (E + 2, .5), (D, .5)])
# old telephone: two bells struck 21 times a second (real bell recording)
b0 = load('bell'); i0 = np.argmax(np.abs(b0) > .3); hit = b0[max(0, i0 - 60): i0 + int(.55 * SR)] * np.exp(-np.arange(min(len(b0) - max(0, i0 - 60), int(.55 * SR) + 60)) / SR * 7)[:len(b0[max(0, i0 - 60): i0 + int(.55 * SR)])]
def bellhit(r): return np.interp(np.arange(0, len(hit), r), np.arange(len(hit)), hit)
A, B = bellhit(.92), bellhit(1.10)
def ring(t, g, d=.85):
    for i in range(int(d * 21)): add(A if i % 2 else B, t + i / 21, g * (.85 + .15 * np.sin(i * 2.3)))
ring(.15, .10); ring(2.15, .20); ring(sc(3) + .05, .13)
add(load('latch'), vs('call') - .52, .30)
# clock: the hands rush ten minutes
for i in range(9): add(load('latch', 1.6), vs('ten') + .1 + i * .11, .06 + .01 * i)
# scene 2: Finn's running steps in water, the hook, the stop
FV, stride = 1.75, 3.1 * .182 * 1.35
k0 = [t for t in np.arange(sc(2), HK, 1 / 240)]; d = lambda t: (t - HK) * FV + .30; last = None
for t in k0:
    c = np.floor(d(t) / (stride / 2))
    if last is not None and c != last: add(load('splash', 1.15 + .08 * (c % 3)), t - .01, .20 + .04 * (c % 2))
    last = c
add(load('whoosh', 1.3), HK - .28, .16); add(load('cloth'), HK - .02, .55); add(load('latch', .8), HK, .20); add(load('splash', .9), HK + .16, .26)
for i in range(2): add(load('splash', 1.0 + .1 * i), sc(3) + .55 + i * .55, .12)
add(load('hangup'), ve('call') + .04, .34); add(load('paper'), ve('finn') + .3, .10)
# scene 4: river close, jump, hook, slide
riv = loop(load('river'), D + .1)[:n]; riv /= np.sqrt(np.mean(riv ** 2)); mix += riv * env([(0, 0), (ve('finn') + .1, 0), (ve('finn') + .3, .010), (sc(4), .024), (E, .026), (E + 1.3, .040), (D - .6, .036), (D, .015)])
JT = E + .12; add(load('splash', 1.1), JT + .10, .16); add(load('splash', 1.2), JT + .38, .18); add(load('jump'), JT + .42, .35); add(load('clank'), JT + .55, .60); add(load('creak'), JT + .62, .25)
g = load('grind')[int(1.2 * SR):int(5.2 * SR)]; L = int((D - JT - .62) * SR); rate = np.linspace(.62, 1.12, L); pos = np.cumsum(rate) % (len(g) - 1); z = bp(np.interp(pos, np.arange(len(g)), g), 900, 5200); z /= np.abs(z).max(); add(z * np.interp(np.arange(L) / L, [0, .1, .6, 1], [0, .5, .8, 1]), JT + .62, .13, .1, .08)
wh = load('whoosh', .8)
for i, t in enumerate([E + 1.22, E + 2.7, E + 4.2]): add(wh, t - .12, .26 + .04 * i)
add(load('boom'), E + 1.20, .38); add(load('boom', 1.1), D - .42, .5)
# ---------- score: D minor. harp + celesta feel for the wonder, warm for the two, pulse for the call, full run on the cable
S.seed(11); ev = []; N = lambda t, i, p, d, v, pan=0., at=.01: ev.append(dict(t=t, inst=i, pitch=p, dur=d, vel=v, pan=pan, attack=at))
for p in ('D2', 'A2'): N(.2, 'cellos', p, 6.6, .13, -.2, 1.5)
for p in ('F4', 'A4'): N(1.2, 'violins', p, 5.6, .06, .2, 2.0)
for t, p in [(1.75, 'D5'), (2.25, 'A4'), (2.75, 'F5'), (3.45, 'E5'), (3.95, 'A4'), (4.45, 'C5'), (5.15, 'Bb4'), (5.55, 'D5'), (5.95, 'F5'), (6.35, 'A5')]: N(t, 'harp', p, 1.8, .20, .15)
for i, t in enumerate(np.arange(sc(2), HK - .05, .24)): N(t, 'violins_pizz', ['D4', 'F#4', 'A4', 'D5'][i % 4], .3, .26, .2); i % 2 == 0 and N(t, 'cellos_pizz', ['D3', 'A2'][i // 2 % 2], .4, .26, -.2)
for p in ('D3', 'F#3', 'A3'): N(vs('gotyou') + .3, 'violas', p, 3.0, .12, 0, .6)
for t, p in [(.45, 'A4'), (.95, 'F#5'), (1.45, 'E5'), (1.95, 'D5')]: N(vs('gotyou') + t, 'harp', p, 1.6, .20, .1)
N(sc(3) + .1, 'cellos', 'D2', 7.6, .16, -.2, 1.); N(vs('call') + .1, 'contrabass', 'Eb2', 3.4, .13, 0, 1.6); N(vs('call') - .1, 'violins_trem', 'A5', 3.7, .07, .3, 2.0); N(vs('call') + 1.6, 'violins_trem', 'Bb5', 2.0, .07, -.3, 1.0)
t = vs('call'); st = .80
while t < ve('call') - .1: N(t, 'timpani', 'D2', .5, .22); N(t + .20, 'timpani', 'D2', .5, .14); t += st; st *= .88
for p in ('D2', 'A2'): N(ve('finn') + .1, 'cellos', p, 3.2, .16, -.1, .3)
N(ve('finn') + .15, 'horn', 'D3', 2.2, .10, .2, .5); N(ve('finn') + .2, 'violin', 'F5', 1.0, .14, .1, .2); N(ve('finn') + 1.1, 'violin', 'E5', 2.2, .14, .1, .2)
for p in ('Bb2', 'F3'): N(vs('only'), 'violas', p, 1.7, .13, 0, .8)
N(vs('only') + .9, 'snare', 'C4', 1.0, .0) if False else None
b = .21; bars = [('D3', 'D4', 'F4'), ('Bb2', 'D4', 'F4'), ('F3', 'C4', 'F4'), ('C3', 'E4', 'G4')]; t0 = JT + .55; k = 0
while t0 + k * b < D - .5:
    t = t0 + k * b; r, m, h = bars[(k // 6) % 4]; ac = k % 6 == 0; N(t, 'cellos_spic', r, .25, .44 if ac else .30, -.25); N(t, 'violins_spic', [h, m][k % 2], .22, .34 if ac else .22, .25)
    if ac: N(t, 'timpani', {'D3': 'D2', 'Bb2': 'Bb2', 'F3': 'F2', 'C3': 'C3'}[r], .7, .40)
    k += 1
for dt, p, d in [(0, 'D4', .60), (.63, 'F4', .60), (1.26, 'A4', 1.2), (2.52, 'G4', .60), (3.15, 'F4', .5), (3.65, 'A4', .8)]:
    if t0 + dt < D - .5: N(t0 + dt, 'horn', p, d, .36, -.1, .03); N(t0 + dt, 'trombone', p[:-1] + '3', d, .26, .1, .03)
mus = score_to_mono(S.room(S.render(ev, dur=D + 1), size=.6, mix=.22), SR)[:n]; mus = np.pad(mus, (0, n - len(mus))); mus /= np.abs(mus).max(); mus *= env([(0, 1.5), (sc(3) - .1, 1.5), (sc(3), 1.6), (sc(4) - .2, 1.6), (E, 1.4), (JT + .5, 1.), (D - .48, 1.), (D - .38, 0), (D, 0)]); mix += mus * .34
open('music_credits.txt', 'w').write('\n'.join(map(str, S.credits(sorted({x['inst'] for x in ev})))))
voice = np.zeros(n)
for k, v in VO.items(): x, sr = sf.read(v['file']); x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x); i = int(v['start'] * SR); j = min(n, i + len(x)); voice[i:j] += x[:j - i]
finish_mix(mix, voice, 'audio/mix.wav', SR, bed_db=-11.0, last_word_end=D - .1, fade=.05)
