#!/usr/bin/env python3
"""delete_textures.py <out folder> [name ...]: pictures for Delete.luau. Own invented window, no real system is copied. In colour (Color = white) unless it says white.
  del_ask / del_run / del_hang / del_undo   1024 x 640: the window. YES stands left (x .08 to .46, y .66 to .88), the bar of the others is empty (x .07 to .93, y .52 to .70), the blocks are laid on it by the code
  del_cursor   256: arrow, the tip lies at the top left corner (.14, .08)
  del_code     1024, white: lines of invented signs, soft at the edges
  del_bits     4 x 4, white: squares that break into smaller squares, plays once
  del_ring     512, white: a hollow square, thin bright edge
  del_ghost    256, white: a square with a bright edge (one cube of light seen from the front)"""
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf
from wonder_textures import A, st, rng, put, small, C
F = {}
def tex(f): F[f.__name__] = f; return f
FT = lambda s, b=1: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf' % ('-Bold' if b else ''), s)
G, DK, MID, WH, RD = '#5affb0', '#0a1c22', '#12343a', '#f2fff9', '#ff6a5a'
def window(name, title, rows, buttons=(), bar=False, hot=G):
    W, H, k = 1024, 640, 2; im = Image.new('RGBA', (W * k, H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); z = lambda *a: [int(q * k) for q in a]
    d.rectangle(z(8, 8, W - 8, H - 8), fill=DK); 
    for y in range(120, H - 8, 6): d.line(z(12, y, W - 12, y), fill='#0c2229', width=2 * k)
    d.rectangle(z(8, 8, W - 8, 104), fill=hot); d.text(z(36, 26), title, font=FT(52 * k), fill=DK)
    for i in range(3): x = W - 72 - 62 * i; d.rectangle(z(x, 36, x + 40, 76), outline=DK, width=6 * k)
    d.line(z(W - 64, 44, W - 40, 68), fill=DK, width=6 * k); d.line(z(W - 40, 44, W - 64, 68), fill=DK, width=6 * k)
    d.rectangle(z(8, 8, W - 8, H - 8), outline=hot, width=8 * k)
    for (x, y, s, c, t) in rows: d.text(z(x, y), t, font=FT(s * k), fill=c)
    for (x0, y0, x1, y1, t, fill) in buttons:
        d.rectangle(z(x0 + 10, y0 + 10, x1 + 10, y1 + 10), fill='#050d10'); d.rectangle(z(x0, y0, x1, y1), fill=G if fill else MID, outline=G, width=6 * k); w = d.textlength(t, font=FT(62 * k)); d.text(((x0 + x1) / 2 * k - w / 2, (y0 + 28) * k), t, font=FT(62 * k), fill=DK if fill else G)
    if bar: d.rectangle(z(62, 326, W - 62, 456), fill='#061216', outline=hot, width=6 * k)
    a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; put(name, a[..., :3], a[..., 3])
@tex
def del_ask(): window('del_ask', 'DELETE OBJECT', [(60, 150, 58, WH, 'Really delete?'), (60, 246, 44, G, 'name:   enemy'), (60, 312, 44, G, 'blocks: 2048')], [(80, 420, 470, 566, 'YES', 1), (554, 420, 944, 566, 'NO', 0)])
@tex
def del_run(): window('del_run', 'DELETING ...', [(60, 150, 50, WH, 'enemy.block'), (60, 226, 44, G, 'and a bit of the world'), (60, 500, 40, '#8fdcc0', 'please do not run away')], bar=True)
@tex
def del_hang(): window('del_hang', '99 %', [(60, 150, 50, WH, 'one block is left'), (60, 226, 44, '#ffd27a', 'almost ... almost ...'), (60, 500, 40, '#ffe9b8', 'this can take 400 years')], bar=True, hot='#ffc04a')
@tex
def del_undo(): window('del_undo', 'UNDO', [(60, 170, 64, WH, 'Everything is back.'), (60, 280, 46, G, 'blocks: 2047 of 2048'), (60, 440, 42, '#8fdcc0', 'nobody will notice')], hot='#4ad8ff')
@tex
def del_cursor():
    n = 1024; P = np.array([(.14, .08), (.14, .80), (.315, .64), (.43, .90), (.56, .845), (.445, .59), (.68, .57)]) * n; m = np.zeros((n, n), np.float32); cv2.fillPoly(m, [P.astype(np.int32)], 1.); o = cv2.dilate(m, np.ones((61, 61))); im = np.ones((n, n, 3), np.float32) * C('#0a1c22'); im = im * (1 - m[..., None]) + np.array(C('#ffffff')) * m[..., None]; put('del_cursor', cv2.resize(im, (256, 256), interpolation=cv2.INTER_AREA), cv2.resize(o, (256, 256), interpolation=cv2.INTER_AREA))
@tex
def del_code():
    n = 1024; r = rng(3); im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); S = '[]{}<>()=+:;01/\\|_-#*'
    for j in range(38):
        x = 20 + 22 * int(r.integers(0, 5)); y = 16 + j * 26.4
        while x < n - 60:
            k = int(r.integers(2, 9)); v = int(r.choice([70, 120, 190, 255])); d.text((x, y), ''.join(r.choice(list(S), k)), font=FT(21), fill=v); x += 13 * k + 13 * int(r.integers(1, 5))
            if r.random() < .22: break
    a = np.asarray(im).astype(np.float32) / 255; u = np.linspace(-1, 1, n); e = st(1, .72, np.abs(u)); a = np.clip(a + .35 * gf(a, 3), 0, 1) * e[:, None] * e[None]; put('del_code', np.ones((n, n, 3), np.float32), a)
@tex
def del_bits():
    q = 256; out = np.zeros((q * 4, q * 4), np.float32); r = rng(5); P = r.uniform(-.55, .55, (26, 2)); s = r.uniform(.10, .30, 26); dr = r.uniform(.2, 1, 26)
    for k in range(16):
        t = k / 15; m = np.zeros((q, q), np.float32)
        for (x, y), z, d in zip(P, s, dr):
            for ex in ((0, 0),) if t < .4 * d else ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                w = z * (1 if t < .4 * d else .42) * (1 - st(.45, 1, t * (.6 + .5 * d))); o = 0 if t < .4 * d else z * .30 + (t - .4 * d) * .25; cx, cy = x * (.55 + .4 * t) + ex[0] * o, y * (.55 + .4 * t) + ex[1] * o; a, b = [np.round((np.array([cx, cy]) + f * w / 2 + 1) * q / 2 / 4) * 4 for f in (-1, 1)]
                if w > .015 and min(a) > 4 and max(b) < q - 4: m[int(a[1]):int(b[1]), int(a[0]):int(b[0])] = .55 + .45 * d
        out[q * (k // 4):q * (k // 4 + 1), q * (k % 4):q * (k % 4 + 1)] = m
    put('del_bits', np.ones((q * 4, q * 4, 3), np.float32), out)
@tex
def del_ghost():
    n = 256; u = np.abs(np.linspace(-1, 1, n)); d = np.maximum(u[:, None], u[None]); a = .22 * (d < .86) + .9 * ((d < .88) & (d > .74)); put('del_ghost', np.ones((n, n, 3), np.float32), np.clip(a + .4 * gf(a, 6), 0, 1).astype(np.float32))
@tex
def del_ring():
    n = 512; u = np.abs(np.linspace(-1, 1, n)); d = np.maximum(u[:, None], u[None]); e = ((d < .93) & (d > .885)).astype(np.float32); a = np.clip(e + .55 * gf(e, 9) + .12 * st(.45, .9, d) * (d < .9), 0, 1); put('del_ring', np.ones((n, n, 3), np.float32), a.astype(np.float32))
if __name__ == '__main__':
    A.OUT = sys.argv[1]; os.makedirs(A.OUT, exist_ok=True)
    for k in sys.argv[2:] or F: F[k](); print(k)
