#!/usr/bin/env python3
"""What is in a folder of sounds? One line per file, so that 800 sounds need no listening.
  python3 sound_scan.py <folder> [out.json]
length, loudest moment, middle frequency (Hz), share a phone can play (over 200 Hz), silence at the front, clipping, start of every event as time(dB below the loudest), and any author or copyright tag."""
import collections, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
R = 48000
def one(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-t', '120', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True); a = np.frombuffer(r.stdout, np.float32); d = dict(file=os.path.relpath(f, sys.argv[1]), sec=round(len(a) / R, 2))
    p = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', f], capture_output=True, text=True).stdout or '{}'); tags = dict(p.get('format', {}).get('tags', {})); [tags.update(s.get('tags', {})) for s in p.get('streams', [])]
    d['tags'] = {k: v for k, v in tags.items() if k.lower() in ('artist', 'title', 'album', 'copyright', 'comment')}
    if len(a) < 960 or not np.abs(a).max() > 1e-4: return dict(d, bad='silent or unreadable')
    c = np.concatenate([[0], np.cumsum(a.astype(float) ** 2)]); e = np.sqrt((c[960::240] - c[:-960:240]).clip(0) / 960); L = 20 * np.log10(e / e.max() + 1e-6); on = []; last = -99; i = 0
    while i < len(L):   # an event: rises over -16 dB after it was 9 dB lower a moment ago
        if L[i] > -16 and i - last > 16 and (i < 4 or L[max(0, i - 24):i - 3].min() < L[i] - 9): j = i + int(np.argmax(L[i:i + 24])); on.append((round(i * .005, 2), round(float(L[j])))); last = i = j
        i += 1
    F = np.abs(np.fft.rfft(a[:R * 20])) ** 2; q = np.fft.rfftfreq(min(len(a), R * 20), 1 / R)
    return dict(d, loudest=round(float(e.argmax() * .005), 2), hz=int((F * q).sum() / F.sum()), phone=round(float(F[q > 200].sum() / F.sum()), 2), front=round(float(np.argmax(np.abs(a) > .02 * np.abs(a).max()) / R), 3), clip=round(float((np.abs(a) >= .999).mean() * 100), 2), events=on)
if __name__ == '__main__':
    fs = sorted(os.path.join(d, f) for d, _, x in os.walk(sys.argv[1]) for f in x if f.lower().endswith(('.ogg', '.wav', '.mp3', '.flac', '.m4a')))
    with ThreadPoolExecutor(4) as p: Q = list(p.map(one, fs))
    for r in Q: print(r['file'], f"{r['sec']}s", r.get('bad') or f"max@{r['loudest']} {r['hz']}Hz phone {r['phone']:.0%} front {r['front']}s" + (f" CLIPPED {r['clip']}%" if r['clip'] > 1 else '') + '  ' + ' '.join(f'{a}({b})' for a, b in r['events'][:8]), r['tags'] or '')
    ok = [r for r in Q if 'hz' in r]; print(f"{len(Q)} sounds, {sum(r['sec'] for r in Q) / 60:.1f} min, {len(Q) - len(ok)} bad, {sum(r['clip'] > 1 for r in ok)} clipped, {sum(r['front'] > .1 for r in ok)} start late, {sum(r['phone'] < .2 for r in ok)} too deep for a phone, {sum(bool(r['tags']) for r in Q)} with author tags")
    if len(sys.argv) > 2: json.dump(Q, open(sys.argv[2], 'w'), indent=0)
