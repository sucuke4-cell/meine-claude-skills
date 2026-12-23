"""phone1 set: river street (near bank y<4), river (y 4..18), far bank with cottage. Units metres, z up. near houses face +y."""
from blend_kit import *
from PIL import ImageDraw, ImageFilter, ImageFont
import glob
R = random.Random(7)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

# ------------------------------------------------ painted pictures
def pic_window(i, warm=True):
    f = f'{OUT}/tex/win{i}.png'
    if os.path.exists(f): return f
    w, h = 256, 384; y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None]
    g = np.exp(-(((x - .5) / .55) ** 2 + ((y - .32) / .5) ** 2)); base = np.array([1., .60, .24]) * (.30 + .85 * g)[..., None]
    im = Image.fromarray((np.clip(base, 0, 1) * 255).astype('uint8')); d = ImageDraw.Draw(im)
    if i == 0: d.rectangle((60, 250, 200, 384), fill=(110, 55, 22)); d.ellipse((100, 170, 160, 235), fill=(255, 226, 160)); d.rectangle((126, 232, 134, 250), fill=(90, 50, 20))
    if i == 1: d.rectangle((30, 110, 226, 122), fill=(100, 50, 20)); [d.rectangle((38 + 17 * k, 110 - 34 - (k * 7) % 20, 51 + 17 * k, 110), fill=[(150, 50, 30), (60, 80, 70), (170, 110, 40), (90, 40, 50)][k % 4]) for k in range(11)]
    if i == 2: d.rectangle((90, 80, 166, 170), fill=(90, 48, 20)); d.rectangle((98, 88, 158, 162), fill=(190, 140, 80)); d.polygon([(95, 384), (105, 270), (150, 270), (160, 384)], fill=(110, 60, 25))
    def who(x, y, u, c=(52, 24, 14)): d.rounded_rectangle((x - .62 * u, y, x + .62 * u, y + 1.2 * u), .2 * u, fill=c); d.rectangle((x - u, y + 1.25 * u, x + u, y + 9 * u), fill=c); d.rectangle((x - 1.75 * u, y + 1.3 * u, x - 1.05 * u, y + 4 * u), fill=c); d.rectangle((x + 1.05 * u, y + 1.3 * u, x + 1.75 * u, y + 4 * u), fill=c)
    if i == 3: who(100, 150, 27); who(168, 215, 20)
    if i == 4: who(128, 170, 28)
    if i == 5: who(92, 230, 19); who(150, 140, 28, (64, 30, 17))
    im = im.filter(ImageFilter.GaussianBlur(3)); d = ImageDraw.Draw(im, 'RGBA')
    for s in (0, 1):   # curtains with folds
        for k in range(9):
            a = k * 7; c = 150 + int(50 * math.sin(k * 2.1)); xa = a if s == 0 else w - a - 8; d.rectangle((xa, 0, xa + 8, h), fill=(c + 40, int(c * .55), int(c * .26), 240))
    im.save(f); return f
def pic_text(name, txt, size, fg, bg, fs, border=None):
    f = f'{OUT}/tex/{name}.png'; im = Image.new('RGB', size, bg); d = ImageDraw.Draw(im); ft = ImageFont.truetype(FONT, fs)
    if border: d.rounded_rectangle((8, 8, size[0] - 9, size[1] - 9), 10, outline=border, width=5)
    b = d.textbbox((0, 0), txt, font=ft); d.text(((size[0] - b[2] - b[0]) / 2, (size[1] - b[3] - b[1]) / 2), txt, font=ft, fill=fg); im.save(f); return f
def pic_clock():
    f = f'{OUT}/tex/clock.png'; S = 1024; im = Image.new('RGB', (S, S), (252, 236, 200)); d = ImageDraw.Draw(im); c = S / 2; ft = ImageFont.truetype(FONT, 104)
    d.ellipse((14, 14, S - 14, S - 14), outline=(30, 24, 20), width=20)
    for k in range(60):
        a = math.radians(k * 6); r0 = .80 if k % 5 == 0 else .85; d.line([(c + math.sin(a) * c * r0, c - math.cos(a) * c * r0), (c + math.sin(a) * c * .91, c - math.cos(a) * c * .91)], fill=(30, 24, 20), width=16 if k % 5 == 0 else 6)
    for k in range(1, 13): a = math.radians(k * 30); d.text((c + math.sin(a) * c * .66, c - math.cos(a) * c * .66), str(k), font=ft, fill=(30, 24, 20), anchor='mm')
    im.save(f); return f

def mats():
    material('cobble', 'cobblestone_floor_08', 2.2, tint=(.60, .63, .70), sat=.7, res=2048)
    material('pave', 'concrete_pavement', 2.4, tint=(.62, .60, .58)); material('stone', 'stone_brick_wall_001', 2.4, tint=(1., .95, .9), gain=1.9, sat=.5); material('mossw', 'mossy_stone_wall', 2.4, gain=1.1)
    material('brick', 'red_brick_03', 1.5, tint=(1.0, .86, .80)); material('brickd', 'brick_wall_10', 2.2, gain=1.9); material('white', 'whitewashed_brick', 2.6, tint=(.95, .90, .84))
    material('teal', 'blue_plaster_weathered', 2.6, tint=(.62, .78, .80)); material('ochre', 'yellow_plaster', 2.8, tint=(1.25, 1.02, .8)); material('rose', 'painted_plaster_wall', 3., tint=(1., .62, .52)); material('cream', 'painted_plaster_wall', 3., tint=(1.1, 1., .84))
    material('slate', 'grey_roof_tiles_02', 2.2, tint=(.62, .66, .76)); material('tile', 'clay_roof_tiles_02', 3., tint=(.72, .62, .6), sat=.75)
    material('wood', 'weathered_planks', 1.2, tint=(1.25, 1.12, 1.)); material('woodg', 'wood_planks_grey', 1.4); material('dwood', 'dark_wooden_planks', 1.5)
    material('grass', 'leafy_grass', 2.4, tint=(.8, 1.0, .7)); material('path', 'cobblestone_floor_04', 2.4, tint=(.9, .88, .85))
    for n, c, r in (('trimw', (.86, .82, .74), .5), ('trimg', (.13, .27, .24), .38), ('trimb', (.12, .19, .30), .38), ('trimr', (.42, .10, .08), .35), ('trimk', (.055, .06, .065), .42), ('trimo', (.55, .33, .13), .45), ('red', (.72, .035, .03), .28), ('redk', (.45, .02, .02), .35),
                    ('cream2', (.93, .86, .70), .45), ('plank_e', (.25, .17, .11), .8), ('orange', (.95, .42, .05), .5)): material(n, color=c, rough=r)
    material('iron', color=(.06, .065, .07), rough=.38, metal=.6); material('steel', color=(.55, .56, .58), rough=.3, metal=1.); material('brass', color=(.75, .52, .22), rough=.3, metal=1.)
    material('glass_dark', color=(.02, .03, .045), rough=.06); material('rope', color=(.52, .40, .25), rough=.9)
    for i in range(3): material(f'win{i}', emit_tex=pic_window(i), emit_k=3.2)
    material('lampglass', color=(1, .9, .7), emit=(1., .66, .30), emit_k=14); material('boothlight', color=(1, 1, 1), emit=(1., .80, .52), emit_k=9)
    material('t_phone', emit_tex=pic_text('t_phone', 'TELEPHONE', (1024, 160), (40, 12, 8), (255, 232, 180), 118), emit_k=2.6)
    material('t_fruit', emit_tex=pic_text('t_fruit', 'FRUIT & FLOWERS', (1024, 170), (250, 224, 160), (22, 50, 44), 96, (200, 160, 80)), emit_k=.25)
    material('t_books', emit_tex=pic_text('t_books', 'OLD BOOKS', (1024, 170), (250, 224, 160), (28, 40, 62), 104, (200, 160, 80)), emit_k=.25)
    material('t_bake', emit_tex=pic_text('t_bake', 'BAKERY', (1024, 170), (250, 224, 160), (96, 26, 20), 112, (200, 160, 80)), emit_k=.25)
    material('t_sign', emit_tex=pic_text('t_sign', 'FRUIT', (512, 320), (40, 30, 20), (222, 178, 98), 130, (90, 40, 20)), emit_k=.12); material('clockf', emit_tex=pic_clock(), emit_k=1.7)

# ------------------------------------------------ houses
def wall(B, g, mat, M, w, h, holes, depth=.16, z0=0.):
    """front wall in the xz plane facing -y with real openings; holes = (cx, cz, w, h)"""
    xs = sorted({-w / 2, w / 2, *[c + s * a / 2 for c, _, a, _ in holes for s in (-1, 1)]}); zs = sorted({z0, h, *[c + s * a / 2 for _, c, _, a in holes for s in (-1, 1)]})
    def split(L):
        o = [L[0]]
        for a, b in zip(L, L[1:]): n = max(1, int(math.ceil((b - a) / 1.2))); o += [a + (b - a) * k / n for k in range(1, n + 1)]
        return o
    xs, zs = split(xs), split(zs); V, F = [], []
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            mx, mz = (a + b) / 2, (c + d) / 2
            if any(abs(mx - q[0]) < q[2] / 2 and abs(mz - q[1]) < q[3] / 2 for q in holes): continue
            n = len(V); V += [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)]; F.append((n, n + 1, n + 2, n + 3))
    for cx, cz, a, b in holes:
        x0, x1, z_, z1 = cx - a / 2, cx + a / 2, cz - b / 2, cz + b / 2
        for p, q in (((x0, z_), (x0, z1)), ((x1, z1), (x1, z_)), ((x0, z1), (x1, z1)), ((x1, z_), (x0, z_))):
            n = len(V); V += [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], depth, q[1]), (p[0], depth, p[1])]; F.append((n, n + 1, n + 2, n + 3))
    B.add(g, mat, V, F, M=M)
WINS = [(0, 1, 2)]   # which window pictures may appear (3..5 = people standing behind the glass)
def window(B, g, M, cx, cz, w, h, trim, lit, shutters=None, box=False):
    X = lambda x, y, z, **k: M @ T(cx + x, y, cz + z, **k); d = .10; pm = f'win{R.choice(WINS[0])}' if lit else 'glass_dark'
    v, f, uv = quad(w, h); B.add(g, pm, v, f, uv, X(0, d + .035, 0))
    for s in (-1, 1): B.add(g, trim, *rbox(.075, .07, h, .012), M=X(s * (w / 2 - .037), d, 0)); B.add(g, trim, *rbox(w, .07, .075, .012), M=X(0, d, s * (h / 2 - .037)))
    B.add(g, trim, *rbox(.045, .05, h, .01), M=X(0, d, 0)); [B.add(g, trim, *rbox(w, .05, .035, .01), M=X(0, d, h * k)) for k in (-.17, .17)]
    B.add(g, 'pave', *rbox(w + .24, .20, .09, .02), M=X(0, -.03, -h / 2 - .04)); B.add(g, 'pave', *rbox(w + .26, .10, .17, .02), M=X(0, -.01, h / 2 + .09))
    if shutters:
        for s in (-1, 1):
            B.add(g, shutters, *rbox(.42, .045, h, .012), M=X(s * (w / 2 + .25), -.03, 0))
            for k in range(int(h / .11)): B.add(g, shutters, *rbox(.33, .02, .07, .006), M=X(s * (w / 2 + .25), -.056, -h / 2 + .09 + k * .11, rx=.5))
    if box: B.add(g, 'dwood', *rbox(w + .1, .22, .2, .015), M=X(0, -.17, -h / 2 - .02)); FLOWERS.append((M @ T(cx, -.17, cz - h / 2 + .08), w))
FLOWERS = []
def roof_eave(B, g, M, w, dep, h, rise, mat, trim):
    o = .35; sl = math.atan2(rise, dep / 2); L = math.hypot(rise, dep / 2) + o / math.cos(sl)
    for s in (1, -1):
        Q = M @ T(0, dep / 2, h + rise) @ (Matrix.Rotation(math.pi, 4, 'Z') if s < 0 else Matrix()) @ Matrix.Rotation(sl, 4, 'X'); n = int(L / .30)
        for k in range(n): B.add(g, mat, [(-w / 2 - .1, -L + k * L / n - .05, .015 + .035), (w / 2 + .1, -L + k * L / n - .05, .015 + .035), (w / 2 + .1, -L + (k + 1) * L / n, .015), (-w / 2 - .1, -L + (k + 1) * L / n, .015), (-w / 2 - .1, -L + k * L / n - .05, .0), (w / 2 + .1, -L + k * L / n - .05, .0)], [(0, 1, 2, 3), (4, 5, 1, 0)], M=Q)   # overlapping rows
        B.add(g, trim, *rbox(w + .2, .10, .12, .02), M=Q @ T(0, -L + .02, -.05))
    B.add(g, mat, *tube([(-w / 2 - .12, dep / 2, h + rise + .02), (w / 2 + .12, dep / 2, h + rise + .02)], .09, 8), M=M)
    for s in (-1, 1): B.add(g, 'brick', [(s * w / 2, 0, h), (s * w / 2, dep, h), (s * w / 2, dep / 2, h + rise)], [(0, 1, 2)[::s]], M=M)
    B.add(g, 'iron', *tube([(-w / 2 - .1, -o - .06, h - rise / (dep / 2) * o + .0), (w / 2 + .1, -o - .06, h - rise / (dep / 2) * o)], .065, 8), M=M)
def house(B, g, M, w, floors, wm, trim, roof='slate', shop=None, lit=(), shutters=None, dep=7., gable=False, door_side=1, seed=0, awn=None):
    fh = 2.75; h0 = 3.1 if shop else 2.9; H = h0 + fh * (floors - 1); n = max(2, int(w / 1.55)); ww, wh = .86, 1.42; holes = []; wins = []; k = 0
    for f in range(1, floors):
        for i in range(n): c = (-w / 2 + w * (i + .5) / n, h0 + fh * (f - 1) + 1.35, ww, wh); holes.append(c); wins.append((c, k in lit)); k += 1
    if not shop:
        dx = door_side * (w / 2 - w * .5 / n)
        for i in range(n):
            cx = -w / 2 + w * (i + .5) / n
            if abs(cx - dx) > .1: c = (cx, 1.62, ww, wh); holes.append(c); wins.append((c, k in lit))
            k += 1
        holes.append((dx, 1.18, .98, 2.36))
    else: dx = door_side * (w / 2 - .85); sw = w - 2.2; sx = -door_side * .65; holes += [(dx, 1.2, 1.0, 2.4), (sx, 1.45, sw, 1.75)]
    wall(B, g, wm, M, w, H, holes)
    for s in (-1, 1): V_, F_ = grid(0, dep, 0, H, 5, 5); B.add(g, wm, V_, F_ if s > 0 else [f[::-1] for f in F_], M=M @ T(s * w / 2, 0, 0) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    B.add(g, 'dwood', [(-w / 2, 1.2, 0), (w / 2, 1.2, 0), (w / 2, 1.2, H), (-w / 2, 1.2, H)], [(0, 1, 2, 3)], M=M) if shop else None
    for c, l in wins: window(B, g, M, *c, trim if trim != wm else 'trimw', l, shutters if c[1] > 3 else None, box=l and c[1] > 3 and seed % 2 == 0)
    # stone base, corner stones, floor band, cornice with blocks, gutter pipe
    B.add(g, 'stone', *rbox(w + .06, .12, .42, .02), M=M @ T(0, 0, .21)) if not shop else None
    for s in (-1, 1):
        for i in range(int(H / .36)): B.add(g, 'pave', *rbox(.36 if i % 2 else .24, .07, .32, .02), M=M @ T(s * (w / 2 - (.18 if i % 2 else .12)), -.02, .18 + .36 * i))
    B.add(g, 'pave', *rbox(w + .08, .14, .16, .03), M=M @ T(0, -.03, h0 + .1)); B.add(g, 'trimw', *rbox(w + .2, .30, .14, .03), M=M @ T(0, -.10, H - .07)); [B.add(g, 'trimw', *rbox(.10, .18, .14, .015), M=M @ T(-w / 2 + .2 + i * .36, -.08, H - .2)) for i in range(int(w / .36))]
    B.add(g, 'iron', *tube([(w / 2 - .12, -.36, H - .16), (w / 2 - .12, -.12, H - .5), (w / 2 - .12, -.10, .35), (w / 2 - .12, -.28, .12)], .05, 8), M=M)
    roof_eave(B, g, M, w, dep, H, 2.5, roof, 'trimw')
    cx = R.choice((-1, 1)) * (w / 2 - .7); B.add(g, 'brick', *rbox(.75, .55, 2., .02), M=M @ T(cx, dep / 2 - .3, H + 2.6)); B.add(g, 'pave', *rbox(.9, .7, .12, .02), M=M @ T(cx, dep / 2 - .3, H + 3.6)); [B.add(g, 'tile', *lathe([(.10, 0), (.12, .1), (.09, .4), (.12, .46)], 12), M=M @ T(cx + s * .18, dep / 2 - .3, H + 3.65), smooth=True) for s in (-1, 1)]
    # door: 4 panels, fanlight, knob, step
    dm = trim if trim not in ('trimw', wm) else 'trimr'
    D = lambda x, y, z: M @ T(dx + x, y, z)
    B.add(g, dm, *rbox(.92, .06, 2.0, .01), M=D(0, .12, 1.02)); [B.add(g, dm, *rbox(.33, .03, .72, .014), M=D(s * .21, .08, z)) for s in (-1, 1) for z in (.52, 1.45)]; B.add(g, 'brass', *lathe([(.0, 0), (.03, .01), (.036, .03), (.02, .05), (0, .055)], 10), M=D(.36, .09, 1.0) @ Matrix.Rotation(math.pi / 2, 4, 'X'), smooth=True)
    v, f, uv = quad(.86, .24); B.add(g, 'win0' if (shop or seed % 3 == 0) else 'glass_dark', v, f, uv, D(0, .13, 2.2)); [B.add(g, 'trimw', *rbox(.10, .10, 2.5, .015), M=D(s * .53, -.02, 1.25)) for s in (-1, 1)]; B.add(g, 'trimw', *rbox(1.3, .24, .12, .02), M=D(0, -.08, 2.52)); B.add(g, 'pave', *rbox(1.2, .5, .15, .025), M=D(0, -.25, .075))
    if shop:
        tm = trim; Z = lambda x, y, z, **k: M @ T(sx + x, y, z, **k)
        for x in np.linspace(-sw / 2, sw / 2, max(2, round(sw / 1.05)) + 1): B.add(g, tm, *rbox(.09, .11, 1.8, .015), M=Z(x, .02, 1.45))
        B.add(g, tm, *rbox(sw + .1, .11, .08, .015), M=Z(0, .02, 2.32)); B.add(g, tm, *rbox(sw, .07, .05, .01), M=Z(0, .03, 1.95)); B.add(g, tm, *rbox(sw + .16, .26, .10, .02), M=Z(0, -.04, .56))
        for i in range(round(sw / .8)): x = -sw / 2 + sw * (i + .5) / round(sw / .8); B.add(g, tm, *rbox(sw / round(sw / .8) - .04, .08, .48, .015), M=Z(x, -.01, .27)); B.add(g, tm, *rbox(sw / round(sw / .8) - .24, .03, .30, .015), M=Z(x, -.055, .27))
        for s in (-1, 1): B.add(g, tm, *rbox(.20, .14, 2.62, .02), M=M @ T(s * (w / 2 - .12), -.05, 1.31)); B.add(g, tm, *rbox(.26, .20, .16, .02), M=M @ T(s * (w / 2 - .12), -.07, 2.66))
        B.add(g, tm, *rbox(w - .1, .16, .46, .02), M=M @ T(0, -.06, 2.78)); v, f, uv = quad(min(w - .7, 3.0), .36); B.add(g, shop, v, f, uv, M @ T(0, -.145, 2.78)); B.add(g, tm, *rbox(w + .1, .34, .08, .02), M=M @ T(0, -.12, 3.04))
        # room behind the glass: back wall with shelves and goods
        B.add(g, 'cream', [(-w / 2, 1.15, .4), (w / 2, 1.15, .4), (w / 2, 1.15, 2.6), (-w / 2, 1.15, 2.6), (-w / 2, .17, 2.6), (w / 2, .17, 2.6)], [(0, 1, 2, 3), (3, 2, 5, 4)], M=M); B.add(g, 'dwood', [(-w / 2, .1, .55), (w / 2, .1, .55), (w / 2, 1.15, .55), (-w / 2, 1.15, .55)], [(0, 1, 2, 3)], M=M)
        for z in (1.15, 1.65): B.add(g, 'dwood', *rbox(sw - .1, .28, .04, .008), M=Z(0, 1.0, z))
        goods(B, g, Z, sw, shop); LIGHTS.append((M @ Vector((sx, .55, 2.35)), sw))
        if awn: awning(B, g, Z, sw + .3, awn)
LIGHTS = []
def goods(B, g, Z, sw, kind):
    q = random.Random(kind)
    for z in (.57, 1.17, 1.67):
        x = -sw / 2 + .15
        while x < sw / 2 - .15:
            y = 1.0 if z > 1 else .42 + q.random() * .3
            if kind == 't_books':
                w = .03 + q.random() * .03; h = .2 + q.random() * .12; B.add(g, q.choice(['trimr', 'trimg', 'trimb', 'trimo', 'cream2']), *rbox(w, .18, h, .004), M=Z(x, y, z + h / 2, ry=0 if q.random() < .85 else .18)); x += w + .004 + (.25 if q.random() < .06 else 0)
            elif kind == 't_bake': r = .07 + q.random() * .04; B.add(g, 'trimo', *lathe([(r * .5, 0), (r, r * .35), (r * .9, r * .8), (r * .4, r * 1.1), (0.001, r * 1.15)], 12), M=Z(x, y, z), smooth=True); x += r * 2.3
            else: c = q.choice(['orange', 'red', 'trimg', 'trimo']); [B.add(g, c, *lathe([(.0, 0), (.035, .012), (.045, .045), (.035, .078), (0, .088)], 10), M=Z(x + (k % 3) * .085, y + (k // 3) * .085, z + (.06 if k > 5 else 0)), smooth=True) for k in range(8)]; x += .36
def awning(B, g, Z, w, mats2):
    n = round(w / .22) // 2 * 2 + 1; sw = w / n
    for i in range(n):
        x0 = -w / 2 + i * sw; m = mats2[i % 2]; y1, z1, y2, z2 = -.14, 2.52, -1.05, 2.12
        V = []; K = 6
        for k in range(K + 1): t = k / K; y = y1 + (y2 - y1) * t; z = z1 + (z2 - z1) * t - .05 * math.sin(math.pi * t); V += [(x0, y, z), (x0 + sw, y, z)]
        F = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(K)]; n0 = len(V); a = [(x0 + sw * (.5 - .5 * math.cos(math.pi * j / 6)), y2 - .004, z2 - .10 - .07 * math.sin(math.pi * j / 6)) for j in range(7)]; V += a; F.append((2 * K, *[n0 + j for j in range(7)], 2 * K + 1)); B.add(g, m, V, F, M=Z(0, 0, 0))
    for s in (-1, 1): B.add(g, 'iron', *tube([(s * w / 2, -.1, 2.15), (s * w / 2, -1.03, 2.1)], .014, 6), M=Z(0, 0, 0))

# ------------------------------------------------ hero props
def booth(B, g, M):
    """own design: slim red kiosk, 3x5 panes per side, stepped dome roof, lit sign on 4 sides"""
    W, H = 1.02, 2.12; h = W / 2
    B.add(g, 'pave', *rbox(1.22, 1.22, .14, .03), M=M @ T(0, 0, .07)); B.add(g, 'redk', *rbox(1.08, 1.08, .20, .02), M=M @ T(0, 0, .23)); B.add(g, 'dwood', *rbox(.94, .94, .03, .005), M=M @ T(0, 0, .345))
    for sx in (-1, 1):
        for sy in (-1, 1): B.add(g, 'red', *rbox(.12, .12, H, .025), M=M @ T(sx * (h - .05), sy * (h - .05), .24 + H / 2)); B.add(g, 'redk', *rbox(.055, .055, H - .1, .02), M=M @ T(sx * (h + .012), sy * (h + .012), .24 + H / 2))
    for k in range(4):
        Q = M @ Matrix.Rotation(k * math.pi / 2, 4, 'Z'); y = -(h - .05)
        if k == 2: # back wall solid upper part carries the phone; still glass panes above
            pass
        B.add(g, 'red', *rbox(W - .16, .06, .30, .012), M=Q @ T(0, y, .50)); B.add(g, 'red', *rbox(W - .34, .02, .17, .012), M=Q @ T(0, y - .035, .50))
        z0, z1 = .66, 2.14; nz = 5; B.add(g, 'red', *rbox(W - .16, .06, .07, .012), M=Q @ T(0, y, z1 + .02))
        for s in (-1, 1): B.add(g, 'red', *rbox(.055, .055, z1 - z0, .01), M=Q @ T(s * (h - .135), y, (z0 + z1) / 2))
        for s in (-.17, .17): B.add(g, 'red', *rbox(.026, .045, z1 - z0, .008), M=Q @ T(s, y, (z0 + z1) / 2))
        for i in range(nz + 1): B.add(g, 'red', *rbox(W - .2, .045, .026, .008), M=Q @ T(0, y, z0 + (z1 - z0) * i / nz))
        B.add(g, 'red', *rbox(W + .08, .10, .30, .02), M=Q @ T(0, -h - .0, 2.37)); v, f, uv = quad(.86, .15); B.add(g, 't_phone', v, f, uv, Q @ T(0, -h - .056, 2.37)); [B.add(g, 'redk', *rbox(.92, .02, .02, .005), M=Q @ T(0, -h - .055, 2.37 + s * .09)) for s in (-1, 1)]
    B.add(g, 'red', *rbox(1.26, 1.26, .07, .025), M=M @ T(0, 0, 2.55)); B.add(g, 'red', *rbox(1.12, 1.12, .07, .025), M=M @ T(0, 0, 2.61))
    V, F = [], []; n = 9   # soft square dome
    for i in range(n):
        a = i / (n - 1) * math.pi / 2; r = .52 * math.cos(a) ** .75 if i < n - 1 else .0; z = 2.64 + .24 * math.sin(a)
        for k in range(32): t = 2 * math.pi * k / 32; c, s = math.cos(t), math.sin(t); q = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5); V.append((r * c * q, r * s * q, z))
    F = [(i * 32 + k, i * 32 + (k + 1) % 32, (i + 1) * 32 + (k + 1) % 32, (i + 1) * 32 + k) for i in range(n - 1) for k in range(32)]; B.add(g, 'red', V, F, M=M, smooth=True); B.add(g, 'brass', *lathe([(.05, 0), (.055, .03), (.03, .05), (.045, .09), (.02, .13), (0, .14)], 14), M=M @ T(0, 0, 2.87), smooth=True)
    B.add(g, 'boothlight', *lathe([(.0, 0), (.13, .005), (.14, .03), (.0, .035)], 20), M=M @ T(0, 0, 2.17)); B.add(g, 'cream2', *rbox(.9, .9, .02, .004), M=M @ T(0, 0, 2.235))
    # phone unit on the right side wall (+x), shelf, book
    P = M @ T(.375, .0, 1.04) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')   # front faces -x
    B.add(g, 'dwood', *rbox(.46, .05, .80, .01), M=P @ T(0, .07, 0)); B.add(g, 'trimk', *rbox(.30, .13, .46, .03), M=P @ T(.05, -.0, .06)); B.add(g, 'steel', *rbox(.24, .01, .12, .004), M=P @ T(.05, -.068, .19)); B.add(g, 'cream2', *lathe([(.0, 0), (.085, 0), (.085, .012), (.0, .014)], 24), M=P @ T(.05, -.066, .03) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    [B.add(g, 'trimk', *lathe([(0, 0), (.014, 0), (.014, .004), (0, .005)], 10), M=P @ T(.05 + .06 * math.cos(a), -.080, .03 + .06 * math.sin(a)) @ Matrix.Rotation(math.pi / 2, 4, 'X')) for a in [math.radians(60 + 30 * i) for i in range(10)]]; B.add(g, 'brass', *lathe([(0, 0), (.03, 0), (.028, .012), (0, .014)], 16), M=P @ T(.05, -.080, .03) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    B.add(g, 'steel', *rbox(.03, .06, .03, .008), M=P @ T(-.165, -.03, .22)); B.add(g, 'steel', *rbox(.03, .06, .03, .008), M=P @ T(-.165, -.03, .06))
    B.add(g, 'dwood', *rbox(.5, .26, .03, .008), M=P @ T(0, -.06, -.30)); B.add(g, 'trimb', *rbox(.17, .22, .045, .008), M=P @ T(.12, -.06, -.262))
def handset(B, g, M):
    B.add(g, 'trimk', *tube([(0, -.012, .10), (0, .018, .06), (0, .024, 0), (0, .018, -.06), (0, -.012, -.10)], [.017, .0165, .0155, .0165, .017], 12), M=M, smooth=True)
    for s in (-1, 1): B.add(g, 'trimk', *lathe([(.018, 0), (.026, .012), (.031, .035), (.029, .04), (0, .04)], 16), M=M @ T(0, .014, s * .102) @ Matrix.Rotation(math.pi / 2 + s * .12, 4, 'X'), smooth=True)
def clock_post(B, g, M):
    B.add(g, 'iron', *lathe([(.20, 0), (.20, .10), (.15, .16), (.13, .42), (.09, .50), (.075, .56), (.055, .9), (.05, 2.55), (.07, 2.6), (.05, 2.66), (.05, 2.8)], 16), M=M, smooth=True)
    B.add(g, 'iron', *lathe([(.44, -.13), (.47, -.10), (.47, .10), (.44, .13)], 40), M=M @ T(0, 0, 3.22) @ Matrix.Rotation(math.pi / 2, 4, 'X')); B.add(g, 'brass', *lathe([(.10, 0), (.05, .05), (.06, .09), (.015, .16), (0, .24)], 14), M=M @ T(0, 0, 3.67), smooth=True)
    n = 40
    for k in (0, 1):
        V = [(0, 0, 0)] + [(.41 * math.cos(2 * math.pi * i / n), 0, .41 * math.sin(2 * math.pi * i / n)) for i in range(n)]; F = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]; uv = [[(.5 + V[j][0] / .82, .5 + V[j][2] / .82) for j in f] for f in F]
        Q = M @ T(0, 0, 3.22) @ Matrix.Rotation(k * math.pi, 4, 'Z') @ T(0, -.137, 0); B.add(g, 'clockf', V, F, uv, Q); B.add(g, 'brass', *tube([(.43 * math.cos(2 * math.pi * i / n), -.005, .43 * math.sin(2 * math.pi * i / n)) for i in range(n)], .022, 6, True), M=Q, smooth=True)
def wheel(B, g, M, r=.38):
    n = 28; B.add(g, 'dwood', *tube([(r * math.cos(2 * math.pi * i / n), 0, r * math.sin(2 * math.pi * i / n)) for i in range(n)], .032, 8, True), M=M, smooth=True); B.add(g, 'iron', *tube([((r + .03) * math.cos(2 * math.pi * i / n), 0, (r + .03) * math.sin(2 * math.pi * i / n)) for i in range(n)], .012, 6, True), M=M, smooth=True)
    for i in range(10): a = 2 * math.pi * i / 10; B.add(g, 'dwood', *tube([(.05 * math.cos(a), 0, .05 * math.sin(a)), (r * math.cos(a), 0, r * math.sin(a))], [.02, .014], 6), M=M)
    B.add(g, 'iron', *lathe([(.065, -.07), (.07, 0), (.065, .07)], 14), M=M @ Matrix.Rotation(math.pi / 2, 4, 'X'))
def cart(B, g, M):
    for s in (-1, 1): wheel(B, g, M @ T(s * .52, .12, .41, rz=math.pi / 2)); B.add(g, 'dwood', *tube([(s * .42, -1.25, .80), (s * .42, -.75, .74), (s * .42, .75, .70)], .03, 8), M=M)
    B.add(g, 'dwood', *rbox(.9, 1.4, .05, .01), M=M @ T(0, .05, .76)); [B.add(g, 'trimg', *rbox(.03, 1.44, .20, .008), M=M @ T(s * .46, .05, .87)) for s in (-1, 1)]; [B.add(g, 'trimg', *rbox(.9, .03, .20, .008), M=M @ T(0, .05 + s * .71, .87)) for s in (-1, 1)]; B.add(g, 'dwood', *rbox(.06, .06, .72, .01), M=M @ T(.3, -.62, .36)); B.add(g, 'dwood', *rbox(.06, .06, .72, .01), M=M @ T(-.3, -.62, .36))
    q = random.Random(3)
    for i, c in enumerate(('orange', 'red', 'trimo', 'trimg')):
        for k in range(26): B.add(g, c, *lathe([(0, 0), (.036, .012), (.046, .046), (.036, .08), (0, .09)], 9), M=M @ T((i % 2 - .5) * .42 + q.uniform(-.17, .17), (i // 2 - .5) * .66 + .05 + q.uniform(-.28, .28), .80 + .05 * (k // 10) + q.random() * .03), smooth=True)
    [B.add(g, 'dwood', *rbox(.02, 1.38, .16, .005), M=M @ T(0, .05, .87)) for _ in (0,)]; B.add(g, 'dwood', *rbox(.88, .02, .16, .005), M=M @ T(0, .05, .87))
    for sx in (-1, 1):
        for sy in (-1, 1): B.add(g, 'trimw', *tube([(sx * .43, .05 + sy * .68, .8), (sx * .43, .05 + sy * .68, 1.92)], .02, 8), M=M)
    n = 9
    for i in range(n):   # striped cloth roof with scallops
        y0 = -.78 + i * 1.66 / n; y1 = y0 + 1.66 / n; m = ('trimr', 'cream2')[i % 2]; V, F = [], []
        for k in range(9): t = k / 8 * 2 - 1; V += [(t * .55, y0, 2.12 - .22 * abs(t) ** 1.6), (t * .55, y1, 2.12 - .22 * abs(t) ** 1.6)]
        F = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(8)]
        for s in (-1, 1): a = len(V); V += [(s * .551, y0 + (y1 - y0) * (.5 - .5 * math.cos(math.pi * j / 6)), 1.90 - .08 - .06 * math.sin(math.pi * j / 6)) for j in range(7)] + [(s * .551, y1, 1.90), (s * .551, y0, 1.90)]; F.append(tuple(range(a, a + 9)))
        B.add(g, m, V, F, M=M)
def sign(B, g, M):
    B.add(g, 'dwood', *rbox(1.0, .10, .64, .02), M=M); [B.add(g, 't_sign', *(lambda q: (q[0], q[1], q[2]))(quad(.9, .56)), M=M @ Matrix.Rotation(k * math.pi, 4, 'Z') @ T(0, -.053, 0)) for k in (0, 1)]
def railing(B, g, x0, x1, y, z=0.):
    n = round((x1 - x0) / 1.5)
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; B.add(g, 'iron', *lathe([(.055, 0), (.05, .08), (.028, .12), (.025, .8), (.04, .84), (.025, .88), (.03, .98), (.045, 1.02), (.0, 1.08)], 10), M=T(x, y, z), smooth=True)
    for h, r in ((.92, .024), (.22, .016)): B.add(g, 'iron', *tube([(x0, y, z + h), (x1, y, z + h)], r, 8), smooth=True)
    for i in range(int((x1 - x0) / .16)): B.add(g, 'iron', *tube([(x0 + .08 + i * .16, y, z + .22), (x0 + .08 + i * .16, y, z + .92)], .009, 5))
PLANKS = 34
def bridge(B):
    """rope bridge y 4..18 at x=0; every plank its own object (it breaks later)"""
    sag = lambda y: -.42 * math.sin(math.pi * (y - 4) / 14)
    for ye, s, hh in ((3.72, 1, 3.0), (18.28, -1, 3.9)):
        for sx in (-1, 1): B.add('vc:posts', 'dwood', *rbox(.22, .22, hh, .02), M=T(sx * .95, ye, hh / 2)); B.add('vc:posts', 'iron', *rbox(.25, .25, .07, .01), M=T(sx * .95, ye, 1.1)); B.add('vc:posts', 'dwood', *rbox(.30, .30, .08, .02), M=T(sx * .95, ye, hh + .03))
        B.add('vc:posts', 'dwood', *rbox(2.4, .18, .22, .02), M=T(0, ye, hh - .32)); [B.add('vc:posts', 'rope', *tube([(sx * .95 + .13 * math.cos(a), ye + .13 * math.sin(a), 1.0 + a * .012) for a in np.linspace(0, 25, 90)], .018, 6), smooth=True) for sx in (-1, 1)]
    q = random.Random(5)
    for i in range(PLANKS): y = 4.1 + (i + .5) * 13.8 / PLANKS; g = f'vc:plank{i:02d}'; V, F = rbox(1.5, .33, .055, .008); B.add(g, 'woodg', V, F, M=T(q.uniform(-.03, .03), 0, 0, rz=q.uniform(-.03, .03)))
    for sx in (-1, 1):
        ys = np.linspace(3.72, 18.28, 60); B.add('vc:ropes', 'rope', *tube([(sx * .78, y, sag(y) - .05) for y in ys], .024, 7), smooth=True); up = lambda y: 1.05 + sag(y) * 1.1; B.add('vc:ropes', 'rope', *tube([(sx * .88, y, up(y)) for y in ys], .022, 7), smooth=True)
        for y in np.linspace(4.4, 17.6, 18): B.add('vc:ropes', 'rope', *tube([(sx * .78, y, sag(y) - .05), (sx * .88, y, up(y))], .012, 5))
    c = lambda y: 3.62 + (2.72 - 3.62) * (18.28 - y) / 14.56 - .34 * math.sin(math.pi * (y - 3.72) / 14.56); B.add('vc:cable', 'steel', *tube([(0, y, c(y)) for y in np.linspace(3.72, 18.28, 60)], .017, 7), smooth=True)

def tree(B, M, s, seed, add):
    """trunk + branches from tubes, crown from CC0 shrub clusters"""
    q = random.Random(seed); ends = []
    def br(p, d, L, r, lv):
        P = [p]; dd = Vector(d)
        for k in range(5): dd = (dd + Vector((q.uniform(-.2, .2), q.uniform(-.2, .2), .10))).normalized(); P.append(P[-1] + dd * L / 5)
        B.add('vc:trees', 'dwood', *tube(P, np.linspace(r, r * .55, 6), 8), M=M, smooth=True)
        if lv == 2: ends.append(P[-1]); return
        for k in range(4 if lv == 0 else 3): a = k * 2.2 + q.random(); br(P[-1 - (k % 2)], (math.cos(a) * .8, math.sin(a) * .8, .65), L * .62, r * .55, lv + 1)
    br(Vector((0, 0, 0)), (0, 0, 1), 1.5 * s, .13 * s, 0)
    for i, e in enumerate(ends): add('shrub_02', [['shrub_02_b_LOD2', 'shrub_02_c_LOD1', 'shrub_02_a_LOD2'][i % 3]], M @ Matrix.Translation(e) @ Matrix.Rotation(i * 1.9, 4, 'Z') @ Matrix.Rotation(q.uniform(-.7, .7), 4, 'X') @ Matrix.Translation((0, 0, -.45 * s)) @ Matrix.Scale(s * .85, 4), 'vc:trees')
def cobbles_z(x, y): return .018 * math.sin(x * .7 + 1) * math.cos(y * .9) - .012
def build():
    mats(); B = Buf(); N = lambda x: T(x, -6.4, 0, rz=math.pi)   # near houses look to the river (+y)
    B.add('lm:street', 'cobble', *grid(-22, 22, -5.0, 3.45, 88, 18, cobbles_z)); B.add('lm:street', 'pave', *grid(-22, 22, -6.5, -5.12, 40, 2, lambda x, y: .11)); [B.add('lm:street', 'pave', *rbox(.98, .16, .20, .025), M=T(-21.5 + i, -5.04, .03)) for i in range(44)]
    [B.add('lm:street', 'stone', *rbox(1.18, .62, .22, .03), M=T(-21.4 + i * 1.2, 3.72, .0)) for i in range(36)]; B.add('lm:street', 'mossw', *grid(-22, 22, -2.6, -.1, 40, 4), M=T(0, 3.98, 0, rx=math.pi / 2) @ Matrix.Scale(1, 4))
    house(B, 'lm:h_fruit', N(3.1), 5.2, 3, 'teal', 'trimg', 'slate', 't_fruit', lit=(1, 4), shutters=None, awn=('trimg', 'cream2'), door_side=1, seed=2); house(B, 'lm:h_books', N(-2.5), 5.8, 3, 'brick', 'trimb', 'slate', 't_books', lit=(0, 2, 5), door_side=-1, seed=1)
    house(B, 'lm:h_left', N(8.3), 5.0, 4, 'cream', 'trimr', 'tile', None, lit=(2, 4, 9), shutters='trimr', seed=4); house(B, 'lm:h_right', N(-8.2), 5.4, 2, 'ochre', 'trimr', 'tile', 't_bake', lit=(0, 1), awn=('trimr', 'cream2'), seed=3)
    house(B, 'lm:h_out', N(13.3), 4.8, 3, 'brickd', 'trimw', 'slate', None, lit=(1, 5), seed=5); house(B, 'lm:h_out', N(-13.4), 4.8, 3, 'rose', 'trimw', 'slate', None, lit=(1, 3), shutters='trimg', seed=6); house(B, 'lm:h_out', N(18.3), 5., 4, 'white', 'trimg', 'tile', None, lit=(3, 7), seed=7); house(B, 'lm:h_out', N(-18.4), 5., 3, 'teal', 'trimw', 'slate', None, lit=(0, 4), seed=9)
    booth(B, 'lm:booth', T(2.5, 1.7, 0) @ Matrix.Diagonal((1.32, 1.32, 1.15, 1))); handset(B, 'vc:handset', Matrix()); clock_post(B, 'lm:clock', T(-2.35, 2.5, 0)); railing(B, 'vc:rail', -21, -1.2, 3.72, .1); railing(B, 'vc:rail', 1.2, 21, 3.72, .1); bridge(B); cart(B, 'vc:cart', Matrix()); sign(B, 'vc:sign', Matrix())
    B.add('vc:signarm', 'iron', *tube([(3.1, -6.4, 4.05), (3.1, -5.2, 4.05)], .025, 8)); B.add('vc:signarm', 'iron', *tube([(3.1, -6.4, 3.6), (3.1, -5.4, 4.05)], .016, 8))
    # far bank
    def fz(x, y): return .0 if y < 19.2 else min(1.6, .05 * (y - 19.2) ** 1.25 * (1 if abs(x) > 1.2 else .9)) + .06 * math.sin(x * 1.3) * math.cos(y)
    B.add('lm:far', 'grass', *grid(-24, 24, 18.5, 44, 70, 40, fz), smooth=True); [B.add('lm:far', 'stone', *rbox(1.18, .62, .22, .03), M=T(-23.4 + i * 1.2, 18.28, .0)) for i in range(40)]; B.add('lm:far', 'mossw', *grid(-24, 24, -2.6, -.1, 40, 4), M=T(0, 18.02, 0, rx=math.pi / 2))
    V, F = grid(0, 1, 0, 1, 5, 24); P = []
    for u, v, _ in V: y = 18.6 + v * 6.2; x = (u - .5) * 1.5 + 1.6 * v * v; P.append((x, y, fz(x, y) + .03))
    B.add('lm:far', 'path', P, F); C = T(1.6, 25.0, fz(1.6, 25) - .05); house(B, 'lm:cottage', C, 5.6, 1, 'white', 'trimg', 'tile', None, lit=(0, 1, 2), shutters='trimg', seed=3, dep=5.)
    for i, (x, w, fl, m) in enumerate(((-15, 5, 2, 'ochre'), (-9.4, 5, 2, 'brick'), (9.6, 5, 2, 'rose'), (15.5, 5, 3, 'cream'), (-21, 5, 3, 'brickd'), (21.4, 5, 2, 'white'))): house(B, 'lm:back', T(x, 38 + i % 3, 1.5), w, fl, m, 'trimw', 'slate', None, lit=(0, 2), seed=11 + i * 2)
    O = B.build(); B.g.clear(); G = {k: [o] for k, o in O.items()}
    def add(name, objs, M, g, **k): G.setdefault(g, []).extend(model(name, objs, M, g, **k))
    for x, y in LAMPS: add('street_lamp_01', ['street_lamp_01'], T(x, y, fz(x, y) if y > 18 else (.11 if y < -5 else 0), rz=math.pi / 2), 'vc:lamps', decimate=.6)
    add('wooden_barrels_01', ['wooden_barrels_01_barrel01'], T(5.2, 3.0, 0), 'vc:props', decimate=.5); add('wine_barrel_01', ['wine_barrel_01', 'wine_barrel_01_Lid'], T(5.9, 2.75, 0), 'vc:props'); add('wooden_crate_02', ['wooden_crate_02_crate', 'wooden_crate_02_lid'], T(4.75, 2.2, 0, rz=.4), 'vc:props')
    add('painted_wooden_bench', ['painted_wooden_bench'], T(-4.3, -5.7, .11, rz=math.pi), 'vc:props'); add('planter_box_01', ['planter_box_01'], T(-.55, -5.95, .11), 'vc:props'); add('metal_trash_can', ['metal_trash_can', 'metal_trash_can_lid'], T(-5.7, -5.85, .11), 'vc:props'); add('water_manhole_cover', ['water_manhole_cover', 'water_manhole_cover_frame'], T(-.6, -2.4, -.02), 'vc:props')
    add('wooden_crate_01', ['wooden_crate_01'], T(5.1, -5.7, .11, rz=.1), 'vc:props'); add('wicker_basket_01', ['wicker_basket_01'], T(1.6, -5.9, .11, s=1.2), 'vc:props'); add('wooden_bucket_01', ['wooden_bucket_01', 'wooden_bucket_01_handle'], T(1.05, -5.85, .11), 'vc:props')
    for i, (x, y, s) in enumerate(((-3.4, 23.5, 1.1), (4.9, 24.4, 1.), (-1.9, 24.8, .9), (6.2, 22.6, 1.2), (-6, 21.5, 1.3), (8.5, 21.2, 1.3), (-9, 24, 1.6), (11, 24, 1.6))): add('shrub_02', [['shrub_02_a_LOD1', 'shrub_02_b_LOD1'][i % 2]], T(x, y, fz(x, y) - .05, rz=i * 2.1, s=s), 'vc:green')
    for i in range(46): x = R.uniform(-9, 10); y = R.uniform(18.7, 23.5); (abs(x - .3) > 1.1) and add('fern_02', [['fern_02_a', 'fern_02_d'][i % 2]], T(x, y, fz(x, y), rz=i * 1.7, s=R.uniform(.6, 1.1)), 'vc:green')
    for i, (x, y, s) in enumerate(((-5.2, 27, 1.5), (7.4, 28, 1.7), (-11, 30, 2.), (13.5, 29, 1.8), (-17, 26, 1.7))): tree(B, T(x, y, fz(x, y) - .1), s, i, add)
    for gg, ob in B.build().items(): G.setdefault(gg, []).append(ob)
    for i, (M, w) in enumerate(FLOWERS): [add('weed_plant_02', ['weed_plant_02_a_LOD1'], M @ T(-w / 2 + .12 + k * .16, 0, 0, rz=k * 2., s=1.2), 'vc:green') for k in range(int(w / .16))]
    out = {}
    for g, L in G.items():   # join
        L = [o for o in L if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
        for o in L:
            bpy.context.view_layer.objects.active = o; o.select_set(True)
            for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.context.view_layer.objects.active = L[0]
        if len(L) > 1: bpy.ops.object.join()
        L[0].name = g; out[g] = L[0]
    sag = lambda y: -.42 * math.sin(math.pi * (y - 4) / 14)
    for i in range(PLANKS): y = 4.1 + (i + .5) * 13.8 / PLANKS; o = out[f'vc:plank{i:02d}']; o.location = (0, y, sag(y))
    for k, sl in enumerate(out['vc:lamps'].material_slots):
        if 'glass' in sl.name or 'bulb' in sl.name: sl.material = MATS['lampglass']['m']
    out['vc:lamps'].visible_shadow = False
    out['vc:cart'].location = (3.0, -3.75, 0); out['vc:cart'].rotation_euler = (0, 0, math.pi / 2); out['vc:sign'].location = (3.1, -5.72, 3.66); out['vc:sign'].rotation_euler = (0, 0, math.pi / 2); out['vc:handset'].location = (2.80, 1.918, 1.37)
    return out
LAMPS = [(-5.0, -5.6), (6.0, -5.6), (-10.5, 2.9), (10., 2.9), (-2.6, 19.9)]
