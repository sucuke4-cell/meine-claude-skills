#!/usr/bin/env python3
"""Prepares pictures for looking: guide lines and enlarged corners, so that a crooked thing or an empty strip cannot hide.
Usage: augen.py out_dir "name=picture.jpg" ["name=picture.jpg" ...]
Writes per picture  <name>_lines.jpg  (middle, thirds, 3 % edge)  and  <name>_parts.jpg  (six regions, enlarged),
and  all.jpg  (all pictures at the same height under each other, left edges in line). Needs Pillow."""
import sys, os
from PIL import Image, ImageDraw

def lines(im):
    im = im.copy(); d = ImageDraw.Draw(im); w, h = im.size
    d.line([(w / 2, 0), (w / 2, h)], fill=(255, 0, 0), width=2)
    for x in (w / 3, 2 * w / 3): d.line([(x, 0), (x, h)], fill=(255, 255, 0), width=1)
    e = w * 0.03
    d.rectangle([e, e, w - e, h - e], outline=(0, 255, 0), width=1)
    return im

def parts(im):
    w, h = im.size; out = []
    for y in (0, 1):
        for x in (0, 1, 2):
            c = im.crop((round(x * w / 3), round(y * h / 2), round((x + 1) * w / 3), round((y + 1) * h / 2)))
            out.append(c.resize((640, round(c.height * 640 / c.width)), Image.LANCZOS))
    H = out[0].height; sheet = Image.new("RGB", (3 * 640 + 20, 2 * H + 10), "magenta")
    for i, c in enumerate(out): sheet.paste(c, (i % 3 * 650, i // 3 * (H + 10)))
    return sheet

def main(out, items):
    os.makedirs(out, exist_ok=True); all_ = []
    for it in items:
        name, path = it.split("=", 1); im = Image.open(path).convert("RGB")
        lines(im).save(os.path.join(out, name + "_lines.jpg"), quality=90)
        parts(im).save(os.path.join(out, name + "_parts.jpg"), quality=90)
        all_.append(im.resize((round(im.width * 420 / im.height), 420), Image.LANCZOS))
    s = Image.new("RGB", (max(i.width for i in all_), sum(i.height + 12 for i in all_)), "black"); y = 0
    for i in all_: s.paste(i, (0, y)); y += i.height + 12
    s.save(os.path.join(out, "all.jpg"), quality=88)
    print(f"{len(items)} pictures prepared in {out}")

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
