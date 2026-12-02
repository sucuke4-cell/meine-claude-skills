#!/usr/bin/env python3
"""sleep_brand.py — YouTube profile picture + banner for "Cozy Nights Ambience" (skill sleep-channel, 2026-12-02).
Same signs as the covers (sleep_cover.py): warm-cream crescent moon, Inter Display, amber accent, night blue + firelight.
Usage: python3 shared/sleep_brand.py <scene still 1920x1080> <out dir>
  → channel_avatar.png (800x800, reads as a circle), channel_banner.jpg (2560x1440; text inside the 1546x423 safe area
    that every device shows), banner_preview_safe.jpg (safe area outlined, only for checking).
"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; MED = '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf'
CREAM, AMBER, NIGHT_T, NIGHT_B = (255, 240, 214), (255, 186, 102), (14, 20, 40), (40, 28, 30)

def grad(w, h, top, bot):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h): k = y / (h - 1); d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    return im

def moon(size, bg):
    """crescent moon with soft glow on transparent layer"""
    m = Image.new('RGBA', (size, size), (0, 0, 0, 0)); glow = Image.new('L', (size, size), 0); dg = ImageDraw.Draw(glow)
    c = size // 2; r = int(size * 0.27); dg.ellipse((c - r * 1.3, c - r * 1.3, c + r * 1.3, c + r * 1.3), fill=110); glow = glow.filter(ImageFilter.GaussianBlur(size // 16))   # small enough to fade out inside the layer (no square edge)
    m.paste((255, 214, 150, 255), (0, 0), glow)
    body = Image.new('L', (size, size), 0); db = ImageDraw.Draw(body); db.ellipse((c - r, c - r, c + r, c + r), fill=255)
    cut = int(r * 0.62); db.ellipse((c - r + cut, c - r - int(r * 0.25), c + r + cut, c + r - int(r * 0.25)), fill=0)
    m.paste(CREAM + (255,), (0, 0), body); return m

def avatar(out):
    S = 800; im = grad(S, S, NIGHT_T, NIGHT_B)
    rnd = random.Random(3); d = ImageDraw.Draw(im)
    for _ in range(90):   # soft rain streaks
        x, y, L = rnd.randint(0, S), rnd.randint(0, S), rnd.randint(30, 70); d.line([(x, y), (x - 4, y + L)], fill=(120, 140, 170), width=2)
    fire = Image.new('L', (S, S), 0); ImageDraw.Draw(fire).ellipse((80, 520, 720, 1100), fill=200); fire = fire.filter(ImageFilter.GaussianBlur(120))
    im.paste((255, 140, 60), (0, 0), fire.point(lambda v: int(v * 0.55)))       # warm firelight from below
    m = moon(560, im); im.paste(m, (120, 80), m)
    im.save(out); return im

def banner(still, out, preview):
    W, H = 2560, 1440; im = Image.open(still).convert('RGB').resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(1.12); im = ImageEnhance.Color(im).enhance(1.1)
    sx0, sy0, sx1, sy1 = (W - 1546) // 2, (H - 423) // 2, (W + 1546) // 2, (H + 423) // 2
    shade = Image.new('L', (W, H), 0); ImageDraw.Draw(shade).rounded_rectangle((sx0 - 120, sy0 - 40, sx1 + 120, sy1 + 40), 160, fill=165)
    im = Image.composite(Image.new('RGB', (W, H), (8, 6, 10)), im, shade.filter(ImageFilter.GaussianBlur(70)))
    d = ImageDraw.Draw(im); f = ImageFont.truetype(BOLD, 100); fs = ImageFont.truetype(MED, 46)
    t = 'COZY NIGHTS AMBIENCE'; tw = d.textlength(t, font=f); mo = moon(150, im)
    x = (W - tw - 120) // 2 + 120; y = sy0 + 95   # moon + title centred together inside the safe area
    im.paste(mo, (int(x - 150), y - 28), mo)
    for dy in (6, 3): d.text((x, y + dy), t, font=f, fill=(0, 0, 0))
    d.text((x, y), t, font=f, fill=CREAM)
    s = 'RAIN  ·  FIREPLACE  ·  COZY JAZZ  ·  FANTASY WORLDS'; sw = d.textlength(s, font=fs); d.text(((W - sw) // 2, y + 140), s, font=fs, fill=AMBER)
    im.save(out, quality=93)
    p = im.copy(); ImageDraw.Draw(p).rectangle((sx0, sy0, sx1, sy1), outline=(0, 255, 0), width=5); p.resize((1280, 720)).save(preview, quality=85)

if __name__ == '__main__':
    still, od = sys.argv[1], sys.argv[2].rstrip('/')
    avatar(f'{od}/channel_avatar.png'); banner(still, f'{od}/channel_banner.jpg', f'{od}/banner_preview_safe.jpg'); print('ok')
