#!/usr/bin/env python3
"""vo_check.py <episode> — every voice line must be about as loud as the others (aboard_full lesson: whispered lines were
10-14 dB quieter and nobody could hear the characters). Runs in build.sh right after make_vo.py."""
import json, os, sys
import numpy as np, soundfile as sf
ep = sys.argv[1]; tl = json.load(open(os.path.join(ep, 'timeline.json'))); rows = []
for k, v in tl['vo'].items():
    if not v.get('file'): continue                      # song / music slots (fries1) have no voice file
    s, sr = sf.read(os.path.join(ep, v['file'])); s = s.mean(1) if s.ndim > 1 else s
    vv = s[np.abs(s) > 0.02 * (np.max(np.abs(s)) + 1e-9)]; rows.append((k, v['spk'], 20 * np.log10(np.sqrt(np.mean(vv ** 2)) + 1e-9)))
med = float(np.median([r[2] for r in rows])); bad = [(k, spk, d) for k, spk, d in rows if d < med - 3]
print(f'VO CHECK {ep}: {len(rows)} lines, median {med:.1f} dB')
for k, spk, d in bad: print(f'  ✗ line "{k}" ({spk}) is {med - d:.1f} dB quieter than the others — use voice_fx.level() after perform()')
print('  RESULT:', 'FIX NEEDED' if bad else 'OK')
