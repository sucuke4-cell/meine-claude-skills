#!/usr/bin/env python3
"""Cuts a film out of moves: every shot has its own moving camera, the sounds of the kit lie under it, heard from that camera.
  python3 tools/cut.py film.json <folder with Move.json from tools/film.py> <folder of tools/sounds.py> out.mp4 [--still] [--size 1280x720] [--fps 30] [--only 3,4] [--blur 1] [--keep folder]
film.json = {"shots": [{"move": "OldKing", "from": 0.3, "to": 3.1, "speed": 1, "text": "Old King", "cam": [[0, x,y,z, tx,ty,tz, fov], [1, ...]], "shake": 1}]}
cam = keys along the shot (first number 0..1): place, what it looks at, angle. Between the keys it glides, near a heavy blow it shakes by itself.
--still = only one sheet with four pictures of every shot: look at it BEFORE the long run. Finished shots stay in --keep and are not made twice."""
import hashlib, json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[1:]
def opt(n, d=None, flag=False):
    if n not in a: return d
    i = a.index(n); v = True if flag else a[i + 1]; del a[i:i + (1 if flag else 2)]; return v
still, size, fps, only, blur, keep = opt('--still', False, True), opt('--size', '1280x720'), int(opt('--fps', 30)), opt('--only'), opt('--blur', '1'), opt('--keep'); film, moves, sounds, out = a[:4]
W, H = map(int, size.split('x')); F = json.load(open(film)); shots = F['shots']; keep = keep or os.path.splitext(out)[0] + '_shots'; os.makedirs(keep, exist_ok=True)
HEAVY = {'giant_step': 1, 'quake': .7, 'stone_hit': .6, 'star_burst': 1, 'fire_hit': .6, 'water_hit': .6, 'metal_hit': .5, 'light_break': .5, 'ice_break': .5, 'giant_rise': .5, 'storm_hit': .7, 'bite': .6}
def path(keys, u):  # smooth way through the keys (Catmull-Rom), soft at both ends
    K = np.array(keys, float); u = u * u * (3 - 2 * u) * .55 + u * .45; i = int(np.clip(np.searchsorted(K[:, 0], u, 'right') - 1, 0, len(K) - 2)); k = (u - K[i, 0]) / max(1e-6, K[i + 1, 0] - K[i, 0])
    p0, p1, p2, p3 = K[max(0, i - 1), 1:], K[i, 1:], K[i + 1, 1:], K[min(len(K) - 1, i + 2), 1:]
    return .5 * (2 * p1 + (p2 - p0) * k + (2 * p0 - 5 * p1 + 4 * p2 - p3) * k * k + (3 * p1 - p0 - 3 * p2 + p3) * k ** 3)
def views(s, rate):
    J = json.load(open(f"{moves}/{s['move']}.json")); hits = [(n[1], HEAVY[n[0]]) for n in J['sounds'] if n[0] in HEAVY]; v, L = s.get('speed', 1), s['to'] - s['from']; n = round(L / v * rate); r = []
    for i in range(n):
        u = i / max(1, n - 1); t = s['from'] + i / rate * v; p = path(s['cam'], u); far = np.linalg.norm(p[:3] - p[3:6]); q = sum(k * math.exp(-(t - h) * 7) for h, k in hits if 0 <= t - h < 1.2); q = min(q, 1.6) * s.get('shake', 1) * .012 * far
        w = [math.sin(t * 61 + 1) + .5 * math.sin(t * 97), math.sin(t * 73 + 2) + .5 * math.sin(t * 113)]; b = .0022 * far; f = [math.sin(t * 1.3 + s['from']) + .5 * math.sin(t * 2.9), math.sin(t * 1.7 + 2) + .5 * math.sin(t * 2.3)]  # hand of the cameraman
        c = p[:3] + np.array([b * f[0], b * f[1], 0]); c[1] = max(.7, c[1]); g = p[3:6] + np.array([q * w[0] + b * f[1], q * w[1] + b * f[0], q * w[0] * .6]); r.append(dict(t=round(t, 4), v=[*map(lambda x: round(float(x), 4), [*c, *g, p[6] if len(p) > 6 else 60, 0, .004 * f[0] + q * .012 * w[1]])]))
    return r
def frame(v):  # camera as Roblox writes it: place, then rows of right, up, back
    e, g = np.array(v[:3]), np.array(v[3:6]); b = e - g; b /= np.linalg.norm(b); r = np.cross([0, 1, 0], b); r /= np.linalg.norm(r); u = np.cross(b, r); return [*e, r[0], u[0], b[0], r[1], u[1], b[1], r[2], u[2], b[2]]
def shot(i):
    s = shots[i]; V = views(s, fps); tag = hashlib.md5(json.dumps([V, size, blur, os.path.getmtime(f"{moves}/{s['move']}.json"), s.get('text'), still]).encode()).hexdigest()[:8]; to = f'{keep}/{i:02d}_{tag}'; q = f'w={W}&h={H}&look=film&mb={blur}'
    if still: V = [V[int(k * (len(V) - 1))] for k in (.02, .35, .65, .98)]; q += '&col=4&fast=1'
    end = to + ('.jpg' if still else '.mp4')
    if os.path.exists(end): return end
    json.dump(V, open(to + '.json', 'w')); r = subprocess.run(['node', f'{HERE}/film/render.mjs', f"{moves}/{s['move']}.json", f'{HERE}/../../vfx-kit/textures', to + '.jpg' if still else to, to + '.json', q], capture_output=True, text=True)
    if r.returncode or 'ERROR' in r.stdout: sys.exit(f"{s['move']}: {r.stdout[-400:]} {r.stderr[-600:]}")
    if not still:
        L = len(V) / fps; k = H / 720; t = s.get('text'); font = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
        d = f",drawtext=fontfile={font}:text='{t}':fontsize={int(34 * k)}:fontcolor=white:borderw={int(3 * k)}:bordercolor=black@0.55:x={int(46 * k)}:y=h-{int(78 * k)}:alpha='min(1,min(t/0.25,({L:.2f}-t)/0.25))'" if t else ''
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', to + '/f%04d.jpg', '-vf', 'format=yuv420p' + d, '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', end], check=True)
        for f in os.listdir(to): os.remove(f'{to}/{f}')
        os.rmdir(to)
    print(s['move'], len(V), 'frames', flush=True); return end
want = [int(x) for x in only.split(',')] if only else range(len(shots))
with ThreadPoolExecutor(4) as ex: files = list(ex.map(shot, want))
if still: subprocess.run(['montage', *files, '-tile', '1x', '-geometry', '+2+2', out], check=True); sys.exit()
if only: sys.exit()
json.dump({str(i): [frame(q['v']) for q in views(s, 30)] for i, s in enumerate(shots)}, open(f'{keep}/cams.json', 'w')); open(f'{keep}/list.txt', 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in files))
subprocess.run([sys.executable, '-B', f'{HERE}/track.py', sounds, f'{keep}/track.wav', *[f"{moves}/{s['move']}.json@{s['from']}:{s['to']}:{sum(round((q['to'] - q['from']) / q.get('speed', 1) * fps) / fps for q in shots[:i])}:{s.get('speed', 1)}" for i, s in enumerate(shots)], '--cams', f'{keep}/cams.json'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{keep}/list.txt', '-i', f'{keep}/track.wav', '-c:v', 'libx264', '-crf', '19', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-af', 'volume=-3.6dB', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
