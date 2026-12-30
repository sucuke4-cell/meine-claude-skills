#!/usr/bin/env python3
"""Film strips of several effect models under each other, with numbers: python3 strips.py <out.jpg> <textures folder> <times> <model.json> [more ...]
times: .1,.4,.8 or auto:6 = finds by itself when each effect lives and takes six moments, the brightest one always with it.
For comparing: original beside our copy, normal beside phone version, all moves of a set. Under each strip: from when to when it is seen, the brightest moment, how much of the picture it covers, how much is burnt out white (over 15 % = too bright).
--cols 1  --cell 300  --view "r=9&yaw=-215&pitch=14&at=0,3,0"  --no-figure  --until 4 (how far auto looks)  --json numbers.json      Three models take about 5 s."""
import argparse, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); VIEW = 'r=9&yaw=-215&pitch=14&at=0,3,0'
def font(s):
    for f in ('/usr/share/fonts/opentype/inter/Inter-Bold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'arialbd.ttf'):
        try: return ImageFont.truetype(f, s)
        except OSError: pass
    return ImageFont.load_default()
FIG = (('Torso', (0, 3, 0), (2, 2, 1)), ('Head', (0, 4.6, 0), (1.2, 1.2, 1.2)), ('LA', (-1.5, 3, 0), (1, 2, 1)), ('RA', (1.5, 3, 0), (1, 2, 1)), ('LL', (-.5, 1, 0), (1, 2, 1)), ('RL', (.5, 1, 0), (1, 2, 1)))
def with_figure(d):
    I = d['inst']; k = max(map(int, I), default=0) + 1; root = next((int(i) for i, v in I.items() if v.get('parent') in (None, 0, -1)), 1)
    for n, p, s in FIG: I[str(k)] = dict(cls='Part', parent=root, props=dict(Name=n, CFrame=dict(pos=list(p), rot=[1, 0, 0, 0, 1, 0, 0, 0, 1]), size=list(s), Transparency=0, Color3uint8=[.55, .57, .63])); k += 1
    return d
def shoot(model, tex, out, times, w, h, view, bg='30,36,56', cyc=9):   # -> list of pictures (BGR) or raises
    r = subprocess.run(['node', H + '/play.mjs', model, tex, out, f'studio=1&w={w}&h={h}&bg={bg}&cyc={cyc}&floor=1&{view}', ','.join(f'{t:.3f}' for t in times)], capture_output=True, text=True, timeout=170)
    P = [cv2.imread(f'{out}/f{i:04d}.jpg') for i in range(len(times))]
    if any(p is None for p in P): raise RuntimeError((r.stdout + r.stderr).strip().split('\n')[-1][:200] or 'no picture')
    return P
def numbers(p, empty):   # share of the picture that the effect changes, share that is burnt out white
    d = np.abs(p.astype(int) - empty).max(2) > 26; return float(d.mean()), float((p.min(2) > 245).mean()), float(np.maximum(p.astype(float) - empty, 0).mean())
def empty_picture(d, tex, tmp, w, h, view, figure, **k):
    e = json.load(open(d)); r = next(i for i, v in e['inst'].items() if v.get('parent') in (None, 0, -1)); e['inst'] = {r: e['inst'][r]}; e['roots'] = [int(r)]
    if figure: with_figure(e)
    os.makedirs(tmp, exist_ok=True); json.dump(e, open(tmp + '/e.json', 'w')); return shoot(tmp + '/e.json', tex, tmp + '/e', [1], w, h, view, **k)[0].astype(int)
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('out'); a.add_argument('tex'); a.add_argument('times'); a.add_argument('models', nargs='+'); a.add_argument('--cols', type=int, default=1); a.add_argument('--cell', type=int, default=300); a.add_argument('--view', default=VIEW); a.add_argument('--no-figure', action='store_true'); a.add_argument('--until', type=float, default=4); a.add_argument('--json'); a = a.parse_args()
    D = tempfile.mkdtemp(); fig = not a.no_figure; w, h = a.cell, a.cell * 13 // 15; auto = int(a.times.split(':')[1]) if a.times.startswith('auto') else 0; good = [m for m in a.models if os.path.exists(m)]
    try:
        def one(q):
            i, m = q
            try:
                d = json.load(open(m)); f = f'{D}/{i}.json'; json.dump(with_figure(d) if fig else d, open(f, 'w')); E = empty_picture(m, a.tex, f'{D}/x{i}', w, h, a.view, fig); small = cv2.resize(E.astype(np.uint8), (150, 130), interpolation=cv2.INTER_AREA); L = {}
                if auto:
                    t = np.arange(.03, a.until, 1 / 12); se = empty_picture(m, a.tex, f'{D}/y{i}', 150, 130, a.view, fig); N = np.array([numbers(p, se) for p in shoot(f, a.tex, f'{D}/s{i}', t, 150, 130, a.view)]); on = np.nonzero(N[:, 0] > .004)[0]
                    if not len(on): return m, None, 'nothing to see in the first %.1f s' % a.until
                    p = t[N[:, 2].argmax()]; T = np.linspace(t[on[0]], t[on[-1]], auto); T[np.abs(T - p).argmin()] = p; L = dict(start=round(float(t[on[0]]), 2), end=round(float(t[on[-1]]), 2), still_on=bool(on[-1] == len(t) - 1), peak=round(float(p), 2), covers=round(float(N[:, 0].max()), 3), white=round(float(N[:, 1].max()), 3))
                else: T = [float(x) for x in a.times.split(',')]
                P = shoot(f, a.tex, f'{D}/{i}', T, w, h, a.view); N = [numbers(p, E) for p in P]
                if not auto: j = int(np.argmax([n[2] for n in N])); L = dict(peak=T[j], covers=round(max(n[0] for n in N), 3), white=round(max(n[1] for n in N), 3))
                return m, (T, P), L
            except (RuntimeError, ValueError, KeyError, StopIteration, subprocess.TimeoutExpired) as e: return m, None, f'{type(e).__name__}: {str(e)[:150]}'
        with ThreadPoolExecutor(min(4, os.cpu_count() or 2)) as W: R = list(W.map(one, enumerate(good)))
    finally: shutil.rmtree(D, ignore_errors=True)
    n = max((len(r[1][0]) for r in R if r[1]), default=0); S, J = [], {}
    for m in a.models:
        if m not in good: print(f'{m}: not there')
    for m, tp, L in R:
        nm = os.path.basename(m).removesuffix('.json')
        if not tp: print(f'{nm}: {L}'); continue
        J[nm] = L; t = (f"{L['start']:.2f}-{L['end']:.2f} s{' (still on)' if L['still_on'] else ''}, " if auto else '') + f"brightest {L['peak']:.2f} s, covers {L['covers']:.0%}, white {L['white']:.0%}" + ('  TOO BRIGHT' if L['white'] > .15 else ''); print(f'{nm}: {t}')
        im = Image.new('RGB', (n * (w + 2), h + 56), (12, 16, 32)); d = ImageDraw.Draw(im); d.text((6, 4), nm, font=font(20), fill=(255, 255, 255)); d.text((im.width - 8, 6), t, font=font(15), fill=(255, 150, 120) if 'TOO' in t else (160, 176, 214), anchor='ra')
        for i, (x, p) in enumerate(zip(*tp)): im.paste(Image.fromarray(p[:, :, ::-1]), (i * (w + 2), 30)); d.text((i * (w + 2) + 6, h + 34), f'{x:.2f} s', font=font(15), fill=(255, 214, 120) if abs(x - L['peak']) < 1e-6 else (150, 160, 190))
        S.append(im)
    if not S: sys.exit('nothing to show')
    c = max(1, a.cols); rows = -(-len(S) // c); B = Image.new('RGB', (c * (S[0].width + 8), rows * (S[0].height + 6)), (6, 8, 16)); [B.paste(s, (i % c * (S[0].width + 8), i // c * (S[0].height + 6))) for i, s in enumerate(S)]; B.save(a.out, quality=88); a.json and json.dump(J, open(a.json, 'w'), indent=1); print(f'{a.out} {len(S)} of {len(a.models)} models'); sys.exit(len(S) != len(a.models))
if __name__ == '__main__': main()
