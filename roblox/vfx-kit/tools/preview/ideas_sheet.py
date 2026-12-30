"""Captions for idea pictures. python3 ideas_sheet.py out.jpg cols w h file.jpg "TITLE|line" [...]"""
import sys
from PIL import Image, ImageDraw, ImageFont
import glob
B = next(f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', *glob.glob('/usr/share/fonts/**/*Bold.ttf', recursive=True)) if glob.glob(f)); out, c, w, h = sys.argv[1], *map(int, sys.argv[2:5]); a = sys.argv[5:]; n = len(a) // 2; g = 10 if n > 1 else 0; r = -(-n // c)
S = Image.new('RGB', (c * w + (c - 1) * g, r * h + (r - 1) * g), '#0c0c12')
for i in range(n):
    im = Image.open(a[2 * i]).convert('RGB').resize((w, h), Image.LANCZOS); sh = Image.new('L', (1, h), 0); [sh.putpixel((0, y), int(200 * max(0, (y - h * .80) / (h * .20)) ** 1.1)) for y in range(h)]; im.paste(Image.new('RGB', (w, h), '#08080e'), (0, 0), sh.resize((w, h))); d = ImageDraw.Draw(im); t, l = a[2 * i + 1].split('|'); m = int(w * .025)
    d.text((m, h - int(h * .125)), t, font=ImageFont.truetype(B, int(h * .052)), fill='white', stroke_width=2, stroke_fill='#08080e'); d.text((m, h - int(h * .058)), l, font=ImageFont.truetype(B, int(h * .030)), fill='#e4e4f0', stroke_width=1, stroke_fill='#08080e'); S.paste(im, (i % c * (w + g), i // c * (h + g)))
S.save(out, quality=93)
