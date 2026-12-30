#!/usr/bin/env python3
"""Can the voice be understood in the finished mix? python3 voice_above_mix.py <film or mix> <voice only.wav>   (both start at the same moment)
Every half second in which somebody speaks: how many dB the voice stands above music and effects. Rule: 6 dB or more. Lists the bad places."""
import subprocess, sys, numpy as np
R = 48000
def au(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
m, v = au(sys.argv[1]), au(sys.argv[2]); n = min(len(m), len(v)); m, v = m[:n], v[:n]; W = R // 2; loud = np.sqrt((v[:n // W * W].reshape(-1, W) ** 2).mean(1)); need = .15 * np.percentile(loud, 95); bad = []; o = []
for k in range(n // W):   # the level of the voice is measured again in each piece, so ducking and compression do not matter
    a, b = m[k * W:k * W + W], v[k * W:k * W + W]
    if loud[k] < need: continue
    s = (a @ b) / (b @ b) * b; d = 10 * np.log10((s @ s) / ((a - s) @ (a - s) + 1e-12) + 1e-12); o.append(d); d < 6 and bad.append(f'{k / 2}s {d:.0f}dB')
print(f'voice above the rest: middle {np.median(o):.1f} dB, worst 5 % {np.percentile(o, 5):.1f} dB, under 6 dB in {len(bad)} of {len(o)} pieces:', ', '.join(bad[:30]))
