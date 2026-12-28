"""All sounds of the kit, built from real recordings (BigSoundBank, CC0) and laid side by side into ONE file, so that one upload is enough.
  SFX_LIB=<folder with the recordings> python3 tools/sounds.py <out folder> [name part ...]     -> <out>/MoveKit.ogg + <name>.wav, src/MoveKit/Sounds.luau (where each one lies)
Recordings: video-studio/shared/sfx_designer.py fetch <folder> <numbers from sound_words.py and this file>. Needs numpy scipy soundfile, ffmpeg.
A sound starts exactly at its moment: the score only has to start it at the mark."""
import json, os, re, subprocess, sys
os.environ.setdefault('OMP_NUM_THREADS', '1')
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, '../../video-studio/shared')]
import numpy as np, soundfile as sf, sfx_designer as D
from sound_words import *
LIB = os.environ.get('SFX_LIB', 'lib'); GAP = .2; old = D.source
def source(s, lib):  # only the piece that is needed, not the whole recording
    if s.get('gen', 'sample') != 'sample': return old(s, lib)
    p = f"{LIB}/{s['file']}.ogg"; i = sf.info(p); a = int(s.get('start', 0) * i.samplerate); x, r = sf.read(p, start=a, frames=min(int(s['dur'] * i.samplerate), i.frames - a), always_2d=True)
    if r != D.R: x = D.resample_poly(x, D.R // 100, r // 100, axis=0)
    return np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
D.source = source
rush = lambda t, d, g, k=.7: [L('0152', 22, d * 1.5, t, g, S(k), SW((0, 500), (d * .35, 2600), (d, 500)), ENV((0, -26), (d * .35, 0), (d, -34)), W(1.7), fade=[.03, d * .4])]
flame = lambda t, d, g, k=.92: [L('1340', .4, d * k + .2, t, g, S(k), DI(4, .35), LP(3000), ENV((0, -10), (.08, 0), (d * .4, -5), (d, -36)), fade=[.01, d * .4])]
crackle = lambda t, d, g: [L('0987', 5, d * .9 + .2, t, g, S(.9), LP(3700), fade=[.05, d * .3])]
leaves = lambda t, d, g, n=40, k=.8: [L('0671', 12.3, 2.2, t, g, GR(d, n, .1, (.6 * k, 1.2 * k), [[0, 1], [d, .15]]), LP(4000), W(1.6), fade=[.01, d * .4])]
flaps = lambda t, d, g, hz=8, k=.9: [H('1789', .47, .25, t, g, S(k), LP(2600), rep={'times': [t + i / hz * (1 + .07 * ((i * 7) % 3)) for i in range(int(d * hz))], 'speeds': [k, k * 1.12, k * .93, k * 1.05], 'pan': .7}, fade=[.02, .12])]
low = lambda t, d, g=-18, k=1.: [L('2118', 2, d * .7 + .3, t, g, S(.62 * k), LP(420), DI(6, .5), ENV((0, -30), (d * .3, 0), (d, -30)), fade=[.1, .2])]
heart = lambda t, g=-8: thud(t, g, .62, False) + thud(t + .19, g - 4, .7, False)
roar = lambda t, d, g=-6, k=.5: [L('1881', 0, d * k + .1, t, g, S([[0, k * 1.1], [d * .3, k * 1.25], [d, k * .8]]), DI(6, .45), {'op': 'trem', 'f': 21, 'depth': .4}, LP(2800), fade=[.05, d * .4], room=.3)]
T = 1.0  # every sound is built around this second
# name: (length limit, layers, loudness against the others in dB, loop?)
B = {}
def add(name, layers, lv=0, loop=False): B[name] = (flat(layers), lv, loop)
for i, k in enumerate((.95, 1.12, .84)): add(f'cast{i + 1}', swish(T - .02, -10, k) + rush(T, .35, -14, .9 * k) + [H('0573', 9.3, .5, T, -15, S(1.2 * k), LP(3200), fade=[.02, .2])], -9)
add('cast_big', rush(T, .7, -8, .6) + swish(T, -9, .62) + swish(T + .07, -12, .8) + low(T, .8, -17), -5)
add('fire_start', flame(T, .8, -6, .95) + crackle(T, .8, -14) + rush(T, .6, -14, .6), -6); add('fire_hit', boom(T, -3) + thud(T, -8, .7, False) + flame(T, 1.3, -8, .8) + gust(T + .02, 1., -12) + rubble(T + .08, 1.1, -20) + crackle(T + .2, 1.2, -18), 0)
add('fire_break', flame(T, .5, -8, 1.05) + crackle(T, .7, -11), -10); add('fire_loop', crackle(T, 3.2, -10) + [L('1341', 1, 3, T, -17, S(.85), LP(1500))], -13, True)
add('water_start', pour(T, .9, -9) + bubbles(T, .7, -16) + splish(T, -13, .9), -7); add('water_hit', splash(T, -5, .9) + splash(T, -6, 1.1, False) + thud(T, -9, .8, False) + pour(T + .1, 1.1, -13), -1)
add('water_break', splash(T, -8, 1.05, False) + drops(T + .25, 4, -20), -7); add('water_loop', [L('0219', 24, 3.0, T, -10, S(.92), LP(2600)), L('0192', 3, 2.6, T, -14, S(.8), LP(2200))], -14, True); add('wave', rainwall(T, 2.4, -8, .55) + low(T, 2.4, -14) + pour(T + 1.3, 1.1, -14), -2)
add('stone_start', groan(T, .8, -15, .55) + rubble(T, .9, -12, .75, 34) + stone(T, -10, .55) + low(T, .9, -15), -4); add('stone_hit', thud(T, -5, .6) + stone(T, -5, .5) + boom(T, -14) + rubble(T + .06, 1.1, -14), 0)
add('stone_break', stone(T, -8, .7) + rubble(T, .9, -10, .9, 36), -6); add('quake', low(T, 1.6, -9) + rubble(T, 1.5, -13, .5, 40) + groan(T, 1.4, -17, .45), -5)
add('ice_start', icegrow(T, .7, -9, 40) + ice(T + .02, -14, .75) + rush(T, .5, -18, .9), -6); add('ice_hit', ice(T, -3, .55) + wood(T, -10, .9) + thud(T, -7, .7, False) + shards(T + .03, .9, -15), -2); add('ice_break', ice(T, -9, .7) + shards(T, .8, -10, 30), -6)
add('light_start', sing(T, .9, -14, .6, 1.05) + shimmer(T, .8, -17) + rush(T, .6, -17, 1.1), -9); add('light_hit', firework(T, -8, .7) + glint(T, -17, .5) + shimmer(T, 1.1, -14) + thud(T, -11, .75, False), -2); add('light_break', shards(T, .6, -14, 16, 1.) + pearl(T, -16, .8) + pearl(T + .09, -19, .95), -11)
add('metal_start', chain(T, -9, .8, .9) + groan(T, .6, -17, .8), -7); add('metal_hit', clank(T, -7, .42) + thud(T, -6, .55) + chain(T + .04, -13, .7) + stone(T, -12, .6), -1); add('metal_break', clank(T, -11, .6) + coins(T, .5, -16, 14), -10)
add('wood_start', creak(T, .7, -13, .7) + planks(T, .6, -14), -6); add('wood_hit', wood(T, -6, .55) + thud(T, -7, .65) + planks(T + .03, .8, -14), -2); add('wood_break', wood(T, -9, .72) + planks(T, .8, -11, 26), -6)
add('leaf_start', leaves(T, .8, -8) + rush(T, .6, -15, 1.), -10); add('leaf_hit', leaves(T, .7, -8, 56) + thud(T, -11, .8, False) + swish(T, -13, .9), -6); add('leaf_break', leaves(T, .9, -10, 34, .95), -13); add('paper_loop', leaves(T, 3., -8, 110, .8), -15, True)
add('shadow_start', mist(T, 1.1, -8) + suck(T, .6, -17, .8) + low(T, 1., -13), -5); add('shadow_hit', thud(T, -6, .48) + boom(T, -11) + mist(T, 1.2, -9) + claw(T, -15, .6), -1); add('shadow_break', mist(T, .9, -9) + claw(T, -18, .8), -9); add('shadow_loop', low(T, 3.4, -8, .9) + mist(T, 3.2, -14), -13, True)
add('storm_start', arc(T, .7, -10) + zap(T, -14, 1.) + rush(T, .5, -16, 1.1), -6); add('storm_hit', zap(T, -7, .95) + thunder(T + .01, -5, 1.2) + thud(T, -10, .6, False), 0); add('storm_break', zap(T, -10, 1.05, 0, 2) + zap(T + .08, -14, 1.2, 0, 1), -9); add('storm_loop', arc(T, 3.4, -9, .75, 11), -15, True)
add('slime_start', gurgle(T, .9, -8, .7) + bubbles(T, .8, -13, 24, (.4, .8)), -8); add('slime_hit', gum(T, -5, .6) + splash(T, -11, .75, False) + thud(T, -10, .65, False) + bubbles(T + .1, .7, -18), -3); add('slime_break', gum(T, -9, .85) + drops(T + .1, 3, -20), -10); add('bubble_loop', bubbles(T, 3.2, -8, 60, (.4, .95)), -15, True)
add('wind_loop', [L('0152', 21.5, 3.6, T, -10, S(.95), SW((0, 900), (1.6, 1900), (3.3, 900)), W(1.7))], -13, True); add('wind_hit', gust(T, 1.1, -6) + rush(T, .7, -11, .6), -5); add('spin', spin(T, 1.2, -8, 4, 1.05), -7)
add('charge', suck(T, .9, -9) + sing(T, .9, -17, .5, 1.1) + low(T, .9, -15), -5); add('fall', [L('0152', 21.5, 1.6, T, -8, S([[0, 1.7], [.75, .9]]), SW((0, 700), (.7, 3000)), ENV((0, -30), (.5, -6), (.74, 0), (.8, -20)), fade=[.05, .04])] + low(T, .8, -14), -7)
add('ray', boom(T, -9) + arc(T, 1., -11, .8, 24) + gust(T, 1.2, -9) + low(T, 1.2, -11), -1); add('ray_loop', arc(T, 3.4, -11, .62, 26) + low(T, 3.4, -10) + [L('0152', 22, 4, T, -14, S(1.1), DI(5), LP(2200))], -7, True); add('breath_loop', [L('0152', 22, 4.2, T, -8, S(1.15), DI(7, .4), LP(2400)), L('1342', .3, 3, T, -15, S(.9), LP(1800))], -7, True)
for i, k in enumerate((1.0, 1.16, .88)): add(f'slash{i + 1}', swish(T - .05, -8, 1.1 * k) + ribbon(T, -9, .9 * k) + [H('2576', .44, .4, T, -14, S(.9 * k), LP(4400), fade=[.004, .2])], -6)
add('slash_big', ribbon(T, -6, .55) + swish(T - .05, -7, .6) + boom(T, -12) + gust(T, .8, -12) + claw(T, -12, .7), 0); add('shot', rush(T, .45, -8, 1.2) + swish(T, -11, 1.2), -8); add('shot_big', rush(T, .9, -6, .65) + low(T, .9, -12) + swish(T + .05, -11, .6), -4)
add('chain', chain(T, -6, .7, 1.2) + swish(T, -12, .9), -4); add('chain_tight', chain(T, -6, .55, .7) + clank(T, -9, .5) + groan(T, .5, -15, .7), -4); add('rope', ribbon(T, -8, .6) + creak(T + .05, .6, -14, .7) + swish(T, -10, .8), -6); add('umbrella', snap(T, -6, .75) + ribbon(T, -12, .7) + gust(T, .6, -15), -4)
add('coins', coins(T, 1.1, -9, 40, (.8, 1.2)) + clank(T, -19, .8), -8); add('coins_big', coins(T, 1.8, -5, 90, (.6, 1.1)) + rubble(T, 1.5, -17) + thud(T, -11, .6, False), -4)
add('roar', roar(T, 1.4, -5, .52) + roar(T + .02, 1.4, -10, .36) + low(T, 1.4, -12) + gust(T, 1., -16), 0); add('growl', roar(T, 1., -7, .42) + low(T, 1., -14), -6); add('bite', wood(T, -8, .8) + thud(T, -7, .7, False) + claw(T, -10, .75) + gum(T, -12, .6), -1)
add('dig', stone(T, -9, .7) + rubble(T, 1.2, -9, .8, 50) + groan(T, .9, -15, .6), -6); add('rumble_loop', low(T, 3.4, -8) + rubble(T, 3.2, -11, .7, 90)[0:1], -9, True)
add('giant_step', thud(T, -3, .42) + stone(T, -10, .42) + boom(T, -12) + rubble(T + .08, .8, -19), 0); add('giant_rise', groan(T, 1.6, -9, .42) + low(T, 1.8, -9) + rubble(T, 1.6, -12, .6, 60), -2)
add('blink', suck(T - .02, .2, -13, 1.2) + mist(T, .7, -9) + swish(T, -9, 1.25) + glint(T + .05, -22, .8), -6); add('freeze', icegrow(T, .5, -8, 50, .9) + ice(T + .28, -8, .7) + rush(T, .5, -14, .8), -4); add('grab', gum(T, -9, .6) + thud(T, -9, .7, False) + ribbon(T, -14, .6), -5)
add('eye', low(T, 1.4, -9, .8) + sing(T, 1.2, -13, .38, .5) + groan(T, .9, -17, .5), -4); add('tick', barrel(T, -14, 1.3) + glint(T, -26, .9), -13); add('drain', suck(T, 1.1, -8) + gurgle(T + .2, 1.1, -10, .55) + bubbles(T + .3, .9, -17), -3); add('flock', flaps(T, 1.6, -7, 11, .95) + leaves(T, 1.4, -17), -8); add('flock_loop', flaps(T, 3.4, -8, 12, .9), -14, True)
add('whirl_loop', [L('0152', 21.5, 3.6, T, -8, S(.8), {'op': 'trem', 'f': 1.7, 'depth': .4}, SW((0, 700), (1.7, 1900), (3.4, 700)), W(1.8))] + low(T, 3.4, -12), -8, True); add('gate', suck(T, .8, -10, .7) + sing(T, 1.2, -16, .4, .7) + low(T, 1.4, -9) + mist(T + .3, 1., -14), -4); add('star_burst', suck(T - .02, .1, -20) + boom(T, -4) + firework(T, -9, .5) + gust(T + .02, 1.4, -8) + low(T, 1.6, -10), 1)
for i in range(5): add(f'harp{i + 1}', kal(T, i, -9) + box(T + .004, i, -19) + zap(T, -20, 1.2), -9)
add('heal', shimmer(T, 1.2, -13, .5) + pearl(T, -14, .7) + pearl(T + .12, -15, .84) + pearl(T + .24, -16, 1.05) + rush(T, .8, -20, 1.), -10); add('body_fall', thud(T, -7, .85, False) + [H('0573', 9.3, .4, T, -11, S(.9), LP(2600), fade=[.01, .2])] + snow(T + .02, -12, .8), -7); add('hurt', thud(T, -6, .95, False) + ribbon(T, -14, 1.1), -8)
add('snap', pop(T, -8, .7) + wood(T, -12, 1.1), -8); add('book', leaves(T, .9, -8, 46, .7) + barrel(T, -13, .8) + ribbon(T, -14, .8), -7); add('pillar', groan(T, .7, -13, .5) + stone(T, -8, .55) + rubble(T, .8, -12) + low(T, .9, -13), -3); add('pour_big', rainwall(T, 1.8, -7, .4) + splash(T + .25, -9, .85) + gurgle(T, 1.2, -14), -2)


def render(job):
    n, (LL, lv, loop) = job; N = D.N(T + 8); d, w = np.zeros((N, 2)), np.zeros((N, 2))
    for l in LL: l.setdefault('sound', n)
    for l in D.spread(LL):
        y, i = D.layer(l, LIB); y = y[max(0, -i):]; i = max(0, i); y = y[:max(0, N - i)]; d[i:i + len(y)] += y; w[i:i + len(y)] += y * (0 if loop else l.get('room', .12))
    q = D.room(1.1, 3600, 3); d = d + np.stack([D.fftconvolve(w[:, c], q[:, c])[:N] for c in (0, 1)], 1); d = D.flt(d, 34, 'hp')
    d = d + .45 * D.flt(np.tanh(D.flt(d, 170, 'lp') * 4) / 4, 180, 'hp')  # what a phone cannot play gets a voice a phone can play
    y = d.mean(1)[D.N(T - .004):]
    for _ in range(7):  # too sharp for the ear: softer
        F = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / D.R); s = F.sum() + 1e-12
        if F[(f >= 2500) & (f < 6000)].sum() / s < .2 and F[f >= 6000].sum() / s < .08: break
        y = np.fft.irfft(np.fft.rfft(y) / (1 + .28 / (1 + (2300 / np.maximum(f, 1)) ** 6)), len(y))
    for _ in range(9):  # too much deep bass eats the loudness and a phone plays none of it: less of it, until enough is left for a small speaker
        F = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / D.R)
        if F[(f >= 260) & (f < 3200)].sum() / (F.sum() + 1e-12) > .45: break
        y = np.fft.irfft(np.fft.rfft(y) / (1 + .3 / (1 + (np.maximum(f, 1) / 210) ** 5)), len(y))
    if loop:  # the end runs into the start
        a, m, j = D.N(.35), D.N(2.6), D.N(.4); y = y[a:a + m + j]; k = np.linspace(0, 1, j); y[:j] = y[:j] * np.sqrt(k) + y[m:m + j] * np.sqrt(1 - k); y = y[:m]
        e = np.sqrt(np.convolve(y ** 2, np.ones(9600) / 9600, 'same')) + 1e-6; y = y * (np.median(e) / e) ** .5
    else:
        q = 20 * np.log10(D.rms(np.stack([y, y], 1), 960) + 1e-7); e = np.nonzero(q > max(q.max() - 40, -62))[0]; y = y[:min(len(y), int(e[-1] + .06 * D.R), D.N(2.6))].copy()
        a, b = D.N(.003), min(len(y) // 3, D.N(.22)); y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b) ** 1.5
    s2 = np.stack([y, y], 1); r = 20 * np.log10(D.rms(s2, 4800).max() + 1e-9); g = min(10 ** ((-13 - r) / 20), .92 / np.abs(y).max()); y = y * g
    y = np.where(np.abs(y) > .75, np.sign(y) * (.75 + .17 * np.tanh((np.abs(y) - .75) / .17)), y)
    F = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / D.R); p = 100 * F[(f >= 260) & (f < 3200)].sum() / F.sum(); r = 20 * np.log10(D.rms(np.stack([y, y], 1), 4800).max() + 1e-9)
    at = np.argmax(D.rms(np.stack([y, y], 1), 960)) / D.R
    return n, y, round(10 ** ((lv + (-13 - r)) / 20), 3), loop, (len(y) / D.R, r, p, at)


if __name__ == '__main__':
    out = sys.argv[1]; pick = sys.argv[2:]; os.makedirs(out, exist_ok=True); jobs = [(n, b) for n, b in B.items() if not pick or any(p in n for p in pick)]
    with Pool(4) as p: done = p.map(render, jobs, chunksize=1)
    for n, y, v, loop, m in done: sf.write(f'{out}/{n}.wav', y.astype('f4'), D.R, subtype='PCM_16')
    weak = [f'{n}: phone hears {m[2]:.0f} %' for n, y, v, l, m in done if m[2] < 35] + [f'{n}: loudest only after {m[3]:.2f} s' for n, y, v, l, m in done if ('_hit' in n or n in ('bite', 'giant_step', 'hurt', 'snap')) and m[3] > .16]
    print(len(done), 'sounds', round(sum(m[0] for *_, m in done)), 's;', 'weak: ' + '; '.join(weak) if weak else 'all heard on a phone, all hits on time')
    if pick: sys.exit()
    parts, at, rows = [np.zeros(D.N(.1))], .1, []
    for n, y, v, loop, m in done: rows.append(f'\t{n} = {{ {at:.3f}, {len(y) / D.R:.3f}, {v:.3f}{", true" if loop else ""} }},'); parts += [y, np.zeros(D.N(GAP))]; at += len(y) / D.R + D.N(GAP) / D.R
    y = np.concatenate(parts); sf.write(f'{out}/_all.wav', y.astype('f4'), D.R, subtype='PCM_16'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{out}/_all.wav', '-c:a', 'libvorbis', '-q:a', '6', f'{out}/MoveKit.ogg'], check=True); os.remove(f'{out}/_all.wav')
    path = os.path.join(ROOT, 'src/MoveKit/Sounds.luau'); was = re.search(r'id = "(.*?)"', open(path).read()).group(1) if os.path.exists(path) else ''
    open(path, 'w').write('-- Made by tools/sounds.py. One file holds every sound: { starts at second, length, volume, loop? }. Put the id of the uploaded MoveKit.ogg into `id`; empty = silent.\n'
        '-- Recordings: BigSoundBank.com by Joseph Sardin, CC0.\nlocal list: { [string]: { any } } = {\n' + '\n'.join(rows) + f'\n}}\nreturn {{ id = "{was}", list = list }}\n')
    print(f'MoveKit.ogg {len(y) / D.R:.0f} s, {os.path.getsize(out + "/MoveKit.ogg") // 1024} KB')
