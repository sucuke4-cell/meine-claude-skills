#!/usr/bin/env python3
"""Holes in the sound of a film: python3 film_silence.py <film or sound> [more ...] [--db=-55]
Lists every place of half a second or longer in which almost nothing is heard. A pause before a hit is good (0.3 to 1 s), a longer hole or one at the end sounds like a fault. Exit 1 = a hole of 1.5 s or longer, or no sound at all."""
import subprocess, sys, numpy as np
DB = float(next((a[5:] for a in sys.argv if a.startswith('--db=')), -55)); bad = 0; R = 16000; H = R // 20
for f in [a for a in sys.argv[1:] if not a.startswith('--')]:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True); a = np.frombuffer(r.stdout, np.float32)
    if len(a) < R // 2: print(f, 'NO SOUND', r.stderr.decode()[-120:].strip()); bad = 1; continue
    e = 20 * np.log10(np.sqrt((a[:len(a) // H * H].reshape(-1, H) ** 2).mean(1)) + 1e-9); q = np.r_[False, e < DB, False]; k = np.flatnonzero(q[1:] != q[:-1]).reshape(-1, 2) / 20; g = [(s, t - s) for s, t in k if t - s >= .5]; bad |= any(l >= 1.5 for _, l in g)
    print(f"{f}: {len(a) / R:.1f} s, middle {np.median(e):.0f} dB, quiet {(e < DB).mean():.0%}, holes:", ', '.join(f"{s:.1f}s ({l:.1f}s long){' TOO LONG' if l >= 1.5 else ''}" for s, l in g) or 'none')
sys.exit(bad)
