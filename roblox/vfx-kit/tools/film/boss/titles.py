"""Titles + sound: python3 titles.py <frames folder> <sound.wav> <out.mp4> <titles.json> [fps]   titles: [[from, to, small text, big text, boss name 0/1, colour], ..]"""
import sys, os, json, shutil, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
F = next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',) if os.path.exists(p)); src, wav, out, ti = sys.argv[1:5]; fps = int(sys.argv[5]) if len(sys.argv) > 5 else 30; T = json.load(open(ti)); O = out + '.t'; os.makedirs(O, exist_ok=True); im = []
W, Hh = Image.open(f'{src}/00000.jpg').size; z = W / 1280
for a, b, s, n, big, *c in T:
    i = Image.new('RGBA', (W, Hh)); d = ImageDraw.Draw(i); f = lambda q: ImageFont.truetype(F, int(q * z)); c = tuple(c[0]) if c else (255, 255, 255)
    if big:
        d.text((W / 2, 600 * z), n, font=f(66), anchor='mm', fill=c, stroke_width=int(5 * z), stroke_fill=(10, 12, 28))
        if s: d.text((W / 2, 545 * z), s, font=f(26), anchor='mm', fill=(255, 214, 90), stroke_width=int(4 * z), stroke_fill=(10, 14, 30))
    else: d.text((40 * z, 606 * z), s, font=f(24), fill=(255, 214, 90), stroke_width=int(4 * z), stroke_fill=(10, 14, 30)); d.text((40 * z, 636 * z), n, font=f(42), fill=c, stroke_width=int(4 * z), stroke_fill=(10, 14, 30))
    im.append(i)
def one(k):
    t = k / fps; p = f'{k:05d}.jpg'; o = None
    for (a, b, *_), i in zip(T, im):
        if a <= t < b: v = min(1, (t - a) / .2, (b - t) / .25); o = o or Image.open(f'{src}/{p}').convert('RGB'); o.paste(i.convert('RGB'), (0, 0), i.getchannel('A').point(lambda x: int(x * v)))
    o.save(f'{O}/{p}', quality=95) if o else shutil.copy(f'{src}/{p}', f'{O}/{p}')
if __name__ == '__main__':
    n = len([p for p in os.listdir(src) if p.endswith('.jpg')])
    with Pool(4) as q: q.map(one, range(n), 40)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', str(fps), '-i', O + '/%05d.jpg', '-i', wav, '-frames:v', str(n), '-c:v', 'libx264', '-crf', '22', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True); shutil.rmtree(O); print(out, os.path.getsize(out) // 1000000, 'MB', n / fps, 's')
