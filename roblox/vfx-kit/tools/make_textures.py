"""Make VfxKit's own VFX textures (white/greyscale on transparent; colour comes from code).

    python3 tools/make_textures.py [--set2 | --set3 | --set4]   -> textures/*.png + textures/_sheet.png (contact sheet)
Upload the PNGs in Studio (Asset Manager / Bulk Import) and paste the ids into src/VfxKit/Textures.luau.
Rules: soft edges (no hard cut-outs), alpha carries the shape, RGB stays white so Color tints it,
power-of-two sizes, flipbooks 1024 x 1024 with spacing between frames.
"""
import math, os, random, sys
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


# --- second set (2026-12-23): the kinds of pictures strong effects use: blurred swirls, dissolving flipbooks, electric webs ---
def smooth(a, b, x): t = np.clip((x - a) / np.where(np.abs(np.subtract(b, a)) < 1e-6, 1e-6, np.subtract(b, a)), 0, 1); return t * t * (3 - 2 * t)


def polar(n):
    x, y = grid(n); return np.hypot(x, y), np.arctan2(y, x)


def sample(field, u, v):      # field read at any place, wraps around, bilinear
    n = field.shape[0]; u = (u % 1) * n; v = (v % 1) * n; i, j = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - i, v - j; i %= n; j %= n; i2, j2 = (i + 1) % n, (j + 1) % n
    return (field[j, i] * (1 - fu) + field[j, i2] * fu) * (1 - fv) + (field[j2, i] * (1 - fu) + field[j2, i2] * fu) * fv


def tile(n, scale, seed, octaves=4):      # noise that repeats without a seam
    rng = np.random.default_rng(seed); out = np.zeros((n, n)); tot = 0
    for o in range(octaves):
        s = scale * 2 ** o; small = rng.random((s, s)); y, x = np.mgrid[0:n, 0:n] / n; u, v = x * s, y * s; i, j = u.astype(int), v.astype(int); fu, fv = smooth(0, 1, u - i), smooth(0, 1, v - j); i2, j2 = (i + 1) % s, (j + 1) % s; i %= s; j %= s
        out += .5 ** o * ((small[j, i] * (1 - fu) + small[j, i2] * fu) * (1 - fv) + (small[j2, i] * (1 - fu) + small[j2, i2] * fu) * fv); tot += .5 ** o
    return out / tot


def streaks(n, seed, arcs, r0, width, tail):      # many thin arcs with a bright head and a long fading tail
    r, a = polar(n); out = np.zeros((n, n)); rng = np.random.default_rng(seed)
    for _ in range(arcs):
        R = r0 + rng.normal(0, width); w = rng.uniform(.004, .022); st = rng.normal(0, .5); L = tail * rng.uniform(.5, 1.1); d = (a - st) % (2 * np.pi); out += rng.uniform(.15, .6) * np.exp(-((r - R - .02 * np.sin(d)) / w) ** 2) * smooth(0, .25, d) * np.clip(1 - d / L, 0, 1) ** 1.4
    return 1 - np.exp(-out)


def swirl_arc(n=1024): save("swirl_arc", streaks(n, 4, 60, .8, .05, 2.6))


def swirl_ring(n=1024): save("swirl_ring", np.maximum.reduce([np.rot90(streaks(n, 10 + k, 34, .8 - .03 * k, .045, 3.4), k) for k in range(3)]))


def rays_burst(n=512):
    r, a = polar(n); f = tile(256, 14, 5, 3); s = sample(f, a / (2 * np.pi), np.full_like(a, .3)); L = .35 + .6 * sample(f, a / (2 * np.pi), np.full_like(a, .7)); save("rays_burst", smooth(.45, .75, s) * smooth(.02, .16, r) * np.clip(1 - r / L, 0, 1) ** 1.3 * 1.5)


def web_electric(n=512):
    x, y = grid(n); f, g = tile(256, 4, 8, 5), tile(256, 4, 9, 4); u, v = x * .5 + .5, y * .5 + .5; k = sample(f, u + .2 * sample(g, u, v), v + .2 * sample(g, v, u)); line = np.exp(-(np.abs(k - .5) / .012) ** 1.0) + .35 * np.exp(-(np.abs(k - .5) / .05)); save("web_electric", line * smooth(1, .35, np.hypot(x, y)))


def dust_ring(n=1024):
    rng = np.random.default_rng(3); im = np.zeros((n, n))
    for _ in range(1500):
        R = np.clip(rng.normal(.62, .16), .1, .93); t = rng.uniform(0, 2 * np.pi); cx, cy = [int((1 + R * q(t)) * n / 2) for q in (np.cos, np.sin)]; q = int(rng.integers(2, 5)); yy, xx = np.mgrid[-q * 2:q * 2 + 1, -q * 2:q * 2 + 1]; y0, x0 = cy - q * 2, cx - q * 2
        if 0 <= x0 and x0 + 4 * q < n and 0 <= y0 and y0 + 4 * q < n: im[y0:y0 + 4 * q + 1, x0:x0 + 4 * q + 1] += rng.random() ** 3 * np.exp(-(xx ** 2 + yy ** 2) / (q * .7) ** 2)
    r, a = polar(n); save("dust_ring", im + .16 * np.exp(-((r - .62) / .2) ** 2) * smooth(.35, .7, sample(tile(256, 5, 2), a / 6.2832 + r * .3, r)))


def nebula(n=512):
    x, y = grid(n); f, g = tile(256, 3, 21, 6), tile(256, 3, 22, 4); u, v = x * .5, y * .5; w = sample(g, u, v); k = sample(f, u + .35 * w, v - .35 * w); save("nebula", smooth(.38, .72, k) * smooth(1, .2, np.hypot(x, y)) * 1.1, .6 + .4 * k)


def frames(name, fn, n=1024, g=4):      # one 4x4 flipbook; fn(x, y, t) -> alpha or (alpha, value); every frame fades out before its border
    c = n // g; out = np.zeros((n, n)); val = np.ones((n, n)); x, y = grid(c); edge = smooth(.97, .84, np.maximum(abs(x), abs(y)))
    for k in range(g * g):
        r = fn(x / .92, y / .92, k / (g * g - 1)); al, v = r if isinstance(r, tuple) else (r, 1); j, i = divmod(k, g); out[j * c:(j + 1) * c, i * c:(i + 1) * c] = np.clip(al, 0, 1) * edge; val[j * c:(j + 1) * c, i * c:(i + 1) * c] = v
    save(name, out, val)


def flip_smoke_4x4():      # puff that swells and breaks up
    f, g = tile(256, 3, 31, 6), tile(256, 4, 32, 4)
    def fr(x, y, t):
        u, v = x * .35, y * .35 + t * .12; k = sample(f, u + .25 * sample(g, u, v + t * .1), v); r = np.hypot(x, y) / (.38 + .5 * t ** .6); body = smooth(1.05, .25, r + (k - .5) * 1.5); return body * smooth(t * .62 - .12, t * .62 + .1, k) * (1 - t ** 3), .55 + .45 * smooth(.6, -.7, y + (k - .5))
    frames("flip_smoke_4x4", fr)


def flip_flame_4x4():      # tongue of fire that rises and tears off
    f, g = tile(256, 4, 41, 5), tile(256, 5, 42, 4)
    def fr(x, y, t):
        h = np.clip((1 - y) / 2, 0, 1); k = sample(f, x * .4, y * .4 + t * .9); q = sample(g, x * .5, y * .5 + t * 1.4); w = (.5 * (1 - h) ** .7 + .05) * smooth(-.02, .3, h) * (.6 + .8 * k); b = smooth(w, w * .3, abs(x + (q - .5) * .8 * h)); return b * smooth(h * .55 + t * .35 - .1, h * .55 + t * .35 + .12, k + .18) * smooth(0, .1, t + .05) * (1 - t ** 4), .7 + .3 * b
    frames("flip_flame_4x4", fr)


def flip_wisp_ring_4x4():      # ring of torn wisps, turns and dissolves
    f = tile(256, 6, 51, 4)
    def fr(x, y, t):
        r, a = np.hypot(x, y), np.arctan2(y, x); u = a / (2 * np.pi); k = sample(f, u * 1 + t * .12 + r * .35, r * .8); R = .66 + .2 * t ** .5 + (k - .5) * .22; return (np.exp(-((r - R) / (.035 + .05 * k)) ** 2) + .5 * np.exp(-((r - R + .1) / .03) ** 2)) * smooth(.28 + .4 * t, .5 + .4 * t, sample(f, u * 2 + t * .1, r * .3 + t * .25)) * smooth(0, .08, t + .03)
    frames("flip_wisp_ring_4x4", fr)


def flip_bolt_4x4():      # branching lightning, a new shape every four frames, crackles away
    def fr(x, y, t):
        k = round(t * 15); rng = np.random.default_rng(60 + k // 4); c = x.shape[0]; im = Image.new("L", (c * 2, c * 2)); d = ImageDraw.Draw(im); P = lambda q: ((q[0] * .92 + 1) * c, (q[1] * .92 + 1) * c)
        def bolt(p, ang, L, w, depth):
            pts = [p]
            for _ in range(9): ang += rng.normal(0, .55); p = (p[0] + math.cos(ang) * L / 9, p[1] + math.sin(ang) * L / 9); pts.append(p); depth and rng.random() < .3 and bolt(p, ang + rng.choice((-1, 1)) * .8, L * .4, w * .55, depth - 1)
            d.line([P(q) for q in pts], fill=255, width=max(1, int(w * (1 - .2 * (k % 4)))), joint="curve")
        a0 = rng.uniform(0, 6.28); bolt((-.72 * math.cos(a0), -.72 * math.sin(a0)), a0, 1.45, 9, 2); im = im.resize((c, c), Image.LANCZOS); core = np.asarray(im) / 255.; soft = np.asarray(im.filter(ImageFilter.GaussianBlur(7))) / 255.; return (core + 1.3 * soft) * (1 - .22 * (k % 4))
    frames("flip_bolt_4x4", fr)


def flip_shock_4x4():      # impact: spiky star that opens into a torn ring
    f = tile(256, 9, 71, 3)
    def fr(x, y, t):
        r, a = np.hypot(x, y), np.arctan2(y, x); u = a / (2 * np.pi); k = sample(f, u * 2, np.full_like(r, .2)); o = .12 + .75 * t ** .45; e = o * (.72 + .5 * k); return smooth(e, e - .05, r) * smooth(e * t ** .5 * 1.05 - .12, e * t ** .5 * 1.05 + .02, r) * smooth(t * .75 - .2, t * .75, sample(f, u * 3, r * .5))
    frames("flip_shock_4x4", fr)


def star_impact(n=1024):      # comic hit: uneven sharp spikes, solid heart
    x, y = grid(n); rng = np.random.default_rng(12); out = smooth(.2, .15, np.hypot(x, y)); K = 13
    for k in range(K):
        t = (k + rng.uniform(-.3, .3)) * 2 * np.pi / K; L = .95 if k % 3 == 0 else rng.uniform(.4, .72); w = .085 if k % 3 == 0 else .06; d = x * np.cos(t) + y * np.sin(t); q = np.abs(-x * np.sin(t) + y * np.cos(t)); e = w * np.clip(1 - d / L, 0, 1) ** 1.25; out = np.maximum(out, smooth(e + .004, e - .004, q) * (d > 0) * (d < L))
    save("star_impact", out)


def flip_curtain_4x4():      # torn cloth of energy that stands up in ragged spikes and waves
    f, g = tile(256, 8, 81, 4), tile(256, 5, 82, 3)
    def fr(x, y, t):
        h = np.clip((1 - y) / 2, 0, 1); u = x * .5 + .5; T = np.full_like(x, 0); w = .02 * np.sin(h * 7 + t * 6.283)
        def cloth(o, up): k = sample(f, u * 1.7 + o + w + .03 * h, T + o * 3 + t * .2); q = sample(g, u * .6 + o, T + o + t * .12); top = np.clip((k - .3) * 2.3, 0, 1) ** 1.2 * (.45 + .75 * q) * up; return smooth(top + .012, top - .012, h)
        back, front = cloth(.13, 1.25), cloth(.57, .8); al = np.maximum(back * .5, front * .95) * smooth(1, .55, np.abs(x)) * smooth(0, .6, h) ** .8 * smooth(0, .15, t + .04) * smooth(1.02, .75, t); return al, .55 + .45 * front
    frames("flip_curtain_4x4", fr)


def flip_skin_4x4():      # licking edges of fire that crawl over a surface
    f, g = tile(256, 4, 91, 5), tile(256, 5, 92, 4)
    def fr(x, y, t):
        k = sample(f, x * .5 + .3 + .2 * sample(g, x * .5, y * .4 + t * .4), y * .35 + t * .3); b = np.exp(-(np.abs(k - .5) / .045) ** 1.3) + .5 * np.exp(-(np.abs(k - .58) / .02) ** 1.3) + .3 * smooth(.6, .72, k); return b * smooth(1, .45, np.hypot(x, y * .9)) * smooth(0, .15, t + .03) * (1 - t ** 3)
    frames("flip_skin_4x4", fr)


def vortex(n=1024):      # spiral arms that run into a dark hole
    r, a = polar(n); f = tile(256, 4, 101, 5); u = a / (2 * np.pi); tw = np.log(r + .06) * .55; k = sample(f, 2 * u + tw * 2, r * .35 + .1); fine = sample(f, 3 * u + tw * 3, r * 1.2); arm = .5 + .5 * np.cos(2 * a + tw * 4 * np.pi); save("vortex", smooth(.42, .85, .45 * arm + .45 * k + .3 * fine) * smooth(1, .6, r) * smooth(.08, .3, r), .55 + .45 * fine)


def disc_streak(n=1024):      # thin orbit lines: hot inside, broken outside, hollow middle
    r, a = polar(n); f = tile(256, 5, 111, 5); u = a / (2 * np.pi); lines = sample(f, u + .1, r * 7) * .7 + sample(f, u * 2, r * 16) * .5; save("disc_streak", smooth(.38, .75, lines + .35 * smooth(.75, .4, r)) * smooth(.36, .42, r) * smooth(1, .55, r))


def flip_crown_4x4():      # ring of fire tongues that lean and tear off outwards
    f = tile(256, 7, 121, 4)
    def fr(x, y, t):
        r, a = np.hypot(x, y), np.arctan2(y, x); R = .56; h = np.clip((r - R) / .42, 0, 1); u = a / (2 * np.pi) + .09 * h; k = sample(f, 2 * u, .2 + t * .35 - h * .25); q = sample(f, 5 * u, .6 + t * .5 - h * .5); tongue = smooth(h - .02, h + .12, (k - .28) * 1.5 + (q - .5) * .35) * (r > R); lip = np.exp(-((r - R) / .035) ** 2); inner = .35 * np.exp(-((r - R) / .1) ** 2) * (r < R); return np.maximum(np.maximum(tongue, lip), inner) * smooth(0, .12, t + .03) * smooth(1.02, .7, t)
    frames("flip_crown_4x4", fr)


def flip_slash_4x4():      # sword cut: sweeps in three frames, then the inside tears away
    f = tile(256, 5, 131, 4)
    def fr(x, y, t):
        X, Y = x, y - .13; r, a = np.hypot(X, Y * 1.35), np.arctan2(Y * 1.35, X); g = (a + 2.95) / 2.76; sweep = smooth(t * 5.5, t * 5.5 - .12, g) * (g > 0) * (g < 1); g = np.clip(g, 0, 1); w = .62 * np.clip(np.sin(np.pi * g ** .75), 0, 1) ** 1.2 * (1 - .5 * t); d = (.92 - r) / np.maximum(w, 1e-3); body = smooth(-.02, .03, .92 - r) * smooth(1, .55, d) * (w > .01); k = sample(f, g * .6, r * 5) * .75 + sample(f, g * 1.5, r * 2.2) * .25; tear = smooth(t * 1.05 - .28, t * 1.05 - .1, k + .4 * (1 - np.clip(d, 0, 1))); return body * sweep * tear * (1 - t ** 4), .7 + .3 * smooth(.6, .1, d)
    frames("flip_slash_4x4", fr)      # the streaks inside follow the cut


def disc_solid(n=512):      # filled disc with a clean edge (black hearts, planets)
    r, a = polar(n); save("disc_solid", smooth(.9, .84, r))


def flip_ice_4x4():      # ice crystals shoot out of the ground, stand, then crumble from the top
    rng = np.random.default_rng(141); f = tile(256, 6, 142, 4); C = sorted([(rng.uniform(-.5, .5), rng.uniform(.5, .95), rng.uniform(.09, .16), rng.uniform(0, .08)) for _ in range(9)], key=lambda c: c[1], reverse=True)
    def fr(x, y, t):
        h = (1 - y) / 2; al = np.zeros_like(x); va = np.zeros_like(x)
        for (x0, H, w, d) in C:
            H = (H * (1 - .45 * abs(x0) / .5)) * np.clip((t - d) / .13, 0, 1) ** .6
            if H < .02: continue
            u = (x - x0 * .8 - x0 * .75 * h) / w; e = np.clip((H - h) / .3, 0, 1) * (.75 + .25 * np.clip(h / .1, 0, 1)); m = smooth(e, e - .1, np.abs(u)) * (h < H); q = u / np.maximum(e, .02)
            tone = np.where(q < -.25, .95, np.where(q < .35, .72, .45)) + .3 * np.exp(-((q + .25) / .07) ** 2) + .25 * smooth(.75, .95, np.abs(q)); al = np.maximum(al * (1 - m), 0) + m * .94; va = va * (1 - m) + m * np.clip(tone, 0, 1)
        crumble = smooth(1.25 - t * 1.25, 1.1 - t * 1.25, h * .6 + sample(f, x, h * 2) * .5); return al * (crumble if t > .5 else 1) * smooth(0, .07, h), va
    frames("flip_ice_4x4", fr)


def frost_floor(n=1024):      # frost flower on the floor: feathered needles growing outwards
    r, a = polar(n); rng = np.random.default_rng(151); out = np.zeros_like(r); f = tile(256, 6, 152, 4); K = 22; x, y = r * np.cos(a), r * np.sin(a)
    for k in range(K):
        t = (k + rng.uniform(-.3, .3)) * 2 * np.pi / K; L = rng.uniform(.55, .95); d = x * np.cos(t) + y * np.sin(t); q = np.abs(-x * np.sin(t) + y * np.cos(t)); out = np.maximum(out, np.exp(-(q / (.012 * np.clip(1.15 - d / L, 0, 1) + 1e-4)) ** 2) * (d > 0) * (d < L))
        side = np.abs(((d - q * 1.1) / .06) % 1 - .5); reach = .13 * np.clip(1 - np.abs(d / L - .55) * 1.9, 0, 1); out = np.maximum(out, .8 * smooth(.16, .02, side) * (q < reach) * (d > .1) * (d < L))
    save("frost_floor", np.clip(out + .45 * smooth(1, .1, r) * smooth(.35, .75, sample(f, x, y)), 0, 1) * smooth(1, .8, r))


def flip_fireball_4x4():      # billowing fireball: bright lumps, dark cracks that take over, then holes
    f, g = tile(256, 4, 161, 5), tile(256, 7, 162, 4)
    def fr(x, y, t):
        x, y = x / .97, y / .97; r, a = np.hypot(x, y), np.arctan2(y, x); s = 1 / (.35 + .6 * t ** .5); wx, wy = x * s, y * s; n = sample(f, wx * .45 + .3, wy * .45 + t * .25); m = sample(g, wx * .5 + n * .4, wy * .5 + t * .35); lump = 1 - np.abs(n - .5) * 2.6; R = .32 + .56 * t ** .45; puff = 1 - np.abs(sample(f, .8 * np.cos(a) + .5, .8 * np.sin(a) + t * .2) - .5) * 3.2; edge = R * (.62 + .34 * puff + .28 * (sample(g, 1.1 * np.cos(a) + .2, 1.1 * np.sin(a) - t * .5) - .3)); body = smooth(edge + .015, edge - .04, r + .1 * (n - .5))
        hot = smooth(.42 + t * .55, .85 + t * .5, lump * .55 + m * .55 + .3 * (1 - r / R)); hole = smooth(t * 1.35 - .55, t * 1.35 - .4, m * .7 + n * .4); return body * hole * smooth(1, .86, r), .12 + .88 * hot
    frames("flip_fireball_4x4", fr)


SET2 = (swirl_arc, swirl_ring, rays_burst, web_electric, dust_ring, nebula, flip_smoke_4x4, flip_flame_4x4, flip_wisp_ring_4x4, flip_bolt_4x4, flip_shock_4x4, star_impact, flip_curtain_4x4, flip_skin_4x4, vortex, disc_streak, flip_crown_4x4, flip_slash_4x4, disc_solid, flip_ice_4x4, frost_floor, flip_fireball_4x4)


# --- third set (2026-12-28): the night sky, for the Star Tide aura ---
def grains(n, seed, count, big, wrap=False):      # stars of very different brightness: most faint, a few with a small halo
    rng = np.random.default_rng(seed); out = np.zeros((n, n)); y, x = np.mgrid[0:n, 0:n]
    for _ in range(count):
        m = rng.pareto(2.2) + .25; m = min(m, 4); px, py = rng.random(2) * n; w = big * n / 1024 * (.7 + .5 * m); k = int(w * 6) + 2; xs, ys = np.arange(int(px) - k, int(px) + k + 1), np.arange(int(py) - k, int(py) + k + 1)
        g = min(1, m * .45) * (np.exp(-((xs[None] - px) ** 2 + (ys[:, None] - py) ** 2) / w ** 2) + .18 * np.exp(-((xs[None] - px) ** 2 + (ys[:, None] - py) ** 2) / (w * 2.6) ** 2))
        if wrap: out[np.ix_(ys % n, xs % n)] += g
        else: ok = (ys >= 0) & (ys < n), (xs >= 0) & (xs < n); out[np.ix_(ys[ok[0]], xs[ok[1]])] += g[np.ix_(*ok)]
    return np.clip(out, 0, 1)


def galaxy_arms(n=1024):      # a galaxy from above: two winding arms with side branches, dust lanes on the inner edge, clumps of young stars, a soft heart
    r, a = polar(n); f, g = tile(n, 5, 71, 6), tile(n, 9, 72, 6); x, y = grid(n); warp = .3 * (f - .5) * (.4 + r) + .05 * np.sin(3 * a + 5 * r); turn = 3.1 * np.log(np.maximum(r, .02) / .09) + warp * 2.2
    arm = lambda p, w: np.exp(-((((a - turn - p + np.pi / 2) % np.pi) - np.pi / 2) / w) ** 2); fil = np.clip((g - .34) * 2.6, 0, 1)
    body = .85 * arm(0, .5) * (.3 + .95 * fil) + .5 * arm(.95, .36) * fil ** 1.5; lane = arm(-.36, .13) * np.clip((tile(n, 14, 73, 4) - .3) * 2.4, 0, 1); body = body * (1 - .8 * lane)
    fade = smooth(1.0, .5, r + .16 * (f - .5)) * smooth(.02, .2, r); heart = .95 * np.exp(-(r / .11) ** 1.4) + .3 * np.exp(-(r / .24) ** 2); st = grains(n, 74, 900, 1.5) * np.clip(body * 1.5 + .12, 0, 1) * smooth(1, .75, r)
    save("galaxy_arms", np.clip(1 - np.exp(-1.6 * body * fade - heart) + st, 0, 1))


def star_river(n=1024):      # the milky way as a ribbon, runs along X without a seam: bright flow, dark rifts that split it, threads that leave it, stars
    f, g, h = tile(n, 3, 81, 6), tile(n, 6, 82, 6), tile(n, 4, 83, 5); y = np.linspace(-1, 1, n)[:, None]; k = np.linspace(0, 2 * np.pi, n, endpoint=False)[None]; mid = .13 * np.sin(k + .8) + .05 * np.sin(2 * k + 2) + .02 * np.sin(5 * k) + .05 * (h - .5); q = y - mid
    flow = np.exp(-(q / .3) ** 2) * (.35 + 1.1 * np.clip((g - .3) * 2, 0, 1)); rift = np.exp(-((q - .3 * (f - .5)) / .055) ** 2) * np.clip((h - .3) * 3, 0, 1); halo = .28 * np.exp(-(q / .5) ** 2) * (.5 + f)
    thread = sum(k * np.exp(-((q - o - .32 * (np.roll(z, s, 1) - .5)) / .016) ** 2) * np.clip((np.roll(g, s, 1) - .36) * 4, 0, 1) for o, k, z, s in ((-.3, .8, f, 0), (.34, .7, h, 210), (.08, .7, g, 480), (-.13, .55, f, 700))); edge = smooth(1, .72, abs(y))
    save("star_river", np.clip((1 - np.exp(-.95 * flow * (1 - .85 * rift) - halo - thread)) * edge + 1.4 * grains(n, 84, 620, 2.4, True) * np.exp(-(q / .55) ** 2) * edge, 0, 1))


def tide_foam(n=1024):      # the shore of a round lake: three broken lines of foam, lace towards the middle, drops outside
    r, a = polar(n); f, g = tile(n, 6, 91, 5), tile(n, 14, 92, 5); w = r + .03 * (f - .5) + .022 * np.sin(a * 3 + 1) + .016 * np.sin(a * 5 + 3) + .01 * np.sin(a * 9 + 2); out = 0
    for R, wd, k, s in ((.86, .006, .8, 0), (.81, .005, .5, 130), (.73, .004, .3, 300)): e = w + .03 * (np.roll(g, s, 0) - .5) - R; out = out + k * (np.exp(-(e / wd) ** 2) + .4 * np.exp(-np.maximum(-e, 0) / .07) * (e < 0) * np.clip((np.roll(g, s, 1) - .42) * 4, 0, 1)) * np.clip((np.roll(f, s, 1) - .4) * 5, .06, 1)
    lace = np.exp(-(abs(g - .5) / .018) ** 2) * smooth(.45, .78, w) * smooth(.88, .8, w) * .16
    save("tide_foam", np.clip((1 - np.exp(-1.5 * out - lace)) * smooth(1, .93, r) + grains(n, 93, 500, 1.4) * smooth(.6, .85, r) * smooth(1, .92, r) * .8, 0, 1))


def tide_pool(n=512):      # the water itself: an even dark sheet with a soft, uneven shore
    r, a = polar(n); f = tile(n, 6, 91, 4); w = r + .03 * (f - .5) + .022 * np.sin(a * 3 + 1) + .016 * np.sin(a * 5 + 3) + .01 * np.sin(a * 9 + 2); save("tide_pool", smooth(.9, .74, w))


def comet(n=512):      # a falling star: hot head on the right, a tail that splits into threads
    x, y = grid(n); f = tile(n, 7, 95, 4); L = np.clip((.82 - x) / 1.75, 0, 1); wd = .012 + .1 * L ** .8; q = y + .1 * (f - .5) * L
    tail = 1.5 * np.exp(-(q / wd) ** 2) * (1 - L) ** 1.3 * (x < .84); thr = sum(np.exp(-((q - o * L) / .009) ** 2) * (1 - L) ** 1.3 for o in (-.16, -.07, .09, .18)) * (x < .8) * .6; head = np.exp(-(((x - .8) / .07) ** 2 + (y / .05) ** 2)) * 1.4 + .3 * np.exp(-(((x - .78) / .16) ** 2 + (y / .13) ** 2))
    save("comet", np.clip(1 - np.exp(-1.5 * tail - thr - 1.6 * head), 0, 1) * smooth(1, .9, abs(x)) * smooth(1, .85, abs(y)))



def star_panel(n=512):      # one of eight cloths of an umbrella made of night sky: X from the top to the rim, ribs of light along both edges, a hem that swings inwards, a star at each tip
    x, y = grid(n); u = (x + 1) / 2; f, g = tile(n, 3, 101, 5), tile(n, 6, 102, 5); hem = .93 - .11 * (1 - y ** 2); inside = smooth(.012, 0, u - hem); e = 1 - abs(y)
    cloud = .1 + .5 * np.clip((f - .36) * 2.6, 0, 1) * np.clip((g - .25) * 2, 0, 1); rib = np.exp(-(e / .03) ** 2) + .35 * np.exp(-e / .1); line = np.exp(-((u - hem) / .009) ** 2) + .4 * np.exp(-np.maximum(hem - u, 0) / .035) * inside
    tip = 1.3 * np.exp(-((u - .925) ** 2 / .0007 + e ** 2 / .012)) + .5 * np.exp(-abs(u - .925) / .012 - e / .5) + .5 * np.exp(-abs(u - .925) / .05 - e / .03)
    save("star_panel", np.clip((cloud * (.45 + .75 * u) + rib * .8) * inside + line * .9 + tip + grains(n, 104, 150, 1.5) * inside, 0, 1) * smooth(0, .02, u) * smooth(1, .985, u))


SET3 = (galaxy_arms, star_river, tide_foam, tide_pool, comet, star_panel)


# --- fourth set (2026-12-28): pictures for auras that hug the body. They are made for a CROWD: 20 on top of each other must look like one mass, never like stickers ---
def flip_puff_4x4():      # a shapeless lick of fire: swells fast, tears into rags from below, gone at the end
    f, g = tile(256, 3, 201, 5), tile(256, 5, 202, 4)
    def fr(x, y, t):
        y = y + .16 * t; q = sample(g, x * .45 + .1, y * .45 + t * .55); k = sample(f, x * .42 + (q - .5) * .35, y * .38 + t * .75); grow = .30 + .5 * smooth(0, .3, t) - .12 * t; r = np.hypot(x * (1.05 + .25 * smooth(.2, -.6, y)), y * .92)
        ins = grow - r + (k - .5) * 1.1 + (q - .5) * .55 + (sample(g, x * .9 + .3, y * .8 + t * 1.1) - .5) * .28 - .55 * smooth(.45, 1, t) * (1.25 - k) - .25 * smooth(.35, 1, t) * smooth(-.4, .6, y); ins = np.minimum(ins, .9 - np.maximum(abs(x), abs(y)))
        return np.maximum(smooth(0, .07, ins), .3 * smooth(-.16, .03, ins)) * smooth(0, .06, t + .02) * (1 - smooth(.9, 1, t)), .52 + .48 * smooth(.0, .26, ins + (sample(g, x * .7 + .5, y * .6 + t * .9) - .5) * .75)
    frames("flip_puff_4x4", fr)


def flip_arcs_4x4():      # a small nest of lightning: every picture has a NEW path, thin and hot, ends run out before the border
    def fr(x, y, t):
        k = round(t * 15); rng = np.random.default_rng(700 + k); c = x.shape[0]; S = 4; im = Image.new("L", (c * S, c * S)); d = ImageDraw.Draw(im); fat = (1.25, 1, 1, .8)[k % 4] * (.6 if k > 12 else 1)
        def bolt(p, a, L, w, depth):      # big bends first, small teeth on top: teeth alone look like fur
            n = max(3, int(L / .1)); bend = rng.normal(0, .5); pts = [p]
            for i in range(n):
                if rng.random() < .3: bend = rng.normal(0, .75)
                b = a + bend + rng.normal(0, .42); q = (p[0] + math.cos(b) * L / n, p[1] + math.sin(b) * L / n)
                if max(abs(q[0]), abs(q[1])) > .84: break
                p = q; pts.append(p)
                if depth and rng.random() < .24: bolt(p, b + rng.choice((-1, 1)) * rng.uniform(.5, 1.1), L * rng.uniform(.3, .5), w * .6, depth - 1)
            for i in range(len(pts) - 1): d.line([tuple((v * .92 + 1) * c * S / 2 for v in q) for q in pts[i:i + 2]], fill=255, width=max(1, round(w * S * fat * (1 - .75 * i / len(pts)))))
        a0 = rng.uniform(0, 6.28)
        for j in range(3): a = a0 + j * 2.09 + rng.normal(0, .35); bolt((math.cos(a) * .06, math.sin(a) * .06), a, rng.uniform(.75, 1.15), 3.6, 2)
        im = im.resize((c, c), Image.LANCZOS); core = np.asarray(im) / 255.; soft = np.asarray(im.filter(ImageFilter.GaussianBlur(5))) / 255.; return (core * 1.15 + .9 * soft) * (1 if k < 13 else (.75, .45, 0)[k - 13])
    frames("flip_arcs_4x4", fr)


def flip_stardust_4x4():      # a thin cloud full of stars that twinkle one after the other (endless loop)
    f, g = tile(256, 3, 221, 5), tile(256, 4, 222, 4); rng = np.random.default_rng(223); st = [(*(rng.normal(0, .36, 2)), rng.uniform(.010, .021), rng.uniform(0, 1), rng.random() ** 2) for _ in range(46)]
    def fr(x, y, t):
        t = t * 15 / 16; u = .10 * math.cos(6.2832 * t), .10 * math.sin(6.2832 * t); k = sample(f, x * .36 + u[0] + .2 * sample(g, x * .3 - u[1], y * .3), y * .36 + u[1]); r = np.hypot(x, y); al = .42 * smooth(.42, .78, k + .16 * (1 - r)) * smooth(.92, .15, r)
        for sx, sy, w, ph, big in st:
            if max(abs(sx), abs(sy)) > .8: continue
            on = max(0, math.cos(6.2832 * (t - ph))) ** 3; dx, dy = x - sx, y - sy; al = al + on * (np.exp(-(dx * dx + dy * dy) / (w * w)) * 1.3 + (big > .55) * .9 * (np.exp(-abs(dx) / .05 - abs(dy) / .007) + np.exp(-abs(dy) / .05 - abs(dx) / .007)))
        return al, .8 + .2 * smooth(.2, .6, al)
    frames("flip_stardust_4x4", fr)


def flip_mist_4x4():      # cold breath: soft veils that sink and thin out, with a few sharp ice needles inside
    f, g = tile(256, 3, 241, 5), tile(256, 6, 242, 3); rng = np.random.default_rng(243); nd = [(*(rng.normal(0, .3, 2)), rng.uniform(0, 3.14), rng.uniform(.06, .13), rng.uniform(.15, .7)) for _ in range(9)]
    def fr(x, y, t):
        q = sample(g, x * .3, y * .3 - t * .2); k = sample(f, x * .34 + (q - .5) * .4, y * .3 - t * .35); r = np.hypot(x, y * 1.05) / (.45 + .42 * t ** .6); al = .75 * smooth(1.02, .15, r + (k - .5) * 1.1) * smooth(.3 + .3 * t, .62 + .3 * t, k + .22) * smooth(0, .12, t + .02) * (1 - t ** 2)
        for sx, sy, a, L, at in nd:
            on = max(0, 1 - abs(t - at) / .22); dy = y - sy - .12 * (t - at); dx = x - sx; al = np.maximum(al, on * smooth(1, .55, abs(dx * math.cos(a) + dy * math.sin(a)) / L + abs(-dx * math.sin(a) + dy * math.cos(a)) / .016))
        return al, .8 + .2 * smooth(.3, .8, al)
    frames("flip_mist_4x4", fr)


def soft_band(w=128, h=256):      # light around a beam: the same everywhere along Y, soft towards the left and right edge, so short pieces join without a step. Upright: Roblox lays the TOP edge of a beam picture at Attachment0
    x = np.linspace(-1, 1, w)[None, :] * np.ones((h, 1)); save("soft_band", (.75 * np.exp(-(x / .34) ** 2) + .45 * np.exp(-(x / .10) ** 2)) * smooth(1, .7, abs(x)))


SET4 = (soft_band, flip_puff_4x4, flip_arcs_4x4, flip_stardust_4x4, flip_mist_4x4)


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
    for fn in SET4 if "--set4" in sys.argv else SET3 if "--set3" in sys.argv else SET2 if "--set2" in sys.argv else (glow_soft, glint_star4, spark_streak, ring_thin, ring_runes, slash_crescent, smoke_puff,
               lightning_strip, energy_noise, star_field, shard, flip_explosion_4x4, emoji_sparkle, *SET2, *SET3, *SET4):
        fn()
    contact_sheet()
    print("textures:", sorted(os.listdir(OUT)))
