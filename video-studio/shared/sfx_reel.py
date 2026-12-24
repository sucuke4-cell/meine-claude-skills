#!/usr/bin/env python3
"""sfx_reel: vertical "how it was made" video: first the everyday recordings one by one, then the finished sound with the picture and all its layers.
  sfx_reel.py reel.json out.mp4
reel.json: {"lib": "...", "font": "x.ttf", "parts": [{"recipe": "a.json", "wav": "a/master.wav", "frames": "dir/%05d.jpg", "first": 354, "color": [120,190,255], "raw": [["0722", 12.0], ...]}]}"""
import json, sys, os, subprocess, tempfile
import numpy as np, soundfile as sf
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sfx_designer as D
W, H, FPS, RAW, HEAD, GAP = 1080, 1920, 30, .95, .5, .35
def env(x, n): e = np.abs(x).max(1); k = max(1, len(e) // n); e = e[:len(e) // k * k].reshape(-1, k).max(1); return np.sqrt(np.interp(np.linspace(0, len(e) - 1, n), np.arange(len(e)), e / (e.max() + 1e-9)))
def raw(lib, f, at): x = D.load(f'{lib}/{f}.ogg')[D.N(at):][:D.N(RAW - .08)].copy(); a = D.N(.12); x[-min(a, len(x)):] *= np.linspace(1, 0, min(a, len(x)))[:, None]; x[:96] *= np.linspace(0, 1, 96)[:, None]; e = np.sqrt((x ** 2).mean()); return x * min(D.db(-21) / (e + 1e-9), .5 / np.abs(x).max())
def prep(p, lib):
    r = json.load(open(p['recipe'])); lanes = {}
    for l in D.spread(r['layers']):
        x, i = D.layer(l, lib); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, D.N(r['length']) - i)]; k = r.get('names', {}).get(l['src'].get('file'), 'deep tone')
        if len(x): lanes.setdefault(k, []).append((i / D.R, len(x) / D.R, env(x, max(4, int(len(x) / D.R * 90))), 10 ** (l['gain'] / 40)))
    return dict(p, title=r['parts_title'] if 'parts_title' in r else next(l['sound'] for l in r['layers']), names=r['names'], len=r['length'], lanes=sorted(lanes.items(), key=lambda a: min(s[0] for s in a[1])), raws=[(r['names'][f], raw(lib, f, t)) for f, t in p['raw']], files=len({l['src']['file'] for l in r['layers'] if 'file' in l['src']}), silence=r.get('silence', []))
def frame(a):
    p, t, path, font = a; F = lambda s: ImageFont.truetype(font, s); col = tuple(p['color']); im = Image.new('RGB', (W, H), (9, 11, 22)); d = ImageDraw.Draw(im); mid = lambda y, s, z, c: d.text((W // 2, y), s, font=F(z), fill=c, anchor='mm')
    R0 = HEAD + RAW * len(p['raws']) + .15; live = t >= R0; u = t - R0; k = p['first'] + (max(0, min(int(u * FPS + 1e-6), int(p['len'] * FPS) - 1)) if live else int(p.get('still', .5) * FPS))
    q = Image.open(p['frames'] % k).convert('RGB').resize((W, 608), Image.LANCZOS)
    if not live: q = ImageEnhance.Brightness(q).enhance(.28)
    im.paste(q, (0, 330)); mid(150, p['title'], 96, (255, 255, 255)); mid(245, 'one new sound' if live else 'everyday recordings', 44, col)
    if not live:
        i = int((t - HEAD) / RAW) if t >= HEAD else -1
        if 0 <= i < len(p['raws']): mid(634, p['raws'][i][0], 84, (255, 255, 255))
        for j, (n, x) in enumerate(p['raws']):
            y = 1050 + j * 150; on = j == i; c = (255, 255, 255) if on else (col if j < i else (92, 100, 128)); d.text((70, y), n, font=F(42), fill=c, anchor='lm'); e = x; g = (t - HEAD - i * RAW) / RAW
            for m, v in enumerate(e): z = 520 + m * 5; h = 3 + v * 46; d.rectangle((z, y - h, z + 2, y + h), fill=col if on and m / 100 <= g or j < i else (58, 66, 96))
    else:
        L = p['lanes']; y0, y1 = 985, 1800; h = (y1 - y0) / len(L); x0, x1 = 370, 1040; X = lambda s: x0 + (x1 - x0) * s / p['len']
        for j, (n, seg) in enumerate(L):
            y = y0 + h * (j + .5); on = any(s <= u < s + q for s, q, _, _ in seg) and not any(a <= u < b for a, b in p['silence']); d.text((x0 - 20, y), n, font=F(int(min(32, h * .62))), fill=(255, 255, 255) if on else (120, 128, 156), anchor='rm'); d.line((x0, y, x1, y), fill=(34, 40, 62))
            for s, q, e, g in seg:
                for m, v in enumerate(e):
                    z = s + q * m / len(e)
                    if any(a <= z < b for a, b in p['silence']): continue
                    b = max(1, v * h * .46 * min(1, g * 1.7)); d.line((X(z), y - b, X(z), y + b), fill=col if z <= u else (60, 70, 104), width=3)
        d.line((X(min(u, p['len'])), y0 - 10, X(min(u, p['len'])), y1 + 10), fill=(255, 255, 255), width=4)
        if any(a <= u < b for a, b in p['silence']) : mid(1862, 'silence', 40, (255, 255, 255))
        else: mid(1862, f"{sum(len(s) for _, s in L)} layers from {p['files']} recordings", 40, (170, 178, 205))
    im.save(path, quality=93)
def main():
    j = json.load(open(sys.argv[1])); jobs, aud = [], []; tmp = tempfile.mkdtemp(); n = 0
    for p in j['parts']:
        p = prep(p, j['lib']); T = HEAD + RAW * len(p['raws']) + .15; tot = round((T + p['len'] + GAP) * FPS); a = np.zeros((D.N(tot / FPS), 2)); y = sf.read(p['wav'], always_2d=True)[0]
        off = -(-T * FPS // 1) / FPS  # the sound starts on the same frame as the picture
        for i, (_, x) in enumerate(p['raws']): s = D.N(HEAD + i * RAW); a[s:s + len(x)] += x
        a[D.N(off):D.N(off) + len(y)] += y[:len(a) - D.N(off)]; aud.append(a); light = dict(p, raws=[(m, env(x, 100)) for m, x in p['raws']])
        for f in range(tot): t = f / FPS; jobs.append((light, t if t < off else t - off + T + 1e-6, f'{tmp}/{n:05d}.jpg', j['font'])); n += 1
    with Pool(os.cpu_count()) as pool: pool.map(frame, jobs, chunksize=8)
    sf.write(f'{tmp}/a.wav', np.vstack(aud), D.R, subtype='PCM_24')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{tmp}/%05d.jpg', '-i', f'{tmp}/a.wav', '-c:v', 'libx264', '-crf', '19', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', sys.argv[2]], check=True); print(n / FPS, 's'); subprocess.run(['rm', '-r', tmp])
if __name__ == '__main__': main()
