#!/usr/bin/env python3
"""sfx_library: the whole library of own game sounds, anime style (recordings + synthesizer). Same names as sfx_kit, so SoundKit.luau and the fight module keep working.

  sfx_library.py list [group]
  sfx_library.py build <lib> <out> [name or group ...]     -> <out>/<group>/<name>_1.wav + .ogg, report.json, complaints
  sfx_library.py luau <out> <file.luau>                    -> Roblox module SoundKit
Recipes: sfx_lib/*.py. Rules and numbers: skills/sfx-designer/references/anime-toene.md"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sfx_kit as K, sfx_anime as A
from sfx_lib import *
ALIAS = {'punch', 'slash', 'slash_big', 'clash', 'draw', 'explosion', 'lightning', 'beam'}      # recipes that live on under their library name
REC = {n: r for n, r in A.REC.items() if n not in ALIAS}
for r in REC.values(): r['group'] = 'combat' if r['name'] == 'finisher' else 'magic' if r['group'] == 'anime' else r['group']

def complaints(y, r, m):
    R = A.R; e = np.sqrt(np.convolve((y ** 2).mean(1), np.ones(480) / 480, 'same')) + 1e-7; q = np.abs(y).max(1); bad = []; fl = r['flags']; loop = 'loop' in fl; late = 'late' in fl or 'air' in fl or r['name'] == 'page_turn'
    if not np.isfinite(y).all(): return ['broken numbers']
    if m['momentary'] < m['goal'] - 1.2: bad.append(f"too quiet {m['momentary']} (goal {m['goal']})")
    if m['peak'] > -1: bad.append(f"peak {m['peak']}")
    if m['mono'] < .35: bad.append(f"mono {m['mono']}")
    if loop:
        if m['seam'] > .12: bad.append(f"seam {m['seam']}")
        z = 20 * np.log10(np.convolve(e, np.ones(4800) / 4800, 'valid')); z.max() - np.median(z) > 9 and r['level'] != 'normal' and bad.append(f'sticks out {z.max() - np.median(z):.0f} dB'); return bad
    h = r['hit']; i = int(h * R); w = e[max(0, i - 2400):i + 7200].max()
    if h > .05 and not late:
        j = max(0, i - 1200); d = 20 * np.log10(e[j + 480:i + 1680] / e[j:i + 1200]).max(); d < 3 and bad.append(f'the hit rises only {d:.0f} dB')
        if h > .12 and w < e.max() * .8: bad.append('something else is louder than the hit')
    elif not late: t = int(np.argmax(q > .12 * q.max())) / R * 1000; t > 22 + h * 1000 and bad.append(f'starts {t:.0f} ms late')
    t = 20 * np.log10(e[-int(.05 * R):-int(.03 * R)].max() / e.max()); t > -26 and not late and bad.append(f'cut off, still {t:.0f} dB at the end')
    ph = A.momentary(np.stack([A.flt(y[:, c], 250, 'hp', 4) for c in (0, 1)], 1)) - m['momentary']; m['phone'] = round(float(ph), 1); ph < -6 and bad.append(f'{-ph:.0f} dB quieter on a phone')
    b = m['bands']; hi = b[3] + b[4]
    if hi < 4 and r['name'] != 'explosion_far' and r['group'] in ('combat', 'magic', 'weapons'): bad.append(f'dull, {hi}% above 2 kHz')
    return bad
def job(a):
    import soundfile as sf, traceback
    try: m = A.make(a); y, _ = sf.read(m['file']); m['fail'] = complaints(y, REC[a[0]], m)
    except Exception as e: m = dict(name=a[0], v=a[1] + 1, group=REC[a[0]]['group'], flags=REC[a[0]]['flags'], what='', fail=['BROKEN ' + traceback.format_exc().strip()[-260:]])
    return m
def main():
    c, a = (sys.argv[1:2] or [''])[0], sys.argv[2:]
    if c == 'list': [print(f"{r['group']:8} {n:16} {r['sec']:4} s {r['level']:7} {r['var']} takes  {r['what']}") for n, r in sorted(REC.items(), key=lambda x: x[1]['group']) if not a or r['group'] in a]; print(len(REC), 'sounds,', sum(r['var'] for r in REC.values()), 'files')
    elif c == 'build':
        from multiprocessing import Pool
        J = [(n, v, a[0], a[1]) for n, r in REC.items() if not a[2:] or n in a[2:] or r['group'] in a[2:] for v in range(r['var'])]; assert J, 'no such sound'; os.makedirs(a[1], exist_ok=True)
        with Pool(os.cpu_count()) as P: L = P.map(job, J, chunksize=1)
        p = f'{a[1]}/report.json'; old = json.load(open(p)) if os.path.exists(p) else []; k = {(r['name'], r['v']) for r in L}; json.dump([r for r in old if (r['name'], r['v']) not in k and r['name'] in REC] + L, open(p, 'w'), indent=0)
        for r in L: r['fail'] and print(f"{r['group']}/{r['name']}_{r['v']}:", '; '.join(r['fail']))
        print(len(L), 'files,', sum(not r['fail'] for r in L), 'without a complaint')
    elif c == 'luau':
        hit = lambda r: 0 if 'air' in r['flags'] and REC[r['name']]['hit'] < .1 else REC[r['name']]['hit']      # a swing swells in 70 ms: that belongs to the sound, never skip it
        K.luau([dict(r, flags=[f for f in r['flags'] if not re.fullmatch(r'at[\d.]+', f)] + ([f'at{hit(r)}'] if hit(r) else [])) for r in json.load(open(f'{a[0]}/report.json'))], a[1])
    else: print(__doc__)
if __name__ == '__main__': main()
