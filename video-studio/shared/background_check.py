#!/usr/bin/env python3
"""background_check.py <video.mp4 | stills folder> — measures how EMPTY the backgrounds look (user feedback 2026-11-30: "the river story has no background again").
For every second: the upper 55 % of the frame (where the background is), share of flat pixels (almost no detail/gradient).
FAIL when more than 15 % of the seconds have a mostly flat background (> 70 % flat). Lists those seconds."""
import subprocess, sys, numpy as np
vid = sys.argv[1]; W, H = 216, 384
import os
if os.path.isdir(vid):   # rook04 (2026-12-08): check the STILLS folder before the full render (45 % flat was only found after 35 min of rendering)
    from PIL import Image; files = sorted(f for f in os.listdir(vid) if f.endswith('.jpg'))
    fr = np.stack([np.asarray(Image.open(os.path.join(vid, f)).convert('L').resize((W, H)), np.float32) for f in files])
else:
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', vid, '-vf', f'fps=1,scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
bad = []
for i, f in enumerate(fr):
    top = f[int(H * 0.05):int(H * 0.55)]
    gx = np.abs(np.diff(top, axis=1))[:-1, :]; gy = np.abs(np.diff(top, axis=0))[:, :-1]; g = gx + gy
    flat = float((g < 2.5).mean())
    if flat > 0.70: bad.append((i, flat))
share = len(bad) / max(1, len(fr))
print(f"BACKGROUND {vid}: {len(bad)}/{len(fr)} seconds with an empty-looking background ({share:.0%})")
if bad: print("  seconds:", ", ".join(f"{i}s ({f:.0%} flat)" for i, f in bad[:20]))
print("  RESULT:", "FIX NEEDED — add set dressing / life / sky detail behind the action (mood-skies, big-worlds, living-worlds)" if share > 0.15 else "OK")
# optional: python3 background_check.py <video.mp4> <timeline.json>  -> flat seconds per scene (find WHICH sets need detail, ep.3 2026-12-05)
if os.path.isdir(vid):
    print('  stills:', ' '.join(f'{files[i][:-4]}:{f:.0%}' for i, f in bad)); sys.exit(1 if share > 0.15 else 0)
if len(sys.argv) > 2 and bad:
    import json, collections
    tl = json.load(open(sys.argv[2])); sc = lambda t: next((s['id'] for s in tl['scenes'] if s['start'] <= t < s['end']), 'end')
    cnt = collections.Counter(sc(i) for i, _ in bad); tot = collections.Counter(sc(i) for i in range(len(fr)))
    print("  per scene:", ", ".join(f"{k} {cnt[k]}/{tot[k]}" for k in tot if cnt[k]))
    # day cards (first 2 s of a scene with a card) and the tail are black on purpose -> real result without them
    card = lambda i: any(s.get('card') and s['start'] <= i < s['start']+2.0 for s in tl['scenes']) or i >= tl['total']
    real = [i for i, _ in bad if not card(i)]; n = sum(1 for i in range(len(fr)) if not card(i))
    print(f"  without day cards/tail: {len(real)}/{n} ({len(real)/max(1,n):.0%}) ->", "OK" if len(real)/max(1,n) <= 0.15 else "FIX NEEDED")
