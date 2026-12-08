# Sound for Rook 04 (desert ghost town). Run: bash gen_sfx.sh (once) && python3 episodes/rook04_desert/sound.py
# SFX = earshot files (gen_sfx.sh), music = real orchestra samples (VSCO 2 CE, CC0) via shared/orchestra.py (skill orchestra-score).
# Rules: voice is king. Music ~18-20 dB under it, SFX >= 6 dB under it, wind/crickets/fire are quiet BED sounds.
# Rook's desert theme (D major, nylon guitar + harp + soft strings) is warm; it turns minor in the countdown,
# STOPS for the SOS count (silence + only the flash glints), and comes back big on strings + horn at "we see you".
# Pebble gets her own little bassoon/pizzicato motif for the funny beats (litter box, cereal bar, treasure, helicopter).
import json, sys, os
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'shared')); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'shared'))
from audio_kit import Mix, finalize, SR
from orchestra import S, score_to_mono
TL = json.load(open(os.path.join(HERE, 'timeline.json'))); SC = {s['id']: s for s in TL['scenes']}
m = Mix(TL['total'] + 2.0)
L = lambda s, k: SC[s]['lines'][k]['start']; LD = lambda s, k: SC[s]['lines'][k]['dur']
S0 = lambda s: SC[s]['start']; SE = lambda s: SC[s]['end']; D = lambda s: SE(s) - S0(s)
_cache = {}
def load(name, d=None):
    if name not in _cache:
        x, sr = sf.read(os.path.join(HERE, 'sfx', name + '.wav')); x = x.mean(axis=1) if x.ndim > 1 else x
        if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
        _cache[name] = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.1
    x = _cache[name]
    if d: x = np.tile(x, int(np.ceil(d * SR / len(x))))[:int(d * SR)]
    return x
def fade(x, a=1.0):
    k = min(len(x) // 2, int(a * SR)); r = np.ones(len(x)); r[:k] = np.linspace(0, 1, k); r[-k:] = np.linspace(1, 0, k); return x * r
def bed(name, t0, d, g): m.add('BED', t0, fade(load(name, d)), g)
def fx(name, t0, g=0.8): m.add('SFX', t0, load(name), g)

# ---------- cards and tip dings ----------
for s in TL['scenes']:
    if s['card']: m.card(s['start'])
    for li, _ in s.get('tips', []):
        t0 = s['lines'][li]['start'] + 0.3; m.add('SFX', t0, m.piano(1318.5, 1.2, 1), 0.035); m.add('SFX', t0 + 0.12, m.piano(1760, 1.2, 1), 0.03)

# ---------- beds (ambience) ----------
DAY = ['map', 'arrive', 'well', 'heat', 'boots', 'cache', 'still', 'cactus', 'routine', 'try2', 'smaller', 'countdown', 'mirror', 'rescue', 'tease']
for s in DAY: bed('wind', S0(s), D(s), 0.22)
bed('wind', 0, L('cold', 1), 0.25); bed('gale', L('cold', 1), L('cold', 3) - L('cold', 1), 0.55); bed('gale', L('cold', 3), SE('cold') - L('cold', 3), 0.35)
bed('wind', S0('saloon'), L('saloon', 3) - S0('saloon'), 0.2); bed('crickets', L('saloon', 3), SE('saloon') - L('saloon', 3), 0.3)
bed('wind', S0('flash'), D('flash'), 0.16); bed('crickets', L('flash', 0), D('flash'), 0.18)
bed('crickets', S0('thief'), D('thief'), 0.25); bed('wind', S0('sos'), D('sos'), 0.18); bed('crickets', L('sos', 2), SE('sos') - L('sos', 2), 0.16)
bed('wind', S0('storm'), L('storm', 1) - S0('storm'), 0.2); bed('gale', L('storm', 1), L('storm', 5) - L('storm', 1), 0.5); bed('wind', L('storm', 5), SE('storm') - L('storm', 5), 0.2)
bed('crickets', S0('trek'), L('trek', 2) - S0('trek'), 0.3); bed('wind', L('trek', 2), SE('trek') - L('trek', 2), 0.18); bed('wind', S0('splint'), D('splint'), 0.12)
# fire where a fire is on screen
bed('fire', L('well', 3) + 6, 8, 0.25); bed('fire', L('cactus', 2) + 2, 8, 0.25); bed('fire', L('routine', 0), D('routine') - 4, 0.25)
bed('fire', L('sos', 2), SE('sos') - L('sos', 2), 0.18); bed('fire', L('trek', 3) - 2, 3.5, 0.2); bed('fire', S0('splint'), D('splint'), 0.15)

# ---------- SFX ----------
s = 'cold'; m.rumble(L(s, 1), 6, 0.04, 40); fx('cloth', L(s, 2) + 1.2, 0.6); fx('meow', L(s, 2) + 3.0, 0.5); fx('cloth', L(s, 2) + 4.5, 0.5); m.rewind(L(s, 4) + 3.2)
s = 'map'; fx('door', L(s, 0) + 0.5, 0.5); fx('page', L(s, 0) + 3.0, 0.7); fx('page', L(s, 1) + 0.8, 0.6)
fx('engine', S0(s) + D('map') * 0.38, 0.55); m.engine(L(s, 2) + 1.5, LD(s, 2) - 1.5, 0.04)
m.add('SFX', L(s, 3) + 1.4, m.noise(int(2.5 * SR), 0.3) * np.exp(-np.linspace(0, 3, int(2.5 * SR))), 0.03); fx('hiss', L(s, 3) + 5.0, 0.4)
s = 'arrive'; fx('steps', L(s, 4) + 0.5, 0.45); fx('steps', L(s, 4) + 6.0, 0.4)
for k in range(6): m.click(L(s, 3) + 3.0 + k * 0.6, 0.05)                        # stones of the arrow
s = 'well'; fx('bell', L(s, 0) + 7.5, 0.35); fx('plop', L(s, 1) + 2.4, 0.9); fx('chain', L(s, 2) + 0.6, 0.6); fx('pour', L(s, 3) + 4.0, 0.6); fx('boil', L(s, 3) + 9.0, 0.35)
fx('knife', L(s, 4) + 0.8, 0.3); fx('meow2', L(s, 5) + 3.6, 0.5)
s = 'heat'; fx('steps', L(s, 1) + 0.3, 0.4); fx('pant', L(s, 2) + 0.4, 0.6); m.heartbeat(L(s, 2) + 1, LD(s, 2) - 1, 0.12); fx('pour', L(s, 3) + 3.5, 0.45); fx('sigh', L(s, 5) + 4.6, 0.6)
s = 'boots'; fx('hiss', L(s, 0) + 2.8, 0.9); fx('cloth', L(s, 1) + 0.6, 0.5); m.add('SFX', L(s, 1) + 2.7, m.thump(220, 0.12, 0.3)); m.scratch(L(s, 1) + 2.9, 6, 0.05); fx('meow', L(s, 3) + 2.2, 0.55)
s = 'saloon'; fx('door', L(s, 2) + 0.6, 0.6); fx('steps', L(s, 2) + 3.5, 0.35); fx('cloth', L(s, 3) + 3.0, 0.5); m.purr(L(s, 3) + 4.5, SE(s) - L(s, 3) - 4.5, 0.03)
m.rumble(L(s, 1) + 1.0, 5, 0.03, 50)                                                 # the imagined flash flood
s = 'cache'; m.clunk(L(s, 0) + 2.0, 0.15); fx('chain', L(s, 1) + 0.3, 0.3); fx('page', L(s, 1) + 6.2, 0.7); fx('bell', L(s, 3) + 3.8, 0.45); fx('bell', L(s, 3) + 6.0, 0.3)
s = 'still'; m.scratch(L(s, 1) + 1.5, 8, 0.05); fx('knife', L(s, 1) + 5.0, 0.4); fx('cloth', L(s, 2) + 0.5, 0.6); fx('cloth', L(s, 3) + 1.4, 0.6); m.drip(L(s, 3) + 3.0, 0.06)
s = 'cactus'; fx('twigs', L(s, 2) + 3.0, 0.45); fx('knife', L(s, 2) + 7.0, 0.35); m.scratch(L(s, 3) + 4.5, 7, 0.05); fx('hiss', L(s, 5) + 3.0, 0.35); fx('meow2', L(s, 5) + 5.6, 0.45)
s = 'routine'; fx('pour', L(s, 0) + 1.0, 0.4); fx('boil', L(s, 0) + 2.0, 0.3); fx('match', L(s, 1) + 0.6, 0.7); fx('knife', L(s, 3) + 0.6, 0.3)
s = 'flash'
for k in range(int(D(s) / 2.6) + 1):                                                  # a glint for every flash (same timing as flashA)
    if k * 2.6 < LD(s, 0) + LD(s, 1) + 1.0: m.add('SFX', S0(s) + k * 2.6, m.piano(2637, 0.6, 1), 0.02)
s = 'try2'; fx('steps', L(s, 0) + 2.5, 0.4); fx('pant', L(s, 1) + 3.0, 0.5); fx('steps', L(s, 2) + 2.0, 0.35)
for k in range(8): m.click(L(s, 3) + 3.0 + k * 0.7, 0.05)
s = 'thief'; fx('steps', L(s, 2) + 1.0, 0.18); fx('cloth', L(s, 2) + 3.4, 0.5); fx('owl', L(s, 1) + 1.0, 0.25)
s = 'smaller'; m.clunk(L(s, 0) + 1.5, 0.15); fx('page', L(s, 2) + 3.0, 0.6); fx('crow', L(s, 3) + 0.2, 0.35)
s = 'countdown'; fx('chain', L(s, 1) + 2.0, 0.35); fx('steps', L(s, 2) + 1.5, 0.3); fx('rattle', L(s, 2) + 5.0, 0.9); fx('rattle', L(s, 3) + 0.5, 0.6)
s = 'sos'; fx('chain', L(s, 0) + 1.0, 0.5); m.clunk(L(s, 0) + 3.2, 0.12)
sos_u = 0.3; seq = [1, 1, 1, 1, 1, 3, 3, 1, 3, 1, 3, 3, 1, 1, 1, 1, 1, 6]; on = []; tt = 0     # same SOS timing as scenes.js SOSq
for i, v in enumerate(seq):
    if i % 2 == 0: on.append((tt, v * sos_u))
    tt += v * sos_u
for rep in range(int(D(s) / tt) + 1):
    for a_, l_ in on:
        t_ = S0(s) + rep * tt + a_
        if L(s, 3) - 0.5 <= t_ < SE(s) - 1: m.add('SFX', t_, m.piano(2637 if l_ < 0.5 else 1975.5, 0.35 + l_, 1), 0.03)
s = 'storm'; fx('cloth', L(s, 0) + 2.0, 0.4); m.rumble(L(s, 1) + 0.5, 6, 0.05, 38); fx('cloth', L(s, 2) + 1.0, 0.5); fx('meow', L(s, 2) + 6.0, 0.3)
m.scratch(L(s, 3) + 1.5, 4, 0.04); fx('meow2', L(s, 4) + 1.2, 0.5); fx('door', L(s, 5) + 0.8, 0.5)
s = 'trek'; fx('steps', L(s, 0) + 0.5, 0.35); fx('owl', L(s, 1) + 3.0, 0.25); fx('steps', L(s, 2) + 0.5, 0.35); fx('pant', L(s, 2) + 5.0, 0.4); fx('match', L(s, 3) - 0.6, 0.5)
s = 'splint'; fx('sigh', L(s, 0) + 4.0, 0.4); fx('pour', L(s, 1) + 0.5, 0.45); fx('cloth', L(s, 2) + 4.0, 0.5); fx('knife', L(s, 2) + 8.0, 0.35); fx('cloth', L(s, 2) + 11.0, 0.5)
s = 'mirror'; fx('boil', L(s, 0) + 4.0, 0.3); fx('plane', L(s, 1) + 1.0, 0.45); fx('sigh', L(s, 1) + 6.4, 0.5); fx('plane', L(s, 3) + 4.0, 0.25)
for k in range(3): m.add('SFX', L(s, 2) + 7.0 + k * 0.6, m.piano(2637, 0.4, 1), 0.02)
s = 'rescue'; fx('plane', L(s, 0) + 0.5, 0.5)
for k in range(3): m.add('SFX', L(s, 0) + 3.0 + k * 0.55, m.piano(2637, 0.5, 1), 0.03)
fx('plane', L(s, 1) + 1.0, 0.55); bed('heli', L(s, 2) + 0.5, SE(s) - L(s, 2) - 0.5, 0.35); fx('hiss', L(s, 2) + 4.5, 0.5); fx('page', L(s, 4) + 0.5, 0.6)
s = 'tease'; bed('heli', S0(s), 6, 0.15); fx('meow', L(s, 0) + 6.4, 0.4)

# ---------- orchestra ----------
S.seed(4)
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
THEME = [('D4', .6), ('F#4', .6), ('A4', 1.2), ('B4', .6), ('A4', .6), ('F#4', 1.2), ('G4', .6), ('F#4', .6), ('E4', .9), ('D4', 1.8)]
def theme(t0, inst, oct_=0, vel=.3, speed=1.0, minor=False, pan=0.0, att=.03):
    ev = []; t = t0
    for p, d in THEME:
        nm, o = p[:-1], int(p[-1]) + oct_
        if minor and nm == 'F#': nm = 'F'
        if minor and nm == 'B': nm = 'Bb'
        ev.append(dict(t=t, inst=inst, pitch=f'{nm}{o}', dur=d * speed * 1.15, vel=vel, pan=pan, attack=att)); t += d * speed
    return ev
TL_THEME = sum(d for _, d in THEME)
CH = {'D': ['D3', 'A3', 'F#4'], 'G': ['G2', 'D3', 'B3'], 'A': ['A2', 'E3', 'C#4'], 'Bm': ['B2', 'F#3', 'D4'], 'Dm': ['D3', 'A3', 'F4'], 'Bb': ['Bb2', 'F3', 'D4'], 'C': ['C3', 'G3', 'E4']}
def pad(t0, d, ch, vel=.12):
    lo, mid, hi = CH[ch]
    return [dict(t=t0, inst='contrabass', pitch=lo[:-1] + str(int(lo[-1]) - 1 if lo[-1] > '2' else 1), dur=d, vel=vel * 1.2, pan=0, attack=1.2),
            dict(t=t0, inst='cellos', pitch=mid, dur=d, vel=vel, pan=-.2, attack=1.2), dict(t=t0, inst='violas', pitch=hi, dur=d, vel=vel * .9, pan=.2, attack=1.4)]
def guitar(t0, d, chords, beat=0.6, vel=.22):
    ev = []; t = t0; i = 0
    while t < t0 + d - 0.3:
        lo, mid, hi = CH[chords[(i // 6) % len(chords)]]; note = [lo, mid, hi, mid, hi, mid][i % 6]
        ev.append((t, 'guitar_nylon', note, 1.4, vel * (1.15 if i % 6 == 0 else 1.0), -.15)); t += beat; i += 1
    return ev
def warm(t0, d, chords=('D', 'G', 'A', 'D'), melody='harp', vel=1.0):
    ev = guitar(t0, d, chords, vel=.2 * vel)
    for k, ch in enumerate(chords * 8):
        tk = t0 + k * 3.6
        if tk > t0 + d - 1: break
        ev += pad(tk, min(3.9, t0 + d - tk), ch, .08 * vel)
    if melody and d > TL_THEME + 2: ev += theme(t0 + 1.8, melody, oct_=1 if melody == 'harp' else 0, vel=.22 * vel, pan=.15)
    return ev
def tense(t0, d, root='D', vel=.16):
    r2 = root + '2'; ev = [dict(t=t0, inst='contrabass', pitch=r2, dur=d, vel=vel * 1.4, pan=0, attack=2.0), dict(t=t0 + 1, inst='cellos', pitch=root + '3', dur=d - 1, vel=vel, pan=-.2, attack=2.0)]
    ev += [dict(t=t0 + 2, inst='violins_trem', pitch='A5', dur=d - 2, vel=vel * .55, pan=.3, attack=3.0)]
    return ev
def pebble(t0, vel=.3):   # Pebble's motif: a cheeky bassoon + pizzicato answer
    return [(t0, 'bassoon_stac', 'A2', .25, vel, -.2), (t0 + .3, 'bassoon_stac', 'D3', .25, vel, -.2), (t0 + .6, 'bassoon_stac', 'C#3', .25, vel, -.2),
            (t0 + 1.0, 'violins_pizz', 'D5', .3, vel * .8, .3), (t0 + 1.25, 'violins_pizz', 'A4', .3, vel * .8, .3)]
def hit(t0, vel=.5):
    return [(t0, 'timpani', 'D2', 1.6, vel, 0), (t0, 'contrabass_pizz', 'D2', 1.5, vel, 0), dict(t=t0, inst='trombone', pitch='D2', dur=2.0, vel=vel * .7, pan=0, attack=.05)]
ev = []
# cold open: storm dread, a hit on the dust wall, the flashing light gets a lonely harp note
ev += tense(S0('cold') + 0.5, L('cold', 3) - 0.5, 'D', .2) + hit(L('cold', 1) + 1.0, .45)
ev += [dict(t=L('cold', 3) + 0.4, inst='violins_trem', pitch='Bb5', dur=LD('cold', 3), vel=.12, pan=-.3, attack=2.5)] + hit(L('cold', 3) + LD('cold', 3) - 0.6, .5)
# day 1: the letter = the theme planted on harp; the drive = warm guitar; the breakdown = dread
ev += warm(S0('map') + 0.8, L('map', 3) - S0('map') - 0.8) + hit(L('map', 3) + 1.3, .3) + tense(L('map', 3) + 2, SE('map') - L('map', 3) - 2, 'A', .12)
ev += tense(S0('arrive'), L('arrive', 3) - S0('arrive'), 'A', .1) + warm(L('arrive', 3), SE('arrive') - L('arrive', 3), ('D', 'Bm', 'G', 'A'), 'flute', .9)
ev += warm(S0('well') + 1.5, L('well', 5) - S0('well') - 1.5, ('D', 'G', 'D', 'A')) + pebble(L('well', 5) + 3.8)
ev += warm(S0('heat') + 1, L('heat', 1) + 2 - S0('heat'), ('D', 'A'), None) + tense(L('heat', 1) + 2, L('heat', 4) - L('heat', 1) - 2, 'E', .16) + warm(L('heat', 4), SE('heat') - L('heat', 4), ('Bm', 'G', 'D', 'A'), None, .8)
ev += tense(S0('boots'), L('boots', 2) - S0('boots'), 'D', .14) + hit(L('boots', 1) + 2.7, .35) + pebble(L('boots', 3) + 2.0)
ev += warm(S0('saloon') + 1, L('saloon', 1) - S0('saloon') - 1, ('D', 'G'), None) + tense(L('saloon', 1), LD('saloon', 1) + 0.5, 'C', .12) + warm(L('saloon', 2), SE('saloon') - L('saloon', 2), ('G', 'D', 'A', 'D'), 'harp', .8)
ev += tense(S0('cache'), L('cache', 2) - S0('cache'), 'A', .1) + [dict(t=L('cache', 2), inst='vibraphone_bowed', pitch=p, dur=4.0, vel=.18, pan=0, attack=.3) for p in ('D4', 'A4')]
ev += warm(L('cache', 3), SE('cache') - L('cache', 3), ('Bm', 'G'), None, .7)
ev += tense(S0('still') + 0.5, LD('still', 0) + 1, 'D', .14) + warm(L('still', 1), L('still', 3) - L('still', 1), ('D', 'G', 'A', 'D'), 'harp', .8)
ev += [dict(t=L('still', 3) + 3.0, inst='oboe', pitch='F#4', dur=1.6, vel=.2, pan=.1, attack=.1), dict(t=L('still', 3) + 4.6, inst='oboe', pitch='E4', dur=2.0, vel=.18, pan=.1, attack=.1)]   # "a few sips..."
ev += warm(S0('cactus') + 1, D('cactus') - 1, ('D', 'G', 'A', 'D'), 'harp') + pebble(L('cactus', 5) + 3.2) + pebble(L('cactus', 5) + 5.8, .25)
ev += warm(S0('routine') + 0.5, D('routine') - 0.5, ('D', 'Bm', 'G', 'A'), 'guitar_nylon')
ev += [dict(t=S0('flash') + 0.5, inst='violins', pitch=p, dur=D('flash') - 1, vel=.1, pan=(-.3 if i else .3), attack=3.0) for i, p in enumerate(('D5', 'A5'))] + pad(S0('flash') + 0.5, D('flash') - 1, 'D', .09)
ev += theme(L('flash', 2) + 0.5, 'flute', vel=.2, pan=.2)
ev += warm(S0('try2') + 1, LD('try2', 0) + 1, ('D', 'A'), None) + tense(L('try2', 1), L('try2', 3) - L('try2', 1), 'E', .14) + warm(L('try2', 3), SE('try2') - L('try2', 3), ('G', 'D', 'A', 'D'), None, .8)
ev += tense(S0('thief') + 0.5, D('thief') - 0.5, 'C', .12) + [(L('thief', 1) + 3.2, 'violas_pizz', p, .4, .2, 0) for p in ('C4',)] + [(L('thief', 2) + 3.4, 'contrabass_pizz', 'C2', 1.5, .3, 0)]
ev += tense(S0('smaller'), D('smaller'), 'D', .14) + [dict(t=L('smaller', 2) + 3.0, inst='vibraphone_bowed', pitch=p, dur=4.0, vel=.16, pan=0, attack=.4) for p in ('D4', 'F4')]
# countdown: the theme in minor on a lonely violin, the snake gets a low pizz, then the flashes "look different"
ev += theme(S0('countdown') + 1.5, 'violin', oct_=1, vel=.17, minor=True, speed=1.25, pan=.15) + pad(S0('countdown') + 1, L('countdown', 2) - S0('countdown') - 1, 'Dm', .07)
ev += tense(L('countdown', 2) + 3, L('countdown', 4) - L('countdown', 2) - 3, 'Eb', .14) + tense(L('countdown', 4), SE('countdown') - L('countdown', 4), 'D', .12)
# SOS: low drone up to the count, then SILENCE (only the glints), a hit on "S. O. S.", strings rise under the reveal
ev += tense(S0('sos') + 0.5, L('sos', 3) - S0('sos') - 1.5, 'D', .13) + hit(L('sos', 4) + 0.1, .55)
ev += [dict(t=L('sos', 5), inst=i, pitch=p, dur=SE('sos') - L('sos', 5) + 1.5, vel=v, pan=pn, attack=2.0) for i, p, v, pn in (('contrabass', 'D2', .25, 0), ('cellos', 'D3', .18, -.2), ('violins_trem', 'F5', .12, .3), ('violins_trem', 'A5', .1, -.3))]
# storm: dread, a cheeky Pebble answer on "Pebble's secret treasure", then go
ev += warm(S0('storm') + 0.5, LD('storm', 0) + 0.5, ('D', 'A'), None, .7) + tense(L('storm', 1), L('storm', 4) - L('storm', 1), 'D', .17) + hit(L('storm', 1) + 0.4, .4)
ev += pebble(L('storm', 4) + 0.2, .35) + warm(L('storm', 5), SE('storm') - L('storm', 5), ('D', 'G'), None, .9)
# trek: stars = harp + soft high strings + the theme on flute; the writer found = bowed vibraphone + low hit
ev += pad(S0('trek'), L('trek', 2) - S0('trek'), 'D', .07) + [(S0('trek') + 1 + k * 0.9, 'harp', ['D5', 'A5', 'F#5', 'A5', 'E5', 'A5'][k % 6], 2.0, .14, .2) for k in range(int((L('trek', 2) - S0('trek') - 2) / 0.9))]
ev += theme(L('trek', 1) + 0.5, 'flute', vel=.17, pan=.2) + tense(L('trek', 2), L('trek', 3) - L('trek', 2), 'Bb', .13) + hit(L('trek', 3), .4)
ev += [dict(t=L('trek', 3) + 0.2, inst='vibraphone_bowed', pitch=p, dur=3.0, vel=.2, pan=0, attack=.3) for p in ('D4', 'A4')]
ev += pad(S0('splint') + 0.5, D('splint') - 0.5, 'Bm', .07) + theme(L('splint', 2) + 2, 'cellos', oct_=-1, vel=.2, speed=1.4, pan=-.1)
# mirror: hope on guitar; the last day = strings swell; rescue: the theme BIG on strings + horn at "we see you"
ev += warm(S0('mirror') + 1, L('mirror', 3) - S0('mirror') - 1, ('D', 'G', 'A', 'D')) + tense(L('mirror', 3), SE('mirror') - L('mirror', 3), 'A', .12)
ev += tense(S0('rescue'), L('rescue', 1) - S0('rescue'), 'D', .14)
R1 = L('rescue', 1) + 6.0
ev += theme(R1, 'violins', oct_=0, vel=.4, speed=1.1, att=.15) + theme(R1, 'horn', oct_=-1, vel=.35, speed=1.1, att=.1) + pad(R1, 8, 'D', .16) + pad(R1 + 4, 6, 'G', .14)
ev += [(R1, 'timpani', 'D2', 2.0, .45, 0), (R1, 'sus_cymbal', None, None, .25, 0)]
ev += pebble(L('rescue', 2) + 4.4, .35) + warm(L('rescue', 3), LD('rescue', 3), ('D', 'G', 'A', 'D'), 'harp', .8)
ev += tense(L('rescue', 4), SE('rescue') - L('rescue', 4), 'Bb', .13) + hit(L('rescue', 4) + LD('rescue', 4) - 0.8, .45)
ev += warm(S0('tease') + 0.3, D('tease') + 1.5, ('D', 'G', 'A', 'D'), 'harp', .9)
score = S.room(S.render(ev, dur=TL['total'] + 2.5), size=.7, mix=.28)
mus = score_to_mono(score, SR)[:m.N]; mus = np.pad(mus, (0, m.N - len(mus)))
mus = mus / (np.sqrt(np.mean(mus[np.abs(mus) > 1e-5] ** 2)) + 1e-9) * 0.1
a, b = int((L('sos', 3) - 0.6) * SR), int((L('sos', 4) + 0.1) * SR)        # the SOS count: music fully out (silence is the loudest moment)
mus[a:b] *= np.concatenate([np.linspace(1, 0, int(0.5 * SR)), np.zeros(b - a - int(0.5 * SR))])
m.add('MUS', 0, mus, 0.35)
open(os.path.join(HERE, 'music_credits.txt'), 'w').write('\n'.join(map(str, S.credits(sorted({e[1] if isinstance(e, tuple) else e['inst'] for e in ev})))))
m.MUS *= 0.5; m.SFX *= 0.55; m.BED *= 0.4
r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12); print('bus dB  MUS %.1f  SFX %.1f  BED %.1f' % (r(m.MUS), r(m.SFX), r(m.BED)))
fixes = finalize(m, os.path.join(HERE, 'narration.wav'), os.path.join(HERE, 'mix.wav'), limit_db=-9.0)
print('auto-fixed windows:', len(fixes), 'median dB', np.median([d for _, d in fixes]) if fixes else 0)
scen = lambda t: next((x['id'] for x in TL['scenes'] if x['start'] <= t < x['end']), 'end')
from collections import Counter; print(Counter(scen(t) for t, _ in fixes).most_common(8))
