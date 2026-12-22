"""voice1 soundtrack. Copied lines (spk X) = the SAME recording, only the ROOM changes: muffled by the front door, or echoing from upstairs.
Beds only with a visible source; the clock ticks inside from 8:10 and STOPS at the twist. Orchestra = VSCO 2 CE (CC0). 13. sound = silence."""
import json, sys, os
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0, H + '/../../shared')
from orchestra import S, score_to_mono; from mixdown import ambience_check
SR = 48000; TL = json.load(open('timeline.json')); VO = TL['vo']; D = TL['duration'] + .4; n = int(D * SR); T = np.arange(n) / SR
vs = lambda k: VO[k]['start']; ve = lambda k: vs(k) + VO[k]['dur']; s = lambda i: TL['scenes'][i]['start']; e = lambda i: TL['scenes'][i]['end']
def flt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)
def load(name, pitch=1.):
    x, sr = sf.read(f'sfx/{name}.wav'); x = x.mean(1) if x.ndim > 1 else x; q = sr * pitch / SR; x = np.interp(np.arange(0, len(x) - 1, q), np.arange(len(x)), x); return x / (np.abs(x).max() + 1e-9)
mix = np.zeros(n); voice = np.zeros(n)
def put(b, x, t, g): i = int(t * SR); j = min(n, i + len(x)); (0 <= i < n) and b.__setitem__(slice(i, j), b[i:j] + x[:j - i] * g)
def add(name, t, g, p=1., cut=None, lp=None):
    x = load(name, p); x = x[:int(cut * SR)] * np.minimum(1, np.arange(min(len(x), int(cut * SR)))[::-1] / (.05 * SR)) if cut else x; x = flt(x, 'low', lp) if lp else x; put(mix, x, t, g)
def reg(a, b, f=.15): return np.clip((T - a) / f + .5, 0, 1) * np.clip((b - T) / f + .5, 0, 1)
rng = np.random.default_rng(4)
def ir(sec, bright, pre=.012): m = int(sec * SR); x = rng.normal(0, 1, m) * np.exp(-np.arange(m) / SR * 6.9 / sec); x = flt(x, 'low', bright); x[:int(pre * SR)] = 0; return x / np.sqrt((x ** 2).sum())
HALL, UP = ir(.45, 3800), ir(1.1, 2600, .03)
def room(x, i, w): return np.pad(x, (0, len(i) - 1)) + w * fftconvolve(x, i)
def door(x): return room(flt(flt(x, 'low', 3000), 'high', 160) * 1.2 + .26 * x, HALL, .30)              # from the other side of the front door
def upstairs(x): return room(flt(x, 'low', 5200), UP, .38)
def phone(x): return np.tanh(flt(flt(x, 'high', 380), 'low', 3300) * 3.0) / 2.2
# ---- voices
FX = {'open': door, 'open2': door, 'open3': door, 'back2': door, 'blue2': door, 'bridge': phone, 'come2': upstairs, 'blue3': upstairs, 'come3': upstairs, 'real': door}
for k, v in VO.items():
    x, sr = sf.read(v['file']); x = np.interp(np.arange(0, len(x) - 1, sr / SR), np.arange(len(x)), x); r0 = np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)); x = FX.get(k, (lambda q: q) if v['spk'] == 'N' else (lambda q: room(q, HALL, .14)))(x); x *= r0 / np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)); put(voice, x, v['start'], 1.)
# ---- foley: beats 0-1 exactly as film_voice1.py moves the handle
rat = lambda t: [add('handle', t + a, g, p) for a, g, p in ((.05, .34, .9), (.66, .20, 1.1), (1.02, .26, .95), (1.55, .16, 1.15))]
rat(0.); add('cloth', 1.7, .10); add('cloth', 2.05, .18); add('gasp', 2.36, .11); add('floor', 3.5, .10); rat(vs('open2') - .15); add('creak', vs('rule') + .9, .16, .8, lp=2600)
K2 = lambda t, g=.5, w='knock', p=1., lp=None: [add(w, t + a, g * q, p * r, lp=lp) for a, q, r in ((0, 1, 1), (.30, .9, .97))]
K2(s(2) + .75, .34, p=1.15); add('opening', vs('come') - .1, .16); add('cloth', ve('come') + .2, .18); add('cloth', ve('come') + .7, .14)
add('opening', s(3) + .15, .22); add('shut', ve('wait') + .35, .34); add('key', ve('wait') + .95, .22); add('chain', ve('wait') + 1.4, .18, cut=1.0); add('slam', ve('wait') + 1.35, .14, lp=1500)
K2(s(4) + .9, .55); add('floor', ve('open3') + .5, .16); add('floor', e(4) - .8, .13, .9)
K2(s(5) + .7, .50); add('floor', ve('back2') + .5, .14, 1.1); add('gasp', ve('back2') + .15, .09)
K2(s(6) + 2.0, .42); add('chain', ve('blue2') + 1.6, .24); add('key', ve('blue2') + 3.2, .16, cut=.35)
add('buzz', s(7) + .25, .26, cut=1.1); add('floor', ve('word') + 2.7, .24, .8)
K2(s(8) + .9, .50, 'knock2', .85, 2400); add('creak', s(8) + 1.7, .26, .85, lp=3000); add('cupboard', ve('come2') + 2.6, .22); add('cloth', ve('come2') + 1.7, .15); add('car', ve('come2') + 2.0, .13, lp=1400)
[add('wet', s(9) + .15 + i * .42, .30, .85 + .04 * (i % 2)) for i in range(4)]; add('key', ve('come3') + .45, .42, .92); add('opening', ve('come3') + 1.55, .22, .9)
# ---- beds
def bed(name, g): x = load(name); x = x / np.sqrt(np.mean(x ** 2)); return np.tile(x, n // len(x) + 1)[:n] * g
STOP = ve('bridge') + .75
rainG = .030 * reg(vs('rule') - .35, e(1)) + .030 * reg(s(3) + .3, ve('wait') + .5) + .028 * reg(ve('open3') + 1.2, ve('open3') + 3.4) + .028 * reg(ve('back2') + 1.4, ve('back2') + 4.2) + .026 * reg(s(9), ve('real') + 1.2)
clkG = .55 * (reg(ve('wait') + 1.6, ve('open3') + 1.2) + reg(ve('open3') + 3.4, ve('back2') + 1.4) + reg(ve('back2') + 4.2, STOP, .02))
mix += bed('rain', rainG); c = load('clock'); mix += np.tile(c, n // len(c) + 1)[:n] * .085 * clkG; ambience_check(dict(rain=rainG / .03, clock=clkG), SR)
add('thunder', s(3) + .1, .20, lp=900); add('thunder', s(8) - .2, .16, .85, lp=700)
# ---- music: a small music-box motif = the password game; it comes back with a wrong last note
S.seed(4); BOX = [('E5', .32), ('G5', .32), ('B5', .32), ('A5', .48), ('E5', .9)]
def motif(t0, sp=1., wrong=False, vel=.3):
    o = []; t = t0
    for i, (p, d) in enumerate(BOX): p = 'Eb5' if wrong and i == 4 else p; o += [dict(t=t, inst='glockenspiel', pitch=p, dur=2.2, vel=vel, pan=.1), dict(t=t, inst='harp', pitch=p[:-1] + str(int(p[-1]) - 1), dur=2, vel=vel * .8, pan=-.1)]; t += d * sp
    return o
low = lambda p, t, d, v=.3, a=1.2, i='contrabass': dict(t=t, inst=i, pitch=p, dur=d, vel=v, pan=0, attack=a)
trem = lambda p, t, d, v=.1: dict(t=t, inst='violins_trem', pitch=p, dur=d, vel=v, pan=.2, attack=min(2, d * .6))
ev = [low('E1', .0, 2.2, .45, .15), (2.38, 'contrabass_pizz', 'E1', 1.6, .6, 0), low('F2', 2.38, 3.2, .26, .5, 'cellos'), trem('E6', .2, 2.1, .12)]
ev += [low('E1', vs('rule') + .5, 4.2, .34), low('F2', ve('rule') - .3, 2.2, .26, .8, 'cellos'), (ve('rule') + .1, 'timpani', 'E2', 1.6, .24, 0)]
ev += motif(s(2) + .15) + motif(ve('come') + .15, .9) + [dict(t=s(2) + .2, inst='violas', pitch=p, dur=9, vel=.12, pan=.1, attack=1.5) for p in ('E3', 'B3')] + [low('F2', ve('never') + .3, 1.8, .22, .8, 'cellos')]
ev += [low('E2', ve('open3') + .9, 3.2, .26, 1, 'cellos'), low('F2', ve('back2') + .3, 4.6, .28, 1, 'cellos'), trem('F5', ve('back2') + 1.6, 3.0, .09)]
ev += motif(ve('blue2') + .35, 1.1, vel=.22) + [low('F#2', ve('blue2') + 2.4, 2.2, .30, 1.2, 'cellos'), trem('F#5', ve('blue2') + 2.4, 2.2, .13)]
tw = ve('word'); ev += [(tw + .35 + i * .55, 'contrabass_pizz', p, 1.2, .5, 0) for i, p in enumerate(('E1', 'F1', 'F#1'))] + [low('G2', tw + 2.1, e(7) - tw - 2.0, .30, 1.5, 'cellos'), trem('G5', tw + 2.1, e(7) - tw - 2.1, .13)]
ev += [low('E1', ve('come2') + .1, e(8) - ve('come2'), .42, .6), trem('Ab5', ve('come2') + .5, e(8) - ve('come2') - .6, .14), (ve('come2') + .05, 'timpani', 'E2', 2, .35, 0)]
ev += [low('E1', ve('come3') + .2, 3.0, .44, .3), low('F2', ve('come3') + .2, 3.0, .32, .5, 'cellos'), trem('F6', ve('come3') + .3, 2.2, .14)] + motif(vs('end2') - .4, 1.15, True, .26)
m = score_to_mono(S.room(S.render(ev, dur=D + 1), size=.7, mix=.28), SR)[:n]; m = np.pad(m, (0, n - len(m))); m /= np.sqrt(np.mean(m[np.abs(m) > 1e-4] ** 2)); quiet = 1 - reg(STOP - .4, vs('word') - .05, .1); mix += m * .035 * quiet; mix *= 1 - .97 * reg(STOP, vs('word') - .1, .04)
open('music_credits.txt', 'w').write('\n'.join(map(str, S.credits(sorted({x[1] if isinstance(x, tuple) else x['inst'] for x in ev})))))
env = flt(np.abs(voice), 'low', 5, 1); duck = 1 - np.clip(env * 6, 0, .55); out = mix * duck + voice; out = np.tanh(out * 1.05) / 1.05
vr = np.sqrt(np.mean(voice[np.abs(voice) > .01] ** 2)); print('voice', round(20 * np.log10(vr), 1), 'bed', round(20 * np.log10(np.sqrt(np.mean((mix * duck) ** 2))), 1), 'silence at twist', [round(20 * np.log10(np.sqrt(np.mean(out[int(a * SR):int((a + .3) * SR)] ** 2)) + 1e-9)) for a in (STOP + .3, STOP + 1.)])
sf.write('audio/mix.wav', np.stack([out, out], 1).astype(np.float32), SR)
