#!/usr/bin/env python3
"""sleep_cover.py — thumbnails for the sleep channel "Cozy Nights Ambience" (skill sleep-loop-studio, 2026-12-02).
One fixed channel style so every video is recognisable: warm grade, soft dark gradient at the TOP-left,
2–4 words big (Inter Display Bold, warm white), one small line with the scene (amber), small moon mark.
Usage: python3 shared/sleep_cover.py still.jpg out.jpg "FALL ASLEEP FAST" "RAIN · FIREPLACE · 1.5 HOURS" [--warm 1.15]
Make 3 variants (different words / stills) and let the user pick (sleep-channel: test & compare).
"""
import sys, argparse
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'

def main():
    a = argparse.ArgumentParser(); a.add_argument('still'); a.add_argument('out'); a.add_argument('title'); a.add_argument('sub'); a.add_argument('--warm', type=float, default=1.15)
    o = a.parse_args()
    im = Image.open(o.still).convert('RGB').resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(1.18); im = ImageEnhance.Color(im).enhance(o.warm); im = ImageEnhance.Contrast(im).enhance(1.08)
    r, g, b = im.split(); r = r.point(lambda v: min(255, int(v * 1.06))); b = b.point(lambda v: int(v * 0.94)); im = Image.merge('RGB', (r, g, b))   # warmer
    # top-left soft shade for the text
    shade = Image.new('L', im.size, 0); d = ImageDraw.Draw(shade); d.ellipse((-380, -300, 860, 360), fill=170); shade = shade.filter(ImageFilter.GaussianBlur(90))
    im = Image.composite(Image.new('RGB', im.size, (10, 6, 4)), im, shade)
    d = ImageDraw.Draw(im); words = o.title.upper().split(); lines = [' '.join(words[:2]), ' '.join(words[2:])] if len(words) > 2 else [o.title.upper()]
    f = ImageFont.truetype(BOLD, 96 if len(lines) == 2 else 110); y = 46   # top-left over the dark roof: the fire + bed stay visible (sleep1 lesson: text on the fireplace hid the warm focus)
    for ln in lines:
        for dx, dy in ((0, 5), (0, 3)): d.text((62 + dx, y + dy), ln, font=f, fill=(0, 0, 0))   # soft shadow
        d.text((62, y), ln, font=f, fill=(255, 244, 226)); y += 100
    fs = ImageFont.truetype(MED, 34); d.text((66, y + 12), o.sub.upper(), font=fs, fill=(255, 186, 102))
    # moon mark (channel sign) top-right
    d.ellipse((1180, 36, 1236, 92), fill=(255, 236, 200)); d.ellipse((1196, 30, 1252, 86), fill=im.getpixel((1250, 120)))
    im.save(o.out, quality=92); print('cover', o.out)

if __name__ == '__main__': main()
