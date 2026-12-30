"""VFX concept sheets for the 5 demos: avatar render + our textures composited (additive light, dark ink).
Concept art only (2D), to agree on the look before building the Luau effects."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.environ.get("W", ".") + "/vfxprev"   # poses.py writes the figures there first
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures")
W = H = 600
FONT = ImageFont.truetype("/home/user/ai-roblox-games/Tools/roblox-art-pipeline/art/ui/fonts/LuckiestGuy.ttf", 26)
SMALL = ImageFont.truetype("/home/user/ai-roblox-games/Tools/roblox-art-pipeline/art/ui/fonts/Nunito.ttf", 18)
_cache = {}


def tex(name):
    if name not in _cache:
        im = Image.open(f"{T}/{name}.png").convert("RGBA")
        _cache[name] = im
    return _cache[name]


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


class Frame:
    def __init__(self, bg_top="#141826", bg_bot="#2a3046", floor="#20263a"):
        y = np.linspace(0, 1, H)[:, None, None]
        a, b = np.array(hexc(bg_top)), np.array(hexc(bg_bot))
        self.img = np.broadcast_to(a * (1 - y) + b * y, (H, W, 3)).copy()
        fl = Image.new("L", (W, H), 0)
        ImageDraw.Draw(fl).ellipse((40, 430, 560, 560), fill=255)
        fl = np.array(fl.filter(ImageFilter.GaussianBlur(30)), np.float32)[:, :, None] / 255
        self.img = self.img * (1 - fl * 0.6) + np.array(hexc(floor)) * fl * 0.6

    def _layer(self, name, cx, cy, w, h, rot, crop=None):
        im = tex(name)
        if crop:
            im = im.crop(crop)
        im = im.resize((max(1, int(w)), max(1, int(h))), Image.BICUBIC)
        if rot:
            im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
        arr = np.array(im, np.float32) / 255
        x0, y0 = int(cx - arr.shape[1] / 2), int(cy - arr.shape[0] / 2)
        return arr, x0, y0

    def _region(self, arr, x0, y0):
        x1, y1 = x0 + arr.shape[1], y0 + arr.shape[0]
        sx0, sy0, sx1, sy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if sx0 >= sx1 or sy0 >= sy1:
            return None
        return arr[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0], (sy0, sy1, sx0, sx1)

    def glow(self, name, cx, cy, w, h=None, color="#ffffff", alpha=1.0, rot=0, crop=None):
        """Additive light (LightEmission 1)."""
        arr, x0, y0 = self._layer(name, cx, cy, w, h or w, rot, crop)
        r = self._region(arr, x0, y0)
        if not r:
            return
        a, (y0, y1, x0, x1) = r
        col = np.array(hexc(color))
        self.img[y0:y1, x0:x1] += a[:, :, :3] * col * (a[:, :, 3:4] * alpha)

    def ink(self, name, cx, cy, w, h=None, color="#0a1430", alpha=0.8, rot=0, crop=None):
        """Normal blend (dark ink, smoke)."""
        arr, x0, y0 = self._layer(name, cx, cy, w, h or w, rot, crop)
        r = self._region(arr, x0, y0)
        if not r:
            return
        a, (y0, y1, x0, x1) = r
        k = a[:, :, 3:4] * alpha
        col = np.array(hexc(color)) * (0.6 + 0.4 * a[:, :, :3])
        self.img[y0:y1, x0:x1] = self.img[y0:y1, x0:x1] * (1 - k) + col * k

    def ground(self, name, cx, cy, w, color, alpha=1.0, squash=0.32, rot=0, additive=True):
        im = tex(name).rotate(rot, resample=Image.BICUBIC) if rot else tex(name)
        im = im.resize((int(w), int(w * squash)), Image.BICUBIC)
        arr = np.array(im, np.float32) / 255
        x0, y0 = int(cx - arr.shape[1] / 2), int(cy - arr.shape[0] / 2)
        r = self._region(arr, x0, y0)
        if not r:
            return
        a, (y0, y1, x0, x1) = r
        self.img[y0:y1, x0:x1] += a[:, :, :3] * np.array(hexc(color)) * a[:, :, 3:4] * alpha

    def avatar(self, pose, cx=300, feet=500, height=330, behind_alpha=1.0):
        im = Image.open(f"{D}/pose_{pose}.png").convert("RGBA")
        bbox = im.getbbox(); im = im.crop(bbox)
        s = height / im.height
        im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        arr = np.array(im, np.float32) / 255
        x0, y0 = int(cx - arr.shape[1] / 2), int(feet - arr.shape[0])
        r = self._region(arr, x0, y0)
        a, (y0, y1, x0, x1) = r
        k = a[:, :, 3:4] * behind_alpha
        self.img[y0:y1, x0:x1] = self.img[y0:y1, x0:x1] * (1 - k) + a[:, :, :3] * k

    def tint(self, color, amount):
        self.img = self.img * (1 - amount) + np.array(hexc(color)) * amount

    def image(self, label):
        im = Image.fromarray((np.clip(self.img, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.text((16, 14), label, font=SMALL, fill=(230, 232, 240))
        return im


def sheet(title, sub, frames, path):
    pad = 12
    out = Image.new("RGB", (len(frames) * (W + pad) + pad, H + 96), (16, 17, 24))
    d = ImageDraw.Draw(out)
    d.text((pad + 4, 14), title, font=FONT, fill=(255, 226, 120))
    d.text((pad + 4, 50), sub, font=SMALL, fill=(200, 204, 220))
    for i, f in enumerate(frames):
        out.paste(f, (pad + i * (W + pad), 84))
    out.save(path, quality=88)


rng = random.Random(3)

# ---------------------------------------------------------------- 1 Brainrot aura (Tier 2): "Rainbow Party"
RAINBOW = ["#ff4d6d", "#ffa83a", "#ffe14d", "#4dff88", "#4dc9ff", "#a66bff"]
fr = []
f = Frame(); f.avatar("idle")
f.ground("ring_thin", 300, 500, 260, "#ffffff", 0.9)
for i in range(14):
    a = 2 * math.pi * i / 14
    f.ink("emoji_sparkle", 300 + math.cos(a) * 150, 330 + math.sin(a) * 140, 42, color=RAINBOW[i % 6], alpha=1)
f.glow("glow_soft", 300, 330, 380, color="#ff66cc", alpha=0.35)
fr.append(f.image("1  POP: sparkles burst out"))
f = Frame(); f.avatar("idle")
for i, c in enumerate(RAINBOW):
    f.ground("ring_thin", 300, 500, 150 + i * 22, c, 0.7)
for i in range(9):
    a = 2 * math.pi * i / 9 + 0.3
    y = 300 + math.sin(a * 2) * 70
    f.ink("emoji_sparkle", 300 + math.cos(a) * 125, y, 34 + 10 * (i % 3), color=RAINBOW[i % 6], alpha=1)
for i in range(5):                                   # star crown spinning above head
    a = 2 * math.pi * i / 5
    f.ink("emoji_sparkle", 300 + math.cos(a) * 55, 140 + math.sin(a) * 14, 30, color="#ffe14d")
fr.append(f.image("2  IDLE: bouncing rainbow sparkles + star crown"))
f = Frame(); f.avatar("idle", cx=360)
for i in range(10):
    x = 330 - i * 26
    f.ink("emoji_sparkle", x, 470 - (i % 2) * 30 - rng.uniform(0, 30), 36 - i * 2.5, color=RAINBOW[i % 6], alpha=1 - i * 0.07)
f.ground("ring_thin", 360, 500, 200, "#ffe14d", 0.8)
fr.append(f.image("3  RUN: sparkle trail behind"))
sheet("DEMO 1 - RAINBOW PARTY AURA (brainrot, Tier 2)",
      "Chunky cartoon sparkles with dark outline, rainbow hue cycle, bouncy timing. 3 emitters + 1 ring. Cheap on phones.",
      fr, f"{D}/concept_1_brainrot.jpg")

# ---------------------------------------------------------------- 2 Cosmic RNG aura (Tier 4): "Celestial Orrery"
fr = []
f = Frame("#07061a", "#1a1238", "#120d2a"); f.tint("#000000", 0.2)
for i in range(40):
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(60, 280)
    f.glow("glow_soft", 300 + math.cos(a) * r, 300 + math.sin(a) * r * 0.8, 16, color="#d8c8ff", alpha=0.9)
f.avatar("idle")
f.glow("glint_star4", 300, 300, 520, color="#fff2c8", alpha=0.9)
f.ground("ring_runes", 300, 500, 120, "#ffd27a", 1.0)
fr.append(f.image("1  ACTIVATION: stars implode, white flash"))
f = Frame("#07061a", "#1a1238", "#120d2a")
f.glow("star_field", 300, 260, 560, color="#b9a6ff", alpha=0.8)
f.glow("glow_soft", 300, 230, 300, 640, color="#6b4be6", alpha=0.75)          # light column
f.ground("ring_runes", 300, 500, 420, "#ffd27a", 1.0, rot=20)
f.ground("ring_thin", 300, 500, 470, "#8f6bff", 0.8)
f.avatar("idle")
f.glow("ring_runes", 300, 120, 170, 170, color="#ffd27a", alpha=0.85, rot=10)  # halo behind head
for i, (a, r, s, c) in enumerate(((0.35, 200, 74, "#ff9a5c"), (2.5, 215, 60, "#6bd6ff"), (4.4, 185, 50, "#e7b6ff"))):
    px, py = 300 + math.cos(a) * r, 300 + math.sin(a) * r * 0.35
    f.glow("glow_soft", px, py, s * 2.2, color=c, alpha=0.6)
    f.ink("glow_soft", px, py, s, color=c, alpha=1)
    f.glow("ring_thin", px, py, s * 1.9, s * 0.6, color="#ffffff", alpha=0.7, rot=-15)
fr.append(f.image("2  IDLE: rune circles, orbiting planets, light column"))
f = Frame("#07061a", "#1a1238", "#120d2a")
f.glow("star_field", 300, 260, 560, color="#b9a6ff", alpha=0.6)
f.ground("ring_runes", 300, 500, 420, "#ffd27a", 0.6, rot=60)
f.avatar("idle")
for i in range(18):
    f.glow("glint_star4", 300 + rng.uniform(-120, 120), 480 - i * 22, 26, color="#fff2c8", alpha=0.8 - i * 0.03)
fr.append(f.image("3  DEACTIVATE: planets fall in, stars rise and fade"))
sheet("DEMO 2 - CELESTIAL ORRERY AURA (RNG style, Tier 4)",
      "Original design: rotating rune ground circle + halo, 3 orbiting planets with rings, star column. Activation -> idle -> deactivation.",
      fr, f"{D}/concept_2_cosmic.jpg")

# ---------------------------------------------------------------- 3 Sword combo (Tier 3-4): "Tide Cutter"
fr = []
def sword(f, x0, y0, x1, y1):
    from PIL import Image as _I, ImageDraw as _D
    lay = _I.new("RGBA", (W, H), (0, 0, 0, 0)); d = _D.Draw(lay)
    d.line((x0, y0, x1, y1), fill=(30, 40, 52, 255), width=14)
    d.line((x0, y0, x1, y1), fill=(190, 255, 245, 255), width=4)
    d.line((x0 - 14, y0 + 10, x0 + 14, y0 - 10), fill=(184, 134, 46, 255), width=8)
    a = np.array(lay, np.float32) / 255
    k = a[:, :, 3:4]
    f.img = f.img * (1 - k) + a[:, :, :3] * k

for k, (label, rot, flip, cx) in enumerate((("1  SLASH 1: right to left", 18, False, 330), ("2  SLASH 2: left to right", -20, True, 330))):
    f = Frame(); f.avatar("slash"); sword(f, 352, 205, 470, 70)
    crop = None
    im_name = "slash_crescent"
    f.ink(im_name, cx + 46, 312, 560, 360, color="#041826", alpha=1.0, rot=rot + (180 if flip else 0))
    f.glow(im_name, cx + 40, 300, 540, 340, color="#2fd6c8", alpha=1.0, rot=rot + (180 if flip else 0))
    f.glow(im_name, cx + 40, 294, 500, 300, color="#ffffff", alpha=0.55, rot=rot + (180 if flip else 0))
    for i in range(10):
        f.glow("spark_streak", cx + 140 + rng.uniform(-40, 80), 300 + rng.uniform(-80, 60), 18, 60, color="#c8fff6", alpha=0.9, rot=rng.uniform(40, 80))
    fr.append(f.image(label))
f = Frame(); f.avatar("slash"); sword(f, 352, 205, 470, 70)
f.ink("slash_crescent", 346, 300, 660, 420, color="#041826", alpha=1.0, rot=0)
f.glow("slash_crescent", 340, 286, 570, 360, color="#2fd6c8", alpha=1.0)
f.glow("slash_crescent", 340, 282, 520, 320, color="#ffffff", alpha=0.75)
f.glow("glint_star4", 470, 300, 230, color="#ffffff", alpha=1)
f.ground("ring_thin", 420, 505, 360, "#2fd6c8", 0.9)
for i in range(16):
    f.glow("spark_streak", 470 + rng.uniform(-10, 110), 300 + rng.uniform(-70, 70), 16, 70, color="#c8fff6", alpha=0.9, rot=rng.uniform(50, 130))
f.tint("#bffcf4", 0.06)
fr.append(f.image("3  FINISHER: big arc + hit flash + ground ring + shake"))
sheet("DEMO 3 - TIDE CUTTER SWORD COMBO (battlegrounds style, Tier 3-4)",
      "Frontal crescents only (no 360 rings), 3 tones: white core / teal body / dark ink. Finisher bigger + flash + shake + hit-stop.",
      fr, f"{D}/concept_3_sword.jpg")

# ---------------------------------------------------------------- 4 Elemental special (Tier 4): "Frost Uppercut"
fr = []
f = Frame("#0b1624", "#1d3550", "#132538"); f.avatar("crouch")
for i in range(26):
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(60, 190)
    f.glow("spark_streak", 330 + math.cos(a) * r, 330 + math.sin(a) * r, 12, 46, color="#bff3ff", alpha=0.8, rot=-math.degrees(a) + 90)
f.glow("glow_soft", 360, 330, 150, color="#7fe0ff", alpha=0.9)
f.ground("ring_thin", 300, 505, 300, "#7fe0ff", 0.6)
fr.append(f.image("1  CHARGE: frost converges into the fist"))
f = Frame("#0b1624", "#1d3550", "#132538"); f.avatar("uppercut")
for i in range(6):                                    # ice spikes erupt in a line forward
    x = 360 + i * 44; h = 230 - i * 26
    f.ink("shard", x, 505 - h / 2, 110 - i * 10, h, color="#0b3550", alpha=1.0)
    f.glow("shard", x, 505 - h / 2, 96 - i * 9, h - 12, color="#9fe8ff", alpha=0.9)
f.glow("glint_star4", 345, 150, 260, color="#ffffff", alpha=1)
f.glow("glow_soft", 345, 160, 200, color="#7fe0ff", alpha=0.8)
f.ground("ring_thin", 330, 505, 330, "#bff3ff", 1)
fr.append(f.image("2  RELEASE: uppercut + ice spikes erupt forward"))
f = Frame("#0b1624", "#1d3550", "#132538"); f.avatar("idle")
for i in range(22):
    f.glow("shard", 420 + rng.uniform(-150, 150), 360 + rng.uniform(-200, 100), 20, 34, color="#dff9ff", alpha=0.8, rot=rng.uniform(0, 360))
for i in range(6):
    f.ink("smoke_puff", 330 + i * 46, 490, 160, 90, color="#d6f4ff", alpha=0.45)
fr.append(f.image("3  SHATTER: spikes burst into shards, cold mist"))
sheet("DEMO 4 - FROST UPPERCUT (elemental special, Tier 4)",
      "Anticipation -> charge -> release -> impact -> residual. Ice structure from the ground, not just particles on the hands.",
      fr, f"{D}/concept_4_frost.jpg")

# ---------------------------------------------------------------- 5 Cinematic transformation (Tier 5): "Storm Ascension"
fr = []
f = Frame("#101421", "#262c3d", "#1b2030"); f.avatar("crouch")
for i in range(3):
    f.ground("ring_thin", 300, 505, 220 + i * 90, "#9fb6ff", 0.6 - i * 0.15)
for i in range(8):
    f.ink("smoke_puff", 300 + rng.uniform(-200, 200), 490 + rng.uniform(-10, 10), 120, 70, color="#8a8f9e", alpha=0.5)
f.tint("#000000", 0.15)
fr.append(f.image("1  WIND-UP: crouch, wind rings, dust, sky darkens"))
f = Frame("#0d1020", "#20263a", "#1b2030")
f.glow("glow_soft", 300, 260, 230, 620, color="#ffe680", alpha=0.6)
for x, rot in ((260, 80), (340, 100), (300, 90)):
    f.glow("lightning_strip", x, 180, 380, 60, color="#fff6b0", alpha=1, rot=rot)
f.avatar("crouch")
f.glow("glint_star4", 300, 330, 380, color="#ffffff", alpha=0.9)
f.tint("#fff6c0", 0.08)
fr.append(f.image("2  STRIKE: 3 lightning bolts hit, light pillar"))
f = Frame("#0d1020", "#20263a", "#1b2030")
f.ground("ring_thin", 300, 505, 560, "#7fe0ff", 1)
f.ground("ring_runes", 300, 505, 300, "#ffe680", 0.8)
f.glow("glow_soft", 300, 300, 520, 560, color="#2a7fd6", alpha=0.55)
for side in (-1, 1):
    for j in range(3):
        f.glow("lightning_strip", 300 + side * (150 + j * 22), 250 + j * 60, 300, 46, color="#9fe8ff", alpha=0.9 - j * 0.2, rot=90 + side * (8 + j * 6))
f.avatar("rise")
for i in range(6):
    a = 2 * math.pi * i / 6
    f.glow("lightning_strip", 300 + math.cos(a) * 120, 300 + math.sin(a) * 120, 120, 30, color="#bff3ff", alpha=0.9, rot=math.degrees(a))
f.tint("#cfefff", 0.05)
fr.append(f.image("3  ASCEND: shockwave, new storm aura, flash + shake"))
sheet("DEMO 5 - STORM ASCENSION (cinematic transformation, Tier 5)",
      "4 stages over ~3.5 s: wind-up, lightning strike, burst, new aura loop. Camera push-in + colour grading pulse + shake.",
      fr, f"{D}/concept_5_transform.jpg")
print("concepts done")
