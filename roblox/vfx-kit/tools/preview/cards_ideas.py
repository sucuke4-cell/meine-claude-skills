"""own playing cards for the idea picture: python3 cards_ideas.py <texture folder>. Every picture is drawn here, 512 x 736"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = 2; W, H = 512 * S, 736 * S; out = sys.argv[1]; GOLD, INK, PAPER = '#d9a63c', '#231c2c', '#fbf3e2'
FONT = next(f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf') if __import__('os').path.exists(f)); F = lambda s: ImageFont.truetype(FONT, s * S)
P = lambda L, cx, cy, k=1: [((cx + x * k) * S, (cy + y * k) * S) for x, y in L]
def curve(pts, n=14):   # smooth closed outline through the points
    o, m = [], len(pts)
    for i in range(m):
        a, b, c, d = (pts[(i + j - 1) % m] for j in range(4))
        for q in range(n):
            t = q / n; o.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return o
def glow(im, draw, r, c):
    l = Image.new('RGBA', im.size, c + '00' if len(c) == 7 else c); draw(ImageDraw.Draw(l)); im.alpha_composite(l.filter(ImageFilter.GaussianBlur(r * S)))
def base(c1, c2):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = lambda m, r, f: d.rounded_rectangle([m * S, m * S, W - m * S, H - m * S], r * S, fill=f); R(4, 44, GOLD); R(13, 37, PAPER); R(32, 24, GOLD)
    g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g); a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (c1, c2))
    for y in range(H): k = min(1, math.hypot(y / H - .46, 0) * 2.0); gd.line([(0, y), (W, y)], fill=tuple(int(p + (q - p) * k) for p, q in zip(a, b)) + (255,))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([38 * S, 38 * S, W - 38 * S, H - 38 * S], 19 * S, fill=255); im.paste(g, (0, 0), m); d = ImageDraw.Draw(im)
    for i in range(48):   # fine rays from the middle
        t = i / 48 * math.tau; d.line([((256 + 120 * math.cos(t)) * S, (330 + 120 * math.sin(t)) * S), ((256 + (186 if i % 2 else 172) * math.cos(t)) * S, (330 + (186 if i % 2 else 172) * math.sin(t)) * S)], fill=GOLD, width=3 * S)
    d.ellipse([(256 - 166) * S, (330 - 166) * S, (256 + 166) * S, (330 + 166) * S], outline=GOLD, width=5 * S); return im
def finish(im, name, word):
    d = ImageDraw.Draw(im); f = F(76 if len(word) < 6 else 64); w = d.textlength(word, font=f); d.rounded_rectangle([66 * S, 566 * S, W - 66 * S, 672 * S], 18 * S, fill=INK, outline=GOLD, width=5 * S); d.text(((W - w) / 2, 570 * S), word, font=f, fill='#ffe9b4')
    for x, y in ((74, 76), (438, 76)): d.polygon(P([(0, -22), (15, 0), (0, 22), (-15, 0)], x, y), fill=GOLD)
    im.resize((512, 736), Image.LANCZOS).save(f'{out}/card_{name}.png')
fl = curve([(0, -150), (34, -86), (74, -56), (70, -10), (104, -34), (112, 40), (76, 104), (0, 128), (-76, 104), (-112, 36), (-92, -30), (-58, 2), (-56, -64), (-20, -90)])
im = base('#ff9a3c', '#8e1420'); d = ImageDraw.Draw(im); glow(im, lambda q: q.polygon(P(fl, 256, 336, 1.1), fill='#ffd060'), 14, '#ffd060'); d = ImageDraw.Draw(im); d.polygon(P(fl, 256, 336), fill='#d8262a'); d.polygon(P(fl, 256, 356, .76), fill='#ff7a22'); d.polygon(P(fl, 256, 382, .50), fill='#ffc23a'); d.polygon(P(fl, 256, 404, .26), fill='#fff3c0'); finish(im, 'flame', 'FLAME')
im = base('#8fe4ff', '#12407e'); glow(im, lambda q: q.ellipse([(256 - 110) * S, (330 - 110) * S, (256 + 110) * S, (330 + 110) * S], fill='#e8fbff'), 30, '#e8fbff'); d = ImageDraw.Draw(im)
for w_, c in ((24, '#1a5aa0'), (13, '#ffffff')):
    for i in range(6):
        t = i / 6 * math.tau + math.pi / 6; X = lambda r, a: ((256 + r * math.cos(t + a)) * S, (330 + r * math.sin(t + a)) * S); d.line([X(0, 0), X(140, 0)], fill=c, width=w_ * S); d.ellipse([X(140, 0)[0] - w_ * S / 2, X(140, 0)[1] - w_ * S / 2, X(140, 0)[0] + w_ * S / 2, X(140, 0)[1] + w_ * S / 2], fill=c)
        for r, l in ((58, 34), (98, 38)):
            for s in (1, -1): b = X(r, 0); e = (b[0] + l * S * math.cos(t + s * .95), b[1] + l * S * math.sin(t + s * .95)); d.line([b, e], fill=c, width=w_ * S); d.ellipse([e[0] - w_ * S / 2, e[1] - w_ * S / 2, e[0] + w_ * S / 2, e[1] + w_ * S / 2], fill=c)
finish(im, 'frost', 'FROST')
bo = [(38, -156), (-84, 18), (-16, 18), (-46, 152), (88, -36), (18, -36), (78, -156)]; im = base('#ffe45a', '#6a3a9c'); glow(im, lambda q: q.polygon(P(bo, 256, 332, 1.1), fill='#ffffff'), 16, '#ffffff'); d = ImageDraw.Draw(im); d.polygon(P(bo, 262, 340, 1.12), fill='#4a2080'); d.polygon(P(bo, 256, 332), fill='#fff6c0'); d.polygon(P(bo, 260, 334, .62), fill='#ffffff'); finish(im, 'bolt', 'BOLT')
sh = curve([(0, -146), (60, -118), (118, -112), (116, -10), (74, 86), (0, 146), (-74, 86), (-116, -10), (-118, -112), (-60, -118)]); im = base('#8af0c0', '#0e5a5a'); d = ImageDraw.Draw(im); d.polygon(P(sh, 260, 338, 1.04), fill='#0a3a40'); d.polygon(P(sh, 256, 330), fill=GOLD); d.polygon(P(sh, 256, 330, .86), fill='#1f8a7c'); d.polygon([p for p in P(sh, 256, 330, .86) if p[0] >= 256 * S] + [((256) * S, (330 - 126) * S)], fill='#3cc0a0'); st = [(0 + (62 if i % 2 == 0 else 26) * math.sin(i / 10 * math.tau), -(62 if i % 2 == 0 else 26) * math.cos(i / 10 * math.tau)) for i in range(10)]; d.polygon(P(st, 256, 322), fill='#fff0b8'); finish(im, 'shield', 'SHIELD')
im = base('#f0a0d8', '#4a1a6a'); d = ImageDraw.Draw(im)
for x, c, c2 in ((-52, '#f6ecff', '#8a3ab8'), (52, INK, '#ffd0f0')):   # two masks, one light, one dark
    m = curve([(-78, -92), (0, -112), (78, -92), (84, 6), (48, 86), (0, 118), (-48, 86), (-84, 6)]); y = 316 if x < 0 else 346; d.polygon(P(m, 256 + x, y, 1.06), fill=GOLD); d.polygon(P(m, 256 + x, y), fill=c)
    for s in (-1, 1): d.polygon(P(curve([(-26, 4), (0, -16), (28, -2), (0, 16)]), 256 + x + 36 * s, y - 22), fill=c2)
    d.line(P([(-34, 46), (-14, 62), (14, 62), (34, 46)], 256 + x, y), fill=c2, width=9 * S, joint='curve')
finish(im, 'twin', 'TWIN')
# back side, the same for all: nobody can see what comes
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = lambda m, r, f, **k: d.rounded_rectangle([m * S, m * S, W - m * S, H - m * S], r * S, fill=f, **k); R(4, 44, GOLD); R(13, 37, PAPER); R(32, 24, GOLD); R(38, 19, '#a81c34')
for y in range(-2, 24):
    for x in range(-2, 16):
        cx, cy = x * 40 + (20 if y % 2 else 0), y * 34
        if 66 < cx < 446 and 66 < cy < 670: d.polygon(P([(0, -14), (16, 0), (0, 14), (-16, 0)], cx, cy), fill='#c8344a')
d.rounded_rectangle([54 * S, 54 * S, W - 54 * S, H - 54 * S], 12 * S, outline=GOLD, width=4 * S)
sp = curve([(0, -112), (40, -58), (92, -4), (84, 54), (34, 62), (8, 34), (22, 96), (-22, 96), (-8, 34), (-34, 62), (-84, 54), (-92, -4), (-40, -58)]); d.ellipse([(256 - 146) * S, (368 - 146) * S, (256 + 146) * S, (368 + 146) * S], fill='#701024', outline=GOLD, width=8 * S); d.polygon(P(sp, 256, 366), fill='#ffd87a'); d.polygon(P(sp, 256, 366, .72), fill='#a81c34'); d.polygon(P(sp, 256, 366, .44), fill='#ffd87a'); im.resize((512, 736), Image.LANCZOS).save(f'{out}/card_back.png')
# small cards of the deck: number cards with the four signs
SUIT = dict(s=sp, h=curve([(0, 100), (-84, 14), (-92, -44), (-46, -82), (0, -40), (46, -82), (92, -44), (84, 14)]), d=[(0, -112), (76, 0), (0, 112), (-76, 0)])
for i, (n, k, c) in enumerate((('A', 's', INK), ('7', 'h', '#c8203a'), ('K', 'd', '#c8203a'), ('9', 's', INK))):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([4 * S, 4 * S, W - 4 * S, H - 4 * S], 44 * S, fill=GOLD); d.rounded_rectangle([14 * S, 14 * S, W - 14 * S, H - 14 * S], 36 * S, fill=PAPER); d.polygon(P(SUIT[k], 256, 368, 1.35), fill=c); d.text((44 * S, 24 * S), n, font=F(116), fill=c); d.polygon(P(SUIT[k], 86, 196, .36), fill=c); r = im.rotate(180); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([330 * S, 500 * S, W, H], fill=255); im.paste(r, (0, 0), m); im.resize((512, 736), Image.LANCZOS).save(f'{out}/card_n{i}.png')
