#!/usr/bin/env python3
"""Lesson film: shows how an effect is built, one layer more in every loop, with bars that show when each layer lives.   python3 layer_film.py <recipe.json> <out.mp4> [--tex folder] [--seconds 2] [--title "FIRE BLAST"] [--names "Flash,Rings,Smoke"] [--sounds a.wav,b.wav] [--view "r=11&yaw=-215&pitch=12&at=0,3,0"] [--phone]
Every block of the recipe is one layer. When a layer lives is MEASURED in the picture (with it against without it), not guessed. --sounds: one wav per layer (or empty between the commas), they pile up like the picture. Also writes <out>_board.jpg, one picture per step.
Says which layer changes almost nothing: that one can go, the phone will be glad. About 15 s for five layers of 2 seconds."""
import argparse, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from strips import shoot, font, with_figure, H
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('recipe'); a.add_argument('out'); a.add_argument('--tex'); a.add_argument('--seconds', type=float, default=2); a.add_argument('--title'); a.add_argument('--names'); a.add_argument('--sounds'); a.add_argument('--view', default='r=11&yaw=-215&pitch=12&at=0,3,0'); a.add_argument('--phone', action='store_true'); a = a.parse_args()
R = json.load(open(a.recipe)); B = R['blocks']; n = len(B); W, HH, FPS = 1280, 720, 30; T = a.seconds; N = int(T * FPS); D = tempfile.mkdtemp(); COL = [(255, 214, 110), (255, 140, 90), (240, 110, 200), (150, 130, 255), (100, 190, 255), (110, 230, 190), (190, 230, 110), (230, 230, 240)]
names = [x.strip() for x in a.names.split(',')] if a.names else [b['block'] + (' ' + b['style'] if 'style' in b else '') for b in B]; snd = (a.sounds.split(',') if a.sounds else []) + [''] * n
if len(names) != n: sys.exit(f'{n} layers but {len(names)} names')
def job(q):   # k layers, seconds from..to
    k, i, s = q; tex = f'{D}/tex{k}'; f = f'{D}/{k}.json'; return k, i, shoot(f, tex, f'{D}/{k}_{i}', [j / FPS + .001 for j in range(s, min(N, s + PART))], W, HH, a.view, cyc=max(9, T + 1))
try:
    for k in range(n + 1):
        os.makedirs(f'{D}/tex{k}') if not a.tex else shutil.copytree(a.tex, f'{D}/tex{k}'); json.dump({**R, 'phone': a.phone, 'blocks': B[:max(k, 1)]}, open(f'{D}/r.json', 'w')); r = subprocess.run([sys.executable, H + '/../vfx_recipe.py', D + '/r.json', f'{D}/{k}.json', '--tex', f'{D}/tex{k}'], capture_output=True, text=True)
        if r.returncode: sys.exit((r.stdout + r.stderr)[-300:])
        d = json.load(open(f'{D}/{k}.json'))
        if not k: x = next(i for i, v in d['inst'].items() if v.get('parent') in (None, 0, -1)); d['inst'] = {x: d['inst'][x]}; d['roots'] = [int(x)]
        json.dump(with_figure(d), open(f'{D}/{k}.json', 'w'))
    cpu = min(4, os.cpu_count() or 2); PART = max(1, -(-N // max(1, cpu // 2))); J = [(k, i, s) for k in range(1, n + 1) for i, s in enumerate(range(0, N, PART))]; P = {}
    with ThreadPoolExecutor(cpu) as ex:
        for k, i, f in ex.map(job, J): P.setdefault(k, {})[i] = f
    P = {k: [x for i in sorted(v) for x in v[i]] for k, v in P.items()}; P[0] = shoot(f'{D}/0.json', f'{D}/tex0', f'{D}/00', [1], W, HH, a.view) * N
    life = []
    for k in range(1, n + 1):
        c = np.array([(np.abs(p.astype(np.int16)[::4, ::4] - q[::4, ::4]).max(2) > 22).mean() for p, q in zip(P[k], P[k - 1])]); on = np.nonzero(c > max(.0015, c.max() * .04))[0]; life.append((on[0] / FPS, (on[-1] + 1) / FPS, float(c.max())) if len(on) else (0, 0, float(c.max())))
        print(f'{k} {names[k - 1]:16} ' + (f'{life[-1][0]:.2f}-{life[-1][1]:.2f} s, changes up to {life[-1][2]:.0%} of the picture' if len(on) else 'CHANGES NOTHING that can be seen') + ('  HARDLY SEEN, can it go?' if len(on) and life[-1][2] < .01 else ''))
    RH = min(34, 220 // n); Y0 = HH - 14 - RH * n; X0, X1 = 520, 1244
    def panel(k):
        im = Image.new('RGBA', (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rectangle((0, Y0 - 12, W, HH), fill=(12, 10, 22, 205)); d.text((34, 26), a.title or R.get('name', '').upper(), font=font(40), fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(12, 10, 22, 255))
        for i in range(k):
            y = Y0 + i * RH; c = COL[i % 8]; new = i == k - 1; d.text((34, y), f'{i + 1}  {names[i].upper()}', font=font(int(RH * .7)), fill=(255, 255, 255, 255) if new else (180, 178, 198, 255)); t0, t1, _ = life[i]; x = lambda t: X0 + (X1 - X0) * t / T; d.rounded_rectangle((x(t0), y + RH * .18, max(x(t1), x(t0) + 8), y + RH * .75), 6, fill=c + ((255,) if new else (150,)))
        return np.asarray(im).astype(np.float32)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', D + '/v.mp4'], stdin=subprocess.PIPE); board = []
    for k in list(range(1, n + 1)) + [n]:
        o = panel(k); al = o[:, :, 3:] / 255; c = o[:, :, :3] * al; best = int(np.argmax([np.abs(p[::8, ::8].astype(int) - P[0][0][::8, ::8]).mean() for p in P[k]]))
        for j, p in enumerate(P[k]):
            q = p[:, :, ::-1] * (1 - al) + c; x = int(X0 + (X1 - X0) * j / N); q[Y0 - 4:Y0 + RH * n, x:x + 3] = 255; q = np.clip(q, 0, 255).astype(np.uint8); enc.stdin.write(q.tobytes())
            if j == best and len(board) < n: board.append(cv2.resize(q, (640, 360), interpolation=cv2.INTER_AREA))
    enc.stdin.close(); enc.wait(); sound = []
    if any(snd):
        import soundfile as sf
        from scipy.signal import resample_poly
        SR = 48000; y = np.zeros((SR * (n + 1) * N // FPS + SR, 2))
        for i, f in enumerate(snd[:n]):
            if not f.strip(): continue
            x, r = sf.read(f.strip(), always_2d=True); x = resample_poly(x[:, [0, -1]], SR, r) if r != SR else x[:, [0, -1]]; x = x[:N * SR // FPS].copy(); m = min(4800, len(x)); x[-m:] *= np.linspace(1, 0, m)[:, None]
            for k in range(i, n + 1): s = k * N * SR // FPS; y[s:s + len(x)] += x
        sf.write(D + '/s.wav', y[:(n + 1) * N * SR // FPS] / max(1, np.abs(y).max() / .89), SR); sound = ['-i', D + '/s.wav', '-c:a', 'aac', '-b:a', '192k', '-shortest']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', D + '/v.mp4', *sound, '-c:v', 'copy', '-movflags', '+faststart', a.out], check=True); c = 2 if n <= 4 else 3; board += [board[0] * 0] * (-len(board) % c); cv2.imwrite(os.path.splitext(a.out)[0] + '_board.jpg', np.vstack([np.hstack(board[i:i + c]) for i in range(0, len(board), c)])[:, :, ::-1]); print(a.out, f'{(n + 1) * N / FPS:.1f} s')
finally: shutil.rmtree(D, ignore_errors=True)
