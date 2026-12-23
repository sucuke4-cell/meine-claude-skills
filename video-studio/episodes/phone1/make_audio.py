"""phone1 sound: earshot effects, real orchestra (VSCO 2 CE, CC0), voices on top. Rain only as a quiet bed while it is on screen (whole preview is rain)."""
import json, sys, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared')); from foley import SR; from mixdown import finish_mix; from orchestra import S, score_to_mono
TL = json.load(open('timeline.json')); VO = TL['vo']; D = TL['duration']; n = int((D + .05) * SR); vs = lambda k: VO[k]['start']; ve = lambda k: vs(k) + VO[k]['dur']; sc = lambda n: next(x['start'] for x in TL['scenes'] if x['id'] == n); E = ve('only'); HK = vs('gotyou') - .22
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
# rain: outside full, inside the booth muffled; no rain in the last (dry) scene
C0, SG, BR, HK2, VA, FL, LO, CA, LV, EN = sc('cost'), sc('cost') + 5.75, sc('break'), vs('gotyou2') - .20, sc('valley'), sc('flick'), sc('low'), sc('cable'), sc('live'), sc('end'); TEAR, E2, LND, H0 = HK2 + 3.35, E + 5.15, E + 6.35, EN + 2.7; JT = E + .12; lv = ve('live')
def steps(*iv): t = np.arange(n) / SR; y = np.zeros(n); [y.__setitem__((t >= a) & (t < b), 1.) for a, b in iv]; return sosfilt(butter(1, 12, 'low', fs=SR, output='sos'), y)
rain = loop(load('rain'), D + .1)[:n]; rain /= np.sqrt(np.mean(rain ** 2)); inside = steps((C0, C0 + 2.75), (vs('call') - .55, ve('finn') + .15), (LV, lv + .62)); mu = sosfilt(butter(2, 900, 'low', fs=SR, output='sos'), rain); dry = env([(0, 1), (EN - .02, 1), (EN + .02, 0), (D, 0)]); mix += (rain * (1 - inside) * .018 + mu * inside * .024) * dry
cr = load('crickets'); cr = loop(cr, D - EN + .1); add(cr / np.sqrt(np.mean(cr ** 2)), EN, .006, .3, .3)
# old telephone: two bells struck 21 times a second (real bell recording)
b0 = load('bell'); i0 = np.argmax(np.abs(b0) > .3); hit = b0[max(0, i0 - 60): i0 + int(.55 * SR)]; hit = hit * np.exp(-np.arange(len(hit)) / SR * 7)
def bellhit(r): return np.interp(np.arange(0, len(hit), r), np.arange(len(hit)), hit)
A, B = bellhit(.92), bellhit(1.10)
def ring(t, g, d=.85):
    for i in range(int(d * 21)): add(A if i % 2 else B, t + i / 21, g * (.85 + .15 * np.sin(i * 2.3)))
ring(.15, .10); ring(2.15, .20); ring(sc('call') + .05, .13); ring(EN + .1, .13)
hop = lambda t: (add(load('pickup'), t, .30))
hop(C0 + .1); hop(vs('call') - .52); hop(EN + 1.15); add(load('pickup'), LV + .1, .4)
for i in range(9): add(load('tick', 1.3), vs('ten') + .1 + i * .11, .12 + .02 * i)
def clk(t, m=1):
    for i in range(m): add(load('tick'), t + i * .1, .34)
    add(load('boom', 1.2), t + .05, .20)
clk(vs('doesnt') + .05, 4); clk(LO + 3.35); clk(E + 8.45); clk(lv + 1.05)
# steps in water / wood: the same distance law as the pictures (one step = half a stride)
def walk(t0, t1, dist, half, f, g, r=1.):
    last = None
    for t in np.arange(t0, t1, 1 / 240):
        c = np.floor(dist(t) / half)
        if last is not None and c != last: add(load(f, r + .07 * (c % 3)), t - .01, g * (.9 + .2 * (c % 2)))
        last = c
hs_ = lambda U, run: 3.1 * U * (1 + .35 * run) / 2
# the cart
crt = load('cart', .8)
for i in range(7): add(crt, C0 + 3.0 + i * .33, .16 + .03 * (i % 2), .02, .1)
add(load('creak', 1.1), SG - .45, .30); add(load('whoosh', .8), SG + .25, .30); add(load('crash', .85), SG + .79, .85); add(load('crack', .8), SG + .80, .5); add(load('boom'), SG + .78, .55)
walk(vs('must') + .75, vs('doesnt') - .35, lambda t: (t - vs('must')) * 1.05, 1.5 * .285, 'splash', .13, .9)
nv = vs('never') - .75
for a in (.40, .75, 1.05, 1.4): add(load('flick', 1 + .2 * a), nv + a - .3, .30)
add(load('crash', .9), nv + 1.55, .5)
# bond
walk(sc('bond'), HK, lambda t: (t - HK) * 1.75 + .30, hs_(.182, 1), 'splash', .20, 1.15)
add(load('whoosh', 1.3), HK - .28, .16); add(load('cloth'), HK - .02, .55); add(load('latch', .8), HK, .20); add(load('splash', .9), HK + .16, .26)
for i in range(2): add(load('splash', 1.0 + .1 * i), sc('call') + .55 + i * .55, .12)
add(load('hangup'), ve('call') + .04, .34); add(load('paper'), ve('finn') + .3, .10)
# river only where it is seen
wat = steps((ve('finn') + .2, BR), (vs('boat') - .3, VA), (vs('other') - .2, vs('other') + 2.2), (LO, LO + 2.7), (vs('only') + 1.6, E + 6), (lv + 1.75, ve('gotyou3') + .2)); near = steps((vs('boat') - .3, VA), (E, E + 5.2)); riv = loop(load('river'), D + .1)[:n]; riv /= np.sqrt(np.mean(riv ** 2)); mix += riv * wat * (.016 + .016 * near)
# the bridge
walk(BR, vs('boat') - .32, lambda t: (t - BR) * 2.7, hs_(.236, 1), 'splash', .2); t9 = ve('boat') + .25; walk(t9, HK2 - .3, lambda t: (t - t9) * 4.2, hs_(.236, 1), 'woodrun', .34)
for py in np.arange(4.6, 13.3, .81): t = HK2 - .30 - (13.95 - py - 1) / 4.2; t > t9 and (add(load('crack', .9 + .3 * ((py * 7) % 1)), t, .30), add(load('splash', .7), t + .55, .22))
add(load('creak'), t9 + .1, .4); add(load('crack', .75), HK2 - .32, .7); add(load('whoosh', 1.2), HK2 - .3, .25); add(load('cloth'), HK2, .7); add(load('latch', .8), HK2 + .02, .3); add(load('creak'), HK2 + .8, .35); add(load('bigsplash'), HK2 + .3, .35)
JE = HK2 + 2.05; add(load('jump'), JE + .05, .4); add(load('grass'), JE + .60, .55); add(load('grass', .85), JE + .74, .6); add(load('land'), JE + .74, .3)
add(load('crack', .7), TEAR + .30, .7); add(load('crack', .85), TEAR + .55, .5); add(load('crash', .8), TEAR + .62, .35); add(load('bigsplash', .7), TEAR + 1.0, .6); add(load('boom'), TEAR + .4, .4)
# Finn flickers
for t in (FL + .55, FL + .95, vs('hand') - .25, vs('hand') + .9, ve('cold') + .5, LO + 4.4): add(load('flick', .8), t, .28)
walk(LO, LO + .95, lambda t: (t - LO) * 1.1, 1.55 * .236, 'splash', .12); add(load('crack', .8), LO + 1.13, .75); add(load('whoosh'), LO + 1.2, .2); add(load('land', 1.1), LO + 1.62, .45); add(load('bigsplash', .9), LO + 1.68, .45)
# cable
add(load('splash', 1.1), JT + .10, .16); add(load('splash', 1.2), JT + .38, .18); add(load('jump'), JT + .42, .35); add(load('clank'), JT + .55, .60); add(load('creak'), JT + .62, .25)
g = load('grind')[int(1.2 * SR):int(5.2 * SR)]; L = int((LND - .1 - JT - .62) * SR); rate = np.linspace(.62, 1.18, L); pos = np.cumsum(rate) % (len(g) - 1); z = bp(np.interp(pos, np.arange(len(g)), g), 900, 5200); z /= np.abs(z).max(); add(z * np.interp(np.arange(L) / L, [0, .1, .6, 1], [0, .5, .8, 1]), JT + .62, .13, .1, .08)
wh = load('whoosh', .8)
for i, t in enumerate([E + 1.22, E + 2.7, E + 4.2]): add(wh, t - .12, .26 + .04 * i)
add(load('boom'), E + 1.20, .38)
for i in range(4): add(load('crack', 1.5 - .1 * i), E2 + .06 + i * .20, .3 + .08 * i); add(load('clank', 1.2), E2 + .08 + i * .20, .25)
add(load('snap', .7), E2 + .72, .7); add(load('clank', .7), E2 + .72, .5); add(load('whoosh'), LND - .3, .3); add(load('land', .85), LND + .22, .85); add(load('bigsplash', 1.1), LND + .24, .5); add(load('boom'), LND + .22, .5); add(load('clank', 1.3), LND + .5, .2)
walk(E + 9, LV, lambda t: (t - E - 9) * 2.6, hs_(.236, 1), 'splash', .22); add(load('hangup'), lv + .35, .45)
g3 = vs('gotyou3'); add(load('flick', .7), g3 - 1.0, .25); sp = load('sparkle'); add(sp[int(8.6 * SR):int(10.8 * SR)], g3 - .7, .22, .1, .8)
add(load('cloth', .9), H0 + .02, .35)
# ---------- score: D minor. harp for the wonder, warm strings for the two, pulse for danger, full run on the cable, D major at the end
S.seed(11); ev = []; N = lambda t, i, p, d, v, pan=0., at=.01: ev.append(dict(t=t, inst=i, pitch=p, dur=d, vel=v, pan=pan, attack=at))
def pad(t, d, ps, v=.12, inst='violas', at=.8):
    for p in ps: N(t, inst, p, d, v, 0, at)
def harp(t0, notes, step=.5, v=.20):
    for i, p in enumerate(notes): N(t0 + i * step, 'harp', p, 1.7, v, .15)
def drive(t0, t1, b, v=1., low=False):
    bars = [('D3', 'D4', 'F4'), ('Bb2', 'D4', 'F4'), ('F3', 'C4', 'F4'), ('C3', 'E4', 'G4')]; k = 0
    while t0 + k * b < t1:
        t = t0 + k * b; r, m, h = bars[(k // 6) % 4]; ac = k % 6 == 0; N(t, 'cellos_spic', r, .25, (.44 if ac else .30) * v, -.25)
        if not low: N(t, 'violins_spic', [h, m][k % 2], .22, (.34 if ac else .22) * v, .25)
        if ac: N(t, 'timpani', {'D3': 'D2', 'Bb2': 'Bb2', 'F3': 'F2', 'C3': 'C3'}[r], .7, .40 * v)
        k += 1
def pulse(t, t1, st=.80, k=.88, v=1.):
    while t < t1: N(t, 'timpani', 'D2', .5, .22 * v); N(t + .20, 'timpani', 'D2', .5, .14 * v); t += st; st = max(.36, st * k)
pad(.2, 6.6, ('D2', 'A2'), .13, 'cellos', 1.5); pad(1.2, 5.6, ('F4', 'A4'), .06, 'violins', 2.)
for t, p in [(1.75, 'D5'), (2.25, 'A4'), (2.75, 'F5'), (3.45, 'E5'), (3.95, 'A4'), (4.45, 'C5'), (5.15, 'Bb4'), (5.55, 'D5'), (5.95, 'F5'), (6.35, 'A5')]: N(t, 'harp', p, 1.8, .20, .15)
# the rule
pad(C0, 2.8, ('D2', 'A2'), .12, 'cellos'); 
for i, t in enumerate(np.arange(C0 + 2.8, SG + .3, .27)): N(t, 'cellos_pizz', ['D3', 'F3', 'A3', 'F3'][i % 4], .35, .30, -.2); i % 2 and N(t, 'violins_pizz', ['A4', 'D5'][i // 2 % 2], .3, .24, .2)
pad(SG + 1.4, 3.2, ('F3', 'C4'), .11); harp(vs('must'), ['F4', 'A4', 'C5', 'A4', 'F4'], .55, .17); pad(vs('doesnt') - .4, 5.2, ('D2',), .16, 'cellos', .5); pad(vs('doesnt') + .2, 4.2, ('Eb5',), .06, 'violins_trem', 1.5); N(nv + 1.5, 'timpani', 'D2', 1.5, .42)
# bond
for i, t in enumerate(np.arange(sc('bond'), HK - .05, .24)): N(t, 'violins_pizz', ['D4', 'F#4', 'A4', 'D5'][i % 4], .3, .26, .2); i % 2 == 0 and N(t, 'cellos_pizz', ['D3', 'A2'][i // 2 % 2], .4, .26, -.2)
pad(vs('gotyou') + .3, 3.0, ('D3', 'F#3', 'A3'), .12, 'violas', .6); harp(vs('gotyou') + .45, ['A4', 'F#5', 'E5', 'D5'])
# the call
N(sc('call') + .1, 'cellos', 'D2', 7.6, .16, -.2, 1.); N(vs('call') + .1, 'contrabass', 'Eb2', 3.4, .13, 0, 1.6); N(vs('call') - .1, 'violins_trem', 'A5', 3.7, .07, .3, 2.0); N(vs('call') + 1.6, 'violins_trem', 'Bb5', 2.0, .07, -.3, 1.0); pulse(vs('call'), ve('call') - .1)
N(ve('finn') + .15, 'horn', 'D3', 1.6, .10, .2, .5); N(ve('finn') + .2, 'violin', 'F5', 1.5, .14, .1, .2)
# the bridge
drive(BR, vs('boat') - .3, .21, .7, True); drive(ve('boat') + .1, HK2 - .35, .19); pad(HK2 - .3, 2.2, ('A5', 'Bb5'), .09, 'violins_trem', .3); N(HK2 - .3, 'contrabass', 'D2', 2.2, .2, 0, .1); drive(JE - .1, JE + .7, .19); N(JE + .74, 'timpani', 'D2', 1.2, .5); pad(TEAR, 2.6, ('D2', 'A2'), .2, 'cellos', .3); N(TEAR + .3, 'trombone', 'D3', 1.6, .3, .1, .05)
# breathing: warm, then it stops
pad(VA, 5.9, ('D3', 'F#3', 'A3'), .13); harp(VA + .5, ['D5', 'A4', 'F#5', 'E5', 'D5', 'A4', 'B4', 'D5'], .62, .20); N(vs('always3') - .1, 'violin', 'F#5', 2.2, .13, .1, .4)
# it undoes itself
pad(FL + .55, 8.2, ('D2',), .15, 'cellos', 1.); pad(FL + .6, 3.2, ('Eb5', 'A5'), .06, 'violins_trem', 1.); N(vs('nobody') - .2, 'horn', 'D3', 2., .14, .1, .3); N(vs('other') - .1, 'horn', 'Bb2', 2.4, .16, .1, .3); pulse(vs('nobody'), LO, .75, 1., .8)
pulse(LO, LO + 1.0, .5, 1.); N(LO + 1.15, 'timpani', 'D2', 1.4, .5); pad(LO + 1.6, 7., ('D2', 'A2'), .13, 'cellos', 1.); N(LO + 4.3, 'violin', 'A5', 1.6, .15, .1, .4); N(LO + 5.9, 'violin', 'F5', 1.2, .15, .1, .3); N(LO + 7.1, 'violin', 'E5', 1.6, .13, .1, .3)
# the idea, the cable
pad(CA, 1.9, ('D3', 'A3'), .10, 'violas', .5); pad(vs('only'), 1.7, ('Bb2', 'F3'), .13); t0 = JT + .55; drive(t0, E2 + .7, .21)
for dt, p, d in [(0, 'D4', .60), (.63, 'F4', .60), (1.26, 'A4', 1.2), (2.52, 'G4', .60), (3.15, 'F4', .5), (3.65, 'A4', .8), (4.45, 'Bb4', .9)]: N(t0 + dt, 'horn', p, d, .36, -.1, .03); N(t0 + dt, 'trombone', p[:-1] + '3', d, .26, .1, .03)
N(LND + .22, 'timpani', 'D2', 1.6, .55); pad(LND + .5, 2., ('D2',), .14, 'cellos', .5); drive(E + 9, LV + .2, .19, .9)
# the last call: same chords as the first one, then silence
N(LV, 'cellos', 'D2', lv - LV + .3, .16, -.2, .6); N(vs('live') + .1, 'contrabass', 'Eb2', 3.2, .13, 0, 1.2); N(vs('live'), 'violins_trem', 'A5', 3.2, .08, .3, 1.5); pulse(vs('live'), lv - .1)
# he is back: D major
pad(g3 - .8, 4.6, ('D3', 'F#3', 'A3', 'D4'), .20, 'violas', .7); pad(g3 - .5, 4.2, ('F#4', 'A4', 'D5'), .13, 'violins', .7); N(g3 - .1, 'horn', 'D4', 1.1, .26, -.1, .05); N(g3 + 1.0, 'horn', 'A4', 1.6, .26, -.1, .05); harp(g3 - .6, ['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5'], .16, .28)
pad(EN + .2, 5.0, ('D3', 'A3'), .10, 'violas', 1.); harp(EN + 1.3, ['D5', 'A4', 'F#5', 'E5', 'D5', 'B4', 'A4'], .55, .22); pad(vs('hug') + .3, D - vs('hug') - .6, ('G3', 'B3', 'D4'), .13, 'violas', .8); N(vs('hug') + .5, 'violin', 'F#5', 1.8, .16, .1, .4); harp(vs('tell') + .1, ['D5', 'A4', 'F#5', 'A5', 'D6'], .60, .24); pad(vs('tell') + 1.2, D - vs('tell') - 1.4, ('D3', 'F#3', 'A3'), .15, 'violas', .5)
mus = score_to_mono(S.room(S.render(ev, dur=D + 1), size=.6, mix=.22), SR)[:n]; mus = np.pad(mus, (0, n - len(mus))); mus /= np.abs(mus).max()
gap = lambda a, b: 1 - steps((a, b)); lv_ = env([(0, 1.5), (BR - .1, 1.6), (BR, 1.05), (HK2, 1.2), (VA, 1.6), (CA, 1.6), (E, 1.4), (JT + .5, 1.), (LND, 1.1), (LV, 1.6), (g3, 1.5), (D - 1., 1.5), (D - .1, 0), (D, 0)]); mus *= lv_ * gap(ve('call') + .05, ve('finn')) * gap(lv + .1, g3 - .85); mix += mus * .34
open('music_credits.txt', 'w').write('\n'.join(map(str, S.credits(sorted({x['inst'] for x in ev})))))
voice = np.zeros(n)
for k, v in VO.items(): x, sr = sf.read(v['file']); x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x); i = int(v['start'] * SR); j = min(n, i + len(x)); voice[i:j] += x[:j - i]
finish_mix(mix, voice, 'audio/mix.wav', SR, bed_db=-11.0, last_word_end=D - .1, fade=.05)
