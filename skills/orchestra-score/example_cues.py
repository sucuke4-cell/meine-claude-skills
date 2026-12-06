import sys, numpy as np, soundfile as sf
sys.path.insert(0, '/root/lemo-opuscar')
from core.audio import sampler as S
S.seed(7); SR = 48000
def norm(x, db=-16):
    r = np.sqrt(np.mean(x**2)) + 1e-9; x = x * 10**(db/20) / r; return x / max(1, np.abs(x).max() / 0.95)
# 1 HORROR (scare1b, ~32 s): low drone, creeping high tremolo cluster, heartbeat timpani, silence, stinger
ev = [(0, 'contrabass', 'D2', 30, .45, -.2, ), (0, 'cellos', 'D3', 30, .30, .2), (6, 'cellos', 'Eb3', 22, .22, -.3)]
ev += [dict(t=4 + i*0.7, inst='violins_trem', pitch=p, dur=20 - i*0.7, vel=.18 + i*.03, pan=.3 - i*.2, attack=4) for i, p in enumerate(['A5', 'Bb5', 'D6'])]
for k in range(10): t = 10 + k*1.15 - k*k*0.02; ev += [(t, 'timpani', 'D3', .4, .32 + k*.03, 0), (t + .28, 'timpani', 'D3', .3, .22 + k*.02, 0)]
ev += [dict(t=4.5 + 3*i, inst='violins_pizz', pitch=p, dur=1, vel=.25, pan=-.5 + .3*i) for i, p in enumerate(['D5', 'Eb5', 'D5', 'A4'])]
h = S.render(ev, dur=32)
h[int(25.0*SR):int(27.2*SR)] *= 0.0                                   # the silence before the scare
st = S.render([(27.2, 'gong', None, None, .9, 0), (27.2, 'bass_drum', None, None, .9, 0), (27.2, 'trombone', 'D2', 2.5, .8, -.2), (27.2, 'horn', 'Eb3', 2.5, .7, .2), (27.2, 'violins_trem', 'Eb6', 2.5, .6, .3)], dur=32)
h = h + st; h[:int(25*SR)] *= np.linspace(0, 1, int(25*SR))[:, None] ** 0.5
h = S.room(h, size=.75, mix=.3); sf.write('1_horror.wav', norm(h), SR)
# 2 HEART (~28 s): string pad + solo violin melody + pizz bass, D major, warm/bittersweet
chords = [['D3','A3','F#4'], ['B2','F#3','D4'], ['G2','D3','B3'], ['A2','E3','C#4'], ['D3','A3','F#4'], ['B2','F#3','D4'], ['G2','D3','B3'], ['A2','A3','E4']]
ev = []
for i, c in enumerate(chords):
    t = i * 3.4
    ev += [dict(t=t, inst='cellos', pitch=c[0], dur=3.6, vel=.35, pan=-.3, attack=.6), dict(t=t, inst='violas', pitch=c[1], dur=3.6, vel=.28, pan=.1, attack=.6),
           dict(t=t, inst='violins', pitch=c[2], dur=3.6, vel=.26, pan=.35, attack=.8), (t, 'contrabass_pizz', c[0].replace('3','2').replace('2','2'), 1.5, .4, 0)]
mel = [('A4',1.7),('F#5',1.7),('E5',1.0),('D5',.7),('B4',1.7),('D5',1.0),('G5',2.4),('F#5',1.0),('E5',2.4),('A4',1.7),('F#5',1.7),('A5',1.7),('B5',1.7),('G5',2.0),('F#5',1.4),('E5',1.7),('D5',3.4)]
t = 3.4
for p, d in mel: ev.append(dict(t=t, inst='violin', pitch=p, dur=d * 1.05, vel=.5, pan=0, attack=.12)); t += d
he = S.room(S.render(ev, dur=29), size=.7, mix=.28); sf.write('2_gefuehl.wav', norm(he), SR)
# 3 ADVENTURE (~22 s): spiccato ostinato, brass motif, timpani, build to a hit
ev = []
for b in range(44):
    t = b * 0.42; ev.append((t, 'cellos_spic', ['D3','D3','A3','D3'][b % 4], .2, .55 + (b > 24) * .15, -.2))
    if b % 2 == 0: ev.append((t, 'violins_spic', ['D5','F5','A5','F5'][(b // 2) % 4], .2, .4, .3))
    if b % 8 == 0: ev += [(t, 'timpani', 'D3', .5, .6, 0)]
for i, (p, d, tt) in enumerate([('D4', 1.2, 3.36), ('A4', .8, 4.6), ('C5', .8, 5.4), ('D5', 2.2, 6.3), ('F4', 1.2, 10.1), ('E4', .8, 11.3), ('C4', .8, 12.1), ('D4', 2.4, 13.0)]):
    ev += [(tt, 'horn', p, d, .7, -.2), (tt, 'trombone', p.replace('4','3').replace('5','4'), d, .55, .2)]
ev += [(16.8, 'snare', 'roll', 1.6, .5, 0), (18.5, 'bass_drum', None, None, .9, 0), (18.5, 'crash', None, None, .7, 0), (18.5, 'trumpet', 'D5', 2.5, .8, 0), (18.5, 'horn', 'A4', 2.5, .75, -.3), (18.5, 'trombone', 'D3', 2.5, .75, .3), (18.5, 'tuba', 'D2', 2.5, .7, 0)]
ad = S.room(S.render(ev, dur=22), size=.6, mix=.22); sf.write('3_abenteuer.wav', norm(ad), SR)
print(S.credits(['contrabass','cellos','violins_trem','timpani','violins_pizz','gong','bass_drum','trombone','horn','violas','violin','contrabass_pizz','cellos_spic','violins_spic','snare','crash','trumpet','tuba']))
