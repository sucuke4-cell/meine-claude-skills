#!/usr/bin/env python3
"""Is every hit really heard in the finished film? python3 film_hits.py <film or mix> <sounds.json> | <film> 1.12,2.38,4.0
sounds.json = {"events": [[second, kind, loudness], ..]} (only hit, big, block, land, crash, splash count). Level in the 60 ms after the hit against the moment before: under +5 dB nobody hears it as a hit. Exit 1 = some are lost.
Repair: lower music and noise 100 ms before, give the hit a harder first 10 ms, or remove the sound right before it."""
import json, os, subprocess, sys, numpy as np
R = 48000; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vn', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); q = sys.argv[2]
E = [(e[0], e[1]) for e in json.load(open(q))['events'] if e[1] in ('hit', 'big', 'block', 'land', 'crash', 'splash')] if os.path.exists(q) else [(float(t), 'hit') for t in q.split(',')]
def lev(a, b): p = x[max(0, int(a * R)):max(1, int(b * R))]; return 20 * np.log10(np.sqrt((p ** 2).mean()) + 1e-5) if len(p) else -100
bad = 0
for t, k in E:
    j, l = max((lev(t + d, t + d + .06) - lev(t + d - .1, t + d - .03), d) for d in (-.03, -.01, 0, .02, .04)); lost = j < 5; bad += lost; print(f'{t:6.2f} s {k:7s} {j:+5.0f} dB{"  LOST" if lost else ""}')
print(f'{bad} of {len(E)} hits are not heard'); sys.exit(bool(bad))
