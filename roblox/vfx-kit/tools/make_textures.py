"""Make VfxKit's own VFX textures (white/greyscale on transparent; colour comes from code).

    python3 tools/make_textures.py            -> textures/*.png + textures/_sheet.png (contact sheet)
Upload the PNGs in Studio (Asset Manager / Bulk Import) and paste the ids into src/VfxKit/Textures.luau.
Rules: soft edges (no hard cut-outs), alpha carries the shape, RGB stays white so Color tints it,
power-of-two sizes, flipbooks 1024 x 1024 with spacing between frames.
"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "textures")
os.makedirs(OUT, exist_ok=True)


def grid(n):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2
    return (x - c) / c, (y - c) / c      # -1..1


def save(name, alpha, value=None):
    """alpha: float array 0..1; value: optional grey 0..1 (defaults to white)."""
    a = np.clip(alpha, 0, 1)
    v = np.ones_like(a) if value is None else np.clip(value, 0, 1)
    rgba = np.dstack([v, v, v, a]) * 255
    Image.fromarray(rgba.astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"))


def noise(n, scale, seed, octaves=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n), np.float32)
    amp, total = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale * 2 ** o))
        small = rng.random((s, s)).astype(np.float32)
        big = np.array(Image.fromarray((small * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)) / 255.0
        out += big * amp
        total += amp
        amp *= 0.5
    return out / total


def glow_soft(n=256):
    x, y = grid(n)
    r = np.sqrt(x * x + y * y)
    save("glow_soft", np.clip(1 - r, 0, 1) ** 2.2)


def glint_star4(n=256):
    x, y = grid(n)
    r = np.sqrt(x * x + y * y)
    rays = np.exp(-np.abs(x) * 40) * np.clip(1 - np.abs(y), 0, 1) ** 2 + np.exp(-np.abs(y) * 40) * np.clip(1 - np.abs(x), 0, 1) ** 2
    core = np.clip(1 - r * 3, 0, 1) ** 2
    save("glint_star4", np.clip(rays + core, 0, 1))


def spark_streak(n=256):
    x, y = grid(n)
    a = np.exp(-(x * 14) ** 2) * np.clip(1 - np.abs(y), 0, 1) ** 1.5
    save("spark_streak", a)


def ring(name, n, radius, width, soft=2.0):
    x, y = grid(n)
    r = np.sqrt(x * x + y * y)
    a = np.exp(-((r - radius) / width) ** 2 * soft)
    return a


def ring_thin(n=512):
    save("ring_thin", ring("ring_thin", n, 0.82, 0.06) + 0.25 * ring("", n, 0.82, 0.16))


def ring_runes(n=1024, seed=7):
    """Ring with two border lines, 24 original glyphs between them, a star inside. Hand-made shapes, not copied."""
    img = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(img)
    c = n / 2
    for r, w in ((0.94, 10), (0.80, 6), (0.62, 8), (0.58, 3)):
        R = r * c
        d.ellipse((c - R, c - R, c + R, c + R), outline=255, width=w)
    rng = random.Random(seed)
    for i in range(24):                                   # glyphs: short strokes + dots, rotated to the ring
        a = 2 * math.pi * i / 24
        R = 0.87 * c
        gx, gy = c + math.cos(a) * R, c + math.sin(a) * R
        tx, ty = -math.sin(a), math.cos(a)                # tangent
        nx, ny = math.cos(a), math.sin(a)                 # normal
        for _ in range(3):
            u0, v0 = rng.uniform(-26, 26), rng.uniform(-30, 30)
            u1, v1 = u0 + rng.choice((-1, 1)) * rng.uniform(14, 30), v0 + rng.uniform(-28, 28)
            d.line((gx + tx * u0 + nx * v0, gy + ty * u0 + ny * v0, gx + tx * u1 + nx * v1, gy + ty * u1 + ny * v1),
                   fill=255, width=9)
        d.ellipse((gx - 7, gy - 7, gx + 7, gy + 7), fill=255)
    pts = []                                               # 8-point star inside
    for i in range(16):
        a = math.pi * i / 8
        R = (0.55 if i % 2 == 0 else 0.25) * c
        pts.append((c + math.cos(a) * R, c + math.sin(a) * R))
    d.polygon(pts, outline=255, width=6)
    a = np.array(img.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255
    glow = np.array(img.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    save("ring_runes", np.clip(a + glow * 0.6, 0, 1))


def slash_crescent(n=1024):
    """Crescent: thick in the middle, sharp tips, bright inner edge fading outward."""
    x, y = grid(n)
    r = np.sqrt(x * x + (y - 0.4) ** 2)
    ang = np.arctan2(-(y - 0.4), x)                       # upper arc around a centre below the middle
    span = np.clip(1 - np.abs(ang - math.pi / 2) / 1.25, 0, 1)
    thick = 0.02 + 0.3 * span ** 0.8
    inner = 0.6
    t = (r - inner) / np.maximum(thick, 1e-3)
    a = np.where((t > 0) & (t < 1), np.clip(1 - t, 0, 1) ** 0.6, 0) * (span > 0)
    value = np.clip(1 - t * 0.5, 0.5, 1)
    edge = np.exp(-(t * 6) ** 2) * (span > 0)
    save("slash_crescent", np.clip(a * span ** 0.3 + edge * 0.6, 0, 1), value)


def smoke_puff(n=512, seed=3):
    x, y = grid(n)
    r = np.sqrt(x * x + y * y)
    nz = noise(n, 4, seed, 5)
    a = np.clip(1 - r * (1.05 + 0.6 * (nz - 0.5)), 0, 1) ** 1.3
    shade = np.clip(0.55 + 0.5 * (-y) * 0.5 + 0.3 * nz, 0, 1)   # lighter top, darker core
    save("smoke_puff", a * np.clip(nz * 1.4, 0, 1), shade)


def lightning_strip(w=1024, h=128, seed=11):
    img = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(img)
    rng = random.Random(seed)
    yv, pts = h / 2, []
    for i in range(33):
        pts.append((i * w / 32, yv))
        yv = min(h - 16, max(16, yv + rng.uniform(-26, 26)))
    d.line(pts, fill=255, width=7)
    for _ in range(5):                                      # side branches
        i = rng.randrange(2, 30)
        x0, y0 = pts[i]
        d.line((x0, y0, x0 + rng.uniform(20, 70), y0 + rng.choice((-1, 1)) * rng.uniform(15, 40)), fill=200, width=3)
    core = np.array(img.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    glow = np.array(img.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    a = np.clip(core + glow * 0.8, 0, 1)
    rgba = np.dstack([np.ones_like(a), np.ones_like(a), np.ones_like(a), a]) * 255
    Image.fromarray(rgba.astype(np.uint8), "RGBA").save(os.path.join(OUT, "lightning_strip.png"))


def energy_noise(w=512, h=128, seed=5):
    """Seamless along X (for Beams/Trails with Wrap + TextureSpeed)."""
    x = np.linspace(0, 2 * math.pi, w, endpoint=False)
    yy = np.linspace(-1, 1, h)[:, None]
    wave = np.sin(x * 3)[None, :] * 0.35 + np.sin(x * 7 + 1.3)[None, :] * 0.15
    band = np.exp(-((yy - wave * 0.6) * 3.2) ** 2)
    streak = 0.5 + 0.5 * np.sin(x * 11 + np.sin(x * 2) * 2)[None, :]
    a = np.clip(band * (0.55 + 0.45 * streak) + np.exp(-(yy * 1.6) ** 2) * 0.25, 0, 1)
    rgba = np.dstack([np.ones_like(a)] * 3 + [a]) * 255
    Image.fromarray(rgba.astype(np.uint8), "RGBA").save(os.path.join(OUT, "energy_noise.png"))


def star_field(n=512, seed=9):
    rng = np.random.default_rng(seed)
    a = np.zeros((n, n), np.float32)
    for _ in range(140):
        cx, cy = rng.integers(0, n, 2)
        s = rng.uniform(0.6, 2.6)
        y, x = np.ogrid[0:n, 0:n]
        a += np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s))) * rng.uniform(0.4, 1)
    save("star_field", np.clip(a, 0, 1))


def shard(n=256):
    img = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(img)
    d.polygon([(n * 0.5, n * 0.04), (n * 0.68, n * 0.45), (n * 0.56, n * 0.96), (n * 0.38, n * 0.55)], fill=255)
    a = np.array(img.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
    x, y = grid(n)
    value = np.clip(0.75 + 0.25 * np.sign(x - 0.05 * y), 0.5, 1)   # two-tone facet
    save("shard", a, value)


def flip_explosion_4x4(n=1024, seed=21):
    """16 frames: flash -> fireball -> breaking up into smoke. 256 px cells with 12 px spacing."""
    cell, pad = n // 4, 12
    sheet = np.zeros((n, n, 4), np.float32)
    nz = noise(cell - 2 * pad, 5, seed, 5)
    x, y = grid(cell - 2 * pad)
    r = np.sqrt(x * x + y * y)
    for f in range(16):
        k = f / 15
        radius = 0.35 + 0.6 * (1 - (1 - k) ** 2)
        edge = np.clip((radius - r * (1 + 0.5 * (nz - 0.5) * (0.4 + k))) * 6, 0, 1)
        holes = np.clip((nz - k * 0.75) * 4, 0, 1) if k > 0.35 else 1
        a = edge * holes * (1 - max(0, k - 0.7) / 0.3 * 0.9)
        v = np.clip(1.15 - k * 0.8 - r * 0.3 + 0.2 * nz, 0.2, 1)
        cx, cy = (f % 4) * cell + pad, (f // 4) * cell + pad
        sheet[cy:cy + cell - 2 * pad, cx:cx + cell - 2 * pad] = np.dstack([v, v, v, a])
    Image.fromarray((sheet * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "flip_explosion_4x4.png"))


def emoji_sparkle(n=256):
    """Chunky cartoon sparkle with a dark outline baked into value (brainrot tier reads on any background)."""
    img = Image.new("L", (n, n), 0)
    val = Image.new("L", (n, n), 0)
    c = n / 2
    def star(scale):
        pts = []
        for i in range(8):
            a = math.pi * i / 4 - math.pi / 2
            R = (0.46 if i % 2 == 0 else 0.13) * n * scale
            pts.append((c + math.cos(a) * R, c + math.sin(a) * R))
        return pts
    ImageDraw.Draw(img).polygon(star(1.0), fill=255)
    ImageDraw.Draw(val).polygon(star(0.8), fill=255)
    a = np.array(img.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    v = 0.25 + 0.75 * np.array(val.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    save("emoji_sparkle", a, v)


def contact_sheet():
    names = sorted(f for f in os.listdir(OUT) if f.endswith(".png") and not f.startswith("_"))
    cell = 220
    cols = 5
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 24)), (24, 26, 34))
    d = ImageDraw.Draw(sheet)
    for i, name in enumerate(names):
        im = Image.open(os.path.join(OUT, name)).convert("RGBA")
        im.thumbnail((cell - 20, cell - 20))
        tint = Image.new("RGBA", im.size, (110, 200, 255, 255))
        tint.putalpha(im.getchannel("A"))
        x, y = (i % cols) * cell + 10, (i // cols) * (cell + 24) + 10
        sheet.paste(tint, (x + (cell - 20 - im.width) // 2, y + (cell - 20 - im.height) // 2), tint)
        d.text((x, y + cell - 14), name[:-4], fill=(220, 220, 230))
    sheet.save(os.path.join(OUT, "_sheet.png"))


if __name__ == "__main__":
    for fn in (glow_soft, glint_star4, spark_streak, ring_thin, ring_runes, slash_crescent, smoke_puff,
               lightning_strip, energy_noise, star_field, shard, flip_explosion_4x4, emoji_sparkle):
        fn()
    contact_sheet()
    print("textures:", sorted(os.listdir(OUT)))
